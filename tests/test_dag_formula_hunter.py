"""Unit tests for Track 2 in DAG + Jumping-Compiler Macro Space (`eml/dag_formula_hunter.py`)."""
from __future__ import annotations

import random
import unittest

import numpy as np

from eml.dag_formula_hunter import (
    DagMacroFormulaHunter,
    HUNTER_PROBES_X,
    HUNTER_PROBES_Y,
    TM_HOLE_ID,
    TM_TOK2ID,
    allowed_macro_tokens_for_hole,
    decode_tree_macro_ids,
    encode_tree_macro_ids,
    eval_target_probes,
    hunt_formula_bestfirst,
    parse_partial_macro_tree,
    probe_conjugate_tensor,
    probes_match,
    sample_corrupted_partial_macro_tree,
    train_dag_formula_hunter,
)
from eml.dag_macros import build_m_exp, build_m_gadg, build_m_gadg_eml, build_m_log1, build_m_sub
from eml.tree import EML, Leaf, internal_count


class TestDagFormulaHunter(unittest.TestCase):
    def test_encode_decode_and_corruption_valid(self):
        one, x, y = Leaf(0), Leaf(1), Leaf(2)
        trees = [
            build_m_exp(x),
            build_m_log1(y),
            build_m_gadg(x, y),
            build_m_sub(x, y),
            build_m_gadg_eml(build_m_exp(x), EML(x, y), build_m_log1(y)),
            EML(build_m_gadg_eml(EML(x, y), x, y), build_m_gadg_eml(EML(x, y), y, x)),
        ]
        rng = random.Random(7)
        ok_count = 0
        for t in trees:
            ids = encode_tree_macro_ids(t, use_let=True)
            self.assertEqual(decode_tree_macro_ids(ids), t)
            v, ok = eval_target_probes(t, use_y=True)
            partial, targets = sample_corrupted_partial_macro_tree(ids, rng)
            parsed = parse_partial_macro_tree(partial, target_probes=v if ok else None, use_exec=ok, use_y=True)
            if ok:
                ok_count += 1
                self.assertFalse(parsed.dead, f"True partial tree falsely pruned: {partial}")
            self.assertEqual(set(parsed.hole_indices), set(targets.keys()))
            for h_idx, true_tok in targets.items():
                allowed = allowed_macro_tokens_for_hole(parsed, h_idx, max_tokens=len(ids) + 6, allow_y=True)
                self.assertIn(true_tok, allowed)
        self.assertGreaterEqual(ok_count, 4)

    def test_bidirectional_macro_subgoals_and_dead_branch_pruning(self):
        one, x, y = Leaf(0), Leaf(1), Leaf(2)
        # Target: M_SUB(x, y) = x - Log(y)
        tgt = build_m_sub(x, y)
        v_tgt, ok = eval_target_probes(tgt, use_y=True)
        self.assertTrue(ok)

        # Partial tree: M_SUB(x, HOLE) -> right hole should receive EXACT subgoal y (sub_dir=2)
        p_right = parse_partial_macro_tree(
            (TM_TOK2ID["M_SUB"], TM_TOK2ID["x"], TM_HOLE_ID),
            target_probes=v_tgt, use_exec=True, use_y=True,
        )
        self.assertFalse(p_right.dead)
        self.assertTrue(bool(p_right.sub_ok[2]))
        self.assertEqual(int(p_right.sub_dir[2]), 2)

        # Partial tree: M_SUB(HOLE, y) -> left hole should receive EXACT subgoal x (sub_dir=2)
        p_left = parse_partial_macro_tree(
            (TM_TOK2ID["M_SUB"], TM_HOLE_ID, TM_TOK2ID["y"]),
            target_probes=v_tgt, use_exec=True, use_y=True,
        )
        self.assertFalse(p_left.dead)
        self.assertTrue(bool(p_left.sub_ok[1]))
        self.assertEqual(int(p_left.sub_dir[1]), 2)

        # Wrong complete branch M_SUB(x, x) MUST be dead-pruned!
        p_wrong = parse_partial_macro_tree(
            (TM_TOK2ID["M_SUB"], TM_TOK2ID["x"], TM_TOK2ID["x"]),
            target_probes=v_tgt, use_exec=True, use_y=True,
        )
        self.assertTrue(p_wrong.dead)

        # Target: M_LOG1(x) -> partial M_LOG1(HOLE) gets exact subgoal x (sub_dir=4)
        tgt_log = build_m_log1(x)
        v_log, ok = eval_target_probes(tgt_log, use_y=True)
        self.assertTrue(ok)
        p_log = parse_partial_macro_tree(
            (TM_TOK2ID["M_LOG1"], TM_HOLE_ID),
            target_probes=v_log, use_exec=True, use_y=True,
        )
        self.assertFalse(p_log.dead)
        self.assertEqual(int(p_log.sub_dir[1]), 4)
        p_log_wrong = parse_partial_macro_tree(
            (TM_TOK2ID["M_LOG1"], TM_TOK2ID["y"]),
            target_probes=v_log, use_exec=True, use_y=True,
        )
        self.assertTrue(p_log_wrong.dead)

    def test_train_and_hunt_exact_macro_circuit(self):
        one, x, y = Leaf(0), Leaf(1), Leaf(2)
        corpus = [
            build_m_exp(x),
            build_m_exp(y),
            build_m_log1(x),
            build_m_log1(y),
            build_m_sub(x, y),
            build_m_sub(y, x),
            build_m_gadg(x, y),
            build_m_gadg_eml(build_m_exp(x), y, x),
            build_m_gadg_eml(build_m_log1(x), EML(x, y), y),
            EML(build_m_sub(x, y), build_m_exp(x)),
        ]
        seqs = [encode_tree_macro_ids(t, use_let=True) for t in corpus]
        vals = []
        for t in corpus:
            v, ok = eval_target_probes(t, use_y=True)
            self.assertTrue(ok)
            vals.append(v)
        vals_arr = np.stack(vals, axis=0)
        feats = probe_conjugate_tensor(vals_arr)
        self.assertEqual(feats.shape, (len(corpus), 8, 8))

        model = DagMacroFormulaHunter(d_model=64, n_heads=4, n_layers=2, dropout=0.0, use_exec=True)
        stats = train_dag_formula_hunter(
            model, seqs, feats, probe_vals=vals_arr,
            steps=120, batch_size=16, lr=3e-3, allow_y=True, use_y=True, device="cpu", seed=7,
        )
        self.assertLess(stats["final_loss"], stats["first_loss"])

        # Hunt a size-9 macro circuit (encoded in just ~5 macro tokens!)
        tgt_idx = 8
        self.assertGreaterEqual(internal_count(corpus[tgt_idx]), 8)
        res = hunt_formula_bestfirst(
            model, vals[tgt_idx], budget=40, max_dag_tokens=14,
            allow_y=True, use_y=True, prune_dead=True, device="cpu",
        )
        self.assertTrue(res.solved, f"Failed to hunt memorized size-{internal_count(corpus[tgt_idx])} macro circuit")


if __name__ == "__main__":
    unittest.main()
