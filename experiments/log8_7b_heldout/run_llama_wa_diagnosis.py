"""Llama-3.1-8B Weight-vs-Activation Log8 Loss Diagnosis (Float-Hook Path).

Implements docs/research/LLAMA_WA_DIAGNOSIS_PREREGISTRATION.md:
  - Reuses AblatedBlock / hooks_equiv from run_block_gap_ablation.py, qat_log8.log8_dequant,
    qat_log8.smooth_channels, qat_log8.smooth_final_head, and run_centered_fp8_control.fp8_e4m3_dequant
    (ZERO new quantizers!).
  - Adds separate weight (quant_w_sites) and activation (quant_a_sites) site switches over
    {"attn", "mlp", "lm_head"}:
      * Attention post-RoPE centered Q/K/V products belong strictly to ACTIVATIONS ("attn" site),
        kept fixed across every arm.
      * Both switches OFF (w=∅, a=∅) == unquantized BF16 reference (exact identity in harness).
      * Both switches ON on decoder sites (w={"attn","mlp"}, a={"attn","mlp"}, fmt="log8") ==
        Phase 1 AblatedBlock("hooks_equiv") bit-for-bit (torch.equal).
  - Hard anchor check: Llama Log8 W+A on the 32 shared docs cal_eval_64[0::2] MUST reproduce
    Phase 1 hooks_equiv (2.001228125 within 5e-4), else STOP immediately (exit code 4).
  - Never touches fresh_v3.

DOES NOT launch any cloud GPU by itself; use launch_block_gap_runpod.py --phase wa_diag.
"""
from __future__ import annotations

import argparse
import gc
import json
import math
import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import numpy as np
import torch
from torch.nn import functional as F

from . import (
    backend,
    compare_baselines as cb,
    corpus,
    eval_7b,
    qat_log8,
    run_block_gap_ablation as rba,
    run_centered_fp8_control as rcf,
)

# Exact Phase 1 hooks_equiv anchor on Llama-3.1-8B cal_eval_32 (docs/research/EXACT_BLOCK_GAP_ABLATION.json)
PHASE1_LLAMA_HOOKS_EQUIV_32_DOCS: tuple[float, ...] = (
    1.927908, 1.569138, 1.814452, 1.753357, 2.152322, 1.814325, 0.858453, 2.747114,
    1.908018, 2.010464, 1.126369, 2.753069, 1.29575, 1.973856, 1.890411, 2.228333,
    2.36915, 2.695256, 3.35738, 3.126903, 2.033035, 1.913023, 1.515685, 1.742845,
    2.06377, 1.929911, 2.378012, 1.701691, 2.428783, 1.742363, 1.461459, 1.756695,
)
PHASE1_LLAMA_HOOKS_EQUIV_32_MEAN = sum(PHASE1_LLAMA_HOOKS_EQUIV_32_DOCS) / len(PHASE1_LLAMA_HOOKS_EQUIV_32_DOCS)
PHASE1_ANCHOR_TOL = 5e-4

# Reporting-only HF BF16 references on the same 64 cal_eval_64 docs (NOT gates):
#   - Llama-3.1-8B: Phase 1 HF BF16 (unsmoothed) = 1.997635
#   - Qwen2.5-7B  : Option A option_a_bf16_check (matching smoothed dec+head alpha=0.5) = 1.587315
HF_BF16_64DOC_REFERENCES: dict[str, tuple[str, float]] = {
    "llama3.1-8b": ("phase1_hf_bf16_64doc", 1.997635),
    "qwen2.5-7b": ("option_a_bf16_check_64doc", 1.587315),
}

VALID_SITES = frozenset({"attn", "mlp", "lm_head"})
DECODER_SITES = frozenset({"attn", "mlp"})


class HooksEquivAnchorFailure(RuntimeError):
    """Raised when Llama Log8 W+A fails to reproduce Phase 1 hooks_equiv on the 32 shared docs."""


def get_quant_fn(fmt: str) -> Callable[[torch.Tensor], torch.Tensor]:
    """Reuse existing repo quantizers strictly (no new quantizer)."""
    if fmt == "log8":
        return qat_log8.log8_dequant
    if fmt == "fp8_e4m3":
        return rcf.fp8_e4m3_dequant
    raise ValueError(f"Unknown format: {fmt}")


@dataclass(frozen=True)
class WAArmConfig:
    name: str
    fmt: str = "log8"  # "log8" | "fp8_e4m3"
    quant_w_sites: frozenset[str] = frozenset()
    quant_a_sites: frozenset[str] = frozenset()
    exploratory: bool = False

    def __post_init__(self) -> None:
        if not self.quant_w_sites.issubset(VALID_SITES):
            raise ValueError(f"Invalid quant_w_sites: {self.quant_w_sites}")
        if not self.quant_a_sites.issubset(VALID_SITES):
            raise ValueError(f"Invalid quant_a_sites: {self.quant_a_sites}")


