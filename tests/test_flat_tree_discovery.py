"""Unit tests for ``eml/flat_tree_discovery.py``."""
from __future__ import annotations

import unittest

from eml.flat_tree_discovery import run_flat_tree_discovery_experiment


class TestFlatTreeDiscovery(unittest.TestCase):
    def test_flat_tree_discovery_separates_all_three_classes(self) -> None:
        res = run_flat_tree_discovery_experiment()
        self.assertGreaterEqual(res["novel_flat_global_count"], 10)
        self.assertGreaterEqual(res["novel_strictly_flat_only_count"], 4)
        self.assertEqual(res["staircase_only_controls_correctly_rejected"], 2)
        by_name = {v["name"]: v for v in res["verdicts"]}
        # Whiskered E-007 has inner Log(exp(exp(y))) wrapping -> genuinely STAIRCASE_ONLY!
        self.assertEqual(by_name["whisker_e007_63_exp"]["classification"], "STAIRCASE_ONLY")
        self.assertEqual(by_name["whisker_e007_3term_exp"]["classification"], "STAIRCASE_ONLY")
        # Whiskered R(y, x) -> genuinely FLAT_GLOBAL (proved in Lean EML.FlatDiscovered)!
        self.assertEqual(by_name["whisker_R_eml_right"]["classification"], "FLAT_GLOBAL")
        # Periodicity floor-forgetting -> genuinely STRICTLY_FLAT_ONLY (proved in Lean EML.FlatDiscovered)!
        self.assertEqual(by_name["flat_only_eml_y_exp_2pii"]["classification"], "STRICTLY_FLAT_ONLY")
        self.assertEqual(by_name["neg_ctrl_law0_staircase_only"]["classification"], "STAIRCASE_ONLY")
        self.assertEqual(by_name["neg_ctrl_law63_staircase_only"]["classification"], "STAIRCASE_ONLY")


if __name__ == "__main__":
    unittest.main()
