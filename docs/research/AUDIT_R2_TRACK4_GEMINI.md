# Round 2 Cross-Family Adversarial Audit — Track 4 (Pure-Math EML Frontier)

**Date:** 28 December 2026 · **Auditor:** Gemini (Cross-Family Adversarial Auditor auditing Claude's Track 4) · **Machine-readable verdict:** [AUDIT_R2_TRACK4_GEMINI.json](AUDIT_R2_TRACK4_GEMINI.json) · **Overall verdict:** **`PASS_WITH_SURGICAL_CORRECTIONS`**

**Audited artifacts:**
- [lean/EML/Tropical.lean](../../lean/EML/Tropical.lean)
- [experiments/eml_math_frontier/WilkieMagma.lean](../../experiments/eml_math_frontier/WilkieMagma.lean)
- [experiments/eml_math_frontier/rust_egraph/](../../experiments/eml_math_frontier/rust_egraph/) (`value.rs`, `guard.rs`, `egraph.rs`, `main.rs`, `Cargo.toml`, `Cargo.lock`)
- [experiments/eml_math_frontier/egraph_jobs.py](../../experiments/eml_math_frontier/egraph_jobs.py), [run_egraph.py](../../experiments/eml_math_frontier/run_egraph.py), [check_lean.py](../../experiments/eml_math_frontier/check_lean.py)
- [docs/research/EML_MATH_FRONTIER.md](EML_MATH_FRONTIER.md), [docs/research/EML_MATH_FRONTIER.json](EML_MATH_FRONTIER.json)
- [tests/test_eml_math_frontier.py](../../tests/test_eml_math_frontier.py)

## Executive Summary

Track 4's core mathematical and systems deliverables are **sound**: zero Lean kernel/axiom violations, zero `sorry`/escape hatches, exact algebraic match of `WilkieMagma.lean` to the `rules_n6_xy.json` rulebook, and zero soundness or parity bugs in the std-only Rust e-graph saturator (`0` mismatches against Python `eml/ruler.py` across 252 independently executed parity jobs, `0` false derivations of independent laws, and reproduced `60.5×–87.8×` single-thread speedups).

We identified and fixed **three surgical precision/reporting issues** and solved the previously unexplained slack-2 unwinding non-monotonicity:
1. **Solved slack-2 unwinding non-monotonicity (`EML_MATH_FRONTIER.md` line 43):** The report stated *"six rules became derivable only after others were removed... I did not find the cause."* Exact set difference `set(removed) - set(prepass.derived)` in `EML_MATH_FRONTIER.json` is **5** rules (`law7_750..law7_754`, while 10 mutually-redundant pre-pass rules were kept). Live Rust replay proved **all 5** became derivable solely because removing earlier rules altered union-find representative order (`min(a, b)`) and triggered **probe-disagreeing congruence merges (`unsound_merges = 1`)** during the reduced-basis drop checks — unsound merges hidden by `minimise`'s summary because `main.rs` only logged `unsound_merges` for `prepass` (`0`) and final `audit` (`0`).
2. **Distinguished shared-egraph `select` vs isolated-LOO `minimise1` at slack 1 (`EML_MATH_FRONTIER.md` summary & table):** Saying *"Barely: 2 of 1,475 rules at the recorded term-size limit"* only reflected isolated single-rule LOO (`minimise1`: `1,473` unwinding / `1,475` guarded), omitting that `select` itself at slack 1 dropped **12** rules in unwinding (`1,463`) and **6** in guarded (`1,469`). Per-group Rust replay + direct Python `ruler.py` verification on `law7_641` (`equiv=True, stop=saturated, unsound_merges=0`) confirmed these are legitimate shared-egraph stepping-stone derivations (`found.is_some()` bypasses `cap = 8` via pre-inserted sibling terms), even though isolated LOO cannot derive them at slack 1 or slack 2.
3. **Minor docstring fix (`WilkieMagma.lean:215`):** `not_holds_law8` docstring said *"the sides are 8 and 10"*; actual `(LHS, RHS)` at `(x=5, y=0)` is `(10, 8)` (matching `EML_MATH_FRONTIER.md`). Fixed and re-verified cleanly.

---

## 1. Lean 4 Kernel, Axiom & Non-Vacuity Audit (`CONFIRMED_SOUND`)

### Independent Compilation & Live `#print axioms`
- Cleanly compiled both targets from scratch without relying on `check_lean.py`:
  - `cd lean && lake build EML.Tropical` + `lake env lean EML/Tropical.lean` → exit `0`, **`0` warnings, `0` errors**.
  - `cd lean && lake env lean ../experiments/eml_math_frontier/WilkieMagma.lean` → exit `0`, **`0` warnings, `0` errors** (before and after docstring fix).
- Executed live `#print axioms` via `lake env lean --stdin` on **every single theorem** in both modules:
  - `EML.Tropical`: **30 / 30 theorems** depend strictly on a subset of `[propext, Classical.choice, Quot.sound]` (`gates_lseVarTree` uses `decide +kernel` → `[propext]` only, zero `Lean.ofReduceBool`).
  - `EML.WilkieMagma`: **25 / 25 theorems** depend strictly on a subset of `[propext, Classical.choice, Quot.sound]`.
  - `0` occurrences of `sorry`, `admit`, `axiom`, `native_decide`, or `unsafe` in either file.

### Non-Vacuity, Exact Tree Alignment & Numerical Witnesses
- **`EML.Tropical`:**
  - Verified `Tree.Defined` in [lean/EML/Basic.lean](../../lean/EML/Basic.lean#L29-L32) enforces `b.eval env ≠ 0` recursively at every `eml` node, so `HasReal` certifies genuine complex-analytic definedness (no `log 0` intermediates) and exact real evaluation.
  - Independently constructed `lseVarTree` in Python from `EML.Tropical` / `EML.RealArithmetic` definitions: confirmed `internal_count(lseVarTree) == 2592` and verified 50-digit `mpmath` evaluation matches `T * log(exp(a/T) + exp(b/T))` to `<= 1.11e-16` across positive, zero, and negative reals, obeying `max(a, b) <= lse(T, a, b) <= max(a, b) + T * log 2`.
  - *Scope note (non-bug):* `neuronTree_layer` operates over the repo's 3-variable `Env = Fin 3 → ℂ` taking arbitrary EML trees `tW, tx, tb` that evaluate to `W, x, b` at `env`. This is non-vacuous and accurately stated in the theorem and report.
- **`WilkieMagma.lean`:**
  - Verified all 10 definitions `law0..law9` (with `local infixl:70 " ⋆ " => Tree.eml`, `𝟙 = Tree.one`, `X = Tree.var 0`, `Y = Tree.var 1`) match [laws/rules_n6_xy.json](../../laws/rules_n6_xy.json) and [find_countermodels.py](../../experiments/wilkie_countermodels/find_countermodels.py) **character-for-character and parenthesis-for-parenthesis**. Confirmed `law_0..law_6` are the complete set of size `< 5` laws in `rules_n6_xy.json`.
  - Independently tested the infinite magma `(ℕ, op, 1)` in Python on **100,401 pairs** (`0..200 × 0..200` exhaustive = `40,401` pairs + `60,000` random pairs in `[0, 10^9]^2`):
    - `law_1..law_5`: **`0 / 100,401` failures** each.
    - `law_7` at `(x=4, y=0)`: `LHS = 8 ≠ 10 = RHS`.
    - `law_8` at `(x=5, y=0)`: `LHS = 10 ≠ 8 = RHS` (fixed docstring swap in `WilkieMagma.lean:215`).
    - `law_9` at `(x=1, y=4)`: `LHS = 8 ≠ 10 = RHS`.
    - `law_0` fails at `(0, 2)` (`1 ≠ 0`); `law_6` fails at `(1, 0)` (`0 ≠ 1`), consistent with `laws789_of_law0_law1` and `laws789_of_law1_law6`.
  - Verified `separation` proves universal satisfaction of `law1..law5` and falsification of `law7..law9` in `(ℕ, op, 1)` (yielding semantic non-entailment for any variable count by Birkhoff soundness), and `not_derives` formalizes equational non-derivability over `EML.Tree`.

---

## 2. Rust E-Graph Saturator Audit (`CONFIRMED_SOUND_WITH_REPORTING_CORRECTIONS`)

### Soundness & Code Inspection (`rust_egraph/src/`)
Audited `value.rs`, `guard.rs`, `egraph.rs`, `main.rs`, and `egraph_jobs.py` line-by-line against `eml/ruler.py`, `eml/lawlib.py`, and `eml/exact_eval.py`:
- **Dependencies & build:** Confirmed zero external crates (`Cargo.lock` has 1 package) and `0` warnings under `cargo build --release --offline` and `cargo test --offline`.
- **E-matching & unification (`egraph.rs:646-757`):** Verified repeated-variable consistency in both nested-loop and `INDEX_JOIN` (`a.len() * b.len() > 32`) paths (`project` + `merge`), fixed-slot `Bind = [u32; 3]` sort order parity with Python tuples, and absence of variable capture or commutativity/associativity assumptions.
- **Congruence closure (`egraph.rs:276-343`):** Verified `union` always points `max(a, b) -> min(a, b)` so `rebuild()`'s single-pass ascending path compression is sound and its fixed-point merge loop reaches full congruence closure before deduplicating `self.nodes` and rebuilding `self.memo`.
- **Value & guard parity (`value.rs`, `guard.rs`):** Confirmed bit-exact match of branch-exact `step1`, `close`, `Abs`, `norm`, `meet`, `leaf`, `eml`, `proves_joint`, and `lean_cond`. Verified `rules_n6_xy.json` and `rules_n7_xy.json` have `0` rule size mismatches and `0` empty Lean condition tuples (`egraph_jobs.py:61` `if c` is safe).
- **Synthetic adversarial checks:** Confirmed `0` parity mismatches and exact expected `derived` booleans on non-commutativity, non-associativity, repeated-variable unification, 3-variable (`z`) rules, constant `i` (`Leaf(8)`), `law_7..law_9` vs `law_0..law_6` in both guarded and unwinding modes, and branching `n=6` rules at `slack=2` (`INDEX_JOIN` path).

### Independent Parity, Speedup & `n = 7` Reproduction

| Benchmark | Jobs | Mismatches | False Derivations | Python (1T) | Rust (1T) | Speedup (total / median) |
|---|---:|---:|---:|---:|---:|---:|
| `n=6` guarded LOO (full) | 116 | **0** | **0** | 111.53 s | 1.298 s | **85.9×** / 84.9× |
| `n=6` unwinding LOO (full) | 116 | **0** | **0** | 157.30 s | 2.601 s | **60.5×** / 72.0× |
| `n=7` guarded LOO (fresh seed 999) | 8 | **0** | — | 169.28 s | 2.068 s | **81.9×** / 85.2× |
| `n=7` unwinding LOO (fresh seed 777) | 6 | **0** | — | 230.74 s | 2.628 s | **87.8×** / 92.1× |
| `n=6` guarded LOO `slack=2` | 6 | **0** | **0** | — | — | 0 mismatches |

Independent 16-thread Rust binary reproduction on `laws/rules_n7_xy.json` (bit-for-bit count parity with `EML_MATH_FRONTIER.json`):
- `loo_large` guarded (`slack=1`): **`100%`** saturated (`1,475/1,475`), `0` derived, `max_iterations = 15`, `64.559s` (recorded: `100%`, `0`, `15`, `60.682s`).
- `loo_large` unwinding (`slack=1`): **`100%`** saturated (`1,475/1,475`), `2` derived (`law7_799`, `law7_903`), `max_iterations = 17`, `99.511s` (recorded: `100%`, `2`, `17`, `88.327s`).
- `wilkie` (`below`, `slack=2`) guarded: **`376`** candidates, `37.937s` (recorded: `376`, `39.729s`).
- `wilkie` (`below`, `slack=2`) unwinding: **`373`** candidates (exact match with recorded Python 373), `48.985s` (recorded: `373`, `57.09s`).

### Findings Fixed in `EML_MATH_FRONTIER.md`
1. **Unwinding slack-2 non-monotonicity root cause & count:**
   - Exact non-prepass removals in `minimise2.unwinding`: **5** rules (`law7_750`, `law7_751`, `law7_752`, `law7_753`, `law7_754`), not 6.
   - Live witness: against all 1,474 rules, `law7_750` has `derived=False, unsound_merges=0`; against the reduced basis, `law7_750`, `law7_752`, `law7_753`, `law7_754` each flip to `derived=True, unsound_merges=1`, and once those are dropped, `law7_751` flips to `derived=True, unsound_merges=1` (explaining all 3 rounds).
   - Updated `EML_MATH_FRONTIER.md` line 43 with exact count and root cause.
2. **Shared-egraph `select` vs isolated-LOO `minimise1` at slack 1:**
   - Re-running `select` at slack 1 yields `basis = 1,463` (`12` dropped) in unwinding and `basis = 1,469` (`6` dropped: including `law7_119, law7_120, law7_534, law7_641, law7_1018`) in guarded, whereas isolated LOO `minimise1` yields `1,473` (`2` dropped) / `1,475` (`0` dropped).
   - Direct Python `ruler.py` verification on `law7_641` in the 135-rule size-7 real-line shared e-graph at `cap = 8` confirmed `equiv=True, stop=saturated, unsound_merges=0` (sibling terms pre-loaded in `select` satisfy `found.is_some()` and bridge terms beyond the isolated `cap = 8` limit).
   - Updated `EML_MATH_FRONTIER.md` summary and table to report both `select` (`1,463` / `1,469`) and isolated-LOO `minimise1` (`1,473` / `1,475`). *(Minor accounting note: `main.rs::select` includes the 4 prefilter chunk saturations in `stops`, unlike `ruler.py::select`; excluding them leaves saturation rates unchanged at `99.59%` / `99.66%`.)*

---

## 3. Regression Tests & Final Verification

Added **6 adversarial regression tests** to [tests/test_eml_math_frontier.py](../../tests/test_eml_math_frontier.py):
- `test_counter_model_10k_and_exact_side_values` (`12,201` pairs + exact `(LHS, RHS)` sides)
- `test_wilkie_laws_complete_below_size_5`
- `test_rust_egraph_soundness_adversarial`
- `test_rust_egraph_slack2_index_join_parity`
- `test_unwinding_slack2_nonmonotonicity_is_unsound_merge`
- `test_tropical_lse_var_tree_numerical`

Verified full suite via offline `uv` cache (`uv run --offline --python .venv/bin/python --with pytest pytest -v tests/test_eml_math_frontier.py`): **`15 passed in 58.64s` (100% PASS)**.
