"""Tests for harmonic steps, hardware tail models (eml.harmonic), and 99%-cancellation filtering (eml.novelty)."""
import json
import math
import random
import unittest
from pathlib import Path

import mpmath as mp

from eml import geom_step as GS, harmonic as H, novelty, operators as O
from eml.canonical import deserialize

PREC = 256
ROOT = Path(__file__).resolve().parent.parent


class HarmonicStepTests(unittest.TestCase):
    def test_chebyshev_and_harmonic_rotation_matrix_squaring(self):
        x = O.var("x")
        t25 = H.chebyshev_t_geom(25, x)
        u15 = H.chebyshev_u_geom(15, x)
        with mp.workdps(55):
            xv = mp.mpf("0.7")
            balls, _, _ = O.evaluate([t25, u15], {"x": xv}, prec=PREC)
            want_t = mp.chebyt(25, xv)
            want_u = mp.chebyu(15, xv)
            self.assertLess(abs(mp.mpf(balls[0].real.mid().str(45, radius=False)) - want_t), mp.mpf("1e-35"))
            self.assertLess(abs(mp.mpf(balls[1].real.mid().str(45, radius=False)) - want_u), mp.mpf("1e-35"))

        ct, st = O.var("c"), O.var("s")
        cn, sn = H.harmonic_rotation_geom(64, ct, st)
        with mp.workdps(55):
            th = mp.mpf("0.31")
            balls, _, _ = O.evaluate([cn, sn], {"c": mp.cos(th), "s": mp.sin(th)}, prec=PREC)
            self.assertLess(abs(mp.mpf(balls[0].real.mid().str(45, radius=False)) - mp.cos(64 * th)), mp.mpf("1e-35"))
            self.assertLess(abs(mp.mpf(balls[1].real.mid().str(45, radius=False)) - mp.sin(64 * th)), mp.mpf("1e-35"))

    def test_ahm_sqrt_and_harmonic_special_functions(self):
        with mp.workdps(55):
            # AHM sqrt without sqrt in the loop (7 steps -> > 50 digits)
            b_sq, _ = H.ahm_sqrt_program(7).run({GS.PARAM_ID: mp.mpf("5.0")}, 512)
            self.assertLess(abs(mp.mpf(b_sq.real.mid().str(45, radius=False)) - mp.sqrt(5)), mp.mpf("1e-38"))

            # Harmonic number binary split H_32 vs Euler-Maclaurin H_64
            h32 = H.harmonic_binary_split(32)
            b_h32, _, _ = O.evaluate([h32], {}, prec=PREC)
            want_32 = sum(mp.mpf(1) / k for k in range(1, 33))
            self.assertLess(abs(mp.mpf(b_h32[0].real.mid().str(45, radius=False)) - want_32), mp.mpf("1e-38"))

            b_h64, _ = H.harmonic_asymptotic_program(12, 8).run({GS.PARAM_ID: mp.mpf("64")}, 512)
            want_64 = sum(mp.mpf(1) / k for k in range(1, 65))
            self.assertLess(abs(mp.mpf(b_h64.real.mid().str(45, radius=False)) - want_64), mp.mpf("1e-32"))

            b_psi, _ = H.digamma_geom_program(20, 8).run({GS.PARAM_ID: mp.mpf("2.5")}, 512)
            self.assertLess(abs(mp.mpf(b_psi.real.mid().str(45, radius=False)) - mp.digamma(mp.mpf("2.5"))), mp.mpf("1e-22"))

            b_gam, _ = H.euler_gamma_geom_program(24, 8).run({}, 512)
            self.assertLess(abs(mp.mpf(b_gam.real.mid().str(45, radius=False)) - mp.euler), mp.mpf("1e-23"))

            b_ee, _ = H.elliptic_e_agm_program(8).run({GS.PARAM_ID: mp.mpf("0.5")}, 512)
            self.assertLess(abs(mp.mpf(b_ee.real.mid().str(45, radius=False)) - mp.ellipe(mp.mpf("0.5"))), mp.mpf("1e-26"))

            b_p8, _ = H.legendre_p_program(8).run({GS.PARAM_ID: mp.mpf("0.6")}, 512)
            self.assertLess(abs(mp.mpf(b_p8.real.mid().str(45, radius=False)) - mp.legendre(8, mp.mpf("0.6"))), mp.mpf("1e-40"))

    def test_hardware_harmonic_tail_reduces_cycles_and_rom(self):
        rng = random.Random(1)
        W, F = 32, 22
        amax = (W - F - 3) * math.log(2)
        cases = [(rng.uniform(-amax, amax), math.exp(rng.uniform(-(F - 2) * 0.6, (W - F - 3) * 0.6)))
                 for _ in range(60)]
        base = H.simulate_baseline_real_gate(W, F, cases)
        harm = H.simulate_harmonic_tail_real_gate(W, F, cases)
        cordic = H.simulate_complex_cordic_tail_gain(W, F)
        self.assertLess(harm.cycles_mean, 0.75 * base.cycles_mean)
        self.assertLess(harm.rom_entries, base.rom_entries)
        self.assertLess(harm.max_err_ulps, 1.0)
        self.assertEqual(cordic["atan_tail_max_diff_guard_ulps"], 0)
        self.assertGreater(cordic["atan_rom_saved_pct"], 50.0)


class CancellationFilterTests(unittest.TestCase):
    def test_rulebooks_100_percent_classified_without_crashes(self):
        for rel in ("laws/rules_n6_xy.json", "laws/rules_n6_xi.json"):
            data = json.load(open(ROOT / rel))
            rules = data.get("rules", data) if isinstance(data, dict) else data
            tiers = {"useless_global_cancellation": 0, "sector_cancellation": 0, "non_cancellation": 0}
            for r in rules:
                lhs = deserialize(bytes.fromhex(r["lhs_hex"]))
                rhs = deserialize(bytes.fromhex(r["rhs_hex"]))
                res = novelty.classify_rule_value(lhs, rhs, r.get("label", "generic"))
                tiers[res["tier"]] += 1
                self.assertTrue(novelty.is_trivial_cancellation(lhs, rhs))
            self.assertEqual(tiers["non_cancellation"], 0)
            self.assertGreater(tiers["useless_global_cancellation"], 0)
            self.assertGreater(tiers["sector_cancellation"], 0)


if __name__ == "__main__":
    unittest.main()
