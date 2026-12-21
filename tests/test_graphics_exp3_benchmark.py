"""Contract tests for the tiled rendering benchmark without a native library."""
import unittest
from unittest.mock import patch

import numpy as np

from experiments import benchmark_exp3_rtx_tiled as bench


class GraphicsBenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.scene = np.zeros((32, 8))
        self.calls = []

    def render(self, scene, *, width, height, top_k, precision_mode):
        self.assertIs(scene, self.scene)
        self.assertEqual((width, height), (2, 2))
        self.calls.append((precision_mode, top_k))
        offset = ("cpu_fp64", "fp32_sfu", "gpu_fp64", "gpu_fp32_sfu").index(precision_mode)
        rgba = np.full((height, width, 4), float(offset))
        rgba[..., 3] += top_k == 5
        return rgba, {"elapsed_ms": len(self.calls)}

    def test_balanced_cpu_only_excludes_warmups(self):
        # Warmup, AB, BA. Paired ratios are 2 and 4 for CPU fp64.
        durations = [100] * 4 + [1, 2, 3, 4, 4, 3, 8, 2]
        ticks = [t for ms in durations for t in (0, ms * 1_000_000)]
        with patch.object(bench, "perf_counter_ns", side_effect=ticks):
            report = bench.benchmark(self.scene, self.render, {"active_backend": "cpu_soa"},
                                     size=2, repeats=2)
        order = [(mode, k) for mode in ("cpu_fp64", "fp32_sfu") for k in (5, 32)]
        self.assertEqual(self.calls, order + order + order[::-1])
        cpu = report["modes"]["cpu_fp64"]
        self.assertEqual(cpu["top5"]["wall"]["samples_ms"], [1, 2])
        self.assertEqual(cpu["top5"]["renderer"]["samples_ms"], [5, 12])
        self.assertEqual(cpu["paired_wall_speedup_all_over_top5"], 3)
        self.assertEqual(cpu["top5_vs_all"]["rgba_mae"], 0.25)
        self.assertEqual(cpu["top5_vs_all"]["rgb_rmse"], 0)

    def test_precision_references_use_matching_k(self):
        report = bench.benchmark(self.scene, self.render, {"active_backend": "vulkan"},
                                 size=2, repeats=2)
        self.assertEqual(self.calls[8:16], self.calls[16:][::-1])
        for label in ("top5", "all"):
            gpu = report["modes"]["gpu_fp32_sfu"][label]
            self.assertEqual(gpu["vs_cpu_fp64"]["rgba_max_abs"], 3)
            self.assertEqual(gpu["vs_gpu_fp64"]["rgba_mae"], 1)
            self.assertEqual(gpu["vs_cpu_fp32_sfu"]["rgba_mae"], 2)

    def test_gpu_only_requires_gpu_and_uses_fp64_reference(self):
        with self.assertRaises(RuntimeError):
            bench.benchmark(self.scene, self.render, {"active_backend": "cpu_soa"}, gpu_only=True)
        report = bench.benchmark(self.scene, self.render, {"active_backend": "vulkan"},
                                 size=2, repeats=2, gpu_only=True)
        self.assertEqual(set(report["modes"]), {"gpu_fp64", "gpu_fp32_sfu"})
        row = report["modes"]["gpu_fp32_sfu"]["top5"]
        self.assertNotIn("vs_cpu_fp64", row)
        self.assertEqual(row["vs_gpu_fp64"]["rgba_mae"], 1)

    def test_configured_candidate_count(self):
        report = bench.benchmark(self.scene, self.render, {"active_backend": "cpu_soa"},
                                 size=2, repeats=2, top_k=12)
        self.assertEqual({k for _, k in self.calls}, {12, 32})
        self.assertEqual(report["modes"]["cpu_fp64"]["top12"]["k"], 12)

    def test_reject_unbalanced_or_cold_runs(self):
        for options in ({"top_k": 32}, {"top_k": 0}, {"repeats": 3}, {"warmups": 0}, {"size": 0}):
            with self.assertRaises(ValueError):
                bench.benchmark(self.scene, self.render, {}, **options)


if __name__ == "__main__":
    unittest.main()
