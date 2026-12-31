"""Unit tests for R3 Pillar 4 (Direct-Connect 2D/3D Torus ICI Router with Bit-Exact AllReduce)."""
import json
import unittest
from pathlib import Path
import numpy as np
from hardware.r3_tpu_mxu.gen_vectors import prod_log8, matmul_exact


ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "docs" / "research" / "R3_PILLAR4_TORUS_ICI.json"


class TestR3Pillar4TorusICI(unittest.TestCase):
    def test_sharded_log8_associativity_across_tp_counts(self):
        rng = np.random.default_rng(42)
        A = rng.integers(0, 32, size=(2, 64), dtype=np.uint16)
        W = rng.integers(0, 32, size=(64, 16), dtype=np.uint16)
        Y_tp1 = matmul_exact(A, W, prod_log8)
        for P in (2, 4, 8, 16):
            step = 64 // P
            # Sum in arbitrary permuted ring order — exact integer associativity guarantees 0 differing bits!
            order = rng.permutation(P)
            acc = np.zeros_like(Y_tp1)
            for p in order:
                acc += matmul_exact(A[:, p * step:(p + 1) * step], W[p * step:(p + 1) * step, :], prod_log8)
            np.testing.assert_array_equal(Y_tp1, acc)

    def test_nangate45_pillar4_report_and_collective_speedup(self):
        data = json.loads(REPORT.read_text())
        self.assertTrue(data["zero_mul_asserted"])
        self.assertIn("AllReduce(8/8) + PeakMax(8/8) + FaultBypass(7/8) verified (0 differing bits", data["sim_result"])
        rtr = data["r3_ici_router_512b_nangate45"]
        self.assertGreater(rtr["opensta_10ns"]["fmax_mhz"], 700.0)
        self.assertLess(rtr["yosys_nangate45"]["area_mm2"], 0.02)
        coll = data["multichip_collective_model"]
        self.assertGreater(coll["collective_latency_speedup_2d_ici_board_x"], 18.0)
        self.assertGreater(coll["collective_latency_speedup_2d_ici_ucie_x"], 50.0)


if __name__ == "__main__":
    unittest.main()
