"""Tests for eml.clifford: Cl(p, q, r) Geometric Algebra and Dirac operators."""
import unittest

from flint import arb, ctx

from eml import clifford as CL, operators as O, transformer as T


def ub(z) -> float:
    return float(abs(z).upper())


class CliffordAlgebraTests(unittest.TestCase):
    def test_blade_products_and_signatures(self):
        # Quaternion isomorphism: Cl(0, 2) with i = e0, j = e1, k = e01
        h = CL.Signature(0, 2)
        e0, e1 = CL.Multivector.basis(h, 0), CL.Multivector.basis(h, 1)
        e01 = e0 * e1
        self.assertEqual((e0 * e0).scalar_part().re, O.const(-1))
        self.assertEqual((e1 * e1).scalar_part().re, O.const(-1))
        self.assertEqual((e01 * e01).scalar_part().re, O.const(-1))
        self.assertTrue((e0 * e1 - e01).is_zero)
        self.assertTrue((e1 * e0 + e01).is_zero)

        # Degenerate PGA Cl(3, 0, 1): e3^2 = 0
        pga = CL.Signature(3, 0, 1)
        e3 = CL.Multivector.basis(pga, 3)
        e2 = CL.Multivector.basis(pga, 2)
        self.assertTrue((e3 * e3).is_zero)
        self.assertTrue((e2 * e2 - 1).is_zero)
        self.assertTrue((e2 * e3 + e3 * e2).is_zero)

    def test_products_grade_involutions_and_reflection(self):
        cl3 = CL.Signature(3, 0)
        x, y, z = O.var("x"), O.var("y"), O.var("z")
        a = CL.Multivector.vector(cl3, [x, y, z])
        b = CL.Multivector.vector(cl3, [O.const(2), O.const(-1), O.const(3)])
        # Geometric product identity: a*b = a.dot(b) + (a ^ b)
        diff = (a * b) - (a.dot(b) + (a ^ b))
        vals, _ = diff.evaluate({"x": 1.3, "y": -0.7, "z": 0.4})
        for v in vals.values():
            self.assertLess(ub(v), 1e-40)

        # Dual of pseudoscalar inverse restores orthogonal complement:
        e0, e1, e2 = (CL.Multivector.basis(cl3, k) for k in range(3))
        I3 = e0 * e1 * e2
        self.assertTrue(((I3 * I3.reverse()) - 1).is_zero)
        self.assertTrue(((e0 ^ e1) - e2 * I3).is_zero)

        # Reflection across unit vector n = (e0 + e1)/sqrt(2) swaps x <-> -y in xy-plane
        r2 = O.SQRT2 / O.const(2)
        n = CL.Multivector.vector(cl3, [r2, r2, O.ZERO])
        ref = a.reflect(n)
        vals_r, _ = ref.evaluate({"x": 2.5, "y": -1.2, "z": 3.7})
        self.assertLess(ub(vals_r[1] - 1.2), 1e-40)
        self.assertLess(ub(vals_r[2] - (-2.5)), 1e-40)
        self.assertLess(ub(vals_r[4] - 3.7), 1e-40)

    def test_lorentz_boost_rotor_invariance_cl13(self):
        st = CL.Signature(1, 3)  # (+, -, -, -)
        t, x, y, z, eta = O.var("t"), O.var("x"), O.var("y"), O.var("z"), O.var("eta")
        v = CL.Multivector.vector(st, [t, x, y, z])
        # Boost plane B = e0 * e1 satisfies B^2 = +1
        B = CL.Multivector.basis(st, 0, 1)
        self.assertTrue((B * B - 1).is_zero)
        R = CL.boost_rotor(B, eta)
        # R * ~R == 1
        unit_err = (R * R.reverse()) - 1
        v_boosted = R.sandwich(v)
        # Minkowski interval t^2 - x^2 - y^2 - z^2 must be invariant
        interval_diff = v_boosted.norm_sq() - v.norm_sq()
        balls, _, _ = CL.evaluate_cexprs(
            [unit_err.scalar_part(), interval_diff],
            {"t": 2.3, "x": 1.1, "y": -0.4, "z": 0.9, "eta": 0.65},
        )
        for b in balls:
            self.assertLess(ub(b), 1e-38)

    def test_vector_derivative_monogenic_and_wave_operator(self):
        # 2D Euclidean Dirac / vector derivative nabla = e0 dx + e1 dy on Cl(2, 0)
        cl2 = CL.Signature(2, 0)
        x, y = O.var("x"), O.var("y")
        # Cauchy-Riemann holomorphic function as a vector field: (x^2 - y^2) e0 - 2xy e1
        # Wait: div = 2x - 2x = 0, curl = d_x(-2xy) - d_y(x^2-y^2) = -2y + 2y = 0!
        f = CL.Multivector.vector(cl2, [x * x - y * y, O.const(-2) * x * y])
        df = CL.vector_derivative(f, ("x", "y"))
        vals, _ = df.evaluate({"x": 0.0, "y": 0.0})
        for v in vals.values():
            self.assertLess(ub(v), 1e-40)
        vals2, _ = df.evaluate({"x": 1.2, "y": -0.7})
        for v in vals2.values():
            self.assertLess(ub(v), 1e-40)

        # Cl(1, 3) Minkowski vector derivative squared equals d'Alembertian Box
        st = CL.Signature(1, 3)
        t = O.var("t")
        z = O.var("z")
        phi = O.exp(O.const(2) * t - x) + y * y * z
        psi_ga = phi * CL.Multivector.basis(st, 0) + (t * x) * CL.Multivector.basis(st, 1, 2)
        nabla2 = CL.vector_derivative(
            CL.vector_derivative(psi_ga, ("t", "x", "y", "z")),
            ("t", "x", "y", "z"),
        )
        # Box componentwise
        box_psi = (
            psi_ga.derivative("t").derivative("t")
            - psi_ga.derivative("x").derivative("x")
            - psi_ga.derivative("y").derivative("y")
            - psi_ga.derivative("z").derivative("z")
        )
        diff = nabla2 - box_psi
        bvals, _ = diff.evaluate({"t": 0.3, "x": -0.5, "y": 1.1, "z": 0.8})
        for v in bvals.values():
            self.assertLess(ub(v), 1e-35)

    def test_left_mul_linear_noncommuting(self):
        cl2 = CL.Signature(2, 0)
        L0 = CL.Multivector.basis(cl2, 0).left_mul_linear()
        L1 = CL.Multivector.basis(cl2, 1).left_mul_linear()
        anti = L0.coefficients() @ L1.coefficients() + L1.coefficients() @ L0.coefficients()
        self.assertTrue(anti.is_zero_structural())


