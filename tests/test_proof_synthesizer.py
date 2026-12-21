"""Unit and Lean 4 kernel tests for eml/proof_synthesizer.py."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from eml.canonical import deserialize
from eml.proof_synthesizer import (
    AdaptiveStrategySelector,
    ConjectureTask,
    LeanProofSynthesizer,
    LemmaIndex,
    extract_law_features,
    render_strategy_theorem,
)

REPO = Path(__file__).resolve().parent.parent
SEED_RULES = REPO / "laws" / "rules_n6_xy.json"


class TestProofSynthesizer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = json.loads(SEED_RULES.read_text())
        cls.by_name = {r["name"]: r for r in cls.rules}
        cls.index = LemmaIndex.from_repo(REPO)

    def _task(self, name: str) -> ConjectureTask:
        r = self.by_name[name]
        return ConjectureTask(
            name=r["name"],
            lhs=deserialize(bytes.fromhex(r["lhs_hex"])),
            rhs=deserialize(bytes.fromhex(r["rhs_hex"])),
            holds=tuple(r["holds"]),
            label=r.get("label", ""),
            original_record=r,
        )

    def test_lemma_index_and_retrieval(self):
        self.assertGreaterEqual(len(self.index.lemmas), 40)
        t0 = self._task("law_0")
        top = self.index.retrieve(t0.lhs, t0.rhs, t0.holds, k=5)
        self.assertEqual(len(top), 5)
        self.assertGreater(top[0][0], 0.5)

    def test_strategy_selector_ranking_and_online_update(self):
        sel = AdaptiveStrategySelector()
        t_glob = self._task("law_10")
        f_glob = extract_law_features(t_glob.lhs, t_glob.rhs, t_glob.holds)
        self.assertEqual(sel.rank_strategies(f_glob)[0], "jumping_fast")

        t_real = self._task("law_0")
        f_real = extract_law_features(t_real.lhs, t_real.rhs, t_real.holds)
        self.assertEqual(sel.rank_strategies(f_real)[0], "zero_winding_exp_lift")

        t_nest = self._task("law_114")
        f_nest = extract_law_features(t_nest.lhs, t_nest.rhs, t_nest.holds)
        self.assertEqual(sel.rank_strategies(f_nest)[0], "zero_winding_inner_log_exp")

        before = sel.score_strategies(f_real)[0][1]
        sel.update("zero_winding_exp_lift", f_real, proved=True)
        after = dict(sel.score_strategies(f_real))["zero_winding_exp_lift"]
        self.assertGreater(after, before)

    def test_render_strategies_pass_static_audit(self):
        from eml.law_proposer import audit_lean_source

        t = self._task("law_0")
        for strat in (
            "jumping_fast",
            "zero_winding_exp_lift",
            "zero_winding_inner_log_exp",
            "lemma_guided_rw",
            "general_log_exp_cascade",
        ):
            src, _ = render_strategy_theorem(strat, "test_law_0", t.lhs, t.rhs, t.holds)
            ok, reason = audit_lean_source(src)
            self.assertTrue(ok, f"Strategy {strat} failed static audit: {reason}")

    def test_real_lean4_cracks_three_distinct_conjecture_families(self):
        """Real Lean 4 kernel test across 3 distinct previously-unproved families:
        - law_10 (global gadget right-commutativity)
        - law_0  (real-line branch-cut zero-winding)
        - law_114 (neg_real nested real-exponent Log-exp)
        """
        tasks = [self._task("law_10"), self._task("law_0"), self._task("law_114")]
        synth = LeanProofSynthesizer(lemma_index=self.index, workers=2, shard_size=3, timeout=120)
        outcomes = synth.synthesize_batch(tasks)
        for name in ("law_10", "law_0", "law_114"):
            o = outcomes[name]
            self.assertTrue(o.proved, f"Failed to prove {name}: {o.error}")
            self.assertTrue(o.axioms_clean, f"Non-standard axioms for {name}: {o.axioms}")


if __name__ == "__main__":
    unittest.main()
