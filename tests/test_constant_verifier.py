import os
import shutil
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from eml.certify_constants import certify, render_constant
from eml.constants import imaginary_unit_tree, pi_constant_tree
from eml.tree import Leaf


class ConstantBridgeTests(unittest.TestCase):
    def test_complex_constant_trees_have_only_one_leaves(self):
        def only_one(t):
            return t.id == 0 if isinstance(t, Leaf) else only_one(t.left) and only_one(t.right)
        self.assertTrue(only_one(imaginary_unit_tree()))
        self.assertTrue(only_one(pi_constant_tree()))
        self.assertNotIn("Tree.var", render_constant("i"))

    def test_failed_compile_and_sorry_never_certify(self):
        for code, audit in ((1, "[propext]"), (0, "[sorryAx]")):
            output = "'constant_identity' depends on axioms: " + audit
            with patch("eml.certify_constants.subprocess.run",
                       return_value=SimpleNamespace(returncode=code, stdout=output, stderr="")):
                self.assertFalse(certify("7").verified)


LAKE = os.environ.get("EML_LAKE", "lake")


@unittest.skipUnless(shutil.which(LAKE), "Lean tooling unavailable")
class ConstantKernelTests(unittest.TestCase):
    def test_exact_integer_tree_bindings_are_kernel_checked(self):
        for label in ("7", "37"):
            result = certify(label, LAKE)
            self.assertTrue(result.verified, result.diagnostics)

    def test_exact_complex_constant_bindings_are_kernel_checked(self):
        for label in ("i", "pi"):
            result = certify(label, LAKE)
            self.assertTrue(result.verified, result.diagnostics)
