#!/usr/bin/env python3
"""Pre-registered $0 Equal-Byte Complex-Linear LM Kill-Test (Milestone R3-2).

Directly implements Codex's Section 6 falsification protocol from
``docs/research/R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.md`` on the repo's
pinned, decontaminated byte-level corpus ``experiments/eml_lm_scaling/b3_corpus_ctx128.npz``.

Three strictly controlled Transformer architectures (L=4, ctx=128, vocab=256,
identical data order, optimizer, schedule, and paired seeds):
  1. real_dense        (d=192, H=6, d_head=32, d_ff=768)   -> 1,769,472 linear params (1.000x)
  2. complex_eq_width  (d_c=96, H=6, d_head_c=16, d_ff_c=384) -> 884,736 linear scalars (0.500x)
  3. complex_eq_params (d_c=128, H=8, d_head_c=16, d_ff_c=608) -> 1,769,472 linear scalars (1.000x)

Evaluates all 10 pre-registered deployment arms (A-J) plus closed-loop RTL
``flat_to_sheet_reenc`` (Codex §4D) and real-activation dynamic-range diagnostics:
  Real-Dense arms:
    A: Real BF16 (quality reference)
    B: Real Log8 Mode 0 (bit-exact R2/R3 1/8-oct + Q14 hardware LUT)
    C: Real Grouped INT8 (per-row and group-32)
    D: Real FP8-E4M3
    E: Real Grouped INT4 (group-32 W4A8 and W4A16 — equal-byte competitor)
  Complex-Linear arms (on BOTH equal-width and equal-params):
    F:  Complex BF16x2 (isolates expressiveness before quantization)
    G0: Complex INT8x2 (unequalized per-row)
    G1: Complex Equalized INT8x2 (pow2 SmoothQuant diagonal fit on frames_val, per-row)
    G2: Complex Equalized INT8x2 (pow2 SmoothQuant diagonal fit on frames_val, group-32)
    H1: Complex FP8-E4M3x2 (FP32 accumulation)
    H2: Complex FP8-E4M3x2 (routed Q14 fixed-point truncation/accumulation)
    I:  Complex R3 CLog8 Q10 (bit-exact routed row8_r3_q10_24b, no max-shift)
    J:  Complex R3 CLog8 Q14 (bit-exact routed row8_r3_q14_32b, no max-shift)
    Jr: Complex R3 CLog8 Q14 + bit-exact RTL flat_to_sheet_reenc activation re-encoding

Strict epistemic hygiene:
  - Training uses ONLY ``frames_train``.
  - Static power-of-two SmoothQuant equalizers are fit ONLY on ``frames_val``.
  - Final NLL is measured strictly on untouched ``frames_test``.
"""
from __future__ import annotations

import argparse
import ctypes
import json
import math
import subprocess
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CORPUS = ROOT / "experiments" / "eml_lm_scaling" / "b3_corpus_ctx128.npz"
DEFAULT_JSON_OUT = ROOT / "docs" / "research" / "R3_COMPLEX_LM_KILLTEST.json"

TWO_PI = 2.0 * math.pi


# ---------------------------------------------------------------------------
# Bit-exact Hardware LUTs (matching hardware/r3_complex_pe/r3_1b_rows.sv
# and experiments/r3_complex_log8/formats.py bit-for-bit)
# ---------------------------------------------------------------------------

def _build_r3_luts(acc_frac_bits: int) -> dict[str, torch.Tensor]:
    q_one = 1 << acc_frac_bits
    oct_m = np.arange(33, dtype=np.float64)
    oct_alpha = (TWO_PI / 256.0) * oct_m
    atten_cos64 = np.rint(-64.0 * np.log2(np.cos(oct_alpha))).astype(np.int32)
    atten_sin64 = np.zeros(33, dtype=np.int32)
    atten_sin64[1:] = np.rint(-64.0 * np.log2(np.sin(oct_alpha[1:]))).astype(np.int32)
    sin_zero = np.zeros(33, dtype=np.bool_)
    sin_zero[0] = True

    f64 = np.arange(64, dtype=np.float64)
    exp2_64 = np.rint(q_one * (2.0 ** (-f64 / 64.0))).astype(np.int32)

    return {
        "atten_cos64": torch.from_numpy(atten_cos64),
        "atten_sin64": torch.from_numpy(atten_sin64),
        "sin_zero": torch.from_numpy(sin_zero),
        "exp2_64": torch.from_numpy(exp2_64),
    }


_R3_LUTS = {
    10: _build_r3_luts(10),
    14: _build_r3_luts(14),
}

_CPP_LIB: ctypes.CDLL | None = None
_CPP_SRC = Path(__file__).resolve().parent / "r3_bitexact_kernel.cpp"
_CPP_SO = Path("/tmp/r3_bitexact_kernel.so")


def _get_cpp_lib() -> ctypes.CDLL | None:
    global _CPP_LIB
    if _CPP_LIB is not None:
        return _CPP_LIB
    if not _CPP_SRC.exists():
        return None
    if (not _CPP_SO.exists()) or (_CPP_SO.stat().st_mtime < _CPP_SRC.stat().st_mtime):
        subprocess.run(
            ["g++", "-O3", "-march=native", "-fopenmp", "-shared", "-fPIC", str(_CPP_SRC), "-o", str(_CPP_SO)],
            check=True,
        )
    lib = ctypes.CDLL(str(_CPP_SO))
    c_i32p = ctypes.POINTER(ctypes.c_int32)
    c_u8p = ctypes.POINTER(ctypes.c_uint8)
    c_f32p = ctypes.POINTER(ctypes.c_float)
    lib.r3_clog8_matmul_i32.argtypes = [
        c_i32p, c_i32p, c_f32p, c_i32p, c_i32p, c_f32p,
        c_i32p, c_i32p, c_u8p, c_i32p, c_f32p, c_f32p,
        ctypes.c_int32, ctypes.c_int32, ctypes.c_int32, ctypes.c_int32,
    ]
    lib.real_log8_matmul_i32.argtypes = [
        c_i32p, c_i32p, c_f32p, c_i32p, c_i32p, c_f32p,
        c_i32p, c_f32p,
        ctypes.c_int32, ctypes.c_int32, ctypes.c_int32, ctypes.c_int32,
    ]
    lib.fp8_q14_complex_matmul.argtypes = [
        c_f32p, c_f32p, c_f32p, c_f32p, c_f32p, c_f32p,
        c_f32p, c_f32p,
        ctypes.c_int32, ctypes.c_int32, ctypes.c_int32, ctypes.c_int32,
    ]
    _CPP_LIB = lib
    return _CPP_LIB

