"""Unit tests for R3 Pillar 1 (TPU-Style 16x16 Zero-Multiplier Log8 Systolic MXU)."""
import json
import unittest
from pathlib import Path
import numpy as np
from hardware.r3_tpu_mxu.gen_vectors import prod_log8, prod_int8, prod_bf16, prod_fp8_e4m3, matmul_exact


ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "docs" / "research" / "R3_PILLAR1_SYSTOLIC_MXU.json"


class TestR3Pillar1SystolicMXU(unittest.TestCase):
    def test_exact_log8_fp8_int8_bf16_products_and_matmul(self):
        # Zero-code handling for Log8 (0x00 and 0x80)
        self.assertEqual(prod_log8(0, 1), 0)
        self.assertEqual(prod_log8(0x80, 5), 0)
        # Unit magnitude: code 1 * code 1 -> k=0 -> coeff[0] = 16384 (1.0 in Q14)
        self.assertEqual(prod_log8(1, 1), 16384)
        self.assertEqual(prod_log8(0x81, 1), -16384)
        self.assertEqual(prod_log8(0x81, 0x81), 16384)
        # Exact matmul associativity check
        rng = np.random.default_rng(7)
        A = rng.integers(0, 32, size=(4, 16), dtype=np.uint16)
        W = rng.integers(0, 32, size=(16, 4), dtype=np.uint16)
        Y_full = matmul_exact(A, W, prod_log8)
        Y_split = matmul_exact(A[:, :8], W[:8, :], prod_log8) + matmul_exact(A[:, 8:], W[8:, :], prod_log8)
        np.testing.assert_array_equal(Y_full, Y_split)
        # Real OCP FP8 E4M3 checks: 1.0 = (e=7, m=0) = 0x38 => 1.0 * 1.0 in Q14 = 16384
        self.assertEqual(prod_fp8_e4m3(0x38, 0x38), 16384)
        self.assertEqual(prod_fp8_e4m3(0xB8, 0x38), -16384)
        self.assertEqual(prod_fp8_e4m3(0x00, 0x38), 0)
        # Secondary sanity check INT8 & BF16
        self.assertEqual(prod_int8(255, 3), -3)
        self.assertEqual(prod_bf16(0x3F80, 0x3F80), 16384)

    def test_nangate45_pillar1_report_and_zero_bubble_verification(self):
        data = json.loads(REPORT.read_text())
        self.assertEqual(data["primary_baseline"], "fp8_e4m3")
        self.assertEqual(data["pe_count"], 256)
        for fmt in ("log8", "fp8_e4m3", "int8", "bf16"):
            entry = data["formats"][fmt]
            self.assertIn("checked=512 zero-bubble outputs (0 differing bits)", entry["sim_result"])
            self.assertEqual(entry["systolic_data_wire_fanout"], 1)
            self.assertGreater(entry["opensta_10ns"]["slack_10ns_ns"], 7.5)
        self.assertTrue(data["formats"]["log8"]["zero_mul_asserted"])
        cmp = data["mxu_format_comparison"]
        # Log8 MXU beats real OCP FP8 E4M3 on area (>15%), power (>20%), AND Fmax (>20%)!
        self.assertGreater(cmp["log8_vs_fp8_area_saving_pct"], 15.0)
        self.assertGreater(cmp["log8_vs_fp8_power_saving_pct"], 20.0)
        self.assertGreater(cmp["log8_fmax_mhz"], cmp["fp8_fmax_mhz"] * 1.2)
        self.assertLess(data["formats"]["log8"]["area_ratio_vs_r2_tile"], 0.95)


if __name__ == "__main__":
    unittest.main()
