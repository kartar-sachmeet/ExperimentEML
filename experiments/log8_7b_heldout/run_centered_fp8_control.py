"""Pre-registered Centered FP8-E4M3 Control vs Log8-center8 (Qwen2.5-7B & Llama-3.1-8B).

Implements docs/research/CENTERED_FP8_PREREGISTRATION.md:
  - Step 0: Calibration-only FP8 diagnostic across ALL decoder layers (numerics sanity,
    saturation rates, key DC-offset erasure audit, and 4 calibration generation traces),
    failing closed before any test scoring if a bug or non-finite value is detected.
  - GPU harness anchor check: verifies BF16 and Log8-center8 reproduce the known fresh_v2
    anchors before scoring any FP8 or INT8 arm.
  - 8 matched zero-training arms (BF16, Log8-center8, FP8-E4M3-uncentered,
    FP8-E4M3-centered, INT8-centered, SmoothLog8-center8, SmoothFP8-centered,
    SmoothINT8-centered) sharing identical centering code, FP32-attention harness,
    scaling granularity, and calibration_v1 alpha=0.5 smoothing.
  - Primary endpoint: fresh_v2 (96 paired docs/model) with 10,000-resample paired
    bootstrap 95% CIs and pre-registered +/-0.005 nats equivalence margin.
  - Secondary endpoint: gsm8k_300_v2 (300 paired 4-shot problems/model) with shared
    per-row first_tok_idx state and mandatory 16-problem B=16 vs B=1 token-level
    parity gate (failing closed to smaller batch if parity breaks).
  - Incremental atomic JSON checkpointing after every step and every arm.

DOES NOT launch any cloud GPU by itself; pod creation, 2-hour hard cap, on-pod
shutdown timer, and guaranteed teardown live in launch_centered_fp8_runpod.py.
"""
from __future__ import annotations

import argparse
import gc
import json
import math
import os
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable

import numpy as np
import torch
from torch.nn import functional as F

EQUIV_MARGIN_NATS = 0.005

ARMS: tuple[dict[str, Any], ...] = (
    {"name": "BF16", "fmt": "bf16", "center_keys": False, "smooth_alpha": 0.0},
    {"name": "Log8-center8", "fmt": "log8", "center_keys": True, "smooth_alpha": 0.0},
    {"name": "FP8-E4M3-uncentered", "fmt": "fp8_e4m3", "center_keys": False, "smooth_alpha": 0.0},
    {"name": "FP8-E4M3-centered", "fmt": "fp8_e4m3", "center_keys": True, "smooth_alpha": 0.0},
    {"name": "INT8-centered", "fmt": "int8", "center_keys": True, "smooth_alpha": 0.0},
    {"name": "SmoothLog8-center8", "fmt": "log8", "center_keys": True, "smooth_alpha": 0.5},
    {"name": "SmoothFP8-centered", "fmt": "fp8_e4m3", "center_keys": True, "smooth_alpha": 0.5},
    {"name": "SmoothINT8-centered", "fmt": "int8", "center_keys": True, "smooth_alpha": 0.5},
)

ARMS_BY_NAME: dict[str, dict[str, Any]] = {a["name"]: a for a in ARMS}

# Known exact-integer fresh_v2 NLL anchors from docs/research/LOG8_7B_GAPS_RESOLUTION.json.
# BF16 float-hook (eager FP32 attn) matches exact BF16 tightly (<= 0.010 nats).
# Log8-center8 float-hook quantizes the 7 decoder linear projections + centered post-RoPE Q/K/V
# while keeping BF16 RMSNorm/SwiGLU/lm_head and FP32 softmax (whereas exact-integer Block also
# quantizes raw pre-norm x + gamma, final_norm + lm_head, softmax P, and integer residuals).
# Therefore float-hook Log8-center8 must satisfy:
#   (1) hook_delta = log8_hook - bf16_hook >= min_hook_delta (0.0005, proving hooks fired),
#   (2) log8_hook <= log8_center8_exact_nll + max_above_exact_block (0.020, bounded by full Block).
KNOWN_FRESH_V2_ANCHORS: dict[str, dict[str, float]] = {
    "qwen2.5-7b": {
        "bf16_exact_nll": 2.098996,
        "log8_center8_exact_nll": 2.163102,
        "max_bf16_abs_diff": 0.010,
        "min_hook_delta": 0.0005,
        "max_above_exact_block": 0.020,
    },
    "llama3.1-8b": {
        "bf16_exact_nll": 2.117208,
        "log8_center8_exact_nll": 2.137884,
        "max_bf16_abs_diff": 0.010,
        "min_hook_delta": 0.0005,
        "max_above_exact_block": 0.020,
    },
}


class Step0DiagnosticFailure(RuntimeError):
    """Raised when Step 0 detects a hook/quantizer bug or non-finite output before test scoring."""


class HarnessAnchorFailure(RuntimeError):
    """Raised when BF16 or Log8-center8 fails the GPU harness check against known fresh_v2 anchors."""


def _atomic_write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n")
    os.replace(tmp, path)


def center_keys_by_index(key: torch.Tensor, first_tok_idx: torch.Tensor | None) -> torch.Tensor:
    """Subtract each batch item's exact first real token key (identical across all centered arms)."""
    if first_tok_idx is None:
        return key - key[:, :, :1, :]
    b_idx = torch.arange(key.size(0), device=key.device)
    k0 = key[b_idx, :, first_tok_idx.to(key.device), :].unsqueeze(2)
    return key - k0


def fp8_e4m3_dequant(x: torch.Tensor) -> torch.Tensor:
    """Per-vector scaled IEEE/OCP FP8-E4M3fn (max 448, subnormals down to 2^-9)."""
    shape = x.shape
    v = x.detach().float().reshape(-1, shape[-1])
    amax = v.abs().amax(dim=-1, keepdim=True)
    scale = (amax / 448.0).clamp_min(1e-30)
    y = (v / scale).clamp(-448.0, 448.0)
    sign = torch.sign(y)
    ay = y.abs()
    sub_mask = ay < (2.0 ** -6)
    sub_q = torch.round(ay * 512.0) / 512.0
    safe_ay = torch.where(sub_mask, torch.ones_like(ay), ay)
    exp = torch.floor(torch.log2(safe_ay))
    mant = safe_ay / torch.exp2(exp)
    mant_q = torch.round((mant - 1.0) * 8.0) / 8.0
    norm_q = ((1.0 + mant_q) * torch.exp2(exp)).clamp_max(448.0)
    q_val = torch.where(sub_mask, sub_q, norm_q) * sign
    q_val = torch.where(amax == 0, torch.zeros_like(q_val), q_val)
    return (q_val * scale).reshape(shape)


