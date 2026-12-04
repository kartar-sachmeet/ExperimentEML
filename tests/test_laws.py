"""Exp 8 laws pipeline: enumerator, filter chain, rule selection, Lean."""
import os
import shutil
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
        prof = laws.profile_against(L(x), np.log, mp.log)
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
            self.assertIn("flagged", idn.reason.values(), lh)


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
        ctx = ("pos_real", "neg_real")
        self.assertTrue(ruler.derivable(*inst, ctx, [free], ruler.Budget())[0])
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
        # L(exp(L x)) = L x off the negative axis, where Im L(x) = -pi exactly.
        ctx = tuple(s for s in STRATA if s != "neg_real")
        ok, _ = ruler.derivable(L(EML(L(x), ONE)), L(x), ctx, [k2], ruler.Budget())
        self.assertTrue(ok)
        ok, st = ruler.derivable(L(EML(L(x), ONE)), L(x), ALL, [k2], ruler.Budget())
        self.assertFalse(ok)
        self.assertGreater(st.blocked_guard, 0)

    def test_selection_is_deterministic_and_finds_known_laws(self):
        lib = LawLibrary.build(4)
        alive = [i for i in laws.mine(lib, random_search=False).identities if i.alive]
        a = ruler.select(alive, ruler.Budget())
        b = ruler.select(alive, ruler.Budget())
        key = lambda s: [(r.lhs, r.rhs) for r in s.rules]
        self.assertEqual(key(a), key(b))
        pairs = {(r.lhs, r.rhs): r.identity.label for r in a.rules}
        self.assertEqual(pairs.get((EML(L(x), ONE), x)), "global")
        self.assertEqual(pairs.get((L(EML(x, ONE)), x)), "strip")


class LeanTextTests(unittest.TestCase):
    def test_strip_theorem_rewrites_inner_log_exp_first(self):
        src, desc = certify_laws.theorem("k2", L(EML(x, ONE)), x, ("strip", "pos_real", "neg_real"))
        self.assertEqual(desc, "strip |Im| < pi")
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


if __name__ == "__main__":
    unittest.main()
