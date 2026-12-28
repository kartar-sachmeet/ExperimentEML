"""Exp 8 laws pipeline: enumerator, filter chain, rule selection, Lean."""
import os
import shutil
import sys
import unittest
from math import comb
from pathlib import Path

import mpmath as mp
import numpy as np

from eml import boundary, certify_laws, compact, laws, ruler, schemas
from eml.constants import log_template as L
from eml.lawlib import STRATA, LawLibrary, Points
from eml.tree import EML, Leaf, one, var

x, y, z, ONE = var("x"), var("y"), var("z"), one()
E = EML(ONE, ONE)
ALL = tuple(STRATA)


def catalan(n):
    return comb(2 * n, n) // (n + 1)


class LibraryTests(unittest.TestCase):
    def test_every_tree_is_kept(self):
        lib = LawLibrary.build(4)
        for n in range(5):
            self.assertEqual(int((lib.internals == n).sum()), catalan(n) * 2 ** (n + 1))

    def test_library_values_match_tree_evaluation(self):
        lib = LawLibrary.build(4)
        from eml.lawlib import vec_eval
        for i in range(0, len(lib), 37):
            v, _, bad, amb = vec_eval(lib.tree(i), lib.points.x, lib.points.y)
            ok = ~(bad | amb | lib.bad[i] | lib.amb[i])
            np.testing.assert_allclose(v[ok], lib.vals[i][ok], rtol=1e-12)


class FilterChainTests(unittest.TestCase):
    def test_exp_of_log_template_is_global(self):
        idn = laws.judge(EML(L(x), ONE), x)
        self.assertEqual(idn.label, "global")

    def test_log_template_of_exp_is_strip_only_with_unwinding(self):
        idn = laws.judge(L(EML(x, ONE)), x)
        self.assertEqual(idn.label, "strip")
        self.assertIn("generic", idn.fails)
        self.assertTrue(idn.unwinding and any(idn.unwinding))

    def test_hash_collision_pair_is_rejected(self):
        idn = laws.judge(EML(ONE, EML(EML(E, ONE), ONE)), EML(E, EML(E, ONE)))
        self.assertFalse(idn.alive)
        self.assertEqual(idn.rejected_by(), "signature")

    def test_near_miss_is_caught_at_fifty_digits(self):
        eps = EML(E, EML(EML(E, ONE), EML(EML(EML(ONE, EML(EML(E, ONE), ONE)), ONE), ONE)))
        fake = EML(compact.neg_log_tree(x), EML(eps, ONE))     # 1/x - 1.04e-12
        idn = laws.judge(fake, compact.reciprocal_tree(x))
        self.assertFalse(idn.alive)
        self.assertIn("mpmath", idn.reason.values())

    def test_tiny_nonzero_side_is_not_zero(self):
        # exp(exp(u)) is never 0, but on the negative reals it is 1e-38..1e-23,
        # inside an absolute 50-digit tolerance; the 100-digit confirmation
        # (noise shrinks, a real difference does not) rejects it.
        u = EML(ONE, EML(EML(EML(x, var("y")), var("y")), ONE))
        lhs, zero = EML(EML(u, ONE), ONE), EML(ONE, EML(E, ONE))
        self.assertEqual(laws._mp_compare(lhs, zero, -0.37, -1.46), "differ")
        self.assertNotIn("neg_real", laws.judge(lhs, zero).holds)

    def test_log_template_is_log_off_the_negative_axis_only(self):
        prof = laws.profile_against(L(x), np.log, mp.log, target_sites=(x,))   # Log's cut: x < 0
        self.assertTrue(prof["neg_real"].startswith("fails"))
        self.assertTrue(all(prof[s] == "holds" for s in STRATA if s != "neg_real"))


# The size-5 rule the n=6 {1,x,y} soundness re-check caught: true on the real
# line, false on the imaginary axis in a band next to a cut crossing.
_U = EML(EML(x, x), y)
BAND_L = EML(y, EML(EML(y, _U), ONE))
BAND_R = EML(ONE, EML(EML(ONE, _U), ONE))


class FlaggedProbeTests(unittest.TestCase):
    """Probes the float evaluator flags are re-checked in mpmath, not skipped."""

    # The four {1,x,i} pairs stored as rules before this filter existed; they
    # differ by 2*pi*i (first) or by ~2.3 (others) at x = +-0.37, a probe floats flag.
    PAIRS = (("ffffff0001ffffff0001080000", "ffff0801ffffff0801ff080000"),
             ("ff00ffff0808ffffff08080100", "ff00ffff0801ffffff08010100"),
             ("ff01ffff0808ffffff08080100", "ff01ffff0801ffffff08010100"),
             ("ff08ffff0808ffffff08080100", "ff08ffff0801ffffff08010100"))

    def test_four_former_xi_rules_fail_at_flagged_probes(self):
        from eml.canonical import deserialize
        for lh, rh in self.PAIRS:
            idn = laws.judge(deserialize(bytes.fromhex(lh)), deserialize(bytes.fromhex(rh)))
            self.assertEqual(idn.holds, (), lh)
            self.assertEqual(idn.fails, tuple(STRATA), lh)
            # caught at float-flagged points: probes ("flagged") or, since the
            # boundary filter re-checks its flagged points too, "boundary".
            self.assertTrue({"flagged", "boundary"} & set(idn.reason.values()), lh)


class BoundaryTests(unittest.TestCase):
    def test_cut_band_counterexample_is_found(self):
        ce = boundary.search(BAND_L, BAND_R, "imag_axis", laws._mp_compare)
        self.assertIsNotNone(ce)
        self.assertEqual(laws._mp_compare(BAND_L, BAND_R, *ce), "differ")

    def test_no_counterexample_where_the_rule_holds(self):
        self.assertIsNone(boundary.search(BAND_L, BAND_R, "pos_real", laws._mp_compare))
        self.assertIsNone(boundary.search(EML(L(x), ONE), x, "generic", laws._mp_compare))

    def test_judge_rejects_the_band_stratum(self):
        idn = laws.judge(BAND_L, BAND_R)
        self.assertEqual(idn.reason["imag_axis"], "boundary")
        self.assertIn("pos_real", idn.holds)


class Mod2PiTests(unittest.TestCase):
    def test_real_line_rule_is_global_mod_2pi(self):
        lhs, rhs = EML(y, EML(EML(y, x), ONE)), EML(ONE, EML(EML(ONE, x), ONE))
        idn = laws.judge(lhs, rhs)
        self.assertEqual(idn.label, "real-line")
        self.assertTrue(idn.mod2pi)

    def test_different_functions_are_not_mod_2pi(self):
        self.assertFalse(laws._mod2pi(laws.Identity(EML(x, ONE), EML(y, ONE))))

    def test_mod2pi_rule_fires_without_stratum_guard(self):
        # r: eml(y, eml(eml(y, x), 1)) = eml(1, eml(eml(1, x), 1)) on the real
        # line; instance y := exp(x) leaves the real-line guard on imag-axis probes.
        lhs, rhs = EML(y, EML(EML(y, x), ONE)), EML(ONE, EML(EML(ONE, x), ONE))
        prof = ("pos_real", "neg_real", "imag_axis")
        ex = EML(x, ONE)
        inst = (EML(ex, EML(EML(ex, x), ONE)), rhs)
        guarded = ruler.Rule(lhs, rhs, prof)
        free = ruler.Rule(lhs, rhs, prof, free=True)
        # pos_real: x > 0 and exp(x) > 0 lie jointly in pos_real -> fires.
        self.assertTrue(ruler.derivable(*inst, ("pos_real",), [free], ruler.Budget())[0])
        # neg_real: x < 0 but exp(x) > 0 -- a mixed tuple the verifier never
        # judged (joint guard) -> does not fire.
        self.assertFalse(ruler.derivable(*inst, ("neg_real",), [free], ruler.Budget())[0])
        ok, st = ruler.derivable(*inst, ("pos_real", "neg_real", "imag_axis"), [guarded],
                                 ruler.Budget())
        self.assertFalse(ok)


class SchemaTests(unittest.TestCase):
    def test_lgg_shares_variables_across_sides(self):
        a = (EML(EML(x, ONE), EML(x, y)), EML(x, ONE))
        b = (EML(EML(y, ONE), EML(y, y)), EML(y, ONE))
        t: dict = {}
        g = schemas.canonical(schemas.lgg(a[0], b[0], t), schemas.lgg(a[1], b[1], t))
        self.assertEqual(g[:2], (EML(EML(x, ONE), EML(x, y)), EML(x, ONE)))

    def test_third_variable_from_differing_subterms(self):
        a = (EML(x, EML(y, ONE)), EML(ONE, EML(y, ONE)))
        b = (EML(x, EML(y, x)), EML(ONE, EML(y, x)))
        t: dict = {}
        g = schemas.canonical(schemas.lgg(a[0], b[0], t), schemas.lgg(a[1], b[1], t))
        self.assertEqual(g, (EML(x, EML(y, z)), EML(ONE, EML(y, z)), 3))

    def test_three_variable_identity_is_judged(self):
        # exp(L(eml(x, y))) = eml(x, y) with z unused on one side is not a
        # schema; exp(L x) = x substituted at z holds globally.
        idn = laws.judge(EML(L(EML(z, y)), ONE), EML(z, y))
        self.assertEqual(idn.label, "global")


class ImaginaryLeafTests(unittest.TestCase):
    I = Leaf(8)

    def test_i_leaf_has_the_goedel_number_of_its_expansion(self):
        from eml.godel import godel_encode
        self.assertEqual(godel_encode(EML(self.I, x)), godel_encode(EML(compact.i_compact_tree(), x)))

    def test_i_is_a_constant_not_a_pattern_variable(self):
        r = ruler.Rule(EML(L(self.I), ONE), self.I, ALL)
        self.assertEqual(r.dirs[0][1], self.I)
        self.assertEqual(ruler._vars(r.lhs), frozenset())

    def test_exp_log_i_is_ground_and_global(self):
        idn = laws.judge(EML(L(self.I), ONE), self.I)
        self.assertEqual((idn.label, idn.category), ("global", "ground"))


