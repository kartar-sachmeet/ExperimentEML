"""Tests for the learned EML law proposer and strict Lean 4 verifier loop."""
from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import torch

from eml.certify_laws import LAKE
from eml.corpus import to_tokens, valid_prefix
from eml.law_proposer import (
    DOMAIN_PROFILES,
    LawBook,
    LawEntry,
    LawProposerModel,
    LeanLawVerifier,
    LeanVerificationResult,
    ProposerLoopConfig,
    audit_lean_source,
    beam_search_rhs,
    build_lhs_prompts,
    build_training_corpus,
    canonical_law_key,
    decode_law,
    encode_law,
    is_substitution_instance,
    law_structural_coords,
    pack_law_sequences,
    peel_common_context,
    render_law_theorem,
    run_proposer_loop,
    sample_laws,
    swap_xy,
    train_proposer,
    write_proposed_lean_module,
)
from eml.tree import EML, Leaf, internal_count, one, var

ROOT = Path(__file__).resolve().parent.parent
SEED_BOOK = ROOT / "laws" / "rules_n6_xy.json"

ONE, X, Y = one(), var("x"), var("y")


class GrammarAndNoveltyTests(unittest.TestCase):
    def test_encode_decode_roundtrip_and_structural_coords(self):
        lhs = EML(EML(Y, EML(EML(Y, X), ONE)), ONE)
        rhs = X
        seq = encode_law(lhs, rhs, "<global>")
        dom, dl, dr = decode_law(seq)
        self.assertEqual(dom, "<global>")
        self.assertEqual(dl, lhs)
        self.assertEqual(dr, rhs)

        inp, tgt, (side, need, depth, role, size, path) = pack_law_sequences([seq])
        self.assertEqual(int(side[0, 0]), 0)  # BOS -> predicting DOM
        self.assertEqual(int(side[0, 1]), 1)  # DOM -> inside LHS root
        self.assertEqual(int(need[0, 1]), 1)
        self.assertEqual(int(role[0, 1]), 0)
        self.assertEqual(int(path[0, 1]), 1)  # root Dewey path sentinel = 1
        # At '=' position, side transitions to 2 before '=' and 3 after '='
        eq_pos = seq.index(encode_law(ONE, ONE, "<global>")[2])
        self.assertEqual(int(side[0, eq_pos]), 2)
        self.assertEqual(int(side[0, eq_pos + 1]), 3)
        self.assertEqual(int(need[0, eq_pos + 1]), 1)
        self.assertEqual(int(path[0, eq_pos + 1]), 1)

    def test_load_116_rule_book_and_novelty_filters(self):
        book = LawBook.from_rules_json(SEED_BOOK)
        self.assertEqual(len(book.seed_entries), 116)

        # Reflexivity rejected
        self.assertEqual(book.novelty_rejection_reason(X, X), "reflexive")

        # Duplicate, reversed, and x<->y swapped rule rejected
        r1 = book.seed_entries[1]  # law_1: eml(eml(y, eml(eml(y, x), 1)), 1) = x
        self.assertEqual(book.novelty_rejection_reason(r1.lhs, r1.rhs), "duplicate")
        self.assertEqual(book.novelty_rejection_reason(r1.rhs, r1.lhs), "duplicate")
        self.assertEqual(book.novelty_rejection_reason(swap_xy(r1.lhs), swap_xy(r1.rhs)), "duplicate")

        # Outer congruence wrapper rejected
        self.assertEqual(
            book.novelty_rejection_reason(EML(r1.lhs, ONE), EML(r1.rhs, ONE)),
            "congruence_wrapper",
        )

        # Direct substitution instance of law_1 rejected (x := eml(x, 1), y := eml(y, x))
        tx = EML(X, ONE)
        ty = EML(Y, X)
        inst_lhs = EML(EML(ty, EML(EML(ty, tx), ONE)), ONE)
        self.assertTrue(is_substitution_instance(inst_lhs, tx, r1.lhs, r1.rhs))
        self.assertEqual(book.novelty_rejection_reason(inst_lhs, tx), "substitution_instance")

        # Congruence + substitution wrapper rejected
        self.assertEqual(
            book.novelty_rejection_reason(EML(inst_lhs, Y), EML(tx, Y)),
            "congruence_substitution_wrapper",
        )

        # Unverified law cannot enter book
        bad_ver = LeanVerificationResult(name="bad", status="unprovable", accepted=False, reason="unprovable")
        with self.assertRaises(ValueError):
            book.add_verified_law(LawEntry("bad", EML(X, Y), EML(Y, X), DOMAIN_PROFILES["<global>"], "<global>"), bad_ver)

    def test_constrained_sampling_validity_and_sizes(self):
        book = LawBook.from_rules_json(SEED_BOOK)
        seqs, counts = build_training_corpus(book, max_tree_size=8, max_subst_per_rule=4, max_comp_pairs=40, seed=1)
        self.assertGreater(len(seqs), 200)
        self.assertGreater(counts["book_seed"], 0)

        torch.manual_seed(0)
        model = LawProposerModel(d=32, layers=2, heads=2, max_len=64)
        hist = train_proposer(model, seqs[:200], steps=6, batch_size=32, lr=1e-3, log=lambda *_: None)
        self.assertEqual(len(hist), 2)

        # Unconditional sampling enforces exact grammar and min/max sizes
        cands = sample_laws(model, n_samples=12, min_lhs=6, max_lhs=8, min_rhs=1, max_rhs=7,
                            dom_tok="<global>", batch_size=16, seed=3)
        self.assertGreater(len(cands), 0)
        for dom, lhs, rhs, lp in cands:
            self.assertEqual(dom, "<global>")
            self.assertEqual(valid_prefix(to_tokens(lhs)), 0)
            self.assertEqual(valid_prefix(to_tokens(rhs)), 0)
            self.assertGreaterEqual(internal_count(lhs), 6)
            self.assertLessEqual(internal_count(lhs), 8)
            self.assertGreaterEqual(internal_count(rhs), 1)
            self.assertLessEqual(internal_count(rhs), 7)

        # Prompted sampling enforces RHS grammar while preserving LHS prompt
        prompts = build_lhs_prompts(book, min_size=7, max_size=8, n_prompts=4, seed=5)
        self.assertEqual(len(prompts), 4)
        pcands = sample_laws(model, n_samples=8, min_lhs=7, max_lhs=8, min_rhs=0, max_rhs=8,
                             dom_tok="<global>", batch_size=8, seed=6, lhs_prompts=prompts)
        self.assertGreater(len(pcands), 0)
        prompt_set = set(prompts)
        for dom, lhs, rhs, _ in pcands:
            self.assertIn(lhs, prompt_set)
            self.assertEqual(valid_prefix(to_tokens(rhs)), 0)
            self.assertLessEqual(internal_count(rhs), 8)

        # Beam search returns valid deterministic top-K RHS trees per prompt
        bcands = beam_search_rhs(model, prompts[:2], beam_width=3, max_rhs=7, dom_tok="<global>")
        self.assertGreater(len(bcands), 0)
        for dom, lhs, rhs, _ in bcands:
            self.assertIn(lhs, prompt_set)
            self.assertEqual(valid_prefix(to_tokens(rhs)), 0)
            self.assertLessEqual(internal_count(rhs), 7)


