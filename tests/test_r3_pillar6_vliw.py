"""Unit tests for R3 Pillar 6: Unified 5-Pillar Zero-Multiplier R3 Chip & Deterministic VLIW Compiler."""
import json
from pathlib import Path
import tempfile
import unittest

from hardware.r3_tpu_vliw.vliw_compiler import (
    TileOp,
    VLIWHazardError,
    compile_to_dir,
    default_transformer_moe_program,
    verify_and_plan_schedule,
)


class TestR3Pillar6VLIW(unittest.TestCase):
    def test_static_hazard_checker_rejects_bank_overwrite(self):
        """3+ tiles with B < 3*N - 2 (46 for N=16) MUST fail static bank-hazard check."""
        tiles = default_transformer_moe_program()
        with self.assertRaises(VLIWHazardError):
            verify_and_plan_schedule(tiles, n=16, b=16, sc_experts=256)
        with self.assertRaises(VLIWHazardError):
            verify_and_plan_schedule(tiles, n=16, b=45, sc_experts=256)

    def test_static_hazard_checker_accepts_zero_bubble_ping_pong(self):
        """B=48 (>= 3*16-2=46) compiles 6 tiles + 256-expert SparseCore with 0 bubbles & 0 hazards."""
        tiles = default_transformer_moe_program()
        sched = verify_and_plan_schedule(tiles, n=16, b=48, sc_experts=256)
        s = sched.static_stats
        self.assertTrue(s["zero_bubbles_verified"])
        self.assertEqual(s["mxu_west_utilization_pct"], 100.0)
        self.assertTrue(s["sparsecore_100pct_hidden"])
        self.assertEqual(s["expected_dma_bytes"], 1152)
        self.assertEqual(s["total_cycles"], 344)
        self.assertGreaterEqual(s["multi_issue_pct"], 85.0)

    def test_compiler_emits_deterministic_microcode_and_tiebreak(self):
        with tempfile.TemporaryDirectory() as td:
            meta = compile_to_dir(Path(td), seed=202612316)
            self.assertEqual(meta["total_dense_q16_outputs"], 4608)
            self.assertEqual(meta["total_dense_log8_outputs"], 4608)
            # Injected scores: expert 103 highest (29000), tie between 7 & 19 (28500) -> 7 before 19
            self.assertEqual(meta["sc_top8_experts"][:3], [103, 7, 19])
            for fname in (
                "vliw_ctrl.hex",
                "vliw_hbm.hex",
                "vliw_mxu_a.hex",
                "vliw_ici_link.hex",
                "vliw_vpu_op.hex",
                "vliw_vpu_s.hex",
                "vliw_vpu_aux.hex",
                "golden_q16.hex",
                "golden_log8.hex",
                "golden_sc.hex",
            ):
                self.assertTrue((Path(td) / fname).exists(), f"Missing emitted file {fname}")

    def test_pillar6_unified_nangate45_scorecard_vs_fp8_e4m3(self):
        p = Path("docs/research/R3_PILLAR6_UNIFIED_CHIP.json")
        self.assertTrue(p.exists(), "Pillar 6 unified scorecard JSON must exist")
        d = json.loads(p.read_text())
        self.assertEqual(d["primary_baseline"], "fp8_e4m3")
        self.assertTrue(d["zero_mul_asserted_entire_chip"])
        self.assertIn("PASS PILLAR6 UNIFIED R3 CHIP", d["sim_result"])
        self.assertIn("0 differing bits", d["sim_result"])
        self.assertIn("DMA=1152B", d["sim_result"])

        # Unified 16x16 die timing & area checks
        chip = d["unified_r3_chip_top_16x16_nangate45"]
        self.assertGreater(chip["opensta_10ns"]["slack_10ns_ns"], 6.0)
        self.assertGreater(chip["opensta_10ns"]["fmax_mhz"], 300.0)
        self.assertGreater(chip["vs_equivalent_fp8_e4m3_16x16_tile"]["area_saving_pct"], 8.0)
        self.assertGreater(chip["vs_equivalent_fp8_e4m3_16x16_tile"]["power_saving_pct"], 15.0)

        # Scaled 128x128 TPU-class core logic checks vs OCP FP8 E4M3
        s128 = d["scaled_tpu_class_128x128_core_nangate45_projection"]
        self.assertGreater(s128["logic_area_saving_vs_fp8_pct"], 14.0)
        self.assertGreater(s128["logic_power_saving_vs_fp8_pct"], 20.0)
        self.assertLess(s128["uncore_area_share_pct"]["dma_ici_sc_glue_combined_pct"], 2.0)

        # Verify exact match between static compiler active cycle counts and RTL hardware counters
        st = d["vliw_compiler_program"]["schedule"]
        self.assertIn(f"mxu={st['cyc_mxu_active']}", d["sim_result"])
        self.assertIn(f"vpu={st['cyc_vpu_active']}", d["sim_result"])
        self.assertIn(f"ici={st['cyc_ici_active']}", d["sim_result"])
        self.assertIn(f"sc={st['cyc_sc_active']}", d["sim_result"])
        self.assertIn(f"multi>=3={st['cyc_multi_issue_ge3_slots']}", d["sim_result"])


if __name__ == "__main__":
    unittest.main()
