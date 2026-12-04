"""Tests for exponential/logarithmic step operators (eml.exp_log_steps) and symbolic unwinding analysis."""
import json
import unittest
from pathlib import Path

import mpmath as mp

from eml import exp_log_steps as EL, novelty, operators as O
from eml.canonical import deserialize
from eml.tree import EML, Leaf

ROOT = Path(__file__).resolve().parent.parent
PREC = 256


class ExpLogStepTests(unittest.TestCase):
    def test_borwein_quartic_pi_3_steps(self):
        with mp.workdps(60):
            b_pi, _ = EL.pi_borwein_quartic_program(3).run({}, 512)
            got = mp.mpf(b_pi.real.mid().str(52, radius=False))
            self.assertLess(abs(got - mp.pi), mp.mpf("1e-48"))

    def test_jacobi_theta3_dedekind_eta_and_carlson_rf_rc(self):
        with mp.workdps(60):
            b_th, _ = EL.jacobi_theta3_program(10).run({EL.PARAM_X.id: mp.mpf("0.25")}, 512)
            want_th = mp.jtheta(3, 0, mp.mpf("0.25"))
            self.assertLess(abs(mp.mpf(b_th.real.mid().str(52, radius=False)) - want_th), mp.mpf("1e-48"))

            q = mp.mpf("0.2")
            b_eta, _ = EL.dedekind_eta_pentagonal_program(12).run({EL.PARAM_X.id: q}, 512)
            want_eta = (q ** (mp.mpf(1) / 24)) * mp.qp(q, q)
            self.assertLess(abs(mp.mpf(b_eta.real.mid().str(52, radius=False)) - want_eta), mp.mpf("1e-48"))

            b_rf, _ = EL.carlson_rf_program(8).run(
                {EL.PARAM_X.id: mp.mpf(1), EL.PARAM_Y.id: mp.mpf(2), EL.PARAM_Z.id: mp.mpf(4)}, 512
            )
            self.assertLess(abs(mp.mpf(b_rf.real.mid().str(50, radius=False)) - mp.elliprf(1, 2, 4)), mp.mpf("1e-30"))

            b_rc, _ = EL.carlson_rc_program(8).run({EL.PARAM_X.id: mp.mpf(1), EL.PARAM_Y.id: mp.mpf(2)}, 512)
            self.assertLess(abs(mp.mpf(b_rc.real.mid().str(50, radius=False)) - mp.elliprc(1, 2)), mp.mpf("1e-32"))

    def test_log_log_real_tower_and_contractive_log_steps(self):
        with mp.workdps(60):
            # 2^(2^20): verify double-log lam = ln(ln(2^(2^20))) without overflow
            ll20 = EL.LogLogReal.from_gt_one(O.const(2)).iterated_square(20)
            b_lam, _, _ = O.evaluate([ll20.lam], {}, prec=PREC)
            want_lam = mp.log(mp.mpf(2) ** 20 * mp.log(2))
            self.assertLess(abs(mp.mpf(b_lam[0].real.mid().str(45, radius=False)) - want_lam), mp.mpf("1e-38"))

            # 2^(2^8): verify full recovery of ln(2^(2^8))
            ll8 = EL.LogLogReal.from_gt_one(O.const(2)).iterated_square(8)
            b_ln, _, _ = O.evaluate([ll8.to_log_magnitude()], {}, prec=PREC)
            want_ln = mp.mpf(2) ** 8 * mp.log(2)
            self.assertLess(abs(mp.mpf(b_ln[0].real.mid().str(45, radius=False)) - want_ln) / want_ln, mp.mpf("1e-38"))

            # Contractive right-slot Log steps for Omega and phi
            b_om, _ = EL.omega_log_program(40).run({}, 512)
            self.assertLess(abs(mp.mpf(b_om.real.mid().str(45, radius=False)) - mp.lambertw(1)), mp.mpf("1e-11"))
            b_ph, _ = EL.golden_log_program(60).run({}, 512)
            self.assertLess(abs(mp.mpf(b_ph.real.mid().str(45, radius=False)) - (1 + mp.sqrt(5)) / 2), mp.mpf("1e-15"))


class UnwindingTrackerTests(unittest.TestCase):
    def test_parametric_lift_cancellation_delta_k(self):
        # R(x, y) = R(1, y): exact mod-2pi cancellation with unwinding difference K_exp(e^x - log y) - K_exp(e - log y)
        one, x, y = Leaf(0), Leaf(1), Leaf(2)
        lhs = EML(x, EML(EML(x, y), one))
        rhs = EML(one, EML(EML(one, y), one))
        info = novelty.analyze_mod2pi_cancellation(lhs, rhs)
        self.assertTrue(info["is_log_cancellation"])
        self.assertEqual(info["classification"], "sector_log_cancellation")
        self.assertEqual(info["core_lhs"], "log(y)")
        self.assertEqual(info["core_rhs"], "log(y)")
        self.assertEqual(info["delta_k_terms"], 2)

    def test_redundant_global_self_cancelling_unwinding(self):
        # exp(log(x)) - log(exp(x)) == 0 mod 2pi*i, with K_exp(x) remaining;
        # whereas (R(x,y) - R(x,y)) or exp(R(x,y)) - exp(R(1,y)) has delta_k == 0
        one, x, y = Leaf(0), Leaf(1), Leaf(2)
        lhs = EML(EML(x, EML(EML(x, y), one)), one)  # exp(R(x, y)) = y identically
        rhs = y
        info = novelty.analyze_mod2pi_cancellation(lhs, rhs)
        self.assertTrue(info["is_log_cancellation"])
        # Because outer exp absorbs 2*pi*i*K, delta_k vanishes identically!
        self.assertEqual(info["classification"], "redundant_global")
        self.assertEqual(info["delta_k"], "0")

    def test_rulebooks_unwinding_audit(self):
        for rel in ("laws/rules_n6_xy.json", "laws/rules_n6_xi.json"):
            data = json.load(open(ROOT / rel))
            rules = data.get("rules", data) if isinstance(data, dict) else data
            for r in rules:
                lhs = deserialize(bytes.fromhex(r["lhs_hex"]))
                rhs = deserialize(bytes.fromhex(r["rhs_hex"]))
                info = novelty.analyze_mod2pi_cancellation(lhs, rhs)
                self.assertTrue(info["is_log_cancellation"])


if __name__ == "__main__":
    unittest.main()