# Primary Llama-3.1-8B arms (unsmoothed, all 64 cal_eval_64 docs, centered keys)
LLAMA_WA_ARMS: tuple[WAArmConfig, ...] = (
    # 1. BF16 (both switches OFF in exact same harness)
    WAArmConfig("BF16", fmt="log8", quant_w_sites=frozenset(), quant_a_sites=frozenset()),
    # 2. Log8 W+A (exact Phase 1 hooks_equiv on decoder sites; checked against Phase 1 32-doc anchor!)
    WAArmConfig("log8_wa", fmt="log8", quant_w_sites=DECODER_SITES, quant_a_sites=DECODER_SITES),
    # 3. Log8 W only (decoder weights only; activations & Q/K/V unquantized)
    WAArmConfig("log8_w_only", fmt="log8", quant_w_sites=DECODER_SITES, quant_a_sites=frozenset()),
    # 4. Log8 A only (decoder inputs + centered post-RoPE Q/K/V; weights unquantized)
    WAArmConfig("log8_a_only", fmt="log8", quant_w_sites=frozenset(), quant_a_sites=DECODER_SITES),
    # 5. Exploratory A-only site splits (attn = q/k/v/o inputs + post-RoPE Q/K/V; mlp = gate/up/down inputs; lm_head = head input)
    WAArmConfig("log8_a_attn", fmt="log8", quant_w_sites=frozenset(), quant_a_sites=frozenset({"attn"}), exploratory=True),
    WAArmConfig("log8_a_mlp", fmt="log8", quant_w_sites=frozenset(), quant_a_sites=frozenset({"mlp"}), exploratory=True),
    WAArmConfig("log8_a_lm_head", fmt="log8", quant_w_sites=frozenset(), quant_a_sites=frozenset({"lm_head"}), exploratory=True),
    # 6. Exploratory W-only site splits (attn = q/k/v/o weights; mlp = gate/up/down weights; lm_head = head weight)
    WAArmConfig("log8_w_attn", fmt="log8", quant_w_sites=frozenset({"attn"}), quant_a_sites=frozenset(), exploratory=True),
    WAArmConfig("log8_w_mlp", fmt="log8", quant_w_sites=frozenset({"mlp"}), quant_a_sites=frozenset(), exploratory=True),
    WAArmConfig("log8_w_lm_head", fmt="log8", quant_w_sites=frozenset({"lm_head"}), quant_a_sites=frozenset(), exploratory=True),
    # 7. FP8-E4M3 centered comparison on Llama (arms 2-4)
    WAArmConfig("fp8_wa", fmt="fp8_e4m3", quant_w_sites=DECODER_SITES, quant_a_sites=DECODER_SITES),
    WAArmConfig("fp8_w_only", fmt="fp8_e4m3", quant_w_sites=DECODER_SITES, quant_a_sites=frozenset()),
    WAArmConfig("fp8_a_only", fmt="fp8_e4m3", quant_w_sites=frozenset(), quant_a_sites=DECODER_SITES),
)

# Qwen2.5-7B comparison (decoder alpha=0.5 + head alpha=0.5 smoothed on cal_fit, all 64 cal_eval_64 docs)
QWEN_WA_ARMS: tuple[WAArmConfig, ...] = (
    WAArmConfig("BF16", fmt="log8", quant_w_sites=frozenset(), quant_a_sites=frozenset()),
    WAArmConfig("log8_wa", fmt="log8", quant_w_sites=DECODER_SITES, quant_a_sites=DECODER_SITES),
    WAArmConfig("log8_w_only", fmt="log8", quant_w_sites=DECODER_SITES, quant_a_sites=frozenset()),
    WAArmConfig("log8_a_only", fmt="log8", quant_w_sites=frozenset(), quant_a_sites=DECODER_SITES),
)


