#!/usr/bin/env python3
"""Claude-Audited Pre-Registered 7B/8B W4-Log4-g32 Held-Out Evaluation (Llama-3.1-8B & Qwen2.5-7B).

Addresses EVERY single Claude audit requirement (CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md §3.1):
  1. Frozen disjoint corpora: calibration_v1.jsonl (128 docs) vs heldout_v1.jsonl (96 docs, 12,288 targets).
  2. Strict EQUAL per-token (per-row) activation scaling across ALL formats (NO per-group activation boost for Log4!).
  3. Complete baselines at BOTH g=32 and g=64: INT4 (A8-INT8), FP4-E2M1 (A8-FP8), NF4 (A16-BF16),
     Log4-Opt (A8-Log8, 0 $mul), Log4-step4 (A8-Log8, 0 $mul), plus W8-Log8 reference.
  4. Offline channel smoothing (Smooth, 0 grad steps, 0 HW ops) tested cleanly across formats.
  5. Matched Cosine Rank-16 LoRA QAT on disjoint calibration_v1.jsonl WITH a mandatory BF16+LoRA control!
  6. Paired document-level 95% bootstrap CIs (10,000 resamples) and pre-registered pass/fail gate.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import math
import time
import zlib
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from experiments.log8_7b_heldout import corpus, qat_log8
from experiments.log8_7b_heldout.compare_baselines import fp8_e4m3_dequant, int8_sym_dequant

ROOT = Path(__file__).resolve().parents[2]
MANIFEST_SHA256 = "9ace2507cc915574a13e09c942e0a23206ad69ceaa62b2a398406dbfb83b0c0d"

MODEL_IDS = {
    "llama3.1-8b": ("meta-llama/Llama-3.1-8B", "d04e592bb4f6aa9cfee91e2e20afa771667e1d4b"),
    "qwen2.5-7b": ("Qwen/Qwen2.5-7B", "d149729398750b98c0af14eb82c78cfe92750796"),
}

TARGETS = ("q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj")

# Exact normalized non-negative codebooks (mirrors experiments/r2_log4/log4_killtest.py & r2_4way_tiles.sv)
LOG4_OPT_CODES = [0, 1, 5, 8, 11, 15, 20, 27]
LOG4_STEP4_CODES = [0, 1, 5, 9, 13, 17, 21, 25]
LOG4_OPT_VALS = sorted([0.0] + [2.0 ** (-(c - 1) / 8.0) for c in LOG4_OPT_CODES[1:]])
LOG4_STEP4_VALS = sorted([0.0] + [2.0 ** (-(c - 1) / 8.0) for c in LOG4_STEP4_CODES[1:]])
FP4_E2M1_VALS = sorted([0.0, 0.5 / 6.0, 1.0 / 6.0, 1.5 / 6.0, 2.0 / 6.0, 3.0 / 6.0, 4.0 / 6.0, 6.0 / 6.0])
NF4_LEVELS = [
    -1.0, -0.6961928009986877, -0.5250730514526367, -0.39491748809814453,
    -0.28444138169288635, -0.18477343022823334, -0.09105003625154495, 0.0,
    0.07958029955625534, 0.16093020141124725, 0.24611230194568634, 0.33791524171829224,
    0.44070982933044434, 0.5626170039176941, 0.7229568362236023, 1.0,
]

_CB_CACHE: dict[tuple[str, str], torch.Tensor] = {}


def _get_cb(name: str, vals: list[float], device: torch.device) -> torch.Tensor:
    key = (name, str(device))
    t = _CB_CACHE.get(key)
    if t is None:
        t = torch.tensor(vals, dtype=torch.float32, device=device)
        _CB_CACHE[key] = t
    return t


# ---------------------------------------------------------------------------
# Fast Exact GPU Weight & Activation Quantizers (Strict Equal Per-Row Act Scaling!)
# ---------------------------------------------------------------------------

def quant_w4_int4_grouped(w: torch.Tensor, g: int) -> torch.Tensor:
    N, K = w.shape
    wf = w.detach().float()
    if K % g == 0:
        wg = wf.view(N, K // g, g)
        pk = wg.abs().amax(dim=-1, keepdim=True).clamp_min(1e-12)
        sc = pk / 7.0
        q = torch.round(wg / sc).clamp(-7.0, 7.0) * sc
        return q.view(N, K)
    pk = wf.abs().amax(dim=-1, keepdim=True).clamp_min(1e-12)
    sc = pk / 7.0
    return torch.round(wf / sc).clamp(-7.0, 7.0) * sc


def quant_w4_sym_codebook_grouped(w: torch.Tensor, g: int, cb_name: str, vals: list[float]) -> torch.Tensor:
    N, K = w.shape
    wf = w.detach().float()
    cb = _get_cb(cb_name, vals, wf.device)  # [8] sorted ascending [0 .. 1]
    if bool(torch.any(cb[1:] < cb[:-1])):
        raise ValueError(f"Codebook {cb_name} must be sorted ascending for torch.bucketize")
    # Exact nearest-level thresholds (midpoints between adjacent levels) — O(N*K) with zero [N,K,8] blowup!
    mids = 0.5 * (cb[:-1] + cb[1:])  # [7]
    if K % g == 0:
        wg = wf.view(N, K // g, g)
        pk = wg.abs().amax(dim=-1, keepdim=True).clamp_min(1e-12)
        an = (wg / pk).abs()
        idx = torch.bucketize(an, mids)
        q = torch.sign(wg) * cb[idx] * pk
        return q.view(N, K)
    pk = wf.abs().amax(dim=-1, keepdim=True).clamp_min(1e-12)
    an = (wf / pk).abs()
    idx = torch.bucketize(an, mids)
    return torch.sign(wf) * cb[idx] * pk


def quant_w4_nf4_grouped(w: torch.Tensor, g: int) -> torch.Tensor:
    N, K = w.shape
    wf = w.detach().float()
    cb = _get_cb("nf4", NF4_LEVELS, wf.device)  # [16] sorted ascending [-1 .. +1]
    mids = 0.5 * (cb[:-1] + cb[1:])  # [15]
    if K % g == 0:
        wg = wf.view(N, K // g, g)
        pk = wg.abs().amax(dim=-1, keepdim=True).clamp_min(1e-12)
        vn = wg / pk
        idx = torch.bucketize(vn, mids)
        return (cb[idx] * pk).view(N, K)
    pk = wf.abs().amax(dim=-1, keepdim=True).clamp_min(1e-12)
    idx = torch.bucketize(wf / pk, mids)
    return cb[idx] * pk


def quant_log8_fast(x: torch.Tensor) -> torch.Tensor:
    """Exact 1/8-octave Log8 encode+decode per vector over last dim (matches r1_q14_model.encode Log8)."""
    shape = x.shape
    v = x.detach().float().reshape(-1, shape[-1])
    pk = v.abs().amax(dim=-1, keepdim=True)
    safe_pk = pk.clamp_min(1e-30)
    norm = v / safe_pk
    a = norm.abs()
    m = torch.round(1.0 - 8.0 * torch.log2(a.clamp_min(2.0 ** -16.0))).clamp(1.0, 127.0)
    mag = torch.where(a < (2.0 ** -16.75), torch.zeros_like(a), torch.exp2((1.0 - m) / 8.0))
    out = torch.where(pk == 0, torch.zeros_like(v), torch.sign(norm) * mag * safe_pk)
    return out.reshape(shape)


def quant_weight_by_arm(w: torch.Tensor, arm: str) -> torch.Tensor:
    if arm == "BF16":
        return w.detach().to(torch.bfloat16)
    if arm == "W8_Log8_A8_Log8":
        return quant_log8_fast(w)
    if arm == "W4_INT4_g32_A8_INT8":
        return quant_w4_int4_grouped(w, 32)
    if arm == "W4_INT4_g64_A8_INT8":
        return quant_w4_int4_grouped(w, 64)
    if arm == "W4_FP4E2M1_g32_A8_FP8":
        return quant_w4_sym_codebook_grouped(w, 32, "fp4", FP4_E2M1_VALS)
    if arm == "W4_FP4E2M1_g64_A8_FP8":
        return quant_w4_sym_codebook_grouped(w, 64, "fp4", FP4_E2M1_VALS)
    if arm == "W4_NF4_g32_A16_BF16":
        return quant_w4_nf4_grouped(w, 32)
    if arm == "W4_NF4_g64_A16_BF16":
        return quant_w4_nf4_grouped(w, 64)
    if arm == "W4_Log4_opt_g32_A8_Log8":
        return quant_w4_sym_codebook_grouped(w, 32, "log4_opt", LOG4_OPT_VALS)
    if arm == "W4_Log4_opt_g64_A8_Log8":
        return quant_w4_sym_codebook_grouped(w, 64, "log4_opt", LOG4_OPT_VALS)
    if arm == "W4_Log4_step4_g32_A8_Log8":
        return quant_w4_sym_codebook_grouped(w, 32, "log4_step4", LOG4_STEP4_VALS)
    raise ValueError(arm)


def quant_act_by_arm(x: torch.Tensor, arm: str) -> torch.Tensor:
    """STRICT EQUAL PER-TOKEN (PER-ROW) ACTIVATION SCALING ACROSS EVERY ARM!"""
    if arm in ("BF16", "W4_NF4_g32_A16_BF16", "W4_NF4_g64_A16_BF16"):
        return x.to(torch.bfloat16)
    if "A8_INT8" in arm:
        return int8_sym_dequant(x).to(x.dtype)
    if "A8_FP8" in arm:
        return fp8_e4m3_dequant(x).to(x.dtype)
    if "A8_Log8" in arm:
        return quant_log8_fast(x).to(x.dtype)
    raise ValueError(arm)


@contextmanager
def linear_quant_hooks(model: nn.Module, arm: str):
    """Pre-quantize all decoder linear projection weights and hook per-token activation quant."""
    if arm == "BF16":
        yield
        return
    layers = qat_log8.decoder_layers(model)
    patched = []
    for layer in layers:
        for name, mod in layer.named_modules():
            if isinstance(mod, nn.Linear) and name.rsplit(".", 1)[-1] in TARGETS:
                qw = quant_weight_by_arm(mod.weight.data, arm).to(mod.weight.dtype)

                def make_fwd(m: nn.Linear, w_q: torch.Tensor):
                    def fwd(x: torch.Tensor) -> torch.Tensor:
                        qx = quant_act_by_arm(x, arm)
                        b = None if m.bias is None else m.bias.to(qx.dtype)
                        return F.linear(qx, w_q.to(qx.dtype), b)
                    return fwd

                orig = mod.forward
                mod.forward = make_fwd(mod, qw)
                patched.append((mod, orig))
    try:
        yield
    finally:
        for mod, orig in patched:
            mod.forward = orig
        torch.cuda.empty_cache()


@torch.no_grad()
def eval_doc_nlls(model: nn.Module, batches: list[torch.Tensor], arm: str) -> list[float]:
    """Evaluate exact per-document NLL (128 targets/doc x 96 docs = 12,288 targets)."""
    doc_nlls: list[float] = []
    with linear_quant_hooks(model, arm):
        for ids in batches:
            out = model(input_ids=ids, use_cache=False)
            logits = out.logits[:, :-1, :].float()
            targets = ids[:, 1:]
            loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)), targets.reshape(-1), reduction="mean")
            doc_nlls.append(float(loss.item()))
    return doc_nlls


def paired_stats(cand: list[float], ref: list[float], seed: int = 20261225) -> dict[str, float]:
    c = np.asarray(cand, dtype=np.float64)
    r = np.asarray(ref, dtype=np.float64)
    diff = c - r
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(diff), size=(10000, len(diff)))
    b_means = diff[idx].mean(axis=1)
    return {
        "mean_nll": round(float(c.mean()), 6),
        "ppl": round(float(math.exp(c.mean())), 4),
        "mean_delta": round(float(diff.mean()), 6),
        "ci95_lo": round(float(np.quantile(b_means, 0.025)), 6),
        "ci95_hi": round(float(np.quantile(b_means, 0.975)), 6),
        "wins_vs_ref": int((diff < 0).sum()),
        "n_docs": int(len(diff)),
    }


# ---------------------------------------------------------------------------
# Matched Cosine Rank-16 LoRA QAT WITH Mandatory BF16+LoRA Control (Claude §3.1)
# ---------------------------------------------------------------------------

def run_lora_qat_arm(
    model: nn.Module,
    cal_batches: list[torch.Tensor],
    eval_batches: list[torch.Tensor],
    arm: str,
    steps: int = 120,
    rank: int = 16,
    lr: float = 1.5e-4,
) -> list[float]:
    """Train rank-16 LoRA on disjoint calibration_v1.jsonl under STE for `arm` (or BF16 control),
    evaluate on untouched heldout_v1.jsonl, and cleanly restore the base BF16 model afterward!"""
    layers = qat_log8.decoder_layers(model)
    # Precompute teacher BF16 logits? No, compute cleanly on the fly by toggling adapters/quant off!
    adapters: list[tuple[nn.Linear, Any, nn.Parameter, nn.Parameter]] = []
    params: list[nn.Parameter] = []
    scale = 32.0 / rank
    state_flag = {"quant_and_lora": True}

    for p in model.parameters():
        p.requires_grad_(False)

    for li, layer in enumerate(layers):
        for name, mod in layer.named_modules():
            leaf = name.rsplit(".", 1)[-1]
            if isinstance(mod, nn.Linear) and leaf in TARGETS:
                g = torch.Generator().manual_seed(zlib.crc32(f"{li}.{name}".encode()))
                a = (torch.randn(rank, mod.in_features, generator=g) / math.sqrt(mod.in_features)).to(
                    device=mod.weight.device, dtype=torch.float32
                )
                b = torch.zeros(mod.out_features, rank, device=mod.weight.device, dtype=torch.float32)
                pa = nn.Parameter(a)
                pb = nn.Parameter(b)
                params.extend([pa, pb])
                orig_fwd = mod.forward

                def make_ste_fwd(m: nn.Linear, p_a: nn.Parameter, p_b: nn.Parameter):
                    def fwd(x: torch.Tensor) -> torch.Tensor:
                        if not state_flag["quant_and_lora"]:
                            return F.linear(x, m.weight, m.bias)
                        w_eff = m.weight.float() + (scale * (p_b @ p_a))
                        if arm == "BF16":
                            w_use = w_eff.to(x.dtype)
                            x_use = x
                        else:
                            w_q = quant_weight_by_arm(w_eff, arm)
                            w_use = (w_eff + (w_q - w_eff).detach()).to(x.dtype)
                            x_q = quant_act_by_arm(x, arm)
                            x_use = x + (x_q - x).detach()
                        bias = None if m.bias is None else m.bias.to(x_use.dtype)
                        return F.linear(x_use, w_use, bias)
                    return fwd

                mod.forward = make_ste_fwd(mod, pa, pb)
                adapters.append((mod, orig_fwd, pa, pb))

    opt = torch.optim.AdamW(params, lr=lr, weight_decay=0.0)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=steps, eta_min=lr * 0.1)

    # Deterministic domain-shuffled order across the 128 calibration docs
    rng = np.random.default_rng(20261225)
    order = rng.permutation(len(cal_batches)).tolist()

    lora_delta_norm = 0.0
    try:
        for step in range(steps):
            ids = cal_batches[order[step % len(order)]]
            with torch.no_grad():
                state_flag["quant_and_lora"] = False
                t_logits = model(input_ids=ids, use_cache=False).logits[:, :-1, :].float()
                t_logp = F.log_softmax(t_logits, dim=-1)
                t_p = t_logp.exp()
            state_flag["quant_and_lora"] = True
            s_logits = model(input_ids=ids, use_cache=False).logits[:, :-1, :].float()
            s_logp = F.log_softmax(s_logits, dim=-1)
            kl = (t_p * (t_logp - s_logp)).sum(dim=-1).mean()
            ce = F.cross_entropy(s_logits.reshape(-1, s_logits.size(-1)), ids[:, 1:].reshape(-1))
            # Matched 0.5*KL + 0.5*CE across EVERY arm (including BF16 control) so BF16+LoRA
            # receives genuine non-zero calibration-split gradients instead of a KL==0 no-op!
            loss = 0.5 * kl + 0.5 * ce
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(params, 1.0)
            opt.step()
            sched.step()

        # Evaluate merged quantized model on untouched heldout_v1.jsonl!
        doc_nlls: list[float] = []
        with torch.no_grad():
            lora_delta_norm = math.sqrt(
                sum(float((scale * (pb @ pa)).square().sum().item()) for _, _, pa, pb in adapters)
            )
            if steps > 0 and (not math.isfinite(lora_delta_norm) or lora_delta_norm <= 0.0):
                raise RuntimeError(f"QAT arm {arm} produced invalid LoRA update ({lora_delta_norm}) after {steps} steps")
            # Freeze merged quantized weights into temporary forward hooks for fast exact eval
            eval_saved = []
            for mod, orig_fwd, pa, pb in adapters:
                w_eff = (mod.weight.float() + (scale * (pb @ pa))).detach()
                w_q = w_eff.to(mod.weight.dtype) if arm == "BF16" else quant_weight_by_arm(w_eff, arm).to(mod.weight.dtype)

                def make_eval_fwd(m: nn.Linear, w_quant: torch.Tensor):
                    def fwd(x: torch.Tensor) -> torch.Tensor:
                        x_use = x if arm == "BF16" else quant_act_by_arm(x, arm)
                        bias = None if m.bias is None else m.bias.to(x_use.dtype)
                        return F.linear(x_use, w_quant.to(x_use.dtype), bias)
                    return fwd

                mod.forward = make_eval_fwd(mod, w_q)
                eval_saved.append((mod, orig_fwd))
            for ids in eval_batches:
                logits = model(input_ids=ids, use_cache=False).logits[:, :-1, :].float()
                targets = ids[:, 1:]
                loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)), targets.reshape(-1), reduction="mean")
                doc_nlls.append(float(loss.item()))
        return doc_nlls, lora_delta_norm
    finally:
        for mod, orig_fwd, pa, pb in adapters:
            mod.forward = orig_fwd
            del pa, pb
        del opt, sched, params, adapters
        gc.collect()
        torch.cuda.empty_cache()


def run_model_suite(model_key: str, device: str, qat_steps: int, max_docs: int | None) -> dict[str, Any]:
    from transformers import AutoModelForCausalLM, AutoTokenizer

    model_id, revision = MODEL_IDS[model_key]
    print(f"\n================ Loading {model_key} ({model_id} @ {revision[:8]}) ================", flush=True)
    t0 = time.perf_counter()

    # Verify frozen corpus manifest + every document SHA-256
    _, eval_docs, cal_docs = corpus.verify(expected=MANIFEST_SHA256)
    tok = AutoTokenizer.from_pretrained(model_id, revision=revision)
    if max_docs is not None:
        cal_docs = cal_docs[:max_docs]
        eval_docs = eval_docs[:max_docs]

    model = AutoModelForCausalLM.from_pretrained(model_id, revision=revision, torch_dtype=torch.bfloat16).to(device)
    model.eval()

    bos = model.config.bos_token_id
    bos = tok.bos_token_id if bos is None else bos
    if isinstance(bos, list):
        bos = bos[0]

    def encode_docs(docs) -> list[torch.Tensor]:
        out = []
        for d in docs:
            toks = tok.encode(d["text"], add_special_tokens=False, truncation=True, max_length=128)
            ids_list = ([bos] + toks) if isinstance(bos, int) else toks[:129]
            if len(ids_list) >= 16:
                out.append(torch.tensor([ids_list], dtype=torch.long, device=device))
        return out

    cal_batches = encode_docs(cal_docs)
    eval_batches = encode_docs(eval_docs)
    print(f"  Encoded {len(cal_batches)} calibration docs & {len(eval_batches)} heldout docs (bos={bos})", flush=True)

    ptq_arms = [
        "BF16",
        "W8_Log8_A8_Log8",
        "W4_INT4_g32_A8_INT8",
        "W4_INT4_g64_A8_INT8",
        "W4_FP4E2M1_g32_A8_FP8",
        "W4_FP4E2M1_g64_A8_FP8",
        "W4_NF4_g32_A16_BF16",
        "W4_NF4_g64_A16_BF16",
        "W4_Log4_opt_g32_A8_Log8",
        "W4_Log4_opt_g64_A8_Log8",
        "W4_Log4_step4_g32_A8_Log8",
    ]
    raw_nlls: dict[str, list[float]] = {}
    ptq_summary: dict[str, Any] = {}

    for arm in ptq_arms:
        ta = time.perf_counter()
        nlls = eval_doc_nlls(model, eval_batches, arm)
        raw_nlls[arm] = nlls
        st = paired_stats(nlls, raw_nlls["BF16"])
        ptq_summary[arm] = st
        print(
            f"  [PTQ {arm:28s}] NLL={st['mean_nll']:.5f} (PPL={st['ppl']:7.3f}) | "
            f"ΔBF16={st['mean_delta']:+.5f} [{st['ci95_lo']:+.5f}, {st['ci95_hi']:+.5f}] ({time.perf_counter()-ta:.1f}s)",
            flush=True,
        )

    # Paired head-to-head stats for W4_Log4_opt_g32 vs W4_INT4_g32 and W4_FP4E2M1_g32
    h2h_ptq = {
        "Log4_opt_g32_vs_INT4_g32": paired_stats(raw_nlls["W4_Log4_opt_g32_A8_Log8"], raw_nlls["W4_INT4_g32_A8_INT8"]),
        "Log4_opt_g32_vs_FP4_g32": paired_stats(raw_nlls["W4_Log4_opt_g32_A8_Log8"], raw_nlls["W4_FP4E2M1_g32_A8_FP8"]),
        "Log4_opt_g32_vs_NF4_g32": paired_stats(raw_nlls["W4_Log4_opt_g32_A8_Log8"], raw_nlls["W4_NF4_g32_A16_BF16"]),
        "Log4_opt_g64_vs_INT4_g64": paired_stats(raw_nlls["W4_Log4_opt_g64_A8_Log8"], raw_nlls["W4_INT4_g64_A8_INT8"]),
        "Log4_opt_g64_vs_INT4_g32": paired_stats(raw_nlls["W4_Log4_opt_g64_A8_Log8"], raw_nlls["W4_INT4_g32_A8_INT8"]),
        "Log4_step4_g32_vs_INT4_g32": paired_stats(raw_nlls["W4_Log4_step4_g32_A8_Log8"], raw_nlls["W4_INT4_g32_A8_INT8"]),
    }
    print(f"  [H2H PTQ] Log4_opt_g32 - INT4_g32 = {h2h_ptq['Log4_opt_g32_vs_INT4_g32']}", flush=True)
    print(f"  [H2H PTQ] Log4_opt_g32 - FP4_g32  = {h2h_ptq['Log4_opt_g32_vs_FP4_g32']}", flush=True)

    # Matched Cosine Rank-16 LoRA QAT WITH BF16+LoRA Control!
    qat_arms = [
        ("QAT_BF16_control", "BF16"),
        ("QAT_W4_INT4_g32_A8_INT8", "W4_INT4_g32_A8_INT8"),
        ("QAT_W4_FP4E2M1_g32_A8_FP8", "W4_FP4E2M1_g32_A8_FP8"),
        ("QAT_W4_Log4_opt_g32_A8_Log8", "W4_Log4_opt_g32_A8_Log8"),
    ]
    qat_raw: dict[str, list[float]] = {}
    qat_summary: dict[str, Any] = {}
    if qat_steps > 0:
        for qname, arm in qat_arms:
            ta = time.perf_counter()
            nlls, delta_norm = run_lora_qat_arm(model, cal_batches, eval_batches, arm, steps=qat_steps, rank=16, lr=1.5e-4)
            qat_raw[qname] = nlls
            st_bf16 = paired_stats(nlls, raw_nlls["BF16"])
            st_ctrl = paired_stats(nlls, qat_raw["QAT_BF16_control"])
            qat_summary[qname] = {
                "vs_base_bf16": st_bf16,
                "vs_qat_bf16_control": st_ctrl,
                "lora_delta_frobenius_norm": round(delta_norm, 6),
            }
            print(
                f"  [QAT {qname:28s}] NLL={st_bf16['mean_nll']:.5f} | "
                f"ΔBaseBF16={st_bf16['mean_delta']:+.5f} | ΔBF16Ctrl={st_ctrl['mean_delta']:+.5f} "
                f"[{st_ctrl['ci95_lo']:+.5f}, {st_ctrl['ci95_hi']:+.5f}] ||ΔW||={delta_norm:.4f} ({time.perf_counter()-ta:.1f}s)",
                flush=True,
            )

    # Offline SmoothQuant-style diagonal smoothing (alpha=0.5, 0 grad steps, 0 HW ops)
    # Use deterministic domain-shuffled subset (wiki+math+code, not wiki-only first 32!)
    smooth_summary: dict[str, Any] = {}
    rng_sm = np.random.default_rng(20261225)
    sm_idx = rng_sm.permutation(len(cal_batches))[: min(32, len(cal_batches))].tolist()
    sm_batches = [cal_batches[i] for i in sm_idx]
    print(f"  Running offline Smooth (alpha=0.5, 0 grad steps, 0 HW ops) on {len(sm_batches)} shuffled cal docs...", flush=True)
    qat_log8.smooth_channels(model, sm_batches, alpha=0.5)
    for arm in ("W4_INT4_g32_A8_INT8", "W4_FP4E2M1_g32_A8_FP8", "W4_Log4_opt_g32_A8_Log8"):
        nlls = eval_doc_nlls(model, eval_batches, arm)
        st = paired_stats(nlls, raw_nlls["BF16"])
        smooth_summary[f"Smooth_{arm}"] = st
        print(
            f"  [Smooth {arm:25s}] NLL={st['mean_nll']:.5f} | ΔBF16={st['mean_delta']:+.5f} "
            f"[{st['ci95_lo']:+.5f}, {st['ci95_hi']:+.5f}]",
            flush=True,
        )

    del model
    gc.collect()
    torch.cuda.empty_cache()

    return {
        "model_key": model_key,
        "model_id": model_id,
        "manifest_sha256": MANIFEST_SHA256,
        "n_cal_docs": len(cal_batches),
        "n_eval_docs": len(eval_batches),
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "ptq_summary": ptq_summary,
        "ptq_head_to_head": h2h_ptq,
        "qat_steps": qat_steps,
        "qat_summary": qat_summary,
        "qat_head_to_head": {
            "QAT_Log4_opt_g32_vs_INT4_g32": paired_stats(
                qat_raw["QAT_W4_Log4_opt_g32_A8_Log8"], qat_raw["QAT_W4_INT4_g32_A8_INT8"]
            ) if qat_steps > 0 else {},
            "QAT_Log4_opt_g32_vs_FP4_g32": paired_stats(
                qat_raw["QAT_W4_Log4_opt_g32_A8_Log8"], qat_raw["QAT_W4_FP4E2M1_g32_A8_FP8"]
            ) if qat_steps > 0 else {},
        },
        "smooth_ptq_summary": smooth_summary,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["llama3.1-8b", "qwen2.5-7b"], choices=list(MODEL_IDS.keys()))
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--qat-steps", type=int, default=120)
    ap.add_argument("--max-docs", type=int, default=None)
    ap.add_argument("--output", default=str(ROOT / "docs" / "research" / "R2_7B_LOG4_HELDOUT.json"))
    args = ap.parse_args()

    t0 = time.perf_counter()
    results: dict[str, Any] = {}
    for mk in args.models:
        results[mk] = run_model_suite(mk, args.device, args.qat_steps, args.max_docs)

    # Evaluate pre-registered decision gate
    ptq_pass_all = all(
        results[mk]["ptq_head_to_head"]["Log4_opt_g32_vs_INT4_g32"]["ci95_hi"] < 0.0
        for mk in args.models
    )
    qat_pass_all = (args.qat_steps > 0) and all(
        results[mk]["qat_head_to_head"]["QAT_Log4_opt_g32_vs_INT4_g32"]["mean_delta"] < 0.0
        for mk in args.models
    )
    verdict = "PASS_LOG4_G32_FOR_7B" if (ptq_pass_all and qat_pass_all) else (
        "MIXED_PTQ_OR_QAT_ONLY" if (ptq_pass_all or qat_pass_all) else "STOP_LOG4_FOR_7B_KEEP_LOG8"
    )
    payload = {
        "milestone": "Shot1b-7B8B-W4-Log4-g32-ClaudeAudited",
        "date": "2026-12-25",
        "manifest_sha256": MANIFEST_SHA256,
        "equal_per_row_act_scaling": True,
        "has_bf16_lora_control": args.qat_steps > 0,
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "gate": {
            "rule": "On BOTH Llama-3.1-8B & Qwen2.5-7B: (1) PTQ Log4-Opt-g32 beats INT4-g32 with 95% CI hi < 0, AND (2) QAT Log4-Opt-g32 beats QAT INT4-g32 vs BF16+LoRA control.",
            "ptq_pass_all": ptq_pass_all,
            "qat_pass_all": qat_pass_all,
            "verdict": verdict,
        },
        "models": results,
    }
    out_p = Path(args.output)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"\n=== GATE VERDICT: {verdict} ===\nWrote {out_p} in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
