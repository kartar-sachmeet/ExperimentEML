#!/usr/bin/env python3
"""Milestone R3-1b Software Kill-Test (Gate Item 4 + Complex-LLM & FP8-Q10 Audit).

Directly tests Claude's adversarial findings and the user's complex-weight LLM question:
  1. Same-range-bin radar (0 dB clutter + weak target in ONE range bin) AND
     intra-block multi-decade array weighting / spectral whitening dot products where
     a single block exponent CANNOT rescue linear INT8x2.
  2. Matched Q10 fixed-point accumulator accuracy for FP8-E4M3x2 vs R3 CLog8 vs INT8x2
     (with block scaling applied fairly to ALL formats, NO per-output k_min subtractor).
  3. 2D Polar-Paired Q/K RoPE (8 bits/real scalar, 1x HBM) & Native Complex-Linear
     Layer (4 bits/effective real entry) comparing CLog8 vs block-scaled INT8x2 vs
     FP8-E4M3x2 (Q10 & FP32) vs BF16x2.
  4. Exhaustive all-256-angle x 256-k decoder check (65,536 pairs at Q10 & Q14).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import numpy as np

from experiments.r3_complex_log8.formats import (
    QuarterWaveExp2LUT,
    R3Tile,
    decode_int8_complex,
    quantize_bf16_complex,
    quantize_fp8_e4m3_complex,
    quantize_fp8_e4m3_real,
    quantize_int8_complex,
)

_R3_Q10_NOSHIFT = R3Tile(acc_frac_bits=10, default_subdiv=16, use_max_shift=False, lut_arch="decomposed_logtrig")
_R3_Q14_NOSHIFT = R3Tile(acc_frac_bits=14, default_subdiv=16, use_max_shift=False, lut_arch="decomposed_logtrig")


def qf_fp8_complex_dot(a: np.ndarray, b: np.ndarray, frac_bits: int = 10) -> np.ndarray:
    """Bit-accurate FP8-E4M3x2 complex dot with fixed-point Q{frac_bits} Flat accumulation
    (matching Claude's routed fp8x2.sv hardware: inputs block-scaled to |.| <= 1.0)."""
    a = np.asarray(a, dtype=np.complex128)
    b = np.asarray(b, dtype=np.complex128)
    sa = max(float(np.max(np.abs(a))), 1e-30)
    sb = max(float(np.max(np.abs(b))), 1e-30)
    # Match quantize_fp8_e4m3_complex: shared complex peak -> [-448, 448], then normalize by 448 -> [-1, 1]
    an_re, s_ar = quantize_fp8_e4m3_real(a.real)
    an_im, s_ai = quantize_fp8_e4m3_real(a.imag)
    bn_re, s_br = quantize_fp8_e4m3_real(b.real)
    bn_im, s_bi = quantize_fp8_e4m3_real(b.imag)
    # Re-scale to unit complex block peak (sa, sb)
    ar = (an_re.astype(np.float64) * float(s_ar)) / sa
    ai = (an_im.astype(np.float64) * float(s_ai)) / sa
    br = (bn_re.astype(np.float64) * float(s_br)) / sb
    bi = (bn_im.astype(np.float64) * float(s_bi)) / sb
    scale_q = float(1 << frac_bits)
    p_rr = np.trunc(ar * br * scale_q)
    p_ii = np.trunc(ai * bi * scale_q)
    p_ri = np.trunc(ar * bi * scale_q)
    p_ir = np.trunc(ai * br * scale_q)
    acc_re = np.sum(p_rr - p_ii, axis=-1) / scale_q
    acc_im = np.sum(p_ri + p_ir, axis=-1) / scale_q
    return (acc_re + 1j * acc_im) * (sa * sb)


def q10_fp8_complex_dot(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return qf_fp8_complex_dot(a, b, frac_bits=10)


def q14_fp8_complex_dot(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return qf_fp8_complex_dot(a, b, frac_bits=14)


def q10_r3_block_complex_dot(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Exact routed R3 lean Q10 complex dot with ONE shared block exponent per vector."""
    sa = _R3_Q10_NOSHIFT.encode_clog8(np.asarray(a, dtype=np.complex128))
    sb = _R3_Q10_NOSHIFT.encode_clog8(np.asarray(b, dtype=np.complex128))
    return _R3_Q10_NOSHIFT.clog8_dot(sa, sb)


def q14_r3_block_complex_dot(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Exact R3 Q14 complex dot (no per-output max-shift) with ONE shared block exponent."""
    sa = _R3_Q14_NOSHIFT.encode_clog8(np.asarray(a, dtype=np.complex128))
    sb = _R3_Q14_NOSHIFT.encode_clog8(np.asarray(b, dtype=np.complex128))
    return _R3_Q14_NOSHIFT.clog8_dot(sa, sb)


def block_int8_complex_dot(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    ar, ai, sa = quantize_int8_complex(np.asarray(a, dtype=np.complex128))
    br, bi, sb = quantize_int8_complex(np.asarray(b, dtype=np.complex128))
    aq = decode_int8_complex(ar, ai, sa)
    bq = decode_int8_complex(br, bi, sb)
    return np.sum(aq * bq, axis=-1)


def block_fp8_fp32acc_complex_dot(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    aq = quantize_fp8_e4m3_complex(np.asarray(a, dtype=np.complex128))
    bq = quantize_fp8_e4m3_complex(np.asarray(b, dtype=np.complex128))
    return np.sum(aq * bq, axis=-1)


def block_bf16_complex_dot(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    aq = quantize_bf16_complex(np.asarray(a, dtype=np.complex128))
    bq = quantize_bf16_complex(np.asarray(b, dtype=np.complex128))
    return np.sum(aq * bq, axis=-1)


def test_1a_same_bin_radar() -> dict:
    """Same-range-bin 64-element phased array: 0 dB clutter at +18 deg + weak target
    at -24 deg INSIDE THE SAME RANGE BIN (single block scale cannot separate them)."""
    rng = np.random.default_rng(101)
    M = 64
    n = np.arange(M, dtype=np.float64)

    def steer(deg: float) -> np.ndarray:
        return np.exp(1j * math.pi * n * math.sin(math.radians(deg))) / math.sqrt(M)

    a_clut = steer(18.0)
    a_targ = steer(-24.0)
    win = np.blackman(M)
    win = win / np.linalg.norm(win)

    results = {}
    for targ_db in (-20, -30, -40, -50):
        targ_amp = 10.0 ** (targ_db / 20.0)
        errs = {k: [] for k in ("r3_q10", "int8_blk", "fp8_q10", "fp8_fp32", "bf16")}
        for _ in range(64):
            phi_c = rng.uniform(0, 2 * math.pi)
            phi_t = rng.uniform(0, 2 * math.pi)
            x = 1.0 * np.exp(1j * phi_c) * a_clut + targ_amp * np.exp(1j * phi_t) * a_targ
            w = np.conj(a_targ) * win
            ref = np.sum(x * w)
            for name, fn in (
                ("r3_q10", lambda: q10_r3_block_complex_dot(x, w)),
                ("int8_blk", lambda: block_int8_complex_dot(x, w)),
                ("fp8_q10", lambda: q10_fp8_complex_dot(x, w)),
                ("fp8_fp32", lambda: block_fp8_fp32acc_complex_dot(x, w)),
                ("bf16", lambda: block_bf16_complex_dot(x, w)),
            ):
                val = fn()
                errs[name].append(abs(val - ref) / max(abs(ref), 1e-30))
        results[f"{targ_db}dB"] = {k: round(float(np.median(v)), 5) for k, v in errs.items()}
    return results


def test_1b_intrablock_multidecade_dot() -> dict:
    """True intra-block wide-dynamic-range dot product: ONE vector of length 256
    whose components span 3-5 decades INSIDE ONE BLOCK."""
    rng = np.random.default_rng(202)
    N = 256
    cases = {}
    for case_name, exp_x, exp_w in (
        ("whitening_inverse_filter_3dec", -1.5, +1.5),
        ("whitening_inverse_filter_4dec", -2.0, +2.0),
        ("whitening_inverse_filter_5dec", -2.5, +2.5),
        ("heavy_tail_taper_3dec", -1.5, -0.5),
    ):
        errs = {k: [] for k in ("r3_q10", "r3_q14", "int8_blk", "fp8_q10", "fp8_q14", "fp8_fp32", "bf16")}
        idx = np.linspace(0.0, 1.0, N)
        for _ in range(128):
            mag_x = 10.0 ** (exp_x * idx) * rng.uniform(0.7, 1.3, size=N)
            mag_w = 10.0 ** (exp_w * idx) * rng.uniform(0.7, 1.3, size=N)
            x = mag_x * np.exp(1j * rng.uniform(0, 2 * math.pi, size=N))
            w = mag_w * np.exp(1j * rng.uniform(0, 2 * math.pi, size=N))
            ref = np.sum(x * w)
            for name, fn in (
                ("r3_q10", lambda: q10_r3_block_complex_dot(x, w)),
                ("r3_q14", lambda: q14_r3_block_complex_dot(x, w)),
                ("int8_blk", lambda: block_int8_complex_dot(x, w)),
                ("fp8_q10", lambda: q10_fp8_complex_dot(x, w)),
                ("fp8_q14", lambda: q14_fp8_complex_dot(x, w)),
                ("fp8_fp32", lambda: block_fp8_fp32acc_complex_dot(x, w)),
                ("bf16", lambda: block_bf16_complex_dot(x, w)),
            ):
                val = fn()
                errs[name].append(abs(val - ref) / max(abs(ref), 1e-30))
        cases[case_name] = {k: round(float(np.median(v)), 5) for k, v in errs.items()}
    return cases


def test_2_complex_llm_and_polar_pairing() -> dict:
    """2A) 2D Polar-Paired Q/K RoPE at 8 bits/real scalar (1x HBM bandwidth!)
       2B) Native Complex-Linear layer (W in C^{64x64}: 16b weight = 4 bits/effective real)
           with 3-decade channel scaling (heavy-tailed outliers + normal channels in ONE dot)."""
    rng = np.random.default_rng(303)
    D = 128
    L = 256
    q_real = rng.standard_normal((L, D))
    k_real = rng.standard_normal((L, D))
    outlier_scale = np.ones(D)
    outlier_scale[:8] = 15.0
    q_real *= outlier_scale
    k_real *= outlier_scale
    freqs = 10000.0 ** (-np.arange(0, D, 2) / D)
    pos = np.arange(L)[:, None]
    ang = pos * freqs[None, :]
    q_c = (q_real[:, 0::2] + 1j * q_real[:, 1::2]) * np.exp(1j * ang)
    k_c = (k_real[:, 0::2] + 1j * k_real[:, 1::2]) * np.exp(1j * ang)
    q_vec = q_c[-1]
    ref_logits = np.real(k_c @ np.conj(q_vec)) / math.sqrt(D)
    ref_probs = np.exp(ref_logits - np.max(ref_logits))
    ref_probs /= np.sum(ref_probs)

    def eval_attn_kl(logits: np.ndarray) -> dict:
        p = np.exp(logits - np.max(logits))
        p /= np.sum(p)
        kl = float(np.sum(ref_probs * np.log(np.maximum(ref_probs, 1e-30) / np.maximum(p, 1e-30))))
        l2 = float(np.linalg.norm(logits - ref_logits) / np.linalg.norm(ref_logits))
        top1 = int(np.argmax(logits) == np.argmax(ref_logits))
        return {"rel_l2": round(l2, 5), "softmax_kl": round(kl, 6), "top1_match": top1}

    def real_log8_quant(v: np.ndarray) -> np.ndarray:
        s = max(float(np.max(np.abs(v))), 1e-30)
        vn = v / s
        nz = np.abs(vn) > 0
        out = np.zeros_like(vn)
        k = np.clip(np.round(-8.0 * np.log2(np.maximum(np.abs(vn[nz]), 1e-30))), 0, 126)
        out[nz] = np.sign(vn[nz]) * (2.0 ** (-k / 8.0))
        return out * s

    q_rl8 = real_log8_quant(np.concatenate([q_vec.real, q_vec.imag]))
    k_rl8 = np.array([real_log8_quant(np.concatenate([row.real, row.imag])) for row in k_c])
    logits_rl8 = (k_rl8 @ q_rl8) / math.sqrt(D)

    logits_r3_q10 = np.array([np.real(q10_r3_block_complex_dot(row, np.conj(q_vec))) / math.sqrt(D) for row in k_c])
    logits_int8 = np.array([np.real(block_int8_complex_dot(row, np.conj(q_vec))) / math.sqrt(D) for row in k_c])
    logits_fp8_q10 = np.array([np.real(q10_fp8_complex_dot(row, np.conj(q_vec))) / math.sqrt(D) for row in k_c])
    logits_fp8_fp32 = np.array([np.real(block_fp8_fp32acc_complex_dot(row, np.conj(q_vec))) / math.sqrt(D) for row in k_c])

    # 2B: Native Complex-Linear Layer (W in C^{64x64}: 16b weight = 4 bits/effective real!)
    Hc = 64
    s_row = 10.0 ** np.linspace(0, -1.5, Hc)[:, None]
    s_col = 10.0 ** np.linspace(0, -1.5, Hc)[None, :]
    W = (rng.standard_normal((Hc, Hc)) + 1j * rng.standard_normal((Hc, Hc))) * s_row * s_col
    # Counter-weighted input (like un-smoothed LLM outlier channels: large X on small-W channels!)
    X = (rng.standard_normal((32, Hc)) + 1j * rng.standard_normal((32, Hc))) * (10.0 ** np.linspace(-1.5, 0, Hc))[None, :]
    Y_ref = X @ W.T

    def eval_complex_gemm(fn) -> float:
        Y = np.zeros_like(Y_ref)
        for b in range(X.shape[0]):
            for o in range(Hc):
                Y[b, o] = fn(X[b], W[o])
        return round(float(np.linalg.norm(Y - Y_ref) / np.linalg.norm(Y_ref)), 5)

    return {
        "polar_paired_rope_8b_per_real": {
            "real_log8_1_8oct": eval_attn_kl(logits_rl8),
            "r3_clog8_q10_block": eval_attn_kl(logits_r3_q10),
            "int8x2_block": eval_attn_kl(logits_int8),
            "fp8_e4m3x2_q10_block": eval_attn_kl(logits_fp8_q10),
            "fp8_e4m3x2_fp32_block": eval_attn_kl(logits_fp8_fp32),
        },
        "native_complex_linear_4b_eff_real_gemm_rel_l2": {
            "r3_clog8_q10_block": eval_complex_gemm(q10_r3_block_complex_dot),
            "r3_clog8_q14_block": eval_complex_gemm(q14_r3_block_complex_dot),
            "int8x2_block": eval_complex_gemm(block_int8_complex_dot),
            "fp8_e4m3x2_q10_block": eval_complex_gemm(q10_fp8_complex_dot),
            "fp8_e4m3x2_q14_block": eval_complex_gemm(q14_fp8_complex_dot),
            "fp8_e4m3x2_fp32_block": eval_complex_gemm(block_fp8_fp32acc_complex_dot),
            "bf16x2": eval_complex_gemm(block_bf16_complex_dot),
        },
    }


def test_3_exhaustive_256_angles() -> dict:
    """Verify Factored LogTrig33 + Exp2_64 vs joint_2d across ALL 256 angles x 256 k (65,536 pairs)."""
    out = {}
    for fb in (10, 14):
        lut_fac = QuarterWaveExp2LUT(acc_frac_bits=fb, lut_arch="decomposed_logtrig")
        lut_2d = QuarterWaveExp2LUT(acc_frac_bits=fb, lut_arch="joint_2d")
        ks = np.repeat(np.arange(0, 256, dtype=np.int32), 256)
        ths = np.tile(np.arange(0, 256, dtype=np.int32), 256)
        nz = np.ones_like(ks, dtype=bool)
        rf, if_ = lut_fac.decode_polar_terms(ks, ths, nz, subdiv=16)
        r2, i2 = lut_2d.decode_polar_terms(ks, ths, nz, subdiv=16)
        max_lsb = int(max(np.max(np.abs(rf - r2)), np.max(np.abs(if_ - i2))))
        rmse = float(np.sqrt(np.mean(((rf - r2) ** 2 + (if_ - i2) ** 2) / 2.0)) / (1 << fb))
        out[f"Q{fb}"] = {"total_pairs_checked": int(ks.size), "max_lsb_diff_vs_2d": max_lsb, "rms_err": round(rmse, 7)}
    return out


def main() -> None:
    report = {
        "test_1a_same_bin_radar_median_rel_err": test_1a_same_bin_radar(),
        "test_1b_intrablock_multidecade_dot_median_rel_err": test_1b_intrablock_multidecade_dot(),
        "test_2_complex_llm_and_polar_pairing": test_2_complex_llm_and_polar_pairing(),
        "test_3_exhaustive_256_angle_decoder": test_3_exhaustive_256_angles(),
    }
    print(json.dumps(report, indent=2))
    out_path = Path("/home/sachmeet/.gemini/antigravity-cli/brain/1f48ac52-3a41-4e30-bb18-6a587896d466/scratch/r3_1b_killtest.json")
    out_path.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
