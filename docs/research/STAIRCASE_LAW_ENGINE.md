# Staircase (`Tree.evalR`) Integration in the Law Engine & Lean Proof Audit

[Covering core](../../eml/covering.py) · [Ruler engine](../../eml/ruler.py) · [Law certifier](../../eml/certify_laws.py) · [Lean formalization](../../lean/EML/CoveringLaws.lean) · [Lean helpers](../../lean/EML/CoveringLaws/Basic.lean) · [Unit tests](../../tests/test_covering_staircase_laws.py) · [Machine-readable audit](STAIRCASE_LAW_ENGINE.json)

## Summary

Item 9 of [OPEN_GAPS_2026_12_25.md](OPEN_GAPS_2026_12_25.md) wired universal-covering ("spiral staircase") semantics (`eml/covering.py`, `EML.Covering.Tree.evalR`) into `eml/ruler.py` and `eml/certify_laws.py`, classified every `Log` site as **`Sheet`** or **`Flat`** so guards are emitted only at `Flat` sites, kept staircase (`Tree.evalR`) and flat (`Tree.eval`) labels strictly separate, and formally proved the **668** probe-lifted laws from `corpus/laws.jsonl.gz` in Lean 4 while keeping all **7** [E-007](../../ERRATA.md) laws rejected.

| Subset (`corpus/laws.jsonl.gz`, 1,289 total) | Count | Unconditional `Tree.evalR` (0 guards) | Flat-site guarded `Tree.evalR` (0 Sheet guards) | Axioms / `sorry` |
|---|---:|---|---|---|
| Probe-lifted non-global laws (`staircase_lifted_global`) | **668** | **664 proved / 4 failed** | **668 proved (664 unconditional + 4 Flat-guarded) / 0 failed** | `[propext, Classical.choice, Quot.sound]`, `0 sorry` |
| E-007 confirmed counterexamples | **7** | **0 proved / 7 rejected** | **0 proved / 7 rejected** | Rejected in both Lean and `eml/ruler.py` |
| Already `flat_global` (`Tree.eval`) | 614 | Not re-counted in the 668 lift | Separate (`flat` label) | Existing `EML.Laws*` |

## 1. Sheet-vs-Flat `Log`-site classification (`eml/covering.py`, `eml/ruler.py`, `eml/certify_laws.py`)

Every non-trivial `Log` site `b` inside `EML(a, b)` (`b ≠ 1`) is classified statically by `classify_log_sites` / `summarize_law_log_sites`:

