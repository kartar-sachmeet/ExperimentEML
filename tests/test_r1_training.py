import json
import unittest
from statistics import median

import numpy as np

from hardware.r1_training import bench


class ProjectionTraining(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lib = bench.build()

    def setUp(self):
        rng = np.random.default_rng(16)
        self.x, self.w, self.b, self.target = [
            rng.standard_normal(shape, dtype=np.float32)
            for shape in [(3, 19), (5, 19), (5,), (3, 5)]
        ]
        self.x[0] = 0
        self.w[:, 1] = 0

    def test_updates_and_gradients(self):
        for mode in bench.MODES:
            with self.subTest(mode=mode):
                w = self.w.copy()
                ref_w = self.w
                for _ in range(3):
                    ref = bench.reference(self.x, ref_w, self.b, self.target)
                    values, times = bench.step(
                        self.lib, mode, self.x, w, self.b, self.target
                    )
                    for actual, expected in zip((*values, w), ref, strict=True):
                        np.testing.assert_allclose(
                            actual, expected, atol=5e-6, rtol=5e-6
                        )
                    self.assertEqual(times["backward"], times["dx"] + times["dw"])
                    ref_w = ref[-1]
                self.assertFalse(np.array_equal(w, self.w))

    def test_all_three_contractions_use_logs(self):
        # Double each encoded operand, leaving raw magnitudes untouched.
        # A dense fallback would miss the factor of four in that contraction.
        lib = self.lib

        class Shifted:
            contract = lib.contract

            @staticmethod
            def encode(size, a, out):
                lib.encode(size, a, out)
                out += 1

        x, w = self.x, self.w
        y = 4 * (x @ w.T) + self.b
        g = (y - self.target) / len(x)
        result, _ = bench.step(Shifted(), "eml", x, w.copy(), self.b, self.target)
        for actual, expected in zip(
            result[:3], (y, 4 * (g @ w), 4 * (g.T @ x)), strict=True
        ):
            np.testing.assert_allclose(actual, expected, atol=2e-5, rtol=2e-5)

    def test_numerical_guard(self):
        for bad in [np.nan, np.inf, 2.0]:
            with self.assertRaises(ArithmeticError):
                bench.check([bad] * 5, [1.0] * 5)

    def test_saved_run(self):
        path = bench.HERE.parents[1] / "docs/research/r1_training.json"
        report = json.loads(path.read_text())
        for name, rows in zip("qkv", [1536, 256, 256], strict=True):
            p = report["projections"][f"model.layers.0.self_attn.{name}_proj"]
            self.assertEqual(p["weight_shape"], [rows, 1536])
            for mode in bench.MODES:
                run = p["runs"][mode]
                self.assertLess(run["loss"][-1], run["loss"][0])
                self.assertEqual(len(run["samples_ms"]), report["steps"])
                for key, value in run["median_ms"].items():
                    self.assertEqual(value, median(s[key] for s in run["samples_ms"]))
                for key in ("y", "dx", "dw", "loss", "w_after"):
                    self.assertLessEqual(
                        run["worst_vs_fp64"][key]["relative_l2"], bench.TOL
                    )