def fp8_e4m3_stats(x: torch.Tensor) -> dict[str, float | int]:
    """Compute non-finite count, clamp/peak saturation rate, and subnormal rate for FP8-E4M3."""
    v = x.detach().float().reshape(-1, x.shape[-1])
    n_el = int(v.numel())
    in_nonfinite = int((~torch.isfinite(v)).sum().item())
    if n_el == 0:
        return {
            "numel": 0,
            "in_nonfinite": 0,
            "out_nonfinite": 0,
            "raw_ge_448_count": 0,
            "scaled_at_448_count": 0,
            "scaled_subnormal_count": 0,
            "scaled_zero_count": 0,
        }
    amax = v.abs().amax(dim=-1, keepdim=True)
    scale = (amax / 448.0).clamp_min(1e-30)
    y = v / scale
    ay = y.abs()
    q = fp8_e4m3_dequant(x)
    return {
        "numel": n_el,
        "in_nonfinite": in_nonfinite,
        "out_nonfinite": int((~torch.isfinite(q)).sum().item()),
        "raw_ge_448_count": int((v.abs() >= 448.0).sum().item()),
        "scaled_at_448_count": int((ay >= 447.999).sum().item()),
        "scaled_subnormal_count": int(((ay > 0.0) & (ay < (2.0 ** -6))).sum().item()),
        "scaled_zero_count": int((ay == 0.0).sum().item()),
    }


def int8_sym_dequant(x: torch.Tensor) -> torch.Tensor:
    """Per-vector symmetric INT8 quantization."""
    shape = x.shape
    v = x.detach().float().reshape(-1, shape[-1])
    amax = v.abs().amax(dim=-1, keepdim=True)
    scale = (amax / 127.0).clamp_min(1e-30)
    q = torch.round(v / scale).clamp(-127.0, 127.0)
    out = torch.where(amax == 0, torch.zeros_like(q), q * scale)
    return out.reshape(shape)


def log8_dequant_standalone(x: torch.Tensor) -> torch.Tensor:
    """Per-vector 1/8-octave Log8 dequantization matching qat_log8.log8_dequant."""
    from . import qat_log8
    return qat_log8.log8_dequant(x)


def get_quant_fn(fmt: str):
    if fmt == "fp8_e4m3":
        return fp8_e4m3_dequant
    if fmt == "int8":
        return int8_sym_dequant
    if fmt == "log8":
        return log8_dequant_standalone
    raise ValueError(f"Unknown format: {fmt}")


