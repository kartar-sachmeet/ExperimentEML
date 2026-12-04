import json
from pathlib import Path
import tempfile
import unittest

from eml.dashboard import DashboardService


class MathDashboardTests(unittest.TestCase):
    def test_calculator_zero_inputs_and_domains(self):
        with tempfile.TemporaryDirectory() as td:
            service = DashboardService(Path(td) / "registry.db", Path(td) / "proofs")
            result = service.calculate({"operation": ["multiplication"], "x": ["0"], "y": ["0"]})
            self.assertEqual(result["function_proof_status"], "pending")
            self.assertEqual(result["numeric_status"], "evaluated")
            self.assertLess(abs(result["numeric_value"]["real"]), 1e-10)
            logarithm = service.calculate({"operation": ["logarithm"], "x": ["7"]})
            self.assertAlmostEqual(logarithm["numeric_value"]["real"], 1.9459101490553132)
            for params in ({"x": ["nan"]}, {"operation": ["positive_division"], "y": ["0"]},
                           {"operation": ["sin"], "x": ["-1"]}):
                with self.assertRaises(ValueError):
                    service.calculate(params)

    def test_missing_records_stay_pending(self):
        with tempfile.TemporaryDirectory() as td:
            service = DashboardService(Path(td) / "registry.db", Path(td) / "proofs")
            report = service.math_workbench()
            self.assertEqual(len(report["recipes"]), 12)
            self.assertTrue(all(item["proof"] is None for item in report["recipes"]))

    def test_forged_certificate_is_not_displayed_as_verified(self):
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td) / "function_proofs"
            folder.mkdir()
            (folder / "addition.json").write_text(json.dumps({
                "kind": "eml_function_construction", "label": "addition",
                "proof": {"status": "verified", "source": "sorry", "axioms": []}}))
            service = DashboardService(Path(td) / "registry.db", Path(td) / "proofs")
            addition = next(item for item in service.math_workbench()["recipes"] if item["label"] == "addition")
            self.assertIsNone(addition["proof"])
