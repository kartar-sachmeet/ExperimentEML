# Unified FSQJP Discovery Experiment: Parallel Benchmarks (Tracks A–C), Non-Elementary Collapse (Track D) & Flat-Only Pure Tree Discovery (Track E)

**Date:** 29 December 2026 · **Cost:** `$0`, local (16-core CPU) · **Agents:** Gemini Neon (Core `FSQJP`, Tracks D & E, Lean 4), Claude (Cold Round-2 Audit, 20 witnesses closed), Codex `hc` workers (`t156` Track A, `t157` Track B, `t158` Track C) · **Tests:** **`38 / 38` PASS** across 6 suites (`11.58 s`) · **Lean 4:** `182` modules, `0` warnings, `0` `sorry`, strictly `[propext, Classical.choice, Quot.sound]`.

## Executive Verdict: Symbolic/Algebraic Engines Win Decisively; Small-Budget Neural Generators Need an Ensemble

| Track | Owner | Artifact | Key Result | Decision |
|---|---|---|---|---|
| **Core `FSQJP` + Claude Audit** | Gemini + Claude | [BRANCH_FREE_DISCOVERY_PRIMITIVES.md](BRANCH_FREE_DISCOVERY_PRIMITIVES.md) · [Claude Audit](AUDIT_CLAUDE_BRANCH_FREE_PRIMITIVES.md) | `55` typed primitives (`42/46` non-leaf cut-free, `4` explicit cut/wall boundaries), `20/20` Claude witnesses closed, `1,289/1,289` corpus root-pass (`1,205` `CONGRUENT`, `83` `ROOT_OR_EXP_ONLY`, `1` `UNKNOWN`), `1.71×` faster than `eval_covering_vec`, `EML.CoveringScaled` proved in Lean 4 | **`PASS_FOUNDATION`** |
| **Track A · Formula Hunter vs Exp 36** | Codex (`t156`) | [FSQ_TRACK_A_HUNTER.md](FSQ_TRACK_A_HUNTER.md) · [JSON](FSQ_TRACK_A_HUNTER.json) | Pure search tied `10/72` (`FSQ` `2.37×` faster `1.23s` vs `2.91s`, `236` dead branches pruned, `0/5,892` false prunes). Learned CPU hunter (`155k` params, `500` steps, `320`-pop cap): **Flat `23/72` vs FSQ `20/72`** (`FSQ` `+1` on Additive `Q` `4/17` vs `3/17`, tied `val_7_12` `7/24` & `ood_13_16` `1/24` & Multi-floor `1/13`, `-3` on `val_1_6`) | **`RETAIN_FLAT_HUNTER_AT_THIS_BUDGET`** |
| **Track B · Rust E-Graph Basis Collapse** | Codex (`t157`) | [FSQ_TRACK_B_EGRAPH.md](FSQ_TRACK_B_EGRAPH.md) · [JSON](FSQ_TRACK_B_EGRAPH.json) | Dual-partition `CONGRUENT` + `ROOT_OR_EXP_ONLY` Rust e-graph (`0` unsound merges, `102/102` Python parity, `3.57×` faster `13.48s` vs `48.17s`): derives **`21/116`** at `n=6` (flat: `0`), **`333/1,475`** at `n=7` slack 2 (**`329`** at required strength vs **`41`** flat = **`8.0×`** more derivations), and collapses **`250 / 373` (`67.0%`)** of historical Wilkie candidates down to **`123`** | **`DECISIVE_WIN_FSQ_EGRAPH`** |
| **Track C1 · Typed 3-Bank MITM** | Codex (`t158`) | [FSQ_TRACK_C_MITM_DIFF.md](FSQ_TRACK_C_MITM_DIFF.md) · [JSON](FSQ_TRACK_C_MITM_DIFF.json) | **Typed `S/F/Q` 3-Bank MITM: `20/20` (`100%`) recovered**, **`0/24` (`0%`) Sheet alias collisions**, **`10.55 ms/target` (`5.69×` faster)**, `20/20` candidates accepted. Flat principal MITM: **`13/20` (`65%`)** (`0/4` exact-floor, `3/6` scaled), `8/24` (`33.3%`) Sheet aliases, `60.02 ms/target`, `320` wasted false matches | **`DECISIVE_WIN_TYPED_MITM`** |
| **Track C2 · Wire-Typed Law Diffusion** | Codex (`t158`) | [FSQ_TRACK_C_MITM_DIFF.md](FSQ_TRACK_C_MITM_DIFF.md) · [JSON](FSQ_TRACK_C_MITM_DIFF.json) | Free generation (`192` draws, `66.5k` params, `320` CPU steps): **Flat found `49` unique nonreflexive verified laws (`32` novel; `28` novel after gadget-base normalization)** vs **Typed `2` unique (`1` novel)** because collapsing gadget bases caused the small typed denoiser to mode-collapse onto **`47` self-equalities (`a = a`)** | **`RETAIN_FLAT_DIFFUSION_FOR_PROPOSAL`** |
| **Track D · Non-Elementary Collapse** | Gemini | [nonelem_collapse.py](../../eml/nonelem_collapse.py) · [JSON](FSQ_TRACK_DE_NONELEM_AND_FLAT_TREES.json) | 4-mechanism collapse respecting Liouville's theorem: (1) Differential Jet collapse (`Euler`/`Landen`/`Abel` dilogarithms, `W_{-1,0,1}`, `erf`, `J_0` ODE all `< 1e-60` / FD `< 1e-18`); (2) Scaled Stirling `GAMMA_Q(500)` (`~10^1132`, zero overflow, `Re(r) > 0`) + Riemann $\zeta(s)$ Euler product (`46/46` primes strictly in RHP cut-free chamber `min_re = 0.69 > 0`); (3) Pure-FSQ→Pure-EML approximants: **`W_0` (`50` FSQ / `226` EML gates, `2.09e-16` max rel err on `[1.22, 4.85e8]`)**, `Gamma` Stirling (`38` FSQ / `542` EML, `3.82e-10` log err on `[4, 500]`), `erf` (`34` FSQ, `0` cut sites, `1.39e-7`) | **`PASS_4_MECHANISM_COLLAPSE`** |
| **Track E · Flat-Only Pure Tree Discovery** | Gemini | [flat_tree_discovery.py](../../eml/flat_tree_discovery.py) · [FlatDiscovered.lean](../../lean/EML/FlatDiscovered.lean) · [JSON](FSQ_TRACK_DE_NONELEM_AND_FLAT_TREES.json) | Discovered **`26` novel `FLAT_GLOBAL`** pure EML tree identities + **`4` novel `STRICTLY_FLAT_ONLY`** identities (TRUE globally in flat `Tree.eval`, FALSE globally on staircase `Tree.evalR` by `±2πi`), while **falsifying** naive whiskering of E-007 (inner `Log(exp(exp(y)))` wraps off strip $\to$ `STAIRCASE_ONLY`). Proved **`whisker_R_eml_right_flat_global`** and **`flat_only_periodicity_separation`** in Lean 4 (`EML.FlatDiscovered`) | **`PASS_WITH_LEAN4_SEPARATION`** |

