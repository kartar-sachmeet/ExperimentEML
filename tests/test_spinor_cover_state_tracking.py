"""Regression tests for EML.SpinorCover Lean formalization and 3-seed state-tracking kill-test."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LEAN_COVERING = ROOT / "lean" / "EML" / "Covering.lean"
LEAN_SPINOR = ROOT / "lean" / "EML" / "SpinorCover.lean"
LEAN_ROOT = ROOT / "lean" / "EML.lean"
PREREG_PATH = ROOT / "experiments" / "spinor_cover_state_tracking" / "PREREGISTRATION.md"
JSON_PATH = ROOT / "docs" / "research" / "SPINOR_COVER_STATE_TRACKING.json"
MD_PATH = ROOT / "docs" / "research" / "SPINOR_COVER_STATE_TRACKING.md"


def test_lean_spinor_cover_file_structure_and_zero_sorry() -> None:
    assert LEAN_COVERING.exists()
    assert LEAN_SPINOR.exists()
    text = LEAN_SPINOR.read_text()
    assert "import EML.Covering" in text
    assert "sorry" not in text.lower()
    for sym in [
        "def spinorProj",
        "theorem spinorProj_deck",
        "theorem spinorProj_deck_one",
        "theorem spinorProj_deck_two",
        "theorem spinorProj_sq",
        "def cyclicProj",
        "theorem cyclicProj_deck",
        "theorem cyclicProj_deck_period",
        "theorem cyclicProj_pow",
    ]:
        assert sym in text, f"Missing Lean declaration {sym}"
    # Explicitly notes 2D SO(2) vs 3D+ Spin(n) distinction
    assert "SO(2)" in text and "Spin(" in text
    assert "import EML.SpinorCover" in LEAN_ROOT.read_text()


def test_spinor_cover_killtest_ledger_and_preregistered_gates() -> None:
    assert PREREG_PATH.exists(), f"Missing {PREREG_PATH}"
    assert JSON_PATH.exists(), f"Missing {JSON_PATH}"
    assert MD_PATH.exists(), f"Missing {MD_PATH}"

    data = json.loads(JSON_PATH.read_text())
    assert data["experiment"] == "spinor_cover_state_tracking_killtest"
    assert data["spend_usd"] == 0.0
    assert data["config"]["seeds"] == [101, 202, 303]
    assert data["config"]["T_train"] == 32
    assert data["config"]["T_evals"] == [32, 128, 256]
    assert len(data["models"]) == 8
    assert len(data["tasks"]) == 5
    assert len(data["runs"]) == 8 * 5 * 3

    summary = data["summary"]
    gates = data["gates"]

    # Parameter budgets tightly matched across all 8 models per task (~2.1K-2.65K)
    for tname, mdict in summary.items():
        params = [mdict[m]["params"] for m in data["models"]]
        assert min(params) >= 2000 and max(params) <= 2800, f"{tname}: {params}"

    # Gate G1a & G1b: 2D continuous sheet covers fail T=256 modular gates
    assert gates["G1a_sheet_beats_real_baselines_ge_5pp_3of3"]["pass"] is False
    assert gates["G1b_sheet_beats_B_wrapped_eqbit_ge_5pp_3of3"]["pass"] is False

    # Reproduce Grazzi et al. (2024): A1_real_pos fails parity (~50%), A2_real_signed solves it (>90%)
    assert summary["parity_mod2"]["A1_real_pos"]["T256"]["final_acc_mean_pct"] < 55.0
    assert summary["parity_mod2"]["A2_real_signed"]["T256"]["final_acc_mean_pct"] > 90.0

    # Gate G2: strict 90% exact-integer gate fails, but E_unwrapped_eml uniquely dominates MAE
    assert gates["G2_unwrapped_eml_solves_unbounded_count"]["pass"] is False
    e_mae_256 = summary["unbounded_count"]["E_unwrapped_eml"]["T256"]["final_mae_mean"]
    assert e_mae_256 < 1.0
    for other in data["models"]:
        if other != "E_unwrapped_eml":
            assert summary["unbounded_count"][other]["T256"]["final_mae_mean"] > 10.0
            assert summary["unbounded_count"][other]["T256"]["final_acc_mean_pct"] == 0.0

    # Gate G3: F_su2_spinor decisively passes S_3 at T=256 (100% across 3/3 seeds)
    assert gates["G3_su2_spinor_beats_all_abelian_on_s3_ge_15pp_3of3"]["pass"] is True
    assert summary["s3_perm"]["F_su2_spinor"]["T256"]["per_seed_final_acc_pct"] == [100.0, 100.0, 100.0]
    for ab in ["A1_real_pos", "A2_real_signed", "B_wrapped_eqbit", "C_sheet_2", "D_sheet_N", "E_unwrapped_eml"]:
        assert summary["s3_perm"][ab]["T256"]["final_acc_mean_pct"] <= 35.0


def test_parallel_scans_match_sequential_recurrences() -> None:
    torch = pytest.importorskip("torch")
    from experiments.spinor_cover_state_tracking.run_killtest import S3_TRANS, build_model

    torch.manual_seed(7)
    x = torch.randint(0, 2, (4, 64))
    for name in ["A1_real_pos", "A2_real_signed", "B_wrapped_eqbit", "F_su2_spinor"]:
        m = build_model(name, vocab_size=2, n_out=6)
        e = m.emb(x)
        max_err = (m.extract_features(e) - m.extract_features_sequential(e)).abs().max().item()
        assert max_err < 1e-5, f"{name} parallel-vs-sequential mismatch: {max_err}"

    # Verify S_3 generators do not commute: s(r(e)) != r(s(e))
    assert S3_TRANS[0, S3_TRANS[1, 0]] != S3_TRANS[1, S3_TRANS[0, 0]]
