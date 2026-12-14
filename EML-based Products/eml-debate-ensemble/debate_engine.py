#!/usr/bin/env python3
"""EML Multi-Agent Adversarial Debate & Falsification-Weighted Ensemble Engine.

Implements Rung-5 falsification-weighted credibility scoring, hard veto rules
for PROVED_LEAN4 / CERTIFIED_ARB_256B counterexample witnesses, 256-bit
python-flint Arb oracle verification, regime-gated residual-corrected function
ensembles, multi-hardware chip architecture Pareto routing, and CLI JSON
ingestion for live multi-agent Round-2 and Round-3 debates.
"""

from __future__ import annotations

from collections import Counter
import argparse
import glob
import json
import math
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

import flint
import numpy as np

# ---------------------------------------------------------------------------
# Epistemic Grades & Attack Types (aligned with TRUST_BOUNDARY.md & SKILL.md)
# ---------------------------------------------------------------------------

EPISTEMIC_PRIOR: Dict[str, float] = {
    "PROVED_LEAN4": 1.00,
    "CERTIFIED_ARB_256B": 0.92,
    "VERIFIED_EXACT_CLIFFORD": 0.85,
    "BOUNDED_FINITE_CHECK": 0.65,
    "OPTIMIZED_EMPIRICAL_FLOAT": 0.50,
    "EMPIRICAL_BENCHMARK": 0.45,
    "ANALYTICAL_HARDWARE_MODEL": 0.40,
    "UNVERIFIED_PROSE": 0.10,
}

HARD_VETO_GRADES = frozenset({"PROVED_LEAN4", "CERTIFIED_ARB_256B"})

ATTACK_TYPES = frozenset(
    {
        "POLE_SINGULARITY",
        "THERMAL_DRIFT",
        "ADC_CONVERSION_WALL",
        "NOISE_INFLATION",
        "DYNAMIC_RANGE_OVERFLOW",
        "CONSERVATION_DRIFT",
        "GRADE_OVERCLAIM",
    }
)


def epistemic_weight(grade: str) -> float:
    """Return numeric epistemic prior g_epistemic(grade)."""
    if not grade:
        return EPISTEMIC_PRIOR["UNVERIFIED_PROSE"]
    normalized = grade.strip().upper()
    if normalized in EPISTEMIC_PRIOR:
        return EPISTEMIC_PRIOR[normalized]
    # Handle composite grades like "CERTIFIED_ARB_256B + EMPIRICAL_BENCHMARK"
    parts = [p.strip() for p in normalized.replace("|", "+").split("+")]
    matched = [EPISTEMIC_PRIOR[p] for p in parts if p in EPISTEMIC_PRIOR]
    if matched:
        return max(matched)
    return EPISTEMIC_PRIOR["UNVERIFIED_PROSE"]


# ---------------------------------------------------------------------------
# 256-bit python-flint Arb Oracle Utilities
# ---------------------------------------------------------------------------


def arb_eval_256(fn_arb: Callable[[Any], Any], x: float, prec: int = 256) -> Tuple[float, float]:
    """Evaluate fn_arb(arb(x)) at `prec`-bit precision, returning (midpoint_f64, radius_f64)."""
    old_prec = flint.ctx.prec
    try:
        flint.ctx.prec = prec
        ax = flint.arb(float(x))
        res = fn_arb(ax)
        if not isinstance(res, flint.arb):
            res = flint.arb(res)
        mid = float(res.mid())
        rad = float(res.rad())
        return mid, rad
    finally:
        flint.ctx.prec = old_prec


def arb_defect_256(
    fn_arb: Callable[[Any], Any], x: float, predicted: float, prec: int = 256
) -> Tuple[float, float, float]:
    """Return (certified_upper_defect, ref_mid, ref_rad) comparing `predicted` to 256-bit Arb oracle."""
    old_prec = flint.ctx.prec
    try:
        flint.ctx.prec = prec
        ax = flint.arb(float(x))
        ref = fn_arb(ax)
        if not isinstance(ref, flint.arb):
            ref = flint.arb(ref)
        ref_mid = float(ref.mid())
        ref_rad = float(ref.rad())
        if not math.isfinite(predicted):
            return float("inf"), ref_mid, ref_rad
        diff = abs(flint.arb(float(predicted)) - ref)
        upper_err = math.nextafter(float(diff.upper()), math.inf)
        return upper_err, ref_mid, ref_rad
    finally:
        flint.ctx.prec = old_prec


# ---------------------------------------------------------------------------
# Core Data Structures & Debate Ledger
# ---------------------------------------------------------------------------


@dataclass
class AgentProposal:
    """An executable or quantitative proposal submitted by an AI agent."""

    agent_id: str
    model_family: str  # e.g., "claude", "codex", "gemini-neon"
    domain: str
    epistemic_grade: str
    claims: Dict[str, Any] = field(default_factory=dict)
    assumptions: List[str] = field(default_factory=list)
    operating_domain: Dict[str, Any] = field(default_factory=dict)
    predictor: Optional[Callable[[float], float]] = field(default=None, repr=False)
    ppa_model: Optional[Callable[[Any], Dict[str, Any]]] = field(default=None, repr=False)
    cost_per_eval: float = 1.0
    consensus_group: Optional[str] = None

    def get_predictor(self) -> Optional[Callable[[float], float]]:
        if self.predictor is not None:
            return self.predictor
        cand = self.claims.get("predictor")
        return cand if callable(cand) else None

    def get_ppa_model(self) -> Optional[Callable[[Any], Dict[str, Any]]]:
        if self.ppa_model is not None:
            return self.ppa_model
        cand = self.claims.get("ppa_model")
        return cand if callable(cand) else None

    def to_dict(self) -> Dict[str, Any]:
        serializable_claims = {
            k: v for k, v in self.claims.items() if not callable(v)
        }
        return {
            "agent_id": self.agent_id,
            "model_family": self.model_family,
            "domain": self.domain,
            "epistemic_grade": self.epistemic_grade,
            "claims": serializable_claims,
            "assumptions": list(self.assumptions),
            "operating_domain": dict(self.operating_domain),
            "cost_per_eval": self.cost_per_eval,
            "consensus_group": self.consensus_group,
        }


@dataclass
class CounterArgument:
    """An adversarial counterargument / falsification witness attacking a proposal."""

    challenger_id: str
    challenger_family: str
    target_id: str
    claim_attacked: str
    attack_type: str
    witness_inputs: Any
    measured_defect: float
    tolerance: float
    falsified: bool
    patch_applied: bool = False
    verified: bool = True
    witness_grade: str = "CERTIFIED_ARB_256B"
    measured_defect_after_fix: Optional[float] = None
    notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        # Ensure JSON-safe finite representation for inf/nan if present
        for key in ("measured_defect", "tolerance", "measured_defect_after_fix"):
            val = d.get(key)
            if isinstance(val, float) and not math.isfinite(val):
                d[key] = str(val)
        return d


@dataclass
class DebateLedger:
    """Append-only structured ledger of proposals, counterarguments, and verdicts."""

    debate_id: str
    proposals: List[AgentProposal] = field(default_factory=list)
    counterarguments: List[CounterArgument] = field(default_factory=list)
    verdict: Optional[Dict[str, Any]] = None

    def add_proposal(self, proposal: AgentProposal) -> None:
        self.proposals.append(proposal)

    def add_counterargument(self, ca: CounterArgument) -> None:
        self.counterarguments.append(ca)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "debate_id": self.debate_id,
            "proposals": [p.to_dict() for p in self.proposals],
            "counterarguments": [c.to_dict() for c in self.counterarguments],
            "verdict": self.verdict,
        }


# ---------------------------------------------------------------------------
# Rung-5 Falsification-Weighted Credibility & Veto Scorer
# ---------------------------------------------------------------------------


