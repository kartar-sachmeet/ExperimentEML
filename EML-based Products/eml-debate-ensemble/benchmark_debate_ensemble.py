#!/usr/bin/env python3
"""Executable Benchmark Suite for `eml-debate-ensemble`.

Runs 3 concrete adversarial multi-agent ensemble benchmarks:
  1. Correlated-Hallucination Pole Trap (4 pole-trapped rational models vs 2 branch-guarded EML/Arb models)
  2. Stiff Multi-Regime Physical Law Ensemble (8 orders of magnitude dynamic range: Boltzmann + Hill + Log)
  3. Seed Hardware Architecture Benchmark + Proposal E (Event-Driven Spike + Digital Arb-Microcode Hybrid)

Emits `debate_ensemble_report.json` with verified metrics (no hand-typed numbers).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List

import flint
import numpy as np

from debate_engine import (
    AgentProposal,
    FalsificationEnsembleModel,
    HardwareParetoRouter,
    adjudicate_debate,
    default_hardware_workloads,
    ingest_debates_directory,
)


# ---------------------------------------------------------------------------
# Benchmark 1: Correlated-Hallucination Pole Trap
# ---------------------------------------------------------------------------


def _softplus_arb(ax: Any) -> Any:
    return (flint.arb(1) + ax.exp()).log()


def _make_pole_trapped_rational(pole_x: float, residue: float) -> Any:
    """Naive rational approximant to softplus(x) that suffers a correlated near-axis pole."""

    def _fn(x: float) -> float:
        base = math.log(2.0) + 0.5 * x + 0.125 * x * x
        # Spurious Padé denominator zero near pole_x
        denom = (x - pole_x) ** 2 + 1e-8
        return base + residue / denom

    return _fn


def _eml_branch_guarded_softplus(x: float) -> float:
    """Branch-guarded exact EML softplus: max(x, 0) + ln(1 + exp(-|x|))."""
    if x >= 0.0:
        return x + math.log1p(math.exp(-x))
    return math.log1p(math.exp(x))


def _arb_certified_softplus(x: float) -> float:
    old_prec = flint.ctx.prec
    try:
        flint.ctx.prec = 256
        ax = flint.arb(repr(float(x)))
        return float(((flint.arb(1) + ax.exp()).log()).mid())
    finally:
        flint.ctx.prec = old_prec


def run_benchmark_1_pole_trap() -> Dict[str, Any]:
    """4 correlated pole-trapped models vs 2 branch-guarded EML/Arb models."""
    proposals = [
        AgentProposal(
            agent_id="claude-pade-22",
            model_family="claude",
            domain="softplus-approximation",
            epistemic_grade="UNVERIFIED_PROSE",
            claims={"position": "correlated_rational_pade", "claimed_l_inf": 1e-4},
            operating_domain={"x_min": -4.0, "x_max": 4.0},
            predictor=_make_pole_trapped_rational(1.7300, 0.015),
            cost_per_eval=2.0,
            consensus_group="correlated_rational_pade",
        ),
        AgentProposal(
            agent_id="codex-pade-32",
            model_family="codex",
            domain="softplus-approximation",
            epistemic_grade="OPTIMIZED_EMPIRICAL_FLOAT",
            claims={"position": "correlated_rational_pade", "claimed_l_inf": 1e-4},
            operating_domain={"x_min": -4.0, "x_max": 4.0},
            predictor=_make_pole_trapped_rational(1.7301, 0.018),
            cost_per_eval=2.5,
            consensus_group="correlated_rational_pade",
        ),
        AgentProposal(
            agent_id="neon-pade-23",
            model_family="gemini-neon",
            domain="softplus-approximation",
            epistemic_grade="OPTIMIZED_EMPIRICAL_FLOAT",
            claims={"position": "correlated_rational_pade", "claimed_l_inf": 1e-4},
            operating_domain={"x_min": -4.0, "x_max": 4.0},
            predictor=_make_pole_trapped_rational(1.7299, 0.014),
            cost_per_eval=2.5,
            consensus_group="correlated_rational_pade",
        ),
        AgentProposal(
            agent_id="claude-rational-fit",
            model_family="claude",
            domain="softplus-approximation",
            epistemic_grade="EMPIRICAL_BENCHMARK",
            claims={"position": "correlated_rational_pade", "claimed_l_inf": 1e-4},
            operating_domain={"x_min": -4.0, "x_max": 4.0},
            predictor=_make_pole_trapped_rational(1.7300, 0.020),
            cost_per_eval=3.0,
            consensus_group="correlated_rational_pade",
        ),
        AgentProposal(
            agent_id="codex-eml-guarded",
            model_family="codex",
            domain="softplus-approximation",
            epistemic_grade="CERTIFIED_ARB_256B",
            claims={"position": "branch_guarded_eml", "claimed_l_inf": 1e-14},
            operating_domain={"x_min": -4.0, "x_max": 4.0},
            predictor=_eml_branch_guarded_softplus,
            cost_per_eval=3.0,
            consensus_group="branch_guarded_eml",
        ),
        AgentProposal(
            agent_id="neon-arb-certified",
            model_family="gemini-neon",
            domain="softplus-approximation",
            epistemic_grade="CERTIFIED_ARB_256B",
            claims={"position": "branch_guarded_eml", "claimed_l_inf": 1e-15},
            operating_domain={"x_min": -4.0, "x_max": 4.0},
            predictor=_arb_certified_softplus,
            cost_per_eval=18.0,
            consensus_group="branch_guarded_eml",
        ),
    ]

    cal_grid = np.unique(
        np.concatenate(
            [
                np.linspace(-4.0, 4.0, 121),
                np.linspace(1.70, 1.76, 41),
            ]
        )
    )
    test_grid = np.unique(
        np.concatenate(
            [
                np.linspace(-3.95, 3.95, 160),
                np.array([1.7295, 1.7300, 1.7301, 1.7305]),
            ]
        )
    )

    ensemble = FalsificationEnsembleModel(
        proposals,
        arb_oracle=_softplus_arb,
        tolerance=1e-12,
        pole_slope_threshold=1e3,
        n_regimes=8,
        enable_residual_correction=False,
    )
    fit_info = ensemble.fit(cal_grid)
    eval_info = ensemble.evaluate(test_grid)

    return {
        "benchmark": "1_correlated_hallucination_pole_trap",
        "target_law": "softplus(x) = ln(1 + exp(x)) on [-4, 4] with correlated Padé pole near x=1.73",
        "epistemic_grade": "CERTIFIED_ARB_256B",
        "adjudication": fit_info["adjudication"],
        "counterarguments_mined": [c.to_dict() for c in ensemble.counterarguments],
        "evaluation": eval_info,
    }


# ---------------------------------------------------------------------------
# Benchmark 2: Stiff Multi-Regime Physical Law Ensemble (8 Decades)
# ---------------------------------------------------------------------------


def _stiff_physical_law_arb(ax: Any) -> Any:
    """f(x) = x/(1+x^2) + (x^2/(1+x^2))*ln(1+x) over x in [1e-4, 1e4]."""
    one = flint.arb(1)
    x2 = ax * ax
    denom = one + x2
    return (ax / denom) + (x2 / denom) * (one + ax).log()


def _boltzmann_small_signal(x: float) -> float:
    """Fast subthreshold Boltzmann small-signal expansion (accurate for x <= 1e-2)."""
    # Exact Taylor: x + x^3*(ln(1+x) - 1) / (1+x^2) ≈ x - x^3 + x^4 + 0.5*x^5
    x2 = x * x
    return x - x * x2 + x2 * x2 + 0.5 * x * x2 * x2


def _hill_transition_model(x: float) -> float:
    """Cooperative Hill transition model (fast rational/log approximation near x ~ 1)."""
    x2 = x * x
    inv = 1.0 / (1.0 + x2)
    # Approximate ln(1+x) with a fast Padé-like formula accurate in transition, drifts in tails
    if x <= 0.0:
        return 0.0
    approx_log = (2.0 * x) / (2.0 + x) if x < 1.0 else math.log(1.0 + x) - 1e-4 / (1.0 + x)
    return x * inv + x2 * inv * approx_log


def _log_high_drive_asymptotic(x: float) -> float:
    """Asymptotic logarithmic high-drive saturation model (accurate for x >= 50)."""
    # f(x) = ln(x) + ln(1 + 1/x) + (x - ln(1+x))/(1+x^2)
    # Using pure asymptotic expansion: ln(x) + 2/x - (ln(x) + 0.5)/x^2 - (2/3)/x^3 + (ln(x) + 0.25)/x^4
    lx = math.log(x)
    inv = 1.0 / x
    inv2 = inv * inv
    return lx + 2.0 * inv - (lx + 0.5) * inv2 - (2.0 / 3.0) * inv2 * inv + (lx + 0.25) * inv2 * inv2


def _generalist_fp32_eml(x: float) -> float:
    """Single-precision generalist EML model: never blows up, but limited to ~1e-6 float32 accuracy."""
    xf = float(np.float32(x))
    x2 = float(np.float32(xf * xf))
    denom = float(np.float32(1.0 + x2))
    term1 = float(np.float32(xf / denom))
    term2 = float(np.float32((x2 / denom) * float(np.float32(math.log1p(xf)))))
    return float(np.float32(term1 + term2))


def _transition_arb_expert(x: float) -> float:
    """High-precision transition expert certified on [3e-3, 320], clamps outside its operating box."""
    xc = min(max(x, 3e-3), 320.0)
    x2 = xc * xc
    denom = 1.0 + x2
    return (xc / denom) + (x2 / denom) * math.log1p(xc)


def run_benchmark_2_stiff_multiregime() -> Dict[str, Any]:
    """Stiff 8-decade physical law combining Boltzmann, Hill, and Log-saturation regimes."""
    proposals = [
        AgentProposal(
            agent_id="claude-boltzmann-small-signal",
            model_family="claude",
            domain="stiff-physical-law",
            epistemic_grade="BOUNDED_FINITE_CHECK",
            claims={"regime": "subthreshold_x_le_1e-2"},
            operating_domain={"x_min": 1e-4, "x_max": 1e-2},
            predictor=_boltzmann_small_signal,
            cost_per_eval=1.5,
            consensus_group="boltzmann_small_signal",
        ),
        AgentProposal(
            agent_id="codex-hill-transition",
            model_family="codex",
            domain="stiff-physical-law",
            epistemic_grade="EMPIRICAL_BENCHMARK",
            claims={"regime": "hill_transition"},
            operating_domain={"x_min": 1e-2, "x_max": 1e2},
            predictor=_hill_transition_model,
            cost_per_eval=5.0,
            consensus_group="hill_transition",
        ),
        AgentProposal(
            agent_id="neon-log-high-drive",
            model_family="gemini-neon",
            domain="stiff-physical-law",
            epistemic_grade="BOUNDED_FINITE_CHECK",
            claims={"regime": "high_drive_x_ge_1e2"},
            operating_domain={"x_min": 1e2, "x_max": 1e4},
            predictor=_log_high_drive_asymptotic,
            cost_per_eval=2.5,
            consensus_group="log_high_drive",
        ),
        AgentProposal(
            agent_id="claude-generalist-fp32",
            model_family="claude",
            domain="stiff-physical-law",
            epistemic_grade="OPTIMIZED_EMPIRICAL_FLOAT",
            claims={"regime": "global_fp32"},
            operating_domain={"x_min": 1e-4, "x_max": 1e4},
            predictor=_generalist_fp32_eml,
            cost_per_eval=14.0,
            consensus_group="global_fp32",
        ),
        AgentProposal(
            agent_id="neon-transition-arb-expert",
            model_family="gemini-neon",
            domain="stiff-physical-law",
            epistemic_grade="CERTIFIED_ARB_256B",
            claims={"regime": "transition_certified_box"},
            operating_domain={"x_min": 3e-3, "x_max": 320.0},
            predictor=_transition_arb_expert,
            cost_per_eval=18.0,
            consensus_group="transition_certified_box",
        ),
    ]

    cal_grid = np.geomspace(1e-4, 1e4, 240)
    # Held-out interleaved geometric grid
    test_grid = np.geomspace(1.05e-4, 9.8e3, 200)

    ensemble = FalsificationEnsembleModel(
        proposals,
        arb_oracle=_stiff_physical_law_arb,
        tolerance=1e-9,
        pole_slope_threshold=1e6,
        n_regimes=24,
        log_spaced_regimes=True,
        enable_residual_correction=True,
        residual_degree=2,
    )
    fit_info = ensemble.fit(cal_grid)
    eval_info = ensemble.evaluate(test_grid)

    return {
        "benchmark": "2_stiff_multiregime_physical_law",
        "target_law": "f(x) = x/(1+x^2) + (x^2/(1+x^2))*ln(1+x) over [1e-4, 1e4] (8 orders of magnitude)",
        "epistemic_grade": "CERTIFIED_ARB_256B",
        "n_regimes": fit_info["n_regimes"],
        "adjudication": fit_info["adjudication"],
        "counterarguments_mined": [c.to_dict() for c in ensemble.counterarguments],
        "evaluation": eval_info,
    }


# ---------------------------------------------------------------------------
# Benchmark 3: Seed Hardware Architecture Benchmark + Proposal E
# ---------------------------------------------------------------------------


def run_benchmark_3_hardware_pareto() -> Dict[str, Any]:
    """Ingest debates/ + hardware_profile.json (Proposal E) and run HardwareParetoRouter."""
    pkg_dir = Path(__file__).resolve().parent
    debates_dir = pkg_dir / "debates"
    hw_profile_path = pkg_dir / "hardware_profile.json"

    verdict = ingest_debates_directory(
        debates_dir, extra_hardware_profiles=[hw_profile_path]
    )
    return {
        "benchmark": "3_seed_hardware_architecture_pareto",
        "epistemic_grade": "ANALYTICAL_HARDWARE_MODEL + CERTIFIED_ARB_256B",
        "proposal_E_path": str(hw_profile_path),
        "files_ingested": verdict["files_loaded"],
        "adjudication": verdict["adjudication"],
        "hardware_routing": verdict["hardware_routing"],
    }


def main() -> int:
    pkg_dir = Path(__file__).resolve().parent
    report = {
        "product": "eml-debate-ensemble",
        "benchmarks": {
            "pole_trap": run_benchmark_1_pole_trap(),
            "stiff_multiregime": run_benchmark_2_stiff_multiregime(),
            "hardware_pareto": run_benchmark_3_hardware_pareto(),
        },
    }

    out_path = pkg_dir / "debate_ensemble_report.json"
    with out_path.open("w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)

    b1 = report["benchmarks"]["pole_trap"]["evaluation"]
    b2 = report["benchmarks"]["stiff_multiregime"]["evaluation"]
    b3 = report["benchmarks"]["hardware_pareto"]["hardware_routing"]

    print("=== EML Debate Ensemble Benchmark Summary ===")
    print(
        f"[1] Pole Trap: naive_mean L_inf={b1['naive_mean_ensemble']['l_inf_error']:.3e}, "
        f"naive_median L_inf={b1['naive_majority_median_ensemble']['l_inf_error']:.3e}, "
        f"FalsificationEnsemble L_inf={b1['falsification_ensemble']['l_inf_error']:.3e}"
    )
    print(
        f"[2] Stiff 8-Decade Law: best_standalone L_inf={b2['best_standalone_l_inf']:.3e}, "
        f"FalsificationEnsemble L_inf={b2['falsification_ensemble']['l_inf_error']:.3e}, "
        f"mean_cost={b2['falsification_ensemble']['mean_cost']:.2f}, "
        f"beats_all_l_inf={b2['beats_all_constituents_l_inf']}, "
        f"beats_all_pareto={b2['beats_all_constituents_pareto_area']}"
    )
    print(
        f"[3] Hardware Pareto Router: coverage={b3['ensemble_router']['feasibility_coverage']*100:.1f}%, "
        f"mean_EDP={b3['ensemble_router']['mean_edp_pJ_ns']:.2f} pJ*ns, "
        f"on_pareto_frontier={b3['router_on_pareto_frontier']}"
    )
    print(f"Report saved to: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
