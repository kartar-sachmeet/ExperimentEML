"""Frozen Automated Audit Verdict Engine (`score_audit.py` — Commit A2 Hardened).

Commit A2 Fixes (GPT Blocker #2 + Claude D4 & D8):
  1. **Exact 10 + 5 Unique Pairs Only:** Rejects duplicate `pair_id`s (e.g., 11 copies of one bug
     or 5 copies of one control!), rejects overlapping bug/control `pair_id`s, and rejects >10 or >5!
  2. **Sealed Manifest Cross-Check:** When `sealed_manifest` is supplied, verifies that the exact
     set of 15 `pair_id`s matches the Commit B sealed manifest 1-to-1!
  3. **Strict Timing Validation:** Every `max_wall_s_per_dtype` must be finite and strictly `> 0.0`
     (rejects `NaN`, `inf`, `0.0`, negative numbers!).
  4. **Blinding Defaults to `False`:** Requires BOTH `integrity["blinded"] is True` AND
     `integrity["curator_attestation_present"] is True` (missing blinding declaration = unblinded!).
  5. **Oracle Cross-Check Voiding (D4):** `integrity["oracle_arb_mpfr_disagreement"] is True`
     immediately triggers **Rule 1 (`VOIDED_RUN`)**.
  6. **Baseline 2 Judged Strictly Against Baseline 2a (`equal_scope_float64`):** (D4).
  7. **Strict Baseline 1 Upstream Status:** Requires `b1_upstream_status == "MISSED"` (from
     `{"MISSED", "CAUGHT", "NOT_RUN", "CRASH"}` — `"NOT_RUN"` / `"CRASH"` NEVER counts as missed!).
  8. **Phase 1 Completeness:** Requires **exactly 12 unique `kernel_id`s** in `scored_kernel_ids`
     before emitting `KILL_STANDALONE_PRODUCT` (refuses `KILL` on incomplete Phase 1 data!).
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

VALID_SIDE_VERDICTS = {"PASS", "FAIL", "UNRESOLVED", "CRASH", "TIMEOUT"}
VALID_BUG_CLASSES = {"B1", "B2", "B3", "B4", "B5"}
VALID_CONFIRM_STATUSES = {"CONFIRMED", "UNCONFIRMED", "REJECTED"}
VALID_B1_UPSTREAM_STATUSES = {"MISSED", "CAUGHT", "NOT_RUN", "CRASH"}
REQUIRED_BUG_PAIRS = 10
REQUIRED_CTRL_PAIRS = 5
PHASE0_MIN_BUG_DETECTIONS = 8
PHASE0_MAX_CTRL_FPS = 0
MAX_CI_WALL_SECONDS = 60.0
REQUIRED_PHASE1_KERNELS = 12
B1_RANDOM_SEED_THRESHOLD = 10


def _validate_side(v: str, ctx: str) -> str:
    if v not in VALID_SIDE_VERDICTS:
        raise ValueError(f"Invalid side verdict {v!r} in {ctx}; expected one of {sorted(VALID_SIDE_VERDICTS)}")
    return v


def _validate_wall_s(v: Any, ctx: str) -> float:
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise ValueError(f"Invalid timing {v!r} in {ctx}: must be positive finite float")
    fv = float(v)
    if (not math.isfinite(fv)) or fv <= 0.0:
        raise ValueError(f"Invalid timing {fv!r} in {ctx}: must be finite and > 0.0")
    return fv


def score_phase0(
    phase0: dict[str, Any],
    sealed_manifest: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Score Phase 0 strictly enforcing unique 10+5 pair IDs, valid timings, and manifest match."""
    bug_pairs = phase0.get("bug_pairs", [])
    ctrl_pairs = phase0.get("control_pairs", [])

    # Uniqueness check BEFORE counting (blocks duplicate-copy spoofing!)
    bug_ids = [str(bp["pair_id"]) for bp in bug_pairs]
    ctrl_ids = [str(cp["pair_id"]) for cp in ctrl_pairs]
    if len(set(bug_ids)) != len(bug_ids):
        raise ValueError("Duplicate pair_id detected in phase0.bug_pairs")
    if len(set(ctrl_ids)) != len(ctrl_ids):
        raise ValueError("Duplicate pair_id detected in phase0.control_pairs")
    if set(bug_ids) & set(ctrl_ids):
        raise ValueError("Overlapping pair_id between bug_pairs and control_pairs")

    n_bugs = len(bug_ids)
    n_ctrls = len(ctrl_ids)
    if n_bugs > REQUIRED_BUG_PAIRS or n_ctrls > REQUIRED_CTRL_PAIRS:
        raise ValueError(
            f"Phase 0 allows at most {REQUIRED_BUG_PAIRS} bug pairs and {REQUIRED_CTRL_PAIRS} controls; "
            f"got {n_bugs} and {n_ctrls}"
        )

    insufficient = (n_bugs < REQUIRED_BUG_PAIRS) or (n_ctrls < REQUIRED_CTRL_PAIRS)

    if sealed_manifest is not None and not insufficient:
        manifest_ids = {str(p["pair_id"]) for p in sealed_manifest.get("pairs", [])}
        scored_ids = set(bug_ids) | set(ctrl_ids)
        if manifest_ids != scored_ids:
            raise ValueError(
                f"Scored pair_ids do not match sealed manifest! "
                f"missing={sorted(manifest_ids - scored_ids)}, extra={sorted(scored_ids - manifest_ids)}"
            )

    detected_bugs = 0
    bug_unresolved_or_err = 0
    max_wall_s = 0.0

    for bp in bug_pairs:
        pid = str(bp["pair_id"])
        v_bad = _validate_side(bp["bad_verdict"], f"bug:{pid}:bad")
        v_good = _validate_side(bp["good_verdict"], f"bug:{pid}:good")
        wall = _validate_wall_s(bp["max_wall_s_per_dtype"], f"bug:{pid}:wall")
        if wall > max_wall_s:
            max_wall_s = wall
        if v_bad in ("UNRESOLVED", "CRASH", "TIMEOUT") or v_good in ("UNRESOLVED", "CRASH", "TIMEOUT"):
            bug_unresolved_or_err += 1
        if v_bad == "FAIL" and v_good == "PASS":
            detected_bugs += 1

    ctrl_fps = 0
    ctrl_unresolved_or_err = 0
    for cp in ctrl_pairs:
        pid = str(cp["pair_id"])
        v_a = _validate_side(cp["side_a_verdict"], f"ctrl:{pid}:a")
        v_b = _validate_side(cp["side_b_verdict"], f"ctrl:{pid}:b")
        wall = _validate_wall_s(cp["max_wall_s_per_dtype"], f"ctrl:{pid}:wall")
        if wall > max_wall_s:
            max_wall_s = wall
        if v_a in ("UNRESOLVED", "CRASH", "TIMEOUT") or v_b in ("UNRESOLVED", "CRASH", "TIMEOUT"):
            ctrl_unresolved_or_err += 1
        if not (v_a == "PASS" and v_b == "PASS"):
            ctrl_fps += 1

    speed_ok = max_wall_s <= MAX_CI_WALL_SECONDS
    passed = (
        (not insufficient)
        and (detected_bugs >= PHASE0_MIN_BUG_DETECTIONS)
        and (ctrl_fps <= PHASE0_MAX_CTRL_FPS)
        and speed_ok
    )

    return {
        "n_bug_pairs": n_bugs,
        "n_ctrl_pairs": n_ctrls,
        "insufficient_evidence": insufficient,
        "bug_pairs_detected": detected_bugs,
        "bug_unresolved_or_error": bug_unresolved_or_err,
        "ctrl_false_positives": ctrl_fps,
        "ctrl_unresolved_or_error": ctrl_unresolved_or_err,
        "max_wall_s_per_dtype": round(max_wall_s, 3),
        "speed_budget_ok": speed_ok,
        "phase0_passed": passed,
    }


