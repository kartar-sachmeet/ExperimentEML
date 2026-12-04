import os
import math
from pathlib import Path
import shutil
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from eml import certify_trigonometry as trig_certifier
from eml.numeric import eval_tree
from eml.tree import one
from eml.trigonometry import cos_tree, sin_tree


LAKE = os.environ.get("EML_LAKE", "lake")
HAVE_LAKE = bool(shutil.which(LAKE) or Path(LAKE).is_file())


class TrigonometryBridgeTests(unittest.TestCase):
    def test_numeric_sine_and_cosine_at_zero_and_inside_domain(self):
        for x in (0.0, 0.25, 0.5, 1.0):
            with self.subTest(x=x):
                s = eval_tree(sin_tree(), {"x": x})
                c = eval_tree(cos_tree(), {"x": x})
                self.assertLess(abs(s - math.sin(x)), 1e-10)
                self.assertLess(abs(c - math.cos(x)), 1e-10)
        self.assertLess(abs(eval_tree(sin_tree(), {"x": 0.0})), 1e-10)
        self.assertLess(abs(eval_tree(cos_tree(), {"x": 0.0}) - 1), 1e-10)

    def test_compile_failure_or_untrusted_axiom_never_certifies(self):
        cases = (
            (1, "compile failed"),
            (0, "function_identity' depends on axioms: [sorryAx]"),
            (0, "missing audit"),
        )
        for code, output in cases:
            with self.subTest(code=code, output=output):
                with patch("eml.certify_trigonometry.subprocess.run",
                           return_value=SimpleNamespace(returncode=code,
                                                        stdout=output, stderr="")):
                    self.assertFalse(trig_certifier.certify("sin").verified)

    def test_wrong_python_tree_does_not_match_lean_sine_template(self):
        recipes = dict(trig_certifier.RECIPES)
        module, template, target = recipes["sin"][1:]
        recipes["sin"] = (one, module, template, target)
        with patch.object(trig_certifier, "RECIPES", recipes):
            proof = trig_certifier.certify("sin", LAKE)
        self.assertFalse(proof.verified, proof.diagnostics)


@unittest.skipUnless(HAVE_LAKE, "Lean tooling unavailable")
class TrigonometryKernelTests(unittest.TestCase):
    def test_all_python_recipes_are_bound_to_audited_lean_trees(self):
        for label in ("ix", "sin", "cos"):
            with self.subTest(label=label):
                proof = trig_certifier.certify(label, LAKE)
                self.assertTrue(proof.verified, proof.diagnostics)
                self.assertNotIn("sorryAx", proof.axioms)
                self.assertIn("function_identity", proof.diagnostics)


if __name__ == "__main__":
    unittest.main()