class DiracOperatorTests(unittest.TestCase):
    def test_gamma_clifford_algebra_all_reps(self):
        I4 = CL.CMatrix.eye(4)
        for rep in ("dirac", "weyl", "majorana"):
            g = CL.dirac_gammas(rep)
            for mu in range(4):
                for nu in range(4):
                    anti = g[mu] @ g[nu] + g[nu] @ g[mu]
                    eta = 2 * CL.MINKOWSKI_METRIC[mu] if mu == nu else 0
                    diff = anti - (eta * I4)
                    grid, _ = diff.evaluate({})
                    for row in grid:
                        for c in row:
                            self.assertLess(ub(c), 1e-40)
            g5 = CL.gamma5(g)
            pl, pr = CL.chiral_projectors(g)
            # (gamma^5)^2 = I, P_L + P_R = I, P_L P_R = 0
            for M in (g5 @ g5 - I4, (pl + pr) - I4, pl @ pr, pl @ pl - pl):
                grid, _ = M.evaluate({})
                for row in grid:
                    for c in row:
                        self.assertLess(ub(c), 1e-40)

    def test_dirac_slash_squared_equals_klein_gordon(self):
        t, x, y, z = O.var("t"), O.var("x"), O.var("y"), O.var("z")
        psi = [
            O.exp(t - x) + y * z,
            CL.C_I * O.exp(y) * (t + z),
            (t * t - x * y) + CL.C_I * z,
            O.exp(x + y - t),
        ]
        for rep in ("dirac", "weyl"):
            g = CL.dirac_gammas(rep)
            d2_psi = CL.dirac_slash(CL.dirac_slash(psi, gammas=g), gammas=g)
            box_psi = CL.klein_gordon(psi)
            diff = [a - b for a, b in zip(d2_psi, box_psi)]
            balls, _ = CL.eval_spinor(diff, {"t": 0.0, "x": 0.4, "y": -0.6, "z": 0.9})
            for b in balls:
                self.assertLess(ub(b), 1e-35)

    def test_dirac_eigenspinor_and_evanescent_wave(self):
        # Momentum-space eigenspinor: (slashed(p) - m) u(p) = 0
        p1, p2, p3, m = O.var("p1"), O.var("p2"), O.var("p3"), O.var("m")
        E, u = CL.dirac_eigenspinor_u(p1, p2, p3, m, spin=0)
        res_p = (CL.feynman_slash((E, p1, p2, p3)) - CL.CExpr.lift(m) * CL.CMatrix.eye(4)) @ u
        balls, _ = CL.eval_spinor(res_p, {"p1": 0.7, "p2": -1.2, "p3": 0.4, "m": 1.5})
        for b in balls:
            self.assertLess(ub(b), 1e-38)

        # Wick/evanescent differential solution: psi(t,x,y,z) = (i slashed(k) + m) e_0 * exp(k.x)
        # where k0 = i*E => wait: for real k0, k_space with k0^2 - k^2 = -m^2:
        # Take k = (0, m, 0, 0) in Euclidean spatial decay exp(-m x):
        # d_t=0, d_x = -m -> slashed(partial) = -m * gamma^1; (i(-m gamma^1) - m) psi = -m(i gamma^1 + I) psi.
        # Since (i gamma^1)^2 = -(gamma^1)^2 = +I, (i gamma^1 + I)(i gamma^1 - I) = 0!
        decay = CL.CExpr(O.exp(-m * O.var("x")), O.ZERO)
        state = (CL.C_I * CL.DIRAC_GAMMAS[1] - CL.CMatrix.eye(4)) @ [CL.C_ONE, CL.C_ZERO, CL.C_ZERO, CL.C_ZERO]
        psi_wave = [c * decay for c in state]
        d_res = CL.dirac_operator(psi_wave, m)
        balls_w, _ = CL.eval_spinor(d_res, {"t": 0.0, "x": 0.8, "y": 0.0, "z": 0.0, "m": 1.5})
        for b in balls_w:
            self.assertLess(ub(b), 1e-38)

    def test_oscillatory_minkowski_plane_wave(self):
        # Complex plane wave exp(-i (E t - p.x)) via i_compact_tree and T.Ops('real', 'compact')
        p1, p2, p3, m = O.const(1), O.const(0), O.const(0), O.const(1)
        E = O.sqrt(m * m + p1 * p1 + p2 * p2 + p3 * p3)
        pw = CL.oscillatory_plane_wave(E, p1, p2, p3)
        # Apply i d_mu directly as real+i O.Expr check: (d_t^2 - d_x^2 + m^2) pw == 0
        kg_pw = O.derivative(O.derivative(pw, "t"), "t") - O.derivative(O.derivative(pw, "x"), "x") + (m * m) * pw
        balls, _, _ = O.evaluate(
            [kg_pw],
            {"t": 0.7, "x": 0.3, "y": 0.1, "z": -0.2},
            ops=T.Ops("real", "compact"),
        )
        self.assertLess(ub(balls[0]), 1e-35)


if __name__ == "__main__":
    unittest.main()
