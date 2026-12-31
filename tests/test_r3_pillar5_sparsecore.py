"""Unit tests for R3 Pillar 5 (TPU-Style SparseCore MoE Top-8 Router & Bin-Packer)."""
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "docs" / "research" / "R3_PILLAR5_SPARSECORE_MOE.json"


class TestR3Pillar5SparseCore(unittest.TestCase):
    def test_nangate45_pillar5_sparsecore_report_and_vs_fp8(self):
        data = json.loads(REPORT.read_text())
        self.assertEqual(data["primary_baseline"], "fp8_e4m3")
        self.assertTrue(data["zero_mul_asserted"])
        self.assertIn("checked=256 MoE top-8 descriptors + 16-chip histogram + skew-guard (0 differing bits", data["sim_result"])
        sc = data["r3_sparsecore_nangate45"]
        self.assertLess(sc["yosys_nangate45"]["area_mm2"], 0.01)
        self.assertLess(sc["area_pct_of_128x128_mxu"], 0.05)
        self.assertGreater(sc["opensta_10ns"]["fmax_mhz"], 850.0)
        rows = data["deepseek_v3_671b_ep16_b32_vs_fp8_e4m3"]
        self.assertEqual(len(rows), 4)
        for row in rows:
            self.assertGreater(row["speedup_vs_fp8_e4m3_x"], 2.0)


if __name__ == "__main__":
    unittest.main()
