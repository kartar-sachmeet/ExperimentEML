#!/usr/bin/env python3
"""Independent golden model, stimulus generator, bit-width audit, and expected hashes
for Items 13 (narrowed accumulators + capture registers) & 14 (K=2, K=4 adder trees).

Stimulus lanes 0..3 of x and 0..15 of w are BIT-FOR-BIT IDENTICAL to
hardware/r2_tile/r2_4way_pnr/gen_matched_vectors.py (seed 20261224, true per-column g=32
heavy-tail t(df=4) normalization). Lanes 4..15 of x are i.i.d. draws from the same RNG
and normalization for K=2 (8 activation lanes) and K=4 (16 activation lanes).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "hardware/r2_tile/r2_4way_pnr"))
from gen_matched_vectors import enc_fp8_e4m3, enc_int8, enc_log8  # noqa: E402

LOG8_COEFF = (16384, 15024, 13777, 12634, 11585, 10624, 9742, 8933)


def prod_log8(x: int, w: int) -> int:
    mx, mw = x & 0x7F, w & 0x7F
    if mx == 0 or mw == 0:
        return 0
    k = mx + mw - 2
    sh = k >> 3
    if sh >= 16:
        return 0
    mag = LOG8_COEFF[k & 7] >> sh
    return -mag if ((x ^ w) & 0x80) else mag


def prod_int8(x: int, w: int) -> int:
    sx = x - 256 if x >= 128 else x
    sw = w - 256 if w >= 128 else w
    return sx * sw


def prod_fp8(x: int, w: int, q14_align: bool = False) -> int:
    hx = 1 if (x & 0x78) != 0 else 0
    hw = 1 if (w & 0x78) != 0 else 0
    ex = ((x >> 3) & 0xF) | (0 if hx else 1)
    ew = ((w >> 3) & 0xF) | (0 if hw else 1)
    p = ((hx << 3) | (x & 7)) * ((hw << 3) | (w & 7))
    k = 30 - ex - ew
    sh = (p << 14) >> k
    mag = (sh >> 8) & 0x3FFF if q14_align else (sh >> 6) & 0xFFFF
    return -mag if ((x ^ w) & 0x80) else mag


def bitwidth_audit() -> dict:
    """Exhaustive worst-case per-term magnitude check over all 256x256 byte pairs."""
    max_log8 = max(abs(prod_log8(x, w)) for x in range(256) for w in range(256))
    # Symmetric INT8 [-127, 127] vs full two's complement [-128, 127]
    sym_codes = [c for c in range(256) if c != 0x80]
    max_int8_sym = max(abs(prod_int8(x, w)) for x in sym_codes for w in sym_codes)
    max_int8_full = max(abs(prod_int8(x, w)) for x in range(256) for w in range(256))
    # OCP FP8-E4M3 finite codes (exclude 0x7F and 0xFF NaNs) vs all 256 codes
    fp8_finite = [c for c in range(256) if (c & 0x7F) != 0x7F]
    max_fp8_fin = max(abs(prod_fp8(x, w, False)) for x in fp8_finite for w in fp8_finite)
    max_fp8_all = max(abs(prod_fp8(x, w, False)) for x in range(256) for w in range(256))
    max_fp8_q14 = max(abs(prod_fp8(x, w, True)) for x in fp8_finite for w in fp8_finite)

    def _req_bits(max_term: int, depth: int = 16383) -> dict:
        max_sum = max_term * depth
        # Signed W-bit range is [-2^(W-1), 2^(W-1)-1]
        w = 1
        while (1 << (w - 1)) - 1 < max_sum:
            w += 1
        return {
            "max_abs_term": max_term,
            "max_abs_sum_at_16383": max_sum,
            "exact_signed_bits_at_16383": w,
            "max_safe_depth_at_exact_bits": ((1 << (w - 1)) - 1) // max_term,
            "max_safe_depth_at_29b": ((1 << 28) - 1) // max_term,
            "fits_29b_at_16383": max_sum <= ((1 << 28) - 1),
            "fits_29b_at_16384": (max_term * 16384) <= ((1 << 28) - 1),
        }

    return {
        "log8_q14": _req_bits(max_log8),
        "int8_symmetric_127": _req_bits(max_int8_sym),
        "int8_full_twos_comp": _req_bits(max_int8_full),
        "fp8_e4m3_finite_exact": _req_bits(max_fp8_fin),
        "fp8_e4m3_all256_exact": _req_bits(max_fp8_all),
        "fp8_e4m3_q14_aligned": _req_bits(max_fp8_q14),
    }


def _sext32(val: int, aw: int) -> int:
    mask = (1 << aw) - 1
    v = val & mask
    if v & (1 << (aw - 1)):
        v -= 1 << aw
    return v & 0xFFFFFFFF


def _rol128(h: int) -> int:
    return ((h << 1) | (h >> 127)) & ((1 << 128) - 1)


def simulate_tile(
    x_mat: np.ndarray,
    w_mat: np.ndarray,
    prod_fn,
    aw: int,
    k_fanin: int = 1,
    has_cap: bool = False,
) -> str:
    """Bit-exact cycle-level simulation matching tb_narrow_tree.sv (1-cycle stage-0 input reg)."""
    T = len(x_mat)
    assert T == 512
    R = 4 // k_fanin
    C = 4
    period = 32 // k_fanin  # depth-32 dot product completes every 32/K cycles

    # Stage-0 registered inputs + PE state
    cl_s = 0
    en_s = 0
    x_s = [0] * (C * k_fanin)
    w_s = [0] * 4
    sums = [[0] * R for _ in range(C)]
    saved = [[0] * R for _ in range(C)]

    def fold(arr) -> int:
        out = 0
        for c in range(C):
            lane = 0
            for r in range(R):
                lane ^= _sext32(arr[c][r], aw)
            out |= lane << (c * 32)
        return out

    def step(clear_in: int, acc_en_in: int, x_in: list[int], w_in: list[int]) -> None:
        nonlocal cl_s, en_s, x_s, w_s, sums, saved
        # Compute next state using current registered stage-0 values (non-blocking semantics)
        next_sums = [[0] * R for _ in range(C)]
        next_saved = [[saved[c][r] for r in range(R)] for c in range(C)]
        for c in range(C):
            for r in range(R):
                term = 0
                for kk in range(k_fanin):
                    xv = x_s[c * k_fanin + kk]
                    wv = w_s[r * k_fanin + kk]
                    term += prod_fn(int(xv), int(wv))
                if en_s:
                    raw = term if cl_s else (sums[c][r] + term)
                elif cl_s:
                    raw = 0
                else:
                    raw = sums[c][r]
                # Wrap to signed AW bits
                mask = (1 << aw) - 1
                raw &= mask
                if raw & (1 << (aw - 1)):
                    raw -= 1 << aw
                next_sums[c][r] = raw
                if has_cap and (cl_s or not en_s):
                    next_saved[c][r] = sums[c][r]
        sums = next_sums
        saved = next_saved
        cl_s = clear_in
        en_s = acc_en_in
        x_s = list(x_in)
        w_s = list(w_in)

    h = 0
    for cyc in range(T):
        clear_in = 1 if (cyc % period) == 0 else 0
        acc_en_in = 1
        x_in = [int(x_mat[cyc, i]) for i in range(C * k_fanin)]
        w_in = [int(w_mat[cyc, i]) for i in range(4)]
        # On posedge clk inside cycle cyc:
        step(clear_in, acc_en_in, x_in, w_in)
        if (cyc % period) == (period - 1):
            y_fold = fold(saved if has_cap else sums)
            h = _rol128(h) ^ y_fold

    # Post-loop: acc_en=0, clear=0, 4 clocks (matches tb_tile16.sv exactly)
    # Note: tb sets acc_en=0 at negedge, then repeat(4) @(negedge clk) -> 4 posedges!
    for _ in range(4):
        step(0, 0, x_in, w_in)
    y_fold = fold(saved if has_cap else sums)
    h ^= y_fold
    return f"{h:032x}"


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    audit = bitwidth_audit()
    (out_dir / "bitwidth_audit.json").write_text(json.dumps(audit, indent=2) + "\n")

    # Exact Shot 2 v2 RNG stream for first (512, 4) x and (512, 16) w, plus 12 extra x lanes
    rng = np.random.default_rng(20261224)
    T = 512
    x_raw_4 = rng.standard_t(df=4.0, size=(T, 4))
    w_raw_16 = rng.standard_t(df=4.0, size=(T, 16))
    x_raw_12 = rng.standard_t(df=4.0, size=(T, 12))
    x_raw_16 = np.concatenate([x_raw_4, x_raw_12], axis=1)

    for t0 in range(0, T, 32):
        x_raw_16[t0 : t0 + 32] /= np.maximum(
            np.max(np.abs(x_raw_16[t0 : t0 + 32]), axis=0, keepdims=True), 1e-6
        )
        w_raw_16[t0 : t0 + 32] /= np.maximum(
            np.max(np.abs(w_raw_16[t0 : t0 + 32]), axis=0, keepdims=True), 1e-6
        )

    def _encode_mat(arr: np.ndarray, fn) -> np.ndarray:
        out = np.zeros(arr.shape, dtype=np.int64)
        for t in range(arr.shape[0]):
            for j in range(arr.shape[1]):
                out[t, j] = fn(float(arr[t, j]))
        return out

    def _write_hex(path: Path, mat: np.ndarray) -> None:
        ncols = mat.shape[1]
        hex_digits = ncols * 2
        lines = []
        for row in mat:
            val = 0
            for i, v in enumerate(row):
                val |= (int(v) & 0xFF) << (i * 8)
            lines.append(f"{val:0{hex_digits}x}")
        path.write_text("\n".join(lines) + "\n")

    x_log8 = _encode_mat(x_raw_16, enc_log8)
    w_log8 = _encode_mat(w_raw_16, enc_log8)
    x_int8 = _encode_mat(x_raw_16[:, :4], enc_int8)
    w_int8 = _encode_mat(w_raw_16, enc_int8)
    x_fp8 = _encode_mat(x_raw_16[:, :4], enc_fp8_e4m3)
    w_fp8 = _encode_mat(w_raw_16, enc_fp8_e4m3)

    _write_hex(out_dir / "x_log8_16.hex", x_log8)
    _write_hex(out_dir / "w_log8_16.hex", w_log8)
    _write_hex(out_dir / "x_int8_4.hex", x_int8)
    _write_hex(out_dir / "w_int8_16.hex", w_int8)
    _write_hex(out_dir / "x_fp8_4.hex", x_fp8)
    _write_hex(out_dir / "w_fp8_16.hex", w_fp8)

    configs = [
        ("tile16_r2_log8_acc32", x_log8, w_log8, prod_log8, 32, 1, False),
        ("tile16_r2_log8_acc29", x_log8, w_log8, prod_log8, 29, 1, False),
        ("tile16_int8_booth_acc32", x_int8, w_int8, prod_int8, 32, 1, False),
        ("tile16_int8_booth_acc29", x_int8, w_int8, prod_int8, 29, 1, False),
        ("tile16_fp8_e4m3_acc32", x_fp8, w_fp8, lambda x, w: prod_fp8(x, w, False), 32, 1, False),
        ("tile16_fp8_e4m3_acc31", x_fp8, w_fp8, lambda x, w: prod_fp8(x, w, False), 31, 1, False),
        ("tile16_fp8_e4m3_q14_acc29", x_fp8, w_fp8, lambda x, w: prod_fp8(x, w, True), 29, 1, False),
        ("tile16_r2_log8_cap32", x_log8, w_log8, prod_log8, 32, 1, True),
        ("tile16_r2_log8_cap29", x_log8, w_log8, prod_log8, 29, 1, True),
        ("tile16_int8_booth_cap32", x_int8, w_int8, prod_int8, 32, 1, True),
        ("tile16_int8_booth_cap29", x_int8, w_int8, prod_int8, 29, 1, True),
        ("tile16_r2_log8_k2_acc32", x_log8, w_log8, prod_log8, 32, 2, False),
        ("tile16_r2_log8_k2_acc29", x_log8, w_log8, prod_log8, 29, 2, False),
        ("tile16_r2_log8_k4_acc32", x_log8, w_log8, prod_log8, 32, 4, False),
        ("tile16_r2_log8_k4_acc29", x_log8, w_log8, prod_log8, 29, 4, False),
    ]

    hashes = {}
    for name, xm, wm, pfn, aw, kfan, hcap in configs:
        h = simulate_tile(xm, wm, pfn, aw, kfan, hcap)
        hashes[name] = h
        (out_dir / f"{name}.hash").write_text(f"FINAL_HASH {h}\n")

    # Sanity-check exact bit-identity of narrowed vs 32-bit hashes!
    assert hashes["tile16_r2_log8_acc29"] == hashes["tile16_r2_log8_acc32"]
    assert hashes["tile16_int8_booth_acc29"] == hashes["tile16_int8_booth_acc32"]
    assert hashes["tile16_fp8_e4m3_acc31"] == hashes["tile16_fp8_e4m3_acc32"]
    assert hashes["tile16_r2_log8_cap29"] == hashes["tile16_r2_log8_cap32"]
    assert hashes["tile16_int8_booth_cap29"] == hashes["tile16_int8_booth_cap32"]
    assert hashes["tile16_r2_log8_k2_acc29"] == hashes["tile16_r2_log8_k2_acc32"]
    assert hashes["tile16_r2_log8_k4_acc29"] == hashes["tile16_r2_log8_k4_acc32"]

    (out_dir / "expected_hashes.json").write_text(json.dumps(hashes, indent=2) + "\n")
    print("Generated vectors + bitwidth_audit.json + expected_hashes.json (all 7 narrow==32b assertions PASS)")
    for k, v in audit.items():
        print(f"  {k:24s}: max|term|={v['max_abs_term']:6d}  exact_bits@16383={v['exact_signed_bits_at_16383']:2d}  max_D@29b={v['max_safe_depth_at_29b']:5d}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
