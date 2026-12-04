"""Bridge unit tests and optional real Lean acceptance/rejection checks.

Run without PyTorch or pytest: python -m unittest tests.test_lean_verifier -v
Set EML_LAKE to an installed lake executable to enable kernel checks.
"""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from eml.identities import (
    E_CONST, EXP_X, EXP_EXP_X, EXP_X_MINUS_1, LN_X, LN_EXP_X, ZERO,
)
from eml.lean_verify import ProofResult, lean_tree, render_candidate, verify
from eml.tree import EML, Leaf


class BridgeTests(unittest.TestCase):
    def test_all_evaluable_leaves_export_and_markers_reject(self):
        for i in range(4):
            self.assertIn("Tree.", lean_tree(Leaf(i)))
        for i in range(4, 8):
            with self.assertRaises(ValueError):
                lean_tree(Leaf(i))

    def test_claim_and_domain_cannot_inject_lean(self):
        for target, domain in (("x := by sorry", "all_complex"), ("x", "True := by sorry")):
            with self.assertRaises(ValueError):
                render_candidate(Leaf(1), target, domain)

    def test_statement_includes_definedness_and_domain(self):
        source = render_candidate(LN_X, "ln(x)", "off_cut")
        self.assertIn("candidate_tree.Defined env ∧", source)
        self.assertIn("∀ i, OffCut (env i)", source)
        self.assertNotIn("sorry", source)

    def test_partial_named_targets_have_their_own_domain_obligations(self):
        self.assertIn("(env 0 ≠ 0) ∧", render_candidate(Leaf(0), "inv_x"))
        self.assertIn("Complex.log (env 0) ≠ 0", render_candidate(Leaf(0), "ln_ln_x"))
        self.assertIn("Complex.cpow", render_candidate(Leaf(0), "sqrt_x"))

    def run_mock(self, output, returncode=0):
        with tempfile.TemporaryDirectory() as td:
            with patch("eml.lean_verify.subprocess.run", return_value=
                       subprocess.CompletedProcess([], returncode, output, "")):
                return verify(EXP_X, "exp(x)", project=Path(td))

    def test_missing_audit_never_verifies(self):
        self.assertFalse(self.run_mock("").verified)

    def test_axiom_free_theorem_is_accepted(self):
        self.assertTrue(self.run_mock("'candidate_identity' does not depend on any axioms").verified)

    def test_sorry_and_custom_axioms_never_verify(self):
        for axiom in ("sorryAx", "invented_identity"):
            result = self.run_mock(f"'candidate_identity' depends on axioms: [{axiom}]\n")
            self.assertFalse(result.verified)

    def test_failed_compile_never_verifies_even_with_audit(self):
        result = self.run_mock("'candidate_identity' depends on axioms: [propext]", 1)
        self.assertEqual(result.status, "unproven")

    def test_source_hash_binds_exact_claim(self):
        result = self.run_mock("'candidate_identity' depends on axioms: [propext, Classical.choice, Quot.sound]")
        self.assertTrue(result.verified)
        self.assertEqual(result.source_sha256, hashlib.sha256(result.source.encode()).hexdigest())

    def test_missing_tool_and_timeout_do_not_verify(self):
        with tempfile.TemporaryDirectory() as td:
            for exception, status in ((FileNotFoundError("lake"), "unavailable"),
                                      (subprocess.TimeoutExpired("lake", 1), "timeout")):
                with patch("eml.lean_verify.subprocess.run", side_effect=exception):
                    result = verify(EXP_X, "exp(x)", project=Path(td))
                self.assertEqual(result.status, status)
                self.assertFalse(result.verified)


class MintGateTests(unittest.TestCase):
    def test_formal_failure_prevents_minting(self):
        from eml.inverse_search import Found
        from eml.registry import Registry
        from experiments.exp5_inverse_search import run_target

        class KnownSolver:
            stats = {"solve_calls": 1, "inversions": 1}

            def iterative_deepening(self, raw, max_depth):
                return Found(EXP_X), 1, 0, 0

        import cmath
        proof = ProofResult("unproven", "exp(x)", "all_complex", "ff0100", "", "")
        with tempfile.TemporaryDirectory() as td:
            with Registry(Path(td) / "registry.db") as reg:
                with patch("eml.lean_verify.verify", return_value=proof):
                    result = run_target(reg, KnownSolver(), "exp(x)",
                                        lambda env: cmath.exp(env["x"]), 1,
                                        lean_domain="all_complex")
                self.assertTrue(result["verified"])
                self.assertEqual(result["formal_proof"]["status"], "unproven")
                self.assertEqual(result["newly_minted"], 0)
                self.assertEqual(reg.stats()["total"], 0)


LAKE = os.environ.get("EML_LAKE", "lake")


@unittest.skipUnless(shutil.which(LAKE), "Lean tooling is not installed")
class KernelTests(unittest.TestCase):
    def test_known_identities_are_kernel_checked(self):
        cases = [(Leaf(0), "1", "all_complex"), (Leaf(1), "x", "all_complex"),
                 (EXP_X, "exp(x)", "all_complex"), (E_CONST, "e", "all_complex"),
                 (EXP_EXP_X, "exp(exp(x))", "all_complex"), (ZERO, "0", "all_complex"),
                 (EXP_X_MINUS_1, "exp(x)-1", "all_complex"),
                 (LN_X, "ln(x)", "off_cut"),
                 (EML(LN_X, E_CONST), "x_minus_1", "off_cut"),
                 (LN_EXP_X, "ln(exp(x))", "principal_strip"),
                 (LN_EXP_X, Leaf(1), "principal_strip")]
        for tree, target, domain in cases:
            with self.subTest(target=target, domain=domain):
                result = verify(tree, target, domain, lake=LAKE)
                self.assertTrue(result.verified, result.diagnostics)

    def test_false_claim_and_missing_branch_conditions_are_refused(self):
        cases = [(EXP_X, "x", "all_complex"),
                 (LN_X, "ln(x)", "all_complex"),
                 (LN_EXP_X, "ln(exp(x))", "all_complex"),
                 (EML(Leaf(0), ZERO), "e", "all_complex"),
                 (EXP_X, Leaf(1), "all_complex"),
                 (E_CONST, EML(Leaf(0), ZERO), "all_complex")]
        for tree, target, domain in cases:
            with self.subTest(target=target):
                result = verify(tree, target, domain, lake=LAKE)
                self.assertEqual(result.status, "unproven", result.diagnostics)
                self.assertFalse(result.verified)


if __name__ == "__main__":
    unittest.main()