class WAHookBlock:
    """Float-hook forward matching AblatedBlock(hooks_equiv) bit-for-bit when w=a={"attn","mlp"} & fmt="log8",
    with independent weight and activation switches per site {"attn", "mlp", "lm_head"}.

    Attention post-RoPE centered Q/K/V products are strictly classified under ACTIVATIONS ("attn" site).
    """

    def __init__(self, cfg: WAArmConfig, float_w_cache: dict[tuple[str, int], torch.Tensor] | None = None):
        self.cfg = cfg
        self.qfn = get_quant_fn(cfg.fmt)
        self.float_w_cache = {} if float_w_cache is None else float_w_cache
        self.calls: list[torch.nn.Module] = []
        self.quantized_w_sites_hit: set[str] = set()
        self.quantized_a_sites_hit: set[str] = set()
        self.quantized_qkv_hit: bool = False

    def _run_norm(self, layer, x: torch.Tensor) -> torch.Tensor:
        w = layer.weight
        return layer(x.to(w.dtype)).float()

    def _run_linear(self, layer, x: torch.Tensor, site: str) -> torch.Tensor:
        self.calls.append(layer)
        quant_a = site in self.cfg.quant_a_sites
        quant_w = site in self.cfg.quant_w_sites

        if quant_a:
            self.quantized_a_sites_hit.add(site)
            qx = self.qfn(x)
        else:
            qx = x

        if quant_w:
            self.quantized_w_sites_hit.add(site)
            wkey = (self.cfg.fmt, id(layer))
            if wkey not in self.float_w_cache:
                self.float_w_cache[wkey] = self.qfn(layer.weight.detach().float()).to(layer.weight.dtype)
            qw = self.float_w_cache[wkey].to(qx.device)
        else:
            qw = layer.weight

        b = None if layer.bias is None else layer.bias.to(qw.dtype)
        return F.linear(qx.to(qw.dtype), qw, b).float()

    def _run_attention(self, query: torch.Tensor, key: torch.Tensor, value: torch.Tensor) -> torch.Tensor:
        # Key centering (k - k[0]) applied uniformly across all arms (cancels in softmax)
        kf = key - key[..., :1, :]
        scale_t = 1.0 / math.sqrt(query.size(-1))
        mask = torch.ones(query.size(-2), kf.size(-2), dtype=torch.bool, device=query.device).triu(1)

        if "attn" in self.cfg.quant_a_sites:
            self.quantized_qkv_hit = True
            qq = self.qfn(query)
            qk = self.qfn(kf)
            qv = self.qfn(value)
        else:
            qq, qk, qv = query, kf, value

        scores_f = (qq @ qk.transpose(-1, -2)) * scale_t
        p = scores_f.masked_fill(mask, -torch.inf).softmax(-1)
        return p @ qv

    @torch.inference_mode()
    def forward(self, model, ids: torch.Tensor) -> torch.Tensor:
        body = model.model
        x_emb = model.get_input_embeddings()(ids).float()
        pos = torch.arange(x_emb.size(1), device=x_emb.device)[None]
        cos, sin = body.rotary_emb(x_emb, pos)
        cos_r, sin_r = cos[:, None].float(), sin[:, None].float()
        x = x_emb

        def rotate(z: torch.Tensor) -> torch.Tensor:
            r = z[..., : cos_r.size(-1)]
            lo, hi = r.chunk(2, -1)
            y = r * cos_r + torch.cat((-hi, lo), -1) * sin_r
            return torch.cat((y, z[..., cos_r.size(-1) :]), -1)

        d = model.config.hidden_size // model.config.num_attention_heads
        for layer in body.layers:
            norm = self._run_norm(layer.input_layernorm, x)
            att = layer.self_attn
            a, b, v = [
                self._run_linear(p, norm, "attn").view(*x_emb.shape[:2], -1, d).transpose(1, 2)
                for p in (att.q_proj, att.k_proj, att.v_proj)
            ]
            groups = a.size(1) // b.size(1)
            a = rotate(a)
            b = rotate(b).repeat_interleave(groups, 1)
            v = v.repeat_interleave(groups, 1)
            context = self._run_attention(a, b, v)
            context = context.transpose(1, 2).reshape_as(x_emb)
            delta = self._run_linear(att.o_proj, context, "attn")
            x = x + delta

            u = self._run_norm(layer.post_attention_layernorm, x)
            mlp = layer.mlp
            gate = self._run_linear(mlp.gate_proj, u, "mlp")
            up = self._run_linear(mlp.up_proj, u, "mlp")
            h = (F.silu(gate) * up).float()
            down = self._run_linear(mlp.down_proj, h, "mlp")
            x = x + down

        final = self._run_norm(body.norm, x)
        return self._run_linear(model.get_output_embeddings(), final, "lm_head")