class RulerTests(unittest.TestCase):
    def test_instance_of_a_rule_is_derivable(self):
        k1 = ruler.Rule(EML(L(x), ONE), x, ALL)
        ok, st = ruler.derivable(EML(L(EML(x, ONE)), ONE), EML(x, ONE), ALL, [k1], ruler.Budget())
        self.assertTrue(ok)

    def test_global_rule_does_not_fire_at_its_excluded_point(self):
        # exp(L z) = z fails at z = 0 (L(0) = L(Log 1) ...): instance check blocks it.
        k1 = ruler.Rule(EML(L(x), ONE), x, ALL)
        zero = L(ONE)                                            # the constant 0
        ok, st = ruler.derivable(EML(L(zero), ONE), zero, ALL, [k1], ruler.Budget())
        self.assertFalse(ok)
        self.assertGreater(st.blocked_numeric, 0)

    def test_strip_rule_needs_its_guard(self):
        k2 = ruler.Rule(L(EML(x, ONE)), x, ("strip", "pos_real", "neg_real"))
        # L(exp(L x)) = L x where L(x) is provably in one held stratum: on
        # pos_real, L(x) is real, so in the strip and off the (unclaimed)
        # imaginary axis.  (On generic, L(x) may lie on the imaginary axis,
        # |x| = 1, which k2 does not claim: not provable, so not derived.)
        ctx = ("pos_real",)
        ok, _ = ruler.derivable(L(EML(L(x), ONE)), L(x), ctx, [k2], ruler.Budget())
        self.assertTrue(ok)
        ok, st = ruler.derivable(L(EML(L(x), ONE)), L(x), ALL, [k2], ruler.Budget())
        self.assertFalse(ok)
        self.assertGreater(st.blocked_guard, 0)

    def test_selection_is_deterministic_and_finds_known_laws(self):
        lib = LawLibrary.build(4)
        alive = [i for i in laws.mine(lib, random_search=False).identities if i.alive]
        a = ruler.select(alive, ruler.Budget(), allow_probes_only=True)
        b = ruler.select(alive, ruler.Budget(), allow_probes_only=True)
        key = lambda s: [(r.lhs, r.rhs) for r in s.rules]
        self.assertEqual(key(a), key(b))
        pairs = {(r.lhs, r.rhs): r.identity.label for r in a.rules}
        self.assertEqual(pairs.get((EML(L(x), ONE), x)), "global")
        self.assertEqual(pairs.get((L(EML(x, ONE)), x)), "strip")


class LeanTextTests(unittest.TestCase):
    def test_strip_theorem_rewrites_inner_log_exp_first(self):
        src, desc = certify_laws.theorem("k2", L(EML(x, ONE)), x, ("strip", "pos_real", "neg_real"))
        self.assertEqual(desc, "strip |Im| < pi, off the imaginary axis")   # imag_axis not claimed
        i = src.index("(x := env 0)")
        j = src.index("(x := Complex.exp (1) - (env 0))")
        self.assertLess(i, j)

    @unittest.skipUnless(shutil.which(certify_laws.LAKE) or Path(certify_laws.LAKE).exists(),
                         "lake not available")
    @unittest.skipUnless(os.environ.get("EML_LEAN_TESTS"), "set EML_LEAN_TESTS=1 (about 1 min)")
    def test_known_laws_prove_in_lean(self):
        out = certify_laws.certify([("k1", EML(L(x), ONE), x, ALL),
                                    ("k2", L(EML(x, ONE)), x, ("strip", "pos_real", "neg_real"))])
        self.assertEqual(out["k1"]["status"], "proved")
        self.assertEqual(out["k2"]["status"], "proved")

    @unittest.skipUnless(shutil.which(certify_laws.LAKE) or Path(certify_laws.LAKE).exists(),
                         "lake not available")
    @unittest.skipUnless(os.environ.get("EML_LEAN_TESTS"), "set EML_LEAN_TESTS=1 (about 1 min)")
    def test_exp_lifted_law_proves_and_false_one_fails(self):
        lhs, rhs = EML(y, EML(EML(y, x), ONE)), EML(ONE, EML(EML(ONE, x), ONE))
        out = certify_laws.certify([("r", lhs, rhs, ("pos_real", "neg_real")),
                                    ("bad", EML(x, ONE), EML(y, ONE), ALL)],
                                   lifted={"r", "bad"})
        self.assertEqual(out["r_exp"]["status"], "proved")
        self.assertEqual(out["bad_exp"]["status"], "conjecture")


# ---------------------------------------------------------------- one chain

NEAR_ZERO_U = EML(ONE, EML(EML(EML(x, y), y), ONE))
NEAR_ZERO = (EML(EML(NEAR_ZERO_U, ONE), ONE), EML(ONE, EML(E, ONE)))   # exp(exp(u)) vs 0


def _as_fn(tree):
    """A tree as a target function of ``(x, y, z)`` (float and 50/100-digit)."""
    from eml import exact_eval
    from eml.lawlib import vec_eval

    def f_np(a, b, c):
        v, _, bad, amb = vec_eval(tree, a, b, z=c)
        return np.where(bad | amb, np.nan, v)

    def f_mp(a, b, c):
        return exact_eval.evaluate(tree, {"x": a, "y": b, "z": c},
                                   max_exp=1e5, underflow=mp.mpf("1e-200"))
    return f_np, f_mp


def _deser(h):
    from eml.canonical import deserialize
    return deserialize(bytes.fromhex(h))


class SharedChainTests(unittest.TestCase):
    """``profile_against`` and ``judge`` are one filter chain: same comparison,
    same flagged-probe handling, so the same verdict on every stratum."""

    def assert_same_verdicts(self, lhs, rhs):
        idn = laws.judge(lhs, rhs)
        prof = laws.profile_against(lhs, *_as_fn(rhs), diagonal=False,
                                    target_sites=boundary.log_sites(rhs))
        self.assertEqual(prof, laws.verdicts(idn))
        return idn, prof

    def test_near_zero_fixture(self):
        idn, prof = self.assert_same_verdicts(*NEAR_ZERO)
        self.assertNotEqual(prof["neg_real"], "holds")

    def test_cut_band_fixture(self):
        idn, prof = self.assert_same_verdicts(BAND_L, BAND_R)
        self.assertEqual(prof["imag_axis"], "fails: boundary")
        self.assertEqual(prof["pos_real"], "holds")

    def test_flagged_probe_fixtures(self):
        for lh, rh in FlaggedProbeTests.PAIRS:
            idn, prof = self.assert_same_verdicts(_deser(lh), _deser(rh))
            self.assertNotIn("holds", prof.values(), lh)
            self.assertTrue({"fails: flagged", "fails: boundary"} & set(prof.values()), lh)

    def test_true_law_control(self):
        idn, prof = self.assert_same_verdicts(EML(L(x), ONE), x)
        self.assertEqual(prof["generic"], "holds")

    def test_ambiguous_target_is_unchecked_never_holds(self):
        from eml import exact_eval
        f_np, _ = _as_fn(EML(x, ONE))

        def f_mp(a, b, c):
            raise exact_eval.Ambiguous("cut")
        prof = laws.profile_against(EML(x, ONE), f_np, f_mp, diagonal=False, target_sites=())
        self.assertNotIn("holds", prof.values())
        self.assertTrue(all(v == "unchecked: cut-ambiguous" for v in prof.values()), prof)


class LabelTests(unittest.TestCase):
    def idn(self, **status):
        st = {s: "holds" for s in STRATA}
        st.update(status)
        return laws.Identity(x, x, st, {s: "" if v == "holds" else "unevaluable" for s, v in st.items()})

    def test_every_stratum_holds_is_global(self):
        self.assertEqual(self.idn().label, "global")

    def test_unchecked_stratum_is_not_global(self):
        i = self.idn(imag_axis="unchecked")
        self.assertEqual(i.label, "generic-partial")
        self.assertEqual(i.record()["label"], "generic-partial")

    def test_missing_stratum_is_not_global(self):
        i = self.idn()
        del i.status["neg_real"]
        self.assertEqual(i.label, "generic-partial")

    def test_failing_stratum_is_off_cut(self):
        self.assertEqual(self.idn(neg_real="fails").label, "off-cut")

    def test_no_held_stratum_with_an_unchecked_one_is_unverified_not_rejected(self):
        st = {s: "fails" for s in STRATA}
        st["neg_real"] = "unchecked"
        i = self.idn(**st)
        self.assertEqual(i.label, "unverified")
        self.assertEqual(self.idn(**{s: "fails" for s in STRATA}).label, "rejected")

    def test_unverified_grade(self):
        from eml import rulebook
        st = {s: "fails" for s in STRATA}
        st["neg_real"] = "unchecked"
        rec = dict(self.idn(**st).record(), verification="sampled")
        self.assertEqual(rulebook.grade(rec), "unverified")


class FlaggedCapTests(unittest.TestCase):
    """The cap on mpmath re-checks of flagged random points is explicit."""

    def test_overflowing_law_is_not_held_where_mpmath_overflows_too(self):
        t = EML(EML(EML(x, ONE), ONE), ONE)                  # exp exp exp x: overflows
        idn = laws.judge(EML(L(t), ONE), t)
        self.assertIn("generic", idn.unchecked)
        self.assertIn(idn.reason["generic"], ("flagged-unevaluable", "boundary-unevaluable"))
        self.assertEqual(idn.verification, "sampled")
        self.assertNotEqual(idn.label, "global")

    def test_capped_recheck_is_sampled(self):
        # {1,x,y} law_0, eml(y, eml(eml(y, x), 1)) = eml(1, eml(eml(1, x), 1)):
        # thousands of flagged pos_real random points, every re-checked one
        # settled by mpmath, but only MP_UNEVAL are re-checked.
        idn = laws.judge(_deser("ff02ffff020100"), _deser("ff00ffff000100"))
        self.assertIn("pos_real", idn.holds)
        f = idn.flagged_random["pos_real"]
        self.assertGreater(f["flagged"], f["rechecked"])
        self.assertEqual((f["ambiguous"], f["unevaluable"]), (0, 0))
        capped = ["pos_real"]
        self.assertEqual(idn.verification, "sampled")
        rec = idn.record()
        self.assertEqual(rec["verification"], "sampled")
        self.assertEqual(rec["flagged_random"][capped[0]], idn.flagged_random[capped[0]])

    def test_no_random_search_is_probes_only(self):
        self.assertEqual(laws.judge(EML(L(x), ONE), x, random_search=False).verification,
                         "probes-only")

    def test_unflagged_law_is_full(self):
        idn = laws.judge(EML(x, ONE), EML(L(EML(x, ONE)), ONE))
        clean = all(
            f["flagged"] == f["rechecked"] and not f["ambiguous"] and not f["unevaluable"]
            for d in (idn.flagged_random, idn.flagged_boundary) for f in d.values()) \
            and all(c["rechecked"] == c["found"] for c in idn.suspects.values()) \
            and all(idn.wide.get(s, {"no_verdict": 1})["no_verdict"] == 0 for s in idn.holds)
        self.assertEqual(idn.verification, "full" if clean else "sampled")


