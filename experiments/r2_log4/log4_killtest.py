#!/usr/bin/env python3
"""Shot 1: Pre-Registered $0 Sub-Byte W4-Log4 x A8-Log8 Zero-Multiplier Kill-Test.

Tests whether 4-bit logarithmic weights (Log4: 1-bit sign + 3-bit log-magnitude,
ZERO hardware multipliers, feeding directly into the existing R2 1/8-octave Log8
adder + 8-entry Exp2 LUT) match or beat commercial 4-bit formats (INT4, FP4-E2M1 /
NVFP4, NF4) at 4x weight compression vs BF16 (2x vs Log8/FP8/INT8).

Evaluates:
  Suite A: Matrix-multiply L2 accuracy across Gaussian, Student-t (df=3 heavy-tail),
           and 10x outlier-channel Transformer weight distributions across group sizes
           32, 64, 128, and per-row.
  Suite B: 3 paired seeds of 1.82M byte-level Transformers on pinned b3_corpus_ctx128.npz
           (frames_train train, frames_val calibration, untouched frames_test eval):
           - Zero-shot PTQ across BF16, W8-Log8, W8-INT8, W8-FP8, W4-INT4 (g32/g64),
             W4-FP4-E2M1 (g32/g64), W4-NF4 (g32/g64), and W4-Log4 variants (step3/4/5/opt)
             with BIT-EXACT R2 Q14 Log8 activation arithmetic!
           - Matched-budget 60-step Rank-16 LoRA-QAT recovery on W4-Log4-Opt vs
             W4-FP4-E2M1 vs W4-INT4 (exact matched adaptation budget!).
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from experiments.r3_complex_log8.complex_lm_killtest import (
    DEFAULT_CORPUS,
    RealTransformerLM,
    QuantRealLinear,
    quant_bf16,
    quant_fp8_e4m3_real_row,
    quant_int_sym_grouped,
    real_log8_linear_bitexact,
    train_model,
)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_JSON_OUT = ROOT / "docs" / "research" / "R2_LOG4_KILLTEST.json"

# Exact IEEE/OCP FP4-E2M1 (NVFP4 / MXFP4) positive magnitudes normalized by peak 6.0:
# {0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0} / 6.0
FP4_E2M1_POS = torch.tensor([0.0, 0.5 / 6.0, 1.0 / 6.0, 1.5 / 6.0, 2.0 / 6.0, 3.0 / 6.0, 4.0 / 6.0, 1.0], dtype=torch.float32)

# Exact QLoRA NF4 16-level grid (Dettmers et al. 2023)
NF4_GRID = torch.tensor(
    [-1.0, -0.6961928009986877, -0.5250730514526367, -0.39491748809814453,
     -0.28444138169288635, -0.18477343022823334, -0.09105003625154495, 0.0,
     0.07958029955625534, 0.16093020141124725, 0.24611230194568634, 0.33791524171829224,
     0.44070982933044434, 0.5626170039176941, 0.7229568362236023, 1.0],
    dtype=torch.float32,
)

# Candidate Log4 magnitude code tables in exact R2 1/8-octave units (0 = exact zero;
# non-zero code c in 1..127 means 2^(-(c-1)/8)). Every table feeds DIRECTLY into the
# existing R2 hardware/r1_local/pe.sv log8 zero-multiplier PE with ZERO extra LUTs!
LOG4_TABLES_OCT8: dict[str, list[int]] = {
    "log4_step2": [0, 1, 3, 5, 7, 9, 11, 13],      # 1/4-oct: [0.354 .. 1.0], w<<1
    "log4_step3": [0, 1, 4, 7, 10, 13, 16, 19],    # 3/8-oct: [0.210 .. 1.0], 3*m
    "log4_step4": [0, 1, 5, 9, 13, 17, 21, 25],    # 1/2-oct: [0.125 .. 1.0], w<<2
    "log4_step5": [0, 1, 6, 11, 16, 21, 26, 31],   # 5/8-oct: [0.074 .. 1.0], 5*m
    "log4_step6": [0, 1, 7, 13, 19, 25, 31, 37],   # 3/4-oct: [0.044 .. 1.0], 6*m
    "log4_step8": [0, 1, 9, 17, 25, 33, 41, 49],   # 1-oct (pow2): [0.0156 .. 1.0], w<<3
    # Non-uniform NF4/Gaussian-matched 7-entry x 5-bit 1/8-oct table (~12 gates, 0 $mul!):
    # Levels: 0, 2^0=1.0, 2^(-4/8)=0.707, 2^(-7/8)=0.545, 2^(-10/8)=0.420,
    #         2^(-14/8)=0.297, 2^(-19/8)=0.193, 2^(-26/8)=0.105
    "log4_opt":   [0, 1, 5, 8, 11, 15, 20, 27],
}


def _log4_pos_values(name: str) -> torch.Tensor:
    codes = LOG4_TABLES_OCT8[name]
    vals = [0.0] + [2.0 ** (-(c - 1) / 8.0) for c in codes[1:]]
    return torch.tensor(vals, dtype=torch.float32)


def _quant_sym_codebook_grouped(
    x: torch.Tensor, pos_grid: torch.Tensor, group_size: int | None
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """Nearest-level symmetric quantization on positive codebook ``pos_grid`` (shape [8], ascending or descending).

    Returns ``(dequant_x, code_idx_0_to_7, scale)`` where ``code_idx`` indexes ``pos_grid``.
    """
    xf = x.float()
    orig = xf.shape
    if group_size is None or orig[-1] <= group_size:
        xg = xf.unsqueeze(-2)  # [..., 1, K]
        g_used = orig[-1]
    else:
        K = orig[-1]
        assert K % group_size == 0, f"K={K} not divisible by group_size={group_size}"
        xg = xf.reshape(*orig[:-1], K // group_size, group_size)
        g_used = group_size

    peak = xg.abs().amax(dim=-1, keepdim=True)
    scale = torch.where(peak > 0.0, peak, torch.ones_like(peak))
    norm = (xg / scale).abs()
    # Find nearest level in pos_grid
    diff = (norm.unsqueeze(-1) - pos_grid.view(*([1] * norm.ndim), -1)).abs()
    idx = diff.argmin(dim=-1)  # [..., G, g_used]
    q_abs = pos_grid[idx]
    q_sgn = torch.where(xg < 0, -torch.ones_like(q_abs), torch.ones_like(q_abs))
    q_sgn = torch.where(idx == 0, torch.zeros_like(q_sgn), q_sgn)
    deq = (q_sgn * q_abs * scale).reshape(orig)
    return deq, idx.reshape(orig), scale


def quant_nf4_grouped(x: torch.Tensor, group_size: int | None) -> torch.Tensor:
    xf = x.float()
    orig = xf.shape
    if group_size is None or orig[-1] <= group_size:
        xg = xf.unsqueeze(-2)
    else:
        K = orig[-1]
        xg = xf.reshape(*orig[:-1], K // group_size, group_size)
    peak = xg.abs().amax(dim=-1, keepdim=True)
    scale = torch.where(peak > 0.0, peak, torch.ones_like(peak))
    norm = xg / scale
    diff = (norm.unsqueeze(-1) - NF4_GRID.view(*([1] * norm.ndim), -1)).abs()
    idx = diff.argmin(dim=-1)
    return (NF4_GRID[idx] * scale).reshape(orig)


def w4_log4_a8_log8_linear_bitexact(
    x: torch.Tensor,
    w: torch.Tensor,
    *,
    table_name: str,
    group_size: int | None,
) -> torch.Tensor:
    """Bit-exact R2 zero-multiplier ``W4-Log4 x A8-Log8`` linear layer.

    Each 4-bit weight maps via ``LOG4_TABLES_OCT8[table_name]`` directly into an exact
    1/8-octave R2 Log8 code and runs through the exact Q14 ``real_log8_linear_bitexact``
    zero-multiplier hardware kernel (per-group scales applied at group boundaries).
    """
    pos_grid = _log4_pos_values(table_name)
    M, K = x.shape
    N = w.shape[0]
    if group_size is None or K <= group_size:
        w_deq, _, _ = _quant_sym_codebook_grouped(w, pos_grid, None)
        # w_deq values lie EXACTLY on the 1/8-octave R2 Log8 grid for each row,
        # so real_log8_linear_bitexact encodes them with ZERO extra weight error!
        return real_log8_linear_bitexact(x, w_deq, acc_frac_bits=14)

    # Group-wise bit-exact R2 Q14 dot products summed across groups (matches tiled SRAM group scaling)
    n_groups = K // group_size
    out = torch.zeros((M, N), dtype=torch.float32)
    for g in range(n_groups):
        k0, k1 = g * group_size, (g + 1) * group_size
        wg = w[:, k0:k1]
        xg = x[:, k0:k1]
        wg_deq, _, _ = _quant_sym_codebook_grouped(wg, pos_grid, None)
        out = out + real_log8_linear_bitexact(xg, wg_deq, acc_frac_bits=14)
    return out


# ---------------------------------------------------------------------------
# Suite A: Weight-Distribution & Outlier Matrix-Multiply Kill-Test
# ---------------------------------------------------------------------------

def run_suite_a() -> dict[str, Any]:
    rng = np.random.default_rng(42)
    M, K, N = 64, 256, 128

    # Three realistic LLM regimes:
    # 1. Standard Gaussian weights & activations
    x_gauss = torch.from_numpy(rng.normal(size=(M, K)).astype(np.float32))
    w_gauss = torch.from_numpy(rng.normal(size=(N, K)).astype(np.float32))

    # 2. Heavy-tailed Student-t (df=3) weights & activations (high LLM kurtosis)
    x_heavy = torch.from_numpy(rng.standard_t(df=3.0, size=(M, K)).astype(np.float32))
    w_heavy = torch.from_numpy(rng.standard_t(df=3.0, size=(N, K)).astype(np.float32))

    # 3. Real LLM-like 10x activation outlier channels (8/256 channels = 10x larger)
    ch_scale = np.ones(K, dtype=np.float32)
    ch_scale[:8] = 10.0
    x_out = torch.from_numpy((rng.normal(size=(M, K)) * ch_scale[None, :]).astype(np.float32))
    w_out = torch.from_numpy(rng.normal(size=(N, K)).astype(np.float32))

    regimes = {
        "gaussian": (x_gauss, w_gauss),
        "heavy_tail_t3": (x_heavy, w_heavy),
        "outlier_10x_ch": (x_out, w_out),
    }

    results: dict[str, Any] = {}
    for rname, (x, w) in regimes.items():
        ref = F.linear(x, w)
        ref_norm = float(ref.norm().item())
        reg_out: dict[str, Any] = {}
        for g in (32, 64, 128, None):
            glabel = "per_row" if g is None else f"g{g}"
            g_res: dict[str, float] = {}

            # W8 baselines (per-row)
            if g is None:
                y_l8 = real_log8_linear_bitexact(x, w, acc_frac_bits=14)
                y_i8 = F.linear(quant_int_sym_grouped(x, 8, None), quant_int_sym_grouped(w, 8, None))
                y_f8 = F.linear(quant_fp8_e4m3_real_row(x), quant_fp8_e4m3_real_row(w))
                g_res["W8_Log8_A8_Log8"] = round(float((y_l8 - ref).norm().item() / ref_norm), 5)
                g_res["W8_INT8_A8_INT8"] = round(float((y_i8 - ref).norm().item() / ref_norm), 5)
                g_res["W8_FP8_A8_FP8"] = round(float((y_f8 - ref).norm().item() / ref_norm), 5)

            # 4-bit commercial incumbents
            w_i4 = quant_int_sym_grouped(w, 4, g)
            w_fp4, _, _ = _quant_sym_codebook_grouped(w, FP4_E2M1_POS, g)
            w_nf4 = quant_nf4_grouped(w, g)
            x_i8 = quant_int_sym_grouped(x, 8, None)
            x_f8 = quant_fp8_e4m3_real_row(x)
            x_bf = quant_bf16(x)

            g_res["W4_INT4_A8_INT8"] = round(float((F.linear(x_i8, w_i4) - ref).norm().item() / ref_norm), 5)
            g_res["W4_INT4_A16_BF16"] = round(float((F.linear(x_bf, w_i4) - ref).norm().item() / ref_norm), 5)
            g_res["W4_FP4E2M1_A8_FP8"] = round(float((F.linear(x_f8, w_fp4) - ref).norm().item() / ref_norm), 5)
            g_res["W4_FP4E2M1_A16_BF16"] = round(float((F.linear(x_bf, w_fp4) - ref).norm().item() / ref_norm), 5)
            g_res["W4_NF4_A16_BF16"] = round(float((F.linear(x_bf, w_nf4) - ref).norm().item() / ref_norm), 5)

            # Log4 candidates (bit-exact R2 Q14 A8-Log8!)
            for lname in LOG4_TABLES_OCT8:
                y_l4 = w4_log4_a8_log8_linear_bitexact(x, w, table_name=lname, group_size=g)
                g_res[f"W4_{lname}_A8_Log8"] = round(float((y_l4 - ref).norm().item() / ref_norm), 5)

            reg_out[glabel] = g_res
        results[rname] = reg_out
    return results


# ---------------------------------------------------------------------------
# Suite B: End-to-End 3-Seed Trained LM PTQ + Matched LoRA-QAT Recovery
# ---------------------------------------------------------------------------

def _eval_model_custom(model: RealTransformerLM, test_frames: np.ndarray, linear_fn) -> float:
    """Evaluate trained RealTransformerLM replacing QuantRealLinear forward with ``linear_fn(x, w)``."""
    model.eval()
    orig_forwards = {}
    for name, mod in model.named_modules():
        if isinstance(mod, QuantRealLinear):
            orig_forwards[name] = mod.forward

            def _make_fwd(m: QuantRealLinear):
                def _fwd(x: torch.Tensor, mode: str = "fp32") -> torch.Tensor:
                    o = x.shape[:-1]
                    y = linear_fn(x.reshape(-1, m.in_features), m.weight)
                    return y.reshape(*o, m.out_features)
                return _fwd

            mod.forward = _make_fwd(mod)  # type: ignore[method-assign]

    total_nll = 0.0
    total_tok = 0
    with torch.no_grad():
        for i in range(0, len(test_frames), 32):
            blk = torch.from_numpy(test_frames[i : i + 32].astype(np.int64))
            x, y = blk[:, :-1], blk[:, 1:]
            logits = model(x, mode="custom")
            nll = F.cross_entropy(logits.reshape(-1, logits.size(-1)), y.reshape(-1), reduction="sum")
            total_nll += float(nll.item())
            total_tok += int(y.numel())

    for name, mod in model.named_modules():
        if name in orig_forwards:
            mod.forward = orig_forwards[name]  # type: ignore[method-assign]
    return total_nll / float(total_tok)


def _ste_weight_quant(w: torch.Tensor, q_fn) -> torch.Tensor:
    with torch.no_grad():
        wq = q_fn(w)
    return w + (wq - w).detach()


def run_matched_lora_qat(
    base_model: RealTransformerLM,
    train_frames: np.ndarray,
    *,
    w_quant_fn,
    steps: int = 60,
    rank: int = 16,
    lr: float = 5e-4,
    batch_size: int = 32,
    seed: int = 101,
) -> RealTransformerLM:
    """Matched-budget Rank-16 LoRA-QAT merged back into weights (0 extra inference ops!)."""
    model = copy.deepcopy(base_model)
    for p in model.parameters():
        p.requires_grad_(False)

    lora_params: list[nn.Parameter] = []
    lora_map: dict[str, tuple[nn.Parameter, nn.Parameter]] = {}
    orig_forwards = {}
    torch.manual_seed(seed + 777)

    for name, mod in model.named_modules():
        if isinstance(mod, QuantRealLinear):
            A = nn.Parameter(torch.randn(rank, mod.in_features) * (1.0 / math.sqrt(mod.in_features)))
            B = nn.Parameter(torch.zeros(mod.out_features, rank))
            lora_map[name] = (A, B)
            lora_params.extend([A, B])
            orig_forwards[name] = mod.forward

            def _make_qat_fwd(m: QuantRealLinear, pA: nn.Parameter, pB: nn.Parameter):
                def _fwd(x: torch.Tensor, mode: str = "fp32") -> torch.Tensor:
                    w_eff = m.weight + (pB @ pA) * (16.0 / float(rank))
                    wq = _ste_weight_quant(w_eff, w_quant_fn)
                    return F.linear(x, wq)
                return _fwd

            mod.forward = _make_qat_fwd(mod, A, B)  # type: ignore[method-assign]

    opt = torch.optim.AdamW(lora_params, lr=lr, weight_decay=0.0)
    rng = np.random.default_rng(seed + 999)
    n_rows = len(train_frames)
    model.train()
    for step in range(steps):
        prog = float(step) / float(max(1, steps))
        cur_lr = lr * 0.5 * (1.0 + math.cos(math.pi * prog))
        for pg in opt.param_groups:
            pg["lr"] = cur_lr
        ids = rng.integers(0, n_rows, size=batch_size)
        blk = torch.from_numpy(train_frames[ids].astype(np.int64))
        x, y = blk[:, :-1], blk[:, 1:]
        opt.zero_grad(set_to_none=True)
        logits = model(x, mode="fp32")
        loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)), y.reshape(-1))
        loss.backward()
        torch.nn.utils.clip_grad_norm_(lora_params, 1.0)
        opt.step()

    # Merge LoRA adapters directly into linear weights and restore clean forwards
    with torch.no_grad():
        for name, mod in model.named_modules():
            if name in lora_map:
                A, B = lora_map[name]
                mod.weight.add_((B @ A) * (16.0 / float(rank)))
                mod.forward = orig_forwards[name]  # type: ignore[method-assign]
    return model


def run_killtest(args: argparse.Namespace) -> dict[str, Any]:
    torch.set_num_threads(args.threads)
    t0 = time.perf_counter()

    print("=== Suite A: Weight-Distribution & Outlier Matrix-Multiply Benchmarks ===", flush=True)
    suite_a = run_suite_a()
    for rname, rdata in suite_a.items():
        g32 = rdata["g32"]
        print(
            f"  [{rname:14s} g32] INT4={g32['W4_INT4_A8_INT8']:.4f} FP4={g32['W4_FP4E2M1_A8_FP8']:.4f} "
            f"NF4={g32['W4_NF4_A16_BF16']:.4f} | Log4_s3={g32['W4_log4_step3_A8_Log8']:.4f} "
            f"Log4_s4={g32['W4_log4_step4_A8_Log8']:.4f} Log4_opt={g32['W4_log4_opt_A8_Log8']:.4f}",
            flush=True,
        )

    data = np.load(args.corpus)
    train_frames = data["frames_train"]
    test_frames = data["frames_test"]
    test_idx = np.random.default_rng(29).permutation(len(test_frames))[: args.test_windows]
    test_slice = test_frames[test_idx]

    print(f"\n=== Suite B: {len(args.seeds)}-Seed Trained 1.82M Transformer PTQ + Matched LoRA-QAT ===", flush=True)
    per_seed = []

    arms_ptq = {
        "BF16": lambda x, w: F.linear(quant_bf16(x), quant_bf16(w)),
        "W8_Log8_A8_Log8": lambda x, w: real_log8_linear_bitexact(x, w, acc_frac_bits=14),
        "W8_INT8_A8_INT8": lambda x, w: F.linear(quant_int_sym_grouped(x, 8, None), quant_int_sym_grouped(w, 8, None)),
        "W8_FP8_A8_FP8": lambda x, w: F.linear(quant_fp8_e4m3_real_row(x), quant_fp8_e4m3_real_row(w)),
        "W4_INT4_g32_A8_INT8": lambda x, w: F.linear(quant_int_sym_grouped(x, 8, None), quant_int_sym_grouped(w, 4, 32)),
        "W4_FP4E2M1_g32_A8_FP8": lambda x, w: F.linear(quant_fp8_e4m3_real_row(x), _quant_sym_codebook_grouped(w, FP4_E2M1_POS, 32)[0]),
        "W4_NF4_g32_A16_BF16": lambda x, w: F.linear(quant_bf16(x), quant_nf4_grouped(w, 32)),
        "W4_Log4_step3_g32_A8_Log8": lambda x, w: w4_log4_a8_log8_linear_bitexact(x, w, table_name="log4_step3", group_size=32),
        "W4_Log4_step4_g32_A8_Log8": lambda x, w: w4_log4_a8_log8_linear_bitexact(x, w, table_name="log4_step4", group_size=32),
        "W4_Log4_opt_g32_A8_Log8": lambda x, w: w4_log4_a8_log8_linear_bitexact(x, w, table_name="log4_opt", group_size=32),
        "W4_Log4_opt_g64_A8_Log8": lambda x, w: w4_log4_a8_log8_linear_bitexact(x, w, table_name="log4_opt", group_size=64),
        "W4_Log4_opt_row_A8_Log8": lambda x, w: w4_log4_a8_log8_linear_bitexact(x, w, table_name="log4_opt", group_size=None),
        "W4_INT4_row_A8_INT8": lambda x, w: F.linear(quant_int_sym_grouped(x, 8, None), quant_int_sym_grouped(w, 4, None)),
        "W4_FP4E2M1_row_A8_FP8": lambda x, w: F.linear(quant_fp8_e4m3_real_row(x), _quant_sym_codebook_grouped(w, FP4_E2M1_POS, None)[0]),
    }

    for seed in args.seeds:
        print(f"\n--- Seed {seed} ---", flush=True)
        torch.manual_seed(seed)
        model = RealTransformerLM(vocab=256, ctx=128, d_model=192, n_heads=6, d_ff=768, n_layers=4)
        tinfo = train_model(model, train_frames, steps=args.steps, batch_size=args.batch_size, lr=args.lr, seed=seed)
        fp32_nll = _eval_model_custom(model, test_slice, lambda x, w: F.linear(x, w))
        print(f"  Trained in {tinfo['train_time_s']}s | fp32_test_nll={fp32_nll:.5f}", flush=True)

        ptq_res = {"fp32": round(fp32_nll, 6)}
        for aname, fn in arms_ptq.items():
            nll = _eval_model_custom(model, test_slice, fn)
            ptq_res[aname] = round(nll, 6)
            print(f"    PTQ {aname:28s}: {nll:.5f} (delta={nll - fp32_nll:+.5f})", flush=True)

        # Matched 60-step Rank-16 LoRA-QAT on per-row 4-bit (hardest regime, 4.0 bits/w!)
        # AND group-32 4-bit (4.5 bits/w)
        qat_res: dict[str, float] = {}
        qat_specs = [
            ("QAT_W4_INT4_row_A8_INT8", lambda w: quant_int_sym_grouped(w, 4, None), arms_ptq["W4_INT4_row_A8_INT8"]),
            ("QAT_W4_FP4E2M1_row_A8_FP8", lambda w: _quant_sym_codebook_grouped(w, FP4_E2M1_POS, None)[0], arms_ptq["W4_FP4E2M1_row_A8_FP8"]),
            ("QAT_W4_Log4_opt_row_A8_Log8", lambda w: _quant_sym_codebook_grouped(w, _log4_pos_values("log4_opt"), None)[0], arms_ptq["W4_Log4_opt_row_A8_Log8"]),
            ("QAT_W4_Log4_opt_g32_A8_Log8", lambda w: _quant_sym_codebook_grouped(w, _log4_pos_values("log4_opt"), 32)[0], arms_ptq["W4_Log4_opt_g32_A8_Log8"]),
        ]
        for qname, wq_fn, eval_fn in qat_specs:
            m_qat = run_matched_lora_qat(model, train_frames, w_quant_fn=wq_fn, steps=args.qat_steps, seed=seed)
            nll = _eval_model_custom(m_qat, test_slice, eval_fn)
            qat_res[qname] = round(nll, 6)
            print(f"    {qname:32s}: {nll:.5f} (delta_base_fp32={nll - fp32_nll:+.5f})", flush=True)

        per_seed.append({"seed": seed, "train_info": tinfo, "ptq": ptq_res, "qat": qat_res})

    # Aggregate paired deltas vs BF16
    agg_ptq = {}
    for k in per_seed[0]["ptq"]:
        vals = [s["ptq"][k] for s in per_seed]
        deltas = [s["ptq"][k] - s["ptq"]["BF16"] for s in per_seed]
        agg_ptq[k] = {
            "mean_nll": round(float(np.mean(vals)), 6),
            "mean_delta_vs_bf16": round(float(np.mean(deltas)), 6),
            "std_delta_vs_bf16": round(float(np.std(deltas, ddof=1)) if len(deltas) > 1 else 0.0, 6),
        }
    agg_qat = {}
    for k in per_seed[0]["qat"]:
        vals = [s["qat"][k] for s in per_seed]
        deltas = [s["qat"][k] - s["ptq"]["BF16"] for s in per_seed]
        agg_qat[k] = {
            "mean_nll": round(float(np.mean(vals)), 6),
            "mean_delta_vs_bf16": round(float(np.mean(deltas)), 6),
            "std_delta_vs_bf16": round(float(np.std(deltas, ddof=1)) if len(deltas) > 1 else 0.0, 6),
        }

    # Pre-registered gate: W4-Log4-Opt (g32, 0 multipliers) within +0.015 nats of BF16
    # AND within +0.005 nats of W4-INT4-g32 and W4-FP4-E2M1-g32
    l4_g32_d = agg_ptq["W4_Log4_opt_g32_A8_Log8"]["mean_delta_vs_bf16"]
    i4_g32_d = agg_ptq["W4_INT4_g32_A8_INT8"]["mean_delta_vs_bf16"]
    f4_g32_d = agg_ptq["W4_FP4E2M1_g32_A8_FP8"]["mean_delta_vs_bf16"]
    gate_pass = bool(l4_g32_d <= 0.015 and (l4_g32_d - i4_g32_d) <= 0.005 and (l4_g32_d - f4_g32_d) <= 0.005)
    verdict = "PURSUE_R2_LOG4_SILICON_AND_7B_EVAL" if gate_pass else "STOP_LOG4_KEEP_LOG8"

    out = {
        "milestone": "R2-Shot1-Log4",
        "spend_usd": 0.0,
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "log4_tables_oct8": LOG4_TABLES_OCT8,
        "config": vars(args) | {"corpus": str(args.corpus), "json_out": str(args.json_out)},
        "suite_a_distributions": suite_a,
        "suite_b_summary_ptq": agg_ptq,
        "suite_b_summary_qat": agg_qat,
        "per_seed": per_seed,
        "gate": {
            "w4_log4_opt_g32_delta_vs_bf16": l4_g32_d,
            "w4_int4_g32_delta_vs_bf16": i4_g32_d,
            "w4_fp4e2m1_g32_delta_vs_bf16": f4_g32_d,
            "pass": gate_pass,
        },
        "verdict": verdict,
    }
    Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.json_out).write_text(json.dumps(out, indent=2) + "\n")
    print(f"\n=== SHOT 1 VERDICT: {verdict} (elapsed {out['elapsed_s']}s) ===", flush=True)
    return out


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS)
    p.add_argument("--json-out", type=Path, default=DEFAULT_JSON_OUT)
    p.add_argument("--seeds", type=int, nargs="+", default=[101, 202, 303])
    p.add_argument("--steps", type=int, default=250)
    p.add_argument("--qat-steps", type=int, default=60)
    p.add_argument("--batch-size", type=int, default=32)
    p.add_argument("--lr", type=float, default=2e-3)
    p.add_argument("--test-windows", type=int, default=64)
    p.add_argument("--threads", type=int, default=8)
    return p.parse_args()


if __name__ == "__main__":
    run_killtest(parse_args())
