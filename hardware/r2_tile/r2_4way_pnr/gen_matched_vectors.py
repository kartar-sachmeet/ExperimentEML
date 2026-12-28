#!/usr/bin/env python3
"""Generate ONE shared physical Gaussian/LLM stimulus stream (512 cycles x 4 ctx x 16 rows)
encoded bit-accurately into Log8, Log4-Opt, INT8, FP8-E4M3, and INT4 hex files so all 6
routed tiles experience the EXACT SAME physical signal distribution (fixing Codex §4C)."""
from __future__ import annotations

import math
import sys
from pathlib import Path
import numpy as np

LOG4_OPT_CODES = [0, 1, 5, 8, 11, 15, 20, 27]
LOG4_OPT_VALS = np.array([0.0] + [2.0 ** (-(c - 1) / 8.0) for c in LOG4_OPT_CODES[1:]], dtype=np.float64)
LOG4_STEP4_CODES = [0, 1, 5, 9, 13, 17, 21, 25]
LOG4_STEP4_VALS = np.array([0.0] + [2.0 ** (-(c - 1) / 8.0) for c in LOG4_STEP4_CODES[1:]], dtype=np.float64)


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
    # Normalize peak=1.0 -> 448.0 (exp=15, mant=6)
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


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(20261224)
    T = 512
    # Realistic LLM activations & weights (heavy-tail clipped to [-1, 1] per 32-cycle group)
    x_raw = rng.standard_t(df=4.0, size=(T, 4))
    w_raw = rng.standard_t(df=4.0, size=(T, 16))
    # True per-row g=32 group normalization (fixes Claude Audit F7: previously normalized 32x16=512 weights together)
    for t0 in range(0, T, 32):
        x_raw[t0 : t0 + 32] /= np.maximum(np.max(np.abs(x_raw[t0 : t0 + 32]), axis=0, keepdims=True), 1e-6)
        w_raw[t0 : t0 + 32] /= np.maximum(np.max(np.abs(w_raw[t0 : t0 + 32]), axis=0, keepdims=True), 1e-6)

    def _pack_words(arr: np.ndarray, fn, bits: int) -> list[str]:
        lines = []
        mask = (1 << bits) - 1
        for row in arr:
            val = 0
            for i, v in enumerate(row):
                val |= (fn(float(v)) & mask) << (i * bits)
            hex_digits = (len(row) * bits) // 4
            lines.append(f"{val:0{hex_digits}x}")
        return lines

    (out_dir / "x_log8.hex").write_text("\n".join(_pack_words(x_raw, enc_log8, 8)) + "\n")
    (out_dir / "w_log8.hex").write_text("\n".join(_pack_words(w_raw, enc_log8, 8)) + "\n")
    (out_dir / "w_log4_4b.hex").write_text("\n".join(_pack_words(w_raw, enc_log4_opt, 4)) + "\n")
    # Fixes Claude Audit F2: dedicated step4 codebook hex file for tile16_r2_log4_step4
    (out_dir / "w_log4_step4_4b.hex").write_text("\n".join(_pack_words(w_raw, enc_log4_step4, 4)) + "\n")
    # For dual tile in w4_mode=1: place 4-bit Log4 code in low nibble of each 8-bit lane
    (out_dir / "w_log4_in8.hex").write_text("\n".join(_pack_words(w_raw, enc_log4_opt, 8)) + "\n")
    (out_dir / "x_int8.hex").write_text("\n".join(_pack_words(x_raw, enc_int8, 8)) + "\n")
    (out_dir / "w_int8.hex").write_text("\n".join(_pack_words(w_raw, enc_int8, 8)) + "\n")
    (out_dir / "w_int4_4b.hex").write_text("\n".join(_pack_words(w_raw, enc_int4, 4)) + "\n")
    (out_dir / "x_fp8.hex").write_text("\n".join(_pack_words(x_raw, enc_fp8_e4m3, 8)) + "\n")
    (out_dir / "w_fp8.hex").write_text("\n".join(_pack_words(w_raw, enc_fp8_e4m3, 8)) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