# Exact RTL LUTs from hardware/r3_complex_pe/r3_1b_rows.sv lines 570-658
_REENC_LOG2_Q4 = torch.tensor(
    [0, 1, 1, 2, 3, 3, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9,
     9, 10, 10, 11, 11, 12, 12, 13, 13, 14, 14, 14, 15, 15, 15, 15],
    dtype=torch.int32,
)
_REENC_OCT_ANG = torch.tensor(
    [32, 31, 30, 29, 29, 28, 27, 26, 25, 24, 23, 22, 22, 21, 20, 19,
     19, 18, 17, 17, 16, 15, 15, 14, 14, 13, 13, 12, 12, 11, 11, 10,
     10, 9, 9, 9, 8, 8, 8, 7, 7, 7, 6, 6, 6, 6, 5, 5,
     5, 5, 5, 4, 4, 4, 4, 4, 4, 3, 3, 3, 3, 3, 3, 0],
    dtype=torch.int32,
)
_REENC_HYP_BOOST = torch.tensor(
    [8, 8, 7, 7, 6, 6, 6, 5, 5, 5, 4, 4, 4, 3, 3, 3,
     3, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1,
     1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
     0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    dtype=torch.int32,
)


def encode_clog8_ideal(re: torch.Tensor, im: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """Encode complex matrix [..., K] onto CLog8 (u8, th8) with per-row shared scale."""
    r = torch.hypot(re.float(), im.float())
    peak = r.amax(dim=-1, keepdim=True)
    scale = torch.where(peak > 0.0, peak, torch.ones_like(peak))
    r_norm = r / scale
    min_exp = -(254.0 + 0.75) / 16.0
    raw_u = torch.round(1.0 - 16.0 * torch.log2(r_norm.clamp(min=2.0 ** (min_exp - 2.0))))
    u = torch.where(r_norm < (2.0 ** min_exp), torch.zeros_like(raw_u), raw_u.clamp(1.0, 255.0)).to(torch.int32)
    ang = torch.remainder(torch.atan2(im.float(), re.float()), TWO_PI)
    th = torch.remainder(torch.round(ang * (256.0 / TWO_PI)).to(torch.int64), 256).to(torch.int32)
    th = torch.where(u == 0, torch.zeros_like(th), th)
    return u, th, scale


def encode_clog8_rtl_reenc(re: torch.Tensor, im: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """Bit-exact ``flat_to_sheet_reenc`` (r3_1b_rows.sv:529-678) Cartesian->CLog8 encoder.

    Normalizes each row's peak Cartesian magnitude to 23-bit signed full-scale ``(1 << 22)``
    (matching a 24-bit signed Flat accumulator right-aligned to peak) and runs the exact
    zero-multiplier priority encoder + 32-entry ``log2_q4`` + 64-entry ``oct_ang/hyp_boost`` LUTs.
    """
    rf = re.float()
    imf = im.float()
    max_comp = torch.maximum(rf.abs(), imf.abs()).amax(dim=-1, keepdim=True)
    # Peak of |z| can be up to sqrt(2) * max_comp; scale Cartesian comps to fit signed 24b (<= 2^22 - 1)
    cart_scale = torch.where(max_comp > 0.0, max_comp, torch.ones_like(max_comp))
    re_i = torch.round((rf / cart_scale) * float((1 << 22) - 1)).clamp(-(1 << 23) + 1, (1 << 23) - 1).to(torch.int32)
    im_i = torch.round((imf / cart_scale) * float((1 << 22) - 1)).clamp(-(1 << 23) + 1, (1 << 23) - 1).to(torch.int32)

    neg_re = re_i < 0
    neg_im = im_i < 0
    abs_re = re_i.abs()
    abs_im = im_i.abs()
    swap_xy = abs_im > abs_re
    big = torch.where(swap_xy, abs_im, abs_re)
    sml = torch.where(swap_xy, abs_re, abs_im)
    is_zero = big == 0

    def _lod_and_log(val: torch.Tensor) -> torch.Tensor:
        # Exact floor(log2(val)) for 24-bit unsigned int
        v_safe = val.clamp(min=1)
        lod = torch.floor(torch.log2(v_safe.float())).to(torch.int32)
        # Guard float rounding boundary
        lod = torch.where((torch.ones_like(lod) << lod) > v_safe, lod - 1, lod)
        lod = torch.where((torch.ones_like(lod) << (lod + 1)) <= v_safe, lod + 1, lod)
        norm = (v_safe << (23 - lod))
        f5 = (norm >> 18) & 0x1F
        return torch.where(val == 0, torch.zeros_like(lod), (lod << 4) | _REENC_LOG2_Q4[f5])

    log_big = _lod_and_log(big)
    log_sml = _lod_and_log(sml)
    d_raw = torch.where(sml == 0, torch.full_like(log_big, 255), log_big - log_sml)
    d_idx = d_raw.clamp(0, 63)

    oct_ang = _REENC_OCT_ANG[d_idx]
    hyp_boost = _REENC_HYP_BOOST[d_idx]

    q1_ang = torch.where(swap_xy, 64 - oct_ang, oct_ang)
    th_pos_im = torch.where(neg_re, 128 - q1_ang, q1_ang)
    th_full = torch.where(neg_im, (-th_pos_im) & 0xFF, th_pos_im & 0xFF)

    log_mag = log_big + hyp_boost  # in Q4 (1/16-oct)
    # Row reference exponent = max(log_mag) across the row
    ref_exp = log_mag.amax(dim=-1, keepdim=True)
    k_signed = ref_exp - log_mag
    u = torch.where(
        is_zero,
        torch.zeros_like(k_signed),
        (k_signed.clamp(0, 254) + 1),
    ).to(torch.int32)
    th = torch.where(u == 0, torch.zeros_like(th_full), th_full).to(torch.int32)
    # Physical scale corresponding to u=1 (2^{ref_exp / 16} / (2^22 - 1) * cart_scale)
    scale = (2.0 ** (ref_exp.float() / 16.0)) * (cart_scale / float((1 << 22) - 1))
    return u, th, scale


def r3_clog8_linear_bitexact(
    x_re: torch.Tensor,
    x_im: torch.Tensor,
    w_re: torch.Tensor,
    w_im: torch.Tensor,
    *,
    acc_frac_bits: int,
    use_rtl_reenc: bool = False,
    chunk_m: int = 64,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Bit-exact routed ``row8_r3_q10_24b`` / ``row8_r3_q14_32b`` complex linear layer.

    Computes ``y = x @ W^T`` (complex matrix multiply, [M, K] x [N, K]^T -> [M, N])
    with ZERO multipliers, NO per-output k_min subtractor, and exact integer Q10/Q14
    Flat accumulation matching ``hardware/r3_complex_pe/r3_1b_rows.sv``.
    """
    lut = _R3_LUTS[acc_frac_bits]
    atten_cos = lut["atten_cos64"]
    atten_sin = lut["atten_sin64"]
    sin_zero = lut["sin_zero"]
    exp2_64 = lut["exp2_64"]
    q_inv = 1.0 / float(1 << acc_frac_bits)

    if use_rtl_reenc:
        ux, thx, sx = encode_clog8_rtl_reenc(x_re, x_im)
    else:
        ux, thx, sx = encode_clog8_ideal(x_re, x_im)
    # Weights are offline-encoded onto Sheet once at deployment
    uw, thw, sw = encode_clog8_ideal(w_re, w_im)  # [N, K], [N, K], [N, 1]

    M, K = ux.shape
    N = uw.shape[0]
    out_re = torch.empty((M, N), dtype=torch.float32)
    out_im = torch.empty((M, N), dtype=torch.float32)

    lib = _get_cpp_lib()
    if lib is not None:
        ux_c = ux.contiguous().numpy()
        thx_c = thx.contiguous().numpy()
        sx_c = sx.squeeze(-1).contiguous().float().numpy()
        uw_c = uw.contiguous().numpy()
        thw_c = thw.contiguous().numpy()
        sw_c = sw.squeeze(-1).contiguous().float().numpy()
        ac_c = atten_cos.contiguous().numpy()
        as_c = atten_sin.contiguous().numpy()
        sz_c = sin_zero.to(torch.uint8).contiguous().numpy()
        e2_c = exp2_64.contiguous().numpy()
        ore_np = out_re.numpy()
        oim_np = out_im.numpy()
        lib.r3_clog8_matmul_i32(
            ux_c.ctypes.data_as(ctypes.POINTER(ctypes.c_int32)),
            thx_c.ctypes.data_as(ctypes.POINTER(ctypes.c_int32)),
            sx_c.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            uw_c.ctypes.data_as(ctypes.POINTER(ctypes.c_int32)),
            thw_c.ctypes.data_as(ctypes.POINTER(ctypes.c_int32)),
            sw_c.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            ac_c.ctypes.data_as(ctypes.POINTER(ctypes.c_int32)),
            as_c.ctypes.data_as(ctypes.POINTER(ctypes.c_int32)),
            sz_c.ctypes.data_as(ctypes.POINTER(ctypes.c_uint8)),
            e2_c.ctypes.data_as(ctypes.POINTER(ctypes.c_int32)),
            ore_np.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            oim_np.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            M, N, K, acc_frac_bits,
        )
        return out_re, out_im

    uw_b = uw.unsqueeze(0)        # [1, N, K]
    thw_b = thw.unsqueeze(0)      # [1, N, K]
    nz_w = uw_b > 0

    for m0 in range(0, M, chunk_m):
        m1 = min(m0 + chunk_m, M)
        ux_c = ux[m0:m1].unsqueeze(1)      # [mc, 1, K]
        thx_c = thx[m0:m1].unsqueeze(1)    # [mc, 1, K]
        nz = (ux_c > 0) & nz_w             # [mc, N, K]
        k = (ux_c + uw_b - 2).clamp(min=0) # 1/16-octave steps
        th = (thx_c + thw_b) & 0xFF

        q = (th >> 6) & 3
        rem = th & 0x3F
        neg_re = (q == 1) | (q == 2)
        neg_im = (q == 2) | (q == 3)
        odd_q = (q == 1) | (q == 3)
        m_oct = torch.where(rem > 32, 64 - rem, rem)
        swap_cs = torch.where(odd_q, rem < 32, rem > 32)

        k64_base = k << 2
        kc = k64_base + atten_cos[m_oct]
        ks = k64_base + atten_sin[m_oct]
        sz = sin_zero[m_oct]

        k_re = torch.where(swap_cs, ks, kc)
        k_im = torch.where(swap_cs, kc, ks)
        sh_re = k_re >> 6
        sh_im = k_im >> 6
        zero_re = (~nz) | (swap_cs & sz) | (sh_re >= 31)
        zero_im = (~nz) | ((~swap_cs) & sz) | (sh_im >= 31)

        val_re = torch.where(zero_re, torch.zeros_like(k_re), exp2_64[k_re & 0x3F] >> sh_re.clamp(0, 30))
        val_im = torch.where(zero_im, torch.zeros_like(k_im), exp2_64[k_im & 0x3F] >> sh_im.clamp(0, 30))

        t_re = torch.where(neg_re, -val_re, val_re)
        t_im = torch.where(neg_im, -val_im, val_im)

        acc_re = t_re.sum(dim=-1, dtype=torch.int64).float() * q_inv
        acc_im = t_im.sum(dim=-1, dtype=torch.int64).float() * q_inv

        scale_mn = sx[m0:m1] * sw.transpose(0, 1)  # [mc, N]
        out_re[m0:m1] = acc_re * scale_mn
        out_im[m0:m1] = acc_im * scale_mn

    return out_re, out_im


def real_log8_linear_bitexact(
    x: torch.Tensor,
    w: torch.Tensor,
    *,
    acc_frac_bits: int = 14,
    chunk_m: int = 64,
) -> torch.Tensor:
    """Bit-exact Mode 0 Real Log8 (1/8-oct, 8-bit) linear layer matching hardware/r1_local/pe.sv."""
    exp2_8 = _R3_LUTS[acc_frac_bits]["exp2_64"][::8]  # exact 8-entry R1/R2 table
    q_inv = 1.0 / float(1 << acc_frac_bits)

    def _enc(t: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        tf = t.float()
        peak = tf.abs().amax(dim=-1, keepdim=True)
        scale = torch.where(peak > 0.0, peak, torch.ones_like(peak))
        norm = tf / scale
        a = norm.abs()
        m = torch.round(1.0 - 8.0 * torch.log2(a.clamp(min=2.0 ** -16.0))).clamp(1.0, 127.0).to(torch.int32)
        mag = torch.where(a < (2.0 ** -16.75), torch.zeros_like(m), m)
        sgn = (norm < 0).to(torch.int32)
        return mag, sgn, scale

    xm, xs, sx = _enc(x)
    wm, ws, sw = _enc(w)

    M, K = xm.shape
    N = wm.shape[0]
    out = torch.empty((M, N), dtype=torch.float32)

    lib = _get_cpp_lib()
    if lib is not None:
        xm_c = xm.contiguous().numpy()
        xs_c = xs.contiguous().numpy()
        sx_c = sx.squeeze(-1).contiguous().float().numpy()
        wm_c = wm.contiguous().numpy()
        ws_c = ws.contiguous().numpy()
        sw_c = sw.squeeze(-1).contiguous().float().numpy()
        e8_c = exp2_8.contiguous().numpy()
        out_np = out.numpy()
        lib.real_log8_matmul_i32(
            xm_c.ctypes.data_as(ctypes.POINTER(ctypes.c_int32)),
            xs_c.ctypes.data_as(ctypes.POINTER(ctypes.c_int32)),
            sx_c.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            wm_c.ctypes.data_as(ctypes.POINTER(ctypes.c_int32)),
            ws_c.ctypes.data_as(ctypes.POINTER(ctypes.c_int32)),
            sw_c.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            e8_c.ctypes.data_as(ctypes.POINTER(ctypes.c_int32)),
            out_np.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            M, N, K, acc_frac_bits,
        )
        return out

    wm_b = wm.unsqueeze(0)
    ws_b = ws.unsqueeze(0)
    nz_w = wm_b > 0

    for m0 in range(0, M, chunk_m):
        m1 = min(m0 + chunk_m, M)
        xm_c = xm[m0:m1].unsqueeze(1)
        xs_c = xs[m0:m1].unsqueeze(1)
        nz = (xm_c > 0) & nz_w
        k = (xm_c + wm_b - 2).clamp(min=0)
        sh = k >> 3
        val = torch.where((~nz) | (sh >= 31), torch.zeros_like(k), exp2_8[k & 7] >> sh.clamp(0, 30))
        neg = (xs_c ^ ws_b) != 0
        term = torch.where(neg, -val, val)
        acc = term.sum(dim=-1, dtype=torch.int64).float() * q_inv
        out[m0:m1] = acc * (sx[m0:m1] * sw.transpose(0, 1))
    return out


# ---------------------------------------------------------------------------
# Baseline Quantizers (BF16, INT8, Group-32 INT8/INT4, FP8-E4M3, FP8-Q14)
# ---------------------------------------------------------------------------

def quant_bf16(x: torch.Tensor) -> torch.Tensor:
    return x.to(torch.bfloat16).float()


def quant_int_sym_grouped(x: torch.Tensor, bits: int, group_size: int | None) -> torch.Tensor:
    """Symmetric signed uniform quantization along last dim (per-row if group_size is None)."""
    qmax = float((1 << (bits - 1)) - 1)  # 127 for INT8, 7 for INT4
    xf = x.float()
    if group_size is None or xf.shape[-1] <= group_size:
        peak = xf.abs().amax(dim=-1, keepdim=True)
        scale = torch.where(peak > 0.0, peak / qmax, torch.ones_like(peak))
        return torch.round(xf / scale).clamp(-qmax, qmax) * scale
    orig_shape = xf.shape
    K = orig_shape[-1]
    assert K % group_size == 0, f"K={K} not divisible by group_size={group_size}"
    xg = xf.reshape(*orig_shape[:-1], K // group_size, group_size)
    peak = xg.abs().amax(dim=-1, keepdim=True)
    scale = torch.where(peak > 0.0, peak / qmax, torch.ones_like(peak))
    qg = torch.round(xg / scale).clamp(-qmax, qmax) * scale
    return qg.reshape(orig_shape)


def quant_int8_complex_grouped(
    re: torch.Tensor, im: torch.Tensor, group_size: int | None
) -> tuple[torch.Tensor, torch.Tensor]:
    """Shared complex block scale (max(|re|, |im|)) matching INT8x2 hardware."""
    rf, imf = re.float(), im.float()
    if group_size is None or rf.shape[-1] <= group_size:
        peak = torch.maximum(rf.abs(), imf.abs()).amax(dim=-1, keepdim=True)
        scale = torch.where(peak > 0.0, peak / 127.0, torch.ones_like(peak))
        return (
            torch.round(rf / scale).clamp(-127.0, 127.0) * scale,
            torch.round(imf / scale).clamp(-127.0, 127.0) * scale,
        )
    orig_shape = rf.shape
    K = orig_shape[-1]
    assert K % group_size == 0
    rg = rf.reshape(*orig_shape[:-1], K // group_size, group_size)
    ig = imf.reshape(*orig_shape[:-1], K // group_size, group_size)
    peak = torch.maximum(rg.abs(), ig.abs()).amax(dim=-1, keepdim=True)
    scale = torch.where(peak > 0.0, peak / 127.0, torch.ones_like(peak))
    rq = (torch.round(rg / scale).clamp(-127.0, 127.0) * scale).reshape(orig_shape)
    iq = (torch.round(ig / scale).clamp(-127.0, 127.0) * scale).reshape(orig_shape)
    return rq, iq


def _quant_fp8_e4m3_unit(x_unit: torch.Tensor) -> torch.Tensor:
    """Quantize values already scaled to [-448, 448] onto exact IEEE/OCP FP8-E4M3 grid."""
    ax = x_unit.abs().clamp(max=448.0)
    sgn = torch.sign(x_unit)
    # Normal: e in 1..15 (bias 7, value = 2^(e-7) * (1 + m/8)), subnormal: e=0 (2^-9 * m)
    sub_mask = ax < (2.0 ** -6)
    sub_val = torch.round(ax * (2.0 ** 9)).clamp(0.0, 7.0) * (2.0 ** -9)
    exp = torch.floor(torch.log2(ax.clamp(min=2.0 ** -6))).clamp(-6.0, 8.0)
    step = 2.0 ** (exp - 3.0)
    norm_val = (torch.round(ax / step) * step).clamp(max=448.0)
    return sgn * torch.where(sub_mask, sub_val, norm_val)


def quant_fp8_e4m3_real_row(x: torch.Tensor) -> torch.Tensor:
    xf = x.float()
    peak = xf.abs().amax(dim=-1, keepdim=True)
    scale = torch.where(peak > 0.0, peak / 448.0, torch.ones_like(peak))
    return _quant_fp8_e4m3_unit(xf / scale) * scale


def quant_fp8_e4m3_complex_row(
    re: torch.Tensor, im: torch.Tensor
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """Single shared complex scale per row (fixing Codex §4A)."""
    rf, imf = re.float(), im.float()
    peak = torch.maximum(rf.abs(), imf.abs()).amax(dim=-1, keepdim=True)
    scale = torch.where(peak > 0.0, peak / 448.0, torch.ones_like(peak))
    # Return values in [-448, 448] grid AND physical scale (peak)
    qr = _quant_fp8_e4m3_unit(rf / scale)
    qi = _quant_fp8_e4m3_unit(imf / scale)
    phys_peak = torch.where(peak > 0.0, peak, torch.ones_like(peak))
    return qr * scale, qi * scale, phys_peak


def fp8_q14_complex_linear_bitexact(
    x_re: torch.Tensor,
    x_im: torch.Tensor,
    w_re: torch.Tensor,
    w_im: torch.Tensor,
    *,
    frac_bits: int = 14,
    chunk_m: int = 64,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Matched routed ``row8_fp8_q14`` complex linear layer with single shared complex scale
    and Q14 fixed-point product truncation (fixing Codex §4A & §4B)."""
    xr_q, xi_q, sx = quant_fp8_e4m3_complex_row(x_re, x_im)
    wr_q, wi_q, sw = quant_fp8_e4m3_complex_row(w_re, w_im)
    # Normalize to [-1, 1] by shared complex peak (matching MAXS=30 fixed-point alignment)
    xr_n = xr_q / sx
    xi_n = xi_q / sx
    wr_n = wr_q / sw
    wi_n = wi_q / sw

    q_scale = float(1 << frac_bits)
    q_inv = 1.0 / q_scale
    M, K = xr_n.shape
    N = wr_n.shape[0]
    out_re = torch.empty((M, N), dtype=torch.float32)
    out_im = torch.empty((M, N), dtype=torch.float32)

    lib = _get_cpp_lib()
    if lib is not None:
        xrn_c = xr_n.contiguous().float().numpy()
        xin_c = xi_n.contiguous().float().numpy()
        sx_c = sx.squeeze(-1).contiguous().float().numpy()
        wrn_c = wr_n.contiguous().float().numpy()
        win_c = wi_n.contiguous().float().numpy()
        sw_c = sw.squeeze(-1).contiguous().float().numpy()
        ore_np = out_re.numpy()
        oim_np = out_im.numpy()
        lib.fp8_q14_complex_matmul(
            xrn_c.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            xin_c.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            sx_c.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            wrn_c.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            win_c.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            sw_c.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            ore_np.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            oim_np.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            M, N, K, frac_bits,
        )
        return out_re, out_im

    wr_b = wr_n.unsqueeze(0)
    wi_b = wi_n.unsqueeze(0)
    for m0 in range(0, M, chunk_m):
        m1 = min(m0 + chunk_m, M)
        xr_c = xr_n[m0:m1].unsqueeze(1)
        xi_c = xi_n[m0:m1].unsqueeze(1)
        p_rr = torch.trunc(xr_c * wr_b * q_scale).to(torch.int64)
        p_ii = torch.trunc(xi_c * wi_b * q_scale).to(torch.int64)
        p_ri = torch.trunc(xr_c * wi_b * q_scale).to(torch.int64)
        p_ir = torch.trunc(xi_c * wr_b * q_scale).to(torch.int64)
        acc_re = (p_rr - p_ii).sum(dim=-1).float() * q_inv
        acc_im = (p_ri + p_ir).sum(dim=-1).float() * q_inv
        scale_mn = sx[m0:m1] * sw.transpose(0, 1)
        out_re[m0:m1] = acc_re * scale_mn
        out_im[m0:m1] = acc_im * scale_mn
    return out_re, out_im


# ---------------------------------------------------------------------------
# Transformer Architectures (Real-Dense & Native Complex-Linear)
# ---------------------------------------------------------------------------

class RMSNorm(nn.Module):
    def __init__(self, dim: int, eps: float = 1e-6) -> None:
        super().__init__()
        self.weight = nn.Parameter(torch.ones(dim))
        self.eps = eps

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        rms = torch.rsqrt(x.pow(2).mean(dim=-1, keepdim=True) + self.eps)
        return x * rms * self.weight


class ComplexRMSNorm(nn.Module):
    """Phase-preserving complex RMSNorm: normalizes by mean(|z_c|^2) with real channel gain."""
    def __init__(self, d_c: int, eps: float = 1e-6) -> None:
        super().__init__()
        self.weight = nn.Parameter(torch.ones(d_c))
        self.eps = eps

    def forward(self, x_re: torch.Tensor, x_im: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        power = (x_re.pow(2) + x_im.pow(2)).mean(dim=-1, keepdim=True)
        rms = torch.rsqrt(power + self.eps) * self.weight
        return x_re * rms, x_im * rms


def apply_real_rope(x: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor) -> torch.Tensor:
    # x: [B, H, T, D]
    x1, x2 = x[..., 0::2], x[..., 1::2]
    return torch.stack([x1 * cos - x2 * sin, x1 * sin + x2 * cos], dim=-1).flatten(-2)


def apply_complex_rope(
    x_re: torch.Tensor, x_im: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor
) -> tuple[torch.Tensor, torch.Tensor]:
    # Native complex rotation: (x_re + i x_im) * (cos + i sin)
    return x_re * cos - x_im * sin, x_re * sin + x_im * cos


class QuantRealLinear(nn.Module):
    def __init__(self, in_features: int, out_features: int) -> None:
        super().__init__()
        self.in_features = in_features
        self.out_features = out_features
        self.weight = nn.Parameter(torch.empty(out_features, in_features))
        nn.init.normal_(self.weight, mean=0.0, std=0.02)

    def forward(self, x: torch.Tensor, mode: str = "fp32") -> torch.Tensor:
        if mode == "fp32":
            return F.linear(x, self.weight)
        orig = x.shape[:-1]
        x2 = x.reshape(-1, self.in_features)
        w = self.weight
        if mode == "A_real_bf16":
            y = F.linear(quant_bf16(x2), quant_bf16(w))
        elif mode == "B_real_log8":
            y = real_log8_linear_bitexact(x2, w, acc_frac_bits=14)
        elif mode == "C1_real_int8_row":
            y = F.linear(quant_int_sym_grouped(x2, 8, None), quant_int_sym_grouped(w, 8, None))
        elif mode == "C2_real_int8_g32":
            y = F.linear(quant_int_sym_grouped(x2, 8, 32), quant_int_sym_grouped(w, 8, 32))
        elif mode == "D_real_fp8":
            y = F.linear(quant_fp8_e4m3_real_row(x2), quant_fp8_e4m3_real_row(w))
        elif mode == "E1_real_int4_g32_w4a8":
            y = F.linear(quant_int_sym_grouped(x2, 8, None), quant_int_sym_grouped(w, 4, 32))
        elif mode == "E2_real_int4_g32_w4a16":
            y = F.linear(quant_bf16(x2), quant_int_sym_grouped(w, 4, 32))
        else:
            raise ValueError(f"Unknown real linear mode: {mode}")
        return y.reshape(*orig, self.out_features)


class QuantComplexLinear(nn.Module):
    """True complex-linear projection: y = (W_re + i W_im)(x_re + i x_im).

    Has HALF the independent real parameters of a dense (2*out_c) x (2*in_c) real matrix!
    """
    def __init__(self, in_c: int, out_c: int) -> None:
        super().__init__()
        self.in_c = in_c
        self.out_c = out_c
        self.w_re = nn.Parameter(torch.empty(out_c, in_c))
        self.w_im = nn.Parameter(torch.empty(out_c, in_c))
        # Complex Glorot/GPT-2 init: var(W_re) + var(W_im) matches real layer variance
        std = 0.02 / math.sqrt(2.0)
        nn.init.normal_(self.w_re, mean=0.0, std=std)
        nn.init.normal_(self.w_im, mean=0.0, std=std)
        # Optional SmoothQuant power-of-two diagonal equalizer D_j (fit ONLY on frames_val)
        self.register_buffer("eq_scale", torch.ones(in_c), persistent=False)

    def forward(
        self,
        x_re: torch.Tensor,
        x_im: torch.Tensor,
        mode: str = "fp32",
        record_stats: list[torch.Tensor] | None = None,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        orig = x_re.shape[:-1]
        xr = x_re.reshape(-1, self.in_c)
        xi = x_im.reshape(-1, self.in_c)
        if record_stats is not None:
            record_stats.append(torch.hypot(xr.detach(), xi.detach()))
        if mode == "fp32":
            yr = F.linear(xr, self.w_re) - F.linear(xi, self.w_im)
            yi = F.linear(xr, self.w_im) + F.linear(xi, self.w_re)
            return yr.reshape(*orig, self.out_c), yi.reshape(*orig, self.out_c)

        wr, wi = self.w_re, self.w_im
        if mode == "F_complex_bf16":
            xrn, xin = quant_bf16(xr), quant_bf16(xi)
            wrn, win = quant_bf16(wr), quant_bf16(wi)
            yr = F.linear(xrn, wrn) - F.linear(xin, win)
            yi = F.linear(xrn, win) + F.linear(xin, wrn)
        elif mode == "G0_complex_int8_raw":
            xrn, xin = quant_int8_complex_grouped(xr, xi, None)
            wrn, win = quant_int8_complex_grouped(wr, wi, None)
            yr = F.linear(xrn, wrn) - F.linear(xin, win)
            yi = F.linear(xrn, win) + F.linear(xin, wrn)
        elif mode in ("G1_complex_int8_eq_row", "G2_complex_int8_eq_g32"):
            d = self.eq_scale
            g = None if mode == "G1_complex_int8_eq_row" else 32
            xrn, xin = quant_int8_complex_grouped(xr / d, xi / d, g)
            wrn, win = quant_int8_complex_grouped(wr * d, wi * d, g)
            yr = F.linear(xrn, wrn) - F.linear(xin, win)
            yi = F.linear(xrn, win) + F.linear(xin, wrn)
        elif mode == "H1_complex_fp8_fp32acc":
            xrn, xin, _ = quant_fp8_e4m3_complex_row(xr, xi)
            wrn, win, _ = quant_fp8_e4m3_complex_row(wr, wi)
            yr = F.linear(xrn, wrn) - F.linear(xin, win)
            yi = F.linear(xrn, win) + F.linear(xin, wrn)
        elif mode == "H2_complex_fp8_q14":
            yr, yi = fp8_q14_complex_linear_bitexact(xr, xi, wr, wi, frac_bits=14)
        elif mode == "I_complex_r3_q10":
            yr, yi = r3_clog8_linear_bitexact(xr, xi, wr, wi, acc_frac_bits=10, use_rtl_reenc=False)
        elif mode == "J_complex_r3_q14":
            yr, yi = r3_clog8_linear_bitexact(xr, xi, wr, wi, acc_frac_bits=14, use_rtl_reenc=False)
        elif mode == "Jr_complex_r3_q14_reenc":
            yr, yi = r3_clog8_linear_bitexact(xr, xi, wr, wi, acc_frac_bits=14, use_rtl_reenc=True)
        else:
            raise ValueError(f"Unknown complex linear mode: {mode}")
        return yr.reshape(*orig, self.out_c), yi.reshape(*orig, self.out_c)


class RealBlock(nn.Module):
    def __init__(self, d_model: int, n_heads: int, d_ff: int) -> None:
        super().__init__()
        self.n_heads = n_heads
        self.d_head = d_model // n_heads
        self.ln1 = RMSNorm(d_model)
        self.q = QuantRealLinear(d_model, d_model)
        self.k = QuantRealLinear(d_model, d_model)
        self.v = QuantRealLinear(d_model, d_model)
        self.o = QuantRealLinear(d_model, d_model)
        self.ln2 = RMSNorm(d_model)
        self.w1 = QuantRealLinear(d_model, d_ff)
        self.w2 = QuantRealLinear(d_ff, d_model)

    def forward(self, x: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor, mode: str) -> torch.Tensor:
        B, T, D = x.shape
        h = self.ln1(x)
        q = self.q(h, mode).view(B, T, self.n_heads, self.d_head).transpose(1, 2)
        k = self.k(h, mode).view(B, T, self.n_heads, self.d_head).transpose(1, 2)
        v = self.v(h, mode).view(B, T, self.n_heads, self.d_head).transpose(1, 2)
        q = apply_real_rope(q, cos, sin)
        k = apply_real_rope(k, cos, sin)
        att = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        att = att.transpose(1, 2).contiguous().view(B, T, D)
        x = x + self.o(att, mode)
        h2 = self.ln2(x)
        x = x + self.w2(F.silu(self.w1(h2, mode)), mode)
        return x


class RealTransformerLM(nn.Module):
    def __init__(self, vocab: int = 256, ctx: int = 128, d_model: int = 192, n_heads: int = 6, d_ff: int = 768, n_layers: int = 4) -> None:
        super().__init__()
        self.vocab = vocab
        self.ctx = ctx
        self.d_model = d_model
        self.n_heads = n_heads
        self.d_head = d_model // n_heads
        self.d_ff = d_ff
        self.n_layers = n_layers
        self.tok_emb = nn.Embedding(vocab, d_model)
        nn.init.normal_(self.tok_emb.weight, mean=0.0, std=0.02)
        self.blocks = nn.ModuleList([RealBlock(d_model, n_heads, d_ff) for _ in range(n_layers)])
        self.ln_f = RMSNorm(d_model)
        inv_freq = 1.0 / (10000.0 ** (torch.arange(0, self.d_head, 2).float() / self.d_head))
        t = torch.arange(ctx).float()
        freqs = torch.outer(t, inv_freq)
        self.register_buffer("rope_cos", freqs.cos()[None, None, :, :], persistent=False)
        self.register_buffer("rope_sin", freqs.sin()[None, None, :, :], persistent=False)

    def forward(self, idx: torch.Tensor, mode: str = "fp32") -> torch.Tensor:
        T = idx.shape[1]
        x = self.tok_emb(idx)
        cos = self.rope_cos[:, :, :T, :]
        sin = self.rope_sin[:, :, :T, :]
        for blk in self.blocks:
            x = blk(x, cos, sin, mode)
        x = self.ln_f(x)
        if mode != "fp32":
            x = quant_bf16(x)
            w_emb = quant_bf16(self.tok_emb.weight)
            return F.linear(x, w_emb)
        return F.linear(x, self.tok_emb.weight)

    def param_counts(self) -> dict[str, int]:
        lin = sum(m.weight.numel() for m in self.modules() if isinstance(m, QuantRealLinear))
        emb = self.tok_emb.weight.numel()
        norm = sum(m.weight.numel() for m in self.modules() if isinstance(m, RMSNorm))
        return {"linear_scalars": lin, "tied_emb_scalars": emb, "norm_scalars": norm, "total_scalars": lin + emb + norm}


class ComplexBlock(nn.Module):
    def __init__(self, d_c: int, n_heads: int, d_ff_c: int) -> None:
        super().__init__()
        self.d_c = d_c
        self.n_heads = n_heads
        self.d_head_c = d_c // n_heads
        self.ln1 = ComplexRMSNorm(d_c)
        self.q = QuantComplexLinear(d_c, d_c)
        self.k = QuantComplexLinear(d_c, d_c)
        self.v = QuantComplexLinear(d_c, d_c)
        self.o = QuantComplexLinear(d_c, d_c)
        self.ln2 = ComplexRMSNorm(d_c)
        self.w1 = QuantComplexLinear(d_c, d_ff_c)
        self.w2 = QuantComplexLinear(d_ff_c, d_c)

    def forward(
        self,
        x_re: torch.Tensor,
        x_im: torch.Tensor,
        cos: torch.Tensor,
        sin: torch.Tensor,
        mode: str,
        stats_dict: dict[str, list[torch.Tensor]] | None = None,
        layer_idx: int = 0,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        B, T, Dc = x_re.shape
        H, Dh = self.n_heads, self.d_head_c

        def _rec(name: str) -> list[torch.Tensor] | None:
            if stats_dict is None:
                return None
            return stats_dict.setdefault(f"L{layer_idx}.{name}", [])

        hr, hi = self.ln1(x_re, x_im)
        qr, qi = self.q(hr, hi, mode, _rec("q"))
        kr, ki = self.k(hr, hi, mode, _rec("k"))
        vr, vi = self.v(hr, hi, mode, _rec("v"))

        qr = qr.view(B, T, H, Dh).transpose(1, 2)
        qi = qi.view(B, T, H, Dh).transpose(1, 2)
        kr = kr.view(B, T, H, Dh).transpose(1, 2)
        ki = ki.view(B, T, H, Dh).transpose(1, 2)
        vr = vr.view(B, T, H, Dh).transpose(1, 2)
        vi = vi.view(B, T, H, Dh).transpose(1, 2)

        qr, qi = apply_complex_rope(qr, qi, cos, sin)
        kr, ki = apply_complex_rope(kr, ki, cos, sin)

        # Hermitian inner product Re(q^H k) / sqrt(2*Dh) == dot([qr, qi], [kr, ki]) / sqrt(2*Dh)
        q_cat = torch.cat([qr, qi], dim=-1)
        k_cat = torch.cat([kr, ki], dim=-1)
        v_cat = torch.cat([vr, vi], dim=-1)
        att_cat = F.scaled_dot_product_attention(q_cat, k_cat, v_cat, is_causal=True)
        ar = att_cat[..., :Dh].transpose(1, 2).contiguous().view(B, T, Dc)
        ai = att_cat[..., Dh:].transpose(1, 2).contiguous().view(B, T, Dc)

        or_, oi = self.o(ar, ai, mode, _rec("o"))
        x_re = x_re + or_
        x_im = x_im + oi

        h2r, h2i = self.ln2(x_re, x_im)
        u1r, u1i = self.w1(h2r, h2i, mode, _rec("w1"))
        # Split-SiLU activation (smooth, phase-nonsingular, standard ComplexFormer nonlinearity)
        u1r, u1i = F.silu(u1r), F.silu(u1i)
        m2r, m2i = self.w2(u1r, u1i, mode, _rec("w2"))
        return x_re + m2r, x_im + m2i


class ComplexTransformerLM(nn.Module):
    def __init__(self, vocab: int = 256, ctx: int = 128, d_c: int = 96, n_heads: int = 6, d_ff_c: int = 384, n_layers: int = 4) -> None:
        super().__init__()
        self.vocab = vocab
        self.ctx = ctx
        self.d_c = d_c
        self.d_model = 2 * d_c
        self.n_heads = n_heads
        self.d_head_c = d_c // n_heads
        self.d_ff_c = d_ff_c
        self.n_layers = n_layers
        # Tied real/imag embedding (2*d_c scalars per vocab token)
        self.tok_emb = nn.Embedding(vocab, 2 * d_c)
        nn.init.normal_(self.tok_emb.weight, mean=0.0, std=0.02)
        self.blocks = nn.ModuleList([ComplexBlock(d_c, n_heads, d_ff_c) for _ in range(n_layers)])
        self.ln_f = ComplexRMSNorm(d_c)
        inv_freq = 1.0 / (10000.0 ** (torch.arange(0, self.d_head_c).float() / self.d_head_c))
        t = torch.arange(ctx).float()
        freqs = torch.outer(t, inv_freq)
        self.register_buffer("rope_cos", freqs.cos()[None, None, :, :], persistent=False)
        self.register_buffer("rope_sin", freqs.sin()[None, None, :, :], persistent=False)

    def forward(
        self,
        idx: torch.Tensor,
        mode: str = "fp32",
        stats_dict: dict[str, list[torch.Tensor]] | None = None,
    ) -> torch.Tensor:
        T = idx.shape[1]
        emb = self.tok_emb(idx)
        x_re = emb[..., : self.d_c]
        x_im = emb[..., self.d_c :]
        cos = self.rope_cos[:, :, :T, :]
        sin = self.rope_sin[:, :, :T, :]
        for li, blk in enumerate(self.blocks):
            x_re, x_im = blk(x_re, x_im, cos, sin, mode, stats_dict=stats_dict, layer_idx=li)
        x_re, x_im = self.ln_f(x_re, x_im)
        h = torch.cat([x_re, x_im], dim=-1)
        if mode != "fp32":
            h = quant_bf16(h)
            w_emb = quant_bf16(self.tok_emb.weight)
            return F.linear(h, w_emb)
        return F.linear(h, self.tok_emb.weight)

    def complex_linear_modules(self) -> list[tuple[str, QuantComplexLinear]]:
        out = []
        for li, blk in enumerate(self.blocks):
            for name in ("q", "k", "v", "o", "w1", "w2"):
                out.append((f"L{li}.{name}", getattr(blk, name)))
        return out

    def param_counts(self) -> dict[str, int]:
        lin = sum(m.w_re.numel() + m.w_im.numel() for _, m in self.complex_linear_modules())
        emb = self.tok_emb.weight.numel()
        norm = sum(m.weight.numel() for m in self.modules() if isinstance(m, ComplexRMSNorm))
        return {"linear_scalars": lin, "tied_emb_scalars": emb, "norm_scalars": norm, "total_scalars": lin + emb + norm}


# ---------------------------------------------------------------------------
# SmoothQuant Power-of-Two Equalizer Calibration (Strictly on frames_val!)
# & Dynamic Opposing-Scale Diagnostic (Strictly on frames_test!)
# ---------------------------------------------------------------------------

@torch.no_grad()
def fit_pow2_equalizers_on_val(model: ComplexTransformerLM, val_x: torch.Tensor, alpha: float = 0.5) -> None:
    """Fit power-of-two per-channel diagonal equalizer D_j strictly on frames_val."""
    model.eval()
    stats: dict[str, list[torch.Tensor]] = {}
    for i in range(0, len(val_x), 32):
        _ = model(val_x[i : i + 32], mode="fp32", stats_dict=stats)
    for key, mod in model.complex_linear_modules():
        mags = torch.cat(stats[key], dim=0)  # [N_tok, in_c]
        # 99.9th percentile or max channel activation magnitude on val split
        s_x = mags.amax(dim=0).clamp(min=1e-6)
        s_w = torch.hypot(mod.w_re.detach(), mod.w_im.detach()).amax(dim=0).clamp(min=1e-6)
        raw_d = (s_x.pow(alpha) / s_w.pow(1.0 - alpha)).clamp(min=2.0 ** -8, max=2.0 ** 8)
        pow2_d = torch.pow(2.0, torch.round(torch.log2(raw_d)))
        mod.eq_scale.copy_(pow2_d)


@torch.no_grad()
def diagnose_complex_dynamic_range(model: ComplexTransformerLM, test_x: torch.Tensor) -> dict[str, float]:
    """Check whether real trained complex activations naturally contain Codex's
    dynamic opposing-scale multi-decade regime vs static smoothable envelopes."""
    model.eval()
    stats: dict[str, list[torch.Tensor]] = {}
    for i in range(0, len(test_x), 32):
        _ = model(test_x[i : i + 32], mode="fp32", stats_dict=stats)

    static_decades = []
    eq_residual_decades = []
    token_dynamic_decades = []
    opposing_corrs = []
    for key, mod in model.complex_linear_modules():
        mags = torch.cat(stats[key], dim=0)  # [N_tok, in_c]
        w_mag = torch.hypot(mod.w_re.detach(), mod.w_im.detach()).amax(dim=0).clamp(min=1e-9)
        ch_rms = mags.pow(2).mean(dim=0).sqrt().clamp(min=1e-9)
        # Static channel spread (95th / 5th percentile in decades)
        p95 = torch.quantile(ch_rms, 0.95).item()
        p05 = torch.quantile(ch_rms, 0.05).item()
        static_decades.append(math.log10(max(p95 / max(p05, 1e-12), 1.0)))

        # Residual static spread after pow2 SmoothQuant equalizer
        eq_rms = (ch_rms / mod.eq_scale).clamp(min=1e-9)
        ep95 = torch.quantile(eq_rms, 0.95).item()
        ep05 = torch.quantile(eq_rms, 0.05).item()
        eq_residual_decades.append(math.log10(max(ep95 / max(ep05, 1e-12), 1.0)))

        # Per-token dynamic channel spread AFTER dividing out the static channel profile
        rel_tok = (mags / ch_rms.unsqueeze(0)).clamp(min=1e-6)
        tok_p95 = torch.quantile(rel_tok, 0.95, dim=-1)
        tok_p05 = torch.quantile(rel_tok, 0.05, dim=-1).clamp(min=1e-6)
        token_dynamic_decades.append(float(torch.log10((tok_p95 / tok_p05).clamp(min=1.0)).median().item()))

        # Opposing |X| vs |W| correlation across channels (negative = opposing inverse filter)
        lx = torch.log10(ch_rms)
        lw = torch.log10(w_mag)
        lx_c = lx - lx.mean()
        lw_c = lw - lw.mean()
        denom = (lx_c.norm() * lw_c.norm()).item()
        opposing_corrs.append(float((lx_c @ lw_c).item() / denom) if denom > 1e-12 else 0.0)

    return {
        "median_static_channel_decades_p95_p05": round(float(np.median(static_decades)), 4),
        "max_static_channel_decades_p95_p05": round(float(np.max(static_decades)), 4),
        "median_post_eq_channel_decades_p95_p05": round(float(np.median(eq_residual_decades)), 4),
        "median_per_token_dynamic_decades_p95_p05": round(float(np.median(token_dynamic_decades)), 4),
        "median_logX_logW_corr": round(float(np.median(opposing_corrs)), 4),
        "min_logX_logW_corr": round(float(np.min(opposing_corrs)), 4),
    }


# ---------------------------------------------------------------------------
# Training, Evaluation, Exact Byte Accounting & System Decode Energy Model
# ---------------------------------------------------------------------------

def train_model(
    model: nn.Module,
    train_frames: np.ndarray,
    *,
    steps: int,
    batch_size: int,
    lr: float,
    seed: int,
) -> dict[str, Any]:
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, betas=(0.9, 0.95), weight_decay=0.05)
    t0 = time.perf_counter()
    n_rows = len(train_frames)
    warmup = max(20, steps // 10)
    losses = []

    model.train()
    for step in range(steps):
        # Cosine schedule with linear warmup
        if step < warmup:
            cur_lr = lr * float(step + 1) / float(warmup)
        else:
            prog = float(step - warmup) / float(max(1, steps - warmup))
            cur_lr = lr * (0.1 + 0.45 * (1.0 + math.cos(math.pi * prog)))
        for pg in opt.param_groups:
            pg["lr"] = cur_lr

        ids = rng.integers(0, n_rows, size=batch_size)
        blk = torch.from_numpy(train_frames[ids].astype(np.int64))
        x, y = blk[:, :-1], blk[:, 1:]

        opt.zero_grad(set_to_none=True)
        logits = model(x, mode="fp32")
        loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)), y.reshape(-1))
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        losses.append(float(loss.item()))

    elapsed = time.perf_counter() - t0
    return {
        "steps": steps,
        "tokens_seen": steps * batch_size * (train_frames.shape[1] - 1),
        "train_time_s": round(elapsed, 2),
        "final_train_loss_avg20": round(float(np.mean(losses[-20:])), 5),
    }


@torch.no_grad()
def eval_nll(model: nn.Module, test_frames: np.ndarray, mode: str, eval_batch: int = 32) -> float:
    model.eval()
    total_nll = 0.0
    total_tok = 0
    for i in range(0, len(test_frames), eval_batch):
        blk = torch.from_numpy(test_frames[i : i + eval_batch].astype(np.int64))
        x, y = blk[:, :-1], blk[:, 1:]
        logits = model(x, mode=mode)
        nll = F.cross_entropy(logits.reshape(-1, logits.size(-1)), y.reshape(-1), reduction="sum")
        total_nll += float(nll.item())
        total_tok += int(y.numel())
    return total_nll / float(total_tok)


def deployed_bytes_and_energy(arch: str, arm: str, counts: dict[str, int], *, d_model: int, d_ff: int, n_layers: int) -> dict[str, Any]:
    """Exact total deployed storage (weights + scales + tied emb + norms), KV cache/token,
    and B=1 / B=4 single-token decode energy using R3-1b routed 45 nm pJ + HBM2 3.97 pJ/bit."""
    emb_bytes = counts["tied_emb_scalars"] * 2   # BF16
    norm_bytes = counts["norm_scalars"] * 2      # BF16
    lin_scalars = counts["linear_scalars"]

    # Output rows across 4 layers for per-row scale metadata
    if arch == "real_dense":
        rows_per_layer = 4 * d_model + d_ff + d_model  # Q,K,V,O,W1,W2
        n_rows = n_layers * rows_per_layer
        n_groups32 = lin_scalars // 32
        kv_bytes_per_tok_bf16 = n_layers * 2 * d_model * 2
        real_macs_tok = lin_scalars  # 1 real MAC per weight per token
        cmacs_tok = 0
        reenc_ops_tok = 0
    else:
        d_c = d_model // 2
        d_ff_c = d_ff // 2
        rows_per_layer_c = 4 * d_c + d_ff_c + d_c
        n_rows = n_layers * rows_per_layer_c
        n_complex_weights = lin_scalars // 2
        n_groups32 = n_complex_weights // 32
        kv_bytes_per_tok_bf16 = n_layers * 2 * (2 * d_c) * 2
        real_macs_tok = 0
        cmacs_tok = n_complex_weights  # 1 complex MAC per complex weight per token
        # 6 complex linear outputs + 2 activation inputs re-encoded per layer (conservative boundary)
        reenc_ops_tok = n_layers * rows_per_layer_c

    # Weight + scale bytes & routed arithmetic pJ/op (45 nm Nangate45 R3-1b / R2)
    # Real R2 Log8 1 real MAC = 0.91 pJ (half of R3 Q10/24b 2-lane Mode 0 or R2 post-route 1.07 pJ/MAC);
    # use measured post-route R3-1b 8x1 row numbers divided by 4 real MACs for INT8/FP8/BF16, and R2 Log8 = 1.07 pJ.
    HBM_PJ_PER_BYTE = 3.97 * 8.0  # 31.76 pJ/byte (measured/literature HBM2 3.97 pJ/bit)
    REENC_PJ = 3.308              # measured post-route flat_to_sheet_reenc

    if arm == "A_real_bf16":
        w_bytes, s_bytes, arith_pj = lin_scalars * 2, 0, real_macs_tok * (8.076 / 4.0)
    elif arm == "B_real_log8":
        w_bytes, s_bytes, arith_pj = lin_scalars * 1, n_rows * 2, real_macs_tok * 1.07
    elif arm == "C1_real_int8_row":
        w_bytes, s_bytes, arith_pj = lin_scalars * 1, n_rows * 2, real_macs_tok * (5.615 / 4.0)
    elif arm == "C2_real_int8_g32":
        w_bytes, s_bytes, arith_pj = lin_scalars * 1, n_groups32 * 2, real_macs_tok * (5.615 / 4.0)
    elif arm == "D_real_fp8":
        w_bytes, s_bytes, arith_pj = lin_scalars * 1, n_rows * 2, real_macs_tok * (4.475 / 4.0)
    elif arm in ("E1_real_int4_g32_w4a8", "E2_real_int4_g32_w4a16"):
        # Group-32 INT4 weights (0.5 B/w + 2 B scale / 32 weights); INT8 or BF16 dequant MAC
        w_bytes, s_bytes = lin_scalars // 2, n_groups32 * 2
        arith_pj = real_macs_tok * ((5.615 / 4.0) if arm.endswith("w4a8") else (8.076 / 4.0))
    elif arm == "F_complex_bf16":
        w_bytes, s_bytes, arith_pj = lin_scalars * 2, 0, cmacs_tok * 8.076
    elif arm in ("G0_complex_int8_raw", "G1_complex_int8_eq_row"):
        # Equalizer pow2 shift folds offline into weights + previous norm / 1B per channel
        eq_meta = (n_layers * (4 * (d_model // 2) + (d_model // 2) + (d_ff // 2))) if "eq" in arm else 0
        w_bytes, s_bytes, arith_pj = lin_scalars * 1, n_rows * 2 + eq_meta, cmacs_tok * 5.615
    elif arm == "G2_complex_int8_eq_g32":
        eq_meta = n_layers * (4 * (d_model // 2) + (d_model // 2) + (d_ff // 2))
        w_bytes, s_bytes, arith_pj = lin_scalars * 1, n_groups32 * 2 + eq_meta, cmacs_tok * 5.615
    elif arm in ("H1_complex_fp8_fp32acc", "H2_complex_fp8_q14"):
        w_bytes, s_bytes, arith_pj = lin_scalars * 1, n_rows * 2, cmacs_tok * 4.475
    elif arm == "I_complex_r3_q10":
        w_bytes, s_bytes, arith_pj = lin_scalars * 1, n_rows * 2, cmacs_tok * 3.652
    elif arm in ("J_complex_r3_q14", "Jr_complex_r3_q14_reenc"):
        w_bytes, s_bytes, arith_pj = lin_scalars * 1, n_rows * 2, cmacs_tok * 4.678
    else:
        raise ValueError(arm)

    reenc_pj = (reenc_ops_tok * REENC_PJ) if arm.startswith(("I_", "J")) else 0.0
    total_bytes = w_bytes + s_bytes + emb_bytes + norm_bytes
    # LM head fetch (emb_bytes) + linear weight fetch (w_bytes + s_bytes)
    hbm_bytes_b1 = w_bytes + s_bytes + emb_bytes + norm_bytes
    # System decode energy per token (uJ) at B=1 and B=4 weight sharing
    e_b1_uj = (hbm_bytes_b1 * HBM_PJ_PER_BYTE + arith_pj + reenc_pj) * 1e-6
    e_b4_uj = ((hbm_bytes_b1 / 4.0) * HBM_PJ_PER_BYTE + arith_pj + reenc_pj) * 1e-6
    e_sram_only_uj = (arith_pj + reenc_pj) * 1e-6

    return {
        "weight_bytes": int(w_bytes),
        "scale_meta_bytes": int(s_bytes),
        "emb_norm_bytes": int(emb_bytes + norm_bytes),
        "total_deployed_bytes": int(total_bytes),
        "kv_cache_bytes_per_token_bf16": int(kv_bytes_per_tok_bf16),
        "decode_energy_b1_uJ": round(e_b1_uj, 3),
        "decode_energy_b4_uJ": round(e_b4_uj, 3),
        "compute_plus_reenc_uJ": round(e_sram_only_uj, 3),
        "reenc_share_of_compute_pct": round(100.0 * reenc_pj / max(arith_pj + reenc_pj, 1e-9), 2),
    }


def verify_bitexact_parity_with_r3tile() -> dict[str, float]:
    """Cross-check vectorized PyTorch R3 Q10/Q14 matmul against formats.R3Tile(use_max_shift=False)."""
    from experiments.r3_complex_log8.formats import R3Tile

    rng = np.random.default_rng(7)
    x_np = rng.normal(size=(8, 32)) + 1j * rng.normal(size=(8, 32))
    w_np = rng.normal(size=(12, 32)) + 1j * rng.normal(size=(12, 32))
    x_re = torch.from_numpy(x_np.real.astype(np.float32))
    x_im = torch.from_numpy(x_np.imag.astype(np.float32))
    w_re = torch.from_numpy(w_np.real.astype(np.float32))
    w_im = torch.from_numpy(w_np.imag.astype(np.float32))

    max_errs = {}
    for fb in (10, 14):
        tile = R3Tile(acc_frac_bits=fb, default_subdiv=16, use_max_shift=False, lut_arch="decomposed_logtrig")
        # Row-wise exact reference via R3Tile
        ref = np.zeros((8, 12), dtype=np.complex128)
        for m in range(8):
            sa = tile.encode_clog8(x_np[m].astype(np.complex128))
            for n in range(12):
                sb = tile.encode_clog8(w_np[n].astype(np.complex128))
                ref[m, n] = tile.clog8_dot(sa, sb)
        yr, yi = r3_clog8_linear_bitexact(x_re, x_im, w_re, w_im, acc_frac_bits=fb, use_rtl_reenc=False)
        got = yr.numpy() + 1j * yi.numpy()
        max_errs[f"max_rel_err_q{fb}"] = float(np.max(np.abs(got - ref)) / max(float(np.max(np.abs(ref))), 1e-12))
    return max_errs


def run_killtest(args: argparse.Namespace) -> dict[str, Any]:
    torch.set_num_threads(args.threads)
    t_all = time.perf_counter()

    data = np.load(args.corpus)
    manifest = json.loads(str(data["manifest_json"]))
    train_frames = data["frames_train"]
    val_frames = data["frames_val"]
    test_frames = data["frames_test"]

    # Deterministic calibration (val) and strictly untouched test slices
    val_idx = np.random.default_rng(11).permutation(len(val_frames))[: args.val_windows]
    test_idx = np.random.default_rng(29).permutation(len(test_frames))[: args.test_windows]
    val_slice = val_frames[val_idx]
    test_slice = test_frames[test_idx]
    val_x = torch.from_numpy(val_slice[:, :-1].astype(np.int64))

    parity = verify_bitexact_parity_with_r3tile()
    print(f"[parity] PyTorch bit-exact R3 vs formats.R3Tile: {parity}", flush=True)

    real_arms = [
        "A_real_bf16",
        "B_real_log8",
        "C1_real_int8_row",
        "C2_real_int8_g32",
        "D_real_fp8",
        "E1_real_int4_g32_w4a8",
        "E2_real_int4_g32_w4a16",
    ]
    complex_arms = [
        "F_complex_bf16",
        "G0_complex_int8_raw",
        "G1_complex_int8_eq_row",
        "G2_complex_int8_eq_g32",
        "H1_complex_fp8_fp32acc",
        "H2_complex_fp8_q14",
        "I_complex_r3_q10",
        "J_complex_r3_q14",
        "Jr_complex_r3_q14_reenc",
    ]

    arch_specs = {
        "real_dense": {"d_model": 192, "n_heads": 6, "d_ff": 768, "n_layers": 4},
        "complex_eq_width": {"d_c": 96, "n_heads": 6, "d_ff_c": 384, "n_layers": 4},
        "complex_eq_params": {"d_c": 128, "n_heads": 8, "d_ff_c": 608, "n_layers": 4},
    }

    per_seed: list[dict[str, Any]] = []
    byte_table: dict[str, dict[str, Any]] = {}

    for seed in args.seeds:
        print(f"\n=== Paired Seed {seed} ===", flush=True)
        seed_rec: dict[str, Any] = {"seed": seed, "architectures": {}}

        for arch_name, spec in arch_specs.items():
            torch.manual_seed(seed)
            if arch_name == "real_dense":
                model: nn.Module = RealTransformerLM(vocab=256, ctx=128, **spec)
                arms = real_arms
                dm, df = spec["d_model"], spec["d_ff"]
            else:
                model = ComplexTransformerLM(vocab=256, ctx=128, **spec)
                arms = complex_arms
                dm, df = 2 * spec["d_c"], 2 * spec["d_ff_c"]

            counts = model.param_counts()
            train_info = train_model(
                model,
                train_frames,
                steps=args.steps,
                batch_size=args.batch_size,
                lr=args.lr,
                seed=seed,
            )
            fp32_test_nll = eval_nll(model, test_slice, mode="fp32")
            print(
                f"  [{arch_name}] linear={counts['linear_scalars']:,} total={counts['total_scalars']:,} "
                f"time={train_info['train_time_s']}s fp32_test_nll={fp32_test_nll:.5f}",
                flush=True,
            )

            diag = None
            if isinstance(model, ComplexTransformerLM):
                fit_pow2_equalizers_on_val(model, val_x, alpha=0.5)
                test_x = torch.from_numpy(test_slice[:, :-1].astype(np.int64))
                diag = diagnose_complex_dynamic_range(model, test_x)
                print(f"    [diag {arch_name}] {diag}", flush=True)

            arm_nlls: dict[str, float] = {"fp32": round(fp32_test_nll, 6)}
            for arm in arms:
                t_e = time.perf_counter()
                nll = eval_nll(model, test_slice, mode=arm)
                arm_nlls[arm] = round(nll, 6)
                print(
                    f"    {arm:26s}: test_nll={nll:.5f} (delta_fp32={nll - fp32_test_nll:+.5f}) [{time.perf_counter()-t_e:.1f}s]",
                    flush=True,
                )
                if arch_name not in byte_table:
                    byte_table[arch_name] = {}
                if arm not in byte_table[arch_name]:
                    byte_table[arch_name][arm] = deployed_bytes_and_energy(
                        arch_name, arm, counts, d_model=dm, d_ff=df, n_layers=spec["n_layers"]
                    )

            seed_rec["architectures"][arch_name] = {
                "param_counts": counts,
                "train_info": train_info,
                "test_nll": arm_nlls,
                "dynamic_range_diagnostic": diag,
            }
        per_seed.append(seed_rec)

    # Aggregate paired statistics across seeds
    summary: dict[str, Any] = {}
    for arch_name in arch_specs:
        keys = list(per_seed[0]["architectures"][arch_name]["test_nll"].keys())
        agg_arms = {}
        for k in keys:
            vals = [s["architectures"][arch_name]["test_nll"][k] for s in per_seed]
            agg_arms[k] = {
                "mean_nll": round(float(np.mean(vals)), 6),
                "std_nll": round(float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0, 6),
                "per_seed": vals,
            }
        summary[arch_name] = {
            "param_counts": per_seed[0]["architectures"][arch_name]["param_counts"],
            "arms": agg_arms,
        }
        if arch_name != "real_dense":
            dkeys = list(per_seed[0]["architectures"][arch_name]["dynamic_range_diagnostic"].keys())
            summary[arch_name]["dynamic_range_diagnostic_mean"] = {
                dk: round(float(np.mean([s["architectures"][arch_name]["dynamic_range_diagnostic"][dk] for s in per_seed])), 4)
                for dk in dkeys
            }

    # Evaluate Codex Section 6 Pre-Registered Decision Gates
    real_log8_nll = summary["real_dense"]["arms"]["B_real_log8"]["mean_nll"]
    real_log8_bytes = byte_table["real_dense"]["B_real_log8"]["total_deployed_bytes"]
    real_log8_b1 = byte_table["real_dense"]["B_real_log8"]["decode_energy_b1_uJ"]
    real_int4_nll = summary["real_dense"]["arms"]["E1_real_int4_g32_w4a8"]["mean_nll"]
    real_int4_w4a16_nll = summary["real_dense"]["arms"]["E2_real_int4_g32_w4a16"]["mean_nll"]

    cw_bf16_nll = summary["complex_eq_width"]["arms"]["F_complex_bf16"]["mean_nll"]
    cw_eq_int8_row = summary["complex_eq_width"]["arms"]["G1_complex_int8_eq_row"]["mean_nll"]
    cw_eq_int8_g32 = summary["complex_eq_width"]["arms"]["G2_complex_int8_eq_g32"]["mean_nll"]
    cw_fp8_q14 = summary["complex_eq_width"]["arms"]["H2_complex_fp8_q14"]["mean_nll"]
    cw_r3_q14 = summary["complex_eq_width"]["arms"]["J_complex_r3_q14"]["mean_nll"]
    cw_r3_q14_reenc = summary["complex_eq_width"]["arms"]["Jr_complex_r3_q14_reenc"]["mean_nll"]
    cw_r3_bytes = byte_table["complex_eq_width"]["J_complex_r3_q14"]["total_deployed_bytes"]
    cw_r3_b1 = byte_table["complex_eq_width"]["J_complex_r3_q14"]["decode_energy_b1_uJ"]
    cw_int8_b1 = byte_table["complex_eq_width"]["G1_complex_int8_eq_row"]["decode_energy_b1_uJ"]
    cw_fp8_b1 = byte_table["complex_eq_width"]["H2_complex_fp8_q14"]["decode_energy_b1_uJ"]

    cp_bf16_nll = summary["complex_eq_params"]["arms"]["F_complex_bf16"]["mean_nll"]
    cp_eq_int8_row = summary["complex_eq_params"]["arms"]["G1_complex_int8_eq_row"]["mean_nll"]
    cp_fp8_q14 = summary["complex_eq_params"]["arms"]["H2_complex_fp8_q14"]["mean_nll"]
    cp_r3_q14 = summary["complex_eq_params"]["arms"]["J_complex_r3_q14"]["mean_nll"]
    real_bf16_nll = summary["real_dense"]["arms"]["A_real_bf16"]["mean_nll"]

    compression_ratio = real_log8_bytes / float(cw_r3_bytes)
    delta_cw_r3_vs_real_log8 = cw_r3_q14 - real_log8_nll
    delta_cw_r3_vs_real_int4 = cw_r3_q14 - real_int4_nll
    delta_cw_r3_vs_eq_int8 = cw_r3_q14 - min(cw_eq_int8_row, cw_eq_int8_g32)
    delta_cw_r3_vs_fp8 = cw_r3_q14 - cw_fp8_q14
    delta_cp_bf16_vs_real_bf16 = cp_bf16_nll - real_bf16_nll
    energy_reduction_vs_real_log8_pct = 100.0 * (1.0 - cw_r3_b1 / real_log8_b1)
    energy_reduction_vs_cw_int8_pct = 100.0 * (1.0 - cw_r3_b1 / cw_int8_b1)
    energy_reduction_vs_cw_fp8_pct = 100.0 * (1.0 - cw_r3_b1 / cw_fp8_b1)

    gates = {
        "G1_structural_compression_ge_1_5x": {
            "ratio_real_log8_over_cw_r3_bytes": round(compression_ratio, 4),
            "pass": bool(compression_ratio >= 1.5),
        },
        "G2_quality_within_0_02_nats_of_real_log8": {
            "delta_cw_r3_q14_minus_real_log8": round(delta_cw_r3_vs_real_log8, 6),
            "delta_cw_bf16_minus_real_bf16": round(cw_bf16_nll - real_bf16_nll, 6),
            "delta_cp_bf16_minus_real_bf16": round(delta_cp_bf16_vs_real_bf16, 6),
            "pass": bool(delta_cw_r3_vs_real_log8 <= 0.02),
        },
        "G3_format_diff_vs_eq_int8_and_fp8": {
            "delta_cw_r3_q14_minus_best_eq_int8": round(delta_cw_r3_vs_eq_int8, 6),
            "delta_cw_r3_q14_minus_fp8_q14": round(delta_cw_r3_vs_fp8, 6),
            "delta_cp_r3_q14_minus_eq_int8_row": round(cp_r3_q14 - cp_eq_int8_row, 6),
            "delta_cp_r3_q14_minus_fp8_q14": round(cp_r3_q14 - cp_fp8_q14, 6),
            "energy_saving_vs_cw_int8_b1_pct": round(energy_reduction_vs_cw_int8_pct, 2),
            "energy_saving_vs_cw_fp8_b1_pct": round(energy_reduction_vs_cw_fp8_pct, 2),
            "pass": bool(
                (delta_cw_r3_vs_eq_int8 < -0.005 and delta_cw_r3_vs_fp8 < -0.005)
                or (energy_reduction_vs_cw_int8_pct >= 20.0 and energy_reduction_vs_cw_fp8_pct >= 20.0)
            ),
        },
        "G4_competitive_with_real_int4_equal_byte": {
            "delta_cw_r3_q14_minus_real_int4_w4a8": round(delta_cw_r3_vs_real_int4, 6),
            "delta_cw_r3_q14_minus_real_int4_w4a16": round(cw_r3_q14 - real_int4_w4a16_nll, 6),
            "pass": bool(delta_cw_r3_vs_real_int4 <= 0.02),
        },
        "G5_system_decode_energy_ge_20pct_vs_real_log8": {
            "energy_saving_vs_real_log8_b1_pct": round(energy_reduction_vs_real_log8_pct, 2),
            "pass": bool(energy_reduction_vs_real_log8_pct >= 20.0),
        },
        "G6_closed_loop_reenc_drift": {
            "delta_reenc_minus_ideal_r3_q14_cw": round(cw_r3_q14_reenc - cw_r3_q14, 6),
        },
    }

    all_pass = all(gates[k]["pass"] for k in (
        "G1_structural_compression_ge_1_5x",
        "G2_quality_within_0_02_nats_of_real_log8",
        "G3_format_diff_vs_eq_int8_and_fp8",
        "G4_competitive_with_real_int4_equal_byte",
        "G5_system_decode_energy_ge_20pct_vs_real_log8",
    ))
    if all_pass:
        verdict = "PURSUE_COMPLEX_LM_AND_R3"
    elif gates["G2_quality_within_0_02_nats_of_real_log8"]["pass"] and not gates["G3_format_diff_vs_eq_int8_and_fp8"]["pass"]:
        verdict = "COMPLEX_STRUCTURE_OK_BUT_STOP_DEDICATED_R3"
    else:
        verdict = "STOP_COMPLEX_LM_PATH"

    result = {
        "milestone": "R3-2",
        "title": "Pre-Registered $0 Equal-Byte Complex-Linear LM Kill-Test",
        "spend_usd": 0.0,
        "elapsed_s": round(time.perf_counter() - t_all, 2),
        "corpus": str(args.corpus),
        "corpus_manifest": manifest,
        "config": {
            "seeds": args.seeds,
            "steps": args.steps,
            "batch_size": args.batch_size,
            "lr": args.lr,
            "val_windows_calib": args.val_windows,
            "test_windows_eval": args.test_windows,
            "test_tokens_eval": int(args.test_windows * (test_frames.shape[1] - 1)),
            "threads": args.threads,
        },
        "bitexact_parity_vs_r3tile": parity,
        "deployed_bytes_and_energy": byte_table,
        "summary": summary,
        "per_seed": per_seed,
        "gates": gates,
        "verdict": verdict,
    }

    out_path = Path(args.json_out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2) + "\n")
    print(f"\n=== VERDICT: {verdict} (elapsed {result['elapsed_s']}s) ===", flush=True)
    print(f"Wrote {out_path}", flush=True)
    return result


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Pre-registered $0 Equal-Byte Complex-Linear LM Kill-Test")
    p.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS)
    p.add_argument("--json-out", type=Path, default=DEFAULT_JSON_OUT)
    p.add_argument("--seeds", type=int, nargs="+", default=[101, 202, 303])
    p.add_argument("--steps", type=int, default=600)
    p.add_argument("--batch-size", type=int, default=32)
    p.add_argument("--lr", type=float, default=1.5e-3)
    p.add_argument("--val-windows", type=int, default=128)
    p.add_argument("--test-windows", type=int, default=64)
    p.add_argument("--threads", type=int, default=16)
    return p.parse_args()


if __name__ == "__main__":
    run_killtest(parse_args())
