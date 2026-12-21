"""Tests for eml/symmetry.py (Exp 8 symmetry thread)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from eml import symmetry as S
from eml.tree import EML, Leaf, one

ROOT = Path(__file__).resolve().parents[1]
X, Y = Leaf(1), Leaf(2)


# ------------------------------------------------------------------ tree maps

def test_subst_swap_mirror():
    t = EML(X, EML(Y, one()))
    assert S.TRANSFORMS["swap_xy"](t) == EML(Y, EML(X, one()))
    assert S.mirror(t) == EML(EML(one(), Y), X)
    assert S.mirror(S.mirror(t)) == t
    assert S.TRANSFORMS["exp_x"](X) == EML(X, one())


def test_canonical_rule_ignores_renaming_and_orientation():
    a, b = EML(X, Y), EML(Y, one())
    swap = S.TRANSFORMS["swap_xy"]
    assert S.canonical_rule(a, b) == S.canonical_rule(swap(b), swap(a))
    assert S.canonical_rule(a, b) != S.canonical_rule(a, EML(X, one()))


def test_mirror_exchanges_the_two_compositions():
    # mirror(L(exp x)) = exp(L x): the strip law L(exp x) = x mirrors to the
    # global law exp(L x) = x
    assert S.mirror(S.L(S.E(X))) == S.E(S.L(X))


# ------------------------------------------------------------------ operator

def test_conjugation_of_the_operator():
    a, b = S._acb(0.3 + 0.7j), S._acb(-1.2 + 0.4j)
    assert S.verdict(S.eml_ball(S.conj(a), S.conj(b)), S.conj(S.eml_ball(a, b))) == "equal"
    cut = S._acb(-2.5 + 0j)
    lhs, rhs = S.eml_ball(S.conj(a), S.conj(cut)), S.conj(S.eml_ball(a, cut))
    assert S.verdict(lhs, rhs) == "differ"
    assert S.verdict(lhs, S._arith(lambda: rhs - S.two_pi_i())) == "equal"
    assert S.verdict(lhs, S.conj(S.eml_ball(a, cut, low=True))) == "equal"


def test_L_of_minus_one_on_both_branches():
    v, sites = S.ball(S.L(X), {1: -1 + 0j})
    v_low, _ = S.ball(S.L(X), {1: -1 + 0j}, flip=True)
    assert sites >= 1
    assert abs(S.to_complex(v) - (-np.pi * 1j)) < 1e-15        # Lean wTree_eval
    assert abs(S.to_complex(v_low) - (np.pi * 1j)) < 1e-15


def test_operator_checks_have_no_counterexample():
    op = S.operator_checks(60, seed=3)
    for k in ("conj_off_cut", "periodic_left", "right_translate_real",
              "right_translate_complex_unwound", "dml_is_neg_swapped_eml",
              "conj_on_cut_minus_2pi_i", "conj_on_cut_via_low_branch"):
        assert op[k]["differ"] == 0 and op[k]["equal"] > 0, k
    assert op["conj_on_cut_naive"]["equal"] == 0


def test_eval_conj_on_random_trees():
    res = S.tree_conj_checks(40, size=6, seed=1)
    for kind, d in res.items():
        assert d["theorem_differ"] == 0, kind
    assert res["real"]["naive_differ"] > 0           # the cut is reached from real inputs


# ------------------------------------------------------------------ law set

@pytest.fixture(scope="module")
def rules():
    return S.load_rules(ROOT / "laws" / "rules_n6_xy.json")


def test_rules_hold_with_the_other_branch(rules):
    r = S.conj_action_xy(rules[:6], n_random=2)
    assert r["hold_with_low_branch_on_all_claimed_strata"] == 6
    assert r["eval_conj_checks"]["differ"] == 0


def test_i_to_minus_i_is_not_a_symmetry_of_the_i_laws():
    ri = {r.name: r for r in S.load_rules(ROOT / "laws" / "rules_n6_xi.json")}
    res = S.conj_action_xi([ri["lawi_82"], ri["lawi_0"]], n_random=2)
    assert res["invariant_under_i_to_minus_i"] == 1
    assert res["failures"][0]["name"] == "lawi_82"
    assert res["rule_strata_failing_with_minus_i_and_low_branch"] == 0


def test_stored_i_rule_with_probe_counterexample():
    # lawi_1149 claims pos_real and neg_real; at x = -0.37 (a main probe that
    # the float pipeline marked unevaluable) the two sides differ by 2 pi i.
    # It is refuted now, so it is only in the full (audit) listing.
    ri = {r.name: r for r in S.load_rules(ROOT / "laws" / "rules_n6_xi.json", live_only=False)}
    assert "lawi_1149" not in {r.name for r in S.load_rules(ROOT / "laws" / "rules_n6_xi.json")}
    r = ri["lawi_1149"]
    a, _ = S.ball(r.lhs, {1: -0.37 + 0j, 8: 1j})
    b, _ = S.ball(r.rhs, {1: -0.37 + 0j, 8: 1j})
    assert S.verdict(a, b) == "differ"
    assert abs(S.to_complex(a) - S.to_complex(b) - 2j * np.pi) < 1e-12


def test_mirror_image_of_strip_law_is_global(rules):
    r6 = next(r for r in rules if r.name == "law_6")
    recs = S.transform_images([r6], ["mirror", "swap_xy"], workers=1)
    m = next(r for r in recs if r["transform"] == "mirror")
    assert r6.label == "strip" and m["image_label"] == "global"
    assert next(r for r in recs if r["transform"] == "swap_xy")["kind"] in (
        "fixed", "fixed_up_to_renaming")


def test_bicyclic_relation():
    # exp(L x) = x everywhere (x != 0); L(exp x) = x only on the strip
    for z in (0.4 + 0.3j, -1.5 + 0.2j, 0.7 + 4.0j):
        v, _ = S.ball(S.E(S.L(X)), {1: z})
        assert abs(S.to_complex(v) - z) < 1e-12
    v, _ = S.ball(S.L(S.E(X)), {1: 0.7 + 4.0j})
    assert abs(S.to_complex(v) - (0.7 + 4.0j - 2j * np.pi)) < 1e-12


# ------------------------------------------------------------------ continuous

def test_u1_covariance_types():
    ident = S.arb_u1(X, S.BASE)
    assert ident["type"] == "homogeneous" and abs(ident["degree"] - 1) < 1e-20 and ident["global"]
    inv = S.arb_u1(EML(EML(one(), X), one()), S.BASE)        # 1/x up to the constant e
    assert inv["type"] == "homogeneous" and abs(inv["degree"] + 1) < 1e-20 and inv["global"]
    lg = S.arb_u1(S.L(X), S.BASE)
    assert lg["type"] == "log" and abs(lg["coefficient"] - 1) < 1e-20 and not lg["global"]
    assert S.arb_u1(EML(X, one()), S.BASE)["type"] == "none"


def test_so2_invariant():
    assert S.arb_so2(S.so2_invariant_tree())
    assert not S.arb_so2(EML(X, Y))
    assert not S.arb_so2(X)


def test_dual_operator_constants():
    d = S.dual_constant_sets(5)
    assert d["eml_e_size"] == 1 and d["dml_minus_e_size"] == 1
    assert d["eml_new_values_per_size"][:3] == [1, 2, 5]
