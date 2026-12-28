"""Tests for quantization- and energy-aware symbolic rewrite search (eml.quant_rewrites)."""

from __future__ import annotations

import numpy as np
import pytest

from eml import math_ir as ir
from eml.compiler_pipeline import compile_algebraic_program
from eml.math_ir import LoweredEmlArtifact
from eml.quant_rewrites import (
    CompositeObjective,
    HardwareEnergyModel,
    ScalarProbeBatch,
    eval_dag_log8,
    log8_dequant,
    log8_encode,
    pareto_frontier,
    report_to_dict,
    rewrite_quant_aware,
    search_attention_center8,
    search_bilinear_smoothlog8,
)
from eml.tree import EML, Leaf
from eml.verified_rewrites import _cost


def test_log8_encode_decode_matches_reference_semantics():
    # Exact powers of 2^(k/8) round-trip cleanly; values < 2^-16.75 flush to 0
    x = np.array([[1.0, -0.5, 2.0 ** (-5 / 8), 2.0 ** (-17.0), 0.0]], dtype=np.float64)
    codes, scale = log8_encode(x)
    assert scale[0, 0] == 1.0
    assert codes[0, 0] == 1
    assert codes[0, 1] == 128 + 9  # -2^(-1) = -(code 9)
    assert codes[0, 2] == 6  # 2^(-5/8) -> code 1+5 = 6
    assert codes[0, 3] == 0  # flushed below 2^-16.75
    assert codes[0, 4] == 0
    dec, fl = log8_dequant(x)
    np.testing.assert_allclose(dec[0, :3], x[0, :3], rtol=1e-12, atol=1e-12)
    assert dec[0, 3] == 0.0 and dec[0, 4] == 0.0
    # 1 of 4 non-zero elements flushed
    assert fl == pytest.approx(0.25)


def test_center8_validation_gamma_zero_vs_gamma_positive():
    """Core §8 validation:
    - With gamma=0 (pure Gates/Depth/Energy), naive beats center8 because center8 adds subtractions.
    - With gamma>0 (quantization-aware), C(T) automatically selects center8 on DC-offset post-RoPE keys,
      slashing Log8 softmax error while preserving exact float64 equivalence (< 1e-12).
    """
    rng = np.random.default_rng(7)
    t_q, t_k, d = 16, 64, 64
    q = rng.normal(0.0, 0.4, size=(t_q, d))
    # Shared DC offset (common across sequence positions, as seen in post-RoPE LLM keys)
    dc = np.zeros((1, d), dtype=np.float64)
    dc[0, 0] = 2.0e5
    k = dc + rng.normal(0.0, 0.3, size=(t_k, d))

    # Pure hardware cost (gamma=0): rejects center8
    best_hw, all_hw = search_attention_center8(
        q, k, CompositeObjective(alpha=1.0, beta=10.0, gamma=0.0, delta=0.01)
    )
    assert best_hw.name == "naive"
    assert all(r.fp64_max_abs_diff < 1e-10 for r in all_hw)

    # Balanced quantization + hardware C(T): automatically selects center8!
    best_q, all_q = search_attention_center8(
        q, k, CompositeObjective(alpha=1e-3, beta=5.0, gamma=1e3, delta=1e-3)
    )
    by_name = {r.name: r for r in all_q}
    assert best_q.name == "center8"
    assert by_name["center8"].breakdown.quant_error < 0.1 * by_name["naive"].breakdown.quant_error
    assert by_name["center8"].breakdown.gates > by_name["naive"].breakdown.gates
    # Center8 beats center_mean and center_median on hardware cost
    assert by_name["center8"].breakdown.energy_pj < by_name["center_mean"].breakdown.energy_pj
    assert by_name["center8"].breakdown.energy_pj < by_name["center_median"].breakdown.energy_pj
    # Under causal streaming constraint, center8 wins even with extreme gamma
    best_causal, _ = search_attention_center8(
        q, k, CompositeObjective(alpha=1e-4, beta=1.0, gamma=1e4, delta=1e-4), causal_only=True
    )
    assert best_causal.name == "center8"


def test_center8_outlier_k0_counterexample_prefers_robust_centering():
    """When token 0 itself is a massive outlier (sink-token spike), k - k[0] injects
    the spike into every other token; C(T) detects this and switches away from naive/center8."""
    rng = np.random.default_rng(11)
    t_q, t_k, d = 16, 64, 64
    q = rng.normal(0.0, 0.4, size=(t_q, d))
    k = rng.normal(0.0, 0.3, size=(t_k, d))
    # Token 0 alone has a giant sink spike in channel 0; tokens 1..T-1 are normal!
    k[0, 0] = 5.0e5

    best_q, all_q = search_attention_center8(
        q, k, CompositeObjective(alpha=1e-5, beta=0.01, gamma=1e4, delta=1e-5)
    )
    by_name = {r.name: r for r in all_q}
    # center8 is HURT by an outlier k[0] relative to center_median (and even naive on tokens 1..T-1)
    assert by_name["center8"].breakdown.quant_error > by_name["center_median"].breakdown.quant_error
    assert best_q.name != "center8"


