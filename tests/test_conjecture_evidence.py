"""Numerical rejection and independent holdout checks for discovery."""
import unittest
from unittest.mock import patch

from eml.canonical import serialize
from eml.conjectures import _compare, _exp, _log, generate_conjectures
from eml.tree import Leaf


class EvidenceTests(unittest.TestCase):
    def test_false_equality_has_a_finite_counterexample(self):
        valid, skipped, error, witness = _compare(
            Leaf(1), Leaf(0), [{"x": 2 + 0j, "y": 1 + 0j, "z": 1 + 0j}])
        self.assertEqual((valid, skipped), (1, 0))
        self.assertGreater(error, 0.1)
        self.assertEqual(witness["inputs"]["x"]["real"], 2)

    def test_holdout_branch_failure_is_not_sent_for_proof(self):
        x = Leaf(1)
        seeds = {serialize(x).hex(): [{"status": "verified", "domain": "all_complex",
                                      "source_sha256": "a" * 64}]}
        def samples(domain, count, seed):
            value = 0.5 + 0j if seed == 0xE771 else 0.5 + 4j
            return [{"x": value, "y": 1 + 0j, "z": 1 + 0j}] * count
        with patch("eml.conjectures._samples", side_effect=samples):
            results, _ = generate_conjectures(seeds, domain="all_complex", budget=12,
                                             max_candidates=100, no_prove=True,
                                             include_known_rewrites=True)
        wanted = {serialize(x).hex(), serialize(_log(_exp(x))).hex()}
        matches = [r for r in results if {r["lhs_tree_hex"], r["rhs_tree_hex"]} == wanted]
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["status"], "counterexample")
        self.assertIsNone(matches[0]["proof"])
        self.assertIn("witness", matches[0]["evidence"])


if __name__ == "__main__":
    unittest.main()
