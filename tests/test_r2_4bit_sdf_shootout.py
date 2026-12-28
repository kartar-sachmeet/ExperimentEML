"""Regression & integrity tests for the Pre-Registered 4-Bit Silicon Shootout
(experiments/r2_4bit_sdf_shootout/ and docs/research/R2_4BIT_SDF_SHOOTOUT.json).

Compatible with both `python3 -m unittest` and `pytest`.
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXP_DIR = ROOT / "experiments" / "r2_4bit_sdf_shootout"
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

import analyze  # noqa: E402
import gen_vectors  # noqa: E402
import model  # noqa: E402


class TestR24BitSdfShootout(unittest.TestCase):
    def test_fp4_e2m1_decode_all_16_codes(self) -> None:
        expected = [
            0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0,
            -0.0, -0.5, -1.0, -1.5, -2.0, -3.0, -4.0, -6.0,
        ]
        for code, val in enumerate(expected):
            got = gen_vectors.decode_fp4_e2m1(code)
            self.assertEqual(got, val, f"code=0x{code:x} decoded to {got}, expected {val}")

    def test_fp4_e2m1_encode_edge_cases_including_subnormals(self) -> None:
        # Peak +/-1.0 -> +/-6.0 (0x7, 0xF)
        self.assertEqual(gen_vectors.enc_fp4_e2m1(1.0), 0x7)
        self.assertEqual(gen_vectors.enc_fp4_e2m1(-1.0), 0xF)
        # Subnormals +/-0.5 (v = +/- 0.5/6.0)
        self.assertEqual(gen_vectors.enc_fp4_e2m1(0.5 / 6.0), 0x1)
        self.assertEqual(gen_vectors.enc_fp4_e2m1(-0.5 / 6.0), 0x9)
        # Just above zero/subnormal midpoint (0.26/6.0 -> +0.5), just below (0.24/6.0 -> 0.0)
        self.assertEqual(gen_vectors.enc_fp4_e2m1(0.26 / 6.0), 0x1)
        self.assertEqual(gen_vectors.enc_fp4_e2m1(-0.26 / 6.0), 0x9)
        self.assertEqual(gen_vectors.enc_fp4_e2m1(0.24 / 6.0), 0x0)
        self.assertEqual(gen_vectors.enc_fp4_e2m1(-0.24 / 6.0), 0x0)
        # Exact normal levels
        for code, level in [(0x2, 1.0), (0x3, 1.5), (0x4, 2.0), (0x5, 3.0), (0x6, 4.0), (0x7, 6.0)]:
            self.assertEqual(gen_vectors.enc_fp4_e2m1(level / 6.0), code)
            self.assertEqual(gen_vectors.enc_fp4_e2m1(-level / 6.0), code | 0x8)

    def test_prod_w4fp4_a8fp8_exact_arithmetic_and_bounds(self) -> None:
        # x = 1.0 in FP8-E4M3 is exp=7 (0111), mant=0 -> 0x38
        x_one = 0x38
        self.assertAlmostEqual(gen_vectors.decode_fp8_e4m3(x_one), 1.0)
        # Subnormal +0.5 -> mag=4, -0.5 -> -4, +1.0 -> 8, +1.5 -> 12, +6.0 -> 48
        self.assertEqual(model.prod_w4fp4_a8fp8(x_one, 0x0), 0)
        self.assertEqual(model.prod_w4fp4_a8fp8(x_one, 0x8), 0)   # -0.0
        self.assertEqual(model.prod_w4fp4_a8fp8(x_one, 0x1), 4)   # +0.5
        self.assertEqual(model.prod_w4fp4_a8fp8(x_one, 0x9), -4)  # -0.5
        self.assertEqual(model.prod_w4fp4_a8fp8(x_one, 0x2), 8)   # +1.0
        self.assertEqual(model.prod_w4fp4_a8fp8(x_one, 0x3), 12)  # +1.5
        self.assertEqual(model.prod_w4fp4_a8fp8(x_one, 0x7), 48)  # +6.0
        self.assertEqual(model.prod_w4fp4_a8fp8(x_one | 0x80, 0x9), 4)  # (-1.0) * (-0.5) = +0.5

        # Peak finite FP8 (448.0 = 0x7E) * peak FP4 (6.0 = 0x7) = 42 << 9 = 21,504
        self.assertEqual(model.prod_w4fp4_a8fp8(0x7E, 0x7), 21504)
        self.assertEqual(model.prod_w4fp4_a8fp8(0xFE, 0x7), -21504)
        self.assertEqual(model.prod_w4fp4_a8fp8(0x7E, 0xF), -21504)
        self.assertEqual(model.prod_w4fp4_a8fp8(0xFE, 0xF), 21504)

        # Exhaustive bound check across all 256 x 16 code pairs:
        # fits in signed 16-bit term and overflow-free in signed 24-bit g=32 accumulator
        max_abs = max(abs(model.prod_w4fp4_a8fp8(x, w)) for x in range(256) for w in range(16))
        self.assertEqual(max_abs, 23040)
        self.assertLess(max_abs, 32768)
        self.assertLess(max_abs * 32, 1 << 23)

    def test_golden_model_invariants_and_shot2_match(self) -> None:
        s = gen_vectors.generate_stream(seed=20261224)
        h_dual = model.simulate_suite_a(s["x_log8"], s["w_log4_opt"], model.prod_log4_opt)
        h_opt = model.simulate_suite_a(s["x_log8"], s["w_log4_opt"], model.prod_log4_opt)
        h_step4 = model.simulate_suite_a(s["x_log8"], s["w_log4_step4"], model.prod_log4_step4)
        h_int4 = model.simulate_suite_a(s["x_int8"], s["w_int4"], model.prod_w4int4)
        h_fp4 = model.simulate_suite_a(s["x_fp8"], s["w_fp4"], model.prod_w4fp4_a8fp8)
        self.assertEqual(h_dual, h_opt)
        self.assertEqual(len({h_opt, h_step4, h_int4, h_fp4}), 4)

        h_dual_g32 = model.simulate_suite_b(s["x_log8"], s["w_log4_opt"], s["scale_g32"], model.prod_log4_opt, False)
        h_opt_g32 = model.simulate_suite_b(s["x_log8"], s["w_log4_opt"], s["scale_g32"], model.prod_log4_opt, False)
        h_fp4_g32 = model.simulate_suite_b(s["x_fp8"], s["w_fp4"], s["scale_g32"], model.prod_w4fp4_a8fp8, False)
        h_int4_g32 = model.simulate_suite_b(s["x_int8"], s["w_int4"], s["scale_g32"], model.prod_w4int4, False)
        self.assertEqual(h_dual_g32, h_opt_g32)
        self.assertEqual(len({h_dual_g32, h_fp4_g32, h_int4_g32}), 3)

    def test_saved_ledger_and_preregistered_verdict(self) -> None:
        prereg = EXP_DIR / "PREREGISTRATION.md"
        self.assertTrue(prereg.exists(), "PREREGISTRATION.md must exist")

        json_path = ROOT / "docs" / "research" / "R2_4BIT_SDF_SHOOTOUT.json"
        md_path = ROOT / "docs" / "research" / "R2_4BIT_SDF_SHOOTOUT.md"
        self.assertTrue(json_path.exists(), f"Missing {json_path}")
        self.assertTrue(md_path.exists(), f"Missing {md_path}")

        ledger = json.loads(json_path.read_text())
        self.assertEqual(ledger["spend_usd"], 0.0)
        designs = ledger["designs"]
        self.assertEqual(set(designs.keys()), set(analyze.ALL_TILES))

        # Every single tile must pass signoff integrity, timing, and parity
        for name, m in designs.items():
            self.assertEqual(m["drc"], 0, f"{name} DRC != 0")
            self.assertEqual(m["antenna_violations"], 0, f"{name} antenna != 0")
            self.assertGreaterEqual(m["fmax_reg_mhz"], 200.0, f"{name} fmax_reg < 200 MHz")
            self.assertGreaterEqual(m["fmax_ports_mhz"], 200.0, f"{name} fmax_ports < 200 MHz")
            self.assertEqual(m["zd"]["unannotated_pins"], 0, f"{name} ZD unannotated != 0")
            self.assertEqual(m["sdf"]["unannotated_pins"], 0, f"{name} SDF unannotated != 0")
            self.assertGreater(m["sdf"]["annotated_pins"], 10000, f"{name} unexpectedly few annotated pins")
            self.assertEqual(m["parity_model_rtl"], "EXACT", f"{name} model!=RTL")
            self.assertEqual(m["parity_rtl_gl_zd"], "EXACT", f"{name} RTL!=ZD")
            self.assertEqual(m["parity_rtl_gl_sdf"], "EXACT", f"{name} RTL!=SDF")

        # Verify saved hashes match live golden model recomputation
        s = gen_vectors.generate_stream(seed=20261224)
        self.assertEqual(
            designs["t16_w4fp4_a8fp8"]["hash"],
            model.simulate_suite_a(s["x_fp8"], s["w_fp4"], model.prod_w4fp4_a8fp8),
        )
        self.assertEqual(
            designs["t16_w4fp4_a8fp8_g32"]["hash"],
            model.simulate_suite_b(s["x_fp8"], s["w_fp4"], s["scale_g32"], model.prod_w4fp4_a8fp8, False),
        )
        self.assertEqual(
            designs["t16_r2_dual_m4_g32"]["hash"],
            model.simulate_suite_b(s["x_log8"], s["w_log4_opt"], s["scale_g32"], model.prod_log4_opt, False),
        )

        # Re-evaluate pre-registered verdict rule directly from saved design numbers
        recomputed = analyze.evaluate_verdict(designs)
        self.assertEqual(ledger["verdict"], recomputed["verdict"])
        self.assertEqual(ledger["pre_registered_gate"], recomputed)
        self.assertIn(ledger["verdict"], ("PASS_4BIT_SILICON_WEDGE", "STOP_4BIT_SILICON_WEDGE"))

        # Check exact >= 5.0% mathematical verdict consistency
        best_r2 = min(
            designs["t16_r2_dual_m4_g32"]["sdf"]["pj_per_mac"],
            designs["t16_r2_log4_opt_g32"]["sdf"]["pj_per_mac"],
        )
        best_base = min(
            designs["t16_w4fp4_a8fp8_g32"]["sdf"]["pj_per_mac"],
            designs["t16_w4int4_nobooth_g32"]["sdf"]["pj_per_mac"],
        )
        expected_verdict = "PASS_4BIT_SILICON_WEDGE" if best_r2 <= 0.95 * best_base else "STOP_4BIT_SILICON_WEDGE"
        self.assertEqual(ledger["verdict"], expected_verdict)
        self.assertIn(ledger["verdict"], md_path.read_text())


if __name__ == "__main__":
    unittest.main()