class RulebookStampTests(unittest.TestCase):
    def test_records_carry_the_verifier_stamp(self):
        rec = laws.judge(EML(L(x), ONE), x).record()
        self.assertEqual(rec["verifier"], laws.VERIFIER_VERSION)

    def test_grades(self):
        from eml import rulebook
        rec = laws.judge(EML(L(x), ONE), x).record()
        self.assertIn(rulebook.grade(rec), ("probes-full", "probes-sampled"))
        old = {k: v for k, v in rec.items() if k != "verifier"}
        self.assertEqual(rulebook.grade(old), "stale-unverified")
        self.assertEqual(rulebook.grade(dict(old, verifier="laws-chain-0")), "stale-unverified")
        dead = laws.judge(*(_deser(h) for h in FlaggedProbeTests.PAIRS[0])).record()
        self.assertEqual(rulebook.grade(dead), "refuted")


# Blocker fixture: d = i e^-12 against Log(exp(x + d)) - Log(exp x), which
# differs by 2 pi i in a band of width |d| below Im x = pi.  Only the RHS
# has the cut crossing, so a target function without cut sites hides it.
_I = Leaf(8)
UNW_D = compact.mul_tree(_I, EML(compact.neg_nat_tree(12), ONE))
UNW_R = compact.subtract_tree(L(EML(compact.add_tree(x, UNW_D), ONE)), L(EML(x, ONE)))


class TargetCutSiteTests(unittest.TestCase):
    def test_judge_finds_the_band(self):
        idn = laws.judge(UNW_D, UNW_R)
        for s in ("generic", "right_half", "imag_axis"):
            self.assertEqual(idn.reason[s], "boundary", s)

    def test_target_without_cut_sites_never_holds(self):
        prof = laws.profile_against(UNW_D, *_as_fn(UNW_R), diagonal=False)
        self.assertNotIn("holds", prof.values(), prof)
        self.assertIn("unchecked: boundary-incomplete", prof.values())

    def test_target_with_cut_sites_matches_judge(self):
        prof = laws.profile_against(UNW_D, *_as_fn(UNW_R), diagonal=False,
                                    target_sites=boundary.log_sites(UNW_R))
        self.assertEqual(prof, laws.verdicts(laws.judge(UNW_D, UNW_R)))


def _random_marked_target(exc):
    """exp(x), except at the random points of every stratum: NaN in float,
    ``exc`` in mpmath (so those flagged points get no verdict)."""
    from eml import exact_eval  # noqa: F401
    marked = set()
    for s in STRATA:
        marked |= {complex(v) for v in laws.random_points(s)[0][:50]}
    arr = np.array(sorted(marked, key=lambda c: (c.real, c.imag)))

    def f_np(a, b, c):
        with np.errstate(all="ignore"):
            return np.where(np.isin(a, arr), np.nan, np.exp(a))

    def f_mp(a, b, c):
        if complex(a) in marked:
            raise exc
        return mp.exp(a)
    return f_np, f_mp


class NoVerdictTests(unittest.TestCase):
    """A flagged point whose mpmath re-check reaches no verdict (ambiguous or
    unevaluable) leaves the stratum unchecked, never holds."""

    def test_ambiguous_flagged_random_point(self):
        from eml import exact_eval
        prof = laws.profile_against(EML(x, ONE), *_random_marked_target(exact_eval.Ambiguous("cut")),
                                    diagonal=False, target_sites=())
        self.assertEqual(prof["generic"], "unchecked: flagged-ambiguous", prof)

    def test_unevaluable_flagged_random_point(self):
        prof = laws.profile_against(EML(x, ONE), *_random_marked_target(OverflowError()),
                                    diagonal=False, target_sites=())
        self.assertEqual(prof["generic"], "unchecked: flagged-unevaluable", prof)

    def test_lawi_118_pos_real_is_not_held(self):
        idn = laws.judge(_deser("ffffff0108ffffff0108010000"), _deser("01"))
        self.assertNotIn("pos_real", idn.holds)
        self.assertNotEqual(idn.label, "global")

    def test_unevaluable_flagged_main_probe(self):
        from eml import rulebook
        pts = Points.default()
        pts.x[pts.cols(["pos_real"])[0]] = 100001
        ex = EML(x, ONE)
        idn = laws.judge(EML(L(ex), ONE), ex, points=pts)
        self.assertEqual(idn.status["pos_real"], "unchecked")
        self.assertEqual(idn.reason["pos_real"], "flagged-unevaluable")
        self.assertNotEqual(idn.label, "global")
        self.assertNotEqual(rulebook.grade(idn.record()), "probes-full")

    def test_unevaluable_flagged_main_probe_in_profile(self):
        pts = Points.default()
        c = pts.cols(["pos_real"])[0]
        bad = complex(pts.x[c])

        def f_np(a):
            with np.errstate(all="ignore"):
                return np.where(a == bad, np.nan, np.exp(a))

        def f_mp(a):
            if complex(a) == bad:
                raise OverflowError
            return mp.exp(a)
        prof = laws.profile_against(EML(x, ONE), f_np, f_mp, pts, target_sites=())
        self.assertEqual(prof["pos_real"], "unchecked: flagged-unevaluable")


class GradeTests(unittest.TestCase):
    def test_only_full_and_sampled_are_positive(self):
        from eml import rulebook
        rec = laws.judge(x, x, random_search=False).record()
        self.assertEqual(rec["verification"], "probes-only")
        self.assertEqual(rulebook.grade(rec), "probes-only")
        for v in (None, "bogus"):
            r = dict(rec, verification=v)
            self.assertEqual(rulebook.grade(r), "stale-unverified", v)
        self.assertEqual(rulebook.grade(dict(rec, verification="full")), "probes-full")
        self.assertEqual(rulebook.grade(dict(rec, verification="sampled")), "probes-sampled")
        self.assertEqual(rulebook.grade(dict(rec, verification="full", label="rejected")), "refuted")
        self.assertNotIn("probes-only", rulebook.POSITIVE)


class GuardTests(unittest.TestCase):
    def test_empty_profile_has_no_lean_statement(self):
        with self.assertRaises(certify_laws.Unguardable):
            certify_laws.guards([], {0})

    def test_generic_without_a_planar_stratum_has_no_lean_statement(self):
        with self.assertRaises(certify_laws.Unguardable):
            certify_laws.guards([s for s in STRATA if s != "strip"], {0})

    def test_full_and_line_profiles_still_guard(self):
        self.assertEqual(certify_laws.guards(list(STRATA), {0})[0], [])
        hyps, _ = certify_laws.guards([s for s in STRATA if s != "neg_real"], {0})
        self.assertEqual(len(hyps), 1)


# ---------------------------------------------------------------- round 3

def _exact(tree, a, b, c):
    from eml import exact_eval
    return exact_eval.evaluate(tree, {"x": a, "y": b, "z": c}, max_exp=1e5,
                               underflow=mp.mpf("1e-200"))


class InconclusiveRecheckTests(unittest.TestCase):
    """Boundary and random-suspect re-checks: flagged points go to the exact
    evaluator, and a re-check without a verdict leaves the stratum unchecked."""

    JUDGE_FAILS = ("generic", "right_half", "imag_axis")

    def test_flagged_boundary_points_are_rechecked(self):
        # Repro A: float NaN wherever |rhs| > 1 (exactly the 2 pi i band).
        from eml.lawlib import vec_eval

        def f_np(a, b, c):
            v, _, bad, amb = vec_eval(UNW_R, a, b, z=c)
            with np.errstate(all="ignore"):
                return np.where(bad | amb | (np.abs(v) > 1), np.nan, v)
        prof = laws.profile_against(UNW_D, f_np, lambda a, b, c: _exact(UNW_R, a, b, c),
                                    diagonal=False, target_sites=boundary.log_sites(UNW_R))
        for s in self.JUDGE_FAILS:
            self.assertEqual(prof[s], "fails: boundary", (s, prof))

    def test_ambiguous_boundary_witness_is_unchecked(self):
        # Repro B: float values kept, the exact evaluator is ambiguous at the witnesses.
        from eml import exact_eval
        f_np, _ = _as_fn(UNW_R)
        d = complex(_exact(UNW_D, 0, 0, 0))

        def f_mp(a, b, c):
            v = _exact(UNW_R, a, b, c)
            if abs(complex(v) - d) > 1:
                raise exact_eval.Ambiguous("witness")
            return v
        prof = laws.profile_against(UNW_D, f_np, f_mp, diagonal=False,
                                    target_sites=boundary.log_sites(UNW_R))
        for s in self.JUDGE_FAILS:
            self.assertEqual(prof[s], "unchecked: boundary-ambiguous", (s, prof))

    def test_one_conclusive_exact_probe_is_not_enough(self):
        pts = Points.default()
        ok = {complex(pts.x[pts.cols([s], "hold")[0]]) for s in STRATA}

        def f_mp(a):
            if complex(a) not in ok:
                raise OverflowError
            return mp.exp(a)
        prof = laws.profile_against(EML(x, ONE), np.exp, f_mp, pts, target_sites=())
        self.assertTrue(all(v == "unchecked: exact-inconclusive" for v in prof.values()), prof)
        self.assertGreaterEqual(laws.MIN_EXACT, 2)

    def test_ambiguous_random_suspect_is_unchecked(self):
        from eml import exact_eval
        marked = {complex(v) for v in laws.random_points("generic")[0][:3]}
        arr = np.array(list(marked))

        def f_np(a):
            with np.errstate(all="ignore"):
                return np.exp(a) + np.isin(a, arr) * 1.0

        def f_mp(a):
            if complex(a) in marked:
                raise exact_eval.Ambiguous("suspect")
            return mp.exp(a)
        prof = laws.profile_against(EML(x, ONE), f_np, f_mp, target_sites=())
        self.assertEqual(prof["generic"], "unchecked: suspect-ambiguous", prof)


