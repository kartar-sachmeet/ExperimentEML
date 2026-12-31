"""Unit tests for all four Mathematical Physics Frontier tracks (experiments/mathphys_4tracks/)."""
import json
import unittest
from pathlib import Path
import mpmath as mp
import numpy as np


ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "experiments" / "mathphys_4tracks"


class TestMathPhys4Tracks(unittest.TestCase):
    def test_track1_smeft_higgs_and_ymh_bogomolny(self):
        summary = json.loads((BASE / "track1_symbolic_summary.json").read_text())
        self.assertEqual(summary["smeft_phi6_general_d"]["symbolic_residual"], "0")
        self.assertEqual(summary["smeft_phi6_tricritical_kink"]["symbolic_residual"], "0")
        self.assertEqual(summary["ymh_bps_protogenov_family"]["res_K"], "0")
        self.assertEqual(summary["ymh_bps_protogenov_family"]["res_H"], "0")

        # 200-dps verification of 4D Euclidean SMEFT phi^6 bounce: phi(r) = A / sqrt(a^2 + r^2)
        with mp.workdps(200):
            A = mp.mpf("1.37")
            a = mp.mpf("0.83")
            r0 = mp.mpf("1.49")
            phi = lambda r: A / mp.sqrt(a**2 + r**2)
            lap4 = mp.diff(phi, r0, 2) + (3 / r0) * mp.diff(phi, r0)
            rhs4 = -(1 / A**2) * phi(r0)**3 - (3 * a**2 / A**4) * phi(r0)**5
            self.assertLess(abs(lap4 - rhs4), mp.mpf("1e-195"))

        # Check Rust TSV hits exist and contain Prasad-Sommerfield BPS + 4D SMEFT bounce
        tsv = (BASE / "track1_higgs_ymh_hits.tsv").read_text()
        self.assertIn("ymh_bps_exact\tsize=3\tK=(r / sinh(r))", tsv)
        self.assertIn("smeft_phi6_d4\tsize=5\texpr=sqrt(inv((1 + sq(r))))", tsv)

    def test_track2_bohm_wdw_beta_family_and_cosmological_screening(self):
        summary = json.loads((BASE / "track2_symbolic_summary.json").read_text())
        self.assertEqual(summary["wdw_exact_beta_family"]["wdw_residual"], "0")
        self.assertEqual(summary["bohm_de_sitter_complex_shift"]["continuity_residual"], "0")
        self.assertEqual(summary["bohm_de_sitter_complex_shift"]["qhj_residual"], "0")
        self.assertEqual(summary["bohm_free_wdw_bounce_stream"]["Sa_num_at_alpha_0"], "0")

        # 200-dps check of Bohm cosmological-constant screening Q_WDW = -36 c^2 sin^2(3 gamma) e^{6 alpha}
        with mp.workdps(200):
            c = mp.mpf("0.79")
            g = mp.mpf("0.43")
            a0 = mp.mpf("0.29")
            p0 = mp.mpf("-0.61")
            R = lambda a, p: mp.exp(-2 * c * mp.sin(3 * g) * mp.exp(3 * a) * mp.sinh(3 * p))
            S = lambda a, p: 2 * c * mp.cos(3 * g) * mp.exp(3 * a) * mp.cosh(3 * p)
            Q = (mp.diff(lambda a: R(a, p0), a0, 2) - mp.diff(lambda p: R(a0, p), p0, 2)) / R(a0, p0)
            Q_exact = -36 * c**2 * mp.sin(3 * g)**2 * mp.exp(6 * a0)
            self.assertLess(abs(Q - Q_exact), mp.mpf("1e-195"))
            Sa = mp.diff(lambda a: S(a, p0), a0)
            Sp = mp.diff(lambda p: S(a0, p), p0)
            qhj = -(Sa**2 - Sp**2) + 36 * c**2 * mp.exp(6 * a0) + Q
            self.assertLess(abs(qhj), mp.mpf("1e-195"))

    def test_track3_bohm_hiley_clifford_and_lie_jordan_algebra(self):
        summary = json.loads((BASE / "track3_bohm_hiley_summary.json").read_text())
        cl = summary["clifford_4d_lorentz_enfolding_eml"]
        self.assertLess(cl["lorentz_boost_plus_rotation_eml_covariance_err"], 1e-12)
        self.assertLess(cl["exp_timelike_vector_closed_form_err"], 1e-13)
        self.assertEqual(summary["lie_jordan_deg3_identities"]["universal_assoc_count"], 6)
        self.assertEqual(summary["lie_jordan_deg3_identities"]["clifford_cl13_4vectors_count"], 8)
        self.assertEqual(summary["lie_jordan_deg3_identities"]["clifford_cl13_bivectors_count"], 8)
        self.assertEqual(summary["lie_jordan_deg4_2var_identities"]["universal_assoc_count"], 16)
        self.assertEqual(summary["lie_jordan_deg4_2var_identities"]["clifford_cl13_4vectors_count"], 19)
        self.assertEqual(summary["lie_jordan_deg4_2var_identities"]["clifford_cl13_bivectors_count"], 19)
        self.assertEqual(summary["hiley_commutator_anticommutator_bohm_theorem"]["commutator_residual"], "0")
        self.assertEqual(summary["hiley_commutator_anticommutator_bohm_theorem"]["anticommutator_residual"], "0")

    def test_track4_sm_higgs_threshold_polylogs_200dps(self):
        summary = json.loads((BASE / "track4_polylog_summary.json").read_text())
        w2 = summary["higgs_threshold_weight2_li2_identities"]
        self.assertGreaterEqual(len(w2), 8)
        for item in w2:
            self.assertTrue(item["symbol_cancellation_exact"])
            self.assertLess(mp.mpf(item["fresh_200dps_err"]), mp.mpf("1e-195"))

        # Fresh 200-dps check of BOTH weight-2 and weight-3 Higgs-threshold identities!
        with mp.workdps(200):
            x = mp.mpf("0.2718281828459045")
            tp = 4 * x / (1 + x)**2
            tm = -4 * x / (1 - x)**2
            b2 = ((1 - x) / (1 + x))**2
            L = mp.log((1 - x) / (1 + x))
            err_w2 = abs(mp.polylog(2, tp) + mp.polylog(2, tm) + 2 * L**2)
            err_w3 = abs(
                6 * mp.polylog(3, tp) + 6 * mp.polylog(3, b2) + 6 * mp.polylog(3, tm)
                - 8 * L**3 + 12 * mp.log(tp) * L**2 - 2 * mp.pi**2 * L - 6 * mp.zeta(3)
            )
            self.assertLess(err_w2, mp.mpf("1e-195"))
            self.assertLess(err_w3, mp.mpf("1e-195"))


if __name__ == "__main__":
    unittest.main()
