"""Tests for geometric step operators (eml.geom_step) and mirrored quaternion trees (eml.quat_tree)."""
import unittest

import mpmath as mp

from eml import compact as C, geom_step as GS, operators as O, quat_tree as QT, transformer as T
from eml.circuit import Circuit

PREC = 256


def ub(z) -> float:
    return float(abs(z).upper())


class GeometricStepTests(unittest.TestCase):
    def test_tree_level_geom_scale_double_and_pow(self):
        x, t = T.inp(0), T.inp(1)
        scaled = GS.geom_scale(x, t)
        doubled = GS.geom_double(x)
        p13 = GS.geom_pow(x, 13)
        cp = T.Compiled([scaled, doubled, p13])
        with mp.workdps(60):
            xv, tv = mp.mpf("1.7"), mp.mpf("0.4")
            balls, _ = cp.evaluate({"v0": xv, "v1": tv}, prec=PREC, target=1e-40)
            wants = [xv * mp.exp(tv), xv ** 2, xv ** 13]
            for b, w in zip(balls, wants):
                got = mp.mpf(b.real.mid().str(45, radius=False))
                self.assertLess(abs(got - w) / abs(w), mp.mpf("1e-38"))

    def test_geometric_series_doubling_in_log_steps(self):
        r = O.var("r")
        s_64 = GS.geom_series_doubling(r, 6)    # 2^6 = 64 terms in 6 doubling steps
        s_37 = GS.geom_series_expr(r, 37)       # arbitrary N = 37 in O(log N)
        balls, cp, _ = O.evaluate([s_64, s_37], {"r": 0.75}, prec=PREC)
        self.assertLess(cp.gates, 2500)
        with mp.workdps(60):
            rv = mp.mpf("0.75")
            for b, n in zip(balls, (64, 37)):
                want = (1 - rv ** n) / (1 - rv)
                got = mp.mpf(b.real.mid().str(45, radius=False))
                self.assertLess(abs(got - want) / want, mp.mpf("1e-38"))

    def test_fibonacci_geometric_operator_squaring(self):
        f30 = GS.fibonacci_geom(30)
        f50 = GS.fibonacci_geom(50)
        balls, _, _ = O.evaluate([f30, f50], {}, prec=PREC)
        self.assertEqual(round(float(balls[0].real.mid())), 832040)
        self.assertEqual(round(float(balls[1].real.mid())), 12586269025)

    def test_binary_split_series_exp_erf_and_bessel(self):
        x = O.var("x")
        e_expr = GS.exp_binary_split(x, terms=28)
        erf_expr = GS.erf_binary_split(x, terms=26)
        j0_expr = GS.bessel_j_binary_split(0, x, terms=18)
        with mp.workdps(50):
            xv = mp.mpf("1.2")
            balls, _, _ = O.evaluate([e_expr, erf_expr, j0_expr], {"x": xv}, prec=PREC)
            wants = [mp.exp(xv), mp.erf(xv), mp.besselj(0, xv)]
            for b, w in zip(balls, wants):
                got = mp.mpf(b.real.mid().str(45, radius=False))
                self.assertLess(abs(got - w) / abs(w), mp.mpf("1e-22"))

    def test_log_real_geometric_arithmetic(self):
        x, y = O.var("x"), O.var("y")
        lx = GS.LogReal.from_positive(x)
        ly = GS.LogReal.from_positive(y)
        expr = lx.pow_int(5).mul(ly.square()).div(lx).to_expr()  # x^4 * y^2
        with mp.workdps(60):
            xv, yv = mp.mpf("2.3"), mp.mpf("1.7")
            balls, _, _ = O.evaluate([expr], {"x": xv, "y": yv}, prec=PREC)
            want = (xv ** 4) * (yv ** 2)
            got = mp.mpf(balls[0].real.mid().str(45, radius=False))
            self.assertLess(abs(got - want) / want, mp.mpf("1e-38"))

    def test_quadratically_and_geometrically_convergent_programs(self):
        with mp.workdps(50):
            # 1. pi via AGM (5 steps -> > 40 digits)
            p_pi = GS.pi_agm_program(5)
            b_pi, _ = p_pi.run({}, 512)
            got_pi = mp.mpf(b_pi.real.mid().str(45, radius=False))
            self.assertLess(abs(got_pi - mp.pi), mp.mpf("1e-38"))

            # 2. Gamma(2.5) via log-shift + Stirling (20+10 -> > 25 digits)
            p_gam = GS.gamma_geom_program(20, 10)
            b_gam, _ = p_gam.run({GS.PARAM_ID: mp.mpf("2.5")}, 512)
            got_gam = mp.mpf(b_gam.real.mid().str(45, radius=False))
            self.assertLess(abs(got_gam - mp.gamma(mp.mpf("2.5"))), mp.mpf("1e-22"))

            # 3. Borwein zeta(s) across s > 1, critical strip s = 0.5, and s = -1
            p_zeta = GS.zeta_geom_program(28)
            for sv in (mp.mpf("3.0"), mp.mpf("0.5"), mp.mpf("-1.0")):
                b_z, _ = p_zeta.run({GS.PARAM_ID: sv}, 512)
                got_z = mp.mpf(b_z.real.mid().str(45, radius=False))
                self.assertLess(abs(got_z - mp.zeta(sv)), mp.mpf("1e-18"))