class BoundaryCompletenessTests(unittest.TestCase):
    def test_unknown_sites_without_random_search(self):
        prof = laws.profile_against(UNW_D, *_as_fn(UNW_R), diagonal=False, random_search=False)
        self.assertNotIn("holds", prof.values(), prof)
        self.assertIn("unchecked: boundary-incomplete", prof.values())

    def test_no_random_search_is_probes_only(self):
        prof = laws.profile_against(EML(x, ONE), np.exp, mp.exp, target_sites=(),
                                    random_search=False)
        self.assertNotIn("holds", prof.values(), prof)
        self.assertIn("holds: probes-only", prof.values())
        from eml import rulebook
        rec = laws.judge(EML(L(x), ONE), x, random_search=False).record()
        self.assertNotIn(rulebook.grade(rec), rulebook.POSITIVE)

    def test_tree_target_derives_its_own_sites(self):
        want = laws.verdicts(laws.judge(UNW_D, UNW_R))
        for sites in ((), (x,), None):
            self.assertEqual(laws.profile_against(UNW_D, UNW_R, diagonal=False,
                                                  target_sites=sites), want, sites)


class RuleScopeTests(unittest.TestCase):
    # lawi_115: generic-partial, mod2pi, neg_real unchecked (flagged-unevaluable).
    LHS, RHS = "ffffff0001ffffff0001010000", "01"
    HOLDS = ("generic", "strip", "right_half", "pos_real", "imag_axis")

    def test_free_rule_does_not_fire_off_its_holds(self):
        lhs, rhs = _deser(self.LHS), _deser(self.RHS)
        rule = ruler.Rule(lhs, rhs, self.HOLDS, free=True)
        self.assertFalse(ruler.derivable(lhs, rhs, ("neg_real",), [rule], ruler.Budget())[0])
        self.assertTrue(ruler.derivable(lhs, rhs, ("pos_real",), [rule], ruler.Budget())[0])

    def test_scope_of_mod2pi_rules(self):
        lhs, rhs = _deser(self.LHS), _deser(self.RHS)
        # checked strata only: unwinding widens to failing strata, never to unchecked ones
        r = ruler.Rule(lhs, rhs, self.HOLDS, free=True, unchecked=("neg_real",))
        self.assertNotIn("neg_real", r.scope)
        self.assertFalse(r.free)
        self.assertTrue(ruler.Rule(lhs, rhs, ("strip",), free=True, unchecked=()).free)
        dead = ruler.Rule(lhs, rhs, (), free=True, unchecked=())
        self.assertEqual((dead.scope, dead.dirs), ((), ()))     # dirs: an immutable tuple

    def test_select_refuses_identities_without_held_strata(self):
        dead = laws.Identity(EML(L(x), ONE), x, {s: "unchecked" for s in STRATA},
                             {s: "flagged-unevaluable" for s in STRATA})
        dead.random_searched = True
        sel = ruler.select([dead], ruler.Budget())
        self.assertEqual(sel.rules, [])

    def test_select_refuses_probes_only_unless_asked(self):
        idn = laws.judge(EML(L(x), ONE), x, random_search=False)
        self.assertEqual(ruler.select([idn], ruler.Budget()).rules, [])
        self.assertEqual(len(ruler.select([idn], ruler.Budget(), allow_probes_only=True).rules), 1)


# ---------------------------------------------------------------- round 4

def _xi_record(name):
    import json
    return next(r for r in json.load(open(Path(__file__).resolve().parent.parent
                                         / "laws" / "rules_n6_xi.json")) if r["name"] == name)


class UnwindingSoundnessTests(unittest.TestCase):
    """lawi_0 is mod2pi, held on right_half / pos_real / imag_axis and fails
    on generic (stored witness: the sides differ by exactly 2 pi i).  The
    default derivability must not use it on generic, not even inside a
    context (EML(1, .)) where the 2 pi i is no longer invisible."""

    def setUp(self):
        self.rec = _xi_record("lawi_0")
        self.lhs, self.rhs = _deser(self.rec["lhs_hex"]), _deser(self.rec["rhs_hex"])

    def test_witness_really_differs(self):
        from eml import exact_eval
        w = complex(self.rec["counterexamples"]["generic"][0])
        for a, b in ((self.lhs, self.rhs), (EML(ONE, self.lhs), EML(ONE, self.rhs))):
            d = complex(exact_eval.evaluate(a, {"x": w, "y": 0, "z": 0})
                        - exact_eval.evaluate(b, {"x": w, "y": 0, "z": 0}))
            self.assertGreater(abs(d), 1)

    def test_lawi_0_is_not_derivable_on_generic(self):
        rule = ruler.rule_from_record(self.rec)
        for a, b in ((self.lhs, self.rhs), (EML(ONE, self.lhs), EML(ONE, self.rhs))):
            self.assertFalse(ruler.derivable(a, b, ("generic",), [rule], ruler.Budget())[0])

    def test_default_is_sound_and_unwinding_is_labelled(self):
        import inspect
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        from experiments import exp8_laws
        self.assertIs(inspect.signature(ruler.select).parameters["unwinding"].default, False)
        self.assertIs(inspect.signature(exp8_laws.run).parameters["unwinding"].default, False)
        idn = laws.judge(EML(L(x), ONE), x)
        self.assertEqual(ruler.select([idn], ruler.Budget()).stats["derivability"], "empirical")
        self.assertEqual(ruler.select([idn], ruler.Budget(), tier="sound").stats["derivability"],
                         "sound")
        self.assertEqual(ruler.select([idn], ruler.Budget(), unwinding=True).stats["derivability"],
                         "unsound: unwinding")
        # the opt-in still behaves as before (and is labelled unsound)
        rule = ruler.rule_from_record(self.rec, unwinding=True)
        self.assertTrue(ruler.derivable(self.lhs, self.rhs, ("generic",), [rule], ruler.Budget())[0])


class GuardBoundaryTests(unittest.TestCase):
    def test_missing_planar_stratum_is_out_of_domain(self):
        from eml.lawlib import in_domain
        prof = ("generic", "right_half", "pos_real", "neg_real", "imag_axis")   # no strip
        self.assertFalse(in_domain(np.array([0.5 + 0.5j]), prof)[0])
        self.assertTrue(in_domain(np.array([0.5 + 4.0j]), prof)[0])
        rule = ruler.Rule(EML(L(x), ONE), x, prof, unchecked=("strip",))
        self.assertFalse(ruler.derivable(EML(L(x), ONE), x, ("strip",), [rule], ruler.Budget())[0])

    def test_null_or_malformed_unchecked_falls_back_to_held(self):
        base = {"lhs_hex": "ff08ffff080100", "rhs_hex": "ff00ffff000100",
                "holds": ["pos_real"], "mod2pi": True}
        for bad in (None, "neg_real", ["nonsense"], {"nonsense": "x"}, 3):
            r = ruler.rule_from_record(dict(base, unchecked=bad), unwinding=True)
            self.assertEqual(r.scope, ("pos_real",), bad)
        r = ruler.rule_from_record(dict(base), unwinding=True)
        self.assertEqual(r.scope, ("pos_real",))
        r = ruler.rule_from_record(dict(base, unchecked={}), unwinding=True)
        self.assertEqual(len(r.scope), len(STRATA))          # opt-in widening, well-formed
        r = ruler.rule_from_record(dict(base, unchecked={}))
        self.assertEqual(r.scope, ("pos_real",))             # default: never widened


class SuspectCapTests(unittest.TestCase):
    """Float suspects beyond the re-check cap are counted; a real difference
    ranked fourth among the suspects is found."""

    @staticmethod
    def _pts(k_noise, k_real):
        xs = laws.random_points("generic")[0]
        order = np.argsort(xs.real)
        return xs[order[:k_noise]], xs[order[-k_real:]]

    def test_fourth_suspect_is_rechecked(self):
        noise, real = self._pts(3, 1)

        def f_np(a):
            with np.errstate(all="ignore"):
                return np.exp(a) + 100.0 * np.isin(a, noise) + 1.0 * np.isin(a, real)

        def f_mp(a):
            return mp.exp(a) + (1 if complex(a) in set(map(complex, real)) else 0)
        prof = laws.profile_against(EML(x, ONE), f_np, f_mp, target_sites=())
        self.assertEqual(prof["generic"], "fails: counterexample", prof)

    def test_skipped_suspects_make_it_sampled(self):
        noise, _ = self._pts(laws.MP_SUSPECTS + 5, 1)

        def f_np(a):
            with np.errstate(all="ignore"):
                return np.exp(a) + 100.0 * np.isin(a, noise)
        idn = laws.profile_identity(EML(x, ONE), f_np, mp.exp, target_sites=())
        self.assertEqual(idn.status["generic"], "holds")
        self.assertEqual(idn.suspects["generic"]["found"], laws.MP_SUSPECTS + 5)
        self.assertEqual(idn.suspects["generic"]["rechecked"], laws.MP_SUSPECTS)
        self.assertEqual(idn.verification, "sampled")


# ---------------------------------------------------------------- round 5

def _subst(t, var, s):
    if isinstance(t, Leaf):
        return s if t.id == var else t
    return EML(_subst(t.left, var, s), _subst(t.right, var, s))