@torch.inference_mode()
def eval_wa_arm_doc_nlls(
    model,
    ids: torch.Tensor,
    cfg: WAArmConfig,
    *,
    device: str,
    batch_size: int = 4,
    float_w_cache: dict[tuple[str, int], torch.Tensor] | None = None,
) -> list[float]:
    dev = torch.device(device)
    fw_cache = {} if float_w_cache is None else float_w_cache
    all_layers = eval_7b.linear_layers(model)
    doc_nlls: list[float] = []
    for start in range(0, ids.size(0), batch_size):
        batch = ids[start : start + batch_size]
        blk = WAHookBlock(cfg, float_w_cache=fw_cache)
        logits = blk.forward(model, batch[:, :-1].to(dev)).float().cpu()
        if len(blk.calls) != len(all_layers) or set(blk.calls) != set(all_layers):
            raise RuntimeError(f"Incomplete projection coverage in {cfg.name}: {len(blk.calls)} vs {len(all_layers)}")
        targets = batch[:, 1:].cpu()
        tok_loss = F.cross_entropy(
            logits.reshape(-1, logits.size(-1)),
            targets.reshape(-1),
            reduction="none",
        ).reshape(targets.shape)
        doc_nlls.extend(tok_loss.mean(dim=-1).tolist())
    return doc_nlls


def summarize_wa_triple(
    *,
    bf16_docs: list[float],
    wa_docs: list[float],
    w_docs: list[float],
    a_docs: list[float],
    smoke: bool = False,
    required_n_docs: int = 64,
) -> dict[str, Any]:
    """Pre-registered W-vs-A decision rule (raw deltas only, no percentages of gap):
      - WEIGHTS_DOMINATE    : ci95(W_only - BF16)[0] > 0 AND ci95(W_only - A_only)[0] > 0
      - ACTIVATIONS_DOMINATE: ci95(A_only - BF16)[0] > 0 AND ci95(A_only - W_only)[0] > 0
      - MIXED_OR_UNRESOLVED : anything else
    """
    n_docs = len(bf16_docs)
    ci_wa_bf16 = rba.paired_bootstrap_ci(wa_docs, bf16_docs)
    ci_w_bf16 = rba.paired_bootstrap_ci(w_docs, bf16_docs)
    ci_a_bf16 = rba.paired_bootstrap_ci(a_docs, bf16_docs)
    ci_w_minus_a = rba.paired_bootstrap_ci(w_docs, a_docs)
    ci_wa_minus_w = rba.paired_bootstrap_ci(wa_docs, w_docs)
    ci_wa_minus_a = rba.paired_bootstrap_ci(wa_docs, a_docs)

    w_gt_0 = ci_w_bf16["ci95"][0] > 0.0
    a_gt_0 = ci_a_bf16["ci95"][0] > 0.0
    w_gt_a = ci_w_minus_a["ci95"][0] > 0.0
    a_gt_w = ci_w_minus_a["ci95"][1] < 0.0

    if smoke:
        verdict = "SMOKE_NON_DECISIONAL"
    elif n_docs != required_n_docs:
        verdict = "INCOMPLETE_NON_DECISIONAL"
    elif w_gt_0 and w_gt_a:
        verdict = "WEIGHTS_DOMINATE"
    elif a_gt_0 and a_gt_w:
        verdict = "ACTIVATIONS_DOMINATE"
    else:
        verdict = "MIXED_OR_UNRESOLVED"

    def _pack(ci: dict[str, Any]) -> dict[str, Any]:
        return {
            "mean_diff": round(ci["mean_diff"], 6),
            "ci95": [round(x, 6) for x in ci["ci95"]],
        }

    return {
        "n_docs": n_docs,
        "verdict_scope": "decoder_only (lm_head is outside primary W+A, W_only, and A_only arms)",
        "wa_minus_bf16": _pack(ci_wa_bf16),
        "w_only_minus_bf16": _pack(ci_w_bf16),
        "a_only_minus_bf16": _pack(ci_a_bf16),
        "w_only_minus_a_only": _pack(ci_w_minus_a),
        "wa_minus_w_only": _pack(ci_wa_minus_w),
        "wa_minus_a_only": _pack(ci_wa_minus_a),
        "verdict": verdict,
    }


def summarize_exploratory_sites(
    bf16_docs: list[float],
    wa_docs: list[float],
    arm_doc_nlls: dict[str, list[float]],
) -> dict[str, Any]:
    """Exploratory site splits (6 comparisons; raw deltas only, not decisional)."""
    out: dict[str, Any] = {}
    for name in ("log8_a_attn", "log8_a_mlp", "log8_a_lm_head", "log8_w_attn", "log8_w_mlp", "log8_w_lm_head"):
        if name not in arm_doc_nlls:
            continue
        ci_bf16 = rba.paired_bootstrap_ci(arm_doc_nlls[name], bf16_docs)
        ci_wa = rba.paired_bootstrap_ci(wa_docs, arm_doc_nlls[name])
        out[name] = {
            "exploratory_only": True,
            "site_minus_bf16": round(ci_bf16["mean_diff"], 6),
            "site_minus_bf16_ci95": [round(x, 6) for x in ci_bf16["ci95"]],
            "wa_minus_site": round(ci_wa["mean_diff"], 6),
            "wa_minus_site_ci95": [round(x, 6) for x in ci_wa["ci95"]],
        }
    return out


