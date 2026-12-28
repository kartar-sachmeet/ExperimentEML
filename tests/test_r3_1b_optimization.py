"""Regression tests for Milestone R3-1b: fair 4-way 8x1 post-route ledger,
zero-multiplier RTL + Mode 2 unsigned-u guard, and exhaustive 256-angle check."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import pytest

from experiments.r3_complex_log8 import r3_1b_killtest

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "docs/research/R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.json"
MD_PATH = ROOT / "docs/research/R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.md"
RTL_PATH = ROOT / "hardware/r3_complex_pe/r3_1b_rows.sv"


def test_r3_1b_ledger_integrity():
    data = json.loads(JSON_PATH.read_text())
    assert data["milestone"] == "R3-1b"
    assert data["spend_usd"] == 0.0
    pnr = data["post_route_nangate45_200mhz"]
    assert pnr["all_drc_zero"] is True
    assert pnr["all_gl_exact"] is True
    assert pnr["all_unannotated_pins_zero"] is True
    designs = pnr["designs"]
    for key in (
        "row8_r3_q10_20b",
        "row8_r3_q10_24b",
        "row8_r3_q14_32b",
        "row8_int8_booth",
        "row8_fp8_q10",
        "row8_fp8_q14",
        "row8_bf16_q14",
        "flat_to_sheet_reenc",
    ):
        assert key in designs
        assert designs[key]["area_um2"] > 0
        assert designs[key]["fmax_mhz"] > 290.0
    for zkey in ("row8_r3_q10_20b", "row8_r3_q10_24b", "row8_r3_q14_32b", "flat_to_sheet_reenc"):
        assert designs[zkey]["mul_cells"] == 0
    # Verify exact area/energy ratios
    assert abs(designs["row8_int8_booth"]["area_um2"] / designs["row8_r3_q10_24b"]["area_um2"] - 1.353) < 0.01
    assert abs(designs["row8_bf16_q14"]["area_um2"] / designs["row8_r3_q14_32b"]["area_um2"] - 1.778) < 0.01
    # Ensure report cites Erratum E-008 and all verdicts
    md = MD_PATH.read_text()
    assert "E-008" in md and "flat_to_sheet_reenc" in md and "row8_fp8_q10" in md


def test_r3_1b_exhaustive_256_angles():
    res = r3_1b_killtest.test_3_exhaustive_256_angles()
    assert res["Q10"]["total_pairs_checked"] == 65536
    assert res["Q14"]["total_pairs_checked"] == 65536
    assert res["Q10"]["rms_err"] < 0.001
    assert res["Q14"]["rms_err"] < 0.001


@pytest.mark.skipif(not shutil.which("iverilog") or not shutil.which("vvp"), reason="needs iverilog/vvp")
def test_mode2_row_unit_div_zero_and_unsigned_u(tmp_path):
    tb = tmp_path / "tb_m2.sv"
    tb.write_text("""
module tb_m2;
    reg clk = 0, rst = 1, en = 0;
    reg [1:0] op_sel = 0;
    reg [15:0] a = 0;
    reg [7:0] dtheta = 0;
    wire [15:0] sheet_out;
    wire div_zero_flag;
    mode2_row_unit dut(.*);
    always #5 clk = ~clk;
    initial begin
        @(negedge clk); rst = 0; en = 1;
        // inv(u=0) must flag div_zero and emit 0
        op_sel = 2'd1; a = 16'h0000; @(posedge clk); #1;
        if (!div_zero_flag || sheet_out !== 16'h0000) $fatal(1, "div0 fail");
        // inv(u=1, th=0) must keep unsigned u=1 (NOT 0xFF!) and div_zero=0
        op_sel = 2'd1; a = 16'h0100; @(posedge clk); #1;
        if (div_zero_flag || sheet_out !== 16'h0100) $fatal(1, "inv u=1 fail");
        // Polar RoPE: u=5, th=200 + 80 -> u=5, th=24
        op_sel = 2'd0; a = 16'h05C8; dtheta = 8'd80; @(posedge clk); #1;
        if (div_zero_flag || sheet_out !== 16'h0518) $fatal(1, "rope fail");
        // sqrt(u=17 => k=16, th=64) -> k/2=8 => u=9, th=32
        op_sel = 2'd2; a = 16'h1140; @(posedge clk); #1;
        if (div_zero_flag || sheet_out !== 16'h0920) $fatal(1, "sqrt fail");
        $display("MODE2_ROW_UNIT_PASS");
        $finish;
    end
endmodule
""")
    exe = tmp_path / "sim"
    subprocess.run(["iverilog", "-g2012", "-s", "tb_m2", "-o", str(exe), str(RTL_PATH), str(tb)], check=True)
    out = subprocess.check_output(["vvp", "-n", str(exe)], text=True)
    assert "MODE2_ROW_UNIT_PASS" in out
