"""Unit tests for R3 Pillar 2 (Fused 16x16 Log8 MXU + 16-lane Zero-Multiplier VPU Epilogue)."""
import json
import unittest
from pathlib import Path
from hardware.r3_tpu_vpu.gen_vectors import load_exp_rom, vpu_lane_exact


ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "docs" / "research" / "R3_PILLAR2_FUSED_VPU.json"


class TestR3Pillar2FusedVPU(unittest.TestCase):
    def test_vpu_lane_exact_ops_and_log8_roundtrip(self):
        rom = load_exp_rom(ROOT / "hardware" / "r2_tile" / "exp.hex")
        # 1.0 in Q14 is 16384; scale_q9 = 0 => exp2(0) = 1.0 => scaled_q16 = 65536 (1.0 in Q16)
        q16, log8, ovf = vpu_lane_exact(16384, 0, 0, 0, rom)
        self.assertEqual(ovf, 0)
        self.assertAlmostEqual(q16, 65536, delta=4)
        # 1.0 in Q16 has msb=16, frac3=0 => raw_code = 129 - 128 = 1 (exact unit Log8 code!)
        self.assertEqual(log8, 1)
        # Negative value -> sign bit 0x80 set
        q16_n, log8_n, ovf_n = vpu_lane_exact(-16384, 0, 0, 0, rom)
        self.assertEqual(ovf_n, 0)
        self.assertEqual(log8_n, 0x81)
        # CENTER8 subtraction: 65536 - 65536 = 0 => log8 == 0
        q16_c, log8_c, ovf_c = vpu_lane_exact(16384, 0, q16, 1, rom)
        self.assertEqual((q16_c, log8_c, ovf_c), (0, 0, 0))
        # RELU_ADD clamps negative sum to 0
        q16_r, log8_r, _ = vpu_lane_exact(-16384, 0, 0, 3, rom)
        self.assertEqual((q16_r, log8_r), (0, 0))

    def test_nangate45_pillar2_fused_report(self):
        data = json.loads(REPORT.read_text())
        self.assertTrue(data["zero_mul_asserted_entire_core"])
        self.assertIn("checked=512 fused MXU+VPU Q16+Log8 outputs (0 differing bits)", data["sim_result"])
        core = data["r3_mxu_vpu_core_256pe_16lane"]
        self.assertGreater(core["opensta_10ns"]["fmax_mhz"], 320.0)
        self.assertGreater(core["opensta_10ns"]["slack_10ns_ns"], 6.8)
        self.assertEqual(data["comparison_vs_r2_v2"]["drain_bandwidth_gain_x"], 8.0)
        self.assertEqual(data["comparison_vs_r2_v2"]["scalar_serialization_stalls"], 0)


if __name__ == "__main__":
    unittest.main()
