"""Regression tests for the live 5-stage hybrid FSQJP discovery ensemble."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from eml.covering import _MULTI_SHEET_PROBES, parse_prefix, wide_probes
from eml.discovery_primitives import verify_law_fsq_and_jet
from experiments.fsq_discovery_experiment.unified_ensemble import run_ensemble as ue

REPO_ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = REPO_ROOT / "docs" / "research" / "FSQ_ENSEMBLE_LIVE_RUN.json"
LEAN_PATH = REPO_ROOT / "lean" / "EML" / "EnsembleFlatLaws.lean"


class TestUnifiedFSQEnsemble(unittest.TestCase):
    def test_triple_exp_cancellation_escalation_regression(self) -> None:
        """Bug caught during live run: intermediate exp(exp(exp(y))) must escalate 120->350 dps."""
        lhs = parse_prefix("E E E E y 1 E E E y 1 x 1 1 y")
        rhs = parse_prefix("E x y")
        probes = list(_MULTI_SHEET_PROBES) + wide_probes(48, seed=20261230)
        res = verify_law_fsq_and_jet(lhs, rhs, probes, use_scaled=True)
        self.assertEqual(res["proj_verdict"], "PASS")
        self.assertEqual(res["rewrite_safety"], "CONGRUENT")

    def test_stage2_typed_mitm_live_fresh_targets(self) -> None:
        res = ue.stage2_typed_mitm_live()
        self.assertEqual(res["solved"], res["total"])
        self.assertEqual(res["sheet_alias_collisions"], 0)
        self.assertLess(res["dilog_jet_fsq_match_err"], 1e-14)

    def test_saved_live_run_and_lean_artifact(self) -> None:
        data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        self.assertEqual(data["stage2_typed_mitm"]["solved"], 7)
        self.assertEqual(data["stage2_typed_mitm"]["sheet_alias_collisions"], 0)
        self.assertEqual(data["stage3_rust_fsq_egraph"]["unsound_merges"], 0)
        self.assertGreater(data["stage3_rust_fsq_egraph"]["derived_from_n6_filtered"], 40)
        self.assertEqual(data["stage5_lean_flat_discharge"]["lean_proved_count"], 2)
        self.assertTrue(data["stage5_lean_flat_discharge"]["module_build_ok"])
        self.assertTrue(data["stage5_lean_flat_discharge"]["axioms_strictly_standard"])
        self.assertEqual(data["novel_strictly_flat_only_count"], 4)

        lean_src = LEAN_PATH.read_text(encoding="utf-8")
        self.assertIn("theorem ens_flat_1", lean_src)
        self.assertIn("theorem ens_flat_2", lean_src)
        self.assertNotIn("sorry", lean_src)


if __name__ == "__main__":
    unittest.main()
