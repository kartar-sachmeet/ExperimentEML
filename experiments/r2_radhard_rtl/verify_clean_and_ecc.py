#!/usr/bin/env python3
"""Verify 100% bit-exact clean arithmetic parity across all 6 RTL tiles AND exhaustive
Hamming(22,16) SEC-DED single-bit correction (22/22) + double-bit detection (231/231)
in real Icarus Verilog 13.0 (`iverilog`/`vvp`).
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import numpy as np

from ref_model import (
    find_iverilog,
    hamming22_16_decode,
    hamming22_16_encode,
    tile_dot_ref,
)

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"


def _pack_bytes_hex(vals: list[int], width_bits: int) -> str:
    v = 0
    for i, x in enumerate(vals):
        v |= (int(x) & ((1 << width_bits) - 1)) << (i * width_bits)
    hex_chars = (len(vals) * width_bits) // 4
    return f"{v:0{hex_chars}x}"


def run_ecc_exhaustive_iverilog() -> dict[str, Any]:
    """Verify in iverilog that hamming22_16_enc/dec corrects 22/22 SBU and detects 231/231 DBU."""
    BUILD.mkdir(parents=True, exist_ok=True)
    iv, vvp = find_iverilog()
    tb_path = BUILD / "tb_ecc_exhaustive.v"
    sim_bin = BUILD / "sim_ecc_exhaustive"

    tb = r"""`timescale 1ns/1ps
module tb_ecc_exhaustive;
    reg  [15:0] d_in;
    wire [21:0] cw_clean;
    reg  [21:0] flip_mask;
    wire [21:0] cw_corrupt = cw_clean ^ flip_mask;
    wire [15:0] d_out;
    wire        s_err, d_err;

    hamming22_16_enc u_enc (.d(d_in), .cw(cw_clean));
    hamming22_16_dec u_dec (.cw(cw_corrupt), .data_out(d_out), .single_err(s_err), .double_err(d_err));

    integer p, i, j;
    integer sbu_pass, sbu_total, dbu_pass, dbu_total, clean_pass, clean_total;
    reg [15:0] patterns [0:7];

    initial begin
        patterns[0] = 16'h0000;
        patterns[1] = 16'hFFFF;
        patterns[2] = 16'h3C00; // FP16 +1.0
        patterns[3] = 16'h7BFF; // FP16 max normal 65504
        patterns[4] = 16'h0400; // FP16 min normal
        patterns[5] = 16'hA55A;
        patterns[6] = 16'h5AA5;
        patterns[7] = 16'h3555; // ~0.333

        clean_pass = 0; clean_total = 0;
        sbu_pass = 0; sbu_total = 0;
        dbu_pass = 0; dbu_total = 0;

        for (p = 0; p < 8; p = p + 1) begin
            d_in = patterns[p];
            // 0-bit flip
            flip_mask = 22'd0; #1;
            clean_total = clean_total + 1;
            if (d_out === d_in && s_err === 1'b0 && d_err === 1'b0)
                clean_pass = clean_pass + 1;

            // All 22 single-bit flips
            for (i = 0; i < 22; i = i + 1) begin
                flip_mask = (22'd1 << i); #1;
                sbu_total = sbu_total + 1;
                if (d_out === d_in && s_err === 1'b1 && d_err === 1'b0)
                    sbu_pass = sbu_pass + 1;
            end

            // All 231 double-bit flips
            for (i = 0; i < 22; i = i + 1) begin
                for (j = i + 1; j < 22; j = j + 1) begin
                    flip_mask = (22'd1 << i) | (22'd1 << j); #1;
                    dbu_total = dbu_total + 1;
                    if (s_err === 1'b0 && d_err === 1'b1 && d_out === 16'd0) // flagged AND fail-safe zero
                        dbu_pass = dbu_pass + 1;
                end
            end
        end

        $display("ECC_RESULT clean=%0d/%0d sbu=%0d/%0d dbu=%0d/%0d",
                 clean_pass, clean_total, sbu_pass, sbu_total, dbu_pass, dbu_total);
        if (clean_pass != clean_total || sbu_pass != sbu_total || dbu_pass != dbu_total)
            $fatal(1, "Hamming(22,16) SEC-DED verification FAILED");
        $finish;
    end
endmodule
"""
    tb_path.write_text(tb)
    subprocess.run(
        [iv, "-g2005", "-o", str(sim_bin), str(HERE / "hamming22_16_secded.v"), str(tb_path)],
        check=True,
        capture_output=True,
        text=True,
    )
    res = subprocess.run([vvp, str(sim_bin)], check=True, capture_output=True, text=True)

    # Cross-check Python reference against all 22 SBU and 231 DBU on 0x3C00
    cw = hamming22_16_encode(0x3C00)
    for i in range(22):
        out, se, de = hamming22_16_decode(cw ^ (1 << i))
        assert out == 0x3C00 and se == 1 and de == 0
    for i in range(22):
        for j in range(i + 1, 22):
            _, se, de = hamming22_16_decode(cw ^ (1 << i) ^ (1 << j))
            assert se == 0 and de == 1

    return {
        "patterns_tested": 8,
        "clean_pass": "8/8",
        "single_bit_corrected": "176/176 (22/22 per pattern)",
        "double_bit_detected": "1848/1848 (231/231 per pattern)",
        "iverilog_output": res.stdout.strip(),
        "passed": True,
    }


def run_reset_and_triple_iverilog(rtl_dir: Path = HERE) -> dict[str, Any]:
    """(a) MACs issued after reset with no weights loaded must give 0 on every tile (banks reset to the
    format's zero code). (b) Classify all 1,540 triple upsets: uncorrectable ones must not be reported as
    single_err, and the rest are counted as silent miscorrections (inherent to SEC-DED)."""
    BUILD.mkdir(parents=True, exist_ok=True)
    iv, vvp = find_iverilog()
    tiles = ["tile_r2_log8_z127", "tile_r2_log4_z7", "tile_int8_sm_ecc", "tile_fp8_sat_ecc",
             "tile_r2_log8_z127_noecc", "tile_r2_log8_z0_ecc"]
    inst = "\n".join(
        f"  wire signed [31:0] a{i}; {t} t{i}(.clk(clk),.rst(rst),.w_we(1'b0),.w_bank_sel(1'b0),.w_in(0),.scale_we(1'b0),"
        f".scale_fp16_in(16'd0),.mac_bank_sel(1'b0),.clear(1'b0),.acc_en(en),.x_in(x[{i}]),.acc_out(a{i}));"
        for i, t in enumerate(tiles))
    # Full-scale activation per format: Log8 z127 0x00, INT8 0x7F, FP8 0x7E, Log8 z0 0x01.
    full = ["00", "00", "7F", "7E", "00", "01"]
    init = " ".join(f"x[{i}]={{16{{8'h{v}}}}};" for i, v in enumerate(full))
    tb = f"""`timescale 1ns/1ps
