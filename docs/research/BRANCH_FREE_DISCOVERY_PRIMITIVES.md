# FSQJP Typed Discovery Primitives: Post-Audit Architecture & Verification

**Date:** 29 December 2026 · **Cost:** `$0`, local · **Code:** [discovery_primitives.py](../../eml/discovery_primitives.py) · **Lean 4:** [CoveringScaled.lean](../../lean/EML/CoveringScaled.lean) · **Claude Cold Audit:** [AUDIT_CLAUDE_BRANCH_FREE_PRIMITIVES.md](AUDIT_CLAUDE_BRANCH_FREE_PRIMITIVES.md) · **Data:** [BRANCH_FREE_DISCOVERY_PRIMITIVES.json](BRANCH_FREE_DISCOVERY_PRIMITIVES.json) · **Tests:** [test_discovery_primitives.py](../../tests/test_discovery_primitives.py)

## 1. Mathematical Architecture: Why `Flat`, `Sheet`, `Scaled`, `Jet`, and `Path`

No single static pointwise coordinate system can eliminate branch cuts globally across arbitrary nested $\log(\text{sum})$ expressions:
- **0 punctures ($\mathbb{C}$, $\pi_1 = 0$):** **`Flat` (`F`)** — exact for addition/subtraction and entire functions (`sin, cos, sinh, cosh`), blind to winding around $0$.
- **1 puncture ($\mathbb{C}^\times$, $\pi_1 = \mathbb{Z}$):** **`Sheet` (`S`)** — universal cover $\widetilde{\mathbb{C}^\times}$ (`Sheet(w)` storing unwrapped $w = u + i\theta$), eliminating branch cuts for syntactic `EXP`, `LOG_S`, multiplication, division, reciprocals, powers, roots, and deck shifts.
- **Factored additive-spiral (`Sheet × Flat`):** **`Scaled` (`Q`)** — `(w, r)` representing $e^w \cdot r$, closed under `Q ± Q`, `Q * Q`, `Q / Q`, `S * Q`, `NEG_Q`, `INV_Q`, `DECK_Q`, and `POW_Q_INT`. Computed **overflow-free** via the Lean-proved **Real-Shift Gauge Symmetry** `(w, r) ↦ (w + t, e^{-t} r)` for $t = \max(0, \mathrm{Re}(w_2 - w_1)) \in \mathbb{R}$, which preserves BOTH `.proj` and `.log` identically (zero $2\pi i$ shift even on $(-\infty, 0)$).
- **2+ punctures ($\mathbb{C} \setminus \{0, 1, \dots\}$, $\pi_1 = F_m$):** Subtraction inside `Log` ($\log(e^a - e^b) = a + \log(1 - e^{b-a})$) introduces a second puncture where $e^a = e^b$. Lean theorem `wall_crossing_no_constant_chart` proves that no single constant chart offset $c \in \mathbb{C}$ eliminates the Stokes wall jump on both $\varphi \in (0, 2\pi)$ and $\varphi \in (-2\pi, 0)$ simultaneously. Handling arbitrary wall crossings and nested $\log(\log(\cdots))$ requires two orthogonal extensions:
  - **`Jet` (`J`):** Forward-mode 1-forms `(d/dx, d/dy)`. Invariant under **constant root deck shifts** and additive branch jumps (not globally cut-free when a cut-bearing `Log` feeds multiplicatively, e.g. $x \log x$, or into another `Log`).
  - **`Path` (`P`):** Adaptive midpoint-subdivided homotopy lifting (`eval_dag_path_certified`) with zero-exclusion chord enclosures and aliasing checks, recovering exact non-abelian $F_2$ monodromy and rejecting paths through poles.

## 2. Typed Primitive Inventory (`55` Primitives, `4` Explicit Cut/Wall Boundaries)

