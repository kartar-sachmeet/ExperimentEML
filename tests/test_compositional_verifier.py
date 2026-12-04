"""Tests for compositional proof plans under a restricted real domain.

Run with ``python -m unittest tests.test_compositional_verifier -v``.  The
Lean-backed checks are skipped unless the pinned toolchain is available.
"""
import os
import shutil
import unittest

from eml.identities import LN_X, ONE
from eml.lean_verify import render_candidate
from eml.proof_plan import ProofPlan
from eml.tree import EML


X_GT_ONE_TREE = EML(ONE, EML(EML(ONE, LN_X), ONE))
TRIPLE_LOG_TREE = EML(ONE, EML(EML(ONE, X_GT_ONE_TREE), ONE))


def _obligation_fields(obligation):
    """Accept dataclass or mapping obligation records without pinning format."""
    if isinstance(obligation, dict):
        return obligation
    return vars(obligation)


class CompositionalVerifierTests(unittest.TestCase):
    def test_proof_plan_records_fact_and_unresolved_obligations(self):
        plan = ProofPlan([X_GT_ONE_TREE], "x_gt_one")
        plan.emit()
        obligations = [_obligation_fields(o) for o in plan.obligations]
        self.assertTrue(obligations)
        self.assertTrue(all({"condition", "subtree_hex", "status", "reason"} <= set(o)
                            for o in obligations))
        self.assertTrue(all(o["status"] in {"available_fact", "unresolved"}
                            for o in obligations))

    def test_triple_log_needs_an_unresolved_third_cut_fact(self):
        triple = ProofPlan([TRIPLE_LOG_TREE], "x_gt_one")
        triple.emit()
        third_cut = [o for o in triple.obligations
                     if o["condition"] == "OffCut (Complex.log (Complex.log (env 0)))"]
        self.assertEqual(len(third_cut), 1)
        self.assertEqual(third_cut[0]["status"], "unresolved")

        double = ProofPlan([X_GT_ONE_TREE], "x_gt_one")
        double.emit()
        log_cuts = [o for o in double.obligations if o["condition"].startswith("OffCut")]
        self.assertEqual(len(log_cuts), 2)
        self.assertTrue(all(o["status"] == "available_fact" for o in log_cuts))

    def test_repeated_subtree_is_shared_and_emit_is_idempotent(self):
        plan = ProofPlan([LN_X, LN_X], "x_gt_one")
        self.assertEqual(len(plan.nodes), 2)
        self.assertEqual(plan.roots[0], plan.roots[1])
        plan.emit()
        first = list(plan.obligations)
        plan.emit()
        self.assertEqual(plan.obligations, first)

    def test_x_gt_one_domain_only_constrains_x(self):
        source = render_candidate(X_GT_ONE_TREE, "ln_ln_x", "x_gt_one")
        theorem = source.split("theorem candidate_identity", 1)[1].split(":= by", 1)[0]
        theorem = theorem.replace(" ", "")
        self.assertIn("env0", theorem)
        self.assertIn("RealGtOne(env0)", theorem)
        self.assertNotIn("env1", theorem)
        self.assertNotIn("env2", theorem)


LAKE = os.environ.get("EML_LAKE", "lake")


@unittest.skipUnless(shutil.which(LAKE), "Lean tooling is not installed")
class CompositionalKernelTests(unittest.TestCase):
    def test_depth_six_substitution_is_kernel_checked(self):
        from eml.lean_verify import verify
        result = verify(X_GT_ONE_TREE, "ln_ln_x", "x_gt_one", lake=LAKE)
        self.assertTrue(result.verified, result.diagnostics)

    def test_unrestricted_domains_do_not_claim_branch_identity(self):
        from eml.lean_verify import verify
        for domain in ("all_complex", "off_cut"):
            with self.subTest(domain=domain):
                result = verify(X_GT_ONE_TREE, "ln_ln_x", domain, lake=LAKE)
                self.assertFalse(result.verified)

    def test_triple_log_is_not_certified_on_the_same_domain(self):
        from eml.lean_verify import verify
        result = verify(TRIPLE_LOG_TREE, "ln_ln_x", "x_gt_one", lake=LAKE)
        self.assertFalse(result.verified)

    def test_triple_tree_is_not_defined_for_every_x_gt_one(self):
        from eml.lean_verify import verify
        result = verify(TRIPLE_LOG_TREE, TRIPLE_LOG_TREE, "x_gt_one", lake=LAKE)
        self.assertFalse(result.verified)

    def test_double_log_tree_cannot_be_mislabeled_as_log_x(self):
        from eml.lean_verify import verify
        result = verify(X_GT_ONE_TREE, "ln(x)", "x_gt_one", lake=LAKE)
        self.assertFalse(result.verified)

if __name__ == "__main__":
    unittest.main()
