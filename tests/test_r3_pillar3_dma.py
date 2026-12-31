"""Unit tests for R3 Pillar 3 (VMEM + Async DMA Zero-Multiplier MX-Log4 -> Log8 Unpacker)."""
import json
import unittest
from pathlib import Path
from hardware.r3_tpu_dma.gen_vectors import decode_mxlog4


ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "docs" / "research" / "R3_PILLAR3_VMEM_DMA.json"


class TestR3Pillar3VmemDma(unittest.TestCase):
    def test_mxlog4_exact_decode_edge_cases(self):
        # Zero nibbles (0x0 and 0x8) always decode to exact 0x00
        self.assertEqual(decode_mxlog4(0x0, 10, 2), 0)
        self.assertEqual(decode_mxlog4(0x8, 10, 2), 0)
        # code3 = 1 => offset = 0 => exact group_bias with sign
        self.assertEqual(decode_mxlog4(0x1, 12, 3), 12)
        self.assertEqual(decode_mxlog4(0x9, 12, 3), 0x80 | 12)
        # code3 = 7 => offset = 6; step_sel = 2 (x4) => +24
        self.assertEqual(decode_mxlog4(0x7, 10, 2), 34)
        # Saturation at 127
        self.assertEqual(decode_mxlog4(0x7, 120, 3), 127)

    def test_nangate45_pillar3_report_and_savings(self):
        data = json.loads(REPORT.read_text())
        self.assertTrue(data["zero_mul_asserted"])
        self.assertIn("MX4=128B + RAW8=256B = 384B, 0 differing bits", data["sim_result"])
        dma = data["r3_dma_unpack16_nangate45"]
        self.assertLess(dma["area_pct_of_mxu"], 1.5)
        self.assertGreater(dma["opensta_10ns"]["fmax_mhz"], 1500.0)
        # 1-byte Log8 beats real OCP FP8 E4M3 on BOTH Gaussian and heavy-tailed LLM-like SQNR!
        sq = data["quantization_sqnr_benchmark"]
        self.assertGreater(sq["gaussian"]["log8_vs_fp8_sqnr_delta_db"], 0.0)
        self.assertGreater(sq["heavy_tail_t4_llm_like"]["log8_vs_fp8_sqnr_delta_db"], 0.5)
        self.assertGreater(sq["gaussian"]["mx_log4_vs_mxfp4_sqnr_delta_db"], 0.5)
        # Beats FP8 E4M3 across ALL batch sizes B = 1..32 AND 70B TP8!
        self.assertEqual(data["system_energy_projection"]["primary_baseline"], "fp8_e4m3")
        for row in data["system_energy_projection"]["deepseek_1_5b_hbm2"]:
            self.assertGreater(row["r3_vs_fp8_saving_pct"], 15.0)
        self.assertGreater(data["system_energy_projection"]["llama3_70b_tp8_b4_t2048"]["r3_vs_fp8_saving_pct"], 30.0)


if __name__ == "__main__":
    unittest.main()