class AbstractGuardTests(unittest.TestCase):
    """The default guard proves scope membership of every binding without
    probes.  law_6 = L(exp t) = t holds on strip / pos_real / neg_real; with
    t = i*x on pos_real, the six main probes all have x < pi, but at x = 4
    the sides differ by 2 pi i."""

    def setUp(self):
        import json
        rec = next(r for r in json.load(open(Path(__file__).resolve().parent.parent
                                            / "laws" / "rules_n6_xy.json")) if r["name"] == "law_6")
        self.rule = ruler.rule_from_record(rec)
        self.lhs, self.rhs = _deser(rec["lhs_hex"]), _deser(rec["rhs_hex"])

    def _inst(self, t):
        return _subst(self.lhs, 1, t), _subst(self.rhs, 1, t)

    def test_i_times_x_on_pos_real_is_not_derived(self):
        from eml import exact_eval
        from eml.compact import mul_tree
        t = mul_tree(Leaf(8), x)
        a, b = self._inst(t)
        d = complex(exact_eval.evaluate(a, {"x": 4, "y": 0, "z": 0})
                    - exact_eval.evaluate(b, {"x": 4, "y": 0, "z": 0}))
        self.assertGreater(abs(d), 1)                     # really false at x = 4
        for u, v in ((a, b), (EML(ONE, a), EML(ONE, b))):
            ok, st = ruler.derivable(u, v, ("pos_real",), [self.rule], ruler.Budget())
            self.assertFalse(ok)

    def test_provably_real_binding_still_fires(self):
        t = EML(x, ONE)                                    # exp x: real on pos_real / neg_real
        a, b = self._inst(t)
        for ctx in (("pos_real",), ("neg_real",), ("pos_real", "neg_real")):
            self.assertTrue(ruler.derivable(a, b, ctx, [self.rule], ruler.Budget())[0], ctx)
        self.assertTrue(ruler.derivable(self.lhs, self.rhs, ("strip",), [self.rule],
                                        ruler.Budget())[0])          # bare variable on strip
        self.assertFalse(ruler.derivable(self.lhs, self.rhs, ("generic",), [self.rule],
                                         ruler.Budget())[0])

    def test_global_rules_unaffected(self):
        k1 = ruler.Rule(EML(L(x), ONE), x, tuple(STRATA))
        from eml.compact import mul_tree
        t = mul_tree(Leaf(8), x)
        self.assertTrue(ruler.derivable(EML(L(t), ONE), t, ("generic",), [k1], ruler.Budget())[0])

    def test_abstract_domain(self):
        from eml import ruler as R
        A = R.abstract_leaf("x", ("pos_real",))
        self.assertTrue(R.proves_in(A, ("pos_real",)) and R.proves_in(A, ("strip", "pos_real")))
        self.assertFalse(R.proves_in(A, ("strip",)))      # the pos_real line is not claimed
        self.assertFalse(R.proves_in(A, ("neg_real",)))
        e = R.abstract_eml(A, R.abstract_leaf("1", ()))     # exp x - 0 > 1
        self.assertTrue(R.proves_in(e, ("pos_real",)))
        lg = R.abstract_eml(R.abstract_leaf("1", ()), A)    # e - Log x: real, sign unknown
        self.assertTrue(R.proves_in(lg, ("strip", "pos_real", "neg_real", "imag_axis")))
        # strip alone excludes the unclaimed lines; a real of unknown sign may lie on them
        self.assertFalse(R.proves_in(lg, ("strip",)))
        self.assertTrue(R.proves_in(lg, ("strip", "pos_real", "neg_real")))   # real: off imag line
        self.assertFalse(R.proves_in(lg, ("pos_real",)) or R.proves_in(lg, ("neg_real",)))
        self.assertFalse(R.proves_in(R.abstract_leaf("x", ("generic",)), ("strip",)))
        self.assertTrue(R.proves_in(R.abstract_leaf("x", ("imag_axis",)), ("imag_axis",)))
        both = R.abstract_leaf("x", ("pos_real", "strip"))
        self.assertTrue(R.proves_in(both, ("strip", "pos_real", "neg_real", "imag_axis")))
        self.assertFalse(R.proves_in(both, ("strip",)))     # pos_real values: an unclaimed line
        self.assertFalse(R.proves_in(both, ("pos_real",)))
        # a planar input of a context avoids the lines the context does not claim
        sx = R.abstract_leaf("x", ("strip",), ("strip",))
        self.assertTrue(R.proves_in(sx, ("strip",)))
        self.assertFalse(R.proves_in(R.abstract_leaf("x", ("strip",), ("strip", "imag_axis")),
                                     ("strip",)))


class UnwindingLabelTests(unittest.TestCase):
    def test_satstats_carry_the_mode(self):
        rec = _xi_record("lawi_0")
        lhs, rhs = _deser(rec["lhs_hex"]), _deser(rec["rhs_hex"])
        ok, st = ruler.derivable(lhs, rhs, ("generic",), [ruler.rule_from_record(rec, unwinding=True)],
                                 ruler.Budget())
        self.assertTrue(ok)
        self.assertEqual(st.derivability, "unsound: unwinding")
        ok, st = ruler.derivable(lhs, rhs, ("right_half",), [ruler.rule_from_record(rec)],
                                 ruler.Budget())
        self.assertNotEqual(st.derivability, "unsound: unwinding")

    def test_global_needs_every_stratum_and_causes_are_validated(self):
        r = ruler.Rule(EML(L(x), ONE), x, ("generic",) * len(STRATA))
        self.assertFalse(r.global_)
        self.assertEqual(r.scope, ("generic",))
        base = {"lhs_hex": "ff08ffff080100", "rhs_hex": "ff00ffff000100",
                "holds": ["pos_real"], "mod2pi": True}
        for bad in ({"imag_axis": None}, {"imag_axis": ""}, {"imag_axis": 3}):
            r = ruler.rule_from_record(dict(base, unchecked=bad), unwinding=True)
            self.assertEqual(r.scope, ("pos_real",), bad)


# ---------------------------------------------------------------- round 6

def _xy_record(name):
    import json
    return next(r for r in json.load(open(Path(__file__).resolve().parent.parent
                                         / "laws" / "rules_n6_xy.json")) if r["name"] == name)


def _exact_diff(a, b, env):
    from eml import exact_eval
    full = {"x": 0, "y": 0, "z": 0}
    full.update(env)
    return complex(exact_eval.evaluate(a, full) - exact_eval.evaluate(b, full))


class JointScopeTests(unittest.TestCase):
    """F(y) = F(1) holds on pos_real, neg_real, imag_axis (all variables in
    one stratum).  In a pos_real context, y := i puts x in pos_real and the
    binding i in imag_axis: no single held stratum holds the tuple."""

    @staticmethod
    def F(z):
        u = EML(ONE, EML(x, ONE))
        return EML(z, EML(EML(z, u), ONE))

    def setUp(self):
        self.idn = laws.judge(self.F(y), self.F(ONE))
        self.rule = ruler.Rule(self.idn.lhs, self.idn.rhs, self.idn.holds)

    def test_mixed_tuple_is_not_derived(self):
        self.assertTrue({"pos_real", "imag_axis"} <= set(self.idn.holds), self.idn.holds)
        a, b = self.F(Leaf(8)), self.F(ONE)
        self.assertGreater(abs(_exact_diff(a, b, {"x": 4})), 1)
        for u, v in ((a, b), (EML(ONE, a), EML(ONE, b))):
            self.assertFalse(ruler.derivable(u, v, ("pos_real",), [self.rule], ruler.Budget())[0])

    def test_joint_tuple_in_one_stratum_fires(self):
        a, b = self.F(EML(x, ONE)), self.F(ONE)        # x and exp x both in pos_real
        self.assertTrue(ruler.derivable(a, b, ("pos_real",), [self.rule], ruler.Budget())[0])


class OverflowIntervalTests(unittest.TestCase):
    def test_overflow_never_proves(self):
        P = lambda t: EML(t, ONE)
        a = P(P(ONE))
        t = EML(a, P(P(a)))                              # exactly 0
        pts = Points.default()
        eg = ruler.EGraph(*ruler.context_points(pts, ("neg_real",)), context=("neg_real",))
        c = eg.add_tree(t)
        self.assertFalse(eg.proves(c, ("neg_real",)))
        self.assertFalse(eg.proves(c, ("pos_real",)))
        ab = eg.abstract(c, "neg_real")
        self.assertFalse(ab.real and not np.isfinite(ab.lo) and ab.lo == ab.hi)


class StickyModeTests(unittest.TestCase):
    def test_queued_unwinding_match_keeps_the_label(self):
        rec = _xi_record("lawi_0")
        lhs = _deser(rec["lhs_hex"])
        rule = ruler.rule_from_record(rec, unwinding=True)
        pts = Points.default()
        eg = ruler.EGraph(*ruler.context_points(pts, ("generic",)), context=("generic",))
        eg.add_tree(lhs)
        eg.cap = 0
        st1 = ruler.saturate(eg, [rule], ruler.Budget())
        self.assertEqual(st1.derivability, "unsound: unwinding")
        eg.cap = 20
        st2 = ruler.saturate(eg, [], ruler.Budget())
        self.assertEqual(st2.derivability, "unsound: unwinding")


class WideStrataTests(unittest.TestCase):
    """Strata are unbounded regions (Lean guards, in_domain, abstract guard):
    the verifier checks far beyond |z| <= 5.  Witnesses: lawi_1151 / 1152 at
    x = -6i, law_56 at (x, y) = (100i, i)."""

    def test_witnesses_differ(self):
        for name, env in (("lawi_1151", {"x": -6j}), ("lawi_1152", {"x": -6j})):
            r = _xi_record(name)
            d = _exact_diff(_deser(r["lhs_hex"]), _deser(r["rhs_hex"]), env)
            self.assertAlmostEqual(abs(d), 2 * np.pi, places=6)
        r = _xy_record("law_56")
        d = _exact_diff(_deser(r["lhs_hex"]), _deser(r["rhs_hex"]), {"x": 100j, "y": 1j})
        self.assertAlmostEqual(abs(d), 2 * np.pi, places=6)

    def test_judge_demotes_far_failures(self):
        for r in (_xi_record("lawi_1151"), _xi_record("lawi_1152"), _xy_record("law_56")):
            idn = laws.judge(_deser(r["lhs_hex"]), _deser(r["rhs_hex"]))
            self.assertNotIn("imag_axis", idn.holds, r["name"])
            self.assertEqual(idn.reason["imag_axis"], "wide", (r["name"], idn.reason))

    def test_wide_points_reach_far(self):
        for s in STRATA:
            pts = laws.wide_points(s)
            m = max(max(abs(complex(v)) for v in p) for p in pts)
            self.assertGreaterEqual(m, 999, s)
            from eml.lawlib import in_stratum
            for p in pts:
                for v in p:
                    self.assertTrue(in_stratum(np.array([complex(v)]), s)[0], (s, v))

    def test_known_laws_survive_the_wide_sweep(self):
        self.assertEqual(laws.judge(EML(L(x), ONE), x).label, "global")
        self.assertIn("strip", laws.judge(L(EML(x, ONE)), x).holds)


class NearZeroAlignmentTests(unittest.TestCase):
    def test_in_stratum_is_exact_like_the_abstract_domain(self):
        from eml.lawlib import in_stratum
        tiny = np.array([1e-15 + 0j])
        self.assertFalse(in_stratum(tiny, "imag_axis")[0])
        self.assertTrue(in_stratum(tiny, "pos_real")[0])
        a = ruler._real(1e-15, 1e-15)
        no_imag = tuple(s for s in STRATA if s != "imag_axis")
        self.assertTrue(ruler.proves_in(a, no_imag))