def naive_majority_vote(proposals: Sequence[AgentProposal]) -> Dict[str, Any]:
    """Baseline Rung-4 naive majority voting (equal weight per agent, ignoring falsifications).

    Groups proposals by `consensus_group` (falling back to `claims.get("position")`
    or `agent_id`) and selects the largest vote bloc.
    """
    if not proposals:
        return {"winner_group": None, "winner_agents": [], "vote_counts": {}, "shares": {}}

    counts: Dict[str, int] = {}
    members: Dict[str, List[str]] = {}
    for p in proposals:
        group = (
            p.consensus_group
            or str(p.claims.get("position", ""))
            or p.agent_id
        )
        counts[group] = counts.get(group, 0) + 1
        members.setdefault(group, []).append(p.agent_id)

    total = len(proposals)
    winner_group = max(counts.keys(), key=lambda g: counts[g])
    shares = {g: c / total for g, c in counts.items()}
    return {
        "winner_group": winner_group,
        "winner_agents": members[winner_group],
        "vote_counts": counts,
        "shares": shares,
    }


@dataclass(frozen=True)
class WitnessEvidence:
    """Independent evaluator result. A deficit must be a lower bound to veto."""
    defect: float
    tolerance: float
    grade: str
    repaired: bool = False


WitnessVerifier = Callable[[AgentProposal, CounterArgument], Optional[WitnessEvidence]]


def rung5_falsification_weighted_score(
    proposal: AgentProposal,
    counterarguments: Sequence[CounterArgument],
    *,
    alpha: float = 1.0,
    kappa: float = 12.0,
    patch_relief: float = 0.85,
    verify_witness: Optional[WitnessVerifier] = None,
) -> Dict[str, Any]:
    """Compute Rung-5 falsification-weighted credibility score with hard-veto penalty.

    w_i = g_epistemic(i)
          * exp(-alpha * sum_{c verified} ln(1 + defect_eff / tol))
          * exp(-kappa * V_i)

    where V_i counts unpatched verified falsifications backed by PROVED_LEAN4 or
    CERTIFIED_ARB_256B witnesses (hard veto: mu_eff = mu * exp(-kappa * V)).
    """
    g_ep = epistemic_weight(proposal.epistemic_grade)
    relevant = [c for c in counterarguments if c.target_id == proposal.agent_id]

    log_penalty_sum = 0.0
    hard_veto_count = 0
    unpatched_falsifications = 0
    patched_falsifications = 0
    cross_family_attacks = 0
    same_family_attacks = 0

    penalties = {}
    veto_families = set()
    unconfirmed = 0
    for c in relevant:
        family = c.challenger_family.strip().casefold()
        if family == proposal.model_family.strip().casefold():
            same_family_attacks += 1
        else:
            cross_family_attacks += 1

        evidence = verify_witness(proposal, c) if verify_witness else None
        if (evidence is None or math.isnan(evidence.defect) or evidence.defect < 0
                or not math.isfinite(evidence.tolerance) or evidence.tolerance < 0):
            unconfirmed += 1
            continue
        if evidence.defect <= evidence.tolerance:
            patched_falsifications += int(evidence.repaired)
            continue
        unpatched_falsifications += 1
        ratio = min(evidence.defect / max(evidence.tolerance, 1e-300), 1e12)
        penalties[family] = max(penalties.get(family, 0), math.log1p(ratio))
        if evidence.grade in HARD_VETO_GRADES:
            veto_families.add(family)

    log_penalty_sum = sum(penalties.values())
    hard_veto_count = len(veto_families)
    defect_factor = math.exp(-alpha * log_penalty_sum)
    veto_factor = math.exp(-kappa * hard_veto_count)
    weight = g_ep * defect_factor * veto_factor

    return {
        "agent_id": proposal.agent_id,
        "model_family": proposal.model_family,
        "epistemic_grade": proposal.epistemic_grade,
        "g_epistemic": g_ep,
        "log_penalty_sum": log_penalty_sum,
        "defect_factor": defect_factor,
        "hard_veto_count": hard_veto_count,
        "veto_factor": veto_factor,
        "raw_weight": weight,
        "unpatched_falsifications": unpatched_falsifications,
        "patched_falsifications": patched_falsifications,
        "hard_vetoed": hard_veto_count > 0,
        "cross_family_attacks": cross_family_attacks,
        "same_family_attacks": same_family_attacks,
        "total_counterarguments": len(relevant),
        "unconfirmed_counterarguments": unconfirmed,
    }


def adjudicate_debate(
    proposals: Sequence[AgentProposal],
    counterarguments: Sequence[CounterArgument],
    *,
    alpha: float = 1.0,
    kappa: float = 12.0,
    patch_relief: float = 0.85,
    verify_witness: Optional[WitnessVerifier] = None,
) -> Dict[str, Any]:
    """Adjudicate a multi-agent debate comparing naive majority voting vs Rung-5 scoring."""
    naive = naive_majority_vote(proposals)
    scores = [
        rung5_falsification_weighted_score(
            p,
            counterarguments,
            alpha=alpha,
            kappa=kappa,
            patch_relief=patch_relief,
            verify_witness=verify_witness,
        )
        for p in proposals
    ]

    if len({p.agent_id for p in proposals}) != len(proposals):
        raise ValueError("proposal IDs must be unique")
    families = Counter(p.model_family.strip().casefold() for p in proposals)
    for s in scores:
        s["diversity_weight"] = s["raw_weight"] / families[s["model_family"].strip().casefold()]
    total_weight = sum(s["diversity_weight"] for s in scores)
    for s in scores:
        s["normalized_weight"] = (
            s["diversity_weight"] / total_weight if total_weight > 0.0 else 0.0
        )

    ranked = sorted(scores, key=lambda s: s["raw_weight"], reverse=True)
    survivors = [s["agent_id"] for s in ranked if not s["hard_vetoed"] and s["unpatched_falsifications"] == 0]
    vetoed = [s["agent_id"] for s in ranked if s["hard_vetoed"]]

    # Aggregate Rung-5 weight by consensus_group to compare directly with naive majority
    group_weights: Dict[str, float] = {}
    id_to_group = {
        p.agent_id: (p.consensus_group or str(p.claims.get("position", "")) or p.agent_id)
        for p in proposals
    }
    for s in scores:
        grp = id_to_group[s["agent_id"]]
        group_weights[grp] = group_weights.get(grp, 0.0) + s["normalized_weight"]

    rung5_winner_group = (
        max(group_weights.keys(), key=lambda g: group_weights[g])
        if group_weights
        else None
    )
    rung5_winner_agent = ranked[0]["agent_id"] if ranked else None

    naive_picked_falsified = False
    if naive["winner_agents"]:
        score_by_id = {s["agent_id"]: s for s in scores}
        naive_picked_falsified = any(
            score_by_id[aid]["unpatched_falsifications"] > 0
            for aid in naive["winner_agents"]
            if aid in score_by_id
        )

    return {
        "naive_majority": naive,
        "rung5_winner_agent": rung5_winner_agent,
        "rung5_winner_group": rung5_winner_group,
        "rung5_group_weights": group_weights,
        "naive_majority_picked_falsified": naive_picked_falsified,
        "rung5_overturned_naive_majority": (
            naive["winner_group"] != rung5_winner_group
        ),
        "survivors": survivors,
        "hard_vetoed": vetoed,
        "scores": ranked,
    }


# ---------------------------------------------------------------------------
# Regime-Gated & Residual-Corrected Ensemble Model (Function / PDE Mode)
# ---------------------------------------------------------------------------


@dataclass
class RegimeGate:
    """One interval bin in the synthesized domain-gated ensemble."""

    x_low: float
    x_high: float
    primary_agent_id: str
    fallback_agent_id: str
    residual_poly_coeffs: List[float] = field(default_factory=list)
    bin_center: float = 0.0
    bin_half_width: float = 1.0
    primary_cal_error: float = 0.0
    magnitude_limit: float = math.inf
    gated_out_agents: List[str] = field(default_factory=list)


def _safe_eval_predictor(fn: Callable[[float], float], x: float) -> float:
    try:
        val = float(fn(x))
        return val
    except Exception:
        return float("nan")


def _estimate_local_slope(fn: Callable[[float], float], x: float, h: Optional[float] = None) -> float:
    if h is None:
        h = max(1e-7 * max(1.0, abs(x)), 1e-9)
    y_mid = _safe_eval_predictor(fn, x)
    y_plus = _safe_eval_predictor(fn, x + h)
    y_minus = _safe_eval_predictor(fn, x - h)
    if not (math.isfinite(y_mid) and math.isfinite(y_plus) and math.isfinite(y_minus)):
        return float("inf")
    return max(abs(y_plus - y_mid) / h, abs(y_mid - y_minus) / h)


