#!/usr/bin/env python3
"""Pre-registered GPU gap resolution suite (docs/research/GPU_GAPS_PREREGISTRATION.md).

Covers:
  1. Item 3a — Qwen2.5-7B GSM8K 7/50 root-cause isolation on gsm8k_diag_25.jsonl
     (1-factor toggles: bf16_eager, bf16_eager_fp32_attn, bf16_sdpa, bf16_eager_centered_keys).
  2. Item 3b — Qwen2.5-7B 300-problem paired GSM8K eval on gsm8k_300_v2.jsonl
     across BF16, BF16_sdpa, BF16+LoRA (CE), FP8-E4M3, SmoothQuant-INT8, Log8-center8,
     SmoothLog8, Log8-LoRA (CE), and Log8-LoRA (KL) on the working FP32-attention harness,
     with exact left-padded per-row first_tok_idx centering + mandatory 8-problem batch=1 vs
     batch=16 parity check + paired bootstrap 95% CIs + exact McNemar p-values.
  3. Item 4  — Matched 2-seed BF16+LoRA (CE) vs Log8-LoRA (CE) + Run-2 Log8-LoRA (KL)
     (+ BF16 evaluated on merged Log8-LoRA KL weights) on brand-new unseen fresh_v2.jsonl
     (96 docs / 12,288 targets) via exact bit-accurate integer eval_7b.Runner on BOTH
     Llama-3.1-8B and Qwen2.5-7B.
  4. Bonus 1 — Strictly causal BOS-safe center8 variants (center8_k1, center8_mucal) vs
     standard center8 on fresh_v2.jsonl via exact integer eval_7b.Runner.
  5. Bonus 2 — End-to-end calibration-NLL global alpha selector (alpha in {0.0, 0.25, 0.5, 0.75})
     chosen strictly on calibration_v1.jsonl -> exact integer eval on fresh_v2.jsonl.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import math
import sys
import time
import zlib
from contextlib import ExitStack, contextmanager
from pathlib import Path
from typing import Any

import numpy as np
import torch
from scipy.stats import binomtest
from torch.nn import functional as F

from experiments.eml_lm_scaling import r1_full_block_log8 as s
from . import backend, compare_baselines as cb, corpus, eval_7b, gate, qat_log8

CORPUS_DIR = Path(__file__).resolve().parent / "corpus"
MANIFEST_V2_PATH = CORPUS_DIR / "manifest_v2.json"
BOOT_SEED = 20261225
BOOT_DRAWS = 10000


# ---------------------------------------------------------------------------
# Frozen Split Loading & Fail-Closed SHA-256 Verification
# ---------------------------------------------------------------------------

def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_v2_splits() -> tuple[dict[str, Any], list[dict], list[dict], list[dict]]:
    manifest = json.loads(MANIFEST_V2_PATH.read_text())
    for fname, want in manifest["files"].items():
        p = CORPUS_DIR / fname
        got = _sha256(p)
        if got != want:
            raise eval_7b.IntegrityError(f"{fname} sha256 {got} != pinned {want}")
    fresh_v2 = [json.loads(l) for l in (CORPUS_DIR / "fresh_v2.jsonl").read_text().splitlines() if l.strip()]
    gsm_300 = [json.loads(l) for l in (CORPUS_DIR / "gsm8k_300_v2.jsonl").read_text().splitlines() if l.strip()]
    diag_25 = [json.loads(l) for l in (CORPUS_DIR / "gsm8k_diag_25.jsonl").read_text().splitlines() if l.strip()]
    return manifest, fresh_v2, gsm_300, diag_25


# ---------------------------------------------------------------------------
# Statistical Helpers (Paired Bootstrap CIs + Exact McNemar Test)
# ---------------------------------------------------------------------------

def paired_binary_stats(cand_ok: list[bool], ref_ok: list[bool], seed: int = BOOT_SEED) -> dict[str, Any]:
    c = np.asarray(cand_ok, dtype=np.float64)
    r = np.asarray(ref_ok, dtype=np.float64)
    assert len(c) == len(r) and len(c) > 0
    diff = c - r
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(diff), size=(BOOT_DRAWS, len(diff)))
    b_means = diff[idx].mean(axis=1)
    wins = int(((c == 1) & (r == 0)).sum())
    losses = int(((c == 0) & (r == 1)).sum())
    ties_ok = int(((c == 1) & (r == 1)).sum())
    ties_fail = int(((c == 0) & (r == 0)).sum())
    n_disc = wins + losses
    mcnemar_p = float(binomtest(wins, n_disc, 0.5).pvalue) if n_disc > 0 else 1.0
    return {
        "n": int(len(diff)),
        "cand_correct": int(c.sum()),
        "ref_correct": int(r.sum()),
        "delta_acc": round(float(diff.mean()), 6),
        "ci95": [round(float(np.quantile(b_means, 0.025)), 6), round(float(np.quantile(b_means, 0.975)), 6)],
        "wins": wins,
        "losses": losses,
        "ties_ok": ties_ok,
        "ties_fail": ties_fail,
        "mcnemar_p": round(mcnemar_p, 6),
    }


def paired_nll_contrast(docs: list[dict], cand_rows: list[dict], ref_rows: list[dict]) -> dict[str, Any]:
    """Stratified 20,000-draw paired bootstrap contrast (cand - ref) using gate.py's exact estimator."""
    built = []
    for i, d in enumerate(docs):
        built.append(
            dict(
                id=d["id"],
                domain=d["domain"],
                tokens=d["tokens"],
                scores={
                    "BF16": {k: ref_rows[i][k] for k in ("loss", "agree", "correct")},
                    "CAND": {k: cand_rows[i][k] for k in ("loss", "agree", "correct")},
                },
            )
        )
    domains = list(dict.fromkeys(d["domain"] for d in built))
    scores, _ = gate.summarize(built, ["BF16", "CAND"], domains)
    cand_s = scores["CAND"]
    per_dom = {}
    for dom in domains:
        sub = [d for d in built if d["domain"] == dom]
        d_scores, _ = gate.summarize(sub, ["BF16", "CAND"], [dom])
        v = d_scores["CAND"]["minus_BF16"]["nll"]
        per_dom[dom] = {
            "delta_nll": round(float(v["delta"]), 6),
            "ci95": [round(float(x), 6) for x in v["ci95"]],
        }
    return {
        "cand_nll": round(float(cand_s["nll"]), 6),
        "ref_nll": round(float(scores["BF16"]["nll"]), 6),
        "cand_ppl": round(float(cand_s["ppl"]), 4),
        "ref_ppl": round(float(scores["BF16"]["ppl"]), 4),
        "delta_nll": round(float(cand_s["minus_BF16"]["nll"]["delta"]), 6),
        "ci95": [round(float(x), 6) for x in cand_s["minus_BF16"]["nll"]["ci95"]],
        "domains": per_dom,
    }


# ---------------------------------------------------------------------------
# Attention & Quantization Hooks (Working FP32 Attention + Exact first_tok_idx)
# ---------------------------------------------------------------------------

def _center_keys_by_index(key: torch.Tensor, first_tok_idx: torch.Tensor | None) -> torch.Tensor:
    """Subtract each batch row's exact first real token key (handles left-padding cleanly)."""
    if first_tok_idx is None:
        return key - key[:, :, :1, :]
    b_idx = torch.arange(key.size(0), device=key.device)
    k0 = key[b_idx, :, first_tok_idx.to(key.device), :].unsqueeze(2)
    return key - k0


