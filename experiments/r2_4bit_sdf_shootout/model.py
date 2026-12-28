#!/usr/bin/env python3
"""Independent bit-exact Python golden model for ALL 14 tiles in the 4-bit Silicon Shootout
(Suite A raw 16-PE tiles, Suite B g=32 fixed-point group-scaling tiles, and Suite B-E8M0
shift-scaling sensitivity tiles).

Verifies exact bit-level FINAL_HASH parity against RTL, zero-delay gates, and SDF gates.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
import numpy as np

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

from gen_vectors import (  # noqa: E402
    LOG4_OPT_CODES,
    LOG4_STEP4_CODES,
    write_vectors,
)

LOG8_COEFF = (16384, 15024, 13777, 12634, 11585, 10624, 9742, 8933)


def expand_log4_opt(w4: int) -> int:
    sgn = (w4 & 0x8) << 4
    mag = LOG4_OPT_CODES[w4 & 0x7]
    return sgn | mag


def expand_log4_step4(w4: int) -> int:
    sgn = (w4 & 0x8) << 4
    m = w4 & 0x7
    mag = 0 if m == 0 else (((m - 1) << 2) + 1)
    assert mag == LOG4_STEP4_CODES[m]
    return sgn | mag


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


def prod_log4_opt(x: int, w4: int) -> int:
    return prod_log8(x, expand_log4_opt(w4))


def prod_log4_step4(x: int, w4: int) -> int:
    return prod_log8(x, expand_log4_step4(w4))


def prod_w4int4(x: int, w4: int) -> int:
    sx = (x & 0xFF) - 256 if (x & 0x80) else (x & 0xFF)
    sw = (w4 & 0xF) - 16 if (w4 & 0x8) else (w4 & 0xF)
    return sx * sw


def prod_w4fp4_a8fp8(x: int, w4: int) -> int:
    """Bit-exact golden model of pe_w4fp4_a8fp8_prod."""
    x &= 0xFF
    w4 &= 0xF
    hx = 1 if (x & 0x78) != 0 else 0
    hw = 1 if (w4 & 0x6) != 0 else 0
    ex = ((x >> 3) & 0xF) | (0 if hx else 1)
    ew = ((w4 >> 1) & 0x3) | (0 if hw else 1)
    p = ((hx << 3) | (x & 0x7)) * ((hw << 1) | (w4 & 0x1))
    k = 18 - ex - ew
    mag = ((p << 9) >> k) & 0x7FFF if k < 15 else 0
    sgn = ((x >> 7) ^ (w4 >> 3)) & 1
    return -mag if sgn else mag


def _wrap_signed(val: int, bits: int) -> int:
    mask = (1 << bits) - 1
    v = val & mask
    if v & (1 << (bits - 1)):
        v -= 1 << bits
    return v


def _rol128(h: int) -> int:
    return ((h << 1) | (h >> 127)) & ((1 << 128) - 1)


def _fold32(arr_c_r: list[list[int]]) -> int:
    out = 0
    for c in range(4):
        lane = 0
        for r in range(4):
            lane ^= arr_c_r[c][r] & 0xFFFFFFFF
        out |= lane << (c * 32)
    return out


def simulate_suite_a(x_mat: np.ndarray, w_mat: np.ndarray, prod_fn) -> str:
    """Bit-exact cycle simulation matching tb_suite_a (identical to Shot 2 v2 tb_tile16.sv)."""
    T = len(x_mat)
    assert T == 512
    cl_s = 0
    en_s = 0
    x_s = [0, 0, 0, 0]
    w_s = [0, 0, 0, 0]
    sums = [[0] * 4 for _ in range(4)]

    def step(clear_in: int, acc_en_in: int, x_in: list[int], w_in: list[int]) -> None:
        nonlocal cl_s, en_s, x_s, w_s, sums
        next_sums = [[0] * 4 for _ in range(4)]
        for c in range(4):
            for r in range(4):
                term = prod_fn(x_s[c], w_s[r])
                if en_s:
                    raw = term if cl_s else (sums[c][r] + term)
                elif cl_s:
                    raw = 0
                else:
                    raw = sums[c][r]
                next_sums[c][r] = _wrap_signed(raw, 32)
        sums = next_sums
        cl_s = clear_in
        en_s = acc_en_in
        x_s = list(x_in)
        w_s = list(w_in)

    h = 0
    x_in = [0, 0, 0, 0]
    w_in = [0, 0, 0, 0]
    for cyc in range(T):
        clear_in = 1 if (cyc & 31) == 0 else 0
        x_in = [int(x_mat[cyc, c]) for c in range(4)]
        w_in = [int(w_mat[cyc, r]) for r in range(4)]
        step(clear_in, 1, x_in, w_in)
        if (cyc & 31) == 31:
            h = _rol128(h) ^ _fold32(sums)

    # Post-loop: acc_en=0, clear=0, 4 posedges
    for _ in range(4):
        step(0, 0, x_in, w_in)
    h ^= _fold32(sums)
    return f"{h:032x}"


def simulate_suite_b(
    x_mat: np.ndarray,
    w_mat: np.ndarray,
    scale_mat: np.ndarray,
    prod_fn,
    e8m0_mode: bool = False,
) -> str:
    """Bit-exact cycle simulation matching tb_suite_b (g=32 routed rescaler + 10 flush cycles)."""
    T = len(x_mat)
    assert T == 512

    cl_s = 0
    en_s = 0
    gd_s = 0
    gd_d1 = 0
    x_s = [0, 0, 0, 0]
    w_s = [0, 0, 0, 0]
    sc_s = [0, 0, 0, 0]
    sc_lat = [0, 0, 0, 0]

    g_sums = [[0] * 4 for _ in range(4)]  # [c][r], signed 24-bit
    saved = [[0] * 4 for _ in range(4)]   # [c][r], signed 24-bit
    sc_hold = [0, 0, 0, 0]
    drain_active = [0, 0, 0, 0]
    drain_ctx = [0, 0, 0, 0]
    pipe_valid = [0, 0, 0, 0]
    pipe_ctx = [0, 0, 0, 0]
    pipe_term = [0, 0, 0, 0]
    outers = [[0] * 4 for _ in range(4)]  # [c][r], signed 32-bit

    def step(
        clear_in: int,
        acc_en_in: int,
        gd_in: int,
        x_in: list[int],
        w_in: list[int],
        sc_in: list[int],
    ) -> None:
        nonlocal cl_s, en_s, gd_s, gd_d1, x_s, w_s, sc_s, sc_lat
        nonlocal g_sums, saved, sc_hold, drain_active, drain_ctx
        nonlocal pipe_valid, pipe_ctx, pipe_term, outers

        # 1. Inner PEs (signed 24-bit)
        next_g_sums = [[0] * 4 for _ in range(4)]
        for c in range(4):
            for r in range(4):
                term = prod_fn(x_s[c], w_s[r])
                if en_s:
                    raw = term if cl_s else (g_sums[c][r] + term)
                elif cl_s:
                    raw = 0
                else:
                    raw = g_sums[c][r]
                next_g_sums[c][r] = _wrap_signed(raw, 24)

        # 2. Row rescalers (non-blocking snapshot of current state)
        next_saved = [[saved[c][r] for r in range(4)] for c in range(4)]
        next_sc_hold = list(sc_hold)
        next_drain_active = list(drain_active)
        next_drain_ctx = list(drain_ctx)
        next_pipe_valid = list(pipe_valid)
        next_pipe_ctx = list(pipe_ctx)
        next_pipe_term = list(pipe_term)
        next_outers = [[outers[c][r] for r in range(4)] for c in range(4)]

        for r in range(4):
            # Combinational stage 1 using current saved[drain_ctx[r]][r] and sc_hold[r]
            s_mux = saved[drain_ctx[r]][r]
            if e8m0_mode:
                sc_val = sc_hold[r] & 0xFF
                shifted = 0 if (sc_val & 0xF0) != 0 else (s_mux >> (sc_val & 0xF))
                stage1_res = _wrap_signed(shifted, 24)
            else:
                sc_val = sc_hold[r] & 0xFFFF
                prod = s_mux * sc_val
                stage1_res = _wrap_signed(prod >> 12, 29)

            # Capture / drain FSM
            if gd_d1:
                for c in range(4):
                    next_saved[c][r] = g_sums[c][r]
                next_sc_hold[r] = sc_lat[r]
                next_drain_active[r] = 1
                next_drain_ctx[r] = 0
            elif drain_active[r]:
                if drain_ctx[r] == 3:
                    next_drain_active[r] = 0
                else:
                    next_drain_ctx[r] = drain_ctx[r] + 1

            # Stage 1 -> Stage 2 register
            next_pipe_valid[r] = drain_active[r]
            next_pipe_ctx[r] = drain_ctx[r]
            if drain_active[r]:
                next_pipe_term[r] = stage1_res

            # Stage 2 -> Outer accumulator
            if pipe_valid[r]:
                pc = pipe_ctx[r]
                next_outers[pc][r] = _wrap_signed(outers[pc][r] + pipe_term[r], 32)

        # 3. Stage-0 input registers
        next_sc_s = list(sc_in) if gd_in else list(sc_s)
        next_sc_lat = list(sc_s) if gd_s else list(sc_lat)

        g_sums = next_g_sums
        saved = next_saved
        sc_hold = next_sc_hold
        drain_active = next_drain_active
        drain_ctx = next_drain_ctx
        pipe_valid = next_pipe_valid
        pipe_ctx = next_pipe_ctx
        pipe_term = next_pipe_term
        outers = next_outers

        cl_s = clear_in
        en_s = acc_en_in
        gd_d1 = gd_s
        gd_s = gd_in
        x_s = list(x_in)
        w_s = list(w_in)
        sc_s = next_sc_s
        sc_lat = next_sc_lat

    h = 0
    x_in = [0, 0, 0, 0]
    w_in = [0, 0, 0, 0]
    sc_in = [0, 0, 0, 0]
    for cyc in range(T):
        grp = cyc >> 5
        clear_in = 1 if (cyc & 31) == 0 else 0
        gd_in = 1 if (cyc & 31) == 31 else 0
        x_in = [int(x_mat[cyc, c]) for c in range(4)]
        w_in = [int(w_mat[cyc, r]) for r in range(4)]
        sc_in = [int(scale_mat[grp, r]) for r in range(4)]
        step(clear_in, 1, gd_in, x_in, w_in, sc_in)
        # Sample y_fold at cyc % 32 == 10 for cyc >= 32 (after prior group fully drained)
        if cyc >= 32 and (cyc & 31) == 10:
            h = _rol128(h) ^ _fold32(outers)

    # Flush 10 idle cycles so final group (group 15) completes capture + 4-ctx drain + 2-stage pipe
    for _ in range(10):
        step(0, 0, 0, x_in, w_in, sc_in)
    h ^= _fold32(outers)
    return f"{h:032x}"


def main(out_dir: Path) -> None:
    s = write_vectors(out_dir)

    suite_a_cfgs = [
        ("t16_r2_dual_m4", s["x_log8"], s["w_log4_opt"], prod_log4_opt),
        ("t16_r2_log4_opt", s["x_log8"], s["w_log4_opt"], prod_log4_opt),
        ("t16_r2_log4_step4", s["x_log8"], s["w_log4_step4"], prod_log4_step4),
        ("t16_w4int4_booth", s["x_int8"], s["w_int4"], prod_w4int4),
        ("t16_w4int4_nobooth", s["x_int8"], s["w_int4"], prod_w4int4),
        ("t16_w4fp4_a8fp8", s["x_fp8"], s["w_fp4"], prod_w4fp4_a8fp8),
    ]

    suite_b_cfgs = [
        ("t16_r2_dual_m4_g32", s["x_log8"], s["w_log4_opt"], s["scale_g32"], prod_log4_opt, False),
        ("t16_r2_log4_opt_g32", s["x_log8"], s["w_log4_opt"], s["scale_g32"], prod_log4_opt, False),
        ("t16_r2_log4_step4_g32", s["x_log8"], s["w_log4_step4"], s["scale_g32"], prod_log4_step4, False),
        ("t16_w4int4_nobooth_g32", s["x_int8"], s["w_int4"], s["scale_g32"], prod_w4int4, False),
        ("t16_w4fp4_a8fp8_g32", s["x_fp8"], s["w_fp4"], s["scale_g32"], prod_w4fp4_a8fp8, False),
        ("t16_r2_dual_m4_e8m0", s["x_log8"], s["w_log4_opt"], s["scale_e8m0"], prod_log4_opt, True),
        ("t16_w4int4_nobooth_e8m0", s["x_int8"], s["w_int4"], s["scale_e8m0"], prod_w4int4, True),
        ("t16_w4fp4_a8fp8_e8m0", s["x_fp8"], s["w_fp4"], s["scale_e8m0"], prod_w4fp4_a8fp8, True),
    ]

    hashes = {}
    for name, xm, wm, pfn in suite_a_cfgs:
        h = simulate_suite_a(xm, wm, pfn)
        hashes[name] = h
        (out_dir / f"{name}.hash").write_text(f"FINAL_HASH {h}\n")

    for name, xm, wm, sm, pfn, e8m0 in suite_b_cfgs:
        h = simulate_suite_b(xm, wm, sm, pfn, e8m0_mode=e8m0)
        hashes[name] = h
        (out_dir / f"{name}.hash").write_text(f"FINAL_HASH {h}\n")

    # Sanity invariants
    assert hashes["t16_r2_dual_m4"] == hashes["t16_r2_log4_opt"]
    assert hashes["t16_w4int4_booth"] == hashes["t16_w4int4_nobooth"]
    assert hashes["t16_r2_dual_m4_g32"] == hashes["t16_r2_log4_opt_g32"]
    assert len({hashes["t16_r2_log4_opt"], hashes["t16_r2_log4_step4"], hashes["t16_w4int4_nobooth"], hashes["t16_w4fp4_a8fp8"]}) == 4

    (out_dir / "expected_hashes.json").write_text(json.dumps(hashes, indent=2) + "\n")
    print("Generated all 14 golden hashes in", out_dir)
    for k, v in hashes.items():
        print(f"  {k:26s} -> {v}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