def score_phase1(phase1: dict[str, Any]) -> dict[str, Any]:
    """Score Phase 1 requiring ALL 12 unique frozen `kernel_id`s scored (refuses KILL on incomplete data!)."""
    scored_ids = phase1.get("scored_kernel_ids")
    if not isinstance(scored_ids, list) or len(set(str(k) for k in scored_ids)) != REQUIRED_PHASE1_KERNELS:
        raise ValueError(
            f"Phase 1 requires exactly {REQUIRED_PHASE1_KERNELS} unique scored_kernel_ids; "
            f"got {len(set(scored_ids)) if isinstance(scored_ids, list) else None}"
        )

    findings = phase1.get("findings", [])
    qualifying_bugs: list[dict[str, Any]] = []
    known_bugs = 0
    unconfirmed_bugs = 0
    b1_not_run_excluded = 0
    b2a_method_beats = 0
    b2_scope_only_beats = 0

    for f in findings:
        bc = f["bug_class"]
        if bc not in VALID_BUG_CLASSES:
            raise ValueError(f"Invalid bug_class {bc!r}")
        st = f["confirmation_status"]
        if st not in VALID_CONFIRM_STATUSES:
            raise ValueError(f"Invalid confirmation_status {st!r}")
        b1_up = f["b1_upstream_status"]
        if b1_up not in VALID_B1_UPSTREAM_STATUSES:
            raise ValueError(f"Invalid b1_upstream_status {b1_up!r}; expected {sorted(VALID_B1_UPSTREAM_STATUSES)}")

        if bool(f.get("known_upstream", False)):
            known_bugs += 1
            continue
        if st != "CONFIRMED":
            if st == "UNCONFIRMED":
                unconfirmed_bugs += 1
            continue

        # Strictly: upstream tests MUST have run and MISSED, AND random_20seed < 10/20!
        if b1_up != "MISSED":
            if b1_up in ("NOT_RUN", "CRASH"):
                b1_not_run_excluded += 1
            continue
        if int(f["b1_random_20seed_detections"]) >= B1_RANDOM_SEED_THRESHOLD:
            continue

        qualifying_bugs.append(f)

        # D4: Judge "beats Baseline 2" strictly against Baseline 2a (`equal_scope_float64`)!
        if bool(f.get("beats_b2a_float64_by_method", False)):
            b2a_method_beats += 1
        elif bool(f.get("beats_b2_by_scope_only", False)):
            b2_scope_only_beats += 1

    distinct_projects = sorted({str(b["project"]) for b in qualifying_bugs})
    pre_req_bounds = int(phase1.get("pre_requested_written_bounds_delivered", 0))
    beats_b2a_overall = (b2a_method_beats >= 1) or (pre_req_bounds >= 1)

    return {
        "n_kernels_scored": len(set(str(k) for k in scored_ids)),
        "qualifying_confirmed_bugs_missed_by_b1": len(qualifying_bugs),
        "distinct_projects_with_qualifying_bugs": distinct_projects,
        "n_distinct_projects": len(distinct_projects),
        "known_upstream_excluded": known_bugs,
        "unconfirmed_after_21d_excluded": unconfirmed_bugs,
        "b1_upstream_not_run_or_crash_excluded": b1_not_run_excluded,
        "b2a_win_by_method_count": b2a_method_beats,
        "b2_win_by_scope_only_count": b2_scope_only_beats,
        "pre_requested_written_bounds_delivered": pre_req_bounds,
        "strictly_beats_baseline2a": beats_b2a_overall,
    }