def compute_energy_accuracy_pareto_area(
    points: Sequence[Tuple[float, float]],
    ref_error: float = 1e2,
    ref_cost: float = 100.0,
) -> float:
    """Compute 2D Pareto hypervolume area in (accuracy_score, efficiency_score) space.

    Each point is (l_inf_error, mean_cost). Higher accuracy_score = -log10(max(err, 1e-16))
    relative to -log10(ref_error), and efficiency_score = max(0, ref_cost - cost).
    Returns the dominated hypervolume area above the reference corner (0, 0).
    """
    ref_acc = -math.log10(max(ref_error, 1e-16))
    transformed: List[Tuple[float, float]] = []
    for err, cost in points:
        if not math.isfinite(err) or not math.isfinite(cost):
            continue
        acc = max(0.0, (-math.log10(max(err, 1e-16))) - ref_acc)
        eff = max(0.0, ref_cost - cost)
        if acc > 0.0 and eff > 0.0:
            transformed.append((acc, eff))

    if not transformed:
        return 0.0

    # Sort by accuracy descending and sweep to compute exact 2D hypervolume
    transformed.sort(key=lambda t: (-t[0], -t[1]))
    area = 0.0
    max_eff = 0.0
    for acc, eff in transformed:
        if eff > max_eff:
            area += acc * (eff - max_eff)
            max_eff = eff
    return area