class StaticAndMockLeanGateTests(unittest.TestCase):
    def test_static_source_audit_rejects_sorry_admit_and_custom_axioms(self):
        self.assertEqual(audit_lean_source("theorem t : True := by trivial"), (True, ""))
        # Comment mentioning sorry is fine; real sorry token is rejected
        self.assertEqual(audit_lean_source("-- zero sorry here\ntheorem t : True := by trivial"), (True, ""))
        ok, reason = audit_lean_source("theorem t : False := by sorry")
        self.assertFalse(ok)
        self.assertIn("sorry", reason)
        ok, reason = audit_lean_source("theorem t : False := by admit")
        self.assertFalse(ok)
        self.assertIn("admit", reason)
        ok, reason = audit_lean_source("axiom magic : False\ntheorem t : False := magic")
        self.assertFalse(ok)
        self.assertIn("axiom", reason)

    def test_verifier_rejects_sorryAx_and_custom_axioms_in_audit_output(self):
        verifier = LeanLawVerifier(workers=1)
        for ax in ("sorryAx", "EML.fake_axiom"):
            with patch.object(
                verifier, "_run_lean",
                return_value=(0, f"'EML.ProposedLaws.t0' depends on axioms: [{ax}]\n"),
            ):
                res = verifier.verify_raw_source("t0", "theorem t0 : True := by trivial")
                self.assertFalse(res.accepted)
                self.assertIn(res.status, ("rejected_sorry", "rejected_axiom"))

    def test_write_module_refuses_unverified_or_sorry_entry(self):
        with tempfile.TemporaryDirectory() as td:
            bad = LawEntry(
                name="bad_law", lhs=X, rhs=Y, holds=DOMAIN_PROFILES["<global>"],
                dom_tok="<global>", lean_status="proved",
                lean_source="theorem bad_law : False := by sorry",
            )
            with self.assertRaises(ValueError):
                write_proposed_lean_module([bad], Path(td) / "ProposedLaws.lean")


