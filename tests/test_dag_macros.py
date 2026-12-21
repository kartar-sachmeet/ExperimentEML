"""Unit and Lean 4 kernel tests for DAG + Jumping-Compiler Macro representation."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from eml.dag_macros import (
    DagLawGrammarState,
    DagMacroLawProposer,
    DAG_BOS_ID,
    DAG_TOK2ID,
    benchmark_dag_compression,
    build_dag_training_sequences,
    build_m_exp,
    build_m_gadg,
    build_m_gadg_eml,
    build_m_log1,
    build_m_sub,
    dag_macro_tokens_to_tree,
    decode_dag_law,
    decode_dag_law_tokens,
    encode_dag_law,
    encode_dag_law_tokens,
    sample_dag_candidates,
    synthesize_deep_dag_macro_laws,
    train_dag_proposer,
    tree_to_dag_macro_tokens,
)
from eml.corpus import to_tokens
from eml.law_proposer import LawBook, LeanLawVerifier
from eml.tree import EML, Leaf, internal_count

REPO = Path(__file__).resolve().parent.parent
SEED_BOOK = REPO / "laws" / "rules_n6_xy.json"
PROPOSED_BOOK = REPO / "laws" / "rules_proposed_lean.json"


class TestDagMacros(unittest.TestCase):
    def test_exact_roundtrip_all_macro_constructors(self):
        one, x, y = Leaf(0), Leaf(1), Leaf(2)
        trees = [
            one,
            x,
            y,
            build_m_exp(x),
            build_m_log1(y),
            build_m_gadg(x, y),
            build_m_sub(x, y),
            build_m_gadg_eml(build_m_exp(x), EML(x, y), build_m_log1(y)),
            # Shared deep subtree (size 15+)
            EML(
                build_m_gadg_eml(EML(x, y), build_m_exp(x), y),
                build_m_gadg_eml(EML(x, y), build_m_exp(x), x),
            ),
        ]
        for t in trees:
            toks = tree_to_dag_macro_tokens(t, use_let=True)
            rebuilt = dag_macro_tokens_to_tree(toks)
            self.assertEqual(rebuilt, t, f"Roundtrip failed for {t} -> {toks}")

    def test_compression_on_deep_shared_tree(self):
        x, y = Leaf(1), Leaf(2)
        sub = build_m_gadg(EML(x, y), build_m_exp(x))
        big = EML(build_m_gadg_eml(sub, y, x), build_m_gadg_eml(sub, x, y))
        raw_len = len(to_tokens(big))
        dag_toks = tree_to_dag_macro_tokens(big, use_let=True)
        self.assertEqual(dag_macro_tokens_to_tree(dag_toks), big)
        self.assertGreaterEqual(internal_count(big), 18)
        # Should compress by > 3x
        self.assertGreater(raw_len / len(dag_toks), 3.0)

    def test_roundtrip_and_compression_on_full_law_books(self):
        book = LawBook.from_rules_json(SEED_BOOK)
        if PROPOSED_BOOK.exists():
            book_prop = LawBook.from_rules_json(PROPOSED_BOOK)
            all_recs = list(book.all_entries) + list(book_prop.all_entries)
        else:
            all_recs = list(book.all_entries)

        rep = benchmark_dag_compression(all_recs)
        self.assertTrue(rep.roundtrip_exact)
        self.assertGreater(rep.mean_compression_ratio, 1.35)
        self.assertGreater(rep.max_compression_ratio, 2.2)

    def test_grammar_state_enforces_valid_laws(self):
        book = LawBook.from_rules_json(SEED_BOOK)
        for rec in book.all_entries[:30]:
            ids = encode_dag_law(rec.lhs, rec.rhs, rec.dom_tok, use_let=True)
            st = DagLawGrammarState(max_tokens=len(ids) + 4)
            for tid in ids:
                allowed = st.allowed_token_ids()
                self.assertIn(tid, allowed, f"Encoded token {tid} rejected by grammar state")
                st.step(tid)
            self.assertTrue(st.is_done())
            d, l, r = decode_dag_law(ids)
            self.assertEqual((d, l, r), (rec.dom_tok, rec.lhs, rec.rhs))

    def test_neural_dag_proposer_trains_and_samples_valid_candidates(self):
        book = LawBook.from_rules_json(SEED_BOOK)
        seqs = build_dag_training_sequences(book, include_xy_swap=True, include_macro_augment=True, seed=7)
        self.assertGreater(len(seqs), 200)
        model = DagMacroLawProposer(d_model=64, n_heads=4, n_layers=2, max_len=40)
        stats = train_dag_proposer(model, seqs[:120], epochs=15, batch_size=24, lr=3e-3, device="cpu", seed=7)
        self.assertLess(stats["final_loss"], stats["first_loss"])
        cands = sample_dag_candidates(
            model,
            book,
            n_samples=32,
            min_size=5,
            max_size=18,
            max_dag_tokens=20,
            temperature=1.0,
            device="cpu",
            seed=7,
        )
        # Every returned candidate must be novel and within requested size range
        for c in cands:
            sz = max(internal_count(c.lhs), internal_count(c.rhs))
            self.assertGreaterEqual(sz, 5)
            self.assertLessEqual(sz, 18)
            self.assertIsNone(book.novelty_rejection_reason(c.lhs, c.rhs))

    def test_deep_dag_macro_laws_proved_in_lean4(self):
        """Real Lean 4 kernel test: prove size 11-15 laws generated via DAG+macro encoding."""
        book = LawBook.from_rules_json(SEED_BOOK)
        cands = synthesize_deep_dag_macro_laws(book, target_min_size=11, target_max_size=15, limit=6, seed=42)
        self.assertGreaterEqual(len(cands), 3)
        verifier = LeanLawVerifier(workers=2, shard_size=3, timeout=120)
        batch = [(f"dag_deep_{i}", c.lhs, c.rhs, c.dom_tok) for i, c in enumerate(cands[:3])]
        results = verifier.verify_batch(batch)
        proved = [(name, res, cands[int(name.split('_')[-1])]) for name, res in results.items() if res.accepted]
        self.assertGreaterEqual(len(proved), 2, f"Expected >=2 deep DAG laws proved in Lean 4, got {results}")
        for name, res, cand in proved:
            self.assertGreaterEqual(max(internal_count(cand.lhs), internal_count(cand.rhs)), 11)
            self.assertEqual(res.status, "proved")
            self.assertTrue(set(res.axioms) <= {"propext", "Classical.choice", "Quot.sound"})


if __name__ == "__main__":
    unittest.main()
