from pathlib import Path

import mpmath as mp
import numpy as np
import pytest

from eml.compact import add_tree, mul_tree, neg_tree, reciprocal_tree, square_tree
from eml.inverse_search import raw_sig_of_callable, raw_sig_of_tree
from eml.mitm import Library, search, substitute
from eml.strict_verify import strict_verify
from eml.tree import EML, Leaf, LEAF_IDS, internal_count, one, var

DB = Path(__file__).resolve().parent.parent / "registry.db"


def parse(s: str):
    s = s.replace(" ", "")

    def p(i):
        if s.startswith("eml(", i):
            a, i = p(i + 4)
            b, i = p(i + 1)
            return EML(a, b), i + 1
        j = i
        while j < len(s) and s[j] not in ",)":
            j += 1
        return Leaf(LEAF_IDS[s[i:j]]), j

    return p(0)[0]


# Found by the search; both agree with their targets at the 7 float probes.
UNDERFLOW_FAKE_NEG_LN = parse("eml(eml(eml(eml(1, eml(1, eml(y, y))), eml(1, x)), 1), x)")
NEAR_MISS_INV = parse("eml(eml(eml(1, eml(eml(eml(1, 1), x), 1)), x), "
                      "eml(eml(eml(1, eml(eml(eml(1, 1), 1), x)), 1), 1))")

x, y = var("x"), var("y")


def test_float_probes_are_fooled_by_underflow():
    got = raw_sig_of_tree(UNDERFLOW_FAKE_NEG_LN)
    want = raw_sig_of_callable(lambda e: -np.log(e["x"]))
    assert max(abs(g - w) for g, w in zip(got, want)) < 1e-10


def test_strict_rejects_underflow_artifact():
    r = strict_verify(UNDERFLOW_FAKE_NEG_LN, lambda x, y: -mp.log(x))
    assert not r.ok


def test_strict_rejects_near_miss():
    r = strict_verify(NEAR_MISS_INV, lambda x, y: 1 / x)
    assert not r.ok and r.reason.startswith("mismatch")


@pytest.mark.parametrize("tree,fn,k", [
    (mul_tree(x, y), lambda x, y: x * y, 8),
    (square_tree(x), lambda x, y: x * x, 8),
    (reciprocal_tree(x), lambda x, y: 1 / x, 8),
    (neg_tree(x), lambda x, y: -x, 8),
    (add_tree(x, one()), lambda x, y: x + 1, 13),
])
def test_compact_gadgets_pass_strict_gate(tree, fn, k):
    assert internal_count(tree) == k
    assert strict_verify(tree, fn).ok


def test_substitute():
    assert substitute(neg_tree(x), "x", one()) == neg_tree(one())


@pytest.fixture(scope="module")
def lib():
    if not DB.exists():
        pytest.skip("registry.db not built")
    return Library.from_registry(DB)


def _target(fn):
    return np.array(raw_sig_of_callable(lambda e: fn(e["x"], e["y"])))


def test_one_level_finds_subtraction(lib):
    r = search(lib, _target(lambda x, y: x - y), lambda x, y: x - y, levels=1)
    assert r.internals == 5


def test_one_level_finds_negation_at_k17(lib):
    r = search(lib, _target(lambda x, y: -x), lambda x, y: -x, levels=1)
    assert r.internals == 8 and r.depth == 6
    assert r.exhaustive_below == 8   # nothing with <= 7 internals


@pytest.mark.parametrize("fn", [lambda x, y: x * y, lambda x, y: 1 / x])
def test_two_level_finds_eight_internal_constructions(lib, fn):
    r = search(lib, _target(fn), fn, levels=2, small_max=1)
    assert r.internals == 8


# --- Domain grading and branch flags -------------------------------------

from eml.compact import add_global_tree, neg_global_tree
from eml.domain import classify
from eml.constants import log_template


@pytest.mark.parametrize("tree,grade", [
    (mul_tree(x, y), 0), (reciprocal_tree(x), 0), (neg_global_tree(x), 0),
    (add_global_tree(x, y), 0), (add_tree(x, one()), 0),
    (neg_tree(x), 1), (log_template(x), 1),
])
def test_domain_grade(tree, grade):
    assert classify(tree).grade == grade


def test_root_path_rule_would_misclassify_strip_negation():
    # Every log reached from the root through right children has a constant
    # argument, yet the tree is wrong off the strip.
    far = [{"x": mp.mpc(1, 5), "y": mp.mpc(1, 0)}]
    assert not strict_verify(neg_tree(x), lambda x, y: -x, far).ok


def test_global_gadgets_hold_far_off_the_strip():
    far = [{"x": mp.mpc(-5, 11), "y": mp.mpc(4, -9)}, {"x": mp.mpc(3, -12), "y": mp.mpc(-6, 7)}]
    assert strict_verify(neg_global_tree(x), lambda x, y: -x, far).ok
    assert strict_verify(add_global_tree(x, y), lambda x, y: x + y, far).ok


def test_wrong_branch_is_flagged_not_discarded():
    # Strip negation computes -x + 2*pi*i*k with k = round(Im x / 2pi):
    # exact in the strip, the right formula on another branch outside it.
    pts = [{"x": mp.mpc(1, 0.5), "y": mp.mpc(1)}, {"x": mp.mpc(1, 5), "y": mp.mpc(1)},
           {"x": mp.mpc(1, -5), "y": mp.mpc(1)}]
    r = strict_verify(neg_tree(x), lambda x, y: -x, pts)
    assert r.reason == "branch" and r.wrong_branch
    assert r.branch_ks == (0, 1, -1)
