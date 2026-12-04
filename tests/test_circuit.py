import mpmath as mp

from eml import compact as C
from eml.circuit import Circuit
from eml.exact_eval import evaluate as exact
from eml.tree import EML, Leaf, pretty


def test_hash_consing_shares_identical_subtrees():
    c = Circuit()
    a = c.from_tree(C.mul_tree(C.e_tree(), C.e_tree()))
    b = c.from_tree(C.mul_tree(C.e_tree(), C.e_tree()))      # fresh objects, same tree
    assert a == b
    assert c.gates(a) < c.sizes()[a]                         # e is wired once


def test_round_trip_and_values_match_exact_evaluator():
    t = C.div_tree(C.two_nine_tree(), C.reciprocal_tree(C.e_tree()))
    c = Circuit()
    r = c.from_tree(t)
    assert pretty(c.to_tree(r)) == pretty(t)
    vals, _ = c.evaluate(40)
    with mp.workdps(40):
        assert abs(vals[r] - exact(t)) < mp.mpf(10) ** -35


def test_shared_memo_survives_garbage_collection():
    c, memo = Circuit(), {}
    ids = [c.from_tree(f(), memo) for f in (C.e_tree, C.neg_one_tree, C.pi_compact_tree)]
    for i, f in zip(ids, (C.e_tree, C.neg_one_tree, C.pi_compact_tree)):
        assert pretty(c.to_tree(i)) == pretty(f())


def test_cut_sites_inside_log_template_are_safe():
    # 9801 / 3120: div_tree takes L(e - log b) with e - log b < 0, on the cut.
    big = C.mul_tree(C.nat_tree(40), C.nat_tree(78))
    c = Circuit()
    r = c.from_tree(C.div_tree(C.nat_tree(99), big))
    vals, sites = c.evaluate(40)
    flipped, _ = c.evaluate(40, flip=True)
    assert sites and c.cut_sites_safe(r, sites)
    with mp.workdps(40):
        assert abs(vals[r] - mp.mpf(99) / 3120) < mp.mpf(10) ** -30
        assert abs(flipped[r] - vals[r]) < mp.mpf(10) ** -30


def test_ball_encloses_exact_value_and_matches_mpmath():
    from flint import arb, ctx
    t = C.div_tree(C.nat_tree(99), C.mul_tree(C.nat_tree(40), C.nat_tree(78)))
    c = Circuit()
    r = c.from_tree(t)
    balls, bsites = c.evaluate_ball(200)
    vals, msites = c.evaluate(60)
    assert bsites == msites
    old, ctx.prec = ctx.prec, 200
    try:
        assert balls[r].real.contains(arb(99) / 3120) and balls[r].imag.contains(0)
        assert balls[r].rad() < arb(10) ** -50
    finally:
        ctx.prec = old


def test_ball_exact_negative_reals_take_principal_branch():
    # L(-1) = -pi i (Lean wTree_eval): both of its logs see exact negative reals.
    from flint import arb, ctx
    c = Circuit()
    r = c.from_tree(C.neg_pi_i_tree())
    v, sites = c.evaluate_ball(200)
    assert len(sites) == 2 and not c.cut_sites_safe(r, sites)
    old, ctx.prec = ctx.prec, 200
    try:
        assert v[r].imag.contains(-arb.pi()) and v[r].real.contains(0)
    finally:
        ctx.prec = old


def test_ball_known_values_keep_full_precision():
    from flint import arb, ctx
    c = Circuit()
    r = c.from_tree(C.e_tree())
    with mp.workdps(60):
        e60 = mp.e + 0
    v, _ = c.evaluate_ball(200, known={r: e60})
    old, ctx.prec = ctx.prec, 200
    try:
        assert abs(v[r].real - arb.const_e()) < arb(10) ** -55
    finally:
        ctx.prec = old


def test_exposed_log_on_cut_is_not_safe():
    c = Circuit()
    r = c.from_tree(EML(Leaf(0), C.neg_one_tree()))          # e - Log(-1): the branch matters
    _, sites = c.evaluate(30)
    assert r in sites and not c.cut_sites_safe(r, sites)
