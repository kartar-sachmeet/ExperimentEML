"""Track B2-B Verification Suite: 3-SLR VU47P HBM2 Broadcast Ring +
Reverse Gradient All-Reduce + Shift-AdamW + Layer-Boundary Checkpoint Streamer.
"""

from __future__ import annotations

import json
import re
import pytest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
B2_DIR = ROOT / "hardware" / "eml_training" / "b2_neon_hbm_ring"
THESIS_PATH = ROOT / "hardware" / "eml_training" / "debate" / "r1_b2_neon_thesis.json"


def _strip_verilog_comments_and_attrs(src: str) -> str:
    src = re.sub(r"\(\*.*?\*\)", " ", src, flags=re.DOTALL)
    src = re.sub(r"/\*.*?\*/", " ", src, flags=re.DOTALL)
    src = re.sub(r"//[^\n]*", " ", src)
    return src


def test_b2_rtl_zero_multipliers_and_laguna_uram_structure() -> None:
    dma_src = (B2_DIR / "eml_hbm2_axi_dma.v").read_text(encoding="utf-8")
    top_src = (B2_DIR / "eml_hbm2_slr_ring_top.v").read_text(encoding="utf-8")

    for name, raw in [("eml_hbm2_axi_dma.v", dma_src), ("eml_hbm2_slr_ring_top.v", top_src)]:
        cleaned = _strip_verilog_comments_and_attrs(raw)
        non_static = [line for line in cleaned.splitlines() if "*" in line and "+:" not in line]
        assert non_static == [], f"Multiplier operator '*' found in {name}: {non_static}"

    # 4 KB AXI4 boundary splitter
    assert "rd_to_4kb" in dma_src and "wr_to_4kb" in dma_src
    # NO_CHANGE URAM288 (width 64 <= 72, depth 4096 <= 4096)
    assert '(* ram_style = "ultra", cascade_height = 1 *) reg [63:0] mem [0:4095];' in top_src
    # 2-stage registered Laguna SLL slices at both SLR0<->SLR1 and SLR1<->SLR2
    assert "up01_s1_bd" in top_src and "up01_s2_bd" in top_src
    assert "up12_s1_bd" in top_src and "up12_s2_bd" in top_src
    assert "dn21_s1_rd" in top_src and "dn21_s2_rd" in top_src
    assert "dn10_s1_rd" in top_src and "dn10_s2_rd" in top_src


def test_b2_xcup_synthesis_zero_dsp48e2_uram_and_sll_budget() -> None:
    stat = json.loads((B2_DIR / "hbm_ring_xcup_stat.json").read_text(encoding="utf-8"))
    cells = stat["design"]["num_cells_by_type"]
    assert {k: v for k, v in cells.items() if "DSP" in k.upper()} == {}
    assert cells.get("URAM288", 0) == 52, f"Expected 52 URAM288, got {cells.get('URAM288', 0)}"

    roof = json.loads((B2_DIR / "roofline_b2_report.json").read_text(encoding="utf-8"))
    sll = roof["vu47p_silicon_constraints"]
    assert sll["total_sll_wires_per_boundary"] == 647
    assert sll["sll_utilization_pct"] < 5.0


def test_b2_cxxrtl_3slr_hbm2_ring_bit_exact_and_latency_hiding() -> None:
    rep = json.loads((B2_DIR / "cxxrtl_hbm_ring_report.json").read_text(encoding="utf-8"))
    assert rep["all_pass"] is True
    assert rep["finished"] is True
    assert rep["n_slr"] == 3
    assert rep["hbm_read_latency_cycles"] == 80
    assert rep["num_tiles"] >= 8
    assert rep["bcast_3slr_bit_exact"] is True
    assert rep["chkpt_roundtrip_bit_exact"] is True
    assert rep["adamw_word_mismatches"] == 0
    assert rep["adamw_words_verified"] == rep["num_tiles"] * rep["tile_beats"] * 8 * 3
    assert rep["axi4_4kb_boundary_violations"] == 0
    assert rep["axi4_protocol_violations"] == 0
    assert rep["steady_state_compute_utilization"] == pytest.approx(rep["steady_state_compute_cycles"]/rep["steady_state_cycles"])
    assert rep["ring_index_data_timing_errors"] == 0


def test_archived_round_one_thesis_json() -> None:
    assert THESIS_PATH.exists(), f"Missing {THESIS_PATH}"
    raw = THESIS_PATH.read_text(encoding="utf-8")
    assert "\u2014" not in raw
    thesis = json.loads(raw)
    assert thesis["agent_id"] == "neon-1"
    assert thesis["xcup_synthesis"]["dsp48e2"] == 0
    assert thesis["xcup_synthesis"]["uram288"] == 52
    assert thesis["sll_budget"]["sll_utilization_pct"] < 5.0
    assert thesis["cxxrtl_verification"]["all_pass"] is True
    assert thesis["cxxrtl_verification"]["steady_state_compute_utilization"] > 0.97
    models = {m["model"]: m for m in thesis["eml_lm_scaling_models"]}
    assert set(models.keys()) == {"EML-LM-100M", "EML-LM-350M", "EML-LM-1B"}
    for m in models.values():
        assert m["compute_bound_on_460GBs_hbm2"] is True
        assert m["hbm_traffic_reduction_x"] > 1000.0
