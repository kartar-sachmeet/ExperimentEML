# Track B · Staircase collapse from strictly smaller EML laws

29 December 2026 · [Results and rule names](FSQ_TRACK_B_EGRAPH.json) · [Runner](../../experiments/fsq_discovery_experiment/track_b_egraph/run.py) · [Tests](../../tests/test_fsq_track_b_egraph.py)

**At slack 2 the combined policy derives 21 of 116 recorded n = 6 goals and 333 of 1,475 n = 7 goals.** The guarded flat baseline derives 0 and 41 respectively. All 41 flat successes remain derivable, giving 292 additional n = 7 root equalities. Four of the 333 lack a full congruence derivation. Counting only derivations strong enough for the target's rewrite class gives **329**, a gain of **288**.

## Rule admission

| Rulebook | Congruent | Root or Exp only | Fail | Unknown | Accepted |
|---|---:|---:|---:|---:|---:|
| n = 6 | 96 | 20 | 0 | 0 | 116 |
| n = 7 | 1,239 | 198 | 35 | 3 | 1,437 |

[Python classification](../../experiments/fsq_discovery_experiment/track_b_egraph/classify.py) calls `verify_law_fsq_and_jet(use_scaled=True, mp_confirm_samples=2)` on the branch-free audit panel of 10 fixed, 96 seeded wide and 16 mixed probes (seed 20261229). Acceptance requires a passing projection verdict. Congruent rules also pass the log check. Restricted rules require a confirmed nonzero integer turn in the log counterexample. The jet verdict is diagnostic. Per-name classifications are in [labels6](../../experiments/fsq_discovery_experiment/track_b_egraph/labels6.json) and [labels7](../../experiments/fsq_discovery_experiment/track_b_egraph/labels7.json).

The 38 failed or uncertain rules remain in the target sweep and have no executable staircase directions. All 38 are size seven, so none could help derive a smaller target. They count separately from successful derivations. The staircase residual columns use accepted goals only. Both staircase arms ask the same root questions, including restricted targets.

## Strictly smaller premises

| n | Slack | Premises | Derived at root | Derived at required strength | Remaining at required strength | Wilkie remaining | Seconds |
|---|---:|---|---:|---:|---:|---:|---:|
| 6 | 1 | Flat guarded | 0 | 0 | 116 | — | 0.078 |
| 6 | 1 | Congruent | 13 | 13 | 103 | — | 0.046 |
| 6 | 1 | Both | 21 | 21 | 95 | — | 0.046 |
| 6 | 2 | Flat guarded | 0 | 0 | 116 | — | 0.226 |
| 6 | 2 | Congruent | 13 | 13 | 103 | — | 0.092 |
| 6 | 2 | Both | 21 | 21 | 95 | — | 0.087 |
| 7 | 1 | Flat guarded | 0 | 0 | 1,475 | 373 | 10.590 |
| 7 | 1 | Congruent | 228 | 228 | 1,209 | 190 | 2.647 |
| 7 | 1 | Both | 307 | 305 | 1,132 | 123 | 3.383 |
| 7 | 2 | Flat guarded | 41 | 41 | 1,434 | 373 | 48.168 |
| 7 | 2 | Congruent | 263 | 263 | 1,174 | 184 | 8.330 |
| 7 | 2 | Both | 333 | 329 | 1,108 | 123 | 13.483 |

The combined policy adds 8 root derivations at n = 6 and 79 / 70 at n = 7 over congruent-only premises. At slack 1, `law7_636` and `law7_637` have only projection proofs. Slack 2 adds `law7_1227` and `law7_1237` to that list. Keep these laws when full congruence is required. Conversely, a stronger two-sorted derivation never upgrades a restricted FSQ label.

**Wilkie cohort.** We intersect by exact name with [the original 373 candidates](../../experiments/exp8_laws_n7_xy_summary.json), comprising 319 congruent and 54 restricted laws. All pass FSQ admission. Guarded flat leaves all 373 unresolved. Congruent-only derives 183 / 189. Both policies together derive 250 and leave the same 123 names at both slacks. No projection-only shortfall affects this cohort. This tracks the historical cohort under changed semantics. It does not transfer Lean proofs or establish independence.

## What the engine checks

- Each target gets a fresh graph with strictly smaller left-hand sides from its own book, using the frontier's `below` experiment. The term cap is the larger side's internal count plus slack. Runs use 16 threads, 80 iterations, 200,000 nodes, 3,000,000 matches, a final whole-graph pass and no clock cutoff. All 9,546 jobs saturated within the caps. All three full n = 7 slack-2 arms together took 69.981 seconds of engine time.
- Flat runs retain the frontier's phase-aware probes, recorded strata and Lean-region guards with unwinding disabled. Staircase runs use FSQ for rule classification and **two-sorted Tree.evalR for Rust instances**, matching `ruler.staircase_probe_arrays()` (10 fixed + 24 wide, seed 20261224). Rust carries the Sheet log explicitly and uses principal Log on Flat. It does not recompile each substitution as a scaled Q DAG. These are empirical guard checks, not universal FSQ proofs.
- Sheet sites need no branch guard. The bridge retains the unmatched Flat-site checks of `ruler.proves_staircase_flat_sites`. Undischargeable sites disable directions. Other such sites require nonzero inner projections. Of the 17 smaller n = 6 premises, 12 congruent and 3 restricted are executable. Of 115 smaller n = 7 premises, 80 and 19 are executable. The flat-to-staircase comparison changes semantics, probes and rule admission together.
- The Rust fork maintains full and projected union-find partitions. A restricted match needs a goal or a live left edge. Only projected classes link. Parent keys use projected left and full right IDs. Matching enumerates left alternatives while repeated variables still join on full IDs. Thus a shared node can change on the left without changing the Log input. Full unions also link projections.
- **Zero unsound merges** across all final jobs. The engine checks direct instances and rebuild unions and aborts on a conflicting union. The projection test requires agreement within `1e-8 * (1 + |rhs|)` on all jointly evaluable probes, with at least three and half the panel evaluable. Full staircase merges check log agreement too. An exploratory rebuild on `law7_696` and `law7_710` exposed inconsistent handling of zero and a residual near 4.44e-16. Both are outside the Flat Log domain under ruler's 1e-12 threshold. Direct full rewrites at a pole require two exact zeros. Rebuild requires matching definedness. The final run includes both cases.
- Python parity covers `law_0` through `law_16` at both slacks across all three arms, **102/102** derivability decisions and **17/17** fresh FSQ classifications. For these targets the only smaller restricted rule is `law_6`. The Python reference embeds it under a left edge with fresh right variable z. Separate tests cover direct root use, forbidden right use, a shared child and the scaled `law_21` counterexample.

The counts are exact for this bounded search. Residuals are unresolved goals, not minimum generating sets. Same-size premises, shared selection, re-mining and leave-one-out minimisation are outside this measure. See [the frontier report](EML_MATH_FRONTIER.md) for those different baselines.

## Reproduction

From the repository root, with the local discovery primitives and branch-free audit present, run

```bash
p=experiments/fsq_discovery_experiment/track_b_egraph
PYTHONPATH=. .venv/bin/python "$p/classify.py"
PYTHONPATH=. .venv/bin/python "$p/run.py"
PYTHONPATH=. .venv/bin/python -m unittest discover -s tests -p test_fsq_track_b_egraph.py -v
```

The runner builds the std-only fork with Cargo offline in release mode. The classification step can be skipped to reuse the saved labels. Individual job records go under the fork's ignored target directory. Timings vary by machine.