class FalsificationEnsembleModel:
    """Regime-gated & residual-corrected ensemble synthesized via adversarial falsification."""

    def __init__(
        self,
        proposals: Sequence[AgentProposal],
        *,
        arb_oracle: Optional[Callable[[Any], Any]] = None,
        float_oracle: Optional[Callable[[float], float]] = None,
        tolerance: float = 1e-6,
        pole_slope_threshold: float = 1e4,
        n_regimes: int = 8,
        log_spaced_regimes: bool = False,
        enable_residual_correction: bool = True,
        residual_degree: int = 2,
    ) -> None:
        self.proposals = list(proposals)
        self.proposal_map = {p.agent_id: p for p in self.proposals}
        self.arb_oracle = arb_oracle
        self.float_oracle = float_oracle
        self.tolerance = float(tolerance)
        if not math.isfinite(self.tolerance) or self.tolerance < 0:
            raise ValueError("expected a finite nonnegative tolerance")
        self.pole_slope_threshold = float(pole_slope_threshold)
        self.n_regimes = max(1, int(n_regimes))
        self.log_spaced_regimes = bool(log_spaced_regimes)
        self.enable_residual_correction = bool(enable_residual_correction)
        self.residual_degree = int(residual_degree)

        self.counterarguments: List[CounterArgument] = []
        self.adjudication: Optional[Dict[str, Any]] = None
        self.regimes: List[RegimeGate] = []
        self.falsification_boundaries: Dict[str, Dict[str, Any]] = {}
        self._fitted = False

    def _oracle_value_and_defect(self, x: float, y_pred: float) -> Tuple[float, float, float]:
        if self.arb_oracle is not None:
            return arb_defect_256(self.arb_oracle, x, y_pred, prec=256)
        if self.float_oracle is not None:
            ref = float(self.float_oracle(x))
            err = abs(y_pred - ref) if math.isfinite(y_pred) else float("inf")
            return err, ref, 0.0
        raise ValueError("Either arb_oracle or float_oracle must be provided.")

    def mine_counterexamples(
        self, probe_grid: Sequence[float]
    ) -> Tuple[List[CounterArgument], Dict[str, np.ndarray], np.ndarray]:
        """Run adversarial counterexample mining across all proposals on `probe_grid`."""
        xs = np.asarray(probe_grid, dtype=float)
        ref_vals = np.empty(len(xs), dtype=float)
        ref_rads = np.empty(len(xs), dtype=float)

        for idx, x in enumerate(xs):
            if self.arb_oracle is not None:
                mid, rad = arb_eval_256(self.arb_oracle, float(x), prec=256)
                ref_vals[idx] = mid
                ref_rads[idx] = rad
            elif self.float_oracle is not None:
                ref_vals[idx] = float(self.float_oracle(float(x)))
                ref_rads[idx] = 0.0
            else:
                raise ValueError("Oracle required for counterexample mining.")

        defects_by_agent: Dict[str, np.ndarray] = {}
        slopes_by_agent: Dict[str, np.ndarray] = {}
        mined: List[CounterArgument] = []

        for p in self.proposals:
            fn = p.get_predictor()
            if fn is None:
                continue
            errs = np.empty(len(xs), dtype=float)
            slopes = np.empty(len(xs), dtype=float)
            for idx, x in enumerate(xs):
                xv = float(x)
                y = _safe_eval_predictor(fn, xv)
                if not math.isfinite(y):
                    errs[idx] = float("inf")
                    slopes[idx] = float("inf")
                else:
                    errs[idx] = abs(y - ref_vals[idx]) + ref_rads[idx]
                    slopes[idx] = _estimate_local_slope(fn, xv)

            defects_by_agent[p.agent_id] = errs
            slopes_by_agent[p.agent_id] = slopes

            safe_mask = np.isfinite(errs) & (errs <= self.tolerance) & (slopes <= self.pole_slope_threshold)
            worst_idx = int(np.argmax(np.where(np.isfinite(errs), errs, 1e300)))
            worst_x = float(xs[worst_idx])
            worst_err = float(errs[worst_idx])
            worst_slope = float(slopes[worst_idx])

            self.falsification_boundaries[p.agent_id] = {
                "safe_fraction": float(np.mean(safe_mask)),
                "worst_x": worst_x,
                "worst_defect": worst_err if math.isfinite(worst_err) else "inf",
                "max_slope": worst_slope if math.isfinite(worst_slope) else "inf",
                "safe_x_min": float(xs[safe_mask].min()) if np.any(safe_mask) else None,
                "safe_x_max": float(xs[safe_mask].max()) if np.any(safe_mask) else None,
            }

            if worst_err > self.tolerance or not math.isfinite(worst_err):
                # Re-verify worst witness at full 256-bit Arb precision if available
                y_witness = _safe_eval_predictor(fn, worst_x)
                cert_err, _, _ = self._oracle_value_and_defect(worst_x, y_witness)
                if not math.isfinite(cert_err) or worst_slope > self.pole_slope_threshold:
                    attack_type = "POLE_SINGULARITY"
                elif abs(worst_x) > 100.0 or (abs(worst_x) > 0 and abs(worst_x) < 1e-2):
                    attack_type = "DYNAMIC_RANGE_OVERFLOW"
                else:
                    attack_type = "CONSERVATION_DRIFT"

                # Attribute counterargument to a cross-family challenger if one exists
                challenger = next(
                    (
                        other
                        for other in self.proposals
                        if other.model_family.lower() != p.model_family.lower()
                    ),
                    None,
                )
                challenger_id = challenger.agent_id if challenger else "arb-oracle-256b"
                challenger_family = challenger.model_family if challenger else "formal-oracle"

                mined.append(
                    CounterArgument(
                        challenger_id=challenger_id,
                        challenger_family=challenger_family,
                        target_id=p.agent_id,
                        claim_attacked=f"L_inf_error <= {self.tolerance:.2e} over probe domain",
                        attack_type=attack_type,
                        witness_inputs={"x": worst_x},
                        measured_defect=cert_err,
                        tolerance=self.tolerance,
                        falsified=True,
                        patch_applied=False,
                        verified=True,
                        witness_grade="CERTIFIED_ARB_256B" if self.arb_oracle is not None else "BOUNDED_FINITE_CHECK",
                        notes=f"Auto-mined worst witness at x={worst_x:.6g} (slope={worst_slope:.3e})",
                    )
                )

        self._calibration_domain = float(xs.min()), float(xs.max())
        verified = []
        for claim in mined:
            evidence = self.verify_witness(self.proposal_map[claim.target_id], claim)
            if evidence is not None and evidence.defect > evidence.tolerance:
                claim.measured_defect = evidence.defect
                verified.append(claim)
        mined = verified
        self.counterarguments = mined
        return mined, defects_by_agent, ref_vals

    def verify_witness(self, proposal, claim):
        """Replay the target and the configured oracle at the submitted input."""
        inputs = claim.witness_inputs
        fn = proposal.get_predictor()
        if fn is None or not isinstance(inputs, dict):
            return None
        x = _parse_float(inputs.get("x"), math.nan)
        if not math.isfinite(x) or not self._calibration_domain[0] <= x <= self._calibration_domain[1]:
            return None
        y = _safe_eval_predictor(fn, x)
        if self.arb_oracle is not None:
            with flint.ctx.workprec(256):
                ref = flint.arb(self.arb_oracle(flint.arb(x)))
                if not ref.is_finite():
                    return None
                defect = (max(0., math.nextafter(float(abs(flint.arb(y)-ref).lower()), -math.inf))
                          if math.isfinite(y) else math.inf)
            return WitnessEvidence(defect, self.tolerance, "CERTIFIED_ARB_256B")
        ref = float(self.float_oracle(x))
        if not math.isfinite(ref):
            return None
        return WitnessEvidence(abs(y-ref) if math.isfinite(y) else math.inf,
                               self.tolerance, "BOUNDED_FINITE_CHECK")

    def fit(self, calibration_grid: Sequence[float]) -> Dict[str, Any]:
        """Mine counterexamples, adjudicate via Rung-5, and synthesize regime gates."""
        xs = np.sort(np.asarray(calibration_grid, dtype=float))
        if xs.ndim != 1 or xs.size == 0 or not np.isfinite(xs).all():
            raise ValueError("expected finite calibration points")
        self._calibration_domain = float(xs[0]), float(xs[-1])
        mined, defects_by_agent, ref_vals = self.mine_counterexamples(xs)
        if not np.isfinite(ref_vals).all():
            raise ValueError("nonfinite calibration oracle")
        self.adjudication = adjudicate_debate(self.proposals, mined, verify_witness=self.verify_witness)

        weight_by_id = {
            s["agent_id"]: s["raw_weight"] for s in self.adjudication["scores"]
        }

        if self.log_spaced_regimes and np.all(xs > 0):
            edges = np.geomspace(xs[0], xs[-1], self.n_regimes + 1)
        else:
            edges = np.linspace(xs[0], xs[-1], self.n_regimes + 1)

        regimes: List[RegimeGate] = []
        for i in range(self.n_regimes):
            lo, hi = float(edges[i]), float(edges[i + 1])
            if i == self.n_regimes - 1:
                mask = (xs >= lo) & (xs <= hi)
            else:
                mask = (xs >= lo) & (xs < hi)
            if not np.any(mask):
                continue

            x_bin = xs[mask]
            y_bin = ref_vals[mask]

            # Evaluate each model locally in this bin
            bin_stats: List[Tuple[str, float, float, float]] = []
            gated_out: List[str] = []
            for p in self.proposals:
                if p.agent_id not in defects_by_agent:
                    continue
                errs = defects_by_agent[p.agent_id][mask]
                max_err = float(np.max(errs)) if np.all(np.isfinite(errs)) else float("inf")
                if not math.isfinite(max_err) or max_err > max(self.tolerance * 100.0, 1e-2):
                    gated_out.append(p.agent_id)
                bin_stats.append((p.agent_id, max_err, p.cost_per_eval, weight_by_id.get(p.agent_id, 0.0)))

            # Fallback: safest (lowest local error, tie-break by Rung-5 weight)
            fallback_id = min(bin_stats, key=lambda t: (t[1], -t[3]))[0]

            # Primary: cheapest model that satisfies tolerance in this bin,
            # or else lowest local error model
            tol_candidates = [t for t in bin_stats if t[1] <= self.tolerance]
            if tol_candidates:
                primary_tuple = min(tol_candidates, key=lambda t: (t[2], t[1]))
            else:
                primary_tuple = min(bin_stats, key=lambda t: (t[1], t[2]))
            primary_id, primary_err = primary_tuple[0], primary_tuple[1]

            # Optional local residual polynomial correction to push error even lower
            coeffs: List[float] = []
            center = 0.5 * (lo + hi)
            half_w = max(0.5 * (hi - lo), 1e-12)
            if (
                self.enable_residual_correction
                and len(x_bin) >= self.residual_degree + 2
                and primary_err > 1e-14
                and math.isfinite(primary_err)
            ):
                fn = self.proposal_map[primary_id].get_predictor()
                if fn is not None:
                    preds = np.array([_safe_eval_predictor(fn, float(xv)) for xv in x_bin])
                    if np.all(np.isfinite(preds)):
                        resid = y_bin - preds
                        u = (x_bin - center) / half_w
                        deg = min(self.residual_degree, len(x_bin) - 1)
                        poly = np.polyfit(u, resid, deg)
                        corrected_err = float(np.max(np.abs(resid - np.polyval(poly, u))))
                        if corrected_err < primary_err * 0.9:
                            coeffs = [float(c) for c in poly]
                            primary_err = corrected_err

            regimes.append(
                RegimeGate(
                    x_low=lo,
                    x_high=hi,
                    primary_agent_id=primary_id,
                    fallback_agent_id=fallback_id,
                    residual_poly_coeffs=coeffs,
                    bin_center=center,
                    bin_half_width=half_w,
                    primary_cal_error=primary_err,
                    magnitude_limit=2 * max(1., float(np.max(np.abs(y_bin)))) + self.tolerance,
                    gated_out_agents=gated_out,
                )
            )

        self.regimes = regimes
        self._fitted = True
        return {
            "n_regimes": len(self.regimes),
            "n_counterarguments_mined": len(self.counterarguments),
            "adjudication": self.adjudication,
            "falsification_boundaries": self.falsification_boundaries,
        }

    def _select_regime(self, x: float) -> RegimeGate:
        if not self._fitted or not self.regimes:
            raise RuntimeError("FalsificationEnsembleModel must be fitted before prediction.")
        for gate in self.regimes:
            if gate.x_low <= x <= gate.x_high:
                return gate
        if x < self.regimes[0].x_low:
            return self.regimes[0]
        return self.regimes[-1]

    def predict_with_trace(self, x: float) -> Tuple[float, str, float, bool]:
        """Predict at `x`, returning (value, agent_used, eval_cost, escalated)."""
        if not math.isfinite(x):
            raise ValueError("nonfinite prediction input")
        gate = self._select_regime(x)
        order = dict.fromkeys([gate.primary_agent_id, gate.fallback_agent_id,
                               *(p.agent_id for p in self.proposals if p.agent_id not in gate.gated_out_agents)])
        cost = 0.
        # At a switch, test the chosen value against the oracle to detect a
        # finite jump that single-expert slope estimation cannot see.
        at_switch = any(abs(x-edge) <= 4*math.ulp(edge)
                        for edge in (gate.x_low,gate.x_high))
        for agent_id in order:
            p = self.proposal_map[agent_id]
            fn = p.get_predictor()
            if fn is None:
                continue
            cost += p.cost_per_eval
            y = _safe_eval_predictor(fn, x)
            if not math.isfinite(y) or abs(y)>gate.magnitude_limit:
                continue
            if _estimate_local_slope(fn, x)>self.pole_slope_threshold:
                continue
            if agent_id == gate.primary_agent_id and gate.residual_poly_coeffs:
                u = (x-gate.bin_center)/gate.bin_half_width
                corr = 0.
                for coeff in gate.residual_poly_coeffs:
                    corr = corr*u+coeff
                y += corr
                cost += .25*len(gate.residual_poly_coeffs)
            if not math.isfinite(y) or abs(y)>gate.magnitude_limit:
                continue
            if at_switch:
                defect, _, _ = self._oracle_value_and_defect(x,y)
                if not math.isfinite(defect) or defect > self.tolerance:
                    continue
            return y, agent_id, cost, agent_id != gate.primary_agent_id
        raise FloatingPointError(f"No admissible expert for x={x!r}")

    def predict(self, x: float) -> float:
        val, _, _, _ = self.predict_with_trace(x)
        return val

    def evaluate(self, test_grid: Sequence[float]) -> Dict[str, Any]:
        """Evaluate standalone models, naive ensembles, and FalsificationEnsembleModel on held-out grid."""
        xs = np.asarray(test_grid, dtype=float)
        ref_vals = np.empty(len(xs), dtype=float)
        ref_rads = np.empty(len(xs), dtype=float)
        for idx, x in enumerate(xs):
            if self.arb_oracle is not None:
                mid, rad = arb_eval_256(self.arb_oracle, float(x), prec=256)
                ref_vals[idx] = mid
                ref_rads[idx] = rad
            elif self.float_oracle is not None:
                ref_vals[idx] = float(self.float_oracle(float(x)))
                ref_rads[idx] = 0.0

        standalone_results: Dict[str, Dict[str, Any]] = {}
        all_preds: List[np.ndarray] = []
        all_costs: List[float] = []

        for p in self.proposals:
            fn = p.get_predictor()
            if fn is None:
                continue
            preds = np.array([_safe_eval_predictor(fn, float(x)) for x in xs], dtype=float)
            all_preds.append(preds)
            all_costs.append(p.cost_per_eval)
            errs = np.where(np.isfinite(preds), np.abs(preds - ref_vals) + ref_rads, float("inf"))
            l_inf = float(np.max(errs))
            rms = float(np.sqrt(np.mean(np.square(errs)))) if np.all(np.isfinite(errs)) else float("inf")
            standalone_results[p.agent_id] = {
                "model_family": p.model_family,
                "epistemic_grade": p.epistemic_grade,
                "l_inf_error": l_inf,
                "rms_error": rms,
                "mean_cost": p.cost_per_eval,
                "pareto_area": compute_energy_accuracy_pareto_area([(l_inf, p.cost_per_eval)]),
            }

        pred_matrix = np.vstack(all_preds)
        naive_mean_preds = np.mean(pred_matrix, axis=0)
        naive_median_preds = np.median(pred_matrix, axis=0)
        total_naive_cost = float(sum(all_costs))

        naive_mean_errs = np.where(
            np.isfinite(naive_mean_preds),
            np.abs(naive_mean_preds - ref_vals) + ref_rads,
            float("inf"),
        )
        naive_median_errs = np.where(
            np.isfinite(naive_median_preds),
            np.abs(naive_median_preds - ref_vals) + ref_rads,
            float("inf"),
        )

        ens_preds = np.empty(len(xs), dtype=float)
        ens_costs = np.empty(len(xs), dtype=float)
        escalations = 0
        for idx, x in enumerate(xs):
            y, _, cost, esc = self.predict_with_trace(float(x))
            ens_preds[idx] = y
            ens_costs[idx] = cost
            if esc:
                escalations += 1

        ens_errs = np.where(
            np.isfinite(ens_preds),
            np.abs(ens_preds - ref_vals) + ref_rads,
            float("inf"),
        )
        ens_l_inf = float(np.max(ens_errs))
        ens_rms = float(np.sqrt(np.mean(np.square(ens_errs)))) if np.all(np.isfinite(ens_errs)) else float("inf")
        ens_mean_cost = float(np.mean(ens_costs))

        best_standalone_l_inf = min(r["l_inf_error"] for r in standalone_results.values())
        best_standalone_pareto = max(r["pareto_area"] for r in standalone_results.values())
        ens_pareto = compute_energy_accuracy_pareto_area([(ens_l_inf, ens_mean_cost)])

        naive_mean_l_inf = float(np.max(naive_mean_errs))
        naive_median_l_inf = float(np.max(naive_median_errs))

        return {
            "n_test_points": int(len(xs)),
            "max_arb_oracle_radius": float(np.max(ref_rads)),
            "standalone_models": standalone_results,
            "naive_mean_ensemble": {
                "l_inf_error": naive_mean_l_inf,
                "rms_error": float(np.sqrt(np.mean(np.square(naive_mean_errs)))) if np.all(np.isfinite(naive_mean_errs)) else float("inf"),
                "mean_cost": total_naive_cost,
                "pareto_area": compute_energy_accuracy_pareto_area([(naive_mean_l_inf, total_naive_cost)]),
            },
            "naive_majority_median_ensemble": {
                "l_inf_error": naive_median_l_inf,
                "rms_error": float(np.sqrt(np.mean(np.square(naive_median_errs)))) if np.all(np.isfinite(naive_median_errs)) else float("inf"),
                "mean_cost": total_naive_cost,
                "pareto_area": compute_energy_accuracy_pareto_area([(naive_median_l_inf, total_naive_cost)]),
            },
            "falsification_ensemble": {
                "l_inf_error": ens_l_inf,
                "rms_error": ens_rms,
                "mean_cost": ens_mean_cost,
                "pareto_area": ens_pareto,
                "escalation_rate": escalations / max(len(xs), 1),
            },
            "beats_all_constituents_l_inf": ens_l_inf < best_standalone_l_inf,
            "beats_all_constituents_pareto_area": ens_pareto > best_standalone_pareto,
            "beats_naive_mean": ens_l_inf < naive_mean_l_inf,
            "beats_naive_median": ens_l_inf < naive_median_l_inf,
            "best_standalone_l_inf": best_standalone_l_inf,
        }