def alt_batch_permutation(n_docs: int) -> list[int]:
    """Deterministic alternate batch grouping (evens first, then odds) for noise-floor measurement."""
    return list(range(0, n_docs, 2)) + list(range(1, n_docs, 2))


def unpermute_values(values: list[float], perm: list[int]) -> list[float]:
    """Restore permuted per-document scores back into original document order."""
    out = [0.0] * len(values)
    for pos, orig_idx in enumerate(perm):
        out[orig_idx] = values[pos]
    return out


def summarize_noise_pair(alt_docs: list[float], nat_docs: list[float]) -> dict[str, Any]:
    """Reporting-only numerical noise-floor summary between two batch groupings of the same docs."""
    a = np.asarray(alt_docs, dtype=np.float64)
    b = np.asarray(nat_docs, dtype=np.float64)
    diff = a - b
    ci = rba.paired_bootstrap_ci(alt_docs, nat_docs)
    sd = float(np.std(diff, ddof=1)) if diff.size > 1 else 0.0
    se = sd / math.sqrt(diff.size) if diff.size > 1 else 0.0
    return {
        "n_docs": int(diff.size),
        "mean_diff": round(float(diff.mean()), 6),
        "ci95": [round(x, 6) for x in ci["ci95"]],
        "sd": round(sd, 6),
        "se": round(se, 6),
        "max_abs_diff": round(float(np.max(np.abs(diff))), 6),
        "n_nonzero_gt_1e6": int(np.sum(np.abs(diff) > 1e-6)),
    }


def check_phase1_hooks_anchor(
    actual_32_docs: list[float],
    expected_32_docs: tuple[float, ...] = PHASE1_LLAMA_HOOKS_EQUIV_32_DOCS,
    tol: float = PHASE1_ANCHOR_TOL,
) -> dict[str, Any]:
    """Check Phase 1 hooks_equiv reproduction BOTH on mean AND per-document (unchanged 5e-4 tol)."""
    if len(actual_32_docs) != len(expected_32_docs):
        raise ValueError(f"Expected {len(expected_32_docs)} anchor docs, got {len(actual_32_docs)}")
    act = np.asarray(actual_32_docs, dtype=np.float64)
    exp = np.asarray(expected_32_docs, dtype=np.float64)
    diffs = act - exp
    mean_diff = float(diffs.mean())
    abs_mean_diff = abs(mean_diff)
    max_abs_diff = float(np.max(np.abs(diffs)))
    sd = float(np.std(diffs, ddof=1)) if diffs.size > 1 else 0.0
    se = sd / math.sqrt(diffs.size) if diffs.size > 1 else 0.0
    mean_ok = abs_mean_diff <= tol
    per_doc_ok = max_abs_diff <= tol
    return {
        "batching": "cal_eval_32 (cal_eval_64[0::2], batch_size=4, identical to Phase 1)",
        "expected_phase1_32doc_mean": round(float(exp.mean()), 9),
        "actual_32doc_mean": round(float(act.mean()), 6),
        "mean_diff": round(mean_diff, 6),
        "abs_diff": round(abs_mean_diff, 6),
        "per_doc_sd": round(sd, 6),
        "per_doc_se": round(se, 6),
        "per_doc_max_abs_diff": round(max_abs_diff, 6),
        "per_doc_diffs": [round(float(d), 6) for d in diffs],
        "actual_32_docs": [round(float(x), 6) for x in act],
        "tol": tol,
        "mean_passed": bool(mean_ok),
        "per_doc_passed": bool(per_doc_ok),
        "passed": bool(mean_ok and per_doc_ok),
    }