@contextmanager
def attention_override(model, mode: str, first_tok_state: dict[str, Any] | None = None):
    """Single-factor attention override for Item 3a diagnostics.

    mode in {"eager_bf16", "eager_fp32_attn", "sdpa_bf16", "eager_bf16_centered"}.
    """
    layers = qat_log8.decoder_layers(model)
    attn_module = sys.modules[type(layers[0].self_attn).__module__]
    orig_eager = attn_module.eager_attention_forward
    orig_impl = getattr(model.config, "_attn_implementation", "eager")

    if mode == "eager_bf16":
        model.config._attn_implementation = "eager"
        try:
            yield
        finally:
            model.config._attn_implementation = orig_impl
        return

    if mode == "sdpa_bf16":
        model.config._attn_implementation = "sdpa"
        try:
            yield
        finally:
            model.config._attn_implementation = orig_impl
        return

    model.config._attn_implementation = "eager"

    def wrapped_eager(module, query, key, value, attention_mask, scaling, dropout=0.0, **kw):
        idx = None if first_tok_state is None else first_tok_state.get("first_tok_idx")
        if mode == "eager_fp32_attn":
            q_dtype = query.dtype
            m_fp32 = None if attention_mask is None else attention_mask.float()
            out, weights = orig_eager(
                module, query.float(), key.float(), value.float(), m_fp32,
                scaling=scaling, dropout=dropout, **kw,
            )
            return out.to(q_dtype), weights
        if mode == "eager_bf16_centered":
            k_c = _center_keys_by_index(key, idx)
            return orig_eager(module, query, k_c, value, attention_mask, scaling=scaling, dropout=dropout, **kw)
        raise ValueError(mode)

    attn_module.eager_attention_forward = wrapped_eager
    try:
        yield
    finally:
        attn_module.eager_attention_forward = orig_eager
        model.config._attn_implementation = orig_impl


@contextmanager
def working_quant_hooks(model, fmt: str, first_tok_state: dict[str, Any] | None = None, fp32_attn: bool = True):
    """Full-block projection + post-RoPE attention quantization hooks on the working FP32-attention harness.

    fmt in {"bf16", "bf16_sdpa", "fp8_e4m3", "int8", "log8_center8"}.
    """
    if fmt == "bf16_sdpa":
        with attention_override(model, "sdpa_bf16", first_tok_state):
            yield
        return

    if fmt == "bf16":
        mode = "eager_fp32_attn" if fp32_attn else "eager_bf16"
        with attention_override(model, mode, first_tok_state):
            yield
        return

    qfn = {
        "fp8_e4m3": cb.fp8_e4m3_dequant,
        "int8": cb.int8_sym_dequant,
        "log8_center8": qat_log8.log8_dequant,
    }[fmt]

    layers = qat_log8.decoder_layers(model)
    patched = []
    for layer in layers:
        for _name, mod in layer.named_modules():
            if isinstance(mod, torch.nn.Linear):
                qw = qfn(mod.weight.data).to(mod.weight.dtype)

                def make_fwd(m, w_q):
                    def fwd(x):
                        qx = qfn(x).to(x.dtype)
                        b = None if m.bias is None else m.bias.to(x.dtype)
                        return F.linear(qx, w_q.to(x.dtype), b)
                    return fwd

                orig_fwd = mod.forward
                mod.forward = make_fwd(mod, qw)
                patched.append((mod, orig_fwd))

    attn_module = sys.modules[type(layers[0].self_attn).__module__]
    orig_eager = attn_module.eager_attention_forward
    orig_impl = getattr(model.config, "_attn_implementation", "eager")
    model.config._attn_implementation = "eager"

    def q_eager(module, query, key, value, attention_mask, scaling, dropout=0.0, **kw):
        idx = None if first_tok_state is None else first_tok_state.get("first_tok_idx")
        k_in = _center_keys_by_index(key, idx) if fmt == "log8_center8" else key
        qq = qfn(query)
        qk = qfn(k_in)
        qv = qfn(value)
        if fp32_attn:
            q_dtype = query.dtype
            m_fp32 = None if attention_mask is None else attention_mask.float()
            out, weights = orig_eager(
                module, qq.float(), qk.float(), qv.float(), m_fp32,
                scaling=scaling, dropout=dropout, **kw,
            )
            return out.to(q_dtype), weights
        return orig_eager(
            module, qq.to(query.dtype), qk.to(key.dtype), qv.to(value.dtype),
            attention_mask, scaling=scaling, dropout=dropout, **kw,
        )

    attn_module.eager_attention_forward = q_eager
    try:
        yield
    finally:
        attn_module.eager_attention_forward = orig_eager
        model.config._attn_implementation = orig_impl
        for mod, orig_fwd in patched:
            mod.forward = orig_fwd


# ---------------------------------------------------------------------------
# GSM8K Generation Helpers (Item 3a Single-Factor + Item 3b Batched 300)
# ---------------------------------------------------------------------------

@torch.inference_mode()
def run_gsm8k_diag_1factor(
    model, raw_tok, problems: list[dict], mode: str, device: str, max_new_tokens: int = 200
) -> dict[str, Any]:
    """Batch-1 greedy 4-shot generation under a single attention factor toggle (Item 3a)."""
    eos = raw_tok.eos_token_id
    correct = 0
    items = []
    sample_texts = []
    with attention_override(model, mode):
        for i, prob in enumerate(problems):
            prompt = cb.GSM8K_FEWSHOT + f"Question: {prob['question']}\nAnswer:"
            inp = raw_tok(prompt, return_tensors="pt").to(device)
            plen = inp["input_ids"].shape[1]
            out = model.generate(
                **inp,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                temperature=None,
                top_p=None,
                pad_token_id=eos,
                eos_token_id=eos,
            )
            gen_text = raw_tok.decode(out[0][plen:], skip_special_tokens=True)
            gen_clean = gen_text.split("\nQuestion:")[0].strip()
            pred = cb.extract_number(gen_clean)
            ok = cb.answers_equal(pred, prob["gold"])
            correct += int(ok)
            items.append(dict(id=prob["id"], gold=prob["gold"], pred=pred, ok=ok))
            if i < 5:
                sample_texts.append(dict(
                    id=prob["id"], gold=prob["gold"], pred=pred, ok=ok,
                    raw_text=gen_text[:1200], clean_text=gen_clean[:1200],
                ))
    return {
        "mode": mode,
        "correct": correct,
        "total": len(problems),
        "accuracy": round(correct / max(1, len(problems)), 6),
        "items": items,
        "first5_generations": sample_texts,
    }


@torch.inference_mode()
def run_gsm8k_batched(
    model, raw_tok, problems: list[dict], fmt: str, device: str,
    batch_size: int = 16, max_new_tokens: int = 200, fp32_attn: bool = True,
) -> dict[str, Any]:
    """Left-padded batched greedy 4-shot GSM8K generation with exact per-row first_tok_idx."""
    eos = raw_tok.eos_token_id
    orig_side = raw_tok.padding_side
    orig_pad = raw_tok.pad_token_id
    raw_tok.padding_side = "left"
    raw_tok.pad_token_id = eos

    first_tok_state: dict[str, Any] = {"first_tok_idx": None}
    correct = 0
    items = []
    t0 = time.perf_counter()
    try:
        with working_quant_hooks(model, fmt, first_tok_state=first_tok_state, fp32_attn=fp32_attn):
            for start in range(0, len(problems), batch_size):
                batch_probs = problems[start : start + batch_size]
                prompts = [cb.GSM8K_FEWSHOT + f"Question: {p['question']}\nAnswer:" for p in batch_probs]
                inp = raw_tok(prompts, return_tensors="pt", padding=True).to(device)
                # First real (non-pad) token index per row in the left-padded batch
                first_tok_state["first_tok_idx"] = inp["attention_mask"].argmax(dim=1)
                plen = inp["input_ids"].shape[1]
                out = model.generate(
                    **inp,
                    max_new_tokens=max_new_tokens,
                    do_sample=False,
                    temperature=None,
                    top_p=None,
                    pad_token_id=eos,
                    eos_token_id=eos,
                )
                for row_i, prob in enumerate(batch_probs):
                    gen_ids = out[row_i][plen:].tolist()
                    gen_text = raw_tok.decode(gen_ids, skip_special_tokens=True)
                    gen_clean = gen_text.split("\nQuestion:")[0].strip()
                    pred = cb.extract_number(gen_clean)
                    ok = cb.answers_equal(pred, prob["gold"])
                    correct += int(ok)
                    items.append(dict(id=prob["id"], gold=prob["gold"], pred=pred, ok=ok, gen_ids=gen_ids))
    finally:
        raw_tok.padding_side = orig_side
        raw_tok.pad_token_id = orig_pad

    return {
        "fmt": fmt,
        "batch_size": batch_size,
        "correct": correct,
        "total": len(problems),
        "accuracy": round(correct / max(1, len(problems)), 6),
        "seconds": round(time.perf_counter() - t0, 2),
        "items": items,
    }