# ---------------------------------------------------------------------------
# Multi-Hardware Chip Architecture Pareto Router
# ---------------------------------------------------------------------------


@dataclass
class HardwareWorkload:
    """A workload corner in (precision_ENOB, latency_ns, power_budget_mW, cascade_depth)."""

    name: str
    precision_enob: float
    latency_ns_budget: float
    power_budget_mW: float
    cascade_depth: int
    temp_delta_K: float = 20.0
    ops_per_call: int = 16


def evaluate_hardware_on_workload(
    profile: Dict[str, Any], workload: HardwareWorkload
) -> Tuple[Dict[str, Any], List[CounterArgument]]:
    """Evaluate a hardware architecture profile against physical non-idealities on a workload."""
    arch_id = str(profile.get("proposal_id") or profile.get("agent_id") or profile.get("name", "unknown"))
    metrics = profile.get("metrics", profile)

    base_enob = float(metrics.get("enob_max", metrics.get("effective_enob", 8.0)))
    base_latency = float(metrics.get("latency_ns", 10.0))
    base_energy = float(metrics.get("energy_pJ_per_op", 10.0))
    base_power = float(metrics.get("power_mW", 10.0))
    max_depth = int(metrics.get("cascade_depth_max", 8))
    thermal_drift_lsb_per_K = float(metrics.get("thermal_drift_enob_per_K", 0.0))
    cascade_enob_loss = float(metrics.get("cascade_enob_loss_per_stage", 0.0))
    adc_wall_pJ = float(metrics.get("adc_conversion_pJ", 0.0))
    adc_latency_ns = float(metrics.get("adc_latency_ns", 0.0))

    # Hybrid escalation support (e.g., Proposal E: spike core + digital Arb-microcode)
    hybrid_esc = profile.get("hybrid_escalation")
    used_escalation = False
    if isinstance(hybrid_esc, dict):
        trigger_enob = float(hybrid_esc.get("trigger_enob", 10.0))
        trigger_depth = int(hybrid_esc.get("trigger_cascade_depth", 6))
        if workload.precision_enob > trigger_enob or workload.cascade_depth > trigger_depth:
            used_escalation = True
            base_enob = float(hybrid_esc.get("escalated_enob_max", 53.0))
            base_latency = float(hybrid_esc.get("escalated_latency_ns", base_latency * 4.0))
            base_energy = float(hybrid_esc.get("escalated_energy_pJ_per_op", base_energy * 8.0))
            base_power = float(hybrid_esc.get("escalated_power_mW", base_power * 3.0))
            max_depth = int(hybrid_esc.get("escalated_cascade_depth_max", 64))
            thermal_drift_lsb_per_K = 0.0
            cascade_enob_loss = 0.0
            adc_wall_pJ = 0.0
            adc_latency_ns = 0.0

    # Physical degradation laws
    thermal_loss = thermal_drift_lsb_per_K * workload.temp_delta_K
    cascade_loss = cascade_enob_loss * max(0, workload.cascade_depth - 1)
    effective_enob = max(0.0, base_enob - thermal_loss - cascade_loss)

    # Effective energy & latency including ADC/DAC conversion wall & cascade depth
    eff_energy_pJ_op = base_energy + adc_wall_pJ / max(workload.ops_per_call, 1)
    eff_latency_ns = base_latency * max(1, workload.cascade_depth) * 0.45 + adc_latency_ns
    eff_power_mW = base_power * (1.0 + 0.05 * max(0, workload.cascade_depth - 1))

    cas: List[CounterArgument] = []

    if effective_enob < workload.precision_enob:
        defect = workload.precision_enob - effective_enob
        attack = "THERMAL_DRIFT" if thermal_loss >= cascade_loss and thermal_loss > 0.1 else "NOISE_INFLATION"
        cas.append(
            CounterArgument(
                challenger_id="physics-wall-auditor",
                challenger_family="formal-oracle",
                target_id=arch_id,
                claim_attacked=f"{workload.name}: precision_ENOB >= {workload.precision_enob}",
                attack_type=attack,
                witness_inputs=asdict(workload),
                measured_defect=defect,
                tolerance=0.25,
                falsified=True,
                verified=True,
                witness_grade="ANALYTICAL_HARDWARE_MODEL",
                notes=f"Effective ENOB={effective_enob:.2f} (thermal_loss={thermal_loss:.2f}, cascade_loss={cascade_loss:.2f})",
            )
        )

    if workload.cascade_depth > max_depth:
        cas.append(
            CounterArgument(
                challenger_id="physics-wall-auditor",
                challenger_family="formal-oracle",
                target_id=arch_id,
                claim_attacked=f"{workload.name}: cascade_depth <= {max_depth}",
                attack_type="DYNAMIC_RANGE_OVERFLOW",
                witness_inputs=asdict(workload),
                measured_defect=float(workload.cascade_depth - max_depth),
                tolerance=0.0,
                falsified=True,
                verified=True,
                witness_grade="ANALYTICAL_HARDWARE_MODEL",
                notes=f"Nested exp/ln cascade depth {workload.cascade_depth} exceeds saturation ceiling {max_depth}",
            )
        )

    if eff_power_mW > workload.power_budget_mW:
        cas.append(
            CounterArgument(
                challenger_id="physics-wall-auditor",
                challenger_family="formal-oracle",
                target_id=arch_id,
                claim_attacked=f"{workload.name}: power <= {workload.power_budget_mW} mW",
                attack_type="ADC_CONVERSION_WALL" if adc_wall_pJ > 0 else "CONSERVATION_DRIFT",
                witness_inputs=asdict(workload),
                measured_defect=eff_power_mW - workload.power_budget_mW,
                tolerance=0.05 * workload.power_budget_mW,
                falsified=True,
                verified=True,
                witness_grade="BOUNDED_FINITE_CHECK",
                notes=f"Power {eff_power_mW:.2f} mW > budget {workload.power_budget_mW:.2f} mW",
            )
        )

    if eff_latency_ns > workload.latency_ns_budget:
        cas.append(
            CounterArgument(
                challenger_id="physics-wall-auditor",
                challenger_family="formal-oracle",
                target_id=arch_id,
                claim_attacked=f"{workload.name}: latency <= {workload.latency_ns_budget} ns",
                attack_type="ADC_CONVERSION_WALL" if adc_latency_ns > 0 else "CONSERVATION_DRIFT",
                witness_inputs=asdict(workload),
                measured_defect=eff_latency_ns - workload.latency_ns_budget,
                tolerance=0.05 * workload.latency_ns_budget,
                falsified=True,
                verified=True,
                witness_grade="BOUNDED_FINITE_CHECK",
                notes=f"Latency {eff_latency_ns:.2f} ns > budget {workload.latency_ns_budget:.2f} ns",
            )
        )

    feasible = len(cas) == 0
    edp = eff_energy_pJ_op * eff_latency_ns

    eval_dict = {
        "arch_id": arch_id,
        "workload": workload.name,
        "feasible": feasible,
        "effective_enob": effective_enob,
        "energy_pJ_per_op": eff_energy_pJ_op,
        "latency_ns": eff_latency_ns,
        "power_mW": eff_power_mW,
        "edp_pJ_ns": edp,
        "used_hybrid_escalation": used_escalation,
        "violations": [c.attack_type for c in cas],
    }
    return eval_dict, cas


