# EML math frontier: n = 7 saturation, Wilkie `law_7..law_9`, tropical limits

**Date:** 28 December 2026 · **Cost:** $0, local · **Numbers:** [EML_MATH_FRONTIER.json](EML_MATH_FRONTIER.json) · **Tests:** [test_eml_math_frontier.py](../../tests/test_eml_math_frontier.py)

| Question | Answer |
|---|---|
| Does n = 7 saturate without the clock? | Yes. Re-running selection on the 1,475 recorded rules, 99.6% of saturations finish (recorded Python run: 4.9%). |
| Was the n = 7 basis inflated by timeouts? | Slightly at the recorded term-size limit (slack 1): **2** of 1,475 rules drop under isolated leave-one-out (`minimise1`: 1,473 unwinding / 1,475 guarded), while re-running shared-egraph `select` itself drops **12** (unwinding: 1,463) or **6** (guarded: 1,469) via sibling-term stepping stones. The **term-size limit** matters much more: at slack 2 the isolated-LOO basis falls to 1,288 (recorded mode) or 1,351 (current default mode). |
| Is that the true basis size? | **No, it is an upper bound.** At two extra nodes, 3 of 64 and 1 of 64 sampled rules become derivable. |
| Were the 373 recorded Wilkie candidates timeout artifacts? | No. The Rust engine returns exactly the same 373. |
| Do `law_1..law_5` imply `law_7`, `law_8`, `law_9`? | **No, none of the three** (Lean). One explicit magma on ℕ separates all of them. |
| `EML.Tropical` | Builds: 30 theorems, no `sorry`, no warnings, standard axioms only. |

## 1. Rust e-graph

[rust_egraph/](../../experiments/eml_math_frontier/rust_egraph) ports the flat-semantics saturation of [ruler.py](../../eml/ruler.py) using only the standard library. It keeps the branch-exact probe values, stratum guard, Lean-region guard, match order and budget accounting. Python still builds the rules, so scopes and Lean bindings are not re-implemented.

**Parity.** Each job asks whether one rule follows from all the others. Python and Rust agree on every compared field (derived, stop reason, iterations, work, instances applied, instances blocked) for all 116 n = 6 rules in both modes, and for 12 random n = 7 rules.

**Speed.** On those same jobs, one thread each, Rust is 54× to 82× faster (66× on the n = 7 sample). The machine was shared, so treat this as a range. The recorded 3.7-day selection is not a fair comparison: it processed 75,955 identities, and this one processes 1,475.

**Modes.** The recorded run used *unwinding* guards, which `ruler.py` labels unsound. *Guarded* is the current default.

| n = 7, all 1,475 rules | Unwinding | Guarded |
|---|---:|---:|
| Selection at the recorded budget, no clock: saturated | 1,461 / 1,467 (99.6%) | 1,468 / 1,473 (99.7%) |
| Selection at the recorded budget, no clock: basis (shared e-graph, slack 1) | 1,463 (12 dropped) | 1,469 (6 dropped) |
| One rule vs the rest, recorded budget: saturated | 14.4% | 20.8% |
| One rule vs the rest, iterations and work raised: saturated | 100% | 100% |
| Basis, isolated LOO at recorded term limit (slack 1) | 1,473 | 1,475 |
| Basis, slack 2 | **1,288** | **1,351** |
| Of 64 sampled slack-2 basis rules, derivable at slack 3 | 3 | 1 |
| Lean-proved Wilkie candidates (from smaller rules, slack 2) | 373 | 376 |
| Of those, still in the slack-2 basis | 289 | 294 |

- The second row drops more rules than isolated LOO at slack 1 (`1,463` / `1,469` vs `1,473` / `1,475`) because `select` places all same-size, same-context candidates into one shared e-graph (matching `ruler.py::select`), where pre-inserted sibling terms satisfy `found.is_some()` and serve as valid intermediate stepping stones beyond the isolated `cap = 8` limit (verified in Python `ruler.py` on `law7_641` with `unsound_merges = 0`).
- The third row misses the 90% target because `iterations = 8` binds there. No job needs more than 17 iterations at slack 1.
- "Slack" is how many internal nodes a rewritten term may have beyond the larger side of the identity. Nearly every job had rewrites blocked by it, so "saturated" means closed *within the limit*, and "not derivable" always means within that limit.
- A Wilkie candidate is tested only against *smaller* rules, so it can still follow from rules of its own size. That is why fewer remain in the basis.

**Caveats**

