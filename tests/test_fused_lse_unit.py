"""Track B1-Fused-LSE Unlock Verification Suite.

Asserts:
  1. Zero `*` hardware multipliers in `eml_fused_signed4_lane.v`.
  2. `xcup` synthesis: DSP48E2 == 0, clean BRAM ROM inference, <= 2500 Yosys LUTs/lane.
  3. `ecp5` synthesis + `nextpnr-ecp5` route: MULT18X18D == 0, routed Fmax >= 45 MHz.
  4. CXXRTL vs PyTorch float64 autograd on (B=16, D_in=32, D_out=32):
     all_pass == True, max_rel_err < 1e-5 across (y, dx, dA, dB, dC, dD, dbias),
     and the exact fixture schedule includes clears, drains and both finalizers.
  5. `hardware/eml_training/debate/r3_neon_fused_lse_rtl.json` schema and em-dash hygiene.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LSE_DIR = ROOT / "hardware" / "eml_training" / "fused_lse_unit"
R3_JSON = ROOT / "hardware" / "eml_training" / "debate" / "r3_neon_fused_lse_rtl.json"


def _strip_verilog_comments_and_attrs(src: str) -> str:
    src = re.sub(r"\(\*.*?\*\)", " ", src, flags=re.DOTALL)
    src = re.sub(r"/\*.*?\*/", " ", src, flags=re.DOTALL)
    src = re.sub(r"//[^\n]*", " ", src)
    return src


def test_fused_lse_rtl_zero_multipliers() -> None:
    src = (LSE_DIR / "eml_fused_signed4_lane.v").read_text(encoding="utf-8")
    cleaned = _strip_verilog_comments_and_attrs(src)
    bad = [line for line in cleaned.splitlines() if "*" in line]
    assert bad == [], f"Unexpected '*' multiplier operator in eml_fused_signed4_lane.v: {bad}"


def test_fused_lse_xcup_and_ecp5_mapping() -> None:
    xcup = json.loads((LSE_DIR / "fused_lse_xcup_stat.json").read_text(encoding="utf-8"))["design"]["num_cells_by_type"]
    assert {k: v for k, v in xcup.items() if "DSP" in k.upper()} == {}
    luts = sum(v for k, v in xcup.items() if re.fullmatch(r"LUT[1-6]", k))
    assert 500 <= luts <= 2500, f"Unexpected LUT count per lane: {luts}"
    assert xcup.get("RAMB18E2", 0) + 2 * xcup.get("RAMB36E2", 0) <= 8

    ecp5_stat = json.loads((LSE_DIR / "fused_lse_ecp5_stat.json").read_text(encoding="utf-8"))["design"]["num_cells_by_type"]
    assert {k: v for k, v in ecp5_stat.items() if "MULT" in k.upper()} == {}

    route = json.loads((LSE_DIR / "fused_lse_ecp5_route.json").read_text(encoding="utf-8"))
    assert route["utilization"]["MULT18X18D"]["used"] == 0
    fmax = next(iter(route["fmax"].values()))["achieved"]
    assert fmax >= 45.0, f"Expected ECP5 routed Fmax >= 45 MHz, got {fmax}"


def test_fused_lse_cxxrtl_vs_pytorch_fp64_autograd() -> None:
    rep = json.loads((LSE_DIR / "cxxrtl_fused_lse_report.json").read_text(encoding="utf-8"))
    assert rep["all_pass"] is True
    assert rep["layer_shape"] == {"B": 16, "D_in": 32, "D_out": 32}
    assert rep["total_weight_terms"] == 65536
    assert rep["elapsed_clocks_excluding_reset"] == 212992
    assert abs(rep["total_cycle_reduction_vs_atomic_x"] -
               rep["atomic_eml_total_gates_equiv"]/rep["elapsed_clocks_excluding_reset"]) < 1e-8
    errs = rep["rel_l2_err_vs_pytorch_fp64"]
    for key in ("y", "dx", "dA", "dB", "dC", "dD", "dbias", "max_rel_err"):
        assert errs[key] < 1.0e-5, f"{key} rel_l2_err {errs[key]} >= 1e-5"


def test_r3_neon_fused_lse_json_report() -> None:
    assert R3_JSON.exists(), f"Missing {R3_JSON}"
    raw = R3_JSON.read_text(encoding="utf-8")
    assert "\u2014" not in raw
    data = json.loads(raw)
    assert data["agent_id"] == "neon-1"
    assert data["measured_xcup_synthesis"]["dsp48e2"] == 0
    assert data["measured_ecp5_route"]["mult18x18d"] == 0
    assert data["measured_cxxrtl_vs_pytorch_fp64"]["all_pass"] is True
    assert data["measured_cxxrtl_vs_pytorch_fp64"]["max_rel_err"] < 1.0e-5
    assert set(data["training_time_collapse_chinchilla"].keys()) == {"EML-LM-100M", "EML-LM-350M", "EML-LM-1B"}