# ---------------------------------------------------------------------------
# Strictly Causal BOS-Safe Center8 Subclasses for Exact Integer Block Eval
# ---------------------------------------------------------------------------

class Center8K1Block(s.Block):
    """Exact integer Log8 Block using strictly causal BOS-skipping key centering.

    For t == 0: causal mask zeroes all j > 0 so softmax([s_00]) = [1.0] identically
    independent of K[0] (verified bit-exact by causality test).
    For t >= 1: K[1] is strictly causal (1 <= t) and shifts all keys K[0..t] equally.
    """

    def attention(self, query, key, value):
        if key.size(-2) >= 2:
            key = key - key[..., 1:2, :]
        else:
            key = key - key[..., :1, :]
        return self._run_centered_attention(query, key, value)

    def _run_centered_attention(self, query, key, value):
        a, pa = self.encode(query)
        b, pb = self.encode(key)
        temp = round(s.ONE * math.log2(query.size(-1)) / 2)
        scores = s.drain(self.batched(a, b), pa + pb.transpose(-1, -2) - temp)
        logp = self.softmax(scores)
        v, pv = self.encode(value)
        p, pp = self.codes(logp + pv.transpose(-1, -2), torch.zeros_like(logp, dtype=torch.bool))
        return s.drain(self.batched(p, v.transpose(-1, -2)), pp)