- **`Sheet` sites (`needs_guard = False`):** pure exponentials `EML(u, 1)` (`sheet_exp`), the imaginary constant `i` (`sheet_i`), or variables typed `"sheet"` (`sheet_var`). Under `Tree.evalR`, `Log_R(Sheet w) = w` is cut-free, so **no branch guard is emitted or checked**.
- **`Flat` sites (`needs_guard = True`):** additive subtractions `EML(u, v)` with `v ≠ 1` (`flat_additive`) or untyped/flat variables (`flat_var`).
  - When a `flat_additive` subterm occurs with identical multiplicity on both sides (e.g. `law_56`), its `Log` value cancels syntactically without opening `Complex.log`.
  - Only **unmatched `flat_additive` sites** require explicit Flat-site guards (`may_hit_sheet_zero` flags sites `EML(u, EML(v, 1))` where an accidental zero `v.proj = 0` can trigger `emlR`'s `if w = 0` branch).

Across all 668 lifted laws: **2,801 `Sheet` Log sites** were discharged with **0 guards**, **2,325 `Flat` Log sites** were inspected, and only **7 Flat-site accidental-zero guards** were emitted (all on the 4 laws below).

### Strict separation of flat (`Tree.eval`) vs staircase (`Tree.evalR`) labels

A staircase law is about `Tree.evalR` on $\widetilde{\mathbb{C}^\times} \sqcup \mathbb{C}$, not the principal-branch flat function `Tree.eval` on $\mathbb{C}$:

- **`eml/ruler.py`:** `Rule`, `EGraph`, and `SatStats` carry an explicit `semantics` field (`"flat"` vs `"staircase"`). Mixing flat and staircase rules in the same e-graph raises `ValueError`, a flat `EML.Laws` (`kind="eq"`) Lean theorem cannot bind a staircase rule, and staircase strata (`STAIRCASE_STRATA = ("staircase_sheet", "staircase_flat")`) and labels (`staircase_lifted_global`, `staircase_rejected:*`) are kept disjoint from flat strata/labels.
- **`eml/certify_laws.py`:** Staircase certification lives in `theorem_staircase` / `certify_staircase` under the separate Lean namespace `EML.CoveringLaws` (`lean/EML/CoveringLaws.lean`, `Basic.lean`, `Part00..Part07.lean`), with `semantics = "staircase"` and staircase-specific labels (`staircase_unconditional`, `staircase_flat_guarded`, `staircase_failed`). Flat `EML.Laws` (`Tree.eval`) is untouched.

## 2. Two mathematical findings caught by Lean formalization

### Finding A: Exact staircase duality of `i` (`iStaircaseTree := EML.Compact.negITree`)

In flat `Tree.eval`, `EML.Compact.negPiITree = L(-1)` wraps across the negative real cut to $-\pi i$, so `EML.Compact.iCompactTree = exp(L(-1) / -2)` (33 ops) evaluates to $+i$. Under staircase `Tree.evalR`, `L(-1)` is cut-free ($+\pi i$), so:

- **`iStaircaseTree := EML.Compact.negITree`** (29 ops) evaluates under `Tree.evalR` to `Lifted.sheet (π / 2 * I)` (`.proj = +i`, matching `eml/covering.py` on the nose) — proved in `EML.CoveringLaws.iStaircaseTree_evalR`.
- `EML.Compact.iCompactTree` evaluates under `Tree.evalR` to `Lifted.sheet (-π / 2 * I)` (`.proj = -i`).

All 664 unconditional laws actually hold for any sheet representation of `i` (663 hold for any tree at all, and `lawi_1149` holds for any `.sheet w`).

### Finding B: The 4 laws that fail unconditionally under `Tree.evalR` (accidental `Sheet 0` branch)

Strict unconditional certification (`∀ env : LiftedEnv`, 0 guards) proved **664 / 668** lifted laws (`653` formerly `real-line`, `9` `half-plane`, `2` `strip`) and **failed on exactly 4**:

| Law | Flat label | Unconditional `Tree.evalR` | Exact accidental-`Sheet 0` failure locus | Flat-site guarded Lean proof (`0` Sheet guards) |
|---|---|---|---|---|
| `lawi_86` | `real-line` | **Disproved in Lean** (`lawi_86_unconditional_false`) | `x.proj = (π/2 + 2πk)i`, `k ≠ 0` (`exp(x) - i = 0` promotes `Flat(i)` to `Sheet(x.proj)`, causing a `-2πik` defect) | **Proved** (`1` Flat-site guard: `(Tree.evalR (E x (E i 1)) env).proj ≠ 0`) |
| `lawi_1161` | `real-line` | **Fails** (isolated Lambert-$W$ locus) | `x.log = W_k(exp(exp(i)))`, `k ∈ ℤ \ {0}` (e.g. `k = -1`: `w ≈ -0.7796 - 3.6611i`, defect `+2πi`) | **Proved** (`2` Flat-site guards on inner `Sheet`-argument expressions) |
| `lawi_1162` | `real-line` | **Fails** (same Lambert-$W$ locus) | Same as `lawi_1161` | **Proved** (`2` Flat-site guards) |
| `lawi_1165` | `real-line` | **Fails** (same Lambert-$W$ locus) | Same as `lawi_1161` | **Proved** (`2` Flat-site guards) |

Numerical floating-point / 350-digit probes never hit these exact measure-zero loci because `exp(5πi/2) - i ≈ 2e-101 ≠ 0` in finite precision; Lean's exact `if w = 0` semantics in `emlR` exposed them cleanly. All 4 prove automatically once the accidental-zero guard `(Tree.evalR v env).proj ≠ 0` is placed on their unmatched Flat site(s).

## 3. E-007 rejection verification

All **7** laws from [E-007](../../ERRATA.md) (`law_63`, `law_114`, `law_115`, `lawi_932`, `lawi_960`, `lawi_1156`, `lawi_1172`) have unmatched `Flat` additive cuts and remain rejected across every layer:

- `eml/covering.py` (`lift_lawbook_jsonl`): `4` `wide_probe_counterexample` + `3` `genuine_additive_cut` (`7/7` rejected).
- `eml/ruler.py` (`staircase_rule_from_trees` / `derivable_staircase`): all `7/7` receive `profile = ()`, `dirs = ()`, and never fire.
- `eml/certify_laws.py` (`certify_staircase` via live `lake env lean`): **`0/7` proved, `7/7` failed** in both unconditional mode and Flat-site guarded mode. None appear in `lean/EML/CoveringLaws.lean`.

## 4. What remains open / uncertain

1. **Unconditional `lawi_1161/1162/1165` formal Lean disproofs:** `lawi_86_unconditional_false` is formally proved in Lean (`Basic.lean`), while the `lawi_1161/1162/1165` counterexamples (`w = W_k(exp(exp(i)))`, `k ≠ 0`) are established via 50-digit Lambert-$W$ evaluation rather than a Lean existence proof of complex Lambert-$W$ roots.
2. **LHS guard minimality on `lawi_1161/1162/1165`:** The uniform Flat-site guard generator emits 2 guards per law (one on the LHS inner `E (E i i) x`, one on the RHS inner `E (E i x) x`). Because `Im(exp(i) - πi/2) = sin(1) - π/2 ≈ -0.729 ∈ (-π, π]`, the LHS guard is mathematically redundant; only the RHS guard is strictly necessary.
3. **Staircase `lean_laws` manifest integration:** `eml/lean_laws.py` (`laws/lean_manifest.json`) indexes flat `EML.Laws*` (`Tree.eval`) theorems only; `EML.CoveringLaws` (`Tree.evalR`) is kept intentionally separate and verified directly via `lake build EML.CoveringLaws` + Pass-2 `#print axioms`. Adding a separate staircase manifest (never merged with flat `lean_manifest.json`) is a straightforward follow-up if needed for `tier="sound"` staircase saturation.
4. **Syntactic vs semantic `Sheet(0)` in `emlR`:** If `emlR` were refactored in the future to distinguish syntactic `Tree.one` (`exp` constructor) from semantic `Sheet(0)`, the 4 accidental-zero exceptions (`lawi_86`, `lawi_1161`, `lawi_1162`, `lawi_1165`) would disappear unconditionally — that would change `EML.Covering.emlR` itself, which was intentionally kept untouched here.