---

## 1. Resulting Recommended Discovery Ensemble Architecture

The parallel kill-tests refute a naive "replace everything with typed tokens" story and instead reveal the exact winning **hybrid ensemble**:

1. **Candidate Generation (Diversity):** Keep **Flat/Macro DAG Diffusion & Flat Hunter** (or add anti-reflexive penalties + larger budgets before retrying typed neural generators), because Flat diffusion produced `28×` more unique novel laws (`28` vs `1` even after base normalization) without collapsing onto `a = a`.
2. **Inverse Search & Pruning (Precision & Speed):** Use **Typed `S/F/Q` 3-Bank MITM** (`100%` vs `65%` solve rate, `5.69×` faster, `0%` floor aliasing) + `SubgoalStatus` (`EXACT`/`INFEASIBLE` hard pruning with cancellation guards).
3. **Deduplication & Basis Reduction:** Use the **Dual-Partition FSQ/Staircase Rust E-Graph** (`CONGRUENT` anywhere + `ROOT_OR_EXP_ONLY` at root/left-slot `EXP`, `0` unsound merges, `8×` more `n=7` derivations, `67%` Wilkie collapse, `3.57×` faster).
4. **Non-Elementary Bridge:** Attach **`nonelem_collapse.py`** (Differential Jet reduction for $\mathrm{Li}_2, \mathrm{erf}, W_k, J_0$; Stirling `Scaled` envelope for $\Gamma$; RHP Euler factors for $\zeta$; Halley/Stirling/Padé EML lowering when finite EML trees are needed).
5. **Flat-Only Certification & Lean Transfer Gate:** Pass every pure EML tree candidate through **`flat_tree_discovery.py`** to separate `FLAT_GLOBAL`, `STRICTLY_FLAT_ONLY`, and `STAIRCASE_ONLY` with mandatory 120→350 dps `mpmath` confirmation, then discharge surviving flat-plane identities in Lean 4 (`EML.Basic.Tree.eval`, as in [FlatDiscovered.lean](../../lean/EML/FlatDiscovered.lean)).

## 2. Reproduction

```bash
PYTHONPATH=. .venv/bin/python -m unittest -v \
  tests/test_discovery_primitives.py \
  tests/test_nonelem_collapse.py \
  tests/test_flat_tree_discovery.py \
  tests/test_fsq_track_a_hunter.py \
  tests/test_fsq_track_b_egraph.py \
  tests/test_fsq_track_c_mitm_diff.py
cd lean && lake build EML && lake env lean --run scripts/AxiomAudit.lean >/dev/null
```
