"""Comprehensive unit & integration tests for Step 5: MAP-Elites + Island-Model GA.

Covers:
  1. Behavioral descriptor / niche classification across all 6 families,
     all 7 size buckets (<=6, 7, 8, 9, 10, 11, 12+), and all 3 compression buckets.
  2. Strict Lean-only admission gate (refusing unverified, sorry, admit, sorryAx,
     custom axioms, and empty proof sources).
  3. Multi-island partitioning, cross-niche parent selection, niche-balanced replay,
     and periodic cross-island migration.
  4. Cross-niche subtree crossover, structural motif mutation (size -> size + 1..2
     without trivial 1-step substitution wrappers), and neural-guided completion.
  5. End-to-end mocked evolution loop (saving archive.json + evolution_summary.json)
     and a real Lean 4 kernel smoke test.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import random
import shutil
import sys
import tempfile
import unittest

import torch

_THIS_DIR = Path(__file__).resolve().parent
_REPO_ROOT = _THIS_DIR.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from eml.certify_laws import LAKE  # noqa: E402
from eml.corpus import to_tokens, valid_prefix  # noqa: E402
from eml.law_proposer import (  # noqa: E402
    DOMAIN_PROFILES,
    LawBook,
    LawEntry,
    LawProposerModel,
    LeanLawVerifier,
    LeanVerificationResult,
    is_substitution_instance,
    peel_common_contexts,
    render_law_theorem,
)
from eml.tree import EML, Leaf, Node, internal_count, one, var  # noqa: E402

from map_elites_laws.archive import (  # noqa: E402
    COMPRESSION_BUCKETS,
    FAMILIES,
    REACHABLE_NICHES,
    SIZE_BUCKETS,
    MapElitesArchive,
    classify_compression_bucket,
    classify_family,
    classify_law,
    classify_size_bucket,
    compute_quality_score,
)
from map_elites_laws.evolve import (  # noqa: E402
    EvolutionConfig,
    MapElitesIslandEvolver,
    run_evolution,
)
from map_elites_laws.operators import (  # noqa: E402
    NeuralEvolutionaryProposer,
    cross_niche_algebraic_crossover,
    cross_niche_subtree_crossover_lhs,
    is_trivial_wrapper_of,
    is_valid_tree,
    structural_motif_mutate_law,
    structural_motif_mutate_lhs,
)

SEED_BOOK = _REPO_ROOT / "laws" / "rules_n6_xy.json"
ONE, X, Y = one(), var("x"), var("y")


def _chain_tree(n: int, base: Node = X) -> Node:
    """Build a valid EML tree with exactly ``n`` internal nodes."""
    t = base
    for _ in range(n):
        t = EML(t, ONE)
    return t


def _valid_receipt(name: str, lhs: Node, rhs: Node, dom_tok: str = "<global>") -> LeanVerificationResult:
    holds = DOMAIN_PROFILES[dom_tok]
    src, desc = render_law_theorem(name, lhs, rhs, holds)
    return LeanVerificationResult(
        name=name,
        status="proved",
        accepted=True,
        dom_tok=dom_tok,
        holds=holds,
        domain_desc=desc,
        axioms=("propext", "Classical.choice", "Quot.sound"),
        source=src,
        source_sha256=hashlib.sha256(src.encode()).hexdigest(),
    )


class NicheClassificationTests(unittest.TestCase):
    def test_size_buckets_cover_all_targets_including_12_plus(self):
        expected = {
            0: "<=6",
            4: "<=6",
            6: "<=6",
            7: "7",
            8: "8",
            9: "9",
            10: "10",
            11: "11",
            12: "12+",
            13: "12+",
            18: "12+",
        }
        for sz, bucket in expected.items():
            self.assertEqual(classify_size_bucket(sz), bucket)
            self.assertIn(bucket, SIZE_BUCKETS)

    def test_compression_buckets(self):
        t5 = _chain_tree(5, X)
        t4 = _chain_tree(4, X)
        t3 = _chain_tree(3, X)
        self.assertEqual(classify_compression_bucket(t5, t3), "exact_reduction")
        self.assertEqual(classify_compression_bucket(t5, t4), "mild_reduction")
        self.assertEqual(classify_compression_bucket(t5, t5), "balanced")
        for b in COMPRESSION_BUCKETS:
            self.assertIn(b, ("exact_reduction", "mild_reduction", "balanced"))

    def test_all_six_algebraic_families(self):
        book = LawBook.from_rules_json(SEED_BOOK)
        by_name = {e.name: e for e in book.seed_entries}

        # 1. compression: |lhs| > |rhs| (law_1: 4 -> 0, exact_reduction)
        l1 = by_name["law_1"]
        d1 = classify_law(l1.lhs, l1.rhs, l1.dom_tok)
        self.assertEqual(d1.family, "compression")
        self.assertEqual(d1.compression_bucket, "exact_reduction")
        self.assertEqual(d1.size_bucket, "<=6")

        # Mild compression (size 8 -> size 7)
        d_mild = classify_law(_chain_tree(8, X), _chain_tree(7, Y), "<global>")
        self.assertEqual(d_mild.family, "compression")
        self.assertEqual(d_mild.compression_bucket, "mild_reduction")
        self.assertEqual(d_mild.size_bucket, "8")

        # 2. exp_log_cancel: law_2 (global gauge cancellation)
        l2 = by_name["law_2"]
        d2 = classify_law(l2.lhs, l2.rhs, l2.dom_tok)
        self.assertEqual(d2.family, "exp_log_cancel")
        self.assertEqual(d2.compression_bucket, "balanced")

        # 3. right_commutativity: law_10 & genuine size-8 right-commutativity law
        l10 = by_name["law_10"]
        d10 = classify_law(l10.lhs, l10.rhs, l10.dom_tok)
        self.assertEqual(d10.family, "right_commutativity")

        sub = EML(X, EML(X, EML(Y, ONE)))  # size 3
        lhs8 = EML(EML(X, EML(EML(X, EML(X, sub)), ONE)), Y)  # size 8
        rhs8 = EML(EML(ONE, EML(EML(ONE, EML(X, Y)), ONE)), sub)  # size 8
        d8 = classify_law(lhs8, rhs8, "<global>")
        self.assertEqual(d8.family, "right_commutativity")
        self.assertEqual(d8.size_bucket, "8")
        self.assertEqual(d8.compression_bucket, "balanced")

        # 4. nested_swap: law_17 and law_32
        l17 = by_name["law_17"]
        self.assertEqual(classify_family(l17.lhs, l17.rhs, l17.dom_tok), "nested_swap")
        l32 = by_name["law_32"]
        self.assertEqual(classify_family(l32.lhs, l32.rhs, l32.dom_tok), "nested_swap")

        # 5. domain_guarded: <strip>, <real>, <pos_real> (when balanced)
        for dom in ("<strip>", "<real>", "<pos_real>"):
            dg = classify_law(_chain_tree(9, X), _chain_tree(9, Y), dom)
            self.assertEqual(dg.family, "domain_guarded")
            self.assertEqual(dg.size_bucket, "9")

        # 6. general_global: global balanced law not matching specialized motifs
        gg_lhs = _chain_tree(12, X)
        gg_rhs = _chain_tree(12, Y)
        dg_glob = classify_law(gg_lhs, gg_rhs, "<global>")
        self.assertEqual(dg_glob.family, "general_global")
        self.assertEqual(dg_glob.size_bucket, "12+")
        self.assertIn(dg_glob.niche, REACHABLE_NICHES)

    def test_seed_116_baseline_grid_populates_diverse_families(self):
        book = LawBook.from_rules_json(SEED_BOOK)
        archive = MapElitesArchive.from_law_book(book, n_islands=6)
        st = archive.stats()

        self.assertEqual(st["seed_laws"], 116)
        self.assertEqual(st["lean_accepted_evolved_laws"], 0)
        self.assertGreaterEqual(st["occupied_niches"], 5)
        self.assertGreater(st["coverage"], 0.0)
        self.assertGreater(st["qd_score"], 0.0)
        # Seed book populates compression, exp_log_cancel, right_commutativity, nested_swap, domain_guarded
        for fam in ("compression", "exp_log_cancel", "right_commutativity", "nested_swap", "domain_guarded"):
            self.assertGreater(st["family_counts"][fam], 0, f"Expected seed laws in family {fam}")
            self.assertLessEqual(st["max_size_per_family"][fam], 6)


class StrictLeanAdmissionTests(unittest.TestCase):
    def setUp(self):
        self.book = LawBook.from_rules_json(SEED_BOOK)
        self.archive = MapElitesArchive.from_law_book(self.book, n_islands=6)
        self.lhs = _chain_tree(8, X)
        self.rhs = _chain_tree(8, Y)
        self.entry = LawEntry(
            name="test_cand_8",
            lhs=self.lhs,
            rhs=self.rhs,
            holds=DOMAIN_PROFILES["<global>"],
            dom_tok="<global>",
            origin="evolved",
            round_found=1,
        )

    def test_refuses_unverified_rejected_result(self):
        bad = LeanVerificationResult(name="test_cand_8", status="unprovable", accepted=False, reason="unprovable")
        with self.assertRaises(ValueError):
            self.archive.admit(self.entry, bad)
        self.assertEqual(self.archive.stats()["lean_accepted_evolved_laws"], 0)

    def test_refuses_sorry_and_admit_in_source_even_if_accepted_flag_forged(self):
        for bad_kw in ("sorry", "admit", "sorryAx"):
            forged = LeanVerificationResult(
                name="test_cand_8",
                status="proved",
                accepted=True,
                dom_tok="<global>",
                holds=DOMAIN_PROFILES["<global>"],
                axioms=("propext",),
                source=f"theorem test_cand_8 : True := by {bad_kw}",
                source_sha256="deadbeef",
            )
            with self.assertRaises(ValueError, msg=f"Should reject {bad_kw}"):
                self.archive.admit(self.entry, forged)

    def test_refuses_sorryAx_and_custom_axiom(self):
        forged_sorry_ax = LeanVerificationResult(
            name="test_cand_8",
            status="proved",
            accepted=True,
            dom_tok="<global>",
            holds=DOMAIN_PROFILES["<global>"],
            axioms=("propext", "sorryAx"),
            source="theorem test_cand_8 : True := by trivial",
            source_sha256="deadbeef",
        )
        with self.assertRaises(ValueError):
            self.archive.admit(self.entry, forged_sorry_ax)

        forged_custom_ax = LeanVerificationResult(
            name="test_cand_8",
            status="proved",
            accepted=True,
            dom_tok="<global>",
            holds=DOMAIN_PROFILES["<global>"],
            axioms=("propext", "EML.fake_cheat"),
            source="theorem test_cand_8 : True := by trivial",
            source_sha256="deadbeef",
        )
        with self.assertRaises(ValueError):
            self.archive.admit(self.entry, forged_custom_ax)

        forged_axiom_decl = LeanVerificationResult(
            name="test_cand_8",
            status="proved",
            accepted=True,
            dom_tok="<global>",
            holds=DOMAIN_PROFILES["<global>"],
            axioms=("propext",),
            source="axiom cheat : False\ntheorem test_cand_8 : True := by trivial",
            source_sha256="deadbeef",
        )
        with self.assertRaises(ValueError):
            self.archive.admit(self.entry, forged_axiom_decl)

    def test_refuses_empty_source_and_non_seed_in_seed_loader(self):
        empty_src = LeanVerificationResult(
            name="test_cand_8",
            status="proved",
            accepted=True,
            dom_tok="<global>",
            holds=DOMAIN_PROFILES["<global>"],
            axioms=("propext",),
            source="",
            source_sha256="",
        )
        with self.assertRaises(ValueError):
            self.archive.admit(self.entry, empty_src)

        with self.assertRaises(ValueError):
            self.archive.seed_from_entries([self.entry])

    def test_admits_clean_lean_verified_law_and_updates_niche_metrics(self):
        sub = EML(X, EML(X, EML(Y, ONE)))  # size 3
        lhs8 = EML(EML(X, EML(EML(X, EML(X, sub)), ONE)), Y)
        rhs8 = EML(EML(ONE, EML(EML(ONE, EML(X, Y)), ONE)), sub)
        entry = LawEntry(
            name="verified_size8_rc",
            lhs=lhs8,
            rhs=rhs8,
            holds=DOMAIN_PROFILES["<global>"],
            dom_tok="<global>",
            origin="map_elites_test",
            round_found=1,
        )
        receipt = _valid_receipt("verified_size8_rc", lhs8, rhs8, "<global>")
        before_cov = self.archive.coverage()
        adm = self.archive.admit(entry, receipt, generation=1, operator="test")
        self.assertTrue(adm.admitted)
        self.assertTrue(adm.is_new_niche)
        self.assertEqual(adm.niche, ("right_commutativity", "balanced", "8"))
        self.assertGreater(self.archive.coverage(), before_cov)
        st = self.archive.stats()
        self.assertEqual(st["lean_accepted_evolved_laws"], 1)
        self.assertEqual(st["max_size_per_family"]["right_commutativity"], 8)

        # Duplicate admission is safely ignored (not double-counted)
        adm_dup = self.archive.admit(entry, receipt, generation=2, operator="test")
        self.assertFalse(adm_dup.admitted)
        self.assertTrue(adm_dup.duplicate)
        self.assertEqual(self.archive.stats()["lean_accepted_evolved_laws"], 1)


class IslandMigrationAndSelectionTests(unittest.TestCase):
    def test_cross_niche_parent_selection_and_migration(self):
        book = LawBook.from_rules_json(SEED_BOOK)
        archive = MapElitesArchive.from_law_book(book, n_islands=6)
        rng = random.Random(7)

        # Admit a high-quality size-10 law on island 0 to verify it migrates to island 1
        lhs10 = _chain_tree(10, X)
        rhs7 = _chain_tree(7, Y)
        entry10 = LawEntry(
            name="mig_star_10",
            lhs=lhs10,
            rhs=rhs7,
            holds=DOMAIN_PROFILES["<global>"],
            dom_tok="<global>",
            origin="map_elites_evolved",
            round_found=1,
        )
        receipt = _valid_receipt("mig_star_10", lhs10, rhs7, "<global>")
        archive.admit(entry10, receipt, island_id=0, generation=1, operator="test")
        self.assertIn(("compression", "exact_reduction", "10"), archive.islands[0].grid)
        self.assertNotIn(("compression", "exact_reduction", "10"), archive.islands[1].grid)

        # Cross-niche parent selection pairs different families/islands
        pairs = archive.select_cross_niche_parents(20, rng)
        self.assertEqual(len(pairs), 20)
        diff_fam_count = sum(1 for a, b in pairs if a.descriptor.family != b.descriptor.family)
        diff_isl_count = sum(1 for a, b in pairs if a.island_id != b.island_id)
        self.assertEqual(diff_fam_count, 20)
        self.assertGreater(diff_isl_count, 10)

        # Ring migration pushes island 0's star elite onto island 1
        events = archive.migrate(generation=1, migrants_per_island=2, topology="ring", rng=rng)
        self.assertGreater(len(events), 0)
        self.assertIn(("compression", "exact_reduction", "10"), archive.islands[1].grid)
        self.assertGreater(archive.islands[0].migrants_sent, 0)
        self.assertGreater(archive.islands[1].migrants_received, 0)

        # Niche-balanced replay includes laws across multiple distinct families
        replay = archive.sample_niche_balanced_replay(30, rng)
        self.assertEqual(len(replay), 30)
        replay_fams = {classify_law(e.lhs, e.rhs, e.dom_tok).family for e in replay}
        self.assertGreaterEqual(len(replay_fams), 4)


class OperatorsTests(unittest.TestCase):
    def setUp(self):
        self.book = LawBook.from_rules_json(SEED_BOOK)
        self.archive = MapElitesArchive.from_law_book(self.book, n_islands=6)
        self.rng = random.Random(123)

    def test_cross_niche_subtree_crossover_grammar_and_size(self):
        pairs = self.archive.select_cross_niche_parents(12, self.rng)
        total_prompts = 0
        for p1, p2 in pairs:
            self.assertNotEqual(p1.descriptor.family, p2.descriptor.family)
            prompts = cross_niche_subtree_crossover_lhs(
                p1, p2, self.rng, target_min_size=7, target_max_size=12, n_children=2
            )
            for ps in prompts:
                total_prompts += 1
                self.assertTrue(is_valid_tree(ps.lhs))
                self.assertEqual(valid_prefix(to_tokens(ps.lhs)), 0)
                sz = internal_count(ps.lhs)
                self.assertGreaterEqual(sz, 7)
                self.assertLessEqual(sz, 12)
                self.assertEqual(len(ps.source_niches), 2)
        self.assertGreater(total_prompts, 6)

    def test_cross_niche_algebraic_crossover_avoids_trivial_wrappers(self):
        pairs = self.archive.select_cross_niche_parents(25, self.rng)
        produced = []
        for p1, p2 in pairs:
            cands = cross_niche_algebraic_crossover(
                p1, p2, self.rng, target_min_size=7, target_max_size=12, max_candidates=3
            )
            for c in cands:
                self.assertTrue(is_valid_tree(c.lhs))
                self.assertTrue(is_valid_tree(c.rhs))
                self.assertFalse(is_trivial_wrapper_of(c.lhs, c.rhs, [p1.entry, p2.entry]))
                self.assertFalse(is_substitution_instance(c.lhs, c.rhs, p1.entry.lhs, p1.entry.rhs))
                self.assertFalse(is_substitution_instance(c.lhs, c.rhs, p2.entry.lhs, p2.entry.rhs))
                produced.append(c)
        self.assertGreater(len(produced), 0)

    def test_structural_motif_mutation_pushes_size_plus_1_to_2_and_no_trivial_wrappers(self):
        # Test LHS growth chain from size 6 -> 12+
        t = self.book.seed_entries[17].lhs  # size 6
        self.assertEqual(internal_count(t), 6)
        cur = t
        while internal_count(cur) < 12:
            prev_sz = internal_count(cur)
            nxt = structural_motif_mutate_lhs(cur, self.rng, delta_choices=(1, 2), max_size=14)
            self.assertTrue(is_valid_tree(nxt))
            self.assertGreaterEqual(internal_count(nxt), prev_sz + 1)
            self.assertLessEqual(internal_count(nxt), prev_sz + 2)
            cur = nxt
        self.assertGreaterEqual(internal_count(cur), 12)

        # Test law mutation avoids 1-step substitution and outer congruence wrappers
        all_entries = [c.entry for c in self.archive.all_cells]
        mut_count = 0
        for cell in list(self.archive.grid.values()):
            cands = structural_motif_mutate_law(cell, all_entries, self.rng, max_size=12)
            for c in cands:
                mut_count += 1
                self.assertTrue(is_valid_tree(c.lhs))
                self.assertTrue(is_valid_tree(c.rhs))
                p_max = max(internal_count(cell.entry.lhs), internal_count(cell.entry.rhs))
                c_max = max(internal_count(c.lhs), internal_count(c.rhs))
                self.assertGreaterEqual(c_max, p_max + 1)
                self.assertLessEqual(c_max, p_max + 2)
                self.assertFalse(is_trivial_wrapper_of(c.lhs, c.rhs, [cell.entry]))
                # Ensure outer congruence peeling doesn't collapse to parent
                for cl, cr in peel_common_contexts(c.lhs, c.rhs):
                    self.assertFalse(is_substitution_instance(cl, cr, cell.entry.lhs, cell.entry.rhs))
        self.assertGreater(mut_count, 0)

    def test_neural_guided_proposer_hooks_beam_and_sample_laws(self):
        torch.manual_seed(0)
        model = LawProposerModel(d=32, layers=2, heads=2, max_len=96)
        proposer = NeuralEvolutionaryProposer(model, self.archive)
        cands = proposer.generate_offspring(
            generation=0,
            rng=self.rng,
            n_crossover_pairs=4,
            n_mutation_parents=4,
            n_uncond_samples=8,
            beam_width=2,
            samples_per_prompt=1,
            min_size=7,
            max_size=9,
        )
        self.assertGreater(len(cands), 0)
        ops = {c.operator for c in cands}
        self.assertTrue(any("neural_beam" in op for op in ops), f"Missing beam operator in {ops}")
        self.assertTrue(any("neural_sample" in op for op in ops), f"Missing prompted sample operator in {ops}")
        self.assertTrue(any("neural_uncond_sample" in op for op in ops), f"Missing uncond operator in {ops}")
        for c in cands:
            self.assertTrue(is_valid_tree(c.lhs))
            self.assertTrue(is_valid_tree(c.rhs))


class EndToEndMockedEvolutionTests(unittest.TestCase):
    def test_end_to_end_mocked_evolution_saves_json_and_grows_coverage(self):
        """Full 2-generation evolution loop with mocked Lean verifier accepting a subset
        of candidates and rejecting the rest; verifies Lean-only gate, migration, replay
        fine-tuning, and JSON output artifacts."""

        class SelectiveMockVerifier(LeanLawVerifier):
            def __init__(self):
                super().__init__(workers=1)
                self.calls = 0

            def verify_batch(self, candidates, try_global_first=True):
                self.calls += 1
                results = {}
                for idx, (cname, lhs, rhs, dom_tok) in enumerate(candidates):
                    # Accept the first 3 candidates per generation with clean Lean receipts;
                    # reject all others as unprovable.
                    if idx < 3:
                        results[cname] = _valid_receipt(cname, lhs, rhs, dom_tok)
                    else:
                        results[cname] = LeanVerificationResult(
                            name=cname,
                            status="unprovable",
                            accepted=False,
                            dom_tok=dom_tok,
                            holds=DOMAIN_PROFILES[dom_tok],
                            reason="unprovable",
                        )
                return results

        verifier = SelectiveMockVerifier()
        cfg = EvolutionConfig(
            generations=2,
            n_islands=6,
            migration_interval=1,
            migrants_per_island=2,
            d_model=32,
            layers=2,
            heads=2,
            max_len=96,
            init_train_steps=6,
            finetune_steps=4,
            batch_size=16,
            replay_buffer_size=32,
            min_size=7,
            max_size=10,
            n_crossover_pairs=4,
            n_mutation_parents=4,
            n_uncond_samples=8,
            beam_width=2,
            samples_per_prompt=1,
            max_lean_per_gen=12,
            seed=11,
        )
        with tempfile.TemporaryDirectory() as td:
            out_dir = Path(td)
            archive, summary = run_evolution(
                seed_book_path=SEED_BOOK,
                out_dir=out_dir,
                config=cfg,
                verifier=verifier,
                log=lambda *_: None,
            )

            self.assertEqual(verifier.calls, 2)
            self.assertGreater(summary["total_new_lean_accepted_laws"], 0)
            self.assertGreater(
                summary["final_stats"]["occupied_niches"],
                summary["initial_stats"]["occupied_niches"],
            )
            self.assertGreater(summary["final_stats"]["migrations_total"], 0)

            archive_json = out_dir / "archive.json"
            summary_json = out_dir / "evolution_summary.json"
            self.assertTrue(archive_json.exists())
            self.assertTrue(summary_json.exists())

            loaded_arch = json.loads(archive_json.read_text())
            loaded_sum = json.loads(summary_json.read_text())
            self.assertIn("elites", loaded_arch)
            self.assertIn("evolved_laws", loaded_arch)
            self.assertEqual(len(loaded_arch["evolved_laws"]), summary["total_new_lean_accepted_laws"])
            self.assertEqual(len(loaded_sum["generations"]), 2)
            # Every evolved law in archive.json must be Lean-proved with zero sorryAx
            for rec in loaded_arch["evolved_laws"]:
                self.assertEqual(rec["lean_status"], "proved")
                self.assertNotIn("sorryAx", rec["lean_axioms"])


@unittest.skipUnless(shutil.which(LAKE), "Lean 4 (lake) not installed")
class RealLeanSmokeTests(unittest.TestCase):
    def test_real_lean_sole_arbiter_and_mini_evolution_smoke(self):
        """Real Lean 4 kernel smoke test:
          1. Verifies a genuine size-8 right-commutativity law is accepted (zero sorry,
             standard axioms) and admitted to the MAP-Elites archive at size bucket '8'.
          2. Verifies a false law and a sorry-tainted snippet are strictly rejected by
             Lean 4 and refused by MapElitesArchive.
          3. Runs a real-Lean 1-generation mini MAP-Elites evolution cycle end-to-end.
        """
        verifier = LeanLawVerifier(lake=LAKE, workers=2, timeout=90, shard_size=8)
        book = LawBook.from_rules_json(SEED_BOOK)
        archive = MapElitesArchive.from_law_book(book, n_islands=6)

        # Genuine size-8 right-commutativity law beyond n<=6 brute force
        sub = EML(X, EML(X, EML(Y, ONE)))  # size 3
        lhs8 = EML(EML(X, EML(EML(X, EML(X, sub)), ONE)), Y)  # size 8
        rhs8 = EML(EML(ONE, EML(EML(ONE, EML(X, Y)), ONE)), sub)  # size 8
        false_lhs = EML(EML(X, Y), _chain_tree(5, X))  # size 7
        false_rhs = EML(EML(Y, X), _chain_tree(5, Y))  # size 7

        verdicts = verifier.verify_batch(
            [
                ("smoke_size8_rc", lhs8, rhs8, "<global>"),
                ("smoke_false_7", false_lhs, false_rhs, "<global>"),
            ],
            try_global_first=True,
        )

        # Real Lean 4 accepts the genuine size-8 law
        res_ok = verdicts["smoke_size8_rc"]
        self.assertTrue(res_ok.accepted, res_ok.diagnostics)
        self.assertEqual(res_ok.status, "proved")
        self.assertNotIn("sorryAx", res_ok.axioms)

        entry8 = LawEntry(
            name="smoke_size8_rc",
            lhs=lhs8,
            rhs=rhs8,
            holds=res_ok.holds,
            dom_tok=res_ok.dom_tok,
            origin="map_elites_smoke",
            round_found=0,
        )
        self.assertTrue(book.add_verified_law(entry8, res_ok))
        adm = archive.admit(entry8, res_ok, generation=0, operator="real_lean_smoke")
        self.assertTrue(adm.admitted)
        self.assertEqual(adm.niche, ("right_commutativity", "balanced", "8"))
        self.assertEqual(archive.stats()["max_size_per_family"]["right_commutativity"], 8)

        # Real Lean 4 rejects the false size-7 law, and archive strictly refuses it
        res_false = verdicts["smoke_false_7"]
        self.assertFalse(res_false.accepted)
        false_entry = LawEntry(
            name="smoke_false_7",
            lhs=false_lhs,
            rhs=false_rhs,
            holds=DOMAIN_PROFILES["<global>"],
            dom_tok="<global>",
            origin="map_elites_smoke",
            round_found=0,
        )
        with self.assertRaises(ValueError):
            archive.admit(false_entry, res_false)

        # Real Lean 4 rejects sorry snippet
        res_sorry = verifier.verify_raw_source(
            "smoke_sorry",
            "theorem smoke_sorry (env : Env) : (Tree.var 0).eval env = (Tree.var 1).eval env := by sorry",
        )
        self.assertFalse(res_sorry.accepted)
        with self.assertRaises(ValueError):
            archive.admit(false_entry, res_sorry)

        # Mini 1-generation real-Lean evolution smoke test (small Lean budget for fast CI)
        cfg = EvolutionConfig(
            generations=1,
            n_islands=6,
            migration_interval=1,
            migrants_per_island=1,
            d_model=32,
            layers=2,
            heads=2,
            max_len=96,
            init_train_steps=8,
            finetune_steps=4,
            batch_size=16,
            replay_buffer_size=24,
            min_size=7,
            max_size=8,
            n_crossover_pairs=3,
            n_mutation_parents=3,
            n_uncond_samples=4,
            beam_width=1,
            samples_per_prompt=1,
            max_lean_per_gen=4,
            lean_workers=2,
            lean_shard=4,
            lean_timeout=60,
            seed=99,
        )
        evolver = MapElitesIslandEvolver(
            book=book,
            verifier=verifier,
            config=cfg,
            archive=archive,
            log=lambda *_: None,
        )
        summary = evolver.run()
        self.assertEqual(len(summary["generations"]), 1)
        self.assertGreater(summary["generations"][0]["lean_checked"], 0)
        self.assertGreater(summary["final_stats"]["migrations_total"], 0)


if __name__ == "__main__":
    unittest.main()