@unittest.skipUnless(shutil.which(LAKE), "Lean 4 (lake) not installed")
class RealLeanKernelVerifierTests(unittest.TestCase):
    def test_real_lean_rejects_sorry_custom_axiom_and_false_law(self):
        verifier = LeanLawVerifier(lake=LAKE, workers=1, timeout=60)

        # 1. Explicit sorry rejected by static guard (and never accepted)
        r_sorry = verifier.verify_raw_source(
            "bad_sorry",
            "theorem bad_sorry (env : Env) : (Tree.var 0).eval env = (Tree.var 1).eval env := by sorry",
        )
        self.assertFalse(r_sorry.accepted)
        self.assertEqual(r_sorry.status, "rejected_sorry")

        # 2. Explicit custom axiom rejected
        r_ax = verifier.verify_raw_source(
            "bad_ax",
            "axiom cheat : ∀ env : Env, (Tree.var 0).eval env = (Tree.var 1).eval env\n"
            "theorem bad_ax (env : Env) : (Tree.var 0).eval env = (Tree.var 1).eval env := cheat env",
        )
        self.assertFalse(r_ax.accepted)
        self.assertEqual(r_ax.status, "rejected_axiom")

        # 3. False identity rejected by Lean 4 compiler
        false_lhs = EML(X, EML(Y, ONE))
        false_rhs = EML(Y, EML(X, ONE))
        batch = verifier.verify_batch([("false_0", false_lhs, false_rhs, "<global>")])
        self.assertFalse(batch["false_0"].accepted)
        self.assertEqual(batch["false_0"].status, "unprovable")

    def test_real_lean_accepts_genuine_size8_law_zero_sorry(self):
        verifier = LeanLawVerifier(lake=LAKE, workers=2, timeout=90)
        # Size-8 right-commutativity law beyond n<=6 brute force:
        # G(x, eml(x, eml(x, eml(y, 1)))) - Log(y) = G(1, eml(x, y)) - Log(eml(x, eml(y, 1)))
        # Extend one level deeper to size 8: U = eml(x, eml(y, 1)) (size 2), V = eml(x, y) (size 1), W = y (size 0)
        # Wait: exact size-8 identity:
        # LHS: eml(eml(x, eml(eml(x, eml(x, eml(x, eml(x, eml(y, 1))))), 1)), y)  (size 8)
        # RHS: eml(eml(1, eml(eml(1, eml(x, y)), 1)), eml(x, eml(x, eml(y, 1))))  (size 8)
        sub = EML(X, EML(X, EML(Y, ONE)))  # size 3
        lhs = EML(EML(X, EML(EML(X, EML(X, sub)), ONE)), Y)  # size 8
        rhs = EML(EML(ONE, EML(EML(ONE, EML(X, Y)), ONE)), sub)  # size 8
        self.assertEqual(internal_count(lhs), 8)
        self.assertEqual(internal_count(rhs), 8)

        res = verifier.verify_batch([("size8_comm", lhs, rhs, "<global>")])["size8_comm"]
        self.assertTrue(res.accepted, res.diagnostics)
        self.assertEqual(res.status, "proved")
        self.assertNotIn("sorryAx", res.axioms)
        self.assertNotIn("sorry", res.source)