class PlanarGuardTests(unittest.TestCase):
    """A planar claim (strip, right half) excludes the lines it does not
    claim (``lawlib.in_domain``); the Lean guard states the same region."""

    def test_strip_guard_excludes_unclaimed_lines(self):
        from eml.certify_laws import guards
        g, _ = guards(["strip"], ["x"])
        self.assertIn("(0 < (env x).re ∨ (env x).im ≠ 0)", g)
        self.assertIn("((env x).re < 0 ∨ (env x).im ≠ 0)", g)
        self.assertIn("(env x).re ≠ 0", g)
        g, _ = guards(["strip", "pos_real", "neg_real", "imag_axis"], ["x"])
        self.assertEqual(g, ["-Real.pi < (env x).im", "(env x).im < Real.pi"])
        g, _ = guards(["right_half"], ["x"])
        self.assertIn("((env x).re < 0 ∨ (env x).im ≠ 0)", g)


# ---------------------------------------------------------------- round 7

class DerivabilityTierTests(unittest.TestCase):
    """Two tiers: 'sound' derivations use only Lean-proved rules inside
    their Lean domain (proved by the abstract guard); a derivation that
    applies a probe-graded rule is 'empirical' (sticky on the e-graph)."""

    @staticmethod
    def F(z):
        u = EML(EML(ONE, ONE), x)
        return EML(z, EML(EML(z, u), ONE))

    def test_probe_rule_derivation_is_empirical(self):
        # 38c4d4c's verifier graded F(y) = F(1) global (every probe and the
        # one-variable wide grid agree); F(i) = F(1) fails at x = 4e6.
        a, b = self.F(Leaf(8)), self.F(ONE)
        self.assertAlmostEqual(abs(_exact_diff(a, b, {"x": 4_000_000})), 2 * np.pi, places=5)
        emp = ruler.Rule(self.F(y), self.F(ONE), ALL)
        ok, st = ruler.derivable(a, b, ("pos_real",), [emp], ruler.Budget())
        self.assertTrue(ok)
        self.assertEqual(st.derivability, "empirical")
        snd = ruler.Rule(self.F(y), self.F(ONE), ALL, tier="sound")
        self.assertFalse(ruler.derivable(a, b, ("pos_real",), [snd], ruler.Budget())[0])

    def test_lean_rule_fires_soundly_inside_its_domain(self):
        from eml import lean_laws
        law = lean_laws.lookup(L(EML(x, ONE)), x)          # L(exp x) = x, Lean guard: strip
        self.assertIsNotNone(law)
        self.assertEqual(law.regions, {0: frozenset({"strip"})})
        k2 = ruler.Rule(L(EML(x, ONE)), x, ("strip", "pos_real", "neg_real"), lean=law, tier="sound")
        ex = EML(x, ONE)                                     # exp x: real on pos_real -> in the strip
        ok, st = ruler.derivable(L(EML(ex, ONE)), ex, ("pos_real",), [k2], ruler.Budget())
        self.assertTrue(ok)
        self.assertEqual(st.derivability, "sound")
        ix = EML(EML(ONE, ONE), EML(Leaf(8), x))             # not provably in the strip
        self.assertFalse(ruler.derivable(L(EML(ix, ONE)), ix, ("pos_real",), [k2],
                                         ruler.Budget())[0])

    def test_empirical_mode_is_sticky(self):
        emp = ruler.Rule(self.F(y), self.F(ONE), ALL)
        pts = Points.default()
        eg = ruler.EGraph(*ruler.context_points(pts, ("pos_real",)), context=("pos_real",))
        eg.cap = 30
        eg.add_tree(self.F(Leaf(8)))
        eg.add_tree(self.F(ONE))
        self.assertEqual(ruler.saturate(eg, [emp], ruler.Budget()).derivability, "empirical")
        self.assertEqual(ruler.saturate(eg, [], ruler.Budget()).derivability, "empirical")

    def test_select_reports_both_tiers(self):
        idns = [laws.judge(EML(L(x), ONE), x), laws.judge(L(EML(x, ONE)), x)]
        snd = ruler.select(idns, ruler.Budget(), tier="sound")
        self.assertEqual(snd.stats["tier"], "sound")
        self.assertIn(snd.stats["derivability"], ("sound",))

    def test_lean_index_binds_exact_trees(self):
        from eml import lean_laws
        idx = lean_laws.index()
        self.assertGreater(len(idx), 500)
        for law in list(idx.values())[:50]:
            self.assertTrue(law.theorem.startswith("EML.Laws."))
            self.assertTrue(law.file.endswith(".lean"))


class WitnessReplayTests(unittest.TestCase):
    """Retained witnesses (``laws/witnesses.json`` and the record's stored
    counterexamples) are replayed at 80 and 160 digits before a held stratum
    is kept."""

    WITNESSES = (("lawi_848", -6j), ("lawi_667", -5.875j), ("lawi_762", -1921j))

    def test_witnesses_differ(self):
        for name, v in self.WITNESSES:
            r = _xi_record(name)
            d = _exact_diff(_deser(r["lhs_hex"]), _deser(r["rhs_hex"]), {"x": v})
            self.assertAlmostEqual(abs(d), 2 * np.pi, places=6, msg=name)

    def test_judge_replays_retained_witnesses(self):
        for name, _ in self.WITNESSES:
            r = _xi_record(name)
            idn = laws.judge(_deser(r["lhs_hex"]), _deser(r["rhs_hex"]))
            self.assertNotIn("imag_axis", idn.holds, name)
            self.assertIn(idn.reason["imag_axis"], ("witness", "wide"), name)

    def test_supplied_witness_is_replayed(self):
        r = _xi_record("lawi_848")
        lhs, rhs = _deser(r["lhs_hex"]), _deser(r["rhs_hex"])
        idn = laws.judge(lhs, rhs, witnesses=[(-6j, 0j, 0j)], retained=False)
        self.assertEqual(idn.reason["imag_axis"], "witness")
        self.assertIn("witness", idn.record())

    def test_witness_store_has_the_regression_data(self):
        w = laws.retained_witnesses()
        names = {e["name"] for e in w}
        self.assertTrue({"lawi_848", "lawi_667", "lawi_762", "lawi_1151", "lawi_1152",
                         "law_56"} <= names, names)


class GenericRegionTests(unittest.TestCase):
    def test_generic_scope_is_the_whole_region_not_a_fallthrough(self):
        from eml.lawlib import in_domain
        scope = tuple(s for s in STRATA if s != "strip")
        self.assertFalse(in_domain(np.array([1 + 0j]), scope)[0])
        self.assertFalse(ruler.proves_joint([ruler._real(1.0, 1.0)], scope))


class JointLeanGuardTests(unittest.TestCase):
    def test_two_variable_real_line_guard_is_joint(self):
        hyps, _ = certify_laws.guards(["pos_real", "neg_real"], {0, 1})
        joint = [h for h in hyps if "∨" in h]
        self.assertEqual(len(joint), 1, hyps)
        self.assertIn("0 < (env 0).re ∧ 0 < (env 1).re", joint[0])
        self.assertIn("(env 0).re < 0 ∧ (env 1).re < 0", joint[0])

    def test_imaginary_axis_guard_excludes_zero(self):
        hyps, _ = certify_laws.guards(["imag_axis"], {0})
        self.assertIn("(env 0).re = 0", hyps)
        self.assertIn("(env 0).im ≠ 0", hyps)


class EvidenceFieldTests(unittest.TestCase):
    def test_records_state_their_evidence(self):
        rec = laws.judge(EML(L(x), ONE), x).record()          # K1: Lean-proved (lawi_5)
        self.assertTrue(rec["evidence"].startswith("lean(EML.Laws."), rec["evidence"])
        unbound = laws.evidence_of(EML(x, x), EML(x, x))
        self.assertEqual(unbound, laws.EVIDENCE)
        self.assertTrue(unbound.startswith("probes(") and "5..1000" in unbound)

    def test_grades_do_not_read_as_proof(self):
        from eml import rulebook
        self.assertEqual(rulebook.POSITIVE, ("probes-full", "probes-sampled"))

    def test_lean_bound_record_has_lean_evidence(self):
        from eml import rulebook
        k = next(r for r in rulebook.load("laws/rules_n6_xi.json")
                 if r["lean_status"] == "proved" and rulebook.evidence(r).startswith("lean"))
        self.assertIn("EML.Laws.", rulebook.evidence(k))


class WidePointCoverageTests(unittest.TestCase):
    def test_every_variable_subset_goes_far(self):
        pts = laws.wide_points("pos_real", 3)
        far = lambda v: abs(v) >= 5
        seen = {tuple(far(c) for c in p) for p in pts}
        for combo in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)):
            self.assertIn(tuple(map(bool, combo)), seen)
        self.assertLess(len(laws.wide_points("pos_real", 1)), len(pts))


# ---------------------------------------------------------------- round 8

class LeanBindingAdmissionTests(unittest.TestCase):
    """B1: a supplied LeanLaw must state exactly the rule's trees."""

    def test_foreign_theorem_is_rejected(self):
        from eml import lean_laws
        F = DerivabilityTierTests.F
        k1 = lean_laws.lookup(EML(L(x), ONE), x)             # EML.Laws.lawi_5
        self.assertIsNotNone(k1)
        with self.assertRaises(ValueError):
            ruler.Rule(F(y), F(ONE), ALL, lean=k1, tier="sound")

    def test_own_theorem_is_admitted_and_guards_are_frozen(self):
        from eml import lean_laws
        k2 = lean_laws.lookup(L(EML(x, ONE)), x)
        r = ruler.Rule(x, L(EML(x, ONE)), ("strip",), lean=k2, tier="sound")   # either orientation
        self.assertEqual(dict(r.lean_regions), {0: frozenset({"strip"})})
        with self.assertRaises(AttributeError):
            r.lean_regions = {}
        with self.assertRaises(TypeError):
            r.lean_regions[0] = frozenset()
        with self.assertRaises(AttributeError):
            r.lean = None                                    # frozen: nothing re-opens the guards
        self.assertEqual(dict(r.lean_regions), {0: frozenset({"strip"})})


