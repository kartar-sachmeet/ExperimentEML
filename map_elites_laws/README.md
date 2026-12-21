# Step 5: MAP-Elites + Island-Model GA for ExperimentEML Laws

Quality-Diversity (MAP-Elites) and Island-Model Genetic Algorithm for evolving ExperimentEML algebraic laws across diverse behavioral niches and deeper tree sizes (`n = 7, 8, 9, 10, 11, 12+`), with **Lean 4** (`eml.law_proposer.LeanLawVerifier`) as the **sole arbiter of truth and admission**.

## Trust Boundary

- Neural proposals (`LawProposerModel`), cross-niche subtree crossover, and structural motif mutation generate candidate laws only.
- `LawBook.novelty_rejection_reason` filters reflexivity, duplicates, outer congruence wrappers, and 1-step substitution instances purely syntactically.
- **ONLY** candidates with `LeanVerificationResult(accepted=True, status="proved")`, zero `sorry`/`admit`/`sorryAx`, and standard Lean axioms (`{propext, Classical.choice, Quot.sound}`) can enter `MapElitesArchive` or `LawBook`. Unverified or tainted entries raise `ValueError`.
- The baseline grid is initialized strictly from the 116-rule seed book (`laws/rules_n6_xy.json`) tagged `origin="seed_116"`.

## Architecture

- [`archive.py`](archive.py) — Behavioral descriptor & niche grid `(family, compression_bucket, size_bucket)`, multi-island partitioning (`Island`), periodic cross-island migration (`MapElitesArchive.migrate`), strict Lean-only admission gate (`validate_lean_admission` / `MapElitesArchive.admit`), coverage & QD-score tracking, niche-balanced replay sampling, and JSON serialization.
  - **Families**: `compression` (`|lhs| > |rhs|`), `exp_log_cancel`, `right_commutativity`, `nested_swap`, `domain_guarded` (`<strip>`, `<real>`, `<pos_real>`), `general_global`.
  - **Compression buckets**: `exact_reduction` (`|lhs| - |rhs| >= 2`), `mild_reduction` (`1`), `balanced` (`0`).
  - **Size buckets**: `<=6`, `7`, `8`, `9`, `10`, `11`, `12+` (`max(|lhs|, |rhs|)`).
- [`operators.py`](operators.py) — Variation operators:
  - Cross-niche / cross-island subtree crossover (`cross_niche_subtree_crossover_lhs`, `cross_niche_algebraic_crossover`) between parents from different families/islands.
  - Structural motif mutation (`structural_motif_mutate_lhs`, `structural_motif_mutate_law`) pushing `size -> size + 1..2` without trivial 1-step substitution or outer congruence wrappers.
  - Neural-guided completion (`neural_complete_prompts`, `NeuralEvolutionaryProposer`) conditioning `LawProposerModel` via `beam_search_rhs` and `sample_laws` on crossed/mutated LHS prompts plus multi-domain unconditional sampling.
- [`evolve.py`](evolve.py) — Full MAP-Elites + Island GA loop (`MapElitesIslandEvolver`, `run_evolution`) with progressive size targets (`7 -> 12+`), niche-balanced replay fine-tuning, diversity-prioritized Lean 4 batching, periodic migration, and CLI saving `archive.json` and `evolution_summary.json`.
- [`test_map_elites.py`](test_map_elites.py) — Comprehensive `unittest` suite including mocked end-to-end and real Lean 4 kernel smoke tests.

## Running Evolution

```bash
/home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/.venv/bin/python \
  /home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/map_elites_laws/evolve.py \
  --generations 4 \
  --min-size 7 \
  --max-size 12 \
  --out-dir /home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/map_elites_laws/output
```

Outputs saved to `--out-dir`:
- `archive.json` — Full MAP-Elites grid, elite metadata, Lean receipts, niche counts, island stats, and migration log.
- `evolution_summary.json` — Per-generation metrics, coverage progression, QD-score, max size reached per family, and sample Lean-accepted laws.

## Running Tests

```bash
/home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/.venv/bin/python -m unittest discover \
  -s /home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/map_elites_laws -v
```
