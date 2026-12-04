"""Exact endpoints and numerical evidence for the log-lift schema solver."""
from fractions import Fraction
import unittest

import mpmath as mp

from eml.sectors import (ArgSector, equal_lift_sectors, extract_lift_sectors,
                         extract_rule_domain, extract_unwinding_sites, lift_phase_ball,
                         lift_tree, lift_winding, match_lift, strip_common_context, unwinding_k)
from eml.tree import EML, Leaf


class SectorTests(unittest.TestCase):
    def test_equal_phases_cover_the_entire_principal_argument_range(self):
        for alpha in (Fraction(0), Fraction(1, 3), Fraction(2), Fraction(-7, 2)):
            self.assertEqual(equal_lift_sectors(alpha, alpha), (ArgSector(-1, 1, False, True),))

    def test_positive_phase_includes_lower_endpoint_and_excludes_negative_axis(self):
        (sector,) = equal_lift_sectors(Fraction(1, 3), Fraction(0))
        self.assertEqual(sector, ArgSector(Fraction(-2, 3), 1, True, False))
        self.assertTrue(sector.contains(Fraction(-2, 3)))
        self.assertFalse(sector.contains(1))

    def test_negative_phase_preserves_isolated_negative_axis_solution(self):
        self.assertEqual(equal_lift_sectors(Fraction(-1, 3), Fraction(0)), (
            ArgSector(-1, Fraction(2, 3), False, False), ArgSector(1, 1, True, True)))

    def test_one_period_difference_never_has_equal_winding_numbers(self):
        self.assertEqual(equal_lift_sectors(Fraction(2), Fraction(0)), ())
        self.assertEqual(equal_lift_sectors(Fraction(-3), Fraction(0)), ())

    def test_nonfinite_phases_are_rejected_on_both_sides(self):
        for invalid in (float("nan"), float("inf"), -float("inf"), mp.nan, mp.inf):
            with self.assertRaises(ValueError):
                equal_lift_sectors(invalid, 0)
            with self.assertRaises(ValueError):
                equal_lift_sectors(0, invalid)

    def test_sectors_match_exact_winding_numbers_on_rational_grid(self):
        def ceil(q):
            return -((-q.numerator) // q.denominator)

        for alpha in (Fraction(n, 3) for n in range(-12, 13)):
            for beta in (Fraction(n, 3) for n in range(-12, 13)):
                sectors = equal_lift_sectors(alpha, beta)
                for phase in (Fraction(n, 12) for n in range(-11, 13)):
                    same = ceil((alpha - phase - 1) / 2) == ceil((beta - phase - 1) / 2)
                    self.assertEqual(any(s.contains(phase) for s in sectors), same,
                                     (alpha, beta, phase, sectors))

    def test_sine_sector_matches_eml_values_on_both_sides(self):
        # Evaluate the actual EML trees away from their exact branch cuts.
        a, b, x = Leaf(8), Leaf(0), Leaf(1)
        lhs, rhs = lift_tree(a, x), lift_tree(b, x)

        def eval_tree(t, value):
            if isinstance(t, Leaf):
                return {0: mp.mpc(1), 1: value, 8: mp.j}[t.id]
            return mp.exp(eval_tree(t.left, value)) - mp.log(eval_tree(t.right, value))

        with mp.workdps(80):
            alpha = mp.sin(1) / mp.pi
            sectors = equal_lift_sectors(alpha, mp.mpf(0))
            for phase in (alpha - 1 - mp.mpf("1e-20"), alpha - 1 + mp.mpf("1e-20"),
                          mp.mpf("0.5"), 1 - mp.mpf("1e-20")):
                value = mp.exp(mp.j * mp.pi * phase)
                difference = eval_tree(lhs, value) - eval_tree(rhs, value)
                self.assertEqual(abs(difference) < mp.mpf("1e-60"),
                                 any(s.contains(phase) for s in sectors))

    def test_extract_lift_sectors_for_arbitrary_constant_trees(self):
        # Check R(a, x) = R(b, x) across multiple constant trees a, b (including i, e, exp(e)).
        x, one = Leaf(1), Leaf(0)
        e = EML(one, one)
        i_leaf = Leaf(8)
        pairs = [
            (i_leaf, one),
            (EML(i_leaf, one), one),             # exp(i) vs 1
            (EML(one, e), i_leaf),               # 0 vs i
            (EML(i_leaf, e), EML(one, one)),     # exp(i) - 1 vs e
        ]
        with mp.workdps(80):
            for a, b in pairs:
                lhs, rhs = lift_tree(a, x), lift_tree(b, x)
                self.assertEqual(match_lift(lhs), (a, x))
                dom = extract_lift_sectors(lhs, rhs)
                self.assertEqual(dom.kind, "lift_equal")
                self.assertEqual(dom.target, x)
                # Evaluate at random phases and verify sector matches 80-digit exact values.
                from eml.exact_eval import Ambiguous, evaluate
                for k in range(-11, 12):
                    phase = mp.mpf(k) / 12
                    val = mp.exp(mp.j * mp.pi * phase) * mp.mpf("1.3")
                    try:
                        diff = abs(evaluate(lhs, {"x": val}) - evaluate(rhs, {"x": val}))
                    except Ambiguous:
                        continue
                    self.assertEqual(diff < mp.mpf("1e-60"),
                                     any(s.contains(phase) for s in dom.sectors),
                                     (a, b, phase, dom))

    def test_extract_rule_domain_handles_strip_and_global_cancellations(self):
        x, one = Leaf(1), Leaf(0)
        i_leaf = Leaf(8)
        # R(i, exp(x)) = x -> strip centered at sin(1)
        d1 = extract_rule_domain(lift_tree(i_leaf, EML(x, one)), x)
        self.assertIsNotNone(d1)
        self.assertEqual(d1.kind, "lift_exp_cancel")
        self.assertFalse(d1.nonzero_required)
        # exp(R(i, x)) = x -> global off x = 0
        d2 = extract_rule_domain(EML(lift_tree(i_leaf, x), one), x)
        self.assertIsNotNone(d2)
        self.assertEqual(d2.kind, "exp_lift_cancel")
        self.assertTrue(d2.nonzero_required)
        self.assertEqual(unwinding_k(Fraction(1)), 0)
        self.assertEqual(unwinding_k(Fraction(3)), 1)
        self.assertEqual(lift_winding(Fraction(0), Fraction(1)), -1)

    def test_nested_context_and_unwinding_sites(self):
        x, one, i_leaf = Leaf(1), Leaf(0), Leaf(8)
        lhs = EML(one, lift_tree(i_leaf, x))
        rhs = EML(one, lift_tree(one, x))
        l_in, r_in, path = strip_common_context(lhs, rhs)
        self.assertEqual(path, ("R",))
        self.assertEqual((l_in, r_in), (lift_tree(i_leaf, x), lift_tree(one, x)))
        dom = extract_rule_domain(lhs, rhs)
        self.assertIsNotNone(dom)
        self.assertEqual(dom.kind, "lift_equal_nested")
        self.assertEqual(len(extract_unwinding_sites(lhs)), 1)


if __name__ == "__main__":
    unittest.main()
