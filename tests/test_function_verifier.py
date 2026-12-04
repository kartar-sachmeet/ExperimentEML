import os
import shutil
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from eml.certify_functions import RECIPES, certify, recipe_tree, render_function
from eml.numeric import eval_tree


class FunctionBridgeTests(unittest.TestCase):
    def test_arithmetic_zero_axes_and_negative_inputs(self):
        for label, target in (("addition", lambda r, s: r + s),
                              ("subtraction", lambda r, s: r - s),
                              ("multiplication", lambda r, s: r * s)):
            for r, s in ((0, 0), (0, 1), (-1, 0), (-.2, .3)):
                with self.subTest(label=label, r=r, s=s):
                    value = eval_tree(recipe_tree(label), {"x": r, "y": s})
                    self.assertLess(abs(value - target(r, s)), 1e-10)

    def test_failed_compile_missing_audit_and_sorry_never_certify(self):
        for code, output in ((1, "'function_identity' depends on axioms: [propext]"),
                             (0, "'function_identity' depends on axioms: [sorryAx]"),
                             (0, "no audit")):
            with patch("eml.certify_functions.subprocess.run", return_value=SimpleNamespace(
                    returncode=code, stdout=output, stderr="")):
                self.assertFalse(certify("addition").verified)

    def test_domains_are_explicit_in_generated_statement(self):
        self.assertNotIn("0 < r", render_function("multiplication"))
        self.assertIn("0 < r", render_function("positive_division"))
        self.assertIn("0 < s", render_function("positive_division"))


LAKE = os.environ.get("EML_LAKE", "lake")


@unittest.skipUnless(shutil.which(LAKE), "Lean tooling unavailable")
class FunctionKernelTests(unittest.TestCase):
    def test_all_exact_python_bindings_are_kernel_checked(self):
        for label in RECIPES:
            with self.subTest(label=label):
                result = certify(label, LAKE)
                self.assertTrue(result.verified, result.diagnostics)
