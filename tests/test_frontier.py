"""Tests for eml.frontier: CProgram complex special functions, modular forms, Carlson integrals, and Riemann zeros."""
import unittest

import mpmath as mp

from eml import frontier as F


class FrontierCProgramTests(unittest.TestCase):
    def test_complex_riemann_zeta_at_first_nontrivial_zero(self):
        with mp.workdps(55):
            z0 = mp.zetazero(1)
            val = F.zeta_complex_program(36).run({"s": z0}, prec=512)
            self.assertLess(abs(complex(val.mid())), 1e-18)

    def test_complex_jacobi_theta_and_modular_forms(self):
        with mp.workdps(55):
            tau = mp.mpc("0.1", "1.2")
            zv = mp.mpc("0.3", "-0.2")
            q = mp.exp(mp.pi * 1j * tau)
            for kind in (1, 2, 3, 4):
                got = F.jacobi_theta_complex_program(kind, 12).run({"z": zv, "tau": tau}, prec=512)
                want = mp.jtheta(kind, zv, q)
                self.assertLess(abs(complex(got.mid()) - complex(want)) / max(1.0, abs(complex(want))), 1e-14)

            lam, j_val = F.eval_modular_lambda_and_j(tau, prec=512)
            lam_c = complex(lam.mid())
            j_c = complex(j_val.mid())
            # Modular identity: j(tau) == 256 * (1 - lam + lam^2)^3 / (lam^2 * (1 - lam)^2)
            j_from_lam = 256.0 * (1 - lam_c + lam_c ** 2) ** 3 / (lam_c ** 2 * (1 - lam_c) ** 2)
            self.assertLess(abs(j_c - j_from_lam) / abs(j_c), 1e-13)

            q2 = mp.exp(2 * mp.pi * 1j * tau)
            got_eta = F.dedekind_eta_complex_program(12).run({"tau": tau}, prec=512)
            want_eta = (q2 ** (mp.mpf(1) / 24)) * mp.qp(q2, q2)
            self.assertLess(abs(complex(got_eta.mid()) - complex(want_eta)) / abs(complex(want_eta)), 1e-14)


class FrontierSpecialFunctionsTests(unittest.TestCase):
    def test_carlson_rd_rg_rj_and_classical_special_functions(self):
        with mp.workdps(55):
            cases = [
                (F.carlson_rd_program(8), {F.PARAM_X.id: 1, F.PARAM_Y.id: 2, F.PARAM_Z.id: 4}, mp.elliprd(1, 2, 4), 1e-28),
                (F.carlson_rg_program(8), {F.PARAM_X.id: 1, F.PARAM_Y.id: 2, F.PARAM_Z.id: 4}, mp.elliprg(1, 2, 4), 1e-28),
                (F.carlson_rj_program(8, p_gt_max=False), {F.PARAM_X.id: 1, F.PARAM_Y.id: 2, F.PARAM_Z.id: 4, F.PARAM_P.id: 3}, mp.elliprj(1, 2, 4, 3), 1e-28),
                (F.carlson_rj_program(8, p_gt_max=True), {F.PARAM_X.id: 1, F.PARAM_Y.id: 2, F.PARAM_Z.id: 4, F.PARAM_P.id: 5}, mp.elliprj(1, 2, 4, 5), 1e-28),
                (F.const_catalan_program(48), {}, mp.catalan, 1e-28),
                (F.hurwitz_zeta_program(20, 8), {F.PARAM_X.id: mp.mpf("3"), F.PARAM_Y.id: mp.mpf("1.5")}, mp.zeta(3, mp.mpf("1.5")), 1e-20),
                (F.hypergeometric_2f1_program(28), {F.PARAM_X.id: mp.mpf("0.5"), F.PARAM_Y.id: mp.mpf("0.5"), F.PARAM_Z.id: mp.mpf("1"), F.PARAM_P.id: mp.mpf("0.25")}, mp.hyp2f1(mp.mpf("0.5"), mp.mpf("0.5"), 1, mp.mpf("0.25")), 1e-18),
                (F.bessel_i_program(0, 18), {F.PARAM_X.id: mp.mpf("1.5")}, mp.besseli(0, mp.mpf("1.5")), 1e-25),
            ]
            for prog, par, want, tol in cases:
                b, _ = prog.run(par, 512)
                got = mp.mpf(b.real.mid().str(45, radius=False))
                self.assertLess(float(abs(got - want) / max(mp.mpf(1), abs(want))), tol, prog.name)


if __name__ == "__main__":
    unittest.main()