def compute_pareto_frontier(
    items: Sequence[Dict[str, Any]],
    minimize_keys: Sequence[str],
    maximize_keys: Sequence[str] = (),
) -> List[Dict[str, Any]]:
    """Return the non-dominated Pareto frontier of `items`."""
    frontier: List[Dict[str, Any]] = []
    for i, a in enumerate(items):
        dominated = False
        for j, b in enumerate(items):
            if i == j:
                continue
            no_worse = all(b[k] <= a[k] for k in minimize_keys) and all(
                b[k] >= a[k] for k in maximize_keys
            )
            strictly_better = any(b[k] < a[k] for k in minimize_keys) or any(
                b[k] > a[k] for k in maximize_keys
            )
            if no_worse and strictly_better:
                dominated = True
                break
        if not dominated:
            frontier.append(a)
    return frontier


class HardwareParetoRouter:
    """Adversarial multi-hardware Pareto router across competing chip substrates."""

    def __init__(self, hardware_profiles: Sequence[Dict[str, Any]]) -> None:
        self.profiles = list(hardware_profiles)

    def route_workloads(
        self, workloads: Sequence[HardwareWorkload]
    ) -> Dict[str, Any]:
        """Stress-test all architectures across workloads and synthesize routing table."""
        all_cas: List[CounterArgument] = []
        per_arch_evals: Dict[str, List[Dict[str, Any]]] = {}
        routing_table: List[Dict[str, Any]] = []

        for wl in workloads:
            wl_evals: List[Dict[str, Any]] = []
            for prof in self.profiles:
                ev, cas = evaluate_hardware_on_workload(prof, wl)
                all_cas.extend(cas)
                per_arch_evals.setdefault(ev["arch_id"], []).append(ev)
                wl_evals.append(ev)

            feasible_evals = [e for e in wl_evals if e["feasible"]]
            if feasible_evals:
                winner = min(feasible_evals, key=lambda e: (e["edp_pJ_ns"], e["energy_pJ_per_op"]))
                routed_feasible = True
            else:
                # Least-violating fallback
                winner = min(wl_evals, key=lambda e: (len(e["violations"]), e["edp_pJ_ns"]))
                routed_feasible = False

            routing_table.append(
                {
                    "workload": wl.name,
                    "requirements": asdict(wl),
                    "routed_architecture": winner["arch_id"],
                    "feasible": routed_feasible,
                    "energy_pJ_per_op": winner["energy_pJ_per_op"],
                    "latency_ns": winner["latency_ns"],
                    "power_mW": winner["power_mW"],
                    "effective_enob": winner["effective_enob"],
                    "edp_pJ_ns": winner["edp_pJ_ns"],
                    "feasible_candidates": [e["arch_id"] for e in feasible_evals],
                }
            )

        # Aggregate standalone architecture summaries
        arch_summaries: List[Dict[str, Any]] = []
        for arch_id, evals in per_arch_evals.items():
            feas_rate = sum(1 for e in evals if e["feasible"]) / max(len(evals), 1)
            mean_energy = float(np.mean([e["energy_pJ_per_op"] for e in evals]))
            mean_latency = float(np.mean([e["latency_ns"] for e in evals]))
            mean_edp = float(np.mean([e["edp_pJ_ns"] for e in evals]))
            arch_summaries.append(
                {
                    "arch_id": arch_id,
                    "feasibility_coverage": feas_rate,
                    "mean_energy_pJ_per_op": mean_energy,
                    "mean_latency_ns": mean_latency,
                    "mean_edp_pJ_ns": mean_edp,
                    "n_violations": sum(len(e["violations"]) for e in evals),
                }
            )

        router_summary = {
            "arch_id": "HETEROGENEOUS_ENSEMBLE_ROUTER",
            "feasibility_coverage": sum(1 for r in routing_table if r["feasible"]) / max(len(routing_table), 1),
            "mean_energy_pJ_per_op": float(np.mean([r["energy_pJ_per_op"] for r in routing_table])),
            "mean_latency_ns": float(np.mean([r["latency_ns"] for r in routing_table])),
            "mean_edp_pJ_ns": float(np.mean([r["edp_pJ_ns"] for r in routing_table])),
            "n_violations": sum(0 if r["feasible"] else 1 for r in routing_table),
        }

        all_for_pareto = arch_summaries + [router_summary]
        pareto_frontier = compute_pareto_frontier(
            all_for_pareto,
            minimize_keys=("mean_energy_pJ_per_op", "mean_latency_ns"),
            maximize_keys=("feasibility_coverage",),
        )

        # Check whether router dominates or strictly beats every monolithic architecture
        max_standalone_cov = max((a["feasibility_coverage"] for a in arch_summaries), default=0.0)
        min_standalone_edp = min((a["mean_edp_pJ_ns"] for a in arch_summaries), default=float("inf"))

        return {
            "routing_table": routing_table,
            "standalone_architectures": arch_summaries,
            "ensemble_router": router_summary,
            "pareto_frontier_ids": [p["arch_id"] for p in pareto_frontier],
            "router_on_pareto_frontier": any(
                p["arch_id"] == "HETEROGENEOUS_ENSEMBLE_ROUTER" for p in pareto_frontier
            ),
            "router_beats_all_standalone_coverage_or_edp": (
                router_summary["feasibility_coverage"] >= max_standalone_cov
                and router_summary["mean_edp_pJ_ns"] <= min_standalone_edp
            ),
            "counterarguments": [c.to_dict() for c in all_cas],
        }


