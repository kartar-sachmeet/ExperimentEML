"""Regression tests for Milestone R3-2 ($0 Equal-Byte Complex-Linear LM Kill-Test)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "docs" / "research" / "R3_COMPLEX_LM_KILLTEST.json"
MD_PATH = ROOT / "docs" / "research" / "R3_COMPLEX_LM_KILLTEST.md"


def test_r3_complex_lm_killtest_ledger_and_gates() -> None:
    assert JSON_PATH.exists(), f"Missing {JSON_PATH}"
    assert MD_PATH.exists(), f"Missing {MD_PATH}"
    data = json.loads(JSON_PATH.read_text())

    assert data["milestone"] == "R3-2"
    assert data["spend_usd"] == 0.0
    assert data["config"]["seeds"] == [101, 202, 303]
    assert len(data["per_seed"]) == 3

    # Bit-exact parity between compiled OpenMP C++ kernel and formats.R3Tile
    parity = data["bitexact_parity_vs_r3tile"]
    assert parity["max_rel_err_q10"] < 1e-6
    assert parity["max_rel_err_q14"] < 1e-6

    # Exact controlled linear parameter ratios: 1.000x, 0.500x, 1.000x
    rd_lin = data["summary"]["real_dense"]["param_counts"]["linear_scalars"]
    cw_lin = data["summary"]["complex_eq_width"]["param_counts"]["linear_scalars"]
    cp_lin = data["summary"]["complex_eq_params"]["param_counts"]["linear_scalars"]
    assert rd_lin == 1_769_472
    assert cw_lin * 2 == rd_lin
    assert cp_lin == rd_lin

    # Verify pre-registered gates and STOP verdict consistently match stored summary means
    gates = data["gates"]
    assert gates["G1_structural_compression_ge_1_5x"]["pass"] is True
    assert gates["G2_quality_within_0_02_nats_of_real_log8"]["pass"] is False
    assert gates["G3_format_diff_vs_eq_int8_and_fp8"]["pass"] is False
    assert gates["G4_competitive_with_real_int4_equal_byte"]["pass"] is False
    assert data["verdict"] == "STOP_COMPLEX_LM_PATH"

    # Equal-width complex BF16 lost to real BF16 on all 3 paired seeds
    rd_bf16 = data["summary"]["real_dense"]["arms"]["A_real_bf16"]["per_seed"]
    cw_bf16 = data["summary"]["complex_eq_width"]["arms"]["F_complex_bf16"]["per_seed"]
    assert all(c > r + 0.02 for c, r in zip(cw_bf16, rd_bf16))

    # Real trained complex activations did not show 3-5 decade opposing regime
    diag = data["summary"]["complex_eq_width"]["dynamic_range_diagnostic_mean"]
    assert diag["median_static_channel_decades_p95_p05"] < 0.5
    assert diag["median_per_token_dynamic_decades_p95_p05"] < 1.2
    assert diag["median_logX_logW_corr"] > 0.0
