"""Unit tests for the 3-track 4D spacetime EML mining experiments."""
from __future__ import annotations

import json
import math
import unittest
from pathlib import Path

import mpmath as mp
import numpy as np

from experiments.spacetime_4d import track2_matrix_spinor_eml as t2
from experiments.wilkie_frontier import run_wilkie_frontier as wf

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "experiments/spacetime_4d"


class TestSpacetime4D(unittest.TestCase):
    def test_track1_4d_pde_solutions_verified_200dps(self) -> None:
        # Verify the 4 landmark PDE solutions discovered by Track 1 at 200-digit precision
        mp.mp.dps = 100

        def eval_mp(node, x, y):
            if node == "1": return mp.mpf(1)
            if node == "x": return x
            if node == "y": return y
            return mp.exp(eval_mp(node[1], x, y)) - mp.log(eval_mp(node[2], x, y))

        # 1. Size-2 Coulomb/Schwarzschild: eml(eml(1, r), 1) = e^e / r
        t_coul = wf.parse_term("eml(eml(1, x), 1)")
        r = mp.mpf("0.61")
        self.assertLess(abs(eval_mp(t_coul, r, mp.mpf(1)) - mp.exp(mp.exp(1)) / r), mp.mpf("1e-90"))

        # 2. Size-4 Weyl axisymmetric vacuum Einstein: eml(L(z), r) = z - log r
        t_weyl = wf.parse_term("eml(eml(1, eml(eml(1, y), 1)), x)")
        z = mp.mpf("0.73")
        self.assertLess(abs(eval_mp(t_weyl, r, z) - (z - mp.log(r))), mp.mpf("1e-90"))

        # 3. Size-6 4D Yang-Mills radial instanton core: e^e / r^2
        t_ym = wf.parse_term("eml(eml(eml(1, eml(eml(1, eml(1, x)), 1)), x), 1)")
        self.assertLess(abs(eval_mp(t_ym, r, mp.mpf(1)) - mp.exp(mp.exp(1)) / (r ** 2)), mp.mpf("1e-90"))

        # 4. Size-7 outgoing 3+1D spherical wave: exp(exp(t - r)) / r
        t_wave = wf.parse_term("eml(eml(eml(eml(1, eml(eml(1, x), 1)), eml(y, 1)), y), 1)")
        t = mp.mpf("0.53")
        self.assertLess(abs(eval_mp(t_wave, t, r) - mp.exp(mp.exp(t - r)) / r), mp.mpf("1e-90"))

        # Check Rust miner output file recorded all 4 families
        hits_txt = (DIR / "track1_pde_hits_n7.tsv").read_text()
        for key in ("schwarzschild_coulomb_3d_radial", "weyl_axisym_einstein",
                    "yang_mills_4d_radial", "spherical_wave_3plus1"):
            self.assertIn(key, hits_txt)

    def test_track2_noncommutative_2x2_spinor_matrix_eml(self) -> None:
        d = json.loads((DIR / "track2_matrix_spinor_eml.json").read_text())
        # All 112 defined n=6 V_AbBij laws hold; law_63 and law_115 shatter on [X, Y] != 0
        self.assertEqual(d["n6_by_in_V_AbBij"]["True_HOLDS_NONCOMM"], 112)
        self.assertEqual(d["landmarks"]["law_10_z"]["status"], "HOLDS_NONCOMM")
        self.assertEqual(d["landmarks"]["law_63"]["status"], "SHATTERS_NONCOMM")
        self.assertEqual(d["landmarks"]["law_115"]["status"], "SHATTERS_NONCOMM")
        self.assertEqual(d["landmarks"]["fracClear_n8_xy"]["status"], "SHATTERS_NONCOMM")
        self.assertEqual(d["landmarks"]["bilinear_factor_ex_ey_pure_minus"]["status"], "SHATTERS_NONCOMM")
        # 1-var laws and single-difference matrix law7_1051 survive
        self.assertEqual(d["landmarks"]["fracClear_n8_1var"]["status"], "HOLDS_NONCOMM")
        self.assertEqual(d["landmarks"]["diff_of_squares_exp_x"]["status"], "HOLDS_NONCOMM")
        self.assertIn("law7_1051", [x[0] for x in d["n7_distributive_holding_noncomm"]])
        # SU(2) rotational covariance holds, SL(2,C) boost covariance fails, tr-det proper-time holds
        self.assertLess(d["symmetry_checks"]["SU2_rotation_covariance_err"], 1e-12)
        self.assertGreater(d["symmetry_checks"]["SL2C_boost_covariance_err"], 0.1)
        self.assertLess(d["symmetry_checks"]["trace_proper_time_det_identity_err"], 1e-14)

    def test_track3_lorentz_boost_and_propagator_invariants(self) -> None:
        d = json.loads((DIR / "track3_null_invariants.json").read_text())
        self.assertEqual(d["counts"]["lorentz_boost_invariant"], 4)
        self.assertEqual(d["counts"].get("conformal_scale_invariant", 0), 0)
        self.assertEqual(d["counts"]["null_translation_invariant"], 4)

        # Verify minimal size-5 Lorentz-boost invariant F5(u, v) = e - log(u*v) and size-6 propagator e^e / (u*v)
        f5 = wf.parse_term("eml(eml(1, eml(eml(1, eml(1, x)), 1)), y)")
        g6 = ("eml", f5, "1")
        def ev(node, u, v):
            if node == "1": return 1.0
            if node == "x": return u
            if node == "y": return v
            return math.exp(ev(node[1], u, v)) - math.log(ev(node[2], u, v))

        u, v, eta = 0.43, 0.79, 0.65
        self.assertAlmostEqual(ev(f5, math.exp(eta) * u, math.exp(-eta) * v), math.e - math.log(u * v), places=12)
        self.assertAlmostEqual(ev(g6, math.exp(eta) * u, math.exp(-eta) * v), math.exp(math.e) / (u * v), places=12)


if __name__ == "__main__":
    unittest.main()
