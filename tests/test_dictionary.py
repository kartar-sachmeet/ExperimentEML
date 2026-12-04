"""Dictionary-to-circuit compilation (eml.dictionary) on hand-built entries."""
import unittest

from eml import dictionary as D

z = ("sym", "z")


def entry(lhs, rhs, var="z", dom=("sym", "CC")):
    return {"id": "t", "topic": "t", "variables": [var],
            "assumptions": (("Element", ("sym", var), dom),), "formula": ("Equal", lhs, rhs)}


class CircuitTests(unittest.TestCase):
    def test_bell_generating_function_is_seven_gates(self):
        expr = ("Exp", ("Sub", ("Exp", z), ("num", 1)))
        e = entry(expr, expr)
        r = D.smallest(expr, e, D.sample_points(e))
        self.assertEqual(r["grade"], "exact")
        self.assertEqual(r["dag"], 7)

    def test_strip_variant_is_rejected_where_it_is_wrong(self):
        # Log(z) on all of C: the 3-node template is wrong on the negative
        # real axis, so a correct circuit must use the principal-branch gadget.
        expr = ("Log", z)
        e = entry(expr, expr)
        pts = [{"z": -2.5 + 0j}, {"z": 1.5 + 0.5j}, {"z": -0.7 - 0.1j}]
        import mpmath as mp
        pts = [{"z": mp.mpc(p["z"])} for p in pts]
        r = D.smallest(expr, e, pts)
        self.assertEqual(r["policy"]["log"], "full")
        self.assertEqual(r["grade"], "exact")

    def test_on_the_positive_reals_the_template_log_wins(self):
        expr = ("Log", ("sym", "x"))
        e = entry(expr, expr, var="x",
                  dom=("OpenInterval", ("num", 0), ("sym", "Infinity")))
        r = D.smallest(expr, e, D.sample_points(e))
        self.assertEqual(r["dag"], 3)

    def test_finite_sum_expands_and_infinite_sum_needs_a_limit(self):
        k = ("sym", "k")
        finite = ("Sum", ("Pow", z, k), ("For", k, ("num", 0), ("num", 3)))
        infinite = ("Sum", ("Pow", z, k), ("For", k, ("num", 0), ("sym", "Infinity")))
        self.assertEqual(D.limit_needed(finite), set())
        self.assertEqual(D.limit_needed(infinite), {"Sum"})


if __name__ == "__main__":
    unittest.main()