class Center8MuCalBlock(Center8K1Block):
    """Exact integer Log8 Block using offline per-(layer, kv_head) calibration key mean mu_cal."""

    def __init__(self, dots, mode, cache, mu_cal_by_layer: list[torch.Tensor]):
        super().__init__(dots, mode, cache)
        self.mu_cal_by_layer = mu_cal_by_layer
        self._attn_idx = 0

    def forward(self, model, ids):
        self._attn_idx = 0
        return super().forward(model, ids)

    def attention(self, query, key, value):
        mu_f = self.mu_cal_by_layer[self._attn_idx]
        self._attn_idx += 1
        if key.size(1) != mu_f.size(1):
            assert key.size(1) % mu_f.size(1) == 0, f"GQA mismatch: key {key.size(1)} vs mu {mu_f.size(1)}"
            mu_f = mu_f.repeat_interleave(key.size(1) // mu_f.size(1), dim=1)
        mu_q = s.fixed(mu_f).to(device=key.device, dtype=key.dtype)
        return self._run_centered_attention(query, key - mu_q, value)


@torch.no_grad()
def estimate_post_rope_key_means(model, cal_batches: list[torch.Tensor]) -> list[torch.Tensor]:
    """Compute per-(layer, kv_head, 1, head_dim) post-RoPE key mean strictly on calibration_v1."""
    layers = qat_log8.decoder_layers(model)
    attn_module = sys.modules[type(layers[0].self_attn).__module__]
    orig_eager = attn_module.eager_attention_forward
    orig_impl = getattr(model.config, "_attn_implementation", "eager")
    model.config._attn_implementation = "eager"

    sums: list[torch.Tensor | None] = [None] * len(layers)
    counts: list[int] = [0] * len(layers)
    layer_idx_by_attn = {id(layer.self_attn): li for li, layer in enumerate(layers)}

    def tap_eager(module, query, key, value, attention_mask, scaling, dropout=0.0, **kw):
        li = layer_idx_by_attn[id(module)]
        kf = key.detach().float()
        # Exclude token 0 (BOS) from mean estimate so BOS outlier doesn't skew offline mean!
        k_body = kf[:, :, 1:, :] if kf.size(2) >= 2 else kf
        s_vec = k_body.sum(dim=(0, 2), keepdim=True).cpu()  # [1, H_kv, 1, D]
        n_tok = int(k_body.size(0) * k_body.size(2))
        sums[li] = s_vec if sums[li] is None else (sums[li] + s_vec)
        counts[li] += n_tok
        m_fp32 = None if attention_mask is None else attention_mask.float()
        out, weights = orig_eager(
            module, query.float(), key.float(), value.float(), m_fp32,
            scaling=scaling, dropout=dropout, **kw,
        )
        return out.to(query.dtype), weights

    attn_module.eager_attention_forward = tap_eager
    try:
        for ids in cal_batches:
            model(input_ids=ids, use_cache=False)
    finally:
        attn_module.eager_attention_forward = orig_eager
        model.config._attn_implementation = orig_impl

    means = []
    for li in range(len(layers)):
        assert sums[li] is not None and counts[li] > 0
        means.append(sums[li] / float(counts[li]))
    return means


def run_exact_custom_block(runner: eval_7b.Runner, ids: torch.Tensor, gold, block_factory, batch_size: int = 4):
    """Run exact integer custom Block subclass over ids in batches."""
    rows = []
    for start in range(0, len(ids), batch_size):
        batch = ids[start : start + batch_size]
        g = None if gold is None else gold[start : start + batch_size]
        with ExitStack() as stack:
            dots = stack.enter_context(runner.dots_context())
            if runner.backend != "cpp":
                stack.enter_context(backend.host_rotary(runner.model))
            blk = block_factory(dots, runner.cache)
            logits = blk.forward(runner.model, batch[:, :-1].to(runner.device))
        if len(blk.calls) != len(runner.layers) or set(blk.calls) != set(runner.layers):
            raise eval_7b.IntegrityError("incomplete projection coverage in custom block")
        rows.extend(eval_7b.measure(logits, batch, g))
    return rows


# ---------------------------------------------------------------------------
# Matched Seeded LoRA Training (BF16+LoRA Control vs Log8-LoRA CE vs Log8-LoRA KL)
# ---------------------------------------------------------------------------

class SeededLoRAWrapper:
    """Clean, seeded rank-r LoRA wrapper supporting BOTH BF16+LoRA (quant=False) and Log8-LoRA (quant=True).

    Uses FP32 attention math inside eager_attention_forward so BF16+LoRA on Qwen2.5-7B never suffers
    bfloat16 eager attention overflow during training.
    """

    def __init__(self, model, quant_enabled: bool, rank: int = 16, alpha: float = 32.0, seed: int = 0):
        self.model = model
        self.quant_enabled = quant_enabled
        self.rank = rank
        self.scale = alpha / rank
        self.seed = seed
        self.adapters_active = True
        self.patched: list[tuple[torch.nn.Linear, Any]] = []
        self.lora: dict[str, torch.nn.Linear] = {}

        for p in model.parameters():
            p.requires_grad_(False)
        for li, layer in enumerate(qat_log8.decoder_layers(model)):
            for name, mod in layer.named_modules():
                leaf = name.rsplit(".", 1)[-1]
                if isinstance(mod, torch.nn.Linear) and leaf in qat_log8.TARGETS:
                    full = f"model.layers.{li}.{name}"
                    seed_key = full if seed == 0 else f"seed{seed}:{full}"
                    g = torch.Generator().manual_seed(zlib.crc32(seed_key.encode()))
                    a = torch.randn(rank, mod.in_features, generator=g) / math.sqrt(mod.in_features)
                    mod.lora_A = torch.nn.Parameter(a.to(device=mod.weight.device, dtype=torch.float32))
                    mod.lora_B = torch.nn.Parameter(
                        torch.zeros(mod.out_features, rank, device=mod.weight.device, dtype=torch.float32)
                    )
                    self.lora[full] = mod
                    orig_fwd = mod.forward
                    mod.forward = lambda x, m=mod: self._linear(m, x)
                    self.patched.append((mod, orig_fwd))

        attn_module = sys.modules[type(qat_log8.decoder_layers(model)[0].self_attn).__module__]
        self.attn_module = attn_module
        self.orig_eager = attn_module.eager_attention_forward
        self.orig_impl = getattr(model.config, "_attn_implementation", "eager")
        model.config._attn_implementation = "eager"
        attn_module.eager_attention_forward = self._attention

    def _linear(self, mod, x):
        w = mod.weight.float()
        if self.adapters_active and hasattr(mod, "lora_A"):
            w = w + self.scale * (mod.lora_B @ mod.lora_A)
        if self.quant_enabled and self.adapters_active:
            w, x = qat_log8.ste(w), qat_log8.ste(x)
        bias = None if mod.bias is None else mod.bias.to(x.dtype)
        return F.linear(x, w.to(x.dtype), bias)

    def _attention(self, module, query, key, value, attention_mask, scaling, dropout=0.0, **kw):
        q_dtype = query.dtype
        if self.quant_enabled and self.adapters_active:
            key = key - key[:, :, :1, :]
            query, key, value = qat_log8.ste(query), qat_log8.ste(key), qat_log8.ste(value)
        m_fp32 = None if attention_mask is None else attention_mask.float()
        out, weights = self.orig_eager(
            module, query.float(), key.float(), value.float(), m_fp32,
            scaling=scaling, dropout=dropout, **kw,
        )
        return out.to(q_dtype), weights

    def parameters(self) -> list[torch.nn.Parameter]:
        return [p for m in self.lora.values() for p in (m.lora_A, m.lora_B)]

    @contextmanager
    def teacher(self):
        prev = self.adapters_active
        self.adapters_active = False
        try:
            yield
        finally:
            self.adapters_active = prev

    @torch.no_grad()
    def delta_frobenius_norm(self) -> float:
        return math.sqrt(
            sum(float((self.scale * (m.lora_B @ m.lora_A)).square().sum().item()) for m in self.lora.values())
        )

    @torch.no_grad()
    def export_lowrank_cpu(self) -> dict[str, tuple[torch.Tensor, torch.Tensor]]:
        """Export compact low-rank (A, B) factors on CPU (~150 MB vs ~15 GB full model copy)."""
        return {
            full: (mod.lora_A.detach().cpu().clone(), mod.lora_B.detach().cpu().clone())
            for full, mod in self.lora.items()
        }

    @torch.no_grad()
    def merge_into_model(self) -> float:
        norm = self.delta_frobenius_norm()
        for mod in self.lora.values():
            w = mod.weight.float() + self.scale * (mod.lora_B @ mod.lora_A)
            mod.weight.data.copy_(w.to(mod.weight.dtype))
        return norm

    def remove(self):
        self.attn_module.eager_attention_forward = self.orig_eager
        self.model.config._attn_implementation = self.orig_impl
        for mod, orig_fwd in self.patched:
            mod.forward = orig_fwd
            for attr in ("lora_A", "lora_B"):
                if hasattr(mod, attr):
                    delattr(mod, attr)


def train_lora_arm(
    model,
    cal_ids: torch.Tensor,
    quant_enabled: bool,
    kd: float,
    ce: float,
    steps: int,
    lr: float,
    rank: int,
    lora_alpha: float,
    batch_size: int,
    grad_accum: int,
    seed: int,
    smooth_alpha: float = 0.0,
) -> dict[str, Any]:
    """Train one LoRA arm in-place on `model` (caller restores base_state before calling) and merge."""
    t0 = time.perf_counter()
    perm = torch.randperm(len(cal_ids), generator=torch.Generator().manual_seed(seed))
    batches = list(cal_ids[perm].split(batch_size))

    if smooth_alpha > 0.0:
        qat_log8.smooth_channels(model, batches, alpha=smooth_alpha)

    wrap = SeededLoRAWrapper(model, quant_enabled=quant_enabled, rank=rank, alpha=lora_alpha, seed=seed)
    params = wrap.parameters()
    opt = torch.optim.AdamW(params, lr=lr, weight_decay=0.0)
    warmup = max(1, min(20, steps // 10))

    def lr_fn(step):
        if steps <= 1:
            return 1.0
        if step < warmup:
            return float(step + 1) / float(warmup)
        prog = float(step - warmup) / float(max(1, steps - warmup))
        return 0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * prog))

    sched = torch.optim.lr_scheduler.LambdaLR(opt, lr_fn)
    cursor = 0
    first_loss, last_loss = None, None
    try:
        for step in range(steps):
            opt.zero_grad(set_to_none=True)
            step_loss = 0.0
            for _ in range(grad_accum):
                ids = batches[cursor % len(batches)]
                cursor += 1
                s_logits = model(input_ids=ids, use_cache=False).logits.float()
                loss = torch.zeros((), device=s_logits.device, dtype=torch.float32)
                if kd > 0.0:
                    with torch.no_grad(), wrap.teacher():
                        t_logits = model(input_ids=ids, use_cache=False).logits.float()
                    loss = loss + kd * F.kl_div(
                        F.log_softmax(s_logits, -1), F.log_softmax(t_logits, -1),
                        log_target=True, reduction="batchmean",
                    ) / s_logits.size(1)
                if ce > 0.0:
                    loss = loss + ce * F.cross_entropy(
                        s_logits[:, :-1].reshape(-1, s_logits.size(-1)),
                        ids[:, 1:].reshape(-1),
                    )
                (loss / grad_accum).backward()
                step_loss += float(loss.item() / grad_accum)
            ok, _norm = qat_log8.finite_grads(params)
            if not ok:
                raise FloatingPointError(f"non-finite gradient at step {step}")
            torch.nn.utils.clip_grad_norm_(params, 1.0)
            opt.step()
            sched.step()
            if first_loss is None:
                first_loss = step_loss
            last_loss = step_loss
        lowrank_cpu = wrap.export_lowrank_cpu()
        delta_norm = wrap.merge_into_model()
        if steps > 0 and (not math.isfinite(delta_norm) or delta_norm <= 0.0):
            raise RuntimeError(f"LoRA training produced invalid weight update ({delta_norm}) — dead/NaN control guard")
    finally:
        wrap.remove()
        del opt, sched, params
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    return {
        "quant_enabled": quant_enabled,
        "kd": kd,
        "ce": ce,
        "steps": steps,
        "lr": lr,
        "rank": rank,
        "lora_alpha": lora_alpha,
        "grad_accum": grad_accum,
        "seed": seed,
        "smooth_alpha": smooth_alpha,
        "first_loss": round(float(first_loss or 0.0), 6),
        "last_loss": round(float(last_loss or 0.0), 6),
        "lora_delta_frobenius_norm": round(float(delta_norm), 6),
        "seconds": round(time.perf_counter() - t0, 2),
        "_lowrank_cpu": lowrank_cpu,
    }


@torch.no_grad()
def apply_lowrank_factors(
    model, lowrank_cpu: dict[str, tuple[torch.Tensor, torch.Tensor]], scale: float
) -> None:
    """Re-apply compact saved (A, B) LoRA factors in-place onto a restored/smoothed model."""
    for full, (a_cpu, b_cpu) in lowrank_cpu.items():
        mod = model.get_submodule(full)
        a = a_cpu.to(device=mod.weight.device, dtype=torch.float32)
        b = b_cpu.to(device=mod.weight.device, dtype=torch.float32)
        w = mod.weight.float() + scale * (b @ a)
        mod.weight.data.copy_(w.to(mod.weight.dtype))


def average_rows_across_seeds(row_lists: list[list[dict]]) -> list[dict]:
    """Average per-document (loss, agree, correct) across seeds for paired multi-seed bootstrap CIs."""
    n_seeds = len(row_lists)
    n_docs = len(row_lists[0])
    out = []
    for i in range(n_docs):
        out.append({
            "loss": float(sum(rl[i]["loss"] for rl in row_lists) / n_seeds),
            "agree": float(sum(rl[i]["agree"] for rl in row_lists) / n_seeds),
            "correct": float(sum(rl[i]["correct"] for rl in row_lists) / n_seeds),
        })
    return out


def compact_doc_rows(rows: list[dict]) -> list[dict[str, float]]:
    return [{"loss": round(float(r["loss"]), 6), "agree": float(r["agree"]), "correct": float(r["correct"])} for r in rows]


# ---------------------------------------------------------------------------
# Bonus 2: End-to-End Calibration-NLL Global Alpha Selector
# ---------------------------------------------------------------------------

@torch.inference_mode()
def select_global_alpha_cal_nll(
    model, base_state: dict[str, torch.Tensor], cal_batches_all: list[torch.Tensor],
    cal_eval_ids: torch.Tensor, device: str, grid=(0.0, 0.25, 0.5, 0.75),
) -> tuple[float, dict[str, float]]:
    """Score candidate global smoothing alphas strictly by end-to-end Log8 NLL on calibration_v1."""
    scores: dict[str, float] = {}
    best_a, best_nll = 0.0, float("inf")
    for a in grid:
        cb.restore_state(model, base_state, device)
        if a > 0.0:
            qat_log8.smooth_channels(model, cal_batches_all, alpha=a)
        losses = []
        with working_quant_hooks(model, "log8_center8", fp32_attn=True):
            for start in range(0, len(cal_eval_ids), 4):
                batch = cal_eval_ids[start : start + 4].to(device)
                logits = model(input_ids=batch[:, :-1], use_cache=False).logits.float()
                loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)), batch[:, 1:].reshape(-1))
                losses.append(float(loss.item()))
        mean_nll = float(np.mean(losses))
        scores[str(a)] = round(mean_nll, 6)
        if mean_nll < best_nll - 1e-12:
            best_nll, best_a = mean_nll, float(a)
    cb.restore_state(model, base_state, device)
    return best_a, scores