| Category | Sort | Primitives | Cut Status |
|---|---|---|---|
| **Leaves & Constants (`9`)** | `S` / `F` | `ONE`, `I_UNIT`, `NEG_ONE`, `E_S`, `ZERO`, `PI_F`, `CONST_INT(k)`, `VAR_S(name)`, `VAR_F(name)` | Cut-free |
| **Spiral Group `S` (`10`)** | `S` / `F` | `EXP` (syntactic), `LOG_S`, `MUL_S`, `DIV_S`, `INV_S`, `NEG_S`, `SQR_S`, `SQRT_S`, `POW_SF`, `DECK(k)` | Cut-free |
| **Flat Additive & Elementary `F` (`16`)** | `F` | `ADD_F`, `SUB_F`, `NEG_F`, `MUL_F`, `DIV_F`, `INV_F`, `SQR_F`, `EXPM1_F`, `SIN_F`, `COS_F`, `TAN_F`, `SINH_F`, `COSH_F`, `TANH_F`, `PROJ_S`, `EML_FS` | Cut-free off poles |
| **Closed Scaled `Q` (`16`)** | `Q` / `F` | `PROMOTE_SQ`, `PROMOTE_FQ`, `NEG_Q`, `INV_Q`, `DECK_Q(k)`, `POW_Q_INT(k)`, `MUL_SQ`, `DIV_SQ`, `MUL_QQ`, `DIV_QQ`, `ADD_SS_Q`, `SUB_SS_Q`, `ADD_QQ`, `SUB_QQ`, `EML_FQ`, `PROJ_Q` | Cut-free (real-shift balanced) |
| **Explicit Cut / Wall Boundaries (`4`)** | `Q` / `F` | **`LSE_S`** (tropical wall on $\mathrm{Re}\,w_1 = \mathrm{Re}\,w_2$), **`LOG_Q`** (cut-free sufficient chamber $\mathrm{Re}\,r > 0$), **`LOG_F`**, **`LOG1P_F`** | **Explicit boundary ops** |

- **Safe canonicalization (`TypedDag(canonicalize=True)`):** Applies only provably deck-preserving rewrites (`LOG_S∘EXP`, `EXP∘LOG_S`, `INV_S∘INV_S`, `SQRT_S∘SQR_S`, `DECK` fusion, commutativity of `MUL_S`/`ADD_F`/`MUL_F`/`LSE_S`, `MUL_SQ` distribution into `ADD_SS_Q`/`SUB_SS_Q`). Never swaps `ADD_SS_Q` or `SUB_SS_Q` children.
- **EML Lowering (`lower_dag_to_eml`):** Lowers typed DAGs back to pure `eml.tree.Node` with exact DAG gate count, cut-boundary node list, and dropped-deck counter.

## 3. Round-2 Claude Cold Audit Resolution (`20/20` Witnesses Closed)

Claude's cold audit ([AUDIT_CLAUDE_BRANCH_FREE_PRIMITIVES.md](AUDIT_CLAUDE_BRANCH_FREE_PRIMITIVES.md)) surfaced 3 Critical, 5 High, 8 Medium, and 6 Low defects across 20 executable witnesses (`W1–W20`). Every finding was fixed and locked in [test_discovery_primitives.py](../../tests/test_discovery_primitives.py) (`14/14` PASS):

| Audit ID | Defect Caught by Claude | Fix Implemented & Verified |
|---|---|---|
| **C1 / M4 / M5** (`W1`, `W4`) | `K·x - log x = K·x` ($K \approx 6\times 10^{10}$) passed float check; mpmath exceptions swallowed; `>1e12` Jets fail-open skipped | Mandatory `mpmath` confirmation (`120→350` dps) on accepted laws; tri-state `PASS \| FAIL \| UNKNOWN`; `W1` now `FAIL`, `W4` returns `PASS`/`UNKNOWN` (never fake `FAIL`) |
| **C2** (`W2`) | Projection-equal laws (17 under `eml(1, ·)`, e.g. `law_21`) fail by `±2πi` under an outer `Log` | Verifier now checks BOTH `proj` AND `log`, tagging `CONGRUENT` (`1,205`) vs `ROOT_OR_EXP_ONLY` (`83`) vs `UNKNOWN` (`1`, `lawi_1` at `log 0`) |
| **C3** (`W15–W19`) | Missing `ADD_SS_Q`/`SUB_SS_Q` inverses; infeasible goals returned `exact=True`; cancellation at `a=40` returned `0` as `exact=True` | Replaced `exact: bool` with 4-way `SubgoalStatus` (`EXACT \| FAMILY_2PI_I \| INFEASIBLE \| UNKNOWN`), cancellation guard, strict `child_idx` check, and live property tests (`31` `EXACT` + `2` `FAMILY_2PI_I` ops verified) |
| **H1 / H3 / M6** (`W9–W11`, `W13`, `W20`) | `Jet` overclaimed globally cut-free; `VAR_S` on `Flat` input gave `dw/dx = 1` instead of `1/x` and didn't unwrap paths; `log(-1 - 0j)` gave `-πi` in NumPy vs `+πi` in Lean | Corrected Jet scope; fixed `VAR_S` chain rule (`1.5` on `log x + x` at `2`) & path unwrapping (`2πi` loop); canonicalized `-0.0j` on `(-∞, 0)` to `+πi` matching Lean & `mpmath` |
| **H2** (`W12`, `W14`) | Discrete `max_step_phase < π` missed `x^32` aliasing (`-1`) and pole crossing through `x = 0` | Added `eval_dag_path_certified` with adaptive midpoint subdivision, zero-exclusion chord balls, and aliasing check (`x^32` returns exact `32` via `495` subdivisions; `x = 0` crossing raises `ZeroDivisionError`) |
| **H4 / M3** (`W3`, `W8`) | 3-term shared-scale E-007 family missed 2-term syntactic pattern; overflow at `Re(w2-w1) > 709` | Added closed `ADD_QQ`/`SUB_QQ` + real-shift gauge balancing `t = max(0, Re(w2-w1))`; both held-out 3-term (`W3`) and 4-term families `PASS`, and `W8` (`-800`, `+710`) evaluates finite & exact |
| **Lean §4** | `EML.CoveringScaled` not imported in `EML.lean`; one-sided wall jump was convention-dependent; missing `emlScaled`/`subSheet` bridge & transfer theorem | Imported `EML.CoveringScaled` in `lean/EML.lean` (`lake build EML` + `AxiomAudit.lean`: `0` violations across `181` modules); proved `log_realShift`, `emlScaled_exp_eq_subSheet`, `e007_three_term_indep`, two-sided `wall_crossing_no_constant_chart`, `log_not_of_proj`, and `scaled_flat_transfer` |