class LeanParserStrictTests(unittest.TestCase):
    """B2: hl / hr must be exactly the conclusion sides' Defined conditions."""

    HEAD = "theorem t (env : Env)\n"
    LHS, RHS = "((Tree.eml (Tree.var 0) Tree.one))", "((Tree.var 0))"
    BODY = " := by\n  simp\n"

    def _src(self, hl, hr, extra=""):
        return ("\n" + self.HEAD + extra + f"    (hl : {hl})\n    (hr : {hr}) :\n"
                f"    {self.LHS}.eval env = {self.RHS}.eval env" + self.BODY)

    def test_vacuous_binders_bind_nothing(self):
        from eml import lean_laws
        self.assertEqual(lean_laws.parse_source(self._src("False", "True"), "f"), [])

    def test_mismatched_defined_binds_nothing(self):
        from eml import lean_laws
        src = self._src("((Tree.var 0)).Defined env", f"{self.RHS}.Defined env")
        self.assertEqual(lean_laws.parse_source(src, "f"), [])

    def test_unknown_binder_binds_nothing(self):
        from eml import lean_laws
        src = self._src(f"{self.LHS}.Defined env", f"{self.RHS}.Defined env",
                        extra="    (h : (env 0) = 0)\n")
        self.assertEqual(lean_laws.parse_source(src, "f"), [])

    def test_exact_binders_bind(self):
        from eml import lean_laws
        src = self._src(f"{self.LHS}.Defined env", f"{self.RHS}.Defined env",
                        extra="    (g0 : (env 0).im = 0)\n")
        laws_ = lean_laws.parse_source(src, "f")
        self.assertEqual(len(laws_), 1)
        self.assertEqual(dict(laws_[0].regions), {0: frozenset({"real"})})
        self.assertEqual(laws_[0].hyps, ("(env 0).im = 0",))

    def test_generated_theorems_bind(self):
        """Every guard shape certify_laws writes reads back as the exact trees
        (certify marks a proved theorem that does not bind ``unbound``)."""
        from eml import certify_laws, lean_laws
        cases = [(EML(L(x), ONE), x, ALL), (L(EML(x, ONE)), x, ("strip", "pos_real", "neg_real")),
                 (EML(x, y), EML(y, x), ("pos_real", "neg_real")), (EML(x, ONE), x, ("imag_axis",))]
        for a, b, holds in cases:
            src, _ = certify_laws.theorem("t", a, b, holds)
            got = lean_laws.parse_source("\n" + src, "f")
            self.assertEqual(len(got), 1, holds)
            self.assertTrue(got[0].states(a, b))
            self.assertFalse(got[0].states(a, a))

    def test_index_is_unchanged_by_the_strict_parser(self):
        from eml import lean_laws
        self.assertEqual(len(lean_laws.index()), 1644)


class ProfileWitnessTests(unittest.TestCase):
    """B3: every entry point that exposes a verdict replays retained witnesses."""

    def test_profile_against_replays_witnesses(self):
        r = _xi_record("lawi_848")
        prof = laws.profile_against(_deser(r["lhs_hex"]), _deser(r["rhs_hex"]), diagonal=False)
        self.assertEqual(prof["imag_axis"], "fails: witness")


class CorpusLeanStatusTests(unittest.TestCase):
    """B4: exported proof status comes from the exact-tree binding only, with
    the theorem's hypotheses beside (not instead of) the probe-held strata."""

    def _rows(self, recs):
        import json, tempfile
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        from experiments import exp9_corpus
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "rules.json"
            p.write_text(json.dumps(recs))
            return {r["name"]: r for r in exp9_corpus.law_records((("1,x,i", p),))[0]}

    def test_unbound_record_never_exports_proved(self):
        from eml import rulebook
        fake = dict(_xi_record("lawi_0"), lean_status="proved")
        self.assertIsNone(rulebook.lean_binding(fake))
        self.assertNotEqual(rulebook.lean_status(fake), "proved")
        row = self._rows([fake])["lawi_0"]
        self.assertNotEqual(row["lean_status"], "proved")
        self.assertIsNone(row["lean_hypotheses"])

    def test_proved_row_states_its_hypotheses(self):
        rec = dict(_xi_record("lawi_1"), size=0, lean_domain="all complex")
        row = self._rows([rec])["lawi_1"]
        self.assertEqual(row["size"], bytes.fromhex(rec["lhs_hex"]).count(255))
        self.assertEqual(row["lean_domain"], "(env 0).im = 0")
        self.assertEqual(row["lean_status"], "proved")
        self.assertEqual(row["lean_hypotheses"], ["(env 0).im = 0"])
        self.assertEqual(row["lean_region"], {"x": ["real"]})
        self.assertIn("imag_axis", row["holds"])              # probe-held, a separate claim


class ClaimMembershipTests(unittest.TestCase):
    """NB: witness membership uses in_domain's planar line exclusions."""

    def test_unclaimed_line_point_is_outside_a_planar_claim(self):
        from eml.lawlib import in_domain
        holds = ("strip", "pos_real")
        self.assertFalse(in_domain(np.array([-1 + 0j]), holds)[0])
        self.assertFalse(laws._in_claim((-1, 0, 0), "strip", holds, {1}))
        self.assertTrue(laws._in_claim((0.5 + 1j, 0, 0), "strip", holds, {1}))


# ---------------------------------------------------------------- round 9

def _thm(lhs_txt, rhs_txt, guards=(), name="t", lifted=False):
    g = "".join(f"    (g{k} : {h})\n" for k, h in enumerate(guards))
    concl = (f"Complex.exp ({lhs_txt}.eval env) = Complex.exp ({rhs_txt}.eval env)" if lifted
             else f"{lhs_txt}.eval env = {rhs_txt}.eval env")
    return (f"\ntheorem {name} (env : Env)\n{g}    (hl : {lhs_txt}.Defined env)\n"
            f"    (hr : {rhs_txt}.Defined env) :\n    {concl} := by\n  simp\n")


EXPX, ONE_TXT = "((Tree.eml (Tree.var 0) Tree.one))", "(Tree.one)"


class SoundRuleAdmissionTests(unittest.TestCase):
    """B1: a sound rule resolves its theorem itself and freezes what it runs."""

    F = staticmethod(DerivabilityTierTests.F)

    def _false_goal(self):
        return self.F(Leaf(8)), self.F(ONE)

    def test_edited_theorem_copy_is_rejected(self):
        import dataclasses
        from eml import lean_laws
        k1 = lean_laws.lookup(EML(L(x), ONE), x)
        forged = dataclasses.replace(k1, lhs=self.F(y), rhs=self.F(ONE))
        with self.assertRaises(ValueError):
            ruler.Rule(self.F(y), self.F(ONE), ALL, lean=forged, tier="sound")

    def test_directions_cannot_be_replaced(self):
        from eml import lean_laws
        k1 = lean_laws.lookup(EML(L(x), ONE), x)
        r = ruler.Rule(EML(L(x), ONE), x, ALL, lean=k1, tier="sound")
        emp = ruler.Rule(self.F(y), self.F(ONE), ALL)
        with self.assertRaises(TypeError):
            r.dirs[:] = emp.dirs
        with self.assertRaises(AttributeError):
            r.dirs = emp.dirs
        a, b = self._false_goal()
        self.assertFalse(ruler.derivable(a, b, ("pos_real",), [r], ruler.Budget())[0])

    def test_admitted_theorem_is_the_index_entry(self):
        from eml import lean_laws
        k1 = lean_laws.lookup(EML(L(x), ONE), x)
        r = ruler.Rule(EML(L(x), ONE), x, ALL, lean=k1, tier="sound")
        self.assertIs(r.lean, k1)


class StrictTreeParserTests(unittest.TestCase):
    """B2 / H1: the parser binds only trees in the Tree grammar, outside
    comments, with guards it reads."""

    def test_unknown_function_in_a_side_binds_nothing(self):
        from eml import lean_laws
        lhs = "(erase (Tree.eml (Tree.var 0) Tree.one))"
        self.assertEqual(lean_laws.parse_source(_thm(lhs, ONE_TXT), "f"), [])

    def test_leftover_text_binds_nothing(self):
        from eml import lean_laws
        self.assertEqual(lean_laws.parse_source(_thm("((Tree.var 0) Tree.one)", ONE_TXT), "f"), [])

    def test_commented_theorems_bind_nothing(self):
        from eml import lean_laws
        good = _thm(EXPX, EXPX)
        self.assertEqual(len(lean_laws.parse_source(good, "f")), 1)
        block = "\n/- outer /- nested -/" + good + "-/\n"
        self.assertEqual(lean_laws.parse_source(block, "f"), [])
        line = "".join("\n-- " + ln for ln in good.split("\n"))
        self.assertEqual(lean_laws.parse_source(line, "f"), [])
        self.assertEqual(len(lean_laws.parse_source(block + good, "f")), 1)

    def test_unknown_guard_binds_nothing(self):
        from eml import lean_laws
        self.assertEqual(lean_laws.parse_source(_thm(EXPX, EXPX, ["False"]), "f"), [])

    def test_joint_sign_guard_binds_with_a_joint_condition(self):
        from eml import lean_laws
        lhs = "((Tree.eml (Tree.var 0) (Tree.var 1)))"
        joint = "((0 < (env 0).re ∧ 0 < (env 1).re) ∨ ((env 0).re < 0 ∧ (env 1).re < 0))"
        got = lean_laws.parse_source(_thm(lhs, lhs, ["(env 0).im = 0", "(env 1).im = 0", joint]), "f")
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0].joint, ((0, 1),))

    def test_joint_sign_group_is_enforced_by_the_sound_guard(self):
        eg = ruler.EGraph(*ruler.context_points(Points.default(), ("pos_real",)),
                          context=("pos_real",))
        pos_a, pos_b = eg.add_tree(EML(x, ONE)), eg.add_tree(x)
        neg = eg.add_tree(EML(ONE, EML(EML(EML(ONE, ONE), ONE), ONE)))      # e - e^e < 0
        real2 = {0: frozenset({"real"}), 1: frozenset({"real"})}
        self.assertTrue(eg.proves_lean({1: pos_a, 2: pos_b}, real2, ((0, 1),)))
        self.assertTrue(eg.proves_lean({1: pos_a, 2: neg}, real2, ()))
        self.assertFalse(eg.proves_lean({1: pos_a, 2: neg}, real2, ((0, 1),)))

    def test_index_size_on_committed_files(self):
        from eml import lean_laws
        idx = lean_laws.index()
        self.assertEqual(len(idx), 1644)
        self.assertEqual(len({law.theorem for law in idx.values()}), 822)

    def test_index_is_read_only(self):
        from eml import lean_laws
        idx = lean_laws.index()
        key = next(iter(idx))
        with self.assertRaises(TypeError):
            idx[key] = None
        with self.assertRaises(AttributeError):
            idx[key].theorem = "forged"
        with self.assertRaises(TypeError):
            idx[key].regions[0] = frozenset()


