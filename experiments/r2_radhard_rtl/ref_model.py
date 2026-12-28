"""Bit-exact Python reference models & codecs for the Radiation-Hard 16-Lane RTL Tiles.

Matches `hamming22_16_secded.v` and `radhard_tiles.v` bit-for-bit.
"""
from __future__ import annotations

import glob
import os
from pathlib import Path

import numpy as np

COEFF = (16384, 15024, 13777, 12634, 11585, 10624, 9742, 8933)
LOG4_Z7_TO_MAG8 = (0, 4, 7, 10, 14, 19, 26, 127)
LOG4_Z7_VALS = np.array(
    [2.0 ** (-m / 8.0) for m in LOG4_Z7_TO_MAG8[:7]] + [0.0], dtype=np.float32
)


def find_iverilog() -> tuple[str, str]:
    env = os.environ.get("IVERILOG")
    if env:
        iv = env
    else:
        hits = sorted(glob.glob("/nix/store/*-iverilog-13.0/bin/iverilog"))
        if not hits:
            raise FileNotFoundError("iverilog 13.0 not found in /nix/store or $IVERILOG")
        iv = hits[0]
    return iv, str(Path(iv).with_name("vvp"))


def find_yosys() -> str:
    env = os.environ.get("YOSYS")
    if env:
        return env
    hits = sorted(glob.glob("/nix/store/*-yosys-with-plugins-0.69/bin/yosys"))
    if not hits:
        raise FileNotFoundError("yosys 0.69 not found in /nix/store or $YOSYS")
    return hits[0]


# ---------------------------------------------------------------------------
# Hamming(22,16) SEC-DED Reference (exact match to hamming22_16_secded.v)
# ---------------------------------------------------------------------------

_DATA_POS = (2, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 16, 17, 18, 19, 20)


def hamming22_16_encode(d16: int) -> int:
    d = [(d16 >> i) & 1 for i in range(16)]
    p0 = d[0] ^ d[1] ^ d[3] ^ d[4] ^ d[6] ^ d[8] ^ d[10] ^ d[11] ^ d[13] ^ d[15]
    p1 = d[0] ^ d[2] ^ d[3] ^ d[5] ^ d[6] ^ d[9] ^ d[10] ^ d[12] ^ d[13]
    p2 = d[1] ^ d[2] ^ d[3] ^ d[7] ^ d[8] ^ d[9] ^ d[10] ^ d[14] ^ d[15]
    p3 = d[4] ^ d[5] ^ d[6] ^ d[7] ^ d[8] ^ d[9] ^ d[10]
    p4 = d[11] ^ d[12] ^ d[13] ^ d[14] ^ d[15]
    bits = [0] * 22
    bits[0], bits[1], bits[3], bits[7], bits[15] = p0, p1, p2, p3, p4
    for i, pos in enumerate(_DATA_POS):
        bits[pos] = d[i]
    p_all = 0
    for b in bits[:21]:
        p_all ^= b
    bits[21] = p_all
    cw = 0
    for i, b in enumerate(bits):
        cw |= b << i
    return cw


def hamming22_16_decode(cw: int) -> tuple[int, int, int]:
    b = [(cw >> i) & 1 for i in range(22)]
    s0 = b[0] ^ b[2] ^ b[4] ^ b[6] ^ b[8] ^ b[10] ^ b[12] ^ b[14] ^ b[16] ^ b[18] ^ b[20]
    s1 = b[1] ^ b[2] ^ b[5] ^ b[6] ^ b[9] ^ b[10] ^ b[13] ^ b[14] ^ b[17] ^ b[18]
    s2 = b[3] ^ b[4] ^ b[5] ^ b[6] ^ b[11] ^ b[12] ^ b[13] ^ b[14] ^ b[19] ^ b[20]
    s3 = b[7] ^ b[8] ^ b[9] ^ b[10] ^ b[11] ^ b[12] ^ b[13] ^ b[14]
    s4 = b[15] ^ b[16] ^ b[17] ^ b[18] ^ b[19] ^ b[20]
    syn = s0 | (s1 << 1) | (s2 << 2) | (s3 << 3) | (s4 << 4)
    p_err = 0
    for bit in b:
        p_err ^= bit
    single_err = 1 if (p_err and syn <= 21) else 0
    double_err = 1 if ((not p_err and syn != 0) or (p_err and syn > 21)) else 0
    if double_err:
        return 0, single_err, double_err  # fail-safe zero scale, as in RTL
    cw_corr = cw & ((1 << 21) - 1)
    if p_err and 1 <= syn <= 21:
        cw_corr ^= 1 << (syn - 1)
    out = 0
    for i, pos in enumerate(_DATA_POS):
        out |= ((cw_corr >> pos) & 1) << i
    return out, single_err, double_err


# ---------------------------------------------------------------------------
# Bit-exact Lane PE Reference Functions (match radhard_tiles.v exactly)
# ---------------------------------------------------------------------------

def pe_r2_log8_z127(x: int, w: int) -> int:
    mx, mw = x & 0x7F, w & 0x7F
    if mx == 127 or mw == 127:
        return 0
    k = mx + mw
    shift = k >> 3
    if shift >= 16:
        return 0
    mag = COEFF[k & 7] >> shift
    return -mag if ((x ^ w) & 0x80) else mag