## 4. Verified Quantitative Results ([BRANCH_FREE_DISCOVERY_PRIMITIVES.json](BRANCH_FREE_DISCOVERY_PRIMITIVES.json))

| Metric | Measured Result | Epistemic Grade |
|---|---|---|
| `corpus/laws.jsonl.gz` (`1,289` laws × `122` probes incl. mixed Sheet/Flat + `mpmath` confirmation) | **`1,289 / 1,289` `proj_verdict = PASS`**, **`1,289 / 1,289` `jet_verdict = PASS`** (`13.34 s` total) | Probe + high-precision confirmed (not Lean proofs of all 1,289) |
| Rewrite congruence split (`CONGRUENT` vs `ROOT_OR_EXP_ONLY`) | **`1,205` `CONGRUENT`**, **`83` `ROOT_OR_EXP_ONLY`**, **`1` `UNKNOWN`** (`lawi_1` hits `log 0`) | Probe + high-precision confirmed |
| E-007 2-term (`7/7`) + held-out 3-term (`W3`) + held-out 4-term shared-scale families | **All `PASS`** (value + Jet) under Scaled semantics | 2-term & 3-term `PROVED_LEAN4`; 4-term probe + mpmath |
| Adversarial negative controls (`W1` near-miss + 3 false identities) | **`4 / 4` `FAIL` (0% false positives)** | Executable check |
| Certified path lifting (`W12` `x^32`, `W14` pole, non-abelian commutator on `log(log x)`) | `W12 → 32`, `W14 → ZeroDivisionError`, commutator `A·B·A⁻¹·B⁻¹ → -2πi` | Executable check |
| Throughput (`law_63` LHS, `16,384` probes, NumPy float64) | **`9.39 ms` (`22.7M` node-evals/sec, `1.71×` faster than `eval_covering_vec` `16.10 ms`)**; `12.13 ms` with 2-var Jets | Local CPU benchmark |
| Lean 4 (`lean/EML/CoveringScaled.lean` imported in `lean/EML.lean`) | **`21` theorems, `0 sorry`, `0` warnings, `[propext, Classical.choice, Quot.sound]`** | `PROVED_LEAN4` |

## 5. Honest Scope Limits

- **Not a flat-plane equivalence:** Laws verified under FSQ/Scaled (`1,289/1,289` root-level) apply to `Scaled`/`Sheet` semantics; transfer to flat principal-branch `Tree.eval` requires `NoSheetWrap` / `scaled_flat_transfer` (`Im(q.log) ∈ (-π, π]`).
- **Elementary functions only:** Non-elementary special functions (`Γ`, `erf`, `ζ`, Lambert `W`) require opaque typed ops if added later.
- **Not yet wired into neural search:** Next concrete integration step is wiring `TypedDag` + `SubgoalStatus` into `eml/dag_formula_hunter.py` and benchmarking solved-at-budget against Exp 36.
