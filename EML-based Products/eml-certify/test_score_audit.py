"""Unit Tests for Frozen `score_audit.py` & `mining.py` (Commit A2 Hardened).

Verifies:
  - Exhaustive ordered Rules 1–7 and every edge case,
  - GPT Blocker #2 fake-Phase-0 spoofing defenses (duplicate IDs, >10+5, overlap, bad timings, manifest mismatch),
  - Blinding defaults to False + requires curator_attestation_present,
  - D4 Arb-vs-MPFR oracle disagreement voiding (Rule 1) & Baseline 2a-only comparison,
  - Strict `b1_upstream_status` (`NOT_RUN` / `CRASH` never count as missed),
  - Exact 12 unique `scored_kernel_ids` required before emitting `KILL_STANDALONE_PRODUCT`,
  - `mining.py` bounded 180-day control check + D7 (same-file bug fix within 180d) + opaque
    `sealed_wrappers/pair_XX_{A,B}.py` sealing + conditional pool verification guards.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from mining import classify_file_commits, seal_blinded_manifest
from score_audit import evaluate_audit


def _passing_payload() -> dict:
    """Synthetic payload that satisfies Rule 6 (ADVANCE_COMMERCIAL_PRODUCT)."""
    return {
        "integrity": {
            "blinded": True,
            "curator_attestation_present": True,
            "voided": False,
            "unlogged_post_a0_change": False,
            "post_mining_tool_or_scoring_edit": False,
            "oracle_arb_mpfr_disagreement": False,
        },
        "phase0": {
            "bug_pairs": [
                {"pair_id": f"pair_{i:02d}", "bad_verdict": "FAIL", "good_verdict": "PASS", "max_wall_s_per_dtype": 12.0}
                for i in range(1, 11)
            ],
            "control_pairs": [
                {"pair_id": f"pair_{i:02d}", "side_a_verdict": "PASS", "side_b_verdict": "PASS", "max_wall_s_per_dtype": 11.5}
                for i in range(11, 16)
            ],
        },
        "phase1": {
            "scored_kernel_ids": [f"kernel_{i:02d}" for i in range(1, 13)],
            "pre_requested_written_bounds_delivered": 0,
            "findings": [
                {
                    "project": "Liger-Kernel",
                    "kernel": "LigerGEGLU",
                    "bug_class": "B4",
                    "known_upstream": False,
                    "confirmation_status": "CONFIRMED",
                    "b1_upstream_status": "MISSED",
                    "b1_random_20seed_detections": 2,
                    "beats_b2a_float64_by_method": True,
                    "beats_b2_by_scope_only": False,
                },
                {
                    "project": "vLLM",
                    "kernel": "silu_and_mul",
                    "bug_class": "B1",
                    "known_upstream": False,
                    "confirmation_status": "CONFIRMED",
                    "b1_upstream_status": "MISSED",
                    "b1_random_20seed_detections": 0,
                    "beats_b2a_float64_by_method": False,
                    "beats_b2_by_scope_only": False,
                },
            ],
        },
        "commercial": {
            "wtp_interviews_total": 5,
            "wtp_budget_holders": 3,
            "signed_lois": 0,
            "paid_pilots": 1,
            "formal_pricing_calls": 0,
            "free_ci_trials": 1,
        },
    }


# ------------------------------------------------------------------ Rules 1–7 Core Tests

def test_rule1_voided_run_and_oracle_disagreement() -> None:
    p = _passing_payload()
    p["integrity"]["post_mining_tool_or_scoring_edit"] = True
    r = evaluate_audit(p)
    assert r["rule_triggered"] == "Rule 1"
    assert r["verdict"] == "VOIDED_RUN"

    p2 = _passing_payload()
    p2["integrity"]["oracle_arb_mpfr_disagreement"] = True
    r2 = evaluate_audit(p2)
    assert r2["rule_triggered"] == "Rule 1"
    assert r2["verdict"] == "VOIDED_RUN"


def test_rule2_insufficient_evidence_bugs_and_controls() -> None:
    p = _passing_payload()
    p["phase0"]["bug_pairs"] = p["phase0"]["bug_pairs"][:9]
    r = evaluate_audit(p)
    assert r["rule_triggered"] == "Rule 2"
    assert r["verdict"] == "INSUFFICIENT_EVIDENCE"
    assert r["max_allowed_outcome"] == "OSS_OR_BLOG_ONLY"

    p2 = _passing_payload()
    p2["phase0"]["control_pairs"] = p2["phase0"]["control_pairs"][:4]
    r2 = evaluate_audit(p2)
    assert r2["rule_triggered"] == "Rule 2"


def test_rule3_phase0_detection_and_unresolved_never_pass() -> None:
    p = _passing_payload()
    p["phase0"]["bug_pairs"][0]["good_verdict"] = "UNRESOLVED"
    p["phase0"]["bug_pairs"][1]["good_verdict"] = "CRASH"
    p["phase0"]["bug_pairs"][2]["good_verdict"] = "TIMEOUT"
    r = evaluate_audit(p)
    assert r["rule_triggered"] == "Rule 3"
    assert r["verdict"] == "STOP_PHASE0_FAIL"
    assert r["phase0"]["bug_pairs_detected"] == 7


def test_rule3_phase0_control_fp_and_unresolved_is_fp() -> None:
    for bad_state in ("FAIL", "UNRESOLVED", "CRASH", "TIMEOUT"):
        p = _passing_payload()
        p["phase0"]["control_pairs"][0]["side_b_verdict"] = bad_state
        r = evaluate_audit(p)
        assert r["rule_triggered"] == "Rule 3"
        assert r["phase0"]["ctrl_false_positives"] == 1


def test_rule3_phase0_speed_budget_violation() -> None:
    p = _passing_payload()
    p["phase0"]["bug_pairs"][4]["max_wall_s_per_dtype"] = 60.5
    r = evaluate_audit(p)
    assert r["rule_triggered"] == "Rule 3"
    assert not r["phase0"]["speed_budget_ok"]


def test_rule4_kill_zero_qualifying_bugs_and_b1_not_run_excluded() -> None:
    p = _passing_payload()
    p["phase1"]["findings"][0]["known_upstream"] = True
    p["phase1"]["findings"][1]["confirmation_status"] = "UNCONFIRMED"
    p["phase1"]["findings"].extend([
        {
            "project": "PyTorch",
            "kernel": "mish",
            "bug_class": "B3",
            "known_upstream": False,
            "confirmation_status": "CONFIRMED",
            "b1_upstream_status": "MISSED",
            "b1_random_20seed_detections": 10,  # Caught by random baseline!
            "beats_b2a_float64_by_method": True,
        },
        {
            "project": "Liger-Kernel",
            "kernel": "swiglu",
            "bug_class": "B1",
            "known_upstream": False,
            "confirmation_status": "CONFIRMED",
            "b1_upstream_status": "NOT_RUN",  # NEVER counts as missed!
            "b1_random_20seed_detections": 0,
            "beats_b2a_float64_by_method": True,
        },
        {
            "project": "Unsloth",
            "kernel": "geglu",
            "bug_class": "B2",
            "known_upstream": False,
            "confirmation_status": "CONFIRMED",
            "b1_upstream_status": "CRASH",  # NEVER counts as missed!
            "b1_random_20seed_detections": 0,
            "beats_b2a_float64_by_method": True,
        },
    ])
    r = evaluate_audit(p)
    assert r["rule_triggered"] == "Rule 4"
    assert r["verdict"] == "KILL_STANDALONE_PRODUCT"
    assert r["phase1"]["b1_upstream_not_run_or_crash_excluded"] == 2


def test_rule5_tie_baseline2a_and_scope_only_does_not_beat() -> None:
    p = _passing_payload()
    p["phase1"]["findings"][0]["beats_b2a_float64_by_method"] = False
    p["phase1"]["findings"][0]["beats_b2_by_scope_only"] = True
    r = evaluate_audit(p)
    assert r["rule_triggered"] == "Rule 5"
    assert r["verdict"] == "OSS_OR_BLOG_ONLY"


def test_rule6_advance_commercial_product() -> None:
    p = _passing_payload()
    r = evaluate_audit(p)
    assert r["rule_triggered"] == "Rule 6"
    assert r["verdict"] == "ADVANCE_COMMERCIAL_PRODUCT"


def test_rule7_catchall_one_bug_beating_b2a() -> None:
    p = _passing_payload()
    p["phase1"]["findings"] = [p["phase1"]["findings"][0]]
    r = evaluate_audit(p)
    assert r["rule_triggered"] == "Rule 7"
    assert r["verdict"] == "OSS_OR_BLOG_ONLY"


def test_rule7_free_ci_trial_does_not_pass_commercial_gate() -> None:
    p = _passing_payload()
    p["commercial"]["paid_pilots"] = 0
    p["commercial"]["free_ci_trials"] = 2
    r = evaluate_audit(p)
    assert r["rule_triggered"] == "Rule 7"
    assert r["verdict"] == "OSS_OR_BLOG_ONLY"
    assert r["commercial"]["oss_validation"] is True
    assert r["commercial"]["commercial_pass"] is False


# ------------------------------------------------------------------ GPT Blocker #2 & D8 Hardening Regressions

def test_blinding_defaults_false_and_requires_attestation() -> None:
    # Missing `blinded` and `curator_attestation_present` -> treated as unblinded -> Rule 7!
    p = _passing_payload()
    p["integrity"] = {}
    r = evaluate_audit(p)
    assert r["blinded"] is False
    assert r["rule_triggered"] == "Rule 7"
    assert r["verdict"] == "OSS_OR_BLOG_ONLY"

    # `blinded=True` WITHOUT curator attestation -> still unblinded!
    p2 = _passing_payload()
    p2["integrity"]["curator_attestation_present"] = False
    r2 = evaluate_audit(p2)
    assert r2["blinded"] is False
    assert r2["rule_triggered"] == "Rule 7"
    assert r2["verdict"] == "OSS_OR_BLOG_ONLY"


def test_rejects_gpt_duplicate_pair_id_spoofing_and_excess_pairs() -> None:
    # Exact GPT repro #1: 11 copies of one bug pair
    p = _passing_payload()
    p["phase0"]["bug_pairs"] = [
        {"pair_id": "dup_bug", "bad_verdict": "FAIL", "good_verdict": "PASS", "max_wall_s_per_dtype": 10.0}
        for _ in range(11)
    ]
    with pytest.raises(ValueError, match="Duplicate pair_id"):
        evaluate_audit(p)

    # Exact GPT repro #2: 5 copies of one control pair
    p2 = _passing_payload()
    p2["phase0"]["control_pairs"] = [
        {"pair_id": "dup_ctrl", "side_a_verdict": "PASS", "side_b_verdict": "PASS", "max_wall_s_per_dtype": 10.0}
        for _ in range(5)
    ]
    with pytest.raises(ValueError, match="Duplicate pair_id"):
        evaluate_audit(p2)

    # Overlapping pair_id between bugs and controls
    p3 = _passing_payload()
    p3["phase0"]["control_pairs"][0]["pair_id"] = "pair_01"
    with pytest.raises(ValueError, match="Overlapping pair_id"):
        evaluate_audit(p3)

    # >10 unique bug pairs
    p4 = _passing_payload()
    p4["phase0"]["bug_pairs"].append(
        {"pair_id": "pair_99", "bad_verdict": "FAIL", "good_verdict": "PASS", "max_wall_s_per_dtype": 10.0}
    )
    with pytest.raises(ValueError, match="at most 10"):
        evaluate_audit(p4)


@pytest.mark.parametrize("bad_wall", [0.0, -5.0, float("nan"), float("inf"), True, "12.0"])
def test_rejects_invalid_timings(bad_wall) -> None:
    p = _passing_payload()
    p["phase0"]["bug_pairs"][0]["max_wall_s_per_dtype"] = bad_wall
    with pytest.raises(ValueError, match="Invalid timing"):
        evaluate_audit(p)


def test_sealed_manifest_cross_check() -> None:
    p = _passing_payload()
    good_manifest = {"pairs": [{"pair_id": f"pair_{i:02d}"} for i in range(1, 16)]}
    r = evaluate_audit(p, sealed_manifest=good_manifest)
    assert r["rule_triggered"] == "Rule 6"

    bad_manifest = {"pairs": [{"pair_id": f"pair_{i:02d}"} for i in range(1, 15)] + [{"pair_id": "pair_99"}]}
    with pytest.raises(ValueError, match="do not match sealed manifest"):
        evaluate_audit(p, sealed_manifest=bad_manifest)


def test_phase1_requires_12_unique_scored_kernel_ids_before_kill() -> None:
    # 11 unique IDs (even with 12 list elements via duplicate) MUST raise ValueError, NOT emit KILL!
    p = _passing_payload()
    p["phase1"]["findings"] = []
    p["phase1"]["scored_kernel_ids"] = [f"kernel_{i:02d}" for i in range(1, 12)] + ["kernel_01"]
    with pytest.raises(ValueError, match="exactly 12 unique"):
        evaluate_audit(p)


# ------------------------------------------------------------------ Mining & Blinding Sealing Tests (GPT #9 + D7/D8)

def test_mining_bounded_180d_and_d7_same_file_bugfix_exclusion() -> None:
    ent = {
        "tier": "1_primary",
        "repo": "linkedin/Liger-Kernel",
        "path": "src/liger_kernel/ops/geglu.py",
        "constraint": "triton_elementwise",
    }
    rows = [
        # Control C1 (2024-01-10): followed by a bug fix 60 days later -> D7 MUST EXCLUDE!
        {"sha": "c1", "parent_sha": "p1", "date": "2024-01-10T00:00:00Z", "subject": "optimize geglu kernel"},
        {"sha": "b1", "parent_sha": "c1", "date": "2024-03-10T00:00:00Z", "subject": "fix bf16 overflow bug in geglu"},
        # Control C2 (2024-06-01): followed by a revert 30 days later -> MUST EXCLUDE!
        {"sha": "c2", "parent_sha": "p2", "date": "2024-06-01T00:00:00Z", "subject": "fuse geglu triton kernel"},
        {"sha": "r2", "parent_sha": "c2", "date": "2024-07-01T00:00:00Z", "subject": 'Revert "fuse geglu triton kernel"'},
        # Control C3 (2025-01-01): next bug fix is 220 days later (> 180d) -> MUST BE ADMITTED!
        {"sha": "c3", "parent_sha": "p3", "date": "2025-01-01T00:00:00Z", "subject": "refactor geglu triton kernel"},
        {"sha": "b2", "parent_sha": "c3", "date": "2025-08-10T00:00:00Z", "subject": "fix precision accuracy in geglu"},
        # Control C4 (2026-10-01): within 180 days of UNTIL_ISO (2026-12-07) -> MUST EXCLUDE (bounded cutoff)!
        {"sha": "c4", "parent_sha": "p4", "date": "2026-10-01T00:00:00Z", "subject": "speed up geglu kernel"},
    ]
    res = classify_file_commits(rows, ent)
    ctrl_shas = [r["sha"] for r in res if r["kind"] == "control"]
    bug_shas = [r["sha"] for r in res if r["kind"] == "bug"]
    assert ctrl_shas == ["c3"], f"Expected only c3 admitted as control, got {ctrl_shas}"
    assert set(bug_shas) == {"b1", "b2"}


def test_mining_opaque_sealed_wrappers_and_conditional_guards(tmp_path: Path) -> None:
    src_parent = tmp_path / "raw" / "bad_parent_deadbeef.py"
    src_fixed = tmp_path / "raw" / "good_fixed_cafebabe.py"
    src_parent.parent.mkdir(parents=True, exist_ok=True)
    src_parent.write_text("def kernel(x): return x + 1\n")
    src_fixed.write_text("def kernel(x): return x\n")

    # Reject fp8 without fixed_scale_verified=True
    with pytest.raises(ValueError, match="fixed_scale_verified"):
        seal_blinded_manifest(
            [{
                "kind": "bug",
                "constraint": "fixed_scale_elementwise_only",
                "repo": "unslothai/unsloth",
                "path": "unsloth/kernels/fp8.py",
                "parent_sha": "deadbeef",
                "sha": "cafebabe",
                "parent_wrapper": str(src_parent),
                "commit_wrapper": str(src_fixed),
                "contract": {"name": "fp8_cast"},
            }],
            tmp_path / "out_fail_fp8",
        )

    # Reject forward_native_only without forward_native_verified=True
    with pytest.raises(ValueError, match="forward_native_verified"):
        seal_blinded_manifest(
            [{
                "kind": "bug",
                "constraint": "forward_native_only",
                "repo": "vllm-project/vllm",
                "path": "vllm/model_executor/layers/activation.py",
                "parent_sha": "deadbeef",
                "sha": "cafebabe",
                "parent_wrapper": str(src_parent),
                "commit_wrapper": str(src_fixed),
                "contract": {"name": "vllm_act"},
            }],
            tmp_path / "out_fail_vllm",
        )

    # Valid seal -> strictly opaque filenames, zero parent/fixed/SHA leakage in manifest!
    out_ok = tmp_path / "sealed_ok"
    manifest_p, key_p = seal_blinded_manifest(
        [{
            "kind": "bug",
            "constraint": "triton_elementwise",
            "repo": "linkedin/Liger-Kernel",
            "path": "src/liger_kernel/ops/geglu.py",
            "parent_sha": "deadbeef",
            "sha": "cafebabe",
            "parent_wrapper": str(src_parent),
            "commit_wrapper": str(src_fixed),
            "contract": {"name": "geglu_bf16"},
        }],
        out_ok,
    )
    manifest_txt = manifest_p.read_text()
    assert "deadbeef" not in manifest_txt
    assert "cafebabe" not in manifest_txt
    assert "parent" not in manifest_txt
    assert "fixed" not in manifest_txt
    manifest_d = json.loads(manifest_txt)
    assert manifest_d["pairs"][0]["side_a_wrapper"] == "sealed_wrappers/pair_01_A.py"
    assert manifest_d["pairs"][0]["side_b_wrapper"] == "sealed_wrappers/pair_01_B.py"
    assert (out_ok / "sealed_wrappers" / "pair_01_A.py").exists()
    assert (out_ok / "sealed_wrappers" / "pair_01_B.py").exists()
    assert key_p.exists()
