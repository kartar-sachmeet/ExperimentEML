import hashlib
import unittest
from unittest.mock import patch

from eml.canonical import deserialize, serialize
from eml.identities import E_CONST, ONE, ZERO
from eml.pi_search import discover


def seed_record(tree, status="verified"):
    return {"tree_hex": serialize(tree).hex(), "status": status,
            "source_sha256": hashlib.sha256(("verified:" + serialize(tree).hex()).encode()).hexdigest()}


class PiSearchTests(unittest.TestCase):
    def records(self):
        return {serialize(t).hex(): [seed_record(t)] for t in (ONE, E_CONST, ZERO)}

    def test_discovers_principal_log_imaginary_component_from_constant_seeds(self):
        record, stats = discover(self.records(), budget=250)
        self.assertEqual(record["status"], "numerical_observation")
        self.assertEqual(record["scope"], "imaginary_component")
        self.assertAlmostEqual(record["numeric_value"]["imag"], -3.141592653589793, places=10)
        self.assertAlmostEqual(record["reference_comparisons"]["exp_i_theta"]["real"], -1.0, places=10)
        self.assertLess(stats["generated_trees"], 251)

    def test_search_contains_no_variable_or_pi_leaf(self):
        record, _ = discover(self.records(), budget=250)
        tree = bytes.fromhex(record["tree_hex"])
        self.assertTrue(all(byte == 0 or byte == 255 for byte in tree))
        self.assertNotIn("pi", record["expression"].lower())
        self.assertNotIn("i", record["expression"].lower())

    def test_nonverified_constant_seed_is_ignored(self):
        records = {serialize(ZERO).hex(): [seed_record(ZERO, "unproven")]}
        result, stats = discover(records, budget=5)
        self.assertEqual(result["status"], "no_negative_real_constant")
        self.assertEqual(stats["verified_constant_seeds"], 0)

    def test_budget_is_bounded_and_pi_is_not_used_for_selection(self):
        original, _ = discover(self.records(), budget=250)
        with patch("eml.pi_search.math.pi", 0.0):
            record, stats = discover(self.records(), budget=250)
        self.assertLessEqual(stats["generated_trees"], 250)
        # Reporting changes with the reference constant, while tree selection
        # remains the same bounded-search result.
        self.assertEqual(record["negative_arg_hex"], original["negative_arg_hex"])


if __name__ == "__main__":
    unittest.main()
