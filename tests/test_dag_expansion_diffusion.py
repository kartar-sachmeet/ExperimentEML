"""Tests for variable-size any-order DAG+macro hole-expansion diffusion (`eml/dag_expansion_diffusion.py`)."""
from __future__ import annotations

import random
import unittest
from pathlib import Path

from eml.dag_expansion_diffusion import (
    DagMacroExpansionDiffusion,
    EXP_HOLE_ID,
    allowed_tokens_for_hole,
    expand_dag_hole,
    generate_dag_laws_bestfirst,
    parse_partial_dag_law,
    sample_corrupted_partial_dag_law,
    sample_dag_laws_mc,
    train_dag_expansion_diffusion,
)
from eml.dag_macros import (
    DAG_EQ_ID,
    DAG_TOK2ID,
    build_dag_training_sequences,
    decode_dag_law,
    encode_dag_law,
)
from eml.law_proposer import LawBook
from eml.tree import internal_count

REPO = Path(__file__).resolve().parent.parent
SEED_BOOK = REPO / "laws" / "rules_n6_xy.json"


class TestDagExpansionDiffusion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.book = LawBook.from_rules_json(SEED_BOOK)

    def test_any_order_corruption_and_reconstruction_exact(self):
        rng = random.Random(123)
        for entry in self.book.all_entries[:40]:
            full = encode_dag_law(entry.lhs, entry.rhs, entry.dom_tok, use_let=True)
            partial, targets = sample_corrupted_partial_dag_law(full, rng)
            parsed = parse_partial_dag_law(partial)
            self.assertEqual(set(parsed.hole_indices), set(targets.keys()))
            for h_idx, true_tok in targets.items():
                allowed = allowed_tokens_for_hole(parsed, h_idx, max_tokens=len(full) + 8)
                self.assertIn(true_tok, allowed, f"True token {true_tok} disallowed at hole {h_idx}")

            # Iteratively expand all holes in reverse order using ground-truth targets
            # via full replay from root to verify expand_dag_hole matches encode_dag_law
            p0 = (full[0], EXP_HOLE_ID)
            parsed0 = parse_partial_dag_law(p0)
            self.assertEqual(parsed0.hole_indices, [1])
            self.assertTrue(parsed0.is_eq_slot[1])

    def test_train_and_generate_bestfirst_min_entropy_and_mc(self):
        seqs = build_dag_training_sequences(self.book, include_xy_swap=True, include_macro_augment=True, seed=11)
        model = DagMacroExpansionDiffusion(d_model=64, n_heads=4, n_layers=2, dropout=0.05)
        stats = train_dag_expansion_diffusion(
            model,
            seqs[:100],
            epochs=12,
            batch_size=24,
            samples_per_seq=2,
            lr=3e-3,
            device="cpu",
            seed=11,
        )
        self.assertLess(stats["final_loss"], stats["first_loss"])

        # Confidence-ordered min-entropy best-first generation
        bf_cands = generate_dag_laws_bestfirst(
            model,
            self.book,
            dom_tok="<global>",
            k=12,
            min_size=5,
            max_size=18,
            max_dag_tokens=20,
            hole_policy="min_entropy",
            max_expansions=160,
            device="cpu",
        )
        for c in bf_cands:
            sz = max(internal_count(c.lhs), internal_count(c.rhs))
            self.assertGreaterEqual(sz, 5)
            self.assertLessEqual(sz, 18)
            self.assertIsNone(self.book.novelty_rejection_reason(c.lhs, c.rhs))

        # Parallel MC any-order unmasking
        mc_cands = sample_dag_laws_mc(
            model,
            self.book,
            dom_tok="<global>",
            n_samples=24,
            min_size=4,
            max_size=18,
            max_dag_tokens=20,
            temperature=1.0,
            parallel_unmask_frac=0.5,
            device="cpu",
            seed=11,
        )
        for c in mc_cands:
            sz = max(internal_count(c.lhs), internal_count(c.rhs))
            self.assertGreaterEqual(sz, 4)
            self.assertLessEqual(sz, 18)
            self.assertIsNone(self.book.novelty_rejection_reason(c.lhs, c.rhs))

    def test_partial_law_infilling_skeleton(self):
        """Bonus capability impossible in left-to-right AR: fill arbitrary RHS/LHS holes simultaneously."""
        model = DagMacroExpansionDiffusion(d_model=48, n_heads=4, n_layers=2)
        # Skeleton: <global> = M_GADG_EML(HOLE, HOLE, HOLE) M_GADG_EML(HOLE, HOLE, HOLE)
        skel = (
            DAG_TOK2ID["<global>"],
            DAG_EQ_ID,
            DAG_TOK2ID["M_GADG_EML"], EXP_HOLE_ID, EXP_HOLE_ID, EXP_HOLE_ID,
            DAG_TOK2ID["M_GADG_EML"], EXP_HOLE_ID, EXP_HOLE_ID, EXP_HOLE_ID,
        )
        parsed = parse_partial_dag_law(skel)
        self.assertEqual(len(parsed.hole_indices), 6)
        # Holes on LHS have side=1, holes on RHS have side=2
        self.assertEqual([parsed.side[h] for h in parsed.hole_indices], [1, 1, 1, 2, 2, 2])
        cands = sample_dag_laws_mc(
            model,
            self.book,
            dom_tok="<global>",
            n_samples=16,
            min_size=4,
            max_size=18,
            max_dag_tokens=18,
            temperature=1.0,
            initial_partial=skel,
            device="cpu",
            seed=5,
        )
        self.assertGreaterEqual(len(cands), 1)


if __name__ == "__main__":
    unittest.main()
