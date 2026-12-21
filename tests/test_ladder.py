"""The operator ladder (eml.ladder, lean/EML/Ladder*.lean): numeric spot checks."""
import unittest

import mpmath as mp

from eml import ladder as LD
from eml.exact_eval import evaluate, evaluate_branches


def setUpModule():
    mp.mp.dps = 40


def tearDownModule():
    mp.mp.dps = 15


def ev(tree, x, y=1):
    """Value at (x, y); where the float tracker cannot settle a cut site that
    the result does not depend on, every branch must agree."""
    vals = evaluate_branches(tree, {"x": mp.mpf(x), "y": mp.mpf(y)})
    assert all(abs(v - vals[0]) < mp.mpf("1e-30") * (1 + abs(vals[0])) for v in vals), vals
    return vals[0]


def close(a, b, tol="1e-30"):
    return abs(a - b) <= mp.mpf(tol) * (1 + abs(b))


class RungOne(unittest.TestCase):
    def test_lift_constant_is_off_the_axis(self):
        with mp.workdps(40):
            k = mp.exp(evaluate(LD.lift()))
        self.assertTrue(0 < k.imag < mp.pi)

    def test_total_add_and_sub_at_the_old_exclusions(self):
        # the compact trees exclude y = e (addition) and x = 0 (subtraction)
        for x, y in [(0, 0), (0, +mp.e), ('-3.5', +mp.e), (2, -7)]:
            self.assertTrue(close(ev(LD.add_total(LD.X, LD.Y), x, y), mp.mpf(x) + y))
            self.assertTrue(close(ev(LD.sub_total(LD.X, LD.Y), x, y), mp.mpf(x) - y))


class UpperRungs(unittest.TestCase):
    def test_trig_on_the_complex_plane(self):
        with mp.workdps(40):
            z = mp.mpc(1.3, -0.7)
            for tree, fn in [(LD.sin_z, mp.sin), (LD.cos_z, mp.cos), (LD.tan_z, mp.tan)]:
                self.assertTrue(close(evaluate(tree(LD.X), {"x": z}), fn(z)))

    def test_inverse_trig_on_reals(self):
        self.assertTrue(close(ev(LD.arcsin(LD.X), '0.37'), mp.asin(mp.mpf('0.37'))))
        self.assertTrue(close(ev(LD.arccos(LD.X), '-0.8'), mp.acos(mp.mpf('-0.8'))))
        self.assertTrue(close(ev(LD.arsinh(LD.X), '-2.5'), mp.asinh(mp.mpf('-2.5'))))

    def test_floor_and_fract_from_the_branch_cut(self):
        for x in ['3.25', '-0.4', '-2.75', '0.999']:
            self.assertTrue(close(ev(LD.floor(LD.X), x), mp.floor(x)))
            self.assertTrue(close(ev(LD.fract(LD.X), x), mp.mpf(x) - mp.floor(x)))

    def test_floor_at_an_integer_is_a_cut_site(self):
        # Lean proves floor(2) = 2.  At x = 2 the tree takes Log(-1) of a value
        # the float tracker cannot certify as exactly real, so it keeps both
        # branches (2 and 1); just off the integer the value is unambiguous.
        vals = evaluate_branches(LD.floor(LD.X), {"x": mp.mpf(2)})
        self.assertTrue(any(close(v, 2) for v in vals))
        self.assertTrue(close(ev(LD.floor(LD.X), mp.mpf(2) + mp.mpf("1e-25")), 2))
        self.assertTrue(close(ev(LD.floor(LD.X), mp.mpf(2) - mp.mpf("1e-25")), 1))

    def test_gamma_family_is_euler_product(self):
        s = mp.mpf("2.5")
        with mp.workdps(40):
            got = evaluate(LD.gamma_seq(LD.X, 4), {"x": s})
            want = mp.power(4, s) * 24 / mp.fprod(s + j for j in range(5))
        self.assertTrue(close(got, want))

    def test_gamma_step_circuit_iterates_to_gamma(self):
        # one finite tree, fed back into itself, converges to Gamma(s)
        s = mp.mpf("2.5")
        step = LD.gamma_step()
        P = 1 / (s * (s + 1))
        for n in range(1, 400):
            P = evaluate(step, {"x": s, "y": mp.mpf(n), "z": P})
        # Euler converges like s(s+1)/2n: about 1.1% at n = 400
        self.assertLess(abs(P - mp.gamma(s)) / mp.gamma(s), mp.mpf("0.02"))
        seq = mp.power(400, s) * mp.factorial(400) / mp.fprod(s + j for j in range(401))
        self.assertTrue(close(P, seq, "1e-25"))

    def test_gaussian(self):
        self.assertTrue(close(ev(LD.gauss(), '0.6'), mp.exp(-mp.pi * mp.mpf('0.6') ** 2)))

    def test_dft4_total_complex_at_cancellations(self):
        from eml.tree import one
        # (1, x, y, z) at (x, y, z) = (-1, 0, 0) -> DFT_4 = (0, 1 + i, 2, 1 - i)
        env = {"x": mp.mpf(-1), "y": mp.mpf(0), "z": mp.mpf(0)}
        self.assertTrue(close(evaluate(LD.dft4_re0(one(), LD.X, LD.Y, LD.Z), env), 0))
        self.assertTrue(close(evaluate(LD.dft4_re2(one(), LD.X, LD.Y, LD.Z), env), 2))
        self.assertTrue(close(evaluate(LD.sub_total(LD.Z, LD.X), env), 1))


if __name__ == "__main__":
    unittest.main()