def pe_r2_log8_z0(x: int, w: int) -> int:
    mx, mw = x & 0x7F, w & 0x7F
    if mx == 0 or mw == 0:
        return 0
    k = (mx + mw - 2) & 0xFF
    shift = k >> 3
    if shift >= 16:
        return 0
    mag = COEFF[k & 7] >> shift
    return -mag if ((x ^ w) & 0x80) else mag


def pe_r2_log4_z7(x: int, w4: int) -> int:
    w8 = ((w4 & 0x8) << 4) | LOG4_Z7_TO_MAG8[w4 & 0x7]
    return pe_r2_log8_z127(x, w8)


def pe_int8_sm(x: int, w: int) -> int:
    mag = (x & 0x7F) * (w & 0x7F)
    return -mag if ((x ^ w) & 0x80) else mag


def pe_fp8_sat(x: int, w: int) -> int:
    hx = 1 if (x & 0x78) != 0 else 0
    hw = 1 if (w & 0x78) != 0 else 0
    ex = ((x >> 3) & 0xF) | (0 if hx else 1)
    ew = ((w >> 3) & 0xF) | (0 if hw else 1)
    p = ((hx << 3) | (x & 0x7)) * ((hw << 3) | (w & 0x7))
    k = 30 - ex - ew
    sh = (p << 14) >> k
    mag = (sh >> 6) & 0xFFFF
    return -mag if ((x ^ w) & 0x80) else mag


def tile_dot_ref(fmt: str, x32: list[int], w32: list[int]) -> int:
    fn = {
        "r2_log8_z127": pe_r2_log8_z127,
        "r2_log8_z127_noecc": pe_r2_log8_z127,
        "r2_log8_z0": pe_r2_log8_z0,
        "r2_log4_z7": pe_r2_log4_z7,
        "int8_sm": pe_int8_sm,
        "fp8_sat": pe_fp8_sat,
    }[fmt]
    return sum(fn(x, w) for x, w in zip(x32, w32))


# ---------------------------------------------------------------------------
# Block-Normalized Encoders (Shared FP16 Peak Scale across ALL 4 Formats)
# ---------------------------------------------------------------------------

def fp16_to_u16(val: float) -> int:
    return int(np.float16(val).view(np.uint16))


def u16_to_fp16_float(u16: int) -> float:
    return float(np.uint16(u16 & 0xFFFF).view(np.float16).astype(np.float32))


def encode_r2_log8_z127(vec: np.ndarray, peak: float) -> list[int]:
    peak = max(float(peak), 1e-12)
    out = []
    for v in vec:
        a = abs(float(v)) / peak
        if a < (2.0 ** -15.875):
            out.append(0x7F)
        else:
            m = int(np.clip(round(-8.0 * np.log2(max(a, 2.0 ** -16.0))), 0, 126))
            out.append((0x80 if v < 0 else 0) | m)
    return out


def encode_r2_log8_z0(vec: np.ndarray, peak: float) -> list[int]:
    peak = max(float(peak), 1e-12)
    out = []
    for v in vec:
        a = abs(float(v)) / peak
        if a < (2.0 ** -16.75):
            out.append(0x00)
        else:
            m = int(np.clip(round(1.0 - 8.0 * np.log2(max(a, 2.0 ** -16.0))), 1, 127))
            out.append((0x80 if v < 0 else 0) | m)
    return out


def encode_r2_log4_z7(vec: np.ndarray, peak: float) -> list[int]:
    peak = max(float(peak), 1e-12)
    out = []
    for v in vec:
        a = abs(float(v)) / peak
        idx = int(np.argmin(np.abs(LOG4_Z7_VALS - a)))
        if idx == 7:
            out.append(0x7)  # exact +0 code 0b0111
        else:
            out.append((0x8 if v < 0 else 0) | idx)
    return out


def encode_int8_sm(vec: np.ndarray, peak: float) -> list[int]:
    peak = max(float(peak), 1e-12)
    out = []
    for v in vec:
        q = int(np.clip(round(float(v) / peak * 127.0), -127, 127))
        if q == 0:
            out.append(0)
        else:
            out.append((0x80 if q < 0 else 0) | abs(q))
    return out


def encode_fp8_sat(vec: np.ndarray, peak: float) -> list[int]:
    peak = max(float(peak), 1e-12)
    out = []
    for v in vec:
        xn = float(v) / peak * 448.0
        sgn = 0x80 if xn < 0 else 0
        ax = min(abs(xn), 448.0)
        if ax == 0.0:
            out.append(0)
        elif ax < (2.0 ** -6):
            sub_m = int(np.clip(round(ax * (2.0 ** 9)), 0, 7))
            out.append(sgn | sub_m if sub_m > 0 else 0)
        else:
            e_unb = int(np.floor(np.log2(ax)))
            e = int(np.clip(e_unb + 7, 1, 15))
            m = int(round((ax / (2.0 ** (e - 7)) - 1.0) * 8.0))
            if m == 8:
                m = 0
                e = min(15, e + 1)
            if e == 15 and m > 6:
                m = 6
            out.append(sgn | (e << 3) | m)
    return out


ACC_NORM_DIV = {
    "r2_log8_z127": 16384.0,
    "r2_log8_z127_noecc": 16384.0,
    "r2_log8_z0": 16384.0,
    "r2_log4_z7": 16384.0,
    "int8_sm": 127.0 * 127.0,
    "fp8_sat": 50176.0,  # (448*448)/4.0, matching pe_fp8_sat Q(-2) shift
}
