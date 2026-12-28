"""Tests for two-sorted universal-covering (Riemann surface) EML semantics."""
from __future__ import annotations

import cmath
import math
from pathlib import Path

import numpy as np
import pytest

from eml.covering import (
    ONE,
    Lifted,
    classify_law_covering,
    covering_counterexample,
    eml_r,
    eval_covering,
    eval_covering_mp,
    eval_covering_path,
    eval_covering_vec,
    lift_lawbook_jsonl,
    wide_probes,
    parse_prefix,
    to_prefix,
    unwinding_floor,
)
from eml.tree import EML, one, var

# Canonical logarithm template: L(x) = eml(1, eml(eml(1, x), 1))
LOG_TEMPLATE = EML(one(), EML(EML(one(), var("x")), one()))
# L(exp(x)) = L(eml(x, 1))
LOG_EXP_TREE = EML(one(), EML(EML(one(), EML(var("x"), one())), one()))


def test_unwinding_floor():
    assert unwinding_floor(0.0) == 0
    assert unwinding_floor(math.pi) == 0
    assert unwinding_floor(-math.pi + 1e-9) == 0
    assert unwinding_floor(-math.pi) == -1
    assert unwinding_floor(math.pi + 1e-6) == 1
    assert unwinding_floor(3.0 * math.pi) == 1
    assert unwinding_floor(3.0 * math.pi + 1e-6) == 2


def test_log_template_at_neg_one_every_sheet():
    """At x = -1 (size 1, angle +pi), L(x) returns +i*pi instead of wrapping to -i*pi."""
    for floor, theta in [(0, math.pi), (-1, -math.pi), (1, 3 * math.pi), (-2, -3 * math.pi)]:
        x = Lifted.from_polar(1.0, theta)
        assert x.floor() == floor
        assert abs(x.proj() - (-1.0 + 0j)) < 1e-12
        trace = eval_covering(LOG_TEMPLATE, {"x": x})
        assert trace.flat_logs == 0
        assert abs(trace.value.proj() - 1j * theta) < 1e-12


def test_log_exp_global_without_strip_or_overflow():
    """Log(exp(w)) = w globally on every floor, even at huge Re(w) that would overflow float64."""
    for w in [0.5 + 100.0 * math.pi * 1j, -1.2 - 7.3 * math.pi * 1j, 10000.0 - math.pi * 1j]:
        # Using Lifted.exp + Lifted.log directly never overflows at Re(w)=10000
        s = Lifted.flat(w).exp()
        assert s.is_sheet
        assert s.log() == w
    # Full EML tree L(exp(x)) for moderate Re(w) with huge unwrapped imaginary part
    for w in [0.4 + 25.0 * math.pi * 1j, -0.7 - 19.0 * math.pi * 1j]:
        tr = eval_covering(LOG_EXP_TREE, {"x": Lifted.flat(w)})
        assert tr.flat_logs == 0
        assert abs(tr.value.proj() - w) < 1e-11


def test_deck_group_and_left_slot_strictification():
    w = 0.3 + 0.8j
    s = Lifted.sheet(w)
    assert abs(s.deck(3).proj() - s.proj()) < 1e-12
    assert abs(s.deck(2).deck(-5).val - s.deck(-3).val) < 1e-12
    # Left slot kills deck shifts identically
    b = Lifted.sheet(0.4 - 0.9j)
    r0, _ = eml_r(s, b)
    r3, _ = eml_r(s.deck(3), b)
    assert abs(r0.proj() - r3.proj()) < 1e-12


def test_multiplicative_zero_cocycle():
    a = Lifted.from_polar(2.0, 2.5)
    b = Lifted.from_polar(3.0, 2.5)
    prod = a.mul(b)
    # Flat principal Log(a*b) wraps 5.0 -> 5.0 - 2*pi; staircase keeps 5.0 exact!
    assert abs(prod.log() - (a.log() + b.log())) < 1e-12
    assert abs(prod.proj() - a.proj() * b.proj()) < 1e-12
    assert abs(a.inv().log() - (-a.log())) < 1e-12


def test_mpmath_high_precision_neg_one():
    val, is_sheet = eval_covering_mp(LOG_TEMPLATE, {"x": Lifted.sheet(1j * math.pi)}, dps=50)
    assert not is_sheet
    assert abs(complex(val) - 1j * math.pi) < 1e-15


def test_vectorized_matches_scalar():
    thetas = np.array([0.3, math.pi, -math.pi, 3.0 * math.pi, -5.0 * math.pi])
    w = 0.2 + 1j * thetas
    v, sh, cut = eval_covering_vec(LOG_TEMPLATE, {"x": (w, np.ones_like(thetas, dtype=bool))})
    assert not cut.any()
    assert not sh.any()
    np.testing.assert_allclose(v, w, rtol=1e-12, atol=1e-12)


def test_continuous_path_lifting_around_origin():
    """Going twice around 0 in an additive Flat expression tracks 4*pi without jumping."""
    # eml(1, x) with x moving as a Flat point along e^{i*t} for t in [0, 4*pi]
    tree = EML(one(), var("x"))
    ts = np.linspace(0.0, 4.0 * math.pi, 201)
    path = [{"x": Lifted.flat(cmath.exp(1j * float(t)))} for t in ts]
    outs = eval_covering_path(tree, path)
    # Final value should be e - 4*pi*i (not wrapped back to e - 0j!)
    expected = math.e - 4.0 * math.pi * 1j
    assert abs(outs[-1].proj() - expected) < 1e-10


def test_prefix_roundtrip_and_zero_rerun_corpus_lift():
    lhs = parse_prefix("E 1 E E 1 E x 1 1")
    rhs = parse_prefix("x")
    assert to_prefix(lhs) == "E 1 E E 1 E x 1 1"
    res = classify_law_covering(lhs, rhs, flat_label="strip")
    assert res["covering_class"] == "staircase_lifted_global"
    assert res["flat_log_sites"] == 0

    corpus = Path("corpus/laws.jsonl.gz")
    if corpus.exists():
        rep = lift_lawbook_jsonl(corpus, wide=9)
        assert rep["total_laws"] > 1000
        assert rep["covering_counts"].get("staircase_lifted_global", 0) > 0


def test_wide_probes_catch_laws_the_fixed_probes_missed():
    """E-007: these passed all ten fixed probes but fail elsewhere by 2*pi*i*k."""
    probes = wide_probes(600)
    for l, r in (
        ("E y E E y x E E E y 1 1 1", "E 1 E E 1 x E E E 1 1 1 1"),  # law_63
        ("E x E E x x E E E x 1 1 1", "E 1 E E 1 x E E E 1 1 1 1"),  # lawi_932
        ("E x E E x i E E E x 1 1 1", "E 1 E E 1 i E E E 1 1 1 1"),  # lawi_960
        ("E i E E i 1 E E E i i 1 1", "E x E E x 1 E E E x i 1 1"),  # lawi_1156
    ):
        cx = covering_counterexample(parse_prefix(l), parse_prefix(r), probes)
        assert cx is not None and cx["shift"]
    # Float cancellation on a Lean-proved shape (lift_collapse_global) is not a counterexample.
    lhs, rhs = parse_prefix("E E x 1 E E E x 1 x 1"), parse_prefix("E 1 E E 1 x 1")
    assert covering_counterexample(lhs, rhs, probes) is None