- Only the 1,475 recorded rules were re-run. The 75,955 mined identities were not saved, and re-mining took 1.6 hours and 40 GB. Timeouts can only miss derivations, so the smaller sets still generate the recorded ones, up to the budgets of the original derivations.
- The rulebook predates the current verifier. A [dry-run re-judgement](../../experiments/exp8_rejudge_rules_n7_xy_summary.json) changed 758 of its rules and left 64 unverified. This study uses the recorded strata.
- Unwinding is not monotone at slack 2: five rules not derived in the pre-pass (`law7_750..law7_754`) became derivable only after earlier rules were removed, so minimisation was repeated until nothing more dropped out (three rounds). Round-2 audit confirmed the root cause: removing earlier rules alters union-find class-ID order (`min(a, b)`), triggering probe-disagreeing congruence merges (`unsound_merges = 1`) on all five rules during the reduced-basis drop checks (not surfaced in the `prepass`/`audit` totals, which are both 0). Its slack-3 sample also merged classes whose probe values disagree (6 merges). Prefer the guarded column; it showed neither effect.

## 2. Wilkie candidates `law_7`, `law_8`, `law_9`

[WilkieMagma.lean](../../experiments/eml_math_frontier/WilkieMagma.lean) reads the rulebook trees in an arbitrary magma, with `h(u) = u ⋆ 1`. A test checks that its ten laws are exactly the trees in `rules_n6_xy.json`.

| Assumed (no guards) | `law_7..law_9` | Theorem |
|---|---|---|
| `law_1` and `law_6` | hold in every magma | `laws789_of_law1_law6` |
| `law_1` and `law_0` | hold in every magma | `laws789_of_law0_law1` |
| `law_1`, finite magma | hold | `laws789_of_finite` |
| `law_1..law_5` | **none is implied** | `separation`, `not_derives` |

The first row confirms the audit observation. The second is the same effect from the other guarded law. So `law_7..law_9` are independent of the smaller *global* laws, and follow once either guarded law is used without its guard.

**The counter-model.** Take ℕ with `1` as the constant and

```
u ⋆ x = lift(u, inv(u, x))
inv(u, ·)  swaps 1 and ⌊u/4⌋; rows u = 1 and u = 5 also swap 4 and 5
lift(u, x) = ⌊u/2⌋ if x = ⌊u/4⌋, else 2x
```

Then `h(u) = ⌊u/2⌋`, which is onto but two-to-one. Rows with the same `h` agree except for the extra swap in rows 1 and 5, which `law_1..law_5` never see.

| Law | Fails at | Sides |
|---|---|---|
| `law_7` | x = 4, y = 0 | 8 and 10 |
| `law_8` | x = 5, y = 0 | 10 and 8 |
| `law_9` | x = 1, y = 4 | 8 and 10 |

`not_derives` turns this into a statement about proofs: no chain of substitutions, congruence, symmetry and transitivity from `law_1..law_5` reaches any of the three.

This does not settle the 24 size-6 candidates. Their smaller global laws include `law_7..law_9`, which this magma breaks.

## 3. `EML.Tropical`

[Tropical.lean](../../lean/EML/Tropical.lean), with `lse T a b = T · log(exp(a/T) + exp(b/T))`:

- **Sandwich:** `max a b ≤ lse T a b ≤ max a b + T log 2` for `T > 0` (`lse_sandwich`).
- **Limit:** `lse T a b → max a b` as `T → 0⁺` (`tendsto_lse_max`), and `→ max x 0` when `b = 0` (`tendsto_softplus_relu`).
- **n inputs:** the error is at most `T log n` (`lseFin_le_sup_add`, `tendsto_lseFin`).
- **ReLU layer:** for any weights and biases, the softplus layer is within `T log 2` of the ReLU layer at every neuron, and converges to it (`layer_error`, `tendsto_layer`).
- **EML trees:** `lseVarTree` is one tree in the leaves `T, a, b`, defined with value `lse T a b` for all real `a, b` and `T > 0` (`lseVarTree_hasReal`). `neuronTree_layer` does the same for an n-input neuron.

`lseVarTree` has 2,592 operations (`gates_lseVarTree`). That is a witness, not a minimum. The limit concerns trees evaluated at `T > 0`; at `T = 0` they are undefined.

`EML.Tropical` is imported by `lean/EML.lean` and passes `lake build EML && lake env lean --run scripts/AxiomAudit.lean` (`0` axiom violations across `180` modules).

## Not claimed

No literature check was done, so nothing here is claimed as new. The basis counts do not show whether EML has a finite basis.

## Reproduce

```bash
python experiments/eml_math_frontier/check_lean.py    # Lean builds and axioms
python experiments/eml_math_frontier/run_egraph.py    # every e-graph number, about 3 hours on 16 threads
python -m pytest tests/test_eml_math_frontier.py
```

Python needs `numpy`, `mpmath` and `pytest`. The repo's `.venv` is currently empty, so a temporary environment was used.

**Next:** a guarded slack-3 minimisation (about an hour), then re-mining n = 7 with the current verifier and selecting from all survivors in Rust.
