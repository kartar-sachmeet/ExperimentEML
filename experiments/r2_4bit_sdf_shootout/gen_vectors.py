#!/usr/bin/env python3
"""Generate ONE shared heavy-tail Student-t(df=4) physical stimulus stream
(512 cycles = 16 groups of 32 cycles, 4 contexts x 4 rows, exact Shot 2 v2 seed 20261224)
encoded cleanly into all 4-bit shootout formats plus per-group g=32 fixed-point and E8M0 scales.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
import numpy as np

LOG4_OPT_CODES = (0, 1, 5, 8, 11, 15, 20, 27)
LOG4_OPT_VALS = np.array([0.0] + [2.0 ** (-(c - 1) / 8.0) for c in LOG4_OPT_CODES[1:]], dtype=np.float64)

LOG4_STEP4_CODES = (0, 1, 5, 9, 13, 17, 21, 25)
LOG4_STEP4_VALS = np.array([0.0] + [2.0 ** (-(c - 1) / 8.0) for c in LOG4_STEP4_CODES[1:]], dtype=np.float64)

# OCP MXFP4 (FP4-E2M1): 1 sign, 2 exp (bias=1), 1 mant -> +/- {0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0}
FP4_E2M1_VALS = np.array([0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0], dtype=np.float64)


def enc_log8(v: float) -> int:
    a = abs(v)
    if a < 2.0 ** -16.75:
        return 0
    m = int(round(1.0 - 8.0 * math.log2(max(a, 2.0 ** -16.0))))
    m = max(1, min(127, m))
    return m | (0x80 if v < 0 else 0)


def enc_log4_opt(v: float) -> int:
    idx = int(np.argmin(np.abs(LOG4_OPT_VALS - abs(v))))
    if idx == 0:
        return 0
    return idx | (0x8 if v < 0 else 0)


def enc_log4_step4(v: float) -> int:
    idx = int(np.argmin(np.abs(LOG4_STEP4_VALS - abs(v))))
    if idx == 0:
        return 0
    return idx | (0x8 if v < 0 else 0)


def enc_int8(v: float) -> int:
    q = max(-127, min(127, int(round(v * 127.0))))
    return q & 0xFF


def enc_int4(v: float) -> int:
    q = max(-7, min(7, int(round(v * 7.0))))
    return q & 0xF


def enc_fp8_e4m3(v: float) -> int:
    # OCP FP8-E4M3: normalize peak 1.0 -> 448.0 (exp=15, mant=6)
    x = v * 448.0
    sgn = 1 if x < 0 else 0
    ax = min(abs(x), 448.0)
    if ax < 2.0 ** -9:
        return 0
    if ax < 2.0 ** -6:
        m = max(0, min(7, int(round(ax * (2.0 ** 9)))))
        return (sgn << 7) | m
    e_unb = int(math.floor(math.log2(ax)))
    e = max(1, min(15, e_unb + 7))
    m = int(round((ax / (2.0 ** (e - 7)) - 1.0) * 8.0))
    if m == 8:
        m = 0
        e = min(15, e + 1)
    if e == 15 and m > 6:
        m = 6
    return (sgn << 7) | (e << 3) | m


def enc_fp4_e2m1(v: float) -> int:
    """Encode normalized v in [-1.0, 1.0] into OCP FP4-E2M1 (peak 1.0 -> 6.0).
    Magnitude codes: 0->0.0, 1->0.5 (subnormal), 2->1.0, 3->1.5, 4->2.0, 5->3.0, 6->4.0, 7->6.0.
    """
    a = min(abs(v) * 6.0, 6.0)
    idx = int(np.argmin(np.abs(FP4_E2M1_VALS - a)))
    if idx == 0:
        return 0
    return idx | (0x8 if v < 0 else 0)


def decode_fp4_e2m1(code: int) -> float:
    """Exact OCP FP4-E2M1 decode to float (including subnormals +/-0.5 and -0.0)."""
    c = code & 0xF
    sgn = -1.0 if (c & 0x8) else 1.0
    exp = (c >> 1) & 0x3
    mant = c & 0x1
    if exp == 0:
        val = 0.5 * mant  # subnormal: 0.0 or 0.5
    else:
        val = (1.0 + 0.5 * mant) * (2.0 ** (exp - 1))
    return sgn * val


def decode_fp8_e4m3(code: int) -> float:
    """Exact OCP FP8-E4M3 finite decode to float."""
    c = code & 0xFF
    sgn = -1.0 if (c & 0x80) else 1.0
    exp = (c >> 3) & 0xF
    mant = c & 0x7
    if exp == 0:
        val = (mant / 8.0) * (2.0 ** -6)
    else:
        val = (1.0 + mant / 8.0) * (2.0 ** (exp - 7))
    return sgn * val


def generate_stream(seed: int = 20261224, t_steps: int = 512) -> dict:
    """Generate exact Shot 2 v2 RNG stream (seed=20261224, df=4) with true per-row g=32 normalization
    and realistic per-group shared scales derived from unnormalized group peaks."""
    rng = np.random.default_rng(seed)
    x_unnorm = rng.standard_t(df=4.0, size=(t_steps, 4))
    w_unnorm_full = rng.standard_t(df=4.0, size=(t_steps, 16))
    w_unnorm = w_unnorm_full[:, :4].copy()

    x_norm = np.zeros_like(x_unnorm)
    w_norm = np.zeros_like(w_unnorm)
    n_groups = t_steps // 32
    s_raw = np.zeros((n_groups, 4), dtype=np.float64)

    for g in range(n_groups):
        t0 = g * 32
        t1 = t0 + 32
        x_peak = np.maximum(np.max(np.abs(x_unnorm[t0:t1]), axis=0), 1e-6)
        w_peak = np.maximum(np.max(np.abs(w_unnorm[t0:t1]), axis=0), 1e-6)
        x_norm[t0:t1] = x_unnorm[t0:t1] / x_peak[None, :]
        w_norm[t0:t1] = w_unnorm[t0:t1] / w_peak[None, :]
        # Per-row shared group scale sw * mean_ctx(sx)
        s_raw[g] = w_peak * float(np.mean(x_peak))

    max_s = float(np.max(s_raw))
    # 16-bit unsigned fixed-point scales in [1, 65535]
    scale_g32 = np.clip(np.round((s_raw / max_s) * 65535.0), 1, 65535).astype(np.int64)
    # 8-bit OCP MX E8M0 relative right-shift exponent in [0, 15]
    scale_e8m0 = np.clip(np.round(np.log2(max_s / np.maximum(s_raw, 1e-12))), 0, 15).astype(np.int64)

    def _encode_mat(arr: np.ndarray, fn) -> np.ndarray:
        out = np.zeros(arr.shape, dtype=np.int64)
        for t in range(arr.shape[0]):
            for j in range(arr.shape[1]):
                out[t, j] = fn(float(arr[t, j]))
        return out

    return {
        "x_norm": x_norm,
        "w_norm": w_norm,
        "x_log8": _encode_mat(x_norm, enc_log8),
        "w_log4_opt": _encode_mat(w_norm, enc_log4_opt),
        "w_log4_step4": _encode_mat(w_norm, enc_log4_step4),
        "x_int8": _encode_mat(x_norm, enc_int8),
        "w_int4": _encode_mat(w_norm, enc_int4),
        "x_fp8": _encode_mat(x_norm, enc_fp8_e4m3),
        "w_fp4": _encode_mat(w_norm, enc_fp4_e2m1),
        "scale_g32": scale_g32,
        "scale_e8m0": scale_e8m0,
    }


def _pack_lines(mat: np.ndarray, bits: int) -> list[str]:
    mask = (1 << bits) - 1
    hex_digits = (mat.shape[1] * bits) // 4
    lines = []
    for row in mat:
        val = 0
        for i, v in enumerate(row):
            val |= (int(v) & mask) << (i * bits)
        lines.append(f"{val:0{hex_digits}x}")
    return lines


def write_vectors(out_dir: Path, seed: int = 20261224) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    s = generate_stream(seed=seed)

    (out_dir / "x_log8.hex").write_text("\n".join(_pack_lines(s["x_log8"], 8)) + "\n")
    (out_dir / "w_log4_opt.hex").write_text("\n".join(_pack_lines(s["w_log4_opt"], 4)) + "\n")
    (out_dir / "w_log4_in8.hex").write_text("\n".join(_pack_lines(s["w_log4_opt"], 8)) + "\n")
    (out_dir / "w_log4_step4.hex").write_text("\n".join(_pack_lines(s["w_log4_step4"], 4)) + "\n")
    (out_dir / "x_int8.hex").write_text("\n".join(_pack_lines(s["x_int8"], 8)) + "\n")
    (out_dir / "w_int4.hex").write_text("\n".join(_pack_lines(s["w_int4"], 4)) + "\n")
    (out_dir / "x_fp8.hex").write_text("\n".join(_pack_lines(s["x_fp8"], 8)) + "\n")
    (out_dir / "w_fp4.hex").write_text("\n".join(_pack_lines(s["w_fp4"], 4)) + "\n")
    (out_dir / "scale_g32.hex").write_text("\n".join(_pack_lines(s["scale_g32"], 16)) + "\n")
    (out_dir / "scale_e8m0.hex").write_text("\n".join(_pack_lines(s["scale_e8m0"], 8)) + "\n")

    stats = {
        "seed": seed,
        "cycles": 512,
        "groups": 16,
        "group_size": 32,
        "scale_g32_min": int(np.min(s["scale_g32"])),
        "scale_g32_max": int(np.max(s["scale_g32"])),
        "scale_g32_median": int(np.median(s["scale_g32"])),
        "scale_e8m0_min": int(np.min(s["scale_e8m0"])),
        "scale_e8m0_max": int(np.max(s["scale_e8m0"])),
        "fp4_zero_frac": round(float(np.mean((s["w_fp4"] & 0x7) == 0)), 4),
        "fp4_subnormal_frac": round(float(np.mean((s["w_fp4"] & 0x7) == 1)), 4),
        "log4_opt_zero_frac": round(float(np.mean((s["w_log4_opt"] & 0x7) == 0)), 4),
        "int4_zero_frac": round(float(np.mean(s["w_int4"] == 0)), 4),
    }
    (out_dir / "vector_stats.json").write_text(json.dumps(stats, indent=2) + "\n")
    return s


if __name__ == "__main__":
    write_vectors(Path(sys.argv[1]))
    print(f"Wrote 4-bit shootout vectors to {sys.argv[1]}")