# ---------------------------------------------------------------------------
# JSON Ingestion for Live Multi-Agent Debates (Round 2 & Round 3 + Hardware)
# ---------------------------------------------------------------------------


def _parse_float(val: Any, default: float = 0.0) -> float:
    try:
        value = float(val)
    except (TypeError, ValueError, OverflowError):
        return default
    return value if math.isfinite(value) else default


def _mapping(value):
    return value if isinstance(value, dict) else {}


def _records(value):
    if isinstance(value, dict):
        return [value]
    return [v for v in value if isinstance(v, dict)] if isinstance(value, list) else []


def _strings(value):
    if isinstance(value, str):
        return [value]
    return [str(v) for v in value] if isinstance(value, list) else []


def _ingest_round2_audit(
    data: Dict[str, Any],
    proposals: Dict[str, AgentProposal],
    counterarguments: List[CounterArgument],
) -> None:
    auditor_id = str(data.get("auditor_agent", "unknown-auditor"))
    auditor_family = str(data.get("auditor_model_family", "unknown"))
    target_id = str(data.get("target_product", data.get("target_id", "unknown-target")))
    target_family = str(data.get("target_author_family", "unknown"))

    if target_id not in proposals:
        proposals[target_id] = AgentProposal(
            agent_id=target_id,
            model_family=target_family,
            domain=str(data.get("domain", target_id)),
            epistemic_grade=str(data.get("target_epistemic_grade", "EMPIRICAL_BENCHMARK")),
            claims={"source": "inferred_from_round2_audit"},
        )

    for raw_ca in _records(data.get("counterarguments")):
        verdict = str(raw_ca.get("verdict", "")).upper()
        defect_before = _parse_float(raw_ca.get("measured_defect_before", raw_ca.get("measured_defect", 0.0)))
        defect_after_raw = raw_ca.get("measured_defect_after_fix")
        defect_after = _parse_float(defect_after_raw) if defect_after_raw is not None else None
        tol = _parse_float(raw_ca.get("tolerance", 1e-3), default=1e-3)

        if "falsified" in raw_ca:
            falsified = bool(raw_ca["falsified"])
        else:
            falsified = "FALSIFIED" in verdict or "SCOPE_NARROWED" in verdict or (defect_before > tol and "SURVIVED" not in verdict)

        if "patch_applied" in raw_ca:
            patch_applied = bool(raw_ca["patch_applied"])
        else:
            patch_applied = "FIXED" in verdict or (defect_after is not None and defect_after <= tol)

        attack_type = str(raw_ca.get("attack_type", "CONSERVATION_DRIFT")).upper()
        if attack_type not in ATTACK_TYPES:
            attack_type = "CONSERVATION_DRIFT"

        counterarguments.append(
            CounterArgument(
                challenger_id=auditor_id,
                challenger_family=auditor_family,
                target_id=target_id,
                claim_attacked=str(raw_ca.get("claim_attacked", "unspecified")),
                attack_type=attack_type,
                witness_inputs=raw_ca.get("witness_inputs", raw_ca.get("executable_witness", "")),
                measured_defect=defect_before,
                tolerance=tol,
                falsified=falsified,
                patch_applied=patch_applied,
                verified=False,  # JSON records are submissions, not verification receipts.
                witness_grade=str(raw_ca.get("witness_grade", "CERTIFIED_ARB_256B")),
                measured_defect_after_fix=defect_after,
                notes=str(raw_ca.get("notes", verdict)),
            )
        )


def _ingest_hardware_profile(
    data: Dict[str, Any],
    proposals: Dict[str, AgentProposal],
    hardware_profiles: List[Dict[str, Any]],
) -> None:
    profiles_list: List[Dict[str, Any]] = []
    if _records(data.get("architectures")):
        profiles_list.extend(_records(data["architectures"]))
    elif _records(data.get("proposals")):
        profiles_list.extend(_records(data["proposals"]))
    else:
        profiles_list.append(data)

    for prof in profiles_list:
        if not isinstance(prof, dict):
            continue
        pid = str(prof.get("proposal_id") or prof.get("agent_id") or prof.get("name") or f"hw-{len(hardware_profiles)+1}")
        raw = _mapping(prof.get("metrics", prof.get("claims", prof)))
        required = ("energy_pJ_per_op", "latency_ns", "power_mW")
        numeric = {key: _parse_float(value, math.nan) for key, value in raw.items()}
        routable = all(math.isfinite(numeric.get(key, math.nan)) and numeric[key] > 0
                       for key in required) and any(numeric.get(key, 0)>0 for key in ("enob_max","effective_enob"))
        if routable:
            clean = {key:v for key,v in numeric.items() if math.isfinite(v)}
            hybrid = {key:val for key, raw_value in _mapping(prof.get("hybrid_escalation")).items()
                      if math.isfinite(val := _parse_float(raw_value, math.nan))}
            hardware_profiles.append({**prof, "proposal_id": pid, "metrics": clean,
                                      "hybrid_escalation": hybrid or None})
        if pid not in proposals or proposals[pid].claims.get("source") == "inferred_from_round2_audit":
            proposals[pid] = AgentProposal(
                agent_id=pid,
                model_family=str(prof.get("model_family", prof.get("author_family", "unknown"))),
                domain=str(prof.get("domain", "hardware-architecture")),
                epistemic_grade=str(prof.get("epistemic_grade", "ANALYTICAL_HARDWARE_MODEL")),
                claims=_mapping(prof.get("metrics", prof.get("claims"))),
                assumptions=_strings(prof.get("assumptions", prof.get("limitations"))),
                operating_domain=_mapping(prof.get("operating_domain")),
                cost_per_eval=_parse_float(
                    raw.get("energy_pJ_per_op", 1.0), default=1.0
                ),
                consensus_group=str(prof.get("architecture_family", pid)),
            )


