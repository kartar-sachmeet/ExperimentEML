"""Tests for Quaternions (H) and non-elementary special functions via EML circuits and @."""
import unittest

import mpmath as mp
from flint import acb, arb, ctx

from eml import math_map as MM, operators as O, transformer as T

PREC = 256


def ub(z):
    return float(abs(z).upper())


class QuaternionTests(unittest.TestCase):
    def test_non_commuting_multiplication_and_inverse(self):
        p = MM.Quat.vars("p")
        q = MM.Quat.vars("q")
        pq = p * q
        qp = q * p
        # pq != qp and q * q^{-1} = 1
        inv_check = q * q.inv() - MM.Quat.const(1)
        env = {"p0": 1.2, "p1": -0.4, "p2": 0.7, "p3": 0.9,
               "q0": -0.5, "q1": 1.1, "q2": -0.3, "q3": 0.8}
        b_pq, _ = MM.eval_quat(pq, env, prec=PREC)
        b_qp, _ = MM.eval_quat(qp, env, prec=PREC)
        b_id, _ = MM.eval_quat(inv_check, env, prec=PREC)
        # k-component differs: p*q != q*p
        self.assertGreater(abs(complex(b_pq[3].mid()).real - complex(b_qp[3].mid()).real), 0.1)
        for z in b_id:
            self.assertLess(ub(z), 1e-40)

    def test_quaternion_basis_as_linear_substitutions(self):
        # I @ J = K, J @ I = -K, I @ J @ K = -Id
        ij = MM.Q_I @ MM.Q_J
        ji = MM.Q_J @ MM.Q_I
        ijk = MM.Q_I @ MM.Q_J @ MM.Q_K
        st = [O.var(f"v{i}") for i in range(4)]
        env = {"v0": 0.3, "v1": -0.7, "v2": 1.1, "v3": 0.5}
        v_ij, _, _ = O.evaluate(ij(st), env, prec=PREC)
        v_k, _, _ = O.evaluate(MM.Q_K(st), env, prec=PREC)
        v_ji, _, _ = O.evaluate(ji(st), env, prec=PREC)
        v_ijk, _, _ = O.evaluate(ijk(st), env, prec=PREC)
        for a, b in zip(v_ij, v_k):
            self.assertLess(ub(a - b), 1e-40)
        for a, b in zip(v_ji, v_k):
            self.assertLess(ub(a + b), 1e-40)
        for a, key in zip(v_ijk, ("v0", "v1", "v2", "v3")):
            self.assertLess(ub(a + env[key]), 1e-40)

    def test_quaternion_exp_log_roundtrip_in_arb(self):
        qs = [T.inp(i) for i in range(4)]
        exp_roots, _ = MM.quat_exp_trees(tuple(qs))
        log_roots, _ = MM.quat_log_trees(tuple(qs))
        cp_exp = T.Compiled(exp_roots)
        cp_log = T.Compiled(log_roots)
        # q = 0.3 + 0.2i - 0.1j + 0.4k -> exp(q), then log(exp(q)) == q
        q_in = {"v0": 0.3, "v1": 0.2, "v2": -0.1, "v3": 0.4}
        eballs, _ = cp_exp.evaluate(q_in, prec=PREC, target=1e-35)
        q_exp_env = {f"v{i}": complex(b.mid()) for i, b in enumerate(eballs)}
        lballs, _ = cp_log.evaluate(q_exp_env, prec=PREC, target=1e-35)
        for key, b in zip(("v0", "v1", "v2", "v3"), lballs):
            self.assertAlmostEqual(complex(b.mid()).real, q_in[key], places=12)
            self.assertLess(abs(complex(b.mid()).imag), 1e-12)


class SpecialFunctionProgramsTests(unittest.TestCase):
    def test_lambert_w_erf_zeta_bessel_and_elliptic_k(self):
        with mp.workdps(50):
            # 1. Lambert W(1) = Omega and W(2.5)
            pw = MM.lambert_w_program(8)
            for xv in (mp.mpf("1.0"), mp.mpf("2.5")):
                val, _ = pw.run({MM.PARAM_ID: xv}, 512)
                want = mp.lambertw(xv).real
                self.assertLess(abs(mp.mpf(val.real.mid().str(45, radius=False)) - want), mp.mpf("1e-35"))

            # 2. erf(1.2)
            pe = MM.erf_program(24)
            val, _ = pe.run({MM.PARAM_ID: mp.mpf("1.2")}, 512)
            self.assertLess(abs(mp.mpf(val.real.mid().str(45, radius=False)) - mp.erf(mp.mpf("1.2"))), mp.mpf("1e-22"))

            # 3. zeta(3) via Euler-Maclaurin
            pz = MM.zeta_program(50)
            val, _ = pz.run({MM.PARAM_ID: mp.mpf("3.0")}, 512)
            self.assertLess(abs(mp.mpf(val.real.mid().str(45, radius=False)) - mp.zeta(3)), mp.mpf("1e-9"))

            # 4. Bessel J_0(1.5) and J_1(1.5)
            for order in (0, 1):
                pb = MM.bessel_j_program(order=order, terms=18)
                val, _ = pb.run({MM.PARAM_ID: mp.mpf("1.5")}, 512)
                want = mp.besselj(order, mp.mpf("1.5"))
                self.assertLess(abs(mp.mpf(val.real.mid().str(45, radius=False)) - want), mp.mpf("1e-25"))

            # 5. Elliptic K(0.5) via AGM
            pk = MM.elliptic_k_program(8)
            val, _ = pk.run({MM.PARAM_ID: mp.mpf("0.5")}, 512)
            want = mp.ellipk(mp.mpf("0.5"))
            self.assertLess(abs(mp.mpf(val.real.mid().str(45, radius=False)) - want), mp.mpf("1e-35"))


if __name__ == "__main__":
    unittest.main()