def run_llama_wa_diagnosis(
    models: list[str],
    *,
    device: str,
    smoke: bool,
    local_files_only: bool,
    max_projected_seconds: float | None,
    out_path: Path,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    results: dict[str, Any] = {
        "preregistration": "docs/research/LLAMA_WA_DIAGNOSIS_PREREGISTRATION.md",
        "phase": "wa_diag",
        "smoke": smoke,
        "device": device,
        "host_rotary_enabled": True,
        "qkv_classification": "ACTIVATIONS (attn site: q/k/v/o projection inputs + centered post-RoPE Q/K/V products)",
        "host_ram_gib_available_start": rba.host_ram_gib_available(),
        "max_projected_seconds": max_projected_seconds,
        "stage_log": [],
        "models": {},
    }

    # Count total arms for remaining-arms timing guard
    def _arms_for(mk: str) -> tuple[WAArmConfig, ...]:
        return LLAMA_WA_ARMS if "llama" in mk else QWEN_WA_ARMS

    for mi, mk in enumerate(models):
        t_m = time.perf_counter()
        if smoke:
            from . import tiny
            fam = "llama" if "llama" in mk else "qwen2"
            model = tiny.model(fam, seed=0).to(device)
            model.config.tie_word_embeddings = False
            with torch.no_grad():
                model.lm_head.weight = torch.nn.Parameter(model.lm_head.weight.detach().clone())
            tok = tiny.Tokenizer()
            info = {"model": f"tiny-{fam}", "revision": f"tiny-{fam}-seed0"}
            cal_raw = tiny.documents(n_per_domain=4, chars=120, seed=1)
            seq_len, cal_seq = 24, 24
        else:
            _, _, cal_raw = corpus.verify()
            model, tok, info = eval_7b.load_model(mk, local=local_files_only)
            model.to(device)
            seq_len, cal_seq = 128, 256

        cal_fit_raw, _cal_eval_32_raw, cal_eval_64_raw = rba.split_calibration_v1(cal_raw)
        cal_eval_64_docs, cal_eval_64_ids = corpus.openings(tok, cal_eval_64_raw, seq_len)
        cal_fit_ids = qat_log8.windows(tok, cal_fit_raw, cal_seq).to(device)
        cal_fit_batches = list(cal_fit_ids.split(4))

        is_qwen = "qwen" in mk
        dec_alpha = 0.5 if is_qwen else 0.0
        head_alpha = 0.5 if is_qwen else 0.0
        if dec_alpha > 0.0:
            qat_log8.smooth_channels(model, cal_fit_batches, alpha=dec_alpha)
        if head_alpha > 0.0:
            qat_log8.smooth_final_head(model, cal_fit_batches, alpha=head_alpha)

        arms = _arms_for(mk)
        model_rec: dict[str, Any] = {
            "model_key": mk,
            "model": info["model"],
            "revision": info["revision"],
            "host_rotary_enabled": True,
            "decoder_smooth_alpha": dec_alpha,
            "head_smooth_alpha": head_alpha,
            "n_cal_fit_docs": len(cal_fit_raw),
            "n_cal_eval_64_docs": len(cal_eval_64_docs),
            "last_completed_stage": "loaded",
            "phase1_hooks_equiv_anchor": None,
            "bf16_vs_hf_reference": None,
            "batch_noise_floor": None,
            "timing_guard": None,
            "arm_seconds": {},
            "arm_peak_vram_gib": {},
            "arm_means": {},
            "arm_doc_nlls": {},
        }
        results["models"][mk] = model_rec

        def save_ckpt(stage: str) -> None:
            model_rec["last_completed_stage"] = stage
            model_rec["elapsed_s"] = round(time.perf_counter() - t_m, 2)
            results["elapsed_s"] = round(time.perf_counter() - t0, 2)
            results["stage_log"].append(f"{mk}:{stage}")
            rba._atomic_write_json(out_path, results)

        float_w_cache: dict[tuple[str, int], torch.Tensor] = {}
        active_fmt: str | None = None
        guard_checked = False
        dev_obj = torch.device(device)
        anchor_32_docs: list[float] | None = None
        bf16_nat_docs: list[float] | None = None

        # Enter backend.host_rotary(model) for EVERY arm (matching Phase 1 CPU RoPE cos/sin)
        with backend.host_rotary(model):
            # Dedicated Phase-1-batched 32-doc anchor pass on Llama BEFORE scoring any W-only/A-only arms
            if ("llama" in mk) and not smoke:
                wa_cfg = next(a for a in arms if a.name == "log8_wa")
                active_fmt = wa_cfg.fmt
                cal_eval_32_ids = cal_eval_64_ids[0::2]
                t_anc = time.perf_counter()
                anchor_32_docs = eval_wa_arm_doc_nlls(
                    model,
                    cal_eval_32_ids,
                    wa_cfg,
                    device=device,
                    batch_size=4,
                    float_w_cache=float_w_cache,
                )
                dt_anc = time.perf_counter() - t_anc
                anchor_rec = check_phase1_hooks_anchor(anchor_32_docs)
                anchor_rec["elapsed_s"] = round(dt_anc, 2)
                model_rec["phase1_hooks_equiv_anchor"] = anchor_rec
                print(
                    f"[{mk}] phase1_anchor_32   (32 docs): mean={anchor_rec['actual_32doc_mean']:.6f} "
                    f"(diff={anchor_rec['mean_diff']:+.6f}, max_doc_diff={anchor_rec['per_doc_max_abs_diff']:.6f}, "
                    f"passed={anchor_rec['passed']}, {dt_anc:.2f}s)",
                    flush=True,
                )
                save_ckpt("phase1_anchor_check")
                if not anchor_rec["passed"]:
                    raise HooksEquivAnchorFailure(
                        f"Llama dedicated 32-doc Phase-1-batched anchor FAILED: "
                        f"mean={anchor_rec['actual_32doc_mean']} vs {anchor_rec['expected_phase1_32doc_mean']} "
                        f"(mean_diff={anchor_rec['mean_diff']}, max_per_doc_diff={anchor_rec['per_doc_max_abs_diff']}, tol={PHASE1_ANCHOR_TOL})"
                    )

            for ai, arm in enumerate(arms):
                # Keep ONLY ONE format cached in GPU memory at once (prevents ~42 GiB OOM on A40!)
                if active_fmt is not None and arm.fmt != active_fmt:
                    float_w_cache.clear()
                    gc.collect()
                    if dev_obj.type == "cuda" and torch.cuda.is_available():
                        torch.cuda.empty_cache()
                active_fmt = arm.fmt

                if dev_obj.type == "cuda" and torch.cuda.is_available():
                    torch.cuda.reset_peak_memory_stats(dev_obj)
                t_arm = time.perf_counter()
                doc_nlls = eval_wa_arm_doc_nlls(
                    model,
                    cal_eval_64_ids,
                    arm,
                    device=device,
                    batch_size=4,
                    float_w_cache=float_w_cache,
                )
                dt = time.perf_counter() - t_arm
                peak_gib = (
                    round(torch.cuda.max_memory_allocated(dev_obj) / (1024.0**3), 3)
                    if (dev_obj.type == "cuda" and torch.cuda.is_available())
                    else None
                )
                mean_nll = float(np.mean(doc_nlls))
                model_rec["arm_seconds"][arm.name] = round(dt, 2)
                model_rec["arm_peak_vram_gib"][arm.name] = peak_gib
                model_rec["arm_means"][arm.name] = round(mean_nll, 6)
                model_rec["arm_doc_nlls"][arm.name] = [round(float(x), 6) for x in doc_nlls]
                vram_str = f", peak={peak_gib:.2f}GiB" if peak_gib is not None else ""
                print(f"[{mk}] {arm.name:18s} ({len(doc_nlls):2d} docs): mean_nll = {mean_nll:.6f} ({dt:.2f}s{vram_str})", flush=True)
                save_ckpt(f"arm:{arm.name}")

                # Reporting-only comparison of FP32-residual/attn BF16 arm vs Phase 1 / Option A HF BF16 (64 docs)
                if arm.name == "BF16":
                    bf16_nat_docs = doc_nlls
                if arm.name == "BF16" and (not smoke) and mk in HF_BF16_64DOC_REFERENCES:
                    ref_name, ref_mean = HF_BF16_64DOC_REFERENCES[mk]
                    model_rec["bf16_vs_hf_reference"] = {
                        "reference_name": ref_name,
                        "reference_64doc_mean": ref_mean,
                        "harness_bf16_64doc_mean": round(mean_nll, 6),
                        "harness_minus_reference": round(mean_nll - ref_mean, 6),
                        "reporting_only": True,
                    }
                    save_ckpt("bf16_ref_diff")

                # Reporting-only alternate-batch-grouping noise-floor measurement on Llama (BF16 + log8_wa)
                if ("llama" in mk) and arm.name == "log8_wa":
                    perm = alt_batch_permutation(cal_eval_64_ids.size(0))
                    perm_ids = cal_eval_64_ids[perm]
                    bf16_cfg = next(a for a in arms if a.name == "BF16")
                    t_nf = time.perf_counter()
                    bf16_alt_perm = eval_wa_arm_doc_nlls(
                        model, perm_ids, bf16_cfg, device=device, batch_size=4, float_w_cache=float_w_cache
                    )
                    wa_alt_perm = eval_wa_arm_doc_nlls(
                        model, perm_ids, arm, device=device, batch_size=4, float_w_cache=float_w_cache
                    )
                    dt_nf = time.perf_counter() - t_nf
                    bf16_alt = unpermute_values(bf16_alt_perm, perm)
                    wa_alt = unpermute_values(wa_alt_perm, perm)
                    nf_rec: dict[str, Any] = {
                        "reporting_only": True,
                        "permutation": "even_then_odd",
                        "elapsed_s": round(dt_nf, 2),
                        "bf16_alt_minus_nat": summarize_noise_pair(bf16_alt, bf16_nat_docs if bf16_nat_docs is not None else model_rec["arm_doc_nlls"]["BF16"]),
                        "log8_wa_alt_minus_nat": summarize_noise_pair(wa_alt, doc_nlls),
                    }
                    if anchor_32_docs is not None:
                        nf_rec["log8_wa_nat32_minus_anchor32"] = summarize_noise_pair(doc_nlls[0::2], anchor_32_docs)
                    model_rec["batch_noise_floor"] = nf_rec
                    print(
                        f"[{mk}] batch_noise_floor  ({len(perm):2d} docs): "
                        f"BF16 max={nf_rec['bf16_alt_minus_nat']['max_abs_diff']:.6f}, "
                        f"log8_wa mean={nf_rec['log8_wa_alt_minus_nat']['mean_diff']:+.6f} "
                        f"(sd={nf_rec['log8_wa_alt_minus_nat']['sd']:.6f}, max={nf_rec['log8_wa_alt_minus_nat']['max_abs_diff']:.6f}, {dt_nf:.2f}s)",
                        flush=True,
                    )
                    save_ckpt("batch_noise_floor")

                # Remaining-arms timing guard right after first quantized arm of each model
                if arm.name == "log8_wa" and not guard_checked:
                    guard_checked = True
                    elapsed_now = time.perf_counter() - t0
                    rem_arms = (len(arms) - 1 - ai) + sum(len(_arms_for(models[j])) for j in range(mi + 1, len(models)))
                    projected_total = elapsed_now + dt * rem_arms
                    guard_rec = {
                        "first_quant_arm": arm.name,
                        "first_quant_arm_seconds": round(dt, 2),
                        "remaining_arms": int(rem_arms),
                        "elapsed_before_guard_seconds": round(elapsed_now, 2),
                        "projected_total_seconds": round(projected_total, 2),
                        "max_projected_seconds": max_projected_seconds,
                        "passed": True if max_projected_seconds is None else (projected_total <= max_projected_seconds),
                    }
                    model_rec["timing_guard"] = guard_rec
                    save_ckpt("timing_guard")
                    if not guard_rec["passed"]:
                        raise rba.TimingGuardExceeded(f"[{mk}] W-vs-A timing guard tripped: {guard_rec}")

        # Per-model summary
        arm_docs = model_rec["arm_doc_nlls"]
        m_summary: dict[str, Any] = {
            "log8": summarize_wa_triple(
                bf16_docs=arm_docs["BF16"],
                wa_docs=arm_docs["log8_wa"],
                w_docs=arm_docs["log8_w_only"],
                a_docs=arm_docs["log8_a_only"],
                smoke=smoke,
            )
        }
        if "fp8_wa" in arm_docs:
            m_summary["fp8_e4m3"] = summarize_wa_triple(
                bf16_docs=arm_docs["BF16"],
                wa_docs=arm_docs["fp8_wa"],
                w_docs=arm_docs["fp8_w_only"],
                a_docs=arm_docs["fp8_a_only"],
                smoke=smoke,
            )
            m_summary["exploratory_sites_log8"] = summarize_exploratory_sites(
                arm_docs["BF16"], arm_docs["log8_wa"], arm_docs
            )
        model_rec["summary"] = m_summary
        save_ckpt("done")

        float_w_cache.clear()
        del model, float_w_cache
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    primary_verdict = (
        results["models"]["llama3.1-8b"]["summary"]["log8"]["verdict"]
        if "llama3.1-8b" in results["models"]
        else "INCOMPLETE_NON_DECISIONAL"
    )
    results["primary_verdict_llama_log8"] = primary_verdict
    results["primary_verdict_scope"] = "decoder_only (lm_head is outside primary W+A, W_only, and A_only arms)"
    results["elapsed_s"] = round(time.perf_counter() - t0, 2)
    rba._atomic_write_json(out_path, results)
    return results


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--models", nargs="+", default=["llama3.1-8b", "qwen2.5-7b"])
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    p.add_argument("--download-only", action="store_true")
    p.add_argument("--local-files-only", action="store_true")
    p.add_argument("--max-projected-seconds", type=float, default=None)
    p.add_argument("--out", type=Path, default=Path("docs/research/LLAMA_WA_DIAGNOSIS.json"))
    p.add_argument("--smoke", action="store_true")
    args = p.parse_args(argv)

    if args.download_only:
        for mk in args.models:
            model, _tok, info = eval_7b.load_model(mk, local=False)
            print(f"[prefetch] Verified cached snapshot for {mk} ({info['model']}@{info['revision']})", flush=True)
            del model
            gc.collect()
        return 0

    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.set_float32_matmul_precision("highest")

    try:
        run_llama_wa_diagnosis(
            args.models,
            device=args.device,
            smoke=args.smoke,
            local_files_only=args.local_files_only,
            max_projected_seconds=args.max_projected_seconds,
            out_path=args.out,
        )
    except rba.TimingGuardExceeded as exc:
        print(f"TIMING GUARD HALT: {exc}", flush=True)
        return 3
    except HooksEquivAnchorFailure as exc:
        print(f"ANCHOR CHECK FAILED: {exc}", flush=True)
        return 4
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
