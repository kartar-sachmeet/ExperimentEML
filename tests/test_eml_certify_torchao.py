"""Pytest verification suite for the eml-certify Round 1 audit of upstream torchao."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
import torch

REPO_ROOT = Path(__file__).resolve().parents[1]
AUDIT_JSON = REPO_ROOT / "docs" / "research" / "EML_CERTIFY_TORCHAO_AUDIT.json"
AUDIT_MD = REPO_ROOT / "docs" / "research" / "EML_CERTIFY_TORCHAO_AUDIT.md"
REPRO_DIR = REPO_ROOT / "experiments" / "eml_certify_torchao" / "repros"

REPRO_SCRIPTS = sorted(REPRO_DIR.glob("f*.py"))


@pytest.fixture(scope="module")
def audit_report() -> dict:
    from experiments.eml_certify_torchao.run_audit import run_full_audit

    return run_full_audit(write_json=False)


def test_upstream_pinned_sha_and_zero_shims(audit_report: dict) -> None:
    up = audit_report["upstream"]
    assert up["sha"] == "3e2683f61744f8de603b58414ce5ef837eb593d9"
    assert up["path"] == "/tmp/torchao_audit"
    assert up["imported_from"].startswith("/tmp/torchao_audit/torchao")


def test_audit_artifacts_exist_and_match_live_run(audit_report: dict) -> None:
    assert AUDIT_JSON.is_file()
    assert AUDIT_MD.is_file()
    saved = json.loads(AUDIT_JSON.read_text())
    assert saved["upstream"]["sha"] == audit_report["upstream"]["sha"]
    assert saved["totals"] == audit_report["totals"]
    assert len(saved["findings"]) == 11
    assert [f["id"] for f in saved["findings"]] == [f"F{i}" for i in range(1, 12)]


def test_totals_and_honest_oracle_accounting(audit_report: dict) -> None:
    totals = audit_report["totals"]
    assert totals["findings"] == 11
    assert totals["reproduced"] == 11
    assert totals["random_20seed_caught"] == 2
    # Only F3, F6 and F7 compute a float64/Arb reference; Round 1 hard-coded 11/11 for both
    assert totals["oracle_evaluated_findings"] == 3
    assert totals["float64_catches"] == totals["arb_catches"] == 3
    assert totals["arb_unique_findings"] == 0
    assert totals["unreported"] == 6
    assert totals["partially_tracked"] == 1
    assert totals["tracked"] == 4
    assert totals["passed_checks"] == totals["total_checks"] == 16


def test_all_passed_primitives_and_exhaustive_sweeps(audit_report: dict) -> None:
    for item in audit_report["passed"]:
        assert item["passed"] is True, f"Expected pass for {item['check']}"
    arb = audit_report["arb_analysis"]
    assert arb["arb_unique_findings"] == 0
    assert arb["amax_to_scale_double_rounding_check"]["checked"] == 128768
    assert arb["amax_to_scale_double_rounding_check"]["disagreements"] == 0
    assert arb["amax_to_scale_double_rounding_check"]["undecided_ties"] == 0
    for fmt in ("e4m3fn", "e5m2"):
        cp = arb["continuum_proofs"][f"amax_to_scale_{fmt}"]
        assert cp["strictly_positive_and_finite_on_continuum"] is True
        assert cp["dyadic_octaves_verified"] == 168
        assert cp["proved_max_rel_error_bound"] < 6e-8
    for ename in ("e4m3fn", "e5m2", "fp4_e2m1", "fp6_e2m3", "fp6_e3m2"):
        rb = arb["rceil_fp32_boundary_arb_check"][ename]
        assert rb["boundary_fp32_points_checked"] > 1000
        assert rb["arb_mismatches"] == 0


def test_findings_specific_evidence(audit_report: dict) -> None:
    by_id = {f["id"]: f for f in audit_report["findings"]}

    # F1: Float8 zero and small fp16/bf16 NaN
    assert by_id["F1"]["evidence"]["exhaustive_fp16_sweep"]["e4m3fn"]["rows_with_nan"] == 224
    assert by_id["F1"]["evidence"]["exhaustive_fp16_sweep"]["e5m2"]["rows_with_nan"] == 5888
    assert by_id["F1"]["evidence"]["qat_reach"]["Int4WeightFakeQuantizer_fp16_zero_with_hp_value_lb_1e-12_nan"] == 128
    assert by_id["F1"]["random_20seed"]["seeds_flagging"] == 0

    # F2: IntxFakeQuantizer asymmetric PerGroup/PerAxis
    assert by_id["F2"]["evidence"]["int8_PerGroup_8"]["shifted_max_err"] > 3.0
    assert by_id["F2"]["evidence"]["int8_PerTensor"]["shifted_max_err"] < 0.02
    assert by_id["F2"]["random_20seed"]["seeds_flagging"] == 20

    # F3: SYMMETRIC_NO_CLIPPING_ERR unsigned
    assert by_id["F3"]["evidence"]["fp32_uint8"]["pos_max_err"] > 1.5
    assert by_id["F3"]["evidence"]["fp32_uint8"]["allneg_max_err"] == pytest.approx(4.0, abs=1e-6)
    assert by_id["F3"]["random_20seed"]["seeds_flagging"] == 20

    # F4: NVFP4 two-level all-zero NaN & small normal zero corruption
    assert by_id["F4"]["evidence"]["bf16"]["allzero_dequant_nan_count"] == 64
    assert by_id["F4"]["evidence"]["fp32"]["small_normal_zero_slots_corrupted"] == 16
    assert by_id["F4"]["evidence"]["exhaustive_bf16_small_amax"]["normal_bf16_inv_pts_inf"] > 1000

    # F5: to_mx(EVEN) E8M0 255 NaN
    assert by_id["F5"]["evidence"]["bf16_e4m3fn"]["even_e8m0_u8"] == 255
    assert by_id["F5"]["evidence"]["bf16_e4m3fn"]["even_dq_nan_count"] == 32
    assert by_id["F5"]["evidence"]["bf16_e4m3fn"]["floor_dq_finite"] is True

    # F6: ASYMMETRIC range overflow
    for dt in ("fp16", "bf16", "fp32"):
        assert by_id["F6"]["evidence"][dt]["got_scale_is_inf"] is True
        assert by_id["F6"]["evidence"][dt]["dequant_nan_count"] == 4
        assert by_id["F6"]["evidence"][dt]["true_scale_fits_in_dtype"] is True

    # F7: quantize_affine fp16 reciprocal overflow
    assert by_id["F7"]["evidence"]["fp16_rows_with_inf_reciprocal_or_zero_scale"] == 6139
    assert by_id["F7"]["evidence"]["demo_q_got"] == 127
    assert by_id["F7"]["evidence"]["demo_q_expected_arb"] == 13
    assert by_id["F7"]["evidence"]["cross_path_dq_vs_fq_disagrees"] is True
    assert by_id["F7"]["evidence"]["groupwise_fp16_zero_fq_int_domain_has_nan"] is True
    assert by_id["F7"]["evidence"]["groupwise_fp16_zero_fq_float_domain_has_nan"] is False

    # F8: _choose_qparams_affine_dont_preserve_zero constant erasure
    assert by_id["F8"]["evidence"]["fp32"]["abs_err"] == pytest.approx(5.0, abs=1e-6)

    # F9: to_nf4 zero-block bias & scaler overflow
    assert by_id["F9"]["evidence"]["zero_block_packed_byte"] == 0
    assert abs(by_id["F9"]["evidence"]["zero_block_dequant_value"]) > 0.2
    for dt in ("fp16", "bf16", "fp32"):
        assert by_id["F9"]["evidence"]["scaler_overflow"][dt]["dequant_nan_count"] == 1024

    # F10: SINQ NaN
    assert by_id["F10"]["evidence"]["all_zero_fp16"]["scale_row_nan_count"] == 4
    assert by_id["F10"]["evidence"]["fp32_constant_scale_row_nan_count"] == 4
    assert by_id["F10"]["evidence"]["fp32_all_zero_finite"] is True
    assert by_id["F10"]["random_20seed"]["seeds_flagging"] == 5

    # F11: AffineQuantizedMSEObserver asymmetric search
    assert by_id["F11"]["evidence"]["mse_degradation_ratio"] > 3.0


def test_repro_script_count() -> None:
    assert len(REPRO_SCRIPTS) == 11


@pytest.mark.parametrize(
    "script_path",
    REPRO_SCRIPTS,
    ids=[p.stem for p in REPRO_SCRIPTS],
)
def test_standalone_repro_prints_reproduced(script_path: Path) -> None:
    proc = subprocess.run(
        [sys.executable, str(script_path)],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert proc.returncode == 0, f"{script_path.name} failed:\n{proc.stderr}"
    assert "REPRODUCED" in proc.stdout.strip().splitlines()


# --- Round 2 (Claude) adversarial regression tests ---


@pytest.fixture(scope="module")
def r2(audit_report: dict) -> dict:
    return audit_report["r2_evidence"]


def test_r2_classification_is_complete_and_consistent(audit_report: dict) -> None:
    r2_json = json.loads((REPO_ROOT / "docs/research/AUDIT_R2_TORCHAO_CLAUDE.json").read_text())
    live = {f["id"]: f["r2_classification"] for f in audit_report["findings"]}
    assert {f["id"]: f["classification"] for f in r2_json["findings"]} == live
    counts = {c: list(live.values()).count(c) for c in set(live.values())}
    assert counts == {
        "CONFIRMED_PR_WORTHY_UNREPORTED": 2,
        "CONFIRMED_ALREADY_TRACKED": 4,
        "CONFIRMED_REAL_LOW_SEVERITY": 5,
    }
    for f in audit_report["findings"]:
        if f["r2_classification"] == "CONFIRMED_ALREADY_TRACKED":
            assert f["upstream_tracking"]["status"] == "tracked"
            assert f["upstream_tracking"]["references"]


def test_r2_repros_need_no_high_precision_oracle() -> None:
    for script in REPRO_SCRIPTS:
        src = script.read_text()
        assert "arb" not in src and "float64" not in src, script.name


def test_r2_upstream_fix_coverage(r2: dict) -> None:
    for fmt in ("e4m3fn", "e5m2"):
        assert r2["F1"][fmt]["pr_5234"]["rows_nan_or_rel_err_over_5pct"] == 0
        assert r2["F1"][fmt]["pr_4714"]["nan_rows"] == r2["F1"][fmt]["current"]["nan_rows"] > 0
    assert r2["F4"]["amax_0"]["pr_5002_diff"]["nan"] == 0
    assert r2["F4"]["amax_1e-36"]["pr_5002_diff"]["corrupted_zero_slots"] == 31
    assert r2["F4"]["amax_1e-36"]["pr_5002_review_clamp"]["corrupted_zero_slots"] == 0
    # #5241 fixes every failing row of this helper, not only the zero row
    assert r2["F7"]["dynamically_quantize_per_channel_nan_rows_current"] == 6139
    assert r2["F7"]["dynamically_quantize_per_channel_nan_rows_pr_5241"] == 0


def test_r2_f7_public_config_path(r2: dict) -> None:
    for cfg in ("IntxWeightOnlyConfig", "Int8DynamicActivationIntxWeightConfig"):
        bad, good = r2["F7"][f"{cfg}_fp16_scale"], r2["F7"][f"{cfg}_default_scale"]
        assert bad["small_row_distinct_codes"] == 2 and bad["small_row_rel_err"] > 1.0
        assert good["small_row_rel_err"] < 0.02
        assert bad["row0_rel_err"] < 0.02  # ordinary rows are unaffected


def test_r2_f11_fails_on_ordinary_one_sided_activations(r2: dict) -> None:
    for dist in ("relu", "gelu", "sigmoid"):
        assert r2["F11"][dist]["seeds_worse_than_minmax_of_20"] == 20
        assert r2["F11"][dist]["mean_mse_ratio"] > 2.0
    assert r2["F11"]["randn_control"]["mean_mse_ratio"] < 1.0


def test_r2_low_severity_scope(r2: dict) -> None:
    # F5: the scale EVEN should have chosen still decodes the maximum to inf
    assert r2["F5"]["even"]["nan"] == 32
    assert r2["F5"]["rceil"] == {"e8m0_u8": 247, "nan": 0, "inf": 1}
    # F6: needs a spread over fp16 max, not merely a large value
    assert r2["F6"]["ordinary_nan"] == r2["F6"]["one_sided_60000_nan"] == 0
    assert r2["F6"]["spread_80000_nan"] == 8
    # F8: any range excluding zero, not only constant rows
    assert r2["F8"]["range_5_6_dont_preserve_zero_max_err"] > 4.9
    assert r2["F8"]["range_5_6_preserve_zero_max_err"] < 0.02
    # F9: the zero block is no worse than its ordinary neighbours
    assert r2["F9"]["round1_zero_block_err"] < r2["F9"]["round1_ordinary_neighbour_block_err"]
    assert r2["F9"]["realistic_zero_row_err"] < 1e-6
    # F10: the 5/20 randn rate is specific to 4-row inputs
    assert r2["F10"]["nan_seeds_of_20"] == {"4x64": 5, "8x64": 0, "32x64": 0, "128x256": 0}


def test_r2_f3_reach_and_symmetric_accuracy(r2: dict) -> None:
    assert r2["F3"]["qat_uint8_PerTensor_no_clipping_max_err"] > 1.0
    assert r2["F3"]["qat_int8_PerTensor_no_clipping_max_err"] < 0.02
    assert r2["passed_check_accuracy"]["int8_fp32_max_err_in_steps"] < 0.501
    assert r2["passed_check_accuracy"]["int8_bf16_max_err_in_steps"] < 1.2
