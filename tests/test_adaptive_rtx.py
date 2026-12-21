"""Verify adaptive grouped rendering against independent NumPy ray selection."""
import unittest

import numpy as np

from experiments.run_exp3_continuous_rtx_tiled import (
    build_32_gaussian_crystal_helix_scene,
    emlrs,
)


def reference_k(scene, width, height, tolerance):
    y, x = np.indices((height, width))
    rays = np.stack(((2 * (x + .5) / width - 1) * .58,
                     (1 - 2 * (y + .5) / height) * .58, np.ones_like(x)), axis=-1)
    rays /= np.linalg.norm(rays, axis=-1, keepdims=True)
    centers = scene[:, :3] - [0, 0, -3.2]
    depth = rays @ centers.T
    distance = np.maximum(0, np.sum(centers**2, axis=1) - depth**2)
    sharp = np.exp(scene[:, 3])
    tau = np.exp(scene[:, 4] - .5 * sharp * distance) * np.sqrt(2 * np.pi / sharp)
    tau[(depth <= -2) | (distance * sharp > 28)] = 0
    ranked = np.sort(tau, axis=-1)[..., ::-1]
    return np.select([ranked[..., k:].sum(axis=-1) <= tolerance for k in (5, 12)],
                     [5, 12], default=32)


class AdaptiveRTXTests(unittest.TestCase):
    def setUp(self):
        self.scene = build_32_gaussian_crystal_helix_scene()

    def render(self, **kwargs):
        return emlrs.continuous_rtx_tiled_render(
            self.scene, width=9, height=7, precision_mode="fp32_sfu", **kwargs)

    def test_selection_and_scatter(self):
        chosen = reference_k(self.scene, 9, 7, .01)
        actual, stats = self.render(adaptive_tolerance=.01)
        self.assertAlmostEqual(stats["mean_k"], chosen.mean())
        for k in (5, 12, 32):
            mask = chosen == k
            self.assertGreater(mask.sum(), 0)
            self.assertEqual(stats["rays_by_k"][k], mask.sum())
            fixed, fixed_stats = self.render(top_k=k)
            self.assertNotIn("rays_by_k", fixed_stats)
            np.testing.assert_array_equal(actual[mask], fixed[mask])

    def test_single_group(self):
        actual, stats = self.render(adaptive_tolerance=1000)
        self.assertEqual(stats["rays_by_k"], {5: 63, 12: 0, 32: 0})
        np.testing.assert_array_equal(actual, self.render(top_k=5)[0])

    def test_invalid_settings(self):
        for value in (-1, np.nan, np.inf):
            with self.assertRaises(ValueError):
                self.render(adaptive_tolerance=value)
        self.scene = self.scene[:12]
        with self.assertRaises(ValueError):
            self.render(adaptive_tolerance=.01)
        self.render(top_k=5)


if __name__ == "__main__":
    unittest.main()
