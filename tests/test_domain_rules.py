"""Check recursive reusable domain inference and its Lean certificates."""
import os
import shutil
import unittest

from eml.lean_verify import verify
from eml.proof_plan import Expr, ProofPlan
from eml.tree import EML, Leaf


def log_tree(tree):
    one = Leaf(0)
    return EML(one, EML(EML(one, tree), one))


def exp_tree(tree):
    return EML(tree, Leaf(0))


class DomainRuleTests(unittest.TestCase):
    def test_triple_log_requires_the_stronger_domain(self):
        tree = log_tree(log_tree(log_tree(Leaf(1))))
        for domain, expected in (("x_gt_one", "unresolved"), ("x_gt_e", "available_fact")):
            plan = ProofPlan([tree], domain)
            plan.emit()
            self.assertEqual(plan.obligations[-1]["status"], expected)

    def test_exp_propagates_reality_at_arbitrary_depth(self):
        tree = log_tree(exp_tree(log_tree(exp_tree(Leaf(1)))))
        plan = ProofPlan([tree], "x_real")
        plan.emit()
        self.assertTrue(all(o["status"] == "available_fact" for o in plan.obligations))

    def test_positive_does_not_imply_greater_than_one(self):
        plan = ProofPlan([Leaf(1)], "x_positive")
        x = Expr("var", index=0)
        self.assertIsNone(plan.domain_fact(x, "gt_one"))
        self.assertIsNone(plan.domain_fact(Expr("log", (x,)), "positive"))


LAKE = os.environ.get("EML_LAKE", "lake")


@unittest.skipUnless(shutil.which(LAKE), "Lean tooling is not installed")
class DomainKernelTests(unittest.TestCase):
    def test_triple_log_is_proved_for_x_greater_than_e(self):
        tree = log_tree(log_tree(log_tree(Leaf(1))))
        result = verify(tree, "ln_ln_ln_x", "x_gt_e", lake=LAKE)
        self.assertTrue(result.verified, result.diagnostics)

    def test_exp_log_composition_is_proved_for_arbitrary_real_x(self):
        tree = log_tree(exp_tree(log_tree(exp_tree(Leaf(1)))))
        result = verify(tree, "x", "x_real", lake=LAKE)
        self.assertTrue(result.verified, result.diagnostics)

    def test_nested_log_is_not_certified_for_merely_positive_x(self):
        tree = log_tree(log_tree(Leaf(1)))
        result = verify(tree, "ln_ln_x", "x_positive", lake=LAKE)
        self.assertFalse(result.verified)


if __name__ == "__main__":
    unittest.main()