@unittest.skipUnless(os.environ.get("EML_LEAN_TESTS"), "set EML_LEAN_TESTS=1 (needs lake)")
class LeanDeclarationCrossCheckTests(unittest.TestCase):
    """B2 (round 9) / B1, B3 (round 10): Lean's own listing of every compiled
    law theorem -- trees, hl/hr, canonical guards, transitive axioms --
    agrees with the parser and with the committed manifest."""

    def test_index_matches_compiled_statements(self):
        from eml import lean_laws
        report = lean_laws.cross_check()
        self.assertEqual(report["mismatched"], [], report["mismatched"][:5])
        self.assertEqual(report["unparsed"], [], report["unparsed"][:5])
        # every theorem line of the committed law files parses, and Lean
        # compiles exactly those (858 direct, 1,439 exp-lifted)
        self.assertEqual(report["checked"], 2297)
        self.assertEqual(report["compiled"], report["checked"])
        self.assertEqual(report["summary"]["not_allowed"], [])
        self.assertTrue(report["manifest_current"], "laws/lean_manifest.json is stale")


class LiftedStatusTests(unittest.TestCase):
    """B3: lean_exp_status comes from an exact-tree binding to the lifted
    statement, like the direct status."""

    def _rec(self, lhs, rhs, **kw):
        from eml.canonical import serialize
        return dict({"lhs_hex": serialize(lhs).hex(), "rhs_hex": serialize(rhs).hex()}, **kw)

    def test_unbound_lifted_proved_is_not_exported(self):
        from eml import rulebook
        rec = self._rec(x, ONE, lean_exp_status="proved", lean_status="conjecture")
        f = rulebook.lean_fields(rec)
        self.assertEqual(f["lean_exp_status"], "unbound")
        self.assertIsNone(f["lean_exp_theorem"])

    def test_lifted_parser_binds_only_the_exact_statement(self):
        from eml import lean_laws
        got = lean_laws.parse_source(_thm(EXPX, ONE_TXT, lifted=True), "f")
        self.assertEqual([g.kind for g in got], ["exp"])
        self.assertTrue(got[0].states(EML(x, ONE), ONE))
        self.assertEqual(lean_laws.parse_source(_thm(EXPX, ONE_TXT, ["False"], lifted=True), "f"), [])

    def test_committed_lifted_proved_rows_bind(self):
        from eml import rulebook
        for path in ("laws/rules_n6_xi.json", "laws/rules_n6_xy.json"):
            for r in rulebook.load(Path(__file__).resolve().parent.parent / path):
                if r.get("lean_exp_status") == "proved":
                    self.assertEqual(rulebook.lean_fields(r)["lean_exp_status"], "proved", r["name"])

    def test_rejudge_and_symmetry_use_the_binding(self):
        from eml import rulebook, symmetry
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        from experiments import exp8_rejudge_rulebook as rj
        rec = laws.judge(x, ONE).record()
        rec.update(name="fake", lean_exp_status="proved", lean_status="proved")
        out = rj.rejudge(rec)
        self.assertEqual(out["lean_exp_status"], "unbound")
        self.assertEqual(out["lean_status"], "unbound")
        rr = symmetry.RuleRec(x, ONE, ("pos_real",), "fake", False, "real-line", rec)
        row = symmetry.lean_row(rr)
        self.assertEqual((row["lean_status"], row["lean_exp_status"]), ("unbound", "unbound"))


# ---------------------------------------------------------------- round 10

def _lean_txt(t):
    from eml.lean_verify import lean_tree
    return f"({lean_tree(t)})"


class ManifestGatingTests(unittest.TestCase):
    """B1 / B3: a parsed theorem binds only if Lean's manifest entry agrees on
    file, kind, trees, every canonical guard and hl/hr, and its transitive
    axioms are allowed."""

    def _lawi_1(self):
        from eml import lean_laws
        law = next(l for l in lean_laws._all() if l.theorem == "EML.Laws.lawi_1")
        return law, lean_laws.manifest()["EML.Laws.lawi_1"]

    def test_committed_index_agrees_with_the_manifest(self):
        from eml import lean_laws
        m = lean_laws.manifest()
        self.assertEqual(len(m), 2297)
        self.assertEqual(len(lean_laws._all()), len(m))
        for law in lean_laws._all():
            self.assertIsNone(lean_laws.disagreement(law, m.get(law.theorem)), law.theorem)

    def test_edited_source_guard_disagrees(self):
        from eml import lean_laws
        law, entry = self._lawi_1()
        src = (lean_laws.ROOT / "LawsI" / Path(law.file).name).read_text()
        start = src.index("\ntheorem lawi_1 ")
        chunk = src[start:src.index("\ntheorem ", start + 1)]
        edited = chunk.replace("(g0 : (env 0).im = 0)", "(g0 : 0 < (env 0).re)")
        self.assertNotEqual(chunk, edited)
        forged = lean_laws.parse_source(edited, law.file)[0]
        self.assertEqual(dict(forged.regions), {0: frozenset({"rhalf"})})
        self.assertIn("guards", lean_laws.disagreement(forged, entry))
        self.assertIsNone(lean_laws.disagreement(law, entry))

    def test_transitive_sorry_disagrees(self):
        from eml import lean_laws
        law, entry = self._lawi_1()
        tainted = dict(entry, axioms=tuple(entry["axioms"]) + ("sorryAx",))
        self.assertIn("sorryAx", lean_laws.disagreement(law, tainted))
        self.assertIn("not in the compiled", lean_laws.disagreement(law, None))

    def test_manifest_records_allowed_axioms_only(self):
        from eml import lean_laws
        bad = [n for n, e in lean_laws.manifest().items()
               if not set(e["axioms"]) <= lean_laws.ALLOWED_AXIOMS]
        self.assertEqual(bad, [])


class UncheckableGuardTests(unittest.TestCase):
    """B2: guards no substitution can be checked against, or that cannot
    hold, bind nothing; the sound guard needs a binding for every guard."""

    F = staticmethod(DerivabilityTierTests.F)

    def test_guard_on_an_absent_variable_binds_nothing(self):
        from eml import lean_laws
        a, b = _lean_txt(self.F(y)), _lean_txt(self.F(ONE))
        self.assertEqual(lean_laws.parse_source(_thm(a, b, ["(env 2).im = 0", "(env 2).im ≠ 0"]),
                                                "f"), [])
        self.assertEqual(lean_laws.parse_source(_thm(a, b, ["(env 2).im = 0"]), "f"), [])

    def test_contradictory_guards_bind_nothing(self):
        from eml import lean_laws
        self.assertEqual(lean_laws.parse_source(
            _thm(EXPX, EXPX, ["(env 0).im = 0", "(env 0).im ≠ 0"]), "f"), [])
        self.assertEqual(lean_laws.parse_source(
            _thm(EXPX, EXPX, ["0 < (env 0).re", "(env 0).re < 0"]), "f"), [])
        two = "((Tree.eml (Tree.var 0) (Tree.var 1)))"
        joint = "((0 < (env 0).re ∧ 0 < (env 1).re) ∨ ((env 0).re < 0 ∧ (env 1).re < 0))"
        self.assertEqual(lean_laws.parse_source(_thm(two, two, [
            "(env 0).im = 0", "(env 1).im = 0", "0 < (env 0).re", "(env 1).re < 0", joint]), "f"), [])
        self.assertEqual(len(lean_laws.parse_source(_thm(EXPX, EXPX, ["(env 0).im = 0"]), "f")), 1)

    def test_overlapping_joint_guards_require_a_common_sign(self):
        from eml import lean_laws
        tree = _lean_txt(EML(x, EML(y, z)))
        guards = [f"(env {i}).im = 0" for i in range(3)] + [
            "((0 < (env 0).re ∧ 0 < (env 1).re) ∨ ((env 0).re < 0 ∧ (env 1).re < 0))",
            "((0 < (env 1).re ∧ 0 < (env 2).re) ∨ ((env 1).re < 0 ∧ (env 2).re < 0))",
            "0 < (env 0).re"]
        law, = lean_laws.parse_source(_thm(tree, tree, guards), "f")
        self.assertEqual(law.joint, ((0, 1, 2),))
        guards.append("(env 2).re < 0")
        self.assertEqual(lean_laws.parse_source(_thm(tree, tree, guards), "f"), [])

    def test_sound_guard_needs_a_binding_for_every_guard(self):
        eg = ruler.EGraph(*ruler.context_points(Points.default(), ("pos_real",)),
                          context=("pos_real",))
        c = eg.add_tree(x)
        self.assertTrue(eg.proves_lean({1: c}, {0: frozenset({"real"})}))
        self.assertFalse(eg.proves_lean({1: c}, {0: frozenset({"real"}), 2: frozenset({"real"})}))


class StoredDisplayFieldTests(unittest.TestCase):
    """B4 / NB: exporters rebuild display fields, the guard description and
    theorem names from the hex trees and the binding."""

    def test_rejudge_overwrites_stale_display_fields(self):
        from eml import rulebook
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        from experiments import exp8_rejudge_rulebook as rj
        rec = dict(_xi_record("lawi_1"), lhs="x", rhs="1", lean_domain="all complex",
                   size=0, lean_theorem="EML.Laws.law_0")
        out = rj.rejudge(rec)
        disp = rulebook.display_fields(rec)
        self.assertEqual((out["lhs"], out["rhs"], out["size"]), (disp["lhs"], disp["rhs"], disp["size"]))
        self.assertNotEqual(out["lhs"], "x")
        self.assertEqual(out["lean_domain"], "(env 0).im = 0")
        self.assertEqual(out["lean_theorem"], "EML.Laws.lawi_1")

    def test_stored_theorem_names_are_ignored(self):
        import json
        from eml import lean_laws, rulebook
        rows = json.loads((Path(__file__).resolve().parent.parent / "laws" / "rules.json").read_text())
        names = {law.theorem for law in lean_laws.index().values()}
        for r in rows:
            f = rulebook.lean_fields(r)
            if f["lean_status"] == "proved":
                self.assertIn(f["lean_theorem"], names)


if __name__ == "__main__":
    unittest.main()