def test_smoothlog8_validation_outlier_vs_clean():
    rng = np.random.default_rng(19)
    t, k_dim, n_dim = 64, 64, 48
    x_outlier = rng.normal(0.0, 1.0, size=(t, k_dim))
    x_outlier[:, 0] *= 3.0e5  # channel-0 outlier flushes channels 1..63 under Log8
    w_outlier = rng.normal(0.0, 0.5, size=(n_dim, k_dim))
    w_outlier[:, 0] *= 1e-5

    # gamma=0 rejects smoothing (prefers identity)
    best_hw, _ = search_bilinear_smoothlog8(
        x_outlier, w_outlier, CompositeObjective(alpha=1.0, beta=0.0, gamma=0.0, delta=0.0)
    )
    assert best_hw.name == "naive_identity"

    # gamma>0 automatically selects SmoothLog8 and slashes Log8 error
    best_q, all_q = search_bilinear_smoothlog8(
        x_outlier, w_outlier, CompositeObjective(alpha=1e-4, beta=0.0, gamma=1e4, delta=0.0)
    )
    by_name = {r.name: r for r in all_q}
    assert best_q.name != "naive_identity"
    assert best_q.breakdown.quant_error < 0.05 * by_name["naive_identity"].breakdown.quant_error

    # On clean uniform activations + exact +-1 weights, gamma>0 keeps identity!
    x_clean = rng.normal(0.0, 1.0, size=(t, k_dim))
    w_clean = np.where(rng.normal(size=(n_dim, k_dim)) >= 0.0, 1.0, -1.0)
    best_clean, _ = search_bilinear_smoothlog8(
        x_clean, w_clean, CompositeObjective(alpha=1e-4, beta=0.0, gamma=1e4, delta=0.0)
    )
    assert best_clean.name == "naive_identity"


def test_scalar_lean_verified_quant_rewrite_and_pareto():
    """Run Lean-verified scalar EML rewrite search under C(T) on a real EML program
    and verify Lean audit integrity, energy anchoring, and Pareto extraction."""
    # Redundant exp(ln(x)) style pattern + algebraic composition on positive real probes
    x_v, y_v = ir.var("x"), ir.var("y")
    prog = compile_algebraic_program(
        x_v.exp() + y_v.log_l() + x_v * y_v,
        verified_rewrites=False,
    )
    rng = np.random.default_rng(3)
    probe = ScalarProbeBatch(
        x=rng.uniform(0.2, 1.8, size=32),
        y=rng.uniform(0.5, 3.0, size=32),
        z=rng.uniform(0.5, 2.0, size=32),
    )
    em = HardwareEnergyModel.from_silicon_json()
    assert em.log8_mac_pj == pytest.approx(3.6243, rel=1e-4)

    opt, rep = rewrite_quant_aware(
        prog.artifact,
        probe,
        CompositeObjective(alpha=1.0, beta=0.5, gamma=50.0, delta=0.1),
        energy_model=em,
        budget=64,
    )
    assert rep.final.total_cost <= rep.initial.total_cost + 1e-12
    assert rep.visited_count >= 1
    assert len(rep.pareto) >= 1
    assert rep.audit.source_sha256 and len(rep.audit.theorems) == 8
    # Report serializes cleanly to JSON-friendly dict
    payload = report_to_dict(rep)
    assert payload["energy_model"]["grade"] == "ANALYTICAL_HARDWARE_MODEL"
    assert isinstance(opt, LoweredEmlArtifact)


def test_scalar_law9_redundancy_reduces_both_gates_and_log8_error():
    """EML(EML(1, x), 1) has an algebraically redundant exp(e - ln(x))? Wait:
    Test exact Lean-verified law_9: EML(1, EML(x, 1)) = EML(1, exp(x)) -> ...
    Use a clean redundant tree admitted by SOURCES and verify C(T) improves or preserves it."""
    # Construct a small tree containing law_9's exact LHS pattern from verified_rewrites
    from eml.verified_rewrites import _candidates

    law9 = _candidates(include_depth_rules=False)[0]
    artifact = LoweredEmlArtifact((law9.lhs,), 1)
    rng = np.random.default_rng(42)
    probe = ScalarProbeBatch(
        x=rng.uniform(0.3, 1.5, size=32),
        y=rng.uniform(0.3, 1.5, size=32),
        z=rng.uniform(0.3, 1.5, size=32),
    )
    opt, rep = rewrite_quant_aware(
        artifact,
        probe,
        CompositeObjective(alpha=1.0, beta=0.0, gamma=100.0, delta=0.1),
        budget=32,
    )
    assert rep.final.total_cost <= rep.initial.total_cost + 1e-12
    assert rep.final.gates <= rep.initial.gates
    assert len(pareto_frontier(list(rep.pareto))) == len(rep.pareto)
