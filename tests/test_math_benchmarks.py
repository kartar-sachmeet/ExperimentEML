import unittest
import math

from eml.math_benchmarks import (
    STATUS_AWAITING_CONSTRUCTION,
    STATUS_INCONCLUSIVE,
    STATUS_NUMERIC_COUNTEREXAMPLE,
    STATUS_NUMERIC_PASS,
    run_benchmarks,
)
from eml.numeric import eval_tree
from eml.tree import Leaf
from eml.trigonometry import sin_tree, cos_tree


class MathBenchmarkTests(unittest.TestCase):
    def test_suite_is_deterministic_and_labels_numeric_evidence_separately(self):
        report = run_benchmarks(include_trigonometry=False, max_depth=200)
        self.assertTrue(report["deterministic"])
        self.assertFalse(report["proofs_attempted"])
        self.assertEqual(report["suite"], "eml_math_benchmarks_v1")
        items = {item["id"]: item for item in report["items"]}
        self.assertEqual(items["arithmetic.integer.7"]["status"], STATUS_NUMERIC_PASS)
        self.assertEqual(items["arithmetic.integer.37"]["status"], STATUS_NUMERIC_PASS)
        self.assertEqual(items["arithmetic.real.add"]["status"], STATUS_NUMERIC_PASS)
        for benchmark_id in ("arithmetic.real.multiply",):
            self.assertIn(items[benchmark_id]["status"],
                          {STATUS_NUMERIC_PASS, STATUS_NUMERIC_COUNTEREXAMPLE, STATUS_INCONCLUSIVE})
            self.assertEqual(items[benchmark_id]["proof_status"], "not_attempted")
            self.assertIsNone(items[benchmark_id]["proof"])
        self.assertEqual(report["summary"]["total"], len(report["items"]))

    def test_wrong_candidate_is_reported_with_numeric_witness(self):
        report = run_benchmarks(include_trigonometry=False,
                                candidate_overrides={"arithmetic.integer.0": Leaf(0)})
        item = next(i for i in report["items"] if i["id"] == "arithmetic.integer.0")
        self.assertEqual(item["status"], STATUS_NUMERIC_COUNTEREXAMPLE)
        self.assertIsNotNone(item["witness"])
        self.assertEqual(item["witness"]["expected"]["real"], 0.0)

    def test_missing_candidate_and_failed_evaluation_are_not_counted_as_passes(self):
        missing = run_benchmarks(include_trigonometry=False,
                                 candidate_overrides={"arithmetic.integer.1": None})
        item = next(i for i in missing["items"] if i["id"] == "arithmetic.integer.1")
        self.assertEqual(item["status"], STATUS_AWAITING_CONSTRUCTION)

        def fail_for_one(tree, env):
            if tree == Leaf(0):
                raise ValueError("fixture evaluator failure")
            return eval_tree(tree, env)

        failed = run_benchmarks(include_trigonometry=False, evaluator=fail_for_one)
        item = next(i for i in failed["items"] if i["id"] == "arithmetic.integer.1")
        self.assertEqual(item["status"], STATUS_INCONCLUSIVE)
        self.assertEqual(item["evidence"]["samples_skipped"], 1)

    def test_depth_budget_exposes_large_tree_as_inconclusive(self):
        report = run_benchmarks(include_trigonometry=False, max_depth=32)
        item = next(i for i in report["items"] if i["id"] == "arithmetic.integer.37")
        self.assertEqual(item["status"], STATUS_INCONCLUSIVE)
        self.assertGreater(item["evidence"]["candidate_max_depth"], 32)

    def test_trigonometry_milestones_are_present_and_await_missing_construction(self):
        report = run_benchmarks(candidate_overrides={"trigonometry.sin_values": None})
        items = {item["id"]: item for item in report["items"]}
        for benchmark_id in ("trigonometry.sin_odd", "trigonometry.cos_even",
                             "trigonometry.pythagorean"):
            self.assertIn(benchmark_id, items)
            self.assertIn(items[benchmark_id]["status"], {
                STATUS_AWAITING_CONSTRUCTION, STATUS_NUMERIC_PASS,
                STATUS_NUMERIC_COUNTEREXAMPLE, STATUS_INCONCLUSIVE})
        self.assertEqual(items["trigonometry.sin_values"]["status"], STATUS_AWAITING_CONSTRUCTION)

    def test_available_sine_candidate_evaluates_values_and_odd_symmetry(self):
        report = run_benchmarks()
        items = {item["id"]: item for item in report["items"]}
        self.assertEqual(items["trigonometry.sin_values"]["status"], STATUS_NUMERIC_PASS)
        self.assertEqual(items["trigonometry.sin_odd"]["status"], STATUS_NUMERIC_PASS)
        self.assertEqual(items["trigonometry.sin_values"]["evidence"]["samples_evaluated"], 6)

    def test_pythagorean_benchmark_checks_sum_against_one(self):
        sine, cosine = sin_tree(), cos_tree()

        def exact_trig_evaluator(tree, env):
            x = complex(env["x"]).real
            if tree == sine:
                return complex(math.sin(x))
            if tree == cosine:
                return complex(math.cos(x))
            return eval_tree(tree, env)

        report = run_benchmarks(evaluator=exact_trig_evaluator)
        item = next(i for i in report["items"] if i["id"] == "trigonometry.pythagorean")
        self.assertEqual(item["status"], STATUS_NUMERIC_PASS)
        self.assertEqual(item["evidence"]["samples_evaluated"], 6)
        self.assertLessEqual(item["evidence"]["max_relative_error"], 1e-9)


if __name__ == "__main__":
    unittest.main()