class JumpingBridgeAndRustForestTests(unittest.TestCase):
    def test_jumping_compiler_optimizer_dag_and_conjugate_features(self):
        import numpy as np
        from eml.funclib import WIDE_PROBES
        from eml.jumping_bridge import (
            analyze_law_jump_motifs,
            conjugate_space_features,
            dag_eval,
            dag_stats,
            optimize_eml_tree,
        )
        from eml.lawlib import vec_eval

        # exp(Log_y(x)) = x globally -> optimizes to x
        gadget = EML(EML(Y, EML(EML(Y, X), ONE)), ONE)
        self.assertEqual(optimize_eml_tree(gadget), X)

        # Base normalization inside eml(gadget, b)
        base_y = EML(EML(Y, EML(EML(Y, X), ONE)), EML(X, ONE))
        base_1 = EML(EML(ONE, EML(EML(ONE, X), ONE)), EML(X, ONE))
        self.assertEqual(optimize_eml_tree(base_y), base_1)

        # Strip-guarded Log(exp(x)) -> x
        strip_t = EML(ONE, EML(EML(ONE, EML(X, ONE)), ONE))
        self.assertEqual(optimize_eml_tree(strip_t, assume_strip=True), X)

        # DAG sharing & exact equivalence with vec_eval
        shared = EML(EML(X, ONE), EML(X, ONE))
        st = dag_stats(shared)
        self.assertEqual(st.tree_internals, 3)
        self.assertEqual(st.dag_internals, 2)
        v_dag = dag_eval(shared, WIDE_PROBES)[0]
        v_ref = vec_eval(shared, WIDE_PROBES, np.zeros_like(WIDE_PROBES))[0]
        np.testing.assert_allclose(v_dag, v_ref, rtol=1e-12)

        # Four-space conjugate features shape & finiteness
        cf = conjugate_space_features(np.stack([WIDE_PROBES, WIDE_PROBES * 0.5]))
        self.assertEqual(cf.shape, (2, len(WIDE_PROBES), 8))
        self.assertTrue(np.isfinite(cf).all())

        info = analyze_law_jump_motifs(base_y, base_1)
        self.assertTrue(info["equal_after_global_norm"])

    def test_jsonl_candidate_decoupling_roundtrip(self):
        from eml.law_proposer import dump_candidates_jsonl, load_candidates_jsonl

        cands = [("c0", EML(X, Y), EML(Y, X), "<global>"), ("c1", EML(X, ONE), X, "<real>")]
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "cands.jsonl"
            self.assertEqual(dump_candidates_jsonl(cands, p), 2)
            loaded = load_candidates_jsonl(p)
            self.assertEqual(loaded, cands)

    def test_rust_forest_multi_probe_parent_pointers(self):
        import sys
        import numpy as np
        from eml.corpus import from_tokens, valid_prefix
        from eml.funclib import WIDE_PROBES
        from eml.lawlib import vec_eval

        rs_dir = ROOT / "eml-core-rs"
        if not (rs_dir / "target" / "release" / "libeml_core.so").exists():
            self.skipTest("eml-core-rs release build not present")
        if str(rs_dir) not in sys.path:
            sys.path.insert(0, str(rs_dir))
        import eml_core_rs as rs

        rf = rs.RustForest.build(5, WIDE_PROBES, max_per_level=500, threads=4)
        self.assertGreater(len(rf), 100)
        for row in (0, 1, 5, len(rf) // 2, len(rf) - 1):
            toks = rf.tokens(row)
            self.assertEqual(valid_prefix(toks), 0)
            v = vec_eval(from_tokens(toks), WIDE_PROBES, np.zeros_like(WIDE_PROBES))[0]
            np.testing.assert_allclose(v, rf.vals[row], rtol=1e-10, atol=1e-10)


if __name__ == "__main__":
    unittest.main()
