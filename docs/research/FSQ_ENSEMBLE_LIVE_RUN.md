# Live 5-Stage Hybrid FSQJP Discovery Ensemble Run

**Date:** 30 December 2026 · **Cost:** `$0`, local (16-core CPU, `130.88 s` end-to-end) · **Runner:** [run_ensemble.py](../../experiments/fsq_discovery_experiment/unified_ensemble/run_ensemble.py) · **JSON:** [FSQ_ENSEMBLE_LIVE_RUN.json](FSQ_ENSEMBLE_LIVE_RUN.json) · **Lean 4 Output:** [EnsembleFlatLaws.lean](../../lean/EML/EnsembleFlatLaws.lean) · **Tests:** [test_unified_fsq_ensemble.py](../../tests/test_unified_fsq_ensemble.py)

## End-to-End Stage Metrics

| Stage | Component | Wall Time | Measured Result |
|---|---|---:|---|
| **Stage 1 · Generation** | Flat/Macro `DagMacroExpansionDiffusion` (`320` steps, `384` draws, seed `20261230`) + structured collision/whisker/periodicity generators | `13.16 s` | `384 / 384` (`100%`) valid syntax, `2` reflexive skipped, `107` already-in-corpus skipped $\to$ **`285` strictly novel candidates** (`261` fresh diffusion + `24` structured) |
| **Stage 2 · Inverse Search** | Typed `S/F/Q` 3-Bank MITM (`TypedMitmDecoder`) on fresh held-out multi-floor, Scaled & dilog-Jet targets | `0.10 s` | **`7 / 7` (`100%`) solved**, **`0` Sheet alias collisions**, `dilog_jet` (`-log(1-s)/s`) error `2.24e-16` |
| **Flat vs FSQ Gate** | `classify_flat_vs_staircase` (`48` flat + `58` FSQ probes, `120 → 350` dps `mpmath` confirmation) | — | **`22` `FLAT_GLOBAL`**, **`4` `STRICTLY_FLAT_ONLY`**, **`42` `STAIRCASE_ONLY`**, `213` `FALSE`, `4` `UNKNOWN` |
| **Stage 3 · E-Graph Reduction** | Compiled Dual-Partition FSQ Rust E-Graph (`CONGRUENT` + `ROOT_OR_EXP_ONLY`, slack `2` vs all `n ≤ 6` rules) | `0.41 s` Rust (`1.93 s` total) | Tested `57` novel verified laws (`7` skipped for size/`z`), **`51 / 57` (`89.5%`) filtered as redundant consequences of `n ≤ 6`**, **`0` unsound merges**, **`13` non-derivable survivors** (`2` `FLAT_GLOBAL` + `11` `STAIRCASE_ONLY`) |
| **Stage 4 · Non-Elem Bridge** | [nonelem_collapse.py](../../eml/nonelem_collapse.py) (4 mechanisms) | `2.22 s` | All `7/7` differential/functional collapses `< 1e-60` (FD Jets `< 1e-40`); `46/46` Riemann $\zeta$ Euler factors strictly in RHP (`min_re = 0.69 > 0`); pure-EML `W_0` (`2.09e-16`), `Gamma` (`3.82e-10` up to `z=500`), `erf` (`1.39e-7`, `0` cut sites) |
| **Stage 5 · Lean 4 Discharge** | Automated flat `EML.Basic.Tree.eval` proof synthesis ([EnsembleFlatLaws.lean](../../lean/EML/EnsembleFlatLaws.lean)) | `50.84 s` | **`2 / 2` (`100%`) novel `FLAT_GLOBAL` survivors proved in Lean 4** (`0` failed, `0 sorry`, strictly `[propext, Classical.choice, Quot.sound]`, zero guards beyond `Defined`) |

## Newly Proved Flat-Plane Pure EML Tree Theorems ([EnsembleFlatLaws.lean](../../lean/EML/EnsembleFlatLaws.lean))

1. **`EML.EnsembleFlatLaws.ens_flat_1`** (discovered live by neural `flat_diffusion`, `ens_diff_242`, not in `corpus/laws.jsonl.gz`, non-derivable from `n ≤ 6` in Rust e-graph, size `7 → 3`):
   $$\mathrm{EML}(\mathrm{EML}(x,\; \mathrm{EML}(\mathrm{EML}(x,\; \exp(\mathrm{EML}(i, \mathrm{EML}(i, x)))),\; 1)),\; 1) \;=\; \exp(\mathrm{EML}(i, \mathrm{EML}(i, x)))$$
2. **`EML.EnsembleFlatLaws.ens_flat_2`** (3-variable whiskered strictification, `ens_whisker_R_eml_right`, size `4 → 4`):
   $$\mathrm{EML}(R(y, x),\; z) \;=\; \mathrm{EML}(L(x),\; z)$$

## Real Bug Caught & Fixed During the Live Run

On the first live pass, `ens_mined_flat_coll_23` (`E E E E y 1 E E E y 1 x 1 1 y = E x y`) was misclassified as `STRICTLY_FLAT_ONLY` because intermediate `exp(exp(exp(y)))` exceeded `10^120` at `mp_confirm_dps = 120`, and `_mp_check_pair` previously escalated `120 → 350` dps only on *matches*, not on *disagreements*. Fixing `_mp_check_pair` in [discovery_primitives.py](../../eml/discovery_primitives.py) to escalate to `350` dps on every disagreement (and return `UNKNOWN` if relative difference shifts by `> 1e-6` between `120` and `350` dps) immediately resolved `ens_mined_flat_coll_23` to `FLAT_GLOBAL` (`CONGRUENT`), after which the Rust e-graph filtered it as derivable from `n ≤ 6`.