# ---------------------------------------------------------------------------
# Main Orchestration
# ---------------------------------------------------------------------------

def run_exact_spec(runner: eval_7b.Runner, spec_name: str, ids: torch.Tensor, gold, batch_size: int = 4):
    spec = eval_7b.parse(spec_name)
    rows = []
    for start in range(0, len(ids), batch_size):
        batch = ids[start : start + batch_size]
        g = None if gold is None else gold[start : start + batch_size]
        if spec["kind"] == "bf16":
            rows.extend(runner.bf16(batch))
        else:
            r, _ = runner.block(spec, batch, g)
            rows.extend(r)
    return rows


def run_model(
    model_key: str,
    device: str,
    seeds: list[int],
    lora_steps: int,
    lora_lr: float,
    grad_accum: int,
    gsm_batch_size: int,
    run_gsm_suite: bool,
    smoke: bool,
    checkpoint_path: Path | None = None,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    if smoke:
        from . import tiny
        fam = "llama" if "llama" in model_key else "qwen2"
        model, tok = tiny.model(fam, seed=0).to(device), tiny.Tokenizer()
        info = dict(model=f"tiny-{fam}", revision=f"tiny-{fam}-seed0")
        cal_raw = tiny.documents(4, seed=1)
        fresh_raw = tiny.documents(4, seed=2)
        seq_nll, cal_seq = 24, 24
        diag_25, gsm_300 = [], []
        manifest_v2 = {"version": "SMOKE"}
    else:
        _, _, cal_raw = corpus.verify()
        manifest_v2, fresh_raw, gsm_300, diag_25 = load_v2_splits()
        model, tok, info = eval_7b.load_model(model_key)
        model.to(device)
        seq_nll, cal_seq = 128, 256

    fresh_docs, fresh_ids = corpus.openings(tok, fresh_raw, seq_nll)
    cal_ids = qat_log8.windows(tok, cal_raw, cal_seq).to(device)
    cal_batches = list(cal_ids.split(4))
    # Domain-shuffled 32-doc calibration subset (covers wiki+math+code, not wiki-only first 32!)
    shuf_perm = torch.randperm(len(cal_ids), generator=torch.Generator().manual_seed(0))
    cal_eval_ids = cal_ids[shuf_perm[: (2 if smoke else min(32, len(cal_ids)))]]
    base_state = cb.clone_state(model)

    runner = eval_7b.Runner(
        model, device, "torch" if device != "cpu" else "cpp",
        compile=(device != "cpu"), offload="resident",
    )
    smooth_alpha_lora = 0.5 if "qwen" in model_key else 0.0

    out: dict[str, Any] = {
        "model_key": model_key,
        "model": info["model"],
        "revision": info["revision"],
        "smooth_alpha_lora": smooth_alpha_lora,
        "n_fresh_v2_docs": len(fresh_docs),
        "n_fresh_v2_targets": int(sum(d["tokens"] for d in fresh_docs)),
        "fresh_v2_doc_ids": [{"id": d["id"], "domain": d["domain"], "tokens": d["tokens"]} for d in fresh_docs],
        "doc_losses_fresh_v2": {},
    }

    def save_checkpoint(stage: str) -> None:
        if checkpoint_path is not None:
            checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
            out["last_completed_stage"] = stage
            out["elapsed_s"] = round(time.perf_counter() - t0, 2)
            checkpoint_path.write_text(json.dumps(out, indent=2) + "\n")

    # --- 1. Exact Integer Baselines + Bonus 1 (BOS-Safe Center8) on fresh_v2 ---
    print(f"\n[{model_key}] === 1. Baselines + BOS-Safe Center8 on fresh_v2 ({len(fresh_docs)} docs) ===", flush=True)
    rows: dict[str, list[dict]] = {}
    rows["BF16"] = run_exact_spec(runner, "BF16", fresh_ids, None)
    gold = [r["pred"] for r in rows["BF16"]]
    rows["center8"] = run_exact_spec(runner, "center8", fresh_ids, gold)
    rows["center8_k1"] = run_exact_custom_block(
        runner, fresh_ids, gold, lambda dots, cache: Center8K1Block(dots, "center8", cache)
    )
    mu_cal = estimate_post_rope_key_means(model, cal_batches)
    rows["center8_mucal"] = run_exact_custom_block(
        runner, fresh_ids, gold, lambda dots, cache: Center8MuCalBlock(dots, "center8", cache, mu_cal)
    )
    for k_row in ("BF16", "center8", "center8_k1", "center8_mucal"):
        out["doc_losses_fresh_v2"][k_row] = compact_doc_rows(rows[k_row])
    out["bos_safe_center8"] = {
        "center8_vs_BF16": paired_nll_contrast(fresh_docs, rows["center8"], rows["BF16"]),
        "center8_k1_vs_BF16": paired_nll_contrast(fresh_docs, rows["center8_k1"], rows["BF16"]),
        "center8_mucal_vs_BF16": paired_nll_contrast(fresh_docs, rows["center8_mucal"], rows["BF16"]),
        "center8_k1_minus_center8": paired_nll_contrast(fresh_docs, rows["center8_k1"], rows["center8"]),
        "center8_mucal_minus_center8": paired_nll_contrast(fresh_docs, rows["center8_mucal"], rows["center8"]),
    }
    print(
        f"[{model_key}] BOS-safe Δ vs BF16: center8={out['bos_safe_center8']['center8_vs_BF16']['delta_nll']:+.5f}, "
        f"k1={out['bos_safe_center8']['center8_k1_vs_BF16']['delta_nll']:+.5f}, "
        f"mucal={out['bos_safe_center8']['center8_mucal_vs_BF16']['delta_nll']:+.5f}",
        flush=True,
    )
    save_checkpoint("bos_safe_center8")

    # --- 2. Bonus 2: End-to-End Calibration-NLL Global Alpha Selector ---
    print(f"[{model_key}] === 2. Calibration-NLL Global Alpha Selector ===", flush=True)
    alpha_star, cal_alpha_scores = select_global_alpha_cal_nll(model, base_state, cal_batches, cal_eval_ids, device)
    cb.restore_state(model, base_state, device)
    if alpha_star > 0.0:
        qat_log8.smooth_channels(model, cal_batches, alpha=alpha_star)
    runner.cache.clear()
    rows["SmoothLog8_calNLL_alpha"] = run_exact_spec(runner, "center8", fresh_ids, gold)
    out["doc_losses_fresh_v2"]["SmoothLog8_calNLL_alpha"] = compact_doc_rows(rows["SmoothLog8_calNLL_alpha"])
    out["cal_nll_alpha_selector"] = {
        "candidate_grid": [0.0, 0.25, 0.5, 0.75],
        "calibration_nll_scores": cal_alpha_scores,
        "selected_alpha": alpha_star,
        "vs_BF16": paired_nll_contrast(fresh_docs, rows["SmoothLog8_calNLL_alpha"], rows["BF16"]),
        "minus_center8": paired_nll_contrast(fresh_docs, rows["SmoothLog8_calNLL_alpha"], rows["center8"]),
    }
    print(
        f"[{model_key}] cal-NLL selected alpha*={alpha_star} (scores={cal_alpha_scores}) -> "
        f"fresh_v2 ΔBF16={out['cal_nll_alpha_selector']['vs_BF16']['delta_nll']:+.5f}",
        flush=True,
    )
    save_checkpoint("cal_nll_alpha_selector")

    # --- 3. Item 4: Matched 2-Seed BF16+LoRA (CE) vs Log8-LoRA (CE) & Log8-LoRA (KL) on fresh_v2 ---
    print(f"[{model_key}] === 3. Item 4: Matched BF16+LoRA vs Log8-LoRA (seeds={seeds}, smooth_alpha={smooth_alpha_lora}) on fresh_v2 ===", flush=True)
    seed_results: dict[str, Any] = {}
    saved_seed0_lowrank: dict[str, tuple[float, dict[str, tuple[torch.Tensor, torch.Tensor]]]] = {}
    seed_row_buckets: dict[str, list[list[dict]]] = {
        "BF16_LoRA_CE": [],
        "Log8_LoRA_CE": [],
        "BF16_on_Log8_LoRA_CE": [],
        "Log8_LoRA_KL": [],
        "BF16_on_Log8_LoRA_KL": [],
    }

    for seed in seeds:
        print(f"[{model_key}] -- Seed {seed}: training BF16+LoRA (CE, smooth_alpha={smooth_alpha_lora}) --", flush=True)
        cb.restore_state(model, base_state, device)
        meta_bf16_ce = train_lora_arm(
            model, cal_ids, quant_enabled=False, kd=0.0, ce=1.0,
            steps=lora_steps, lr=lora_lr, rank=16, lora_alpha=32.0,
            batch_size=4, grad_accum=grad_accum, seed=seed, smooth_alpha=smooth_alpha_lora,
        )
        lr_bf16_ce = meta_bf16_ce.pop("_lowrank_cpu")
        runner.cache.clear()
        r_bf16_ce = run_exact_spec(runner, "BF16", fresh_ids, None)
        if seed == seeds[0] and run_gsm_suite:
            saved_seed0_lowrank["BF16+LoRA_CE"] = (smooth_alpha_lora, lr_bf16_ce)
        del lr_bf16_ce

        print(f"[{model_key}] -- Seed {seed}: training Log8-LoRA (CE, smooth_alpha={smooth_alpha_lora}) --", flush=True)
        cb.restore_state(model, base_state, device)
        meta_log8_ce = train_lora_arm(
            model, cal_ids, quant_enabled=True, kd=0.0, ce=1.0,
            steps=lora_steps, lr=lora_lr, rank=16, lora_alpha=32.0,
            batch_size=4, grad_accum=grad_accum, seed=seed, smooth_alpha=smooth_alpha_lora,
        )
        lr_log8_ce = meta_log8_ce.pop("_lowrank_cpu")
        runner.cache.clear()
        r_log8_ce = run_exact_spec(runner, "center8", fresh_ids, gold)
        r_bf16_on_log8_ce = run_exact_spec(runner, "BF16", fresh_ids, None)
        if seed == seeds[0] and run_gsm_suite:
            saved_seed0_lowrank["Log8-LoRA_CE"] = (smooth_alpha_lora, lr_log8_ce)
        del lr_log8_ce

        print(f"[{model_key}] -- Seed {seed}: training Log8-LoRA (KL, smooth_alpha={smooth_alpha_lora}) --", flush=True)
        cb.restore_state(model, base_state, device)
        meta_log8_kl = train_lora_arm(
            model, cal_ids, quant_enabled=True, kd=1.0, ce=0.0,
            steps=lora_steps, lr=lora_lr, rank=16, lora_alpha=32.0,
            batch_size=4, grad_accum=grad_accum, seed=seed, smooth_alpha=smooth_alpha_lora,
        )
        lr_log8_kl = meta_log8_kl.pop("_lowrank_cpu")
        runner.cache.clear()
        r_log8_kl = run_exact_spec(runner, "center8", fresh_ids, gold)
        r_bf16_on_log8_kl = run_exact_spec(runner, "BF16", fresh_ids, None)
        if seed == seeds[0] and run_gsm_suite:
            saved_seed0_lowrank["Log8-LoRA_KL"] = (smooth_alpha_lora, lr_log8_kl)
        del lr_log8_kl

        seed_row_buckets["BF16_LoRA_CE"].append(r_bf16_ce)
        seed_row_buckets["Log8_LoRA_CE"].append(r_log8_ce)
        seed_row_buckets["BF16_on_Log8_LoRA_CE"].append(r_bf16_on_log8_ce)
        seed_row_buckets["Log8_LoRA_KL"].append(r_log8_kl)
        seed_row_buckets["BF16_on_Log8_LoRA_KL"].append(r_bf16_on_log8_kl)

        out["doc_losses_fresh_v2"][f"seed{seed}_BF16_LoRA_CE"] = compact_doc_rows(r_bf16_ce)
        out["doc_losses_fresh_v2"][f"seed{seed}_Log8_LoRA_CE"] = compact_doc_rows(r_log8_ce)
        out["doc_losses_fresh_v2"][f"seed{seed}_BF16_on_Log8_LoRA_CE"] = compact_doc_rows(r_bf16_on_log8_ce)
        out["doc_losses_fresh_v2"][f"seed{seed}_Log8_LoRA_KL"] = compact_doc_rows(r_log8_kl)
        out["doc_losses_fresh_v2"][f"seed{seed}_BF16_on_Log8_LoRA_KL"] = compact_doc_rows(r_bf16_on_log8_kl)

        sr = {
            "train_meta": {
                "BF16_LoRA_CE": meta_bf16_ce,
                "Log8_LoRA_CE": meta_log8_ce,
                "Log8_LoRA_KL": meta_log8_kl,
            },
            "BF16_LoRA_CE_vs_BF16": paired_nll_contrast(fresh_docs, r_bf16_ce, rows["BF16"]),
            "Log8_LoRA_CE_vs_BF16": paired_nll_contrast(fresh_docs, r_log8_ce, rows["BF16"]),
            "Log8_LoRA_CE_minus_BF16_LoRA_CE": paired_nll_contrast(fresh_docs, r_log8_ce, r_bf16_ce),
            "Log8_LoRA_CE_pure_quant_gap": paired_nll_contrast(fresh_docs, r_log8_ce, r_bf16_on_log8_ce),
            "Log8_LoRA_KL_vs_BF16": paired_nll_contrast(fresh_docs, r_log8_kl, rows["BF16"]),
            "BF16_on_Log8_LoRA_KL_vs_BF16": paired_nll_contrast(fresh_docs, r_bf16_on_log8_kl, rows["BF16"]),
            "Log8_LoRA_KL_pure_quant_gap": paired_nll_contrast(fresh_docs, r_log8_kl, r_bf16_on_log8_kl),
            "Log8_LoRA_KL_minus_BF16_LoRA_CE": paired_nll_contrast(fresh_docs, r_log8_kl, r_bf16_ce),
        }
        seed_results[f"seed_{seed}"] = sr
        print(
            f"[{model_key}] Seed {seed} fresh_v2: "
            f"BF16+LoRA(CE) ΔBF16={sr['BF16_LoRA_CE_vs_BF16']['delta_nll']:+.5f} | "
            f"Log8-LoRA(CE)-BF16+LoRA(CE)={sr['Log8_LoRA_CE_minus_BF16_LoRA_CE']['delta_nll']:+.5f} "
            f"{sr['Log8_LoRA_CE_minus_BF16_LoRA_CE']['ci95']} | "
            f"Log8-LoRA(KL) ΔBF16={sr['Log8_LoRA_KL_vs_BF16']['delta_nll']:+.5f} "
            f"(drift={sr['BF16_on_Log8_LoRA_KL_vs_BF16']['delta_nll']:+.5f}, "
            f"quant={sr['Log8_LoRA_KL_pure_quant_gap']['delta_nll']:+.5f})",
            flush=True,
        )
        out["lora_control_fresh_v2"] = {"seeds": seeds, "per_seed": seed_results}
        save_checkpoint(f"lora_seed_{seed}")

    # Exact multi-seed paired contrasts with stratified 95% CIs and per-domain breakdowns
    avg_bf16_ce = average_rows_across_seeds(seed_row_buckets["BF16_LoRA_CE"])
    avg_log8_ce = average_rows_across_seeds(seed_row_buckets["Log8_LoRA_CE"])
    avg_bf16_on_log8_ce = average_rows_across_seeds(seed_row_buckets["BF16_on_Log8_LoRA_CE"])
    avg_log8_kl = average_rows_across_seeds(seed_row_buckets["Log8_LoRA_KL"])
    avg_bf16_on_log8_kl = average_rows_across_seeds(seed_row_buckets["BF16_on_Log8_LoRA_KL"])

    out["lora_control_fresh_v2"] = {
        "seeds": seeds,
        "per_seed": seed_results,
        "seed_mean_paired": {
            "BF16_LoRA_CE_vs_BF16": paired_nll_contrast(fresh_docs, avg_bf16_ce, rows["BF16"]),
            "Log8_LoRA_CE_vs_BF16": paired_nll_contrast(fresh_docs, avg_log8_ce, rows["BF16"]),
            "Log8_LoRA_CE_minus_BF16_LoRA_CE": paired_nll_contrast(fresh_docs, avg_log8_ce, avg_bf16_ce),
            "Log8_LoRA_CE_pure_quant_gap": paired_nll_contrast(fresh_docs, avg_log8_ce, avg_bf16_on_log8_ce),
            "Log8_LoRA_KL_vs_BF16": paired_nll_contrast(fresh_docs, avg_log8_kl, rows["BF16"]),
            "BF16_on_Log8_LoRA_KL_vs_BF16": paired_nll_contrast(fresh_docs, avg_bf16_on_log8_kl, rows["BF16"]),
            "Log8_LoRA_KL_pure_quant_gap": paired_nll_contrast(fresh_docs, avg_log8_kl, avg_bf16_on_log8_kl),
            "Log8_LoRA_KL_minus_BF16_LoRA_CE": paired_nll_contrast(fresh_docs, avg_log8_kl, avg_bf16_ce),
        },
    }
    save_checkpoint("lora_all_seeds")

    # --- 4. Item 3a & Item 3b: Qwen2.5-7B GSM8K Root-Cause + 300-Problem Paired Eval ---
    if run_gsm_suite and not smoke:
        raw_tok = tok.tokenizer
        cb.restore_state(model, base_state, device)
        runner.cache.clear()

        print(f"\n[{model_key}] === 4a. Item 3a: GSM8K 1-Factor Root-Cause Diagnostic ({len(diag_25)} problems) ===", flush=True)
        diag_out = {}
        for mode in ("eager_bf16", "eager_fp32_attn", "sdpa_bf16", "eager_bf16_centered"):
            res = run_gsm8k_diag_1factor(model, raw_tok, diag_25, mode, device)
            diag_out[mode] = res
            print(f"[{model_key}] Diag {mode:20s}: {res['correct']}/{res['total']} ({res['accuracy']*100:.1f}%)", flush=True)
        out["gsm8k_diag_25"] = diag_out
        save_checkpoint("gsm8k_diag_25")

        # Fail closed if the FP32 working reference itself collapsed!
        if diag_out["eager_fp32_attn"]["accuracy"] < 0.70:
            raise RuntimeError(
                f"Working reference eager_fp32_attn collapsed on gsm8k_diag_25 "
                f"({diag_out['eager_fp32_attn']['correct']}/25); aborting 300-problem sweep."
            )

        n_par = max(16, gsm_batch_size)
        print(f"\n[{model_key}] === 4b. Left-Padded Batch Parity Gate ({n_par} problems, batch=1 vs batch={gsm_batch_size}) ===", flush=True)
        parity_probs = gsm_300[:n_par]
        parity_report = {}
        for pfmt in ("bf16", "log8_center8"):
            r1 = run_gsm8k_batched(model, raw_tok, parity_probs, pfmt, device, batch_size=1, fp32_attn=True)
            rb = run_gsm8k_batched(model, raw_tok, parity_probs, pfmt, device, batch_size=gsm_batch_size, fp32_attn=True)
            pred_match = sum(a["pred"] == b["pred"] for a, b in zip(r1["items"], rb["items"]))
            ok_match = sum(a["ok"] == b["ok"] for a, b in zip(r1["items"], rb["items"]))
            seq_match = sum(a["gen_ids"] == b["gen_ids"] for a, b in zip(r1["items"], rb["items"]))
            tok_total = sum(max(len(a["gen_ids"]), len(b["gen_ids"])) for a, b in zip(r1["items"], rb["items"]))
            tok_same = sum(
                sum(x == y for x, y in zip(a["gen_ids"], b["gen_ids"]))
                for a, b in zip(r1["items"], rb["items"])
            )
            parity_report[pfmt] = {
                "n_problems": n_par,
                "batch1_correct": r1["correct"],
                "batchN_correct": rb["correct"],
                "pred_exact_matches": pred_match,
                "ok_exact_matches": ok_match,
                "seq_exact_matches": seq_match,
                "token_exact_rate": round(tok_same / max(1, tok_total), 6),
            }
            print(
                f"[{model_key}] Parity {pfmt:14s}: b1={r1['correct']}/{n_par} vs b{gsm_batch_size}={rb['correct']}/{n_par} "
                f"(ok_match={ok_match}/{n_par}, pred_match={pred_match}/{n_par}, tok_rate={parity_report[pfmt]['token_exact_rate']:.4f})",
                flush=True,
            )
            if ok_match < (n_par - 1) or abs(r1["correct"] - rb["correct"]) > 1:
                out["gsm8k_batch_parity_gate"] = {"passed": False, "checks": parity_report}
                save_checkpoint("gsm8k_parity_failed")
                raise RuntimeError(
                    f"Batch parity gate FAILED on {pfmt}: ok_match={ok_match}/{n_par}, "
                    f"b1={r1['correct']} vs b{gsm_batch_size}={rb['correct']}"
                )
        out["gsm8k_batch_parity_gate"] = {"passed": True, "used_batch_size": gsm_batch_size, "checks": parity_report}
        save_checkpoint("gsm8k_parity_passed")

        print(f"\n[{model_key}] === 4c. Item 3b: 300-Problem Paired GSM8K Eval (batch_size={gsm_batch_size}) ===", flush=True)
        gsm_runs: dict[str, dict[str, Any]] = {}

        def _strip_ids(res_dict: dict[str, Any]) -> dict[str, Any]:
            return {
                **{k: v for k, v in res_dict.items() if k != "items"},
                "items": [{k: v for k, v in it.items() if k != "gen_ids"} for it in res_dict["items"]],
            }

        # Base-weight formats
        cb.restore_state(model, base_state, device)
        for label, fmt in (
            ("BF16", "bf16"),
            ("BF16_sdpa", "bf16_sdpa"),
            ("FP8-E4M3", "fp8_e4m3"),
            ("Log8-center8", "log8_center8"),
        ):
            r = _strip_ids(run_gsm8k_batched(model, raw_tok, gsm_300, fmt, device, batch_size=gsm_batch_size, fp32_attn=True))
            gsm_runs[label] = r
            print(f"[{model_key}] GSM8K-300 {label:18s}: {r['correct']}/300 ({r['accuracy']*100:.2f}%) [{r['seconds']:.1f}s]", flush=True)

        # Offline smoothed (alpha=0.5) formats
        cb.restore_state(model, base_state, device)
        qat_log8.smooth_channels(model, cal_batches, alpha=0.5)
        for label, fmt in (
            ("SmoothQuant-INT8", "int8"),
            ("SmoothLog8", "log8_center8"),
        ):
            r = _strip_ids(run_gsm8k_batched(model, raw_tok, gsm_300, fmt, device, batch_size=gsm_batch_size, fp32_attn=True))
            gsm_runs[label] = r
            print(f"[{model_key}] GSM8K-300 {label:18s}: {r['correct']}/300 ({r['accuracy']*100:.2f}%) [{r['seconds']:.1f}s]", flush=True)

        # Seed-0 trained LoRA arms reconstructed cleanly from compact ~150 MB low-rank factors!
        perm0 = torch.randperm(len(cal_ids), generator=torch.Generator().manual_seed(seeds[0]))
        batches0 = list(cal_ids[perm0].split(4))
        for label, state_key, fmt in (
            ("BF16+LoRA_CE", "BF16+LoRA_CE", "bf16"),
            ("Log8-LoRA_CE", "Log8-LoRA_CE", "log8_center8"),
            ("Log8-LoRA_KL", "Log8-LoRA_KL", "log8_center8"),
        ):
            sm_a, lr_factors = saved_seed0_lowrank[state_key]
            cb.restore_state(model, base_state, device)
            if sm_a > 0.0:
                qat_log8.smooth_channels(model, batches0, alpha=sm_a)
            apply_lowrank_factors(model, lr_factors, scale=32.0 / 16.0)
            r = _strip_ids(run_gsm8k_batched(model, raw_tok, gsm_300, fmt, device, batch_size=gsm_batch_size, fp32_attn=True))
            gsm_runs[label] = r
            print(f"[{model_key}] GSM8K-300 {label:18s}: {r['correct']}/300 ({r['accuracy']*100:.2f}%) [{r['seconds']:.1f}s]", flush=True)

        bf16_ok = [x["ok"] for x in gsm_runs["BF16"]["items"]]
        bf16_lora_ok = [x["ok"] for x in gsm_runs["BF16+LoRA_CE"]["items"]]
        summary_300 = {}
        for label, r in gsm_runs.items():
            ok_vec = [x["ok"] for x in r["items"]]
            summary_300[label] = {
                "correct": r["correct"],
                "total": r["total"],
                "accuracy": r["accuracy"],
                "seconds": r["seconds"],
                "vs_BF16": paired_binary_stats(ok_vec, bf16_ok),
                "vs_BF16_LoRA_CE": paired_binary_stats(ok_vec, bf16_lora_ok),
            }
        out["gsm8k_300_paired"] = {
            "summary": summary_300,
            "items": {k: v["items"] for k, v in gsm_runs.items()},
        }
        save_checkpoint("gsm8k_300_paired")

    del model, base_state, saved_seed0_lowrank
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    out["elapsed_s"] = round(time.perf_counter() - t0, 2)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--models", nargs="+", default=["qwen2.5-7b", "llama3.1-8b"])
    ap.add_argument("--gsm-models", nargs="+", default=["qwen2.5-7b"],
                    help="models on which to run the GSM8K diag-25 + 300-problem paired suite")
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1])
    ap.add_argument("--lora-steps", type=int, default=120)
    ap.add_argument("--lora-lr", type=float, default=5e-5)
    ap.add_argument("--grad-accum", type=int, default=4)
    ap.add_argument("--gsm-batch-size", type=int, default=16)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args(argv)

    t0 = time.perf_counter()
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.set_float32_matmul_precision("highest")

    # Mandatory bit-exact CUDA selftest before any real run
    selftest_report = None
    if not args.smoke and args.device != "cpu":
        print("[GAPS] Running mandatory bit-exact CUDA selftest...", flush=True)
        selftest_report = eval_7b.selftest(args.device, compile=True)
        print("[GAPS] Selftest PASS:", selftest_report, flush=True)

    manifest_v2 = {"version": "SMOKE"} if args.smoke else json.loads(MANIFEST_V2_PATH.read_text())
    results = {}
    for mk in args.models:
        results[mk] = run_model(
            model_key=mk,
            device=args.device,
            seeds=args.seeds if not args.smoke else [0],
            lora_steps=2 if args.smoke else args.lora_steps,
            lora_lr=args.lora_lr,
            grad_accum=1 if args.smoke else args.grad_accum,
            gsm_batch_size=args.gsm_batch_size,
            run_gsm_suite=(mk in args.gsm_models),
            smoke=args.smoke,
            checkpoint_path=args.output.with_name(f"{args.output.stem}.{mk}.ckpt.json"),
        )

    payload = {
        "grade": "SMOKE_SYNTHETIC" if args.smoke else "HELDOUT_REAL",
        "preregistration": "docs/research/GPU_GAPS_PREREGISTRATION.md",
        "manifest_v1_sha256": corpus.MANIFEST_SHA256,
        "manifest_v2": manifest_v2,
        "cuda_selftest": selftest_report,
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "models": results,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"\n[GAPS] WROTE {args.output} ({payload['elapsed_s']}s)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
