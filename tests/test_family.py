"""Families of EML trees: family layer, family laws, RH statement."""
import unittest

import mpmath as mp

from eml import family, family_laws as FL, rh


class FamilyTests(unittest.TestCase):
    def test_integer_trees_share_their_chains(self):
        self.assertLess(abs(family.eml_value(family.nat(5)) - 5), mp.mpf("1e-35"))
        # nat(6) = eml(1, eml(e - 6, 1)) and e - 6 = dec(e - 5): the chain is shared.
        self.assertIs(family.nat(6).right.left.left.right.left.right, family.e_minus(5))

    def test_harmonic_sum_tree_matches_its_value(self):
        H = ("sum", "k", ("c", 1), ("n",), ("div", ("c", 1), ("k",)))
        for n in (2, 4, 7):
            with mp.workdps(40):
                want = family.value(H, {"n": mp.mpf(n)})
                got = family.eml_value(family.tree(H, {"n": n}))
                self.assertLess(abs(got - want), mp.mpf("1e-30"))

    def test_dag_is_far_smaller_than_the_formula(self):
        s = family.sizes(rh.gap_t(8))
        self.assertGreater(s["internals"], 300 * s["dag"])


class FamilyLawTests(unittest.TestCase):
    def test_telescoping_log_and_partial_fractions_are_found(self):
        laws = [FL.pretty(law.body) + " = " + FL.pretty(law.closed)
                for law in FL.search(3, 4) if law.kind == "sum" and FL.verify(law, 30)]
        self.assertIn("log((1 + 1/k)) = log((1 + n))", laws)
        self.assertIn("1/(k + k*k) = n/(1 + n)", laws)

    def test_wrong_closed_form_fails_verification(self):
        bad = FL.Law("sum", ("div", ("c", 1), ("k",)), ("log", ("add", ("c", 1), ("n",))))
        self.assertFalse(FL.verify(bad, 10))

    def test_family_laws_with_free_x_geometric_and_compile(self):
        laws = FL.search_with_x(max_body=2, max_closed=4, cap=2500)
        verified = [law for law in laws if FL.verify(law, 15, x_vals=(0.7, 1.4))]
        self.assertGreater(len(verified), 0)
        # Check compilation of a geometric sum with free x to an EML tree
        geom = FL.Law("sum", ("pow", ("x",), ("k",)),
                      ("div", ("sub", ("pow", ("x",), ("add", ("n",), ("c", 1))), ("x",)),
                       ("sub", ("x",), ("c", 1))))
        self.assertTrue(FL.verify(geom, 10, x_vals=(1.7, 2.3)))
        expr = ("sum", "k", ("c", 1), ("n",), ("pow", ("x",), ("k",)))
        t = family.tree(expr, {"n": 3})
        with mp.workdps(40):
            self.assertLess(abs(family.eml_value(t, x=mp.mpf("1.7"))
                                - family.value(expr, {"n": 3, "x": mp.mpf("1.7")})), mp.mpf("1e-25"))


class RiemannFamilyTests(unittest.TestCase):
    def test_roots_of_unity_give_the_divisor_sum(self):
        for n in (6, 12, 13):
            self.assertLess(abs(rh.sigma_by_roots(n) - rh.sigma(n)), mp.mpf("1e-25"))

    def test_lagarias_tree_computes_lagarias_gap(self):
        for n in (2, 6, 12):
            got = family.eml_value(rh.lagarias_t(n))
            self.assertLess(abs(got - rh.lagarias_value(n)), mp.mpf("1e-28"))
            self.assertLess(abs(family.eml_value(rh.gap_t(n))), mp.mpf("1e-28"))


if __name__ == "__main__":
    unittest.main()
