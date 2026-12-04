import hashlib
import unittest
from dataclasses import dataclass

from eml.canonical import serialize
from eml.conjectures import generate_conjectures, merge_verified_conjecture_seeds
from eml.tree import EML, Leaf


def proof_record(tree, status="verified", domain="x_positive"):
    return {"tree_hex": serialize(tree).hex(), "status": status,
            "source_sha256": hashlib.sha256(("proof:" + serialize(tree).hex()).encode()).hexdigest(),
            "domain": domain}


class ConjectureTests(unittest.TestCase):
    def test_composition_finds_log_exp_roundtrip_with_holdout_evidence(self):
        x = Leaf(1)
        records = {serialize(x).hex(): [proof_record(x)]}
        candidates, stats = generate_conjectures(records, no_prove=True, budget=12,
                                                  max_candidates=30, include_known_rewrites=True)
        expected = EML(EML(Leaf(0), EML(EML(Leaf(0), x), Leaf(0))), Leaf(0))
        found = [c for c in candidates if {c["lhs_tree_hex"], c["rhs_tree_hex"]} ==
                 {serialize(expected).hex(), serialize(x).hex()}]
        self.assertTrue(found)
        item = found[0]
        self.assertEqual(item["status"], "numerical_candidate")
        self.assertGreaterEqual(item["evidence"]["holdout_samples"], 8)
        self.assertEqual(item["evidence"]["holdout_skipped"], 0)
        self.assertEqual(stats["seed_trees"], 1)

    def test_known_roundtrip_records_suppressed_by_default(self):
        x = Leaf(1)
        records = {serialize(x).hex(): [proof_record(x)]}
        candidates, _ = generate_conjectures(records, no_prove=True, budget=12, max_candidates=30)
        self.assertEqual(candidates, [])

    def test_unverified_seeds_never_start_search(self):
        tree = Leaf(1)
        candidates, stats = generate_conjectures({serialize(tree).hex(): [proof_record(tree, "unproven")]},
                                                  no_prove=True)
        self.assertEqual(candidates, [])
        self.assertEqual(stats["generated_trees"], 0)

    def test_verified_conjecture_feedback_seeds_both_sides_only(self):
        x, y = Leaf(1), Leaf(2)
        source_hash = hashlib.sha256(b"lean proof").hexdigest()
        def conjecture(status):
            return {"status": status, "domain": "x_positive", "lhs_tree_hex": serialize(x).hex(),
                    "rhs_tree_hex": serialize(y).hex(),
                    "proof": {"status": "verified", "source_sha256": source_hash}}
        merged, added = merge_verified_conjecture_seeds({}, [
            conjecture("verified"), conjecture("numerical_candidate"), conjecture("unproven")])
        self.assertEqual(added, 2)
        self.assertEqual(set(merged), {serialize(x).hex(), serialize(y).hex()})
        self.assertTrue(all(rs[0]["status"] == "verified" for rs in merged.values()))

    def test_missing_lean_tool_never_marks_candidate_verified(self):
        x = Leaf(1)
        records = {serialize(x).hex(): [proof_record(x)]}
        @dataclass
        class Missing:
            status: str = "unavailable"
        def verifier(*args, **kwargs): return Missing()
        candidates, _ = generate_conjectures(records, verifier=verifier, lake="absent",
                                               include_known_rewrites=True, budget=12, max_candidates=30, max_proofs=1)
        self.assertTrue(candidates)
        self.assertNotIn("verified", {c["status"] for c in candidates})

    def test_generation_budget_is_respected_and_ids_deterministic(self):
        x = Leaf(1)
        candidates1, stats1 = generate_conjectures({serialize(x).hex(): [proof_record(x)]},
            no_prove=True, budget=4, max_candidates=20)
        candidates2, stats2 = generate_conjectures({serialize(x).hex(): [proof_record(x)]},
            no_prove=True, budget=4, max_candidates=20)
        self.assertLessEqual(stats1["generated_trees"], 4)
        self.assertEqual([c["id"] for c in candidates1], [c["id"] for c in candidates2])

    def test_zero_candidates_and_insufficient_probe_counts(self):
        x = Leaf(1)
        records = {serialize(x).hex(): [proof_record(x)]}
        items, _ = generate_conjectures(records, no_prove=True, max_candidates=0)
        self.assertEqual(items, [])
        with self.assertRaises(ValueError):
            generate_conjectures(records, no_prove=True, discovery_n=7)

    def test_candidates_beyond_proof_budget_remain_numerical(self):
        x = Leaf(1)
        records = {serialize(x).hex(): [proof_record(x)]}
        @dataclass
        class Failed:
            status: str = "unproven"
        candidates, _ = generate_conjectures(records, verifier=lambda *a, **k: Failed(),
                                               include_known_rewrites=True, budget=12, max_candidates=30, max_proofs=1)
        numerical = [c for c in candidates if c["status"] == "numerical_candidate"]
        self.assertTrue(numerical)

    def test_identical_trees_are_never_reported_as_a_conjecture(self):
        x = Leaf(1)
        # Different proven seeds can compose to duplicate canonical expressions;
        # the search excludes exact byte-identical pairs.
        records = {serialize(x).hex(): [proof_record(x)]}
        candidates, _ = generate_conjectures(records, no_prove=True, budget=1)
        for c in candidates:
            self.assertNotEqual(c["lhs_tree_hex"], c["rhs_tree_hex"])


if __name__ == "__main__":
    unittest.main()
