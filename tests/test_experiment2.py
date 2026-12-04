"""Validation checks for Experiment 2: enumeration, signatures, clustering."""
from __future__ import annotations

import cmath

import pytest

from eml.cluster import cluster_trees
from eml.enumerate import count_trees, enumerate_trees
from eml.identities import (
    EXP_X, E_CONST, EXP_EXP_X, ZERO, LN_X, EXP_X_MINUS_1, LN_EXP_X,
)
from eml.reference import REFERENCE_SIGNATURES, identify
from eml.signature import PROBES, signature, signature_of_callable
from eml.tree import EML, LEAF_IDS, Leaf, depth, pretty, var

LEAVES_3 = [LEAF_IDS["1"], LEAF_IDS["x"], LEAF_IDS["y"]]


# ---- Check 1 — enumerator counts -------------------------------------------

@pytest.mark.parametrize(
    "max_depth,expected",
    [(0, 3), (1, 12), (2, 147)],
)
def test_enumerate_count(max_depth: int, expected: int) -> None:
    trees = list(enumerate_trees(max_depth, LEAVES_3))
    assert len(trees) == expected
    assert len(set(trees)) == expected, "duplicates emitted"


def test_count_trees_closed_form() -> None:
    assert count_trees(0, 3) == 3
    assert count_trees(1, 3) == 12
    assert count_trees(2, 3) == 147
    assert count_trees(3, 3) == 21612


def test_enumerate_respects_max_internals() -> None:
    trees = list(enumerate_trees(4, LEAVES_3, max_internals=4))
    # 1 + 9 + 54 + 405 + 3402 = 3873 (Catalan(k) * 3^(k+1) summed for k=0..4).
    assert len(trees) == 3873
    assert len(set(trees)) == 3873


def test_enumerate_increasing_depth() -> None:
    """Depths are non-decreasing across the iteration."""
    trees = list(enumerate_trees(3, LEAVES_3))
    depths = [depth(t) for t in trees]
    assert depths == sorted(depths)


# ---- Check 2 — clustering soundness ----------------------------------------

def test_identities_appear_in_enumeration() -> None:
    trees = set(enumerate_trees(4, LEAVES_3, max_internals=4))
    for t in (EXP_X, E_CONST, EXP_EXP_X, ZERO, LN_X, EXP_X_MINUS_1, LN_EXP_X):
        assert t in trees, f"identity tree missing from enumeration: {pretty(t)}"


def test_clustering_groups_equivalents_separates_distincts() -> None:
    trees = list(enumerate_trees(4, LEAVES_3, max_internals=4))
    classes, _ = cluster_trees(trees)
    sig_to_members = {c.signature: set(c.members) for c in classes}

    sig_exp_x = signature(EXP_X)
    sig_ln_x = signature(LN_X)
    assert sig_exp_x is not None and sig_ln_x is not None
    assert sig_exp_x != sig_ln_x, "exp(x) and ln(x) collided"
    assert EXP_X in sig_to_members[sig_exp_x]
    assert LN_X in sig_to_members[sig_ln_x]
    assert EXP_X not in sig_to_members[sig_ln_x]


# ---- Check 3 — rediscovery (the moment of truth) ---------------------------

REQUIRED_REDISCOVERIES = {
    "1", "x", "y", "e", "exp(x)", "exp(y)", "0", "ln(x)", "ln(y)",
    "exp(x)-1", "exp(exp(x))",
}


def test_rediscovery_of_named_functions() -> None:
    trees = list(enumerate_trees(4, LEAVES_3, max_internals=4))
    classes, _ = cluster_trees(trees)
    found = {n for c in classes if (n := identify(c.signature)) is not None}
    missing = REQUIRED_REDISCOVERIES - found
    assert not missing, f"failed to rediscover: {missing}"


def test_ln_exp_x_lands_in_x_cluster() -> None:
    trees = list(enumerate_trees(4, LEAVES_3, max_internals=4))
    classes, _ = cluster_trees(trees)
    x_clusters = [c for c in classes if identify(c.signature) == "x"]
    assert len(x_clusters) == 1
    assert LN_EXP_X in x_clusters[0].members


# ---- Check 4 — negative control --------------------------------------------

def test_random_signature_does_not_match_any_reference() -> None:
    bogus = tuple((float(i + 0.123), float(i - 0.456)) for i in range(len(PROBES)))
    assert identify(bogus) is None


# ---- Check 5 — branch-cut robustness ---------------------------------------

@pytest.mark.parametrize("name", list(REFERENCE_SIGNATURES.keys()))
def test_reference_signatures_are_finite(name: str) -> None:
    sig = REFERENCE_SIGNATURES[name]
    assert sig is not None
    for re, im in sig:
        assert re == re and im == im  # not NaN
        assert abs(re) < 1e300 and abs(im) < 1e300


def test_all_identities_have_finite_signatures() -> None:
    for t in (EXP_X, E_CONST, EXP_EXP_X, ZERO, LN_X, EXP_X_MINUS_1, LN_EXP_X):
        assert signature(t) is not None, f"{pretty(t)} hits a branch cut / overflow"


# ---- Check 6 — driver report sanity ----------------------------------------

def test_driver_report_and_json() -> None:
    from experiments.exp2_depth4_sweep import run, report, to_json

    result = run(max_depth=2, max_internals=2)  # tiny smoke test
    text = report(result)
    assert "EML Enumeration & Clustering" in text
    assert "Reference matching:" in text

    j = to_json(result)
    assert j["stats"]["total_trees"] == 3 + 9 + 54  # 66 with max_internals=2
    assert "matches" in j and "missing" in j