def _ingest_generic_debate_file(
    data: Dict[str, Any],
    proposals: Dict[str, AgentProposal],
    counterarguments: List[CounterArgument],
    hardware_profiles: List[Dict[str, Any]],
) -> None:
    # Handle proposals list
    for raw_p in _records(data.get("proposals")):
        pid = str(raw_p.get("agent_id") or raw_p.get("proposal_id") or f"agent-{len(proposals)+1}")
        proposals[pid] = AgentProposal(
            agent_id=pid,
            model_family=str(raw_p.get("model_family", "unknown")),
            domain=str(raw_p.get("domain", "general")),
            epistemic_grade=str(raw_p.get("epistemic_grade", "EMPIRICAL_BENCHMARK")),
            claims=_mapping(raw_p.get("claims", raw_p.get("metrics"))),
            assumptions=_strings(raw_p.get("assumptions")),
            operating_domain=_mapping(raw_p.get("operating_domain")),
            cost_per_eval=_parse_float(raw_p.get("cost_per_eval", 1.0), default=1.0),
            consensus_group=str(raw_p.get("consensus_group") or pid),
        )
        if "metrics" in raw_p or "energy_pJ_per_op" in _mapping(raw_p.get("claims")):
            _ingest_hardware_profile({**raw_p, "proposal_id": pid}, proposals, hardware_profiles)

    # Handle hardware architectures list inside Round-3 files
    if _records(data.get("architectures")):
        _ingest_hardware_profile(data, proposals, hardware_profiles)

    # Handle counterarguments / rebuttals list
    raw_cas = _records(data.get("counterarguments")) + _records(data.get("rebuttals"))
    for raw_ca in raw_cas:
        if not isinstance(raw_ca, dict):
            continue
        attack_type = str(raw_ca.get("attack_type", "CONSERVATION_DRIFT")).upper()
        if attack_type not in ATTACK_TYPES:
            attack_type = "CONSERVATION_DRIFT"
        defect_val = _parse_float(
            raw_ca.get("measured_defect", raw_ca.get("measured_defect_before", 0.0))
        )
        tol_val = _parse_float(raw_ca.get("tolerance", 1e-3), default=1e-3)
        after_raw = raw_ca.get("measured_defect_after_fix")
        after_val = _parse_float(after_raw) if after_raw is not None else None
        counterarguments.append(
            CounterArgument(
                challenger_id=str(raw_ca.get("challenger_id", data.get("agent_id", "unknown"))),
                challenger_family=str(raw_ca.get("challenger_family", data.get("model_family", "unknown"))),
                target_id=str(raw_ca.get("target_id", "unknown")),
                claim_attacked=str(raw_ca.get("claim_attacked", "unspecified")),
                attack_type=attack_type,
                witness_inputs=raw_ca.get("witness_inputs", raw_ca.get("executable_witness", {})),
                measured_defect=defect_val,
                tolerance=tol_val,
                falsified=bool(raw_ca.get("falsified", defect_val > tol_val)),
                patch_applied=bool(raw_ca.get("patch_applied", False)),
                verified=False,  # JSON records are submissions, not verification receipts.
                witness_grade=str(raw_ca.get("witness_grade", "CERTIFIED_ARB_256B")),
                measured_defect_after_fix=after_val,
                notes=str(raw_ca.get("notes", "")),
            )
        )


def default_hardware_workloads() -> List[HardwareWorkload]:
    """Standard 5-corner workload suite spanning (ENOB, latency_ns, power_mW, cascade_depth)."""
    return [
        HardwareWorkload("ultra_low_power_edge_sensor", precision_enob=7.0, latency_ns_budget=40.0, power_budget_mW=1.5, cascade_depth=2, temp_delta_K=25.0),
        HardwareWorkload("realtime_control_loop", precision_enob=9.5, latency_ns_budget=25.0, power_budget_mW=15.0, cascade_depth=4, temp_delta_K=30.0),
        HardwareWorkload("deep_cascade_scientific_kernel", precision_enob=14.0, latency_ns_budget=180.0, power_budget_mW=60.0, cascade_depth=10, temp_delta_K=20.0),
        HardwareWorkload("certified_fp64_arb_verification", precision_enob=48.0, latency_ns_budget=600.0, power_budget_mW=250.0, cascade_depth=12, temp_delta_K=20.0),
        HardwareWorkload("high_throughput_photonic_inference", precision_enob=6.0, latency_ns_budget=8.0, power_budget_mW=120.0, cascade_depth=2, temp_delta_K=15.0),
    ]


def ingest_debates_directory(
    debates_dir: str | Path,
    extra_hardware_profiles: Sequence[str | Path] = (),
) -> Dict[str, Any]:
    """Load all Round-2 audits, Round-3 chip debates, and hardware profiles from disk and adjudicate."""
    debates_path = Path(debates_dir)
    files_loaded: List[str] = []
    skipped = []
    proposals: Dict[str, AgentProposal] = {}
    counterarguments: List[CounterArgument] = []
    hardware_profiles: List[Dict[str, Any]] = []

    json_paths: List[Path] = []
    if debates_path.exists() and debates_path.is_dir():
        json_paths.extend(sorted(debates_path.glob("*.json")))
    for extra in extra_hardware_profiles:
        ep = Path(extra)
        if ep.exists() and ep.is_file():
            json_paths.append(ep)

    seen_paths = set()
    for path in json_paths:
        resolved = str(path.resolve())
        if resolved in seen_paths:
            continue
        seen_paths.add(resolved)
        try:
            with path.open("r", encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, UnicodeError, ValueError) as exc:
            skipped.append({"file": str(path), "reason": str(exc)})
            continue
        if not isinstance(data,(dict,list)):
            skipped.append({"file": str(path), "reason": "expected JSON object or list"})
            continue
        files_loaded.append(str(path))
        fname = path.name.lower()
        for item in _records(data):
            if fname.startswith("round2_audit") or item.get("round") == 2 or "auditor_agent" in item:
                _ingest_round2_audit(item, proposals, counterarguments)
            elif "hardware_profile" in fname:
                _ingest_hardware_profile(item, proposals, hardware_profiles)
            else:
                if "metrics" in item or ("proposal_id" in item and "architectures" not in item):
                    _ingest_hardware_profile(item, proposals, hardware_profiles)
                _ingest_generic_debate_file(item, proposals, counterarguments, hardware_profiles)

    proposal_list = list(proposals.values())
    evidence = {}

    hardware_routing = None
    if hardware_profiles:
        # Deduplicate profiles by proposal_id / agent_id
        dedup: Dict[str, Dict[str, Any]] = {}
        for hp in hardware_profiles:
            key = str(hp.get("proposal_id") or hp.get("agent_id") or hp.get("name") or len(dedup))
            dedup[key] = hp
        # Replay only built-in workload predicates against the independently
        # loaded architecture. Witness text and submitted limits are inert.
        for pid, profile in dedup.items():
            for workload in default_hardware_workloads():
                _, failures = evaluate_hardware_on_workload(profile, workload)
                for failure in failures:
                    key = pid, workload.name, failure.claim_attacked
                    evidence[key] = WitnessEvidence(failure.measured_defect, failure.tolerance,
                                                     "ANALYTICAL_HARDWARE_MODEL")
        router = HardwareParetoRouter(list(dedup.values()))
        hardware_routing = router.route_workloads(default_hardware_workloads())

    def replay_hardware(proposal, claim):
        witness = _mapping(claim.witness_inputs)
        return evidence.get((proposal.agent_id, str(witness.get("name")), claim.claim_attacked))

    adjudication = adjudicate_debate(proposal_list, counterarguments, verify_witness=replay_hardware)
    return {
        "debates_dir": str(debates_path),
        "files_loaded": files_loaded,
        "skipped_files": skipped,
        "submitted_counterarguments": [c.to_dict() for c in counterarguments],
        "n_proposals": len(proposal_list),
        "n_counterarguments": len(counterarguments),
        "n_hardware_profiles": len(hardware_profiles),
        "adjudication": adjudication,
        "hardware_routing": hardware_routing,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="EML Multi-Agent Adversarial Debate & Falsification-Weighted Ensemble Engine CLI"
    )
    parser.add_argument(
        "--debates-dir",
        type=str,
        default="debates",
        help="Directory containing round2_audit_*.json, round3_chip_debate_*.json, and hardware_profile*.json files",
    )
    parser.add_argument(
        "--hardware-profile",
        action="append",
        default=[],
        help="Optional extra hardware_profile.json path(s) to include",
    )
    parser.add_argument(
        "--out",
        type=str,
        default="ensemble_verdict.json",
        help="Output JSON verdict file path",
    )
    args = parser.parse_args(argv)

    extra_hw = list(args.hardware_profile)
    # Auto-include local hardware_profile.json next to debate_engine.py if present
    local_hw = Path(__file__).resolve().parent / "hardware_profile.json"
    if local_hw.exists() and str(local_hw) not in extra_hw:
        extra_hw.append(str(local_hw))

    verdict = ingest_debates_directory(args.debates_dir, extra_hardware_profiles=extra_hw)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as fh:
        json.dump(verdict, fh, indent=2)

    print(
        f"[eml-debate-ensemble] Loaded {len(verdict['files_loaded'])} files "
        f"({verdict['n_proposals']} proposals, {verdict['n_counterarguments']} counterarguments) -> {out_path}"
    )
    print(
        f"  Rung-5 winner: {verdict['adjudication']['rung5_winner_agent']} | "
        f"Hard-vetoed: {verdict['adjudication']['hard_vetoed']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