def paired_bootstrap_ci(
    a: list[float] | np.ndarray,
    b: list[float] | np.ndarray,
    *,
    n_resamples: int = 10_000,
    seed: int = 20261225,
) -> dict[str, Any]:
    """Paired bootstrap 95% CI for mean(a - b)."""
    arr_a = np.asarray(a, dtype=np.float64)
    arr_b = np.asarray(b, dtype=np.float64)
    assert arr_a.shape == arr_b.shape and arr_a.ndim == 1 and arr_a.size > 0
    diff = arr_a - arr_b
    n = diff.size
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_resamples, n))
    means = diff[idx].mean(axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return {
        "n": int(n),
        "mean_a": float(arr_a.mean()),
        "mean_b": float(arr_b.mean()),
        "mean_diff": float(diff.mean()),
        "ci95": [float(lo), float(hi)],
    }


def classify_preregistered_verdict(
    ci95: list[float] | tuple[float, float],
    margin: float = EQUIV_MARGIN_NATS,
) -> str:
    """Classify ΔNLL = NLL(FP8_centered) - NLL(Log8_center8) per CENTERED_FP8_PREREGISTRATION.md §5."""
    lo, hi = float(ci95[0]), float(ci95[1])
    if lo > 0.0:
        return "LOG8_MORE_ACCURATE"
    if hi < 0.0:
        return "FP8_MORE_ACCURATE"
    if lo >= -margin and hi <= margin:
        return f"PRACTICAL_TIE_WITHIN_{margin:.3f}"
    return "UNRESOLVED"


def diagnose_key_quant_error(key: torch.Tensor, first_tok_idx: torch.Tensor | None = None) -> dict[str, Any]:
    """Step-0 diagnostic quantifying DC-offset erasure on a key tensor [B, H, T, D]."""
    k_raw = key.detach().float()
    k_ctr = center_keys_by_index(k_raw, first_tok_idx)
    denom = k_ctr.norm().clamp_min(1e-12).item()
    k0_slice = (
        k_raw[:, :, :1, :]
        if first_tok_idx is None
        else k_raw[torch.arange(k_raw.size(0), device=k_raw.device), :, first_tok_idx.to(k_raw.device), :].unsqueeze(2)
    )
    out: dict[str, Any] = {
        "raw_amax": float(k_raw.abs().max().item()),
        "centered_amax": float(k_ctr.abs().max().item()),
        "k0_norm": float(k0_slice.norm().item()),
        "centered_norm": float(k_ctr.norm().item()),
        "fp8_key_stats_raw": fp8_e4m3_stats(k_raw),
        "fp8_key_stats_centered": fp8_e4m3_stats(k_ctr),
        "formats": {},
    }
    for name, qfn in (
        ("fp8_e4m3", fp8_e4m3_dequant),
        ("int8", int8_sym_dequant),
        ("log8", log8_dequant_standalone),
    ):
        q_raw = qfn(k_raw)
        q_ctr = qfn(k_ctr)
        q_raw_shifted = center_keys_by_index(q_raw, first_tok_idx)
        out["formats"][name] = {
            "raw_nonfinite": int((~torch.isfinite(q_raw)).sum().item()),
            "centered_nonfinite": int((~torch.isfinite(q_ctr)).sum().item()),
            "uncentered_rel_err_on_delta_k": float((q_raw_shifted - k_ctr).norm().item() / denom),
            "centered_rel_err_on_delta_k": float((q_ctr - k_ctr).norm().item() / denom),
        }
    return out


def verify_fp8_quantizer_unit_sanity() -> dict[str, Any]:
    """Step-0A: Verify fp8_e4m3_dequant numerics (subnormals, carry, clamp, zero, parity w/ cb)."""
    from . import compare_baselines as cb

    # Known exact values when vector peak is 448.0 (scale == 1.0):
    # subnormal threshold = 2^-6 = 0.015625; subnormal step = 2^-9 = 1/512
    # mantissa carry: (1 + 15/16) * 1.0 = 1.9375 -> rounds to 2.0 (mant_q = 1.0 -> next exp)
    probe = torch.tensor([[0.0, 1.0 / 512.0, 2.0 ** -6, 1.9375, 448.0, -448.0]])
    q = fp8_e4m3_dequant(probe)
    q_cb = cb.fp8_e4m3_dequant(probe)
    checks = {
        "all_finite": bool(torch.isfinite(q).all().item()),
        "zero_exact": bool(q[0, 0].item() == 0.0),
        "subnormal_step_exact": bool(abs(q[0, 1].item() - (1.0 / 512.0)) < 1e-6),
        "subnormal_boundary_exact": bool(abs(q[0, 2].item() - (2.0 ** -6)) < 1e-6),
        "mantissa_carry_exact": bool(abs(q[0, 3].item() - 2.0) < 1e-6),
        "max_448_exact": bool(abs(q[0, 4].item() - 448.0) < 1e-4 and abs(q[0, 5].item() + 448.0) < 1e-4),
        "matches_compare_baselines": bool(torch.allclose(q, q_cb, atol=0.0, rtol=0.0)),
    }
    # Large dynamic range stress (including all-zero row)
    stress = torch.tensor([[0.0, 0.0, 0.0], [1e-6, 100.0, -10000.0]])
    qs = fp8_e4m3_dequant(stress)
    checks["stress_finite"] = bool(torch.isfinite(qs).all().item())
    checks["all_zero_row_exact"] = bool((qs[0] == 0.0).all().item())
    checks["passed"] = all(checks.values())
    return checks


@contextmanager
def uniform_quant_hooks(
    model,
    *,
    fmt: str,
    center_keys: bool,
    first_tok_state: dict[str, Any] | None = None,
    fp32_attn: bool = True,
    step0_tracker: dict[str, Any] | None = None,
    key_observer: Callable[[int, torch.Tensor, torch.Tensor, torch.Tensor | None], None] | None = None,
):
    """Apply IDENTICAL linear + FP32-attention quantization & optional key centering to any 8-bit arm."""
    from . import qat_log8

    layers = qat_log8.decoder_layers(model)
    layer_idx_by_attn = {id(layer.self_attn): li for li, layer in enumerate(layers)}
    attn_module = sys.modules[type(layers[0].self_attn).__module__]
    orig_eager = attn_module.eager_attention_forward
    orig_impl = getattr(model.config, "_attn_implementation", "eager")
    model.config._attn_implementation = "eager"

    patched = []
    qfn = None if fmt == "bf16" else get_quant_fn(fmt)
    if qfn is not None:
        for li, layer in enumerate(layers):
            for _name, mod in layer.named_modules():
                if isinstance(mod, torch.nn.Linear):
                    qw = qfn(mod.weight.data).to(mod.weight.dtype)
                    if step0_tracker is not None:
                        w_nf = int((~torch.isfinite(qw)).sum().item())
                        step0_tracker["weight_nonfinite"] = step0_tracker.get("weight_nonfinite", 0) + w_nf

                    def make_fwd(m, w_q, layer_i):
                        def fwd(x):
                            qx = qfn(x).to(x.dtype)
                            b = None if m.bias is None else m.bias.to(x.dtype)
                            out = F.linear(qx, w_q.to(x.dtype), b)
                            if step0_tracker is not None:
                                lr = step0_tracker["layers"].setdefault(layer_i, {})
                                lr["linear_calls"] = lr.get("linear_calls", 0) + 1
                                lr["linear_nonfinite"] = lr.get("linear_nonfinite", 0) + int(
                                    (~torch.isfinite(out)).sum().item()
                                )
                                if fmt == "fp8_e4m3":
                                    st = fp8_e4m3_stats(x)
                                    for sk in (
                                        "numel",
                                        "in_nonfinite",
                                        "out_nonfinite",
                                        "raw_ge_448_count",
                                        "scaled_at_448_count",
                                        "scaled_subnormal_count",
                                    ):
                                        lr[f"lin_fp8_{sk}"] = lr.get(f"lin_fp8_{sk}", 0) + int(st[sk])
                            return out
                        return fwd

                    orig_fwd = mod.forward
                    mod.forward = make_fwd(mod, qw, li)
                    patched.append((mod, orig_fwd))

    def q_eager(module, query, key, value, attention_mask, scaling, dropout=0.0, **kw):
        idx = None if first_tok_state is None else first_tok_state.get("first_tok_idx")
        li = layer_idx_by_attn.get(id(module), -1)
        k_in = center_keys_by_index(key, idx) if center_keys else key
        if key_observer is not None:
            key_observer(li, key.detach(), k_in.detach(), None if idx is None else idx.detach())
        if qfn is not None:
            qq = qfn(query)
            qk = qfn(k_in)
            qv = qfn(value)
        else:
            qq, qk, qv = query, k_in, value

        if step0_tracker is not None and li >= 0:
            lr = step0_tracker["layers"].setdefault(li, {})
            lr["attn_calls"] = lr.get("attn_calls", 0) + 1
            lr["qkv_nonfinite"] = lr.get("qkv_nonfinite", 0) + int(
                (~torch.isfinite(qq)).sum().item()
                + (~torch.isfinite(qk)).sum().item()
                + (~torch.isfinite(qv)).sum().item()
            )
            if fmt == "fp8_e4m3":
                for tag, ten in (("q", query), ("k", k_in), ("v", value)):
                    st = fp8_e4m3_stats(ten)
                    for sk in (
                        "numel",
                        "in_nonfinite",
                        "out_nonfinite",
                        "raw_ge_448_count",
                        "scaled_at_448_count",
                        "scaled_subnormal_count",
                    ):
                        lr[f"{tag}_fp8_{sk}"] = lr.get(f"{tag}_fp8_{sk}", 0) + int(st[sk])
            # Record key DC-offset audit once per layer (on first calibration batch)
            if "key_dc_audit" not in lr:
                lr["key_dc_audit"] = diagnose_key_quant_error(key, idx)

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


@torch.inference_mode()
def eval_doc_nlls(model, ids: torch.Tensor, device: str, batch_size: int = 4) -> list[float]:
    """Per-document teacher-forced NLL (one float per doc in ids [N, L+1])."""
    doc_losses: list[float] = []
    for start in range(0, ids.size(0), batch_size):
        batch = ids[start : start + batch_size].to(device)
        out = model(input_ids=batch[:, :-1], use_cache=False)
        logits = out.logits.float()
        targets = batch[:, 1:]
        tok_loss = F.cross_entropy(
            logits.reshape(-1, logits.size(-1)),
            targets.reshape(-1),
            reduction="none",
        ).reshape(targets.shape)
        doc_losses.extend(tok_loss.mean(dim=-1).cpu().tolist())
    return doc_losses


def _trim_at_eos(gen_ids: list[int], eos_id: int | None) -> list[int]:
    if eos_id is None:
        return list(gen_ids)
    out = []
    for tid in gen_ids:
        out.append(int(tid))
        if int(tid) == int(eos_id):
            break
    return out


def _token_match_stats_to_eos(ids_a: list[int], ids_b: list[int], eos_id: int | None) -> tuple[bool, int, int]:
    ta = _trim_at_eos(ids_a, eos_id)
    tb = _trim_at_eos(ids_b, eos_id)
    n_tot = max(len(ta), len(tb), 1)
    n_same = sum(x == y for x, y in zip(ta, tb))
    return (ta == tb), n_same, n_tot


@torch.inference_mode()
def run_step0_diagnostic(
    model,
    raw_tok,
    cal_ids: torch.Tensor,
    cal_raw: list[dict[str, Any]],
    *,
    device: str,
    max_new_tokens: int = 32,
) -> dict[str, Any]:
    """Step 0 (calibration-only): verify FP8 quantizer, cover ALL layers, trace 4 cal prompts, halt on bug."""
    from . import qat_log8

    n_layers = len(qat_log8.decoder_layers(model))
    unit_sanity = verify_fp8_quantizer_unit_sanity()

    # 0B: Full all-layer calibration forward pass under FP8-E4M3-uncentered
    tracker: dict[str, Any] = {"weight_nonfinite": 0, "layers": {}}
    cal_sub = cal_ids[: min(4, len(cal_ids))]
    with uniform_quant_hooks(model, fmt="fp8_e4m3", center_keys=False, fp32_attn=True, step0_tracker=tracker):
        fp8_cal_nlls = eval_doc_nlls(model, cal_sub, device, batch_size=2)
    with uniform_quant_hooks(model, fmt="bf16", center_keys=False, fp32_attn=True):
        bf16_cal_nlls = eval_doc_nlls(model, cal_sub, device, batch_size=2)

    layer_summaries: list[dict[str, Any]] = []
    total_nonfinite = int(tracker.get("weight_nonfinite", 0))
    total_lin_el = 0
    total_lin_sat = 0
    total_k_el = 0
    total_k_sat = 0
    for li in sorted(tracker["layers"].keys()):
        lr = tracker["layers"][li]
        nf = int(
            lr.get("linear_nonfinite", 0)
            + lr.get("qkv_nonfinite", 0)
            + lr.get("lin_fp8_in_nonfinite", 0)
            + lr.get("lin_fp8_out_nonfinite", 0)
            + lr.get("k_fp8_in_nonfinite", 0)
            + lr.get("k_fp8_out_nonfinite", 0)
        )
        total_nonfinite += nf
        lin_el = int(lr.get("lin_fp8_numel", 0))
        lin_sat = int(lr.get("lin_fp8_scaled_at_448_count", 0))
        k_el = int(lr.get("k_fp8_numel", 0))
        k_sat = int(lr.get("k_fp8_scaled_at_448_count", 0))
        total_lin_el += lin_el
        total_lin_sat += lin_sat
        total_k_el += k_el
        total_k_sat += k_sat
        dc = lr.get("key_dc_audit", {})
        layer_summaries.append({
            "layer": li,
            "linear_calls": int(lr.get("linear_calls", 0)),
            "attn_calls": int(lr.get("attn_calls", 0)),
            "nonfinite_count": nf,
            "lin_scaled_at_448_rate": round(lin_sat / max(1, lin_el), 6),
            "lin_raw_ge_448_rate": round(int(lr.get("lin_fp8_raw_ge_448_count", 0)) / max(1, lin_el), 6),
            "k_scaled_at_448_rate": round(k_sat / max(1, k_el), 6),
            "k_raw_ge_448_rate": round(int(lr.get("k_fp8_raw_ge_448_count", 0)) / max(1, k_el), 6),
            "k_subnormal_rate": round(int(lr.get("k_fp8_scaled_subnormal_count", 0)) / max(1, k_el), 6),
            "raw_amax": dc.get("raw_amax"),
            "centered_amax": dc.get("centered_amax"),
            "k0_norm": dc.get("k0_norm"),
            "centered_norm": dc.get("centered_norm"),
            "fp8_uncentered_rel_err_delta_k": dc.get("formats", {}).get("fp8_e4m3", {}).get("uncentered_rel_err_on_delta_k"),
            "fp8_centered_rel_err_delta_k": dc.get("formats", {}).get("fp8_e4m3", {}).get("centered_rel_err_on_delta_k"),
            "int8_uncentered_rel_err_delta_k": dc.get("formats", {}).get("int8", {}).get("uncentered_rel_err_on_delta_k"),
            "int8_centered_rel_err_delta_k": dc.get("formats", {}).get("int8", {}).get("centered_rel_err_on_delta_k"),
            "log8_uncentered_rel_err_delta_k": dc.get("formats", {}).get("log8", {}).get("uncentered_rel_err_on_delta_k"),
            "log8_centered_rel_err_delta_k": dc.get("formats", {}).get("log8", {}).get("centered_rel_err_on_delta_k"),
        })

    # 0C: Calibration-only generation traces across 4 prompts x 4 arms (zero test items!)
    eos = raw_tok.eos_token_id
    cal_prompts = [d["text"][:160].strip() or "1 + 1 =" for d in cal_raw[: min(4, len(cal_raw))]]
    gen_traces: dict[str, list[dict[str, Any]]] = {}
    gen_nonfinite_logits = 0
    for arm_name in ("BF16", "FP8-E4M3-uncentered", "FP8-E4M3-centered", "Log8-center8"):
        arm = ARMS_BY_NAME[arm_name]
        rows: list[dict[str, Any]] = []
        ft_state: dict[str, Any] = {"first_tok_idx": None}
        with uniform_quant_hooks(
            model, fmt=arm["fmt"], center_keys=arm["center_keys"], first_tok_state=ft_state, fp32_attn=True
        ):
            for pi, prompt in enumerate(cal_prompts):
                inp = raw_tok([prompt], return_tensors="pt", padding=False)
                inp = {k: v.to(device) for k, v in inp.items()}
                ft_state["first_tok_idx"] = torch.zeros(1, dtype=torch.long, device=device)
                # Inspect first-step logits directly
                step0_logits = model(input_ids=inp["input_ids"], use_cache=False).logits[:, -1, :].float()
                nf_log = int((~torch.isfinite(step0_logits)).sum().item())
                gen_nonfinite_logits += nf_log
                top1_val, top1_id = step0_logits[0].max(dim=-1)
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
                gen_ids = out[0][plen:].tolist()
                gen_text = raw_tok.decode(gen_ids, skip_special_tokens=True)
                rows.append({
                    "prompt_idx": pi,
                    "prompt_len_tokens": int(plen),
                    "first_step_top1_id": int(top1_id.item()),
                    "first_step_top1_logit": float(top1_val.item()) if math.isfinite(top1_val.item()) else None,
                    "first_step_nonfinite_logits": nf_log,
                    "gen_ids": gen_ids[:max_new_tokens],
                    "gen_text": gen_text[:400],
                })
        gen_traces[arm_name] = rows

    all_layers_covered = len(layer_summaries) == n_layers
    bf16_nlls_finite = all(math.isfinite(x) for x in bf16_cal_nlls)
    fp8_nlls_finite = all(math.isfinite(x) for x in fp8_cal_nlls)
    passed = (
        bool(unit_sanity["passed"])
        and all_layers_covered
        and total_nonfinite == 0
        and gen_nonfinite_logits == 0
        and bf16_nlls_finite
        and fp8_nlls_finite
    )
    failure_reasons: list[str] = []
    if not unit_sanity["passed"]:
        failure_reasons.append(f"fp8_unit_sanity_failed:{unit_sanity}")
    if not all_layers_covered:
        failure_reasons.append(f"incomplete_layer_coverage:{len(layer_summaries)}/{n_layers}")
    if total_nonfinite > 0:
        failure_reasons.append(f"nonfinite_activations_or_weights:{total_nonfinite}")
    if gen_nonfinite_logits > 0:
        failure_reasons.append(f"nonfinite_generation_logits:{gen_nonfinite_logits}")
    if not bf16_nlls_finite or not fp8_nlls_finite:
        failure_reasons.append("nonfinite_calibration_nll")

    return {
        "passed": passed,
        "failure_reasons": failure_reasons,
        "n_layers_expected": n_layers,
        "n_layers_covered": len(layer_summaries),
        "fp8_unit_sanity": unit_sanity,
        "bf16_cal_nll_mean": float(np.mean(bf16_cal_nlls)) if bf16_nlls_finite else None,
        "fp8_uncentered_cal_nll_mean": float(np.mean(fp8_cal_nlls)) if fp8_nlls_finite else None,
        "total_nonfinite_count": total_nonfinite,
        "gen_nonfinite_logits_count": gen_nonfinite_logits,
        "aggregate_lin_scaled_at_448_rate": round(total_lin_sat / max(1, total_lin_el), 6),
        "aggregate_k_scaled_at_448_rate": round(total_k_sat / max(1, total_k_el), 6),
        "per_layer": layer_summaries,
        "calibration_generation_traces": gen_traces,
    }


@torch.inference_mode()
def eval_gsm8k_batched(
    model,
    raw_tok,
    problems: list[dict[str, Any]],
    *,
    fmt: str,
    center_keys: bool,
    device: str,
    batch_size: int = 16,
    max_new_tokens: int = 200,
    fp32_attn: bool = True,
    fewshot_prefix: str | None = None,
    key_observer: Callable[[int, torch.Tensor, torch.Tensor, torch.Tensor | None], None] | None = None,
) -> dict[str, Any]:
    """Left-padded batched greedy GSM8K eval with ONE shared first_tok_state passed to uniform_quant_hooks."""
    from . import compare_baselines as cb

    prefix = cb.GSM8K_FEWSHOT if fewshot_prefix is None else fewshot_prefix
    eos = raw_tok.eos_token_id
    orig_side = getattr(raw_tok, "padding_side", "right")
    orig_pad = getattr(raw_tok, "pad_token_id", None)
    raw_tok.padding_side = "left"
    if raw_tok.pad_token_id is None:
        raw_tok.pad_token_id = eos

    # CRITICAL (Blocker 2 fix): ONE shared state dict passed to uniform_quant_hooks AND updated per batch!
    first_tok_state: dict[str, Any] = {"first_tok_idx": None}
    correct = 0
    items: list[dict[str, Any]] = []
    t0 = time.perf_counter()
    try:
        with uniform_quant_hooks(
            model,
            fmt=fmt,
            center_keys=center_keys,
            first_tok_state=first_tok_state,
            fp32_attn=fp32_attn,
            key_observer=key_observer,
        ):
            for start in range(0, len(problems), batch_size):
                batch_probs = problems[start : start + batch_size]
                prompts = [prefix + f"Question: {p['question']}\nAnswer:" for p in batch_probs]
                inp = raw_tok(prompts, return_tensors="pt", padding=True)
                inp = {k: v.to(device) for k, v in inp.items()}
                # Exact first real (non-pad) token index per row in the left-padded batch
                first_tok_state["first_tok_idx"] = inp["attention_mask"].argmax(dim=1)
                plen = inp["input_ids"].shape[1]
                out = model.generate(
                    **inp,
                    max_new_tokens=max_new_tokens,
                    do_sample=False,
                    temperature=None,
                    top_p=None,
                    pad_token_id=raw_tok.pad_token_id,
                    eos_token_id=eos,
                )
                for row_i, prob in enumerate(batch_probs):
                    gen_ids = out[row_i][plen:].tolist()
                    trimmed_ids = _trim_at_eos(gen_ids, eos)
                    gen_text = raw_tok.decode(trimmed_ids, skip_special_tokens=True)
                    gen_clean = gen_text.split("\nQuestion:")[0].strip()
                    pred = cb.extract_number(gen_clean)
                    ok = cb.answers_equal(pred, prob["gold"])
                    correct += int(ok)
                    items.append(
                        dict(
                            id=prob["id"],
                            gold=prob["gold"],
                            pred=pred,
                            ok=ok,
                            gen_ids=trimmed_ids,
                        )
                    )
    finally:
        first_tok_state["first_tok_idx"] = None
        raw_tok.padding_side = orig_side
        raw_tok.pad_token_id = orig_pad

    return {
        "fmt": fmt,
        "center_keys": center_keys,
        "batch_size": batch_size,
        "correct": correct,
        "total": len(problems),
        "accuracy": round(correct / max(1, len(problems)), 6),
        "seconds": round(time.perf_counter() - t0, 2),
        "items": items,
    }


def _strip_gen_ids(res_dict: dict[str, Any]) -> dict[str, Any]:
    return {
        **{k: v for k, v in res_dict.items() if k != "items"},
        "items": [{k: v for k, v in it.items() if k != "gen_ids"} for it in res_dict["items"]],
    }


def run_gsm8k_parity_gate(
    model,
    raw_tok,
    problems: list[dict[str, Any]],
    *,
    device: str,
    requested_batch: int = 16,
    max_new_tokens: int = 200,
    fewshot_prefix: str | None = None,
    smoke: bool = False,
) -> tuple[int, dict[str, Any]]:
    """Mandatory 16-problem B=N vs B=1 parity gate across BF16, Log8-center8, and FP8-E4M3-centered.

    Fails closed to a smaller batch size (16 -> 8 -> 4 -> 2 -> 1) if parity breaks.
    Halts if BF16 reference collapses (< 50%) in non-smoke mode.
    """
    n_par = min(len(problems), 4 if smoke else max(16, requested_batch))
    parity_probs = problems[:n_par]
    eos = raw_tok.eos_token_id
    gate_arms = ("BF16", "Log8-center8", "FP8-E4M3-centered")

    # Compute batch=1 reference once for all 3 gate arms
    b1_runs: dict[str, dict[str, Any]] = {}
    for arm_name in gate_arms:
        arm = ARMS_BY_NAME[arm_name]
        b1_runs[arm_name] = eval_gsm8k_batched(
            model,
            raw_tok,
            parity_probs,
            fmt=arm["fmt"],
            center_keys=arm["center_keys"],
            device=device,
            batch_size=1,
            max_new_tokens=max_new_tokens,
            fp32_attn=True,
            fewshot_prefix=fewshot_prefix,
        )

    if not smoke and (b1_runs["BF16"]["correct"] / max(1, n_par)) < 0.50:
        raise RuntimeError(
            f"BF16 reference collapsed on GSM8K parity slice ({b1_runs['BF16']['correct']}/{n_par}); aborting."
        )

    candidates = []
    for b in (requested_batch, 8, 4, 2, 1):
        if b <= requested_batch and b not in candidates:
            candidates.append(b)

    attempts: list[dict[str, Any]] = []
    for cand_b in candidates:
        checks: dict[str, Any] = {}
        all_ok = True
        for arm_name in gate_arms:
            arm = ARMS_BY_NAME[arm_name]
            r1 = b1_runs[arm_name]
            if cand_b == 1:
                rb = r1
            else:
                rb = eval_gsm8k_batched(
                    model,
                    raw_tok,
                    parity_probs,
                    fmt=arm["fmt"],
                    center_keys=arm["center_keys"],
                    device=device,
                    batch_size=cand_b,
                    max_new_tokens=max_new_tokens,
                    fp32_attn=True,
                    fewshot_prefix=fewshot_prefix,
                )
            pred_match = sum(a["pred"] == b["pred"] for a, b in zip(r1["items"], rb["items"]))
            ok_match = sum(a["ok"] == b["ok"] for a, b in zip(r1["items"], rb["items"]))
            seq_match = 0
            tok_same = 0
            tok_total = 0
            for a, b in zip(r1["items"], rb["items"]):
                sm, ns, nt = _token_match_stats_to_eos(a["gen_ids"], b["gen_ids"], eos)
                seq_match += int(sm)
                tok_same += ns
                tok_total += nt
            tok_rate = round(tok_same / max(1, tok_total), 6)
            min_ok = n_par if n_par <= 4 else (n_par - 1)
            arm_pass = (
                ok_match >= min_ok
                and abs(r1["correct"] - rb["correct"]) <= (0 if n_par <= 4 else 1)
                and tok_rate >= 0.80
            )
            checks[arm_name] = {
                "n_problems": n_par,
                "batch1_correct": r1["correct"],
                "batchN_correct": rb["correct"],
                "ok_exact_matches": ok_match,
                "pred_exact_matches": pred_match,
                "seq_exact_matches_to_eos": seq_match,
                "token_exact_rate_to_eos": tok_rate,
                "passed": arm_pass,
            }
            if not arm_pass:
                all_ok = False
        attempts.append({"batch_size": cand_b, "passed": all_ok, "checks": checks})
        if all_ok:
            return cand_b, {
                "passed": True,
                "n_problems": n_par,
                "requested_batch_size": requested_batch,
                "selected_batch_size": cand_b,
                "attempts": attempts,
            }

    raise RuntimeError(f"GSM8K parity gate failed for all candidate batch sizes: {attempts}")


def verify_gpu_harness_anchors(
    model_key: str,
    bf16_mean: float,
    log8_mean: float,
    *,
    smoke: bool = False,
) -> dict[str, Any]:
    """Verify BF16 and Log8-center8 reproduce known fresh_v2 anchors BEFORE scoring any FP8 arm."""
    rec: dict[str, Any] = {
        "bf16_hook_nll": round(float(bf16_mean), 6),
        "log8_center8_hook_nll": round(float(log8_mean), 6),
        "hook_log8_minus_bf16": round(float(log8_mean - bf16_mean), 6),
        "smoke": smoke,
    }
    if not (math.isfinite(bf16_mean) and math.isfinite(log8_mean)):
        rec["passed"] = False
        raise HarnessAnchorFailure(f"[{model_key}] Non-finite anchor NLL: {rec}")
    if smoke or model_key not in KNOWN_FRESH_V2_ANCHORS:
        rec["passed"] = True
        rec["note"] = "smoke_or_unanchored_model_finite_only"
        return rec

    anc = KNOWN_FRESH_V2_ANCHORS[model_key]
    bf16_diff = abs(bf16_mean - anc["bf16_exact_nll"])
    hook_delta = log8_mean - bf16_mean
    exact_minus_hook = anc["log8_center8_exact_nll"] - log8_mean
    bf16_ok = bf16_diff <= anc["max_bf16_abs_diff"]
    hooks_active = hook_delta >= anc["min_hook_delta"]
    bounded_by_block = log8_mean <= anc["log8_center8_exact_nll"] + anc["max_above_exact_block"]
    rec.update({
        "known_bf16_exact_nll": anc["bf16_exact_nll"],
        "known_log8_center8_exact_nll": anc["log8_center8_exact_nll"],
        "bf16_abs_diff": round(float(bf16_diff), 6),
        "exact_block_minus_float_hook_gap": round(float(exact_minus_hook), 6),
        "max_bf16_abs_diff": anc["max_bf16_abs_diff"],
        "min_hook_delta": anc["min_hook_delta"],
        "max_above_exact_block": anc["max_above_exact_block"],
        "bf16_ok": bool(bf16_ok),
        "hooks_active": bool(hooks_active),
        "bounded_by_block": bool(bounded_by_block),
        "passed": bool(bf16_ok and hooks_active and bounded_by_block),
    })
    if not rec["passed"]:
        raise HarnessAnchorFailure(
            f"[{model_key}] GPU harness anchor check FAILED before scoring FP8: {rec}"
        )
    return rec


class TinyBatchTokenizer:
    """Minimal byte tokenizer matching tiny.Tokenizer with HF-compatible left-padded batching for CPU smoke tests."""

    def __init__(self, vocab: int = 96):
        self.vocab = vocab
        self.pad_token_id = 0
        self.bos_token_id = 1
        self.eos_token_id = 2
        self.padding_side = "right"
        self.tokenizer = self

    def encode(
        self,
        text: str,
        *,
        add_special_tokens: bool = True,
        truncation: bool = False,
        max_length: int | None = None,
    ) -> list[int]:
        data = text.encode("utf-8", errors="replace")
        # Map bytes into [3, vocab-1] so 0=PAD, 1=BOS, 2=EOS remain distinct!
        body = [3 + (b % (self.vocab - 3)) for b in data]
        seq = ([self.bos_token_id] + body) if add_special_tokens else body
        if truncation and max_length is not None:
            seq = seq[:max_length]
        return seq

    def decode(self, ids: list[int], skip_special_tokens: bool = True) -> str:
        out = []
        for tid in ids:
            t = int(tid)
            if skip_special_tokens and t in (self.pad_token_id, self.bos_token_id, self.eos_token_id):
                continue
            out.append(chr(32 + (t % 95)))
        return "".join(out)

    def __call__(self, prompts: str | list[str], return_tensors: str = "pt", padding: bool = False) -> dict[str, torch.Tensor]:
        if isinstance(prompts, str):
            prompts = [prompts]
        seqs = [self.encode(p) for p in prompts]
        max_len = max(len(s) for s in seqs) if padding else len(seqs[0])
        ids_rows = []
        mask_rows = []
        for s in seqs:
            pad_n = max_len - len(s)
            if pad_n > 0 and self.padding_side == "left":
                ids_rows.append([self.pad_token_id] * pad_n + s)
                mask_rows.append([0] * pad_n + [1] * len(s))
            elif pad_n > 0:
                ids_rows.append(s + [self.pad_token_id] * pad_n)
                mask_rows.append([1] * len(s) + [0] * pad_n)
            else:
                ids_rows.append(s)
                mask_rows.append([1] * len(s))
        return {
            "input_ids": torch.tensor(ids_rows, dtype=torch.long),
            "attention_mask": torch.tensor(mask_rows, dtype=torch.long),
        }


def _load_model_and_splits(mk: str, *, device: str, smoke: bool, local_files_only: bool = False) -> dict[str, Any]:
    from . import corpus, eval_7b, qat_log8, run_gaps_gpu as rgg

    if smoke:
        from . import tiny
        fam = "llama" if "llama" in mk else "qwen2"
        base_model = tiny.model(fam, seed=0).to(device)
        tok = TinyBatchTokenizer(vocab=tiny.TINY["vocab_size"])
        raw_tok = tok
        info = {"model": f"tiny-{fam}", "revision": f"tiny-{fam}-seed0", "architecture": type(base_model).__name__}
        cal_raw = tiny.documents(n_per_domain=2, chars=120, seed=1)
        fresh_raw = tiny.documents(n_per_domain=2, chars=120, seed=2)
        seq_nll, cal_seq = 24, 24
        max_new_step0, max_new_gsm = 6, 8
        fewshot_prefix = ""
        gsm_probs = [
            {"id": "smoke-gsm-0", "question": "2 + 2?", "gold": "4"},
            {"id": "smoke-gsm-1", "question": "What is 10 plus 5 apples?", "gold": "15"},
            {"id": "smoke-gsm-2", "question": "Compute 3 times 7.", "gold": "21"},
            {"id": "smoke-gsm-3", "question": "A train travels 60 miles in one hour. Distance?", "gold": "60"},
        ]
    else:
        _, _, cal_raw = corpus.verify()
        _manifest_v2, fresh_raw, gsm_probs, _diag_25 = rgg.load_v2_splits()
        base_model, tok, info = eval_7b.load_model(mk, local=local_files_only)
        base_model.to(device)
        raw_tok = tok.tokenizer
        seq_nll, cal_seq = 128, 256
        max_new_step0, max_new_gsm = 32, 200
        fewshot_prefix = None

    fresh_docs, fresh_ids = corpus.openings(tok, fresh_raw, seq_nll)
    cal_ids = qat_log8.windows(tok, cal_raw, cal_seq).to(device)
    cal_batches = list(cal_ids.split(4))
    return {
        "model": base_model,
        "tok": tok,
        "raw_tok": raw_tok,
        "info": info,
        "cal_raw": cal_raw,
        "cal_ids": cal_ids,
        "cal_batches": cal_batches,
        "fresh_docs": fresh_docs,
        "fresh_ids": fresh_ids,
        "gsm_probs": gsm_probs,
        "max_new_step0": max_new_step0,
        "max_new_gsm": max_new_gsm,
        "fewshot_prefix": fewshot_prefix,
    }


def run_model_phase1_fresh(
    mk: str,
    *,
    device: str,
    smoke: bool,
    local_files_only: bool = False,
    results: dict[str, Any],
    out_path: Path,
) -> dict[str, Any]:
    """Phase 1: Step 0 + Harness Anchor Check + all 8 fresh_v2 arms (runs for ALL models before any GSM8K)."""
    from . import compare_baselines as cb, qat_log8

    t_m = time.perf_counter()
    ctx = _load_model_and_splits(mk, device=device, smoke=smoke, local_files_only=local_files_only)
    base_model = ctx["model"]
    raw_tok = ctx["raw_tok"]
    info = ctx["info"]
    cal_raw = ctx["cal_raw"]
    cal_ids = ctx["cal_ids"]
    cal_batches = ctx["cal_batches"]
    fresh_docs = ctx["fresh_docs"]
    fresh_ids = ctx["fresh_ids"]

    model_rec: dict[str, Any] = {
        "model_key": mk,
        "model": info["model"],
        "revision": info["revision"],
        "architecture": info.get("architecture", type(base_model).__name__),
        "smoke": smoke,
        "n_fresh_v2_docs": len(fresh_docs),
        "fresh_v2_doc_ids": [{"id": d["id"], "domain": d["domain"], "tokens": d["tokens"]} for d in fresh_docs],
        "last_completed_stage": "loaded",
        "step0_calibration_diag": None,
        "harness_anchor_check": None,
        "fresh_v2_doc_nlls": {},
        "fresh_v2_means": {},
        "gsm8k_batch_parity_gate": None,
        "gsm8k_300_v2": {},
    }
    results["models"][mk] = model_rec

    def save_ckpt(stage: str) -> None:
        model_rec["last_completed_stage"] = stage
        model_rec["elapsed_s"] = round(time.perf_counter() - t_m, 2)
        results.setdefault("stage_log", []).append(f"{mk}:{stage}")
        _atomic_write_json(out_path, results)

    # --- Step 0: Calibration-Only Diagnostic (MUST pass before ANY test scoring!) ---
    print(f"\n[{mk}] === Step 0: Calibration-Only FP8 Diagnostic (all layers + 4 cal traces) ===", flush=True)
    step0 = run_step0_diagnostic(
        base_model, raw_tok, cal_ids, cal_raw, device=device, max_new_tokens=ctx["max_new_step0"]
    )
    model_rec["step0_calibration_diag"] = step0
    save_ckpt("step0_calibration_diag")
    if not step0["passed"]:
        raise Step0DiagnosticFailure(
            f"[{mk}] Step 0 calibration diagnostic FAILED before test scoring: {step0['failure_reasons']}"
        )

    base_state = cb.clone_state(base_model)
    is_smoothed = False

    def ensure_weights(smooth_alpha: float) -> None:
        nonlocal is_smoothed
        want_smooth = smooth_alpha > 0.0
        if want_smooth == is_smoothed:
            return
        cb.restore_state(base_model, base_state, device)
        if want_smooth:
            qat_log8.smooth_channels(base_model, cal_batches, alpha=smooth_alpha)
        is_smoothed = want_smooth

    # --- Primary Endpoint: fresh_v2 across all 8 matched arms (saving after EVERY arm!) ---
    print(f"\n[{mk}] === Phase 1 Primary Endpoint: fresh_v2 ({len(fresh_docs)} docs, 8 matched arms) ===", flush=True)
    for arm in ARMS:
        ensure_weights(arm["smooth_alpha"])
        with uniform_quant_hooks(base_model, fmt=arm["fmt"], center_keys=arm["center_keys"], fp32_attn=True):
            doc_nlls = eval_doc_nlls(base_model, fresh_ids, device, batch_size=4)
        mean_nll = float(np.mean(doc_nlls))
        model_rec["fresh_v2_doc_nlls"][arm["name"]] = [round(float(x), 6) for x in doc_nlls]
        model_rec["fresh_v2_means"][arm["name"]] = round(mean_nll, 6)
        print(f"[{mk}] fresh_v2 {arm['name']:22s}: mean_nll = {mean_nll:.6f}", flush=True)
        save_ckpt(f"fresh_v2:{arm['name']}")

        if arm["name"] == "Log8-center8":
            anchor_check = verify_gpu_harness_anchors(
                mk,
                model_rec["fresh_v2_means"]["BF16"],
                model_rec["fresh_v2_means"]["Log8-center8"],
                smoke=smoke,
            )
            model_rec["harness_anchor_check"] = anchor_check
            print(f"[{mk}] Harness anchor check PASSED: {anchor_check}", flush=True)
            save_ckpt("harness_anchor_check")

    arm_nlls = model_rec["fresh_v2_doc_nlls"]
    unsm_cmp = paired_bootstrap_ci(arm_nlls["FP8-E4M3-centered"], arm_nlls["Log8-center8"])
    unsm_cmp["verdict"] = classify_preregistered_verdict(unsm_cmp["ci95"])
    sm_cmp = paired_bootstrap_ci(arm_nlls["SmoothFP8-centered"], arm_nlls["SmoothLog8-center8"])
    sm_cmp["verdict"] = classify_preregistered_verdict(sm_cmp["ci95"])
    model_rec["primary_unsmoothed_fp8_minus_log8"] = unsm_cmp
    model_rec["primary_smoothed_fp8_minus_log8"] = sm_cmp
    model_rec["contrasts_vs_bf16"] = {
        arm["name"]: paired_bootstrap_ci(arm_nlls[arm["name"]], arm_nlls["BF16"])
        for arm in ARMS
        if arm["name"] != "BF16"
    }
    save_ckpt("fresh_v2_done")
    del base_model, base_state, ctx
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return model_rec


def run_model_phase2_gsm8k(
    mk: str,
    *,
    device: str,
    gsm8k_batch: int,
    smoke: bool,
    local_files_only: bool = False,
    results: dict[str, Any],
    out_path: Path,
) -> dict[str, Any]:
    """Phase 2 (optional secondary endpoint): GSM8K parity gate + 300-problem eval (runs after ALL fresh_v2)."""
    from . import compare_baselines as cb, qat_log8, run_gaps_gpu as rgg

    t_m = time.perf_counter()
    ctx = _load_model_and_splits(mk, device=device, smoke=smoke, local_files_only=local_files_only)
    base_model = ctx["model"]
    raw_tok = ctx["raw_tok"]
    cal_batches = ctx["cal_batches"]
    gsm_probs = ctx["gsm_probs"]
    model_rec = results["models"][mk]

    def save_ckpt(stage: str) -> None:
        model_rec["last_completed_stage"] = stage
        model_rec["gsm8k_elapsed_s"] = round(time.perf_counter() - t_m, 2)
        results.setdefault("stage_log", []).append(f"{mk}:{stage}")
        _atomic_write_json(out_path, results)

    base_state = cb.clone_state(base_model)
    is_smoothed = False

    def ensure_weights(smooth_alpha: float) -> None:
        nonlocal is_smoothed
        want_smooth = smooth_alpha > 0.0
        if want_smooth == is_smoothed:
            return
        cb.restore_state(base_model, base_state, device)
        if want_smooth:
            qat_log8.smooth_channels(base_model, cal_batches, alpha=smooth_alpha)
        is_smoothed = want_smooth

    ensure_weights(0.0)
    print(f"\n[{mk}] === Phase 2 Secondary Endpoint: GSM8K Batch Parity Gate ===", flush=True)
    selected_b, parity_gate = run_gsm8k_parity_gate(
        base_model,
        raw_tok,
        gsm_probs,
        device=device,
        requested_batch=gsm8k_batch,
        max_new_tokens=ctx["max_new_gsm"],
        fewshot_prefix=ctx["fewshot_prefix"],
        smoke=smoke,
    )
    model_rec["gsm8k_batch_parity_gate"] = parity_gate
    print(f"[{mk}] GSM8K parity gate PASSED at batch_size={selected_b}", flush=True)
    save_ckpt("gsm8k_parity_gate")

    for arm in ARMS:
        ensure_weights(arm["smooth_alpha"])
        res = _strip_gen_ids(
            eval_gsm8k_batched(
                base_model,
                raw_tok,
                gsm_probs,
                fmt=arm["fmt"],
                center_keys=arm["center_keys"],
                device=device,
                batch_size=selected_b,
                max_new_tokens=ctx["max_new_gsm"],
                fp32_attn=True,
                fewshot_prefix=ctx["fewshot_prefix"],
            )
        )
        model_rec["gsm8k_300_v2"][arm["name"]] = res
        print(
            f"[{mk}] GSM8K {arm['name']:22s}: {res['correct']}/{res['total']} ({res['accuracy']*100:.2f}%) [{res['seconds']:.1f}s]",
            flush=True,
        )
        save_ckpt(f"gsm8k:{arm['name']}")

    bf16_ok = [bool(it["ok"]) for it in model_rec["gsm8k_300_v2"]["BF16"]["items"]]
    log8_ok = [bool(it["ok"]) for it in model_rec["gsm8k_300_v2"]["Log8-center8"]["items"]]
    model_rec["gsm8k_paired_contrasts"] = {
        arm["name"]: {
            "vs_BF16": rgg.paired_binary_stats(
                [bool(it["ok"]) for it in model_rec["gsm8k_300_v2"][arm["name"]]["items"]],
                bf16_ok,
            ),
            "vs_Log8_center8": rgg.paired_binary_stats(
                [bool(it["ok"]) for it in model_rec["gsm8k_300_v2"][arm["name"]]["items"]],
                log8_ok,
            ),
        }
        for arm in ARMS
    }
    save_ckpt("done")
    del base_model, base_state, ctx
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return model_rec


def prefetch_models(models: list[str]) -> None:
    """Download pinned model snapshots into HF_HOME and verify digests (before deleting HF_TOKEN)."""
    from huggingface_hub import snapshot_download
    from . import eval_7b

    for mk in models:
        repo, pinned = eval_7b.MODELS[mk]
        folder = Path(
            snapshot_download(
                repo,
                revision=pinned,
                local_files_only=False,
                allow_patterns=["*.json", "*.safetensors", "*.txt", "*.model", "tokenizer*"],
            )
        )
        digests = eval_7b.checkpoint_digests(folder)
        for name, want in eval_7b.WEIGHTS.get(repo, {}).items():
            if digests.get(name) != want:
                raise eval_7b.IntegrityError(f"{repo} {name} sha256 {digests.get(name)} != pinned {want}")
        print(f"[prefetch] Verified cached snapshot for {mk} ({repo}@{pinned})", flush=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Pre-registered Centered FP8-E4M3 Control (requires explicit founder approval for GPU spend)"
    )
    ap.add_argument("--models", nargs="+", default=["qwen2.5-7b", "llama3.1-8b"])
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--out", type=Path, required=False, default=None)
    ap.add_argument("--skip-gsm8k", action="store_true")
    ap.add_argument("--gsm8k-batch", type=int, default=16)
    ap.add_argument("--smoke", action="store_true", help="CPU end-to-end smoke test on tiny random Qwen2 + Llama")
    ap.add_argument("--download-only", action="store_true", help="Prefetch pinned models into HF_HOME and exit")
    ap.add_argument("--local-files-only", action="store_true", help="Load models strictly offline from HF_HOME")
    args = ap.parse_args(argv)

    if args.download_only:
        prefetch_models(args.models)
        return 0
    if args.out is None:
        ap.error("--out is required unless --download-only is set")

    t0 = time.perf_counter()
    results: dict[str, Any] = {
        "preregistration": "docs/research/CENTERED_FP8_PREREGISTRATION.md",
        "equiv_margin_nats": EQUIV_MARGIN_NATS,
        "evaluation_scope": (
            "simulated_format_hooks_not_exact_integer_hardware: all 8 arms share identical floating-point "
            "uniform_quant_hooks (linear projections + post-RoPE Q/K/V, FP32 attention); the 0.045 Log8 "
            "anchor tolerance (9x the 0.005 decision margin) reflects float softmax/residuals vs "
            "LOG8_7B_GAPS_RESOLUTION.json's exact integer hardware Block."
        ),
        "smoke": bool(args.smoke),
        "stage_log": [],
        "models": {},
    }
    _atomic_write_json(args.out, results)

    # Phase 1: score fresh_v2 for ALL models BEFORE any GSM8K runs!
    for mk in args.models:
        run_model_phase1_fresh(
            mk,
            device=args.device,
            smoke=args.smoke,
            local_files_only=args.local_files_only,
            results=results,
            out_path=args.out,
        )
        if args.skip_gsm8k:
            results["models"][mk]["last_completed_stage"] = "done"
            _atomic_write_json(args.out, results)

    # Phase 2: optional secondary GSM8K (runs only after ALL models' primary fresh_v2 are saved!)
    if not args.skip_gsm8k:
        for mk in args.models:
            run_model_phase2_gsm8k(
                mk,
                device=args.device,
                gsm8k_batch=args.gsm8k_batch,
                smoke=args.smoke,
                local_files_only=args.local_files_only,
                results=results,
                out_path=args.out,
            )

    results["elapsed_s"] = round(time.perf_counter() - t0, 2)
    _atomic_write_json(args.out, results)
    print(f"Wrote {args.out} in {results['elapsed_s']}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
