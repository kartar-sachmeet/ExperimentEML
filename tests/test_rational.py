"""Rational (self-similar) EML trees: fix F = F(F(F(...)))."""
import unittest

import mpmath as mp
import numpy as np

from eml import rational as R, rootfind as RF
from eml.tree import EML, internal_count, one, var


def parse(text):
    """Inverse of ``pretty`` for trees over {1, x}."""
    import ast
    def build(e):
        if isinstance(e, ast.Call):
            return EML(build(e.args[0]), build(e.args[1]))
        return var("x") if isinstance(e, ast.Name) else one()
    return build(ast.parse(text, mode="eval").body)


def catalan(n):
    return int(mp.binomial(2 * n, n)) // (n + 1)


class ShapeTests(unittest.TestCase):
    def test_shapes_are_counted_by_catalan_numbers(self):
        for n in range(7):
            self.assertEqual(len(R.shapes(n)), catalan(n))

    def test_labeling_builds_a_tree_of_that_size(self):
        shape = R.shapes(3)[2]
        t = R.tree_of(shape, 0b1010)
        self.assertEqual(internal_count(t), 3)


class FixTests(unittest.TestCase):
    def test_right_comb_is_lambert_w_of_e_to_the_e(self):
        # fix eml(1, x): z = e - log z, so z e^z = e^e.
        ref = R.refine(EML(one(), var("x")), 2.0)
        self.assertEqual(ref["status"], "ok")
        with mp.workdps(60):
            self.assertLess(abs(ref["value"] - mp.lambertw(mp.e ** mp.e)), mp.mpf("1e-45"))
        self.assertLess(ref["deriv"], 1)

    def test_sweep_finds_the_right_comb_first(self):
        rows, stats, near = R.sweep(2, workers=2, targets=[2.0167797648922006])
        first = min(rows, key=lambda r: r.size)
        self.assertEqual(first.size, 1)
        self.assertEqual(near[0][0].size, 1)
        self.assertEqual(stats[1]["trees"], 3)

    def test_near_omega_impostor_is_not_omega(self):
        # z = exp(exp(e - e^e/z) - z) is within ~1e-11 of omega but not equal.
        x = var("x")
        inner = EML(one(), EML(EML(EML(one(), x), one()), one()))     # e - e^e/x
        F = EML(EML(inner, EML(x, one())), one())                      # exp(exp(inner) - x)
        ref = R.refine(F, 0.5671432904)
        self.assertEqual(ref["status"], "ok")
        with mp.workdps(60):
            err = abs(ref["value"] - mp.lambertw(1))
        self.assertGreater(err, mp.mpf("1e-14"))
        self.assertLess(err, mp.mpf("1e-8"))


    def test_deep_omega_impostor_passes_50_digits_but_not_300(self):
        # exp(exp(e - e^(e^(e^x))) - x): the inner term is ~1e-147 near omega.
        x = var("x")
        E = lambda a: EML(a, one())
        F = E(EML(EML(one(), E(E(E(E(x))))), E(x)))
        ref = R.refine(F, 0.567)
        with mp.workdps(60):
            self.assertLess(abs(ref["value"] - mp.lambertw(1)), mp.mpf("1e-45"))
        self.assertFalse(R.confirm(F, ref["value"], lambda: mp.lambertw(1)))

    def test_ln2_is_a_size_six_superattracting_fix(self):
        # F(z) = Log(e^z - Log(e^z - 1)); F(z) = z iff e^z = 2, and F' = 0 there.
        x, e = var("x"), EML(one(), one())
        F = EML(one(), EML(EML(one(), EML(x, EML(x, e))), one()))
        self.assertEqual(internal_count(F), 6)
        ref = R.refine(F, 0.69)
        self.assertEqual(ref["status"], "ok")
        self.assertLess(ref["deriv"], 1e-20)
        self.assertTrue(R.confirm(F, ref["value"], lambda: mp.log(2)))


class LeanBindingTests(unittest.TestCase):
    """The trees in lean/EML/Rational.lean (lnTwoF, omegaF, halfF), as Python."""
    LEAN = {
        "lnTwoF": "eml(1, eml(eml(1, eml(x, eml(x, eml(1, 1)))), 1))",
        "omegaF": "eml(1, eml(eml(1, eml(eml(1, eml(eml(1, eml(x, x)), 1)), eml(x, 1))), 1))",
        "halfF": "eml(eml(eml(eml(1, eml(eml(1, 1), 1)), eml(x, 1)), eml(eml(x, x), 1)), 1)",
    }
    H_PHI = ("eml(eml(1, eml(eml(eml(1, eml(eml(1, eml(1, x)), 1)), x), 1)), "
             "eml(eml(1, x), eml(eml(eml(1, x), eml(eml(x, 1), 1)), 1)))")
    H_SQRT = ("eml(eml(1, eml(eml(eml(1, eml(eml(1, eml(1, x)), 1)), x), 1)), "
              "eml(eml(1, x), eml(eml(eml(1, x), eml(eml(1, 1), 1)), 1)))")
    LEAN["fixT hPhiT"] = f"eml(1, eml(eml(1, eml(x, {H_PHI})), 1))"
    LEAN["fixT hSqrtT"] = f"eml(1, eml(eml(1, eml(x, {H_SQRT})), 1))"
    WANT = {"lnTwoF": lambda: mp.log(2), "omegaF": lambda: mp.lambertw(1).real,
            "halfF": lambda: mp.mpf(1) / 2, "fixT hPhiT": lambda: (1 + mp.sqrt(5)) / 2,
            "fixT hSqrtT": lambda: mp.sqrt(2)}

    def test_lean_trees_are_attracting_fixes_of_their_targets(self):
        from eml.tree import pretty
        for name, text in self.LEAN.items():
            F = parse(text)
            self.assertEqual(pretty(F), text)
            ref = R.refine(F, float(self.WANT[name]()))
            self.assertEqual(ref["status"], "ok", name)
            self.assertTrue(R.confirm(F, ref["value"], self.WANT[name]), name)
            z = RF.seed_one_limit(F)                     # the value of fix F is lim F^k(1)
            self.assertLess(abs(z - complex(self.WANT[name]())), 1e-9, name)


class CloudTests(unittest.TestCase):
    def test_box_counts_on_a_line(self):
        v = np.linspace(-3.9, 3.9, 10_000) + 0j
        bc = R.box_counts(v, levels=range(2, 8))
        self.assertEqual(bc[2], 4)
        self.assertGreater(bc[7], 100)


if __name__ == "__main__":
    unittest.main()