def score_commercial(comm: dict[str, Any]) -> dict[str, Any]:
    total_talks = int(comm.get("wtp_interviews_total", 0))
    budget_holders = int(comm.get("wtp_budget_holders", 0))
    signed_lois = int(comm.get("signed_lois", 0))
    paid_pilots = int(comm.get("paid_pilots", 0))
    formal_pricing_calls = int(comm.get("formal_pricing_calls", 0))
    free_ci_trials = int(comm.get("free_ci_trials", 0))

    commercial_commitments = signed_lois + paid_pilots + formal_pricing_calls
    commercial_pass = (total_talks >= 5) and (budget_holders >= 3) and (commercial_commitments >= 1)
    return {
        "wtp_interviews_total": total_talks,
        "wtp_budget_holders": budget_holders,
        "commercial_commitments": commercial_commitments,
        "commercial_pass": commercial_pass,
        "free_ci_trials": free_ci_trials,
        "oss_validation": free_ci_trials >= 1,
    }


def evaluate_audit(
    payload: dict[str, Any],
    sealed_manifest: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Execute the single exhaustive ordered decision rule (Rules 1–7)."""
    integrity = payload.get("integrity", {})

    # Rule 1: VOIDED_RUN (incl. D4 Arb vs MPFR oracle disagreement!)
    if (
        bool(integrity.get("voided", False))
        or bool(integrity.get("unlogged_post_a0_change", False))
        or bool(integrity.get("post_mining_tool_or_scoring_edit", False))
        or bool(integrity.get("oracle_arb_mpfr_disagreement", False))
    ):
        return {
            "rule_triggered": "Rule 1",
            "verdict": "VOIDED_RUN",
            "reason": "Voided: unlogged change, post-mining tool/scoring edit, or Arb-vs-MPFR oracle disagreement.",
        }

    # D8: Blinding DEFAULTS TO FALSE unless explicitly attested!
    blinded = bool(integrity.get("blinded", False)) and bool(integrity.get("curator_attestation_present", False))
    p0 = score_phase0(payload["phase0"], sealed_manifest=sealed_manifest)

    # Rule 2: INSUFFICIENT_EVIDENCE
    if p0["insufficient_evidence"]:
        return {
            "rule_triggered": "Rule 2",
            "verdict": "INSUFFICIENT_EVIDENCE",
            "max_allowed_outcome": "OSS_OR_BLOG_ONLY",
            "blinded": blinded,
            "phase0": p0,
            "reason": f"Fewer than {REQUIRED_BUG_PAIRS} unique bug pairs or {REQUIRED_CTRL_PAIRS} unique accepted controls.",
        }

    # Rule 3: STOP_PHASE0_FAIL
    if not p0["phase0_passed"]:
        return {
            "rule_triggered": "Rule 3",
            "verdict": "STOP_PHASE0_FAIL",
            "blinded": blinded,
            "phase0": p0,
            "reason": "Phase 0 failed detection (<8/10), control FP (>0/5), or warm CI speed budget (>60s/dtype).",
        }

    p1 = score_phase1(payload["phase1"])
    comm = score_commercial(payload.get("commercial", {}))

    # Rule 4: KILL_STANDALONE_PRODUCT
    if p1["qualifying_confirmed_bugs_missed_by_b1"] == 0:
        return {
            "rule_triggered": "Rule 4",
            "verdict": "KILL_STANDALONE_PRODUCT",
            "blinded": blinded,
            "phase0": p0,
            "phase1": p1,
            "commercial": comm,
            "reason": "0 newly discovered, maintainer-confirmed bugs missed by Baseline 1 across all 12 unique kernels.",
        }

    # Rule 5: OSS_OR_BLOG_ONLY (tied Baseline 2a float64)
    if not p1["strictly_beats_baseline2a"]:
        return {
            "rule_triggered": "Rule 5",
            "verdict": "OSS_OR_BLOG_ONLY",
            "blinded": blinded,
            "phase0": p0,
            "phase1": p1,
            "commercial": comm,
            "reason": "Tied Baseline 2a (equal_scope_float64) on every confirmed bug with 0 pre-requested written bounds.",
        }

    # Rule 6: ADVANCE_COMMERCIAL_PRODUCT (requires attested blinding!)
    if (
        blinded
        and p1["qualifying_confirmed_bugs_missed_by_b1"] >= 2
        and p1["n_distinct_projects"] >= 2
        and p1["strictly_beats_baseline2a"]
        and comm["commercial_pass"]
    ):
        return {
            "rule_triggered": "Rule 6",
            "verdict": "ADVANCE_COMMERCIAL_PRODUCT",
            "blinded": blinded,
            "phase0": p0,
            "phase1": p1,
            "commercial": comm,
            "reason": "Blinded Phase 0 passed, >=2 confirmed bugs across >=2 projects missed by B1, beat B2a, and commercial WTP gate passed.",
        }

    # Rule 7: Catch-All -> OSS_OR_BLOG_ONLY
    sub = []
    if not blinded:
        sub.append("unblinded or missing curator attestation (capped at OSS_OR_BLOG_ONLY)")
    if p1["qualifying_confirmed_bugs_missed_by_b1"] < 2 or p1["n_distinct_projects"] < 2:
        sub.append("fewer than 2 confirmed bugs across 2 distinct projects")
    if not comm["commercial_pass"]:
        sub.append("commercial WTP gate not met (free CI trial logged separately as OSS_VALIDATION)")

    return {
        "rule_triggered": "Rule 7",
        "verdict": "OSS_OR_BLOG_ONLY",
        "blinded": blinded,
        "phase0": p0,
        "phase1": p1,
        "commercial": comm,
        "reason": "Catch-all (Rule 7): " + "; ".join(sub) + ".",
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Score frozen eml-certify audit JSON (Rules 1-7, Commit A2).")
    ap.add_argument("input_json", type=Path)
    ap.add_argument("--manifest", type=Path, default=None, help="Optional Commit B sealed_phase0_manifest.json.")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    payload = json.loads(args.input_json.read_text())
    manifest = json.loads(args.manifest.read_text()) if args.manifest is not None else None
    verdict = evaluate_audit(payload, sealed_manifest=manifest)
    txt = json.dumps(verdict, indent=2) + "\n"
    if args.out is not None:
        args.out.write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
