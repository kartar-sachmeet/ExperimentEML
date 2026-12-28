#!/usr/bin/env python3
"""Real Icarus Verilog (`iverilog 13.0`) RTL Fault-Injection SEU Shootout.

Runs 1,000 trials per (density, scope, BER) directly inside the synthesizable Verilog RTL
of all 6 16-lane tiles:
  - tile_r2_log8_z127       (0 $mul, zero=0x7F, Hamming(22,16) scale ECC)
  - tile_r2_log4_z7         (0 $mul, 4b zero=7, Hamming(22,16) scale ECC)
  - tile_int8_sm_ecc        (Sign-Magnitude INT8, Hamming(22,16) scale ECC)
  - tile_fp8_sat_ecc        (FP8-E4M3 saturating no-NaN, Hamming(22,16) scale ECC)
  - tile_r2_log8_z127_noecc (Un-ECC'd FP16 scale negative control)
  - tile_r2_log8_z0_ecc     (Legacy zero=0x00 sparse-weight negative control)

Fault injection directly XORs the real RTL flip-flop registers (`u_*.w_bank0`, `u_*.w_bank1`,
`u_*.scale_ecc_reg`/`scale_reg`, and `u_*.acc_reg`) in `iverilog` using Common Random Numbers.
"""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path
from typing import Any

import numpy as np

from ref_model import (
    ACC_NORM_DIV,
    encode_fp8_sat,
    encode_int8_sm,
    encode_r2_log4_z7,
    encode_r2_log8_z0,
    encode_r2_log8_z127,
    find_iverilog,
    fp16_to_u16,
    u16_to_fp16_float,
)

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build" / "seu"

TILE_ORDER = [
    "tile_r2_log8_z127",
    "tile_r2_log4_z7",
    "tile_int8_sm_ecc",
    "tile_fp8_sat_ecc",
    "tile_r2_log8_z127_noecc",
    "tile_r2_log8_z0_ecc",
]

TILE_TO_FMT = {
    "tile_r2_log8_z127": "r2_log8_z127",
    "tile_r2_log4_z7": "r2_log4_z7",
    "tile_int8_sm_ecc": "int8_sm",
    "tile_fp8_sat_ecc": "fp8_sat",
    "tile_r2_log8_z127_noecc": "r2_log8_z127_noecc",
    "tile_r2_log8_z0_ecc": "r2_log8_z0",
}

BERS = [1e-4, 1e-3, 1e-2]
DENSITIES = ["dense", "sparse_90"]
SCOPES = ["weights_only", "weights_and_scale", "full_state"]


def _pack_hex(vals: list[int], width_bits: int) -> str:
    v = 0
    for i, x in enumerate(vals):
        v |= (int(x) & ((1 << width_bits) - 1)) << (i * width_bits)
    return f"{v:0{(len(vals) * width_bits) // 4}x}"


def _sample_bitmask_int(rng: np.random.Generator, nbits: int, ber: float) -> int:
    if ber <= 0.0:
        return 0
    flips = rng.random(nbits) < ber
    if not np.any(flips):
        return 0
    mask = 0
    for idx in np.flatnonzero(flips):
        mask |= 1 << int(idx)
    return mask


