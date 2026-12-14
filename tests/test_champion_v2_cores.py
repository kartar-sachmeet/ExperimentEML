"""Cross-Model Verification Suite for Champion v2 Cores (Stage 4B).

Tests BOTH:
  - GPT's `hardware/eml_fpga/champion_v2_afi/` (ARCH_CHAMPION_V2_BINARY32_URAM)
  - Claude's `hardware/eml_fpga/champion_v2_trapfree45/` (ARCH_CHAMPION_V2_TRAPFREE45)
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GPT_DIR = ROOT / "hardware" / "eml_fpga" / "champion_v2_afi"
CLAUDE_DIR = ROOT / "hardware" / "eml_fpga" / "champion_v2_trapfree45"


def _strip_verilog_comments_and_attrs(src: str) -> str:
    src = re.sub(r"\(\*.*?\*\)", " ", src, flags=re.DOTALL)
    src = re.sub(r"/\*.*?\*/", " ", src, flags=re.DOTALL)
    src = re.sub(r"//[^\n]*", " ", src)
    return src


def test_zero_verilog_multipliers_in_both_cores() -> None:
    files = [
        GPT_DIR / "champion_v2_top.v",
        GPT_DIR / "champion_v2_cell.v",
        CLAUDE_DIR / "trapfree45_top.v",
        CLAUDE_DIR / "trapfree45_cell.v",
    ]
    for path in files:
        assert path.exists(), f"Missing RTL file: {path}"
        cleaned = _strip_verilog_comments_and_attrs(path.read_text(encoding="utf-8"))
        bad = [line for line in cleaned.splitlines() if "*" in line]
        assert bad == [], f"Multiplier operator '*' found in {path.name}: {bad}"


def test_trapfree45_vivado_uram_legality_and_fixes() -> None:
    top_src = (CLAUDE_DIR / "trapfree45_top.v").read_text(encoding="utf-8")
    cell_src = (CLAUDE_DIR / "trapfree45_cell.v").read_text(encoding="utf-8")

    # Fix 1: Must not use Verilog-2001 reserved keyword `cell` as instance name
    assert "eml45_cell cell(" not in top_src
    assert "eml45_cell u_cell(" in top_src

    # Fix 2: 5 explicit independent 4096x27 URAM288 program banks (depth <= 4096, cascade_height=1)
    assert "module progbank45" in top_src
    assert '(* ram_style = "ultra", cascade_height = 1 *) reg [26:0] mem [0:4095];' in top_src
    assert "for (pb = 0; pb < 5; pb = pb + 1)" in top_src

    # URAM288 NO_CHANGE slotbank (45 <= 72 bits, 4032 <= 4096 depth)
    assert '(* ram_style = "ultra" *) reg [44:0] mem [0:4031];' in top_src
    assert "if (we) mem[addr] <= wd;" in top_src and "else    qa <= mem[addr];" in top_src

    # Odd read-to-writeback distance D < NCTX
    assert "localparam NCTX = 24;" in top_src
    assert "localparam D = 23;" in top_src

    # Fix 3: Balanced 7-stage binary-search CLZ in msb90 (replaces 90-step linear chain)
    assert "msb90[6] = |u[127:64];" in cell_src


def test_trapfree45_synthesis_zero_dsp_zero_mult_and_uram() -> None:
    xcup_path = CLAUDE_DIR / "synth_xcup_n4.json"
    ecp5_path = CLAUDE_DIR / "synth_ecp5_n1.json"
    assert xcup_path.exists(), f"Missing {xcup_path}"
    assert ecp5_path.exists(), f"Missing {ecp5_path}"

    xcup_cells = json.loads(xcup_path.read_text(encoding="utf-8"))["design"]["num_cells_by_type"]
    ecp5_cells = json.loads(ecp5_path.read_text(encoding="utf-8"))["design"]["num_cells_by_type"]

    assert {k: v for k, v in xcup_cells.items() if "DSP" in k.upper()} == {}
    assert {k: v for k, v in ecp5_cells.items() if "MULT" in k.upper()} == {}
    # N_LANES=4: 5 progbank45 URAM288 + 4*2 slotbank45 URAM288 = 13 URAM288
    assert xcup_cells.get("URAM288", 0) == 13, f"Expected 13 URAM288, got {xcup_cells.get('URAM288', 0)}"


def test_trapfree45_cxxrtl_and_adversarial_stress() -> None:
    rep = json.loads((CLAUDE_DIR / "cxxrtl_report.json").read_text(encoding="utf-8"))
    assert rep["all_pass"] is True
    for prog_name in ("jepa_dim4", "transformer_s3", "rtx_spheres5"):
        p = rep["programs"][prog_name]
        assert p["pass"] is True
        assert p["gate0_trap_count"] == 0
        assert p["bit_mismatches_vs_model45"] == 0
        assert p["flag_mismatches_vs_model45"] == 0
        assert p["max_abs_err_vs_fp64"] < 1e-9

    adv = json.loads((CLAUDE_DIR / "adversarial_stress45_report.json").read_text(encoding="utf-8"))
    assert adv["all_pass"] is True
    assert adv["cancellation_gate8390_class"]["gate0_traps"] == 0
    assert adv["cancellation_gate8390_class"]["strictly_positive_count"] == 48
    assert adv["cancellation_gate8390_class"]["max_condition_number_kappa"] >= 7.0e9
    assert adv["negative_and_zero_b_recall"]["recall_fraction"] == 1.0
    assert adv["dynamic_range_extremes"]["pass"] is True
    assert adv["dynamic_range_extremes"]["max_rel_err_normal_cases"] < 1e-10


def test_gpt_champion_v2_afi_invariants_and_artifacts() -> None:
    top_src = (GPT_DIR / "champion_v2_top.v").read_text(encoding="utf-8")
    assert "localparam NCTX=24, DISTANCE=17;" in top_src
    assert "champion_v2_rom_pair" in top_src
    assert "commit_valid" in top_src and "commit_pc" in top_src and "commit_ctx" in top_src

    for n, expected_uram in [(2, 9), (4, 13), (16, 37)]:
        cells = json.loads((GPT_DIR / f"x{n}.json").read_text(encoding="utf-8"))["design"]["num_cells_by_type"]
        assert {k: v for k, v in cells.items() if "DSP" in k.upper()} == {}
        assert cells.get("URAM288", 0) == expected_uram

    ecp5_cells = json.loads((GPT_DIR / "ecp5_stat_n2.json").read_text(encoding="utf-8"))["design"]["num_cells_by_type"]
    assert {k: v for k, v in ecp5_cells.items() if "MULT" in k.upper()} == {}

    gpt_rep = json.loads((ROOT / "hardware" / "eml_fpga" / "debate" / "round4a_gpt_champion_v2.json").read_text(encoding="utf-8"))
    runs = gpt_rep["verification"]["runs"]
    jepa_canon = [r for r in runs if r["fixture"] == "jepa_dim4" and r["suite"] == "canonical" and r["rotation"] == 0][0]
    xfrm_canon = [r for r in runs if r["fixture"] == "transformer_s3" and r["suite"] == "canonical" and r["rotation"] == 0][0]
    assert jepa_canon["gate0_events"] == 0 and jepa_canon["max_abs_err_vs_fp64"] <= 3e-6
    assert xfrm_canon["gate0_events"] == 0 and xfrm_canon["max_abs_err_vs_fp64"] <= 3e-6