class MirroredQuaternionTreeTests(unittest.TestCase):
    def test_pure_eml_pair_tree_ij_and_ji_yield_k_and_neg_k(self):
        i_op = QT.pure_i_pair()
        j_op = QT.pure_j_mirror()
        k_op = i_op @ j_op
        neg_k_op = j_op @ i_op

        u, v = 0.3 + 0.7j, -0.4 + 0.2j
        # Verify I @ J = (i*v, i*u) and J @ I = (-i*v, -i*u) via branch-exact evaluator
        k_u, k_v = k_op.eval_branches(u, v)
        nk_u, nk_v = neg_k_op.eval_branches(u, v)
        for val in k_u:
            self.assertLess(abs(val - (1j * v)), 1e-14)
        for val in k_v:
            self.assertLess(abs(val - (1j * u)), 1e-14)
        for val in nk_u:
            self.assertLess(abs(val - (-1j * v)), 1e-14)
        for val in nk_v:
            self.assertLess(abs(val - (-1j * u)), 1e-14)

        # Verify I^2 = J^2 = K^2 = I @ J @ K = -Id
        for op in (i_op @ i_op, j_op @ j_op, k_op @ k_op, i_op @ j_op @ k_op):
            bu, bv = op.eval_branches(u, v)
            for val in bu:
                self.assertLess(abs(val + u), 1e-14)
            for val in bv:
                self.assertLess(abs(val + v), 1e-14)

    def test_quat_spinor_basis_multiplication_and_geometric_powers(self):
        # All Cayley multiplication rules via @
        st = (QT.CL.CExpr.lift(O.var("u0") + 0), QT.CL.CExpr.lift(O.var("v0") + 0))
        I, J, K, NK = QT.SPINOR_I, QT.SPINOR_J, QT.SPINOR_K, QT.SPINOR_NEG_K
        env = {}
        # K + NK == 0, J @ K == I, K @ J == -I, K @ I == J, I @ K == -J
        for diff in (
            (K + NK).components(),
            (J @ K - I).components(),
            (K @ J + I).components(),
            (K @ I - J).components(),
            (I @ K + J).components(),
            (I @ J @ K + QT.SPINOR_ONE).components(),
        ):
            balls, _, _ = O.evaluate(list(diff), env, prec=PREC)
            for b in balls:
                self.assertLess(ub(b), 1e-40)

        # Non-commuting general quaternions + geometric power q^n in O(log n) iterations
        p = QT.QuatSpinor.vars("p")
        q = QT.QuatSpinor.vars("q")
        p_env = {"p0": 0.5, "p1": 0.5, "p2": 0.5, "p3": 0.5,
                 "q0": 1.2, "q1": -0.4, "q2": 0.7, "q3": 0.9}
        # p = (1+i+j+k)/2 has order 6: p^3 = -1, p^6 = 1, p^1000 = p^4 = -p
        p1000 = QT.QuatSpinor.from_components(0.5, 0.5, 0.5, 0.5).geom_pow(1000)
        b_p1000, _ = p1000.evaluate({}, prec=PREC)
        for b, want in zip(b_p1000, (-0.5, -0.5, -0.5, -0.5)):
            self.assertLess(ub(b - want), 1e-40)

        # 3D rotation of i by p = (1+i+j+k)/2 maps i -> j
        rot_i = p.rotate(QT.SPINOR_I)
        b_rot, _ = rot_i.evaluate(p_env, prec=PREC)
        for b, want in zip(b_rot, (0.0, 0.0, 1.0, 0.0)):
            self.assertLess(ub(b - want), 1e-40)

        # p @ q != q @ p
        b_diff, _ = ((p @ q) - (q @ p)).evaluate(p_env, prec=PREC)
        self.assertGreater(ub(b_diff[3]), 0.1)


if __name__ == "__main__":
    unittest.main()