def _compile_seu_sim() -> tuple[str, Path]:
    BUILD.mkdir(parents=True, exist_ok=True)
    iv, vvp = find_iverilog()
    tb_path = BUILD / "tb_seu_shootout.v"
    sim_bin = BUILD / "sim_seu_shootout"

    tb = r"""`timescale 1ns/1ps
module tb_seu_shootout;
    reg clk = 0;
    always #5 clk = ~clk;

    reg         rst, w_we, w_bank_sel, scale_we, mac_bank_sel, clear, acc_en;
    reg [127:0] x_log8_in, x_z0_in, x_int8_in, x_fp8_in;
    reg [127:0] w_z127_in, w_z0_in, w_int8_in, w_fp8_in;
    reg [63:0]  w_log4_in;
    reg [15:0]  scale_in;

    wire signed [31:0] acc_z127, acc_log4, acc_int8, acc_fp8, acc_noecc, acc_z0;
    wire [15:0] sc_z127, sc_log4, sc_int8, sc_fp8, sc_noecc, sc_z0;
    wire se_z127, de_z127, se_log4, de_log4, se_int8, de_int8, se_fp8, de_fp8, se_noecc, de_noecc, se_z0, de_z0;

    tile_r2_log8_z127 u_z127 (
        .clk(clk),.rst(rst),.w_we(w_we),.w_bank_sel(w_bank_sel),.w_in(w_z127_in),
        .scale_we(scale_we),.scale_fp16_in(scale_in),.mac_bank_sel(mac_bank_sel),
        .clear(clear),.acc_en(acc_en),.x_in(x_log8_in),
        .acc_out(acc_z127),.scale_fp16_out(sc_z127),.ecc_single_err(se_z127),.ecc_double_err(de_z127)
    );
    tile_r2_log4_z7 u_log4 (
        .clk(clk),.rst(rst),.w_we(w_we),.w_bank_sel(w_bank_sel),.w_in(w_log4_in),
        .scale_we(scale_we),.scale_fp16_in(scale_in),.mac_bank_sel(mac_bank_sel),
        .clear(clear),.acc_en(acc_en),.x_in(x_log8_in),
        .acc_out(acc_log4),.scale_fp16_out(sc_log4),.ecc_single_err(se_log4),.ecc_double_err(de_log4)
    );
    tile_int8_sm_ecc u_int8 (
        .clk(clk),.rst(rst),.w_we(w_we),.w_bank_sel(w_bank_sel),.w_in(w_int8_in),
        .scale_we(scale_we),.scale_fp16_in(scale_in),.mac_bank_sel(mac_bank_sel),
        .clear(clear),.acc_en(acc_en),.x_in(x_int8_in),
        .acc_out(acc_int8),.scale_fp16_out(sc_int8),.ecc_single_err(se_int8),.ecc_double_err(de_int8)
    );
    tile_fp8_sat_ecc u_fp8 (
        .clk(clk),.rst(rst),.w_we(w_we),.w_bank_sel(w_bank_sel),.w_in(w_fp8_in),
        .scale_we(scale_we),.scale_fp16_in(scale_in),.mac_bank_sel(mac_bank_sel),
        .clear(clear),.acc_en(acc_en),.x_in(x_fp8_in),
        .acc_out(acc_fp8),.scale_fp16_out(sc_fp8),.ecc_single_err(se_fp8),.ecc_double_err(de_fp8)
    );
    tile_r2_log8_z127_noecc u_noecc (
        .clk(clk),.rst(rst),.w_we(w_we),.w_bank_sel(w_bank_sel),.w_in(w_z127_in),
        .scale_we(scale_we),.scale_fp16_in(scale_in),.mac_bank_sel(mac_bank_sel),
        .clear(clear),.acc_en(acc_en),.x_in(x_log8_in),
        .acc_out(acc_noecc),.scale_fp16_out(sc_noecc),.ecc_single_err(se_noecc),.ecc_double_err(de_noecc)
    );
    tile_r2_log8_z0_ecc u_z0 (
        .clk(clk),.rst(rst),.w_we(w_we),.w_bank_sel(w_bank_sel),.w_in(w_z0_in),
        .scale_we(scale_we),.scale_fp16_in(scale_in),.mac_bank_sel(mac_bank_sel),
        .clear(clear),.acc_en(acc_en),.x_in(x_z0_in),
        .acc_out(acc_z0),.scale_fp16_out(sc_z0),.ecc_single_err(se_z0),.ecc_double_err(de_z0)
    );

    reg [4095:0] stim_file;
    integer fd;
    reg [127:0] xl0, xl1, xz0, xz1, xi0, xi1, xf0, xf1;
    reg [127:0] wz0, wz1, w00, w01, wi0, wi1, wf0, wf1;
    reg [63:0]  wl40, wl41;
    reg [15:0]  sc_v;
    reg [127:0] mw0, mw1;
    reg [63:0]  mw40, mw41;
    reg [21:0]  msc_ecc;
    reg [15:0]  msc_raw;
    reg [31:0]  macc;

    initial begin
        if (!$value$plusargs("STIM=%s", stim_file))
            $fatal(1, "Missing +STIM=<path>");

        rst = 1; w_we = 0; w_bank_sel = 0; scale_we = 0; mac_bank_sel = 0; clear = 0; acc_en = 0;
        x_log8_in = 0; x_z0_in = 0; x_int8_in = 0; x_fp8_in = 0;
        w_z127_in = 0; w_z0_in = 0; w_int8_in = 0; w_fp8_in = 0; w_log4_in = 0; scale_in = 0;
        @(posedge clk); #1;
        rst = 0;

        fd = $fopen(stim_file, "r");
        if (fd == 0) $fatal(1, "Cannot open stim file");

        while ($fscanf(fd,
            "%h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h\n",
            xl0, xl1, xz0, xz1, xi0, xi1, xf0, xf1,
            wz0, wz1, w00, w01, wi0, wi1, wf0, wf1,
            wl40, wl41, sc_v,
            mw0, mw1, mw40, mw41, msc_ecc, msc_raw, macc
        ) == 26) begin
            // 1. Load bank 0 + FP16 scale
            @(negedge clk);
            w_we = 1; w_bank_sel = 0;
            w_z127_in = wz0; w_z0_in = w00; w_int8_in = wi0; w_fp8_in = wf0; w_log4_in = wl40;
            scale_we = 1; scale_in = sc_v;
            acc_en = 0; clear = 0;
            @(posedge clk);

            // 2. Load bank 1
            @(negedge clk);
            w_we = 1; w_bank_sel = 1;
            w_z127_in = wz1; w_z0_in = w01; w_int8_in = wi1; w_fp8_in = wf1; w_log4_in = wl41;
            scale_we = 0;
            @(posedge clk);

            // 3. Inject physical SEU flips directly into RTL weight + scale/ECC registers!
            #1;
            u_z127.w_bank0       = u_z127.w_bank0       ^ mw0;
            u_z127.w_bank1       = u_z127.w_bank1       ^ mw1;
            u_z127.scale_ecc_reg = u_z127.scale_ecc_reg ^ msc_ecc;

            u_log4.w_bank0       = u_log4.w_bank0       ^ mw40;
            u_log4.w_bank1       = u_log4.w_bank1       ^ mw41;
            u_log4.scale_ecc_reg = u_log4.scale_ecc_reg ^ msc_ecc;

            u_int8.w_bank0       = u_int8.w_bank0       ^ mw0;
            u_int8.w_bank1       = u_int8.w_bank1       ^ mw1;
            u_int8.scale_ecc_reg = u_int8.scale_ecc_reg ^ msc_ecc;

            u_fp8.w_bank0        = u_fp8.w_bank0        ^ mw0;
            u_fp8.w_bank1        = u_fp8.w_bank1        ^ mw1;
            u_fp8.scale_ecc_reg  = u_fp8.scale_ecc_reg  ^ msc_ecc;

            u_noecc.w_bank0      = u_noecc.w_bank0      ^ mw0;
            u_noecc.w_bank1      = u_noecc.w_bank1      ^ mw1;
            u_noecc.scale_reg    = u_noecc.scale_reg    ^ msc_raw;

            u_z0.w_bank0         = u_z0.w_bank0         ^ mw0;
            u_z0.w_bank1         = u_z0.w_bank1         ^ mw1;
            u_z0.scale_ecc_reg   = u_z0.scale_ecc_reg   ^ msc_ecc;

            // 4. MAC Cycle 0 (bank 0, clear=1)
            @(negedge clk);
            w_we = 0;
            x_log8_in = xl0; x_z0_in = xz0; x_int8_in = xi0; x_fp8_in = xf0;
            mac_bank_sel = 0; clear = 1; acc_en = 1;
            @(posedge clk);

            // 5. MAC Cycle 1 (bank 1, clear=0)
            @(negedge clk);
            x_log8_in = xl1; x_z0_in = xz1; x_int8_in = xi1; x_fp8_in = xf1;
            mac_bank_sel = 1; clear = 0; acc_en = 1;
            @(posedge clk);

            // 6. Pipeline flush -> acc_reg holds final 32-element dot product
            @(negedge clk);
            acc_en = 0; clear = 0;
            @(posedge clk);
            #1;

            // 7. Inject accumulator register SEU (for full_state scope; 0 otherwise)
            if (macc != 32'd0) begin
                u_z127.acc_reg  = u_z127.acc_reg  ^ macc;
                u_log4.acc_reg  = u_log4.acc_reg  ^ macc;
                u_int8.acc_reg  = u_int8.acc_reg  ^ macc;
                u_fp8.acc_reg   = u_fp8.acc_reg   ^ macc;
                u_noecc.acc_reg = u_noecc.acc_reg ^ macc;
                u_z0.acc_reg    = u_z0.acc_reg    ^ macc;
                #1;
            end

            $display("OUT %0d %0d %0d %0d %0d %0d %04x %04x %04x %04x %04x %04x %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                acc_z127, acc_log4, acc_int8, acc_fp8, acc_noecc, acc_z0,
                sc_z127, sc_log4, sc_int8, sc_fp8, sc_noecc, sc_z0,
                se_z127, de_z127, se_log4, de_log4, se_int8, de_int8,
                se_fp8, de_fp8, se_noecc, de_noecc, se_z0, de_z0);
        end
        $fclose(fd);
        $finish;
    end
endmodule
"""
    tb_path.write_text(tb)
    subprocess.run(
        [
            iv,
            "-g2005",
            "-o",
            str(sim_bin),
            str(HERE / "hamming22_16_secded.v"),
            str(HERE / "radhard_tiles.v"),
            str(tb_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return vvp, sim_bin


def _generate_trial_corpus(density: str, num_trials: int, seed: int) -> list[dict[str, Any]]:
    rng = np.random.default_rng(seed)
    corpus: list[dict[str, Any]] = []
    for _ in range(num_trials):
        x = rng.standard_normal(32).astype(np.float32)
        w = rng.standard_normal(32).astype(np.float32)
        if density == "sparse_90":
            # Exactly 90% sparse: 29 of 32 weights exact zero, 3 non-zero
            keep = rng.choice(32, size=3, replace=False)
            mask = np.zeros(32, dtype=bool)
            mask[keep] = True
            w = np.where(mask, w, 0.0).astype(np.float32)
        px = float(np.max(np.abs(x)))
        pw = float(np.max(np.abs(w)))
        sc_u16 = fp16_to_u16(pw)
        pw_fp16 = u16_to_fp16_float(sc_u16)
        corpus.append(
            {
                "x": x,
                "w": w,
                "px": px,
                "pw": pw_fp16,
                "sc_u16": sc_u16,
                "y_fp32": float(np.dot(x, w)),
                "x_log8": encode_r2_log8_z127(x, px),
                "x_z0": encode_r2_log8_z0(x, px),
                "x_int8": encode_int8_sm(x, px),
                "x_fp8": encode_fp8_sat(x, px),
                "w_z127": encode_r2_log8_z127(w, pw_fp16),
                "w_z0": encode_r2_log8_z0(w, pw_fp16),
                "w_int8": encode_int8_sm(w, pw_fp16),
                "w_fp8": encode_fp8_sat(w, pw_fp16),
                "w_log4": encode_r2_log4_z7(w, pw_fp16),
            }
        )
    return corpus


def _run_sim_pass(
    vvp: str,
    sim_bin: Path,
    corpus: list[dict[str, Any]],
    ber: float,
    scope: str,
    seed: int,
    tag: str,
) -> dict[str, dict[str, Any]]:
    rng = np.random.default_rng(seed)
    lines: list[str] = []
    for item in corpus:
        if ber <= 0.0:
            mw0 = mw1 = mw40 = mw41 = msc_ecc = msc_raw = macc = 0
        else:
            # CRN weight masks: 256 bits for 8-bit tiles; first 128 bits for 4-bit Log4_z7
            mw0 = _sample_bitmask_int(rng, 128, ber)
            mw1 = _sample_bitmask_int(rng, 128, ber)
            mw40 = mw0 & ((1 << 64) - 1)
            mw41 = mw1 & ((1 << 64) - 1)
            if scope in ("weights_and_scale", "full_state"):
                msc_ecc = _sample_bitmask_int(rng, 22, ber)
                msc_raw = msc_ecc & 0xFFFF  # CRN first 16 bits for un-ECC'd 16b scale_reg
            else:
                msc_ecc = 0
                msc_raw = 0
            if scope == "full_state":
                macc = _sample_bitmask_int(rng, 32, ber)
            else:
                macc = 0

        lines.append(
            " ".join(
                [
                    _pack_hex(item["x_log8"][:16], 8),
                    _pack_hex(item["x_log8"][16:], 8),
                    _pack_hex(item["x_z0"][:16], 8),
                    _pack_hex(item["x_z0"][16:], 8),
                    _pack_hex(item["x_int8"][:16], 8),
                    _pack_hex(item["x_int8"][16:], 8),
                    _pack_hex(item["x_fp8"][:16], 8),
                    _pack_hex(item["x_fp8"][16:], 8),
                    _pack_hex(item["w_z127"][:16], 8),
                    _pack_hex(item["w_z127"][16:], 8),
                    _pack_hex(item["w_z0"][:16], 8),
                    _pack_hex(item["w_z0"][16:], 8),
                    _pack_hex(item["w_int8"][:16], 8),
                    _pack_hex(item["w_int8"][16:], 8),
                    _pack_hex(item["w_fp8"][:16], 8),
                    _pack_hex(item["w_fp8"][16:], 8),
                    _pack_hex(item["w_log4"][:16], 4),
                    _pack_hex(item["w_log4"][16:], 4),
                    f"{item['sc_u16']:04x}",
                    f"{mw0:032x}",
                    f"{mw1:032x}",
                    f"{mw40:016x}",
                    f"{mw41:016x}",
                    f"{msc_ecc:06x}",
                    f"{msc_raw:04x}",
                    f"{macc:08x}",
                ]
            )
        )

    stim_path = BUILD / f"stim_{tag}.txt"
    stim_path.write_text("\n".join(lines) + "\n")
    res = subprocess.run(
        [vvp, str(sim_bin), f"+STIM={stim_path}"],
        check=True,
        capture_output=True,
        text=True,
    )
    out_lines = [ln.strip()[4:] for ln in res.stdout.splitlines() if ln.strip().startswith("OUT ")]
    assert len(out_lines) == len(corpus), f"Expected {len(corpus)} lines, got {len(out_lines)}"

    per_tile: dict[str, dict[str, list[Any]]] = {
        t: {"y": [], "se": [], "de": [], "sc_u16": []} for t in TILE_ORDER
    }
    for idx, ln in enumerate(out_lines):
        parts = ln.split()
        accs = [int(x) for x in parts[0:6]]
        scs = [int(x, 16) for x in parts[6:12]]
        flags = [int(x) for x in parts[12:24]]
        px = corpus[idx]["px"]
        for ti, tname in enumerate(TILE_ORDER):
            fmt = TILE_TO_FMT[tname]
            sc_f = u16_to_fp16_float(scs[ti])
            y_val = (accs[ti] / ACC_NORM_DIV[fmt]) * sc_f * px
            per_tile[tname]["y"].append(y_val)
            per_tile[tname]["sc_u16"].append(scs[ti])
            per_tile[tname]["se"].append(flags[2 * ti])
            per_tile[tname]["de"].append(flags[2 * ti + 1])
    return per_tile


def _summarize_against_clean(
    faulted: dict[str, dict[str, Any]],
    clean: dict[str, dict[str, Any]],
    y_fp32: np.ndarray,
) -> dict[str, dict[str, float]]:
    rms_fp32 = float(np.sqrt(np.mean(y_fp32 ** 2)))
    out: dict[str, dict[str, float]] = {}
    for tname in TILE_ORDER:
        yc = np.asarray(clean[tname]["y"], dtype=np.float64)
        yf = np.asarray(faulted[tname]["y"], dtype=np.float64)
        se = np.asarray(faulted[tname]["se"], dtype=np.int32)
        de = np.asarray(faulted[tname]["de"], dtype=np.int32)
        rms_c = float(np.sqrt(np.mean(yc ** 2)))
        diff = yf - yc
        nonfinite = ~np.isfinite(diff)
        abs_rel = np.where(nonfinite, np.inf, np.abs(diff) / rms_c)
        crashed = nonfinite | (abs_rel > 5.0)

        # Normalized RMSE across all finite trials (and capped / non-crashed for honest visibility)
        finite_diff = diff[~nonfinite]
        if len(finite_diff) > 0:
            nrmse_all_finite = float(np.sqrt(np.mean(finite_diff ** 2)) / rms_c)
        else:
            nrmse_all_finite = float("inf")

        non_crash_diff = diff[~crashed]
        if len(non_crash_diff) > 0:
            nrmse_noncrash = float(np.sqrt(np.mean(non_crash_diff ** 2)) / rms_c)
        else:
            nrmse_noncrash = float("inf")

        # Also clean quantization NRMSE vs FP32
        clean_quant_nrmse = float(np.sqrt(np.mean((yc - y_fp32) ** 2)) / rms_fp32)

        # Fail-safe ECC gating metric: if double_err==1, hardware zeros output instead of exploding
        yf_gated = np.where(de == 1, 0.0, yf)
        diff_g = yf_gated - yc
        nonfinite_g = ~np.isfinite(diff_g)
        abs_rel_g = np.where(nonfinite_g, np.inf, np.abs(diff_g) / rms_c)
        crashed_g = nonfinite_g | (abs_rel_g > 5.0)
        nrmse_gated_finite = (
            float(np.sqrt(np.mean(diff_g[~nonfinite_g] ** 2)) / rms_c)
            if np.any(~nonfinite_g)
            else float("inf")
        )

        p50 = float(np.percentile(abs_rel, 50))
        p95 = float(np.percentile(abs_rel, 95))
        p99 = float(np.percentile(abs_rel, 99))
        p99_g = float(np.percentile(abs_rel_g, 99))

        def _safe_round(v: float, nd: int = 5) -> float | None:
            return None if not math.isfinite(v) else round(v, nd)

        out[tname] = {
            "clean_quant_nrmse_vs_fp32": round(clean_quant_nrmse, 5),
            "nrmse_all_finite": _safe_round(nrmse_all_finite, 5),
            "nrmse_noncrash": _safe_round(nrmse_noncrash, 5),
            "nrmse_ecc_failsafe": _safe_round(nrmse_gated_finite, 5),
            "median_rel_err": _safe_round(p50, 5),
            "p95_rel_err": _safe_round(p95, 5),
            "p99_rel_err": _safe_round(p99, 5),
            "p99_ecc_failsafe": _safe_round(p99_g, 5),
            "crash_rate_pct": round(100.0 * float(np.mean(crashed)), 3),
            "crash_rate_ecc_failsafe_pct": round(100.0 * float(np.mean(crashed_g)), 3),
            "nonfinite_rate_pct": round(100.0 * float(np.mean(nonfinite)), 3),
            "ecc_sbu_corrected_pct": round(100.0 * float(np.mean(se == 1)), 3),
            "ecc_dbu_detected_pct": round(100.0 * float(np.mean(de == 1)), 3),
        }
    return out


def run_shootout(num_trials: int = 1000, seed: int = 20261228) -> dict[str, Any]:
    vvp, sim_bin = _compile_seu_sim()
    results: dict[str, Any] = {
        "num_trials_per_point": num_trials,
        "seed": seed,
        "bers": BERS,
        "densities": DENSITIES,
        "scopes": SCOPES,
        "runs": {},
    }

    for di, density in enumerate(DENSITIES):
        corpus = _generate_trial_corpus(density, num_trials=num_trials, seed=seed + di * 1000)
        y_fp32 = np.asarray([c["y_fp32"] for c in corpus], dtype=np.float64)
        clean = _run_sim_pass(vvp, sim_bin, corpus, ber=0.0, scope="weights_only", seed=seed, tag=f"{density}_clean")
        results["runs"][density] = {}
        for si, scope in enumerate(SCOPES):
            results["runs"][density][scope] = {}
            for bi, ber in enumerate(BERS):
                bkey = f"{ber:.0e}"
                tag = f"{density}_{scope}_{bkey}"
                print(f"[SEU-RTL] Running {num_trials} trials: {tag} ...", flush=True)
                faulted = _run_sim_pass(
                    vvp,
                    sim_bin,
                    corpus,
                    ber=ber,
                    scope=scope,
                    seed=seed + 100_000 * di + 10_000 * si + 1_000 * bi + 7,
                    tag=tag,
                )
                results["runs"][density][scope][bkey] = _summarize_against_clean(faulted, clean, y_fp32)

    out_path = BUILD / "rtl_seu_shootout_summary.json"
    out_path.write_text(json.dumps(results, indent=2))
    return results


if __name__ == "__main__":
    data = run_shootout(num_trials=1000)
    for density in DENSITIES:
        print(f"\n=== {density.upper()} (1,000 RTL trials) ===")
        for scope in SCOPES:
            print(f"  -- Scope: {scope} @ BER=1e-2 --")
            row = data["runs"][density][scope]["1e-02"]
            for t in TILE_ORDER:
                m = row[t]
                print(
                    f"    {t:26s} nrmse={str(m['nrmse_all_finite']):>9s} "
                    f"med={str(m['median_rel_err']):>8s} p99={str(m['p99_rel_err']):>9s} "
                    f"crash={m['crash_rate_pct']:6.2f}% (failsafe={m['crash_rate_ecc_failsafe_pct']:5.2f}%) "
                    f"sbu={m['ecc_sbu_corrected_pct']:5.2f}% dbu={m['ecc_dbu_detected_pct']:4.2f}%"
                )
