import json
from pathlib import Path
import tempfile
import unittest

from eml.dashboard import DashboardService


class PiDashboardTests(unittest.TestCase):
    def test_constant_observation_does_not_imply_a_proof(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            directory = root / "pi_discoveries"
            directory.mkdir()
            record = {"kind": "eml_pi_discovery", "scope": "imaginary_component",
                      "tree_hex": "ff00ff00ffffff00000000", "negative_arg_hex": "ff00ffffff00000000",
                      "numeric_value": {"real": 0.19, "imag": -3.14}, "proof": None}
            (directory / "observation.json").write_text(json.dumps(record))
            service = DashboardService(root / "registry.db", root / "proofs")
            result = service.pi_discoveries()
            self.assertEqual(result["total"], 1)
            self.assertIsNone(result["items"][0]["proof"])
            record["proof"] = {"status": "verified", "source": "fake proof"}
            (directory / "observation.json").write_text(json.dumps(record))
            self.assertIsNone(service.pi_discoveries()["items"][0]["proof"])
            record["tree_hex"] = "01"  # A variable is not a derived constant.
            (directory / "observation.json").write_text(json.dumps(record))
            self.assertEqual(service.pi_discoveries()["total"], 0)