module tb_rt; reg clk=0,rst=1,en=0; reg [127:0] x [0:5]; integer i,j,k,flagged=0,miscorr=0,bad=0;
{inst}
  wire [21:0] cw; reg [21:0] m=0; wire [15:0] q; wire se,de;
  hamming22_16_enc e(.d(16'h3C00),.cw(cw)); hamming22_16_dec d(.cw(cw^m),.data_out(q),.single_err(se),.double_err(de));
  always #5 clk=~clk;
  initial begin {init}
    repeat(2) @(negedge clk); rst=0; en=1; repeat(4) @(negedge clk);
    $display("RST %0d %0d %0d %0d %0d %0d",a0,a1,a2,a3,a4,a5);
    for(i=0;i<22;i=i+1) for(j=i+1;j<22;j=j+1) for(k=j+1;k<22;k=k+1) begin
      m=(22'd1<<i)|(22'd1<<j)|(22'd1<<k); #0.001;
      if(de) begin flagged=flagged+1; if(se||q!==0) bad=bad+1; end else miscorr=miscorr+1;
    end
    $display("TRI %0d %0d %0d",flagged,miscorr,bad); $finish; end
endmodule"""
    tb_path, sim_bin = BUILD / "tb_reset_triple.v", BUILD / "sim_reset_triple"
    tb_path.write_text(tb)
    subprocess.run([iv, "-g2005", "-o", str(sim_bin), str(rtl_dir / "hamming22_16_secded.v"),
                    str(rtl_dir / "radhard_tiles.v"), str(tb_path)], check=True, capture_output=True, text=True)
    out = subprocess.run([vvp, str(sim_bin)], check=True, capture_output=True, text=True).stdout.split("\n")
    rst = [int(v) for v in next(x for x in out if x.startswith("RST")).split()[1:]]
    flagged, miscorr, bad = (int(v) for v in next(x for x in out if x.startswith("TRI")).split()[1:])
    return {"unloaded_mac_acc": dict(zip(tiles, rst)), "triple_total": flagged + miscorr,
            "triple_flagged_uncorrectable": flagged, "triple_silently_miscorrected": miscorr,
            "triple_flag_errors": bad, "passed": not any(rst) and bad == 0 and flagged > 0}


def run_clean_parity_iverilog(num_trials: int = 256, seed: int = 20261228) -> dict[str, Any]:
    """Verify 100% bit-exact arithmetic parity in iverilog vs Python ref for all 6 tiles."""
    BUILD.mkdir(parents=True, exist_ok=True)
    iv, vvp = find_iverilog()
    rng = np.random.default_rng(seed)

    # Generate test cases including edge cases (zeros, 0x7F/0xFF, 4'b0111/4'b1111, max/min)
    vec_lines: list[str] = []
    expected: list[dict[str, int]] = []

    for t in range(num_trials):
        if t == 0:
            x32 = [0x7F] * 32
            w8_32 = [0x7F] * 32
            w4_32 = [0x7] * 32
            sc = 0x3C00
        elif t == 1:
            x32 = [0x00] * 32
            w8_32 = [0x00] * 32
            w4_32 = [0x0] * 32
            sc = 0x7BFF
        elif t == 2:
            x32 = [0xFF] * 32
            w8_32 = [0x7F] * 32
            w4_32 = [0xF] * 32
            sc = 0x0400
        elif t == 3:
            x32 = [0x80] * 32
            w8_32 = [0x00] * 32
            w4_32 = [0x8] * 32
            sc = 0x3555
        else:
            x32 = rng.integers(0, 256, size=32).tolist()
            w8_32 = rng.integers(0, 256, size=32).tolist()
            w4_32 = rng.integers(0, 16, size=32).tolist()
            sc = int(rng.integers(0, 65536))

        vec_lines.append(
            f"{_pack_bytes_hex(x32[:16], 8)} {_pack_bytes_hex(x32[16:], 8)} "
            f"{_pack_bytes_hex(w8_32[:16], 8)} {_pack_bytes_hex(w8_32[16:], 8)} "
            f"{_pack_bytes_hex(w4_32[:16], 4)} {_pack_bytes_hex(w4_32[16:], 4)} "
            f"{sc:04x}"
        )
        expected.append(
            {
                "r2_log8_z127": tile_dot_ref("r2_log8_z127", x32, w8_32),
                "r2_log4_z7": tile_dot_ref("r2_log4_z7", x32, w4_32),
                "int8_sm": tile_dot_ref("int8_sm", x32, w8_32),
                "fp8_sat": tile_dot_ref("fp8_sat", x32, w8_32),
                "r2_log8_z127_noecc": tile_dot_ref("r2_log8_z127_noecc", x32, w8_32),
                "r2_log8_z0": tile_dot_ref("r2_log8_z0", x32, w8_32),
                "scale": sc,
            }
        )

    stim_path = BUILD / "clean_parity_stim.txt"
    stim_path.write_text("\n".join(vec_lines) + "\n")

    tb_path = BUILD / "tb_clean_parity.v"
    sim_bin = BUILD / "sim_clean_parity"
    tb = f"""`timescale 1ns/1ps
module tb_clean_parity;
    reg clk = 0;
    always #5 clk = ~clk;

    reg         rst, w_we, w_bank_sel, scale_we, mac_bank_sel, clear, acc_en;
    reg [127:0] x_in, w8_in;
    reg [63:0]  w4_in;
    reg [15:0]  scale_in;

    wire signed [31:0] acc_z127, acc_log4, acc_int8, acc_fp8, acc_noecc, acc_z0;
    wire [15:0] sc_z127, sc_log4, sc_int8, sc_fp8, sc_noecc, sc_z0;
    wire se_z127, de_z127, se_log4, de_log4, se_int8, de_int8, se_fp8, de_fp8, se_noecc, de_noecc, se_z0, de_z0;

    tile_r2_log8_z127 u_z127 (
        .clk(clk),.rst(rst),.w_we(w_we),.w_bank_sel(w_bank_sel),.w_in(w8_in),
        .scale_we(scale_we),.scale_fp16_in(scale_in),.mac_bank_sel(mac_bank_sel),
        .clear(clear),.acc_en(acc_en),.x_in(x_in),
        .acc_out(acc_z127),.scale_fp16_out(sc_z127),.ecc_single_err(se_z127),.ecc_double_err(de_z127)
    );
    tile_r2_log4_z7 u_log4 (
        .clk(clk),.rst(rst),.w_we(w_we),.w_bank_sel(w_bank_sel),.w_in(w4_in),
        .scale_we(scale_we),.scale_fp16_in(scale_in),.mac_bank_sel(mac_bank_sel),
        .clear(clear),.acc_en(acc_en),.x_in(x_in),
        .acc_out(acc_log4),.scale_fp16_out(sc_log4),.ecc_single_err(se_log4),.ecc_double_err(de_log4)
    );
    tile_int8_sm_ecc u_int8 (
        .clk(clk),.rst(rst),.w_we(w_we),.w_bank_sel(w_bank_sel),.w_in(w8_in),
        .scale_we(scale_we),.scale_fp16_in(scale_in),.mac_bank_sel(mac_bank_sel),
        .clear(clear),.acc_en(acc_en),.x_in(x_in),
        .acc_out(acc_int8),.scale_fp16_out(sc_int8),.ecc_single_err(se_int8),.ecc_double_err(de_int8)
    );
    tile_fp8_sat_ecc u_fp8 (
        .clk(clk),.rst(rst),.w_we(w_we),.w_bank_sel(w_bank_sel),.w_in(w8_in),
        .scale_we(scale_we),.scale_fp16_in(scale_in),.mac_bank_sel(mac_bank_sel),
        .clear(clear),.acc_en(acc_en),.x_in(x_in),
        .acc_out(acc_fp8),.scale_fp16_out(sc_fp8),.ecc_single_err(se_fp8),.ecc_double_err(de_fp8)
    );
    tile_r2_log8_z127_noecc u_noecc (
        .clk(clk),.rst(rst),.w_we(w_we),.w_bank_sel(w_bank_sel),.w_in(w8_in),
        .scale_we(scale_we),.scale_fp16_in(scale_in),.mac_bank_sel(mac_bank_sel),
        .clear(clear),.acc_en(acc_en),.x_in(x_in),
        .acc_out(acc_noecc),.scale_fp16_out(sc_noecc),.ecc_single_err(se_noecc),.ecc_double_err(de_noecc)
    );
    tile_r2_log8_z0_ecc u_z0 (
        .clk(clk),.rst(rst),.w_we(w_we),.w_bank_sel(w_bank_sel),.w_in(w8_in),
        .scale_we(scale_we),.scale_fp16_in(scale_in),.mac_bank_sel(mac_bank_sel),
        .clear(clear),.acc_en(acc_en),.x_in(x_in),
        .acc_out(acc_z0),.scale_fp16_out(sc_z0),.ecc_single_err(se_z0),.ecc_double_err(de_z0)
    );

    integer fd, rc;
    reg [127:0] x0, x1, w8_0, w8_1;
    reg [63:0]  w4_0, w4_1;
    reg [15:0]  sc_v;

    initial begin
        rst = 1; w_we = 0; w_bank_sel = 0; scale_we = 0; mac_bank_sel = 0; clear = 0; acc_en = 0;
        x_in = 0; w8_in = 0; w4_in = 0; scale_in = 0;
        @(posedge clk); #1;
        rst = 0;

        fd = $fopen("{stim_path}", "r");
        if (fd == 0) $fatal(1, "Cannot open stimulus file");
        while ($fscanf(fd, "%h %h %h %h %h %h %h\\n", x0, x1, w8_0, w8_1, w4_0, w4_1, sc_v) == 7) begin
            // Load bank 0 + scale
            @(negedge clk);
            w_we = 1; w_bank_sel = 0; w8_in = w8_0; w4_in = w4_0;
            scale_we = 1; scale_in = sc_v;
            acc_en = 0; clear = 0;
            @(posedge clk);

            // Load bank 1
            @(negedge clk);
            w_we = 1; w_bank_sel = 1; w8_in = w8_1; w4_in = w4_1;
            scale_we = 0;
            @(posedge clk);

            // Cycle 0 MAC (bank 0, clear=1)
            @(negedge clk);
            w_we = 0;
            x_in = x0; mac_bank_sel = 0; clear = 1; acc_en = 1;
            @(posedge clk);

            // Cycle 1 MAC (bank 1, clear=0)
            @(negedge clk);
            x_in = x1; mac_bank_sel = 1; clear = 0; acc_en = 1;
            @(posedge clk);

            // Pipeline flush (stage-0 -> acc_reg)
            @(negedge clk);
            acc_en = 0; clear = 0;
            @(posedge clk); #1;

            $display("RES %0d %0d %0d %0d %0d %0d %04x %04x %04x %04x %04x %04x %0d%0d%0d%0d%0d%0d",
                acc_z127, acc_log4, acc_int8, acc_fp8, acc_noecc, acc_z0,
                sc_z127, sc_log4, sc_int8, sc_fp8, sc_noecc, sc_z0,
                se_z127|de_z127, se_log4|de_log4, se_int8|de_int8, se_fp8|de_fp8, se_noecc|de_noecc, se_z0|de_z0);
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
    res = subprocess.run([vvp, str(sim_bin)], check=True, capture_output=True, text=True)
    lines = [ln.strip()[4:] for ln in res.stdout.splitlines() if ln.strip().startswith("RES ")]
    assert len(lines) == num_trials, f"Expected {num_trials} outputs, got {len(lines)}"

    names = ["r2_log8_z127", "r2_log4_z7", "int8_sm", "fp8_sat", "r2_log8_z127_noecc", "r2_log8_z0"]
    mismatches = {n: 0 for n in names}
    scale_mismatches = 0
    ecc_spurious = 0

    for t, ln in enumerate(lines):
        parts = ln.split()
        accs = [int(x) for x in parts[:6]]
        scs = [int(x, 16) for x in parts[6:12]]
        flags = parts[12]
        exp = expected[t]
        for idx, n in enumerate(names):
            if accs[idx] != exp[n]:
                mismatches[n] += 1
        if any(s != exp["scale"] for s in scs):
            scale_mismatches += 1
        if flags != "000000":
            ecc_spurious += 1

    all_ok = all(v == 0 for v in mismatches.values()) and scale_mismatches == 0 and ecc_spurious == 0
    if not all_ok:
        raise AssertionError(
            f"Clean parity FAILED: mismatches={mismatches}, scale_mismatches={scale_mismatches}, ecc_spurious={ecc_spurious}"
        )

    return {
        "num_trials": num_trials,
        "tiles_verified": names,
        "mismatches": mismatches,
        "scale_mismatches": scale_mismatches,
        "ecc_spurious_flags": ecc_spurious,
        "passed": True,
    }


def main() -> None:
    ecc_res = run_ecc_exhaustive_iverilog()
    parity_res = run_clean_parity_iverilog(num_trials=256)
    summary = {"ecc_verification": ecc_res, "clean_parity": parity_res}
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
