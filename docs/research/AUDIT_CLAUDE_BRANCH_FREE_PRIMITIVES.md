# Cold adversarial audit: typed discovery primitives (FSQ + Jet + Path)

**Auditor:** Claude (Round 2, cold) · **Date:** 2026-12-29 · **Files changed by this audit:** only this report

**Scope:** `eml/discovery_primitives.py` (**DP**), `lean/EML/CoveringScaled.lean` (**CS**), `experiments/branch_free_primitives/run_audit.py` (**RA**), `BRANCH_FREE_DISCOVERY_PRIMITIVES.json`, `tests/test_discovery_primitives.py`

**Overall verdict: `NOT_READY_AS_A_REWRITE_OR_PRUNING_ENGINE`.** The Lean file is sound and the 1,289-law result is real under its own semantics. Four headline claims are false as written: globally cut-free Jets, exact subgoal inversion, a lift that is faithful when the phase step is below π, and completeness of the primitive set. The verifier accepts a false law.

Every `W` number below refers to an assertion in the script in the appendix. All 20 pass.

## 1. What survived attack

| Claim | Result |
|---|---|
| 1,289 / 1,289 laws pass under FSQ | **Holds, probe-true.** I re-evaluated every law at 350 digits on 34 probes (43,826 law-probe pairs): 0 disagreements, 0 exceptions. |
| Mixed Sheet/Flat inputs | **Hold, but were never tested by RA.** The 130 probes contain 0 mixed ones. I ran x-Sheet/y-Flat and the reverse on 64 points each: 0 failures. |
| Negative-real Flat inputs, `+0.0` and `-0.0` | **Hold** on the corpus (64 points each, 0 failures). |
| Syntactic `EXP` at accidental `Sheet(0)` | **Holds** for `lawi_86`. The change is real: `Tree.evalR` in Lean still uses the semantic test. |
| Jet formulas, for matching variable sort | **No error found.** Inspected op by op; the finite-difference and mpmath test covers most ops. |
| Path lifting is non-abelian | **Holds** with fine steps: the commutator loop around 0 and 1 for `log(log x)` returns exactly `-2πi`. RA never tests this; its loops are single and abelian. |
| Lean | **Holds.** 16 theorems, exit 0, no `sorry`, axioms `[propext, Classical.choice, Quot.sound]`. Two harmless `Try this: ring_nf` messages. |
| Chamber theorem | **Holds** as stated. The Python code does not enforce its hypothesis. |

## 2. Findings

### Critical

**C1. `verify_law_fsq_and_jet` accepts a false law (W1). `FALSE POSITIVE`**
DP:1328 accepts any float match within `1e-7` relative error. The 350-digit check runs only on a *mismatch*. With `K = exp(2e^e − 2e) ≈ 6×10¹⁰`, the law `K·x − log x = K·x` (10 internals per side) passes value **and** Jet on 130/130 probes. The true difference at the first probe is `−0.31 − 0.77i`. This is the absorption/near-miss class Gate 1 was built to reject.
*Fix:* confirm every accepted law in mpmath or Arb, at several probes, with cancellation-aware precision.

**C2. A verified law is not a valid rewrite rule (W2). `UNSOUND FOR REWRITING`**
The verifier compares projections only, while the next `Log` reads the sheet. Two trees can project equally and have different logs. Lean confirms this: I proved `∃ p q : Scaled, p.proj = q.proj ∧ p.log ≠ q.log`.

I wrapped both sides of all 1,289 laws in `eml(1, ·)`:

| Outcome | Laws |
|---|---:|
| Confirmed failures at 350 digits, all by `±2πi` | **17** |
| … of which the older two-sorted covering semantics also fails | 6 |
| … of which **only** the new FSQ lowering fails | **11** (10 are labelled flat-`global`) |
| Excluded: `lawi_1`, where the wrapper takes `log 0` | 1 |

Examples: `law_21`, `lawi_293`, `lawi_294`. For `law_21` the left root lowers to `F` and the right to `Q`, so the outer log uses different branches. In total 98 laws have different root sorts on the two sides. So `Scaled` fixes 7 laws at the root and breaks 11 one level up.
*Fix:* report `proj_equal` and `log_equal` separately. Only `log_equal` laws may rewrite under `Log`; the others need an explicit deck correction.

**C3. "Exact" inversion is wrong or missing (W15–W19). `UNSAFE FOR HARD PRUNING`**

| Slot | Defect |
|---|---|
| `ADD_SS_Q`, `SUB_SS_Q`, slots 0 and 1 | Declared exact (DP:111–112); `invert_subgoal` returns `None`. RA counts the declaration, so the reported 22 exact-invertible ops is really **20**. |
| `ADD_SS_Q`, `SUB_SS_Q`, slot 1 | Cannot be exact: `w2` and `w2 + 2πi` give the same `(w, r)`. |
| `PROMOTE_SQ`; `MUL_SQ` slot 0 | Ignore the residual. Impossible goals come back `exact=True`. |
| `EML_FQ` slot 1 | Ignores `goal_w ≠ a`. The returned child gives the right projection on the wrong sheet. |
| `EML_FS`, `EML_FQ` | At `a = 40` the true child 1 is recovered as 0, still `exact=True`. A hard prune would discard the right answer. |
| `MUL_F`, `DIV_F`, `POW_SF`, `MUL_QQ`, `DIV_QQ` | One near-zero probe returns `None` for the whole vector. `None` also means "unsupported", so infeasible and unknown are indistinguishable. |
| All binary ops | `child_idx` is not range-checked; `MUL_S` accepts slot 7. |

Also, `EXP` inversion is exact only if the goal already has a floor. A numeric target enters through `PROJ_S`, where the `2πik` ambiguity returns. The ambiguity is moved, not removed.

### High

**H1. "Jets are 100% branch-cut-free globally" is false (W9, W10).**
In `d(log z) = dz/z`, `z` can itself contain a log. The Jet of `log(log(eˣ − 1))` at `x = −0.5 ± i0` is `0.134 ± 0.451i`. One log is enough: `x·log x` has a Jet that jumps by `2πi` at `x = −2`. Jets remove a deck shift only if it enters additively, or passes through `exp`. *Correct claim:* "Jets are invariant under constant deck shifts of the root." A Jet pass also only shows equality up to a locally constant term.

**H2. `max_step_phase < π` certifies nothing (W12, W14).**
DP:1123 uses `cmath.phase`, which never exceeds π. For `log(x³²)` on a 33-step loop the true winding is 32; the code returns **−1** with `max_step_phase = 0.19`. That passes RA's own `< 0.2` acceptance bound. A path straight through the pole at 0 finishes without error.
*Fix:* bound the argument's variation between samples, for example with an Arb ball that excludes 0, and subdivide until it holds.

**H3. `VAR_S` with a Flat input breaks Jets and Paths (W11, W13).**
- **Jet:** DP:459 and DP:798 set `dw/dx = 1` rather than `1/x`. For `log x + x` at `x = 2` the Jet is `2`; the truth is `1.5`. The mpmath oracle has the same bug, so cross-checking cannot reveal it.
- **Path:** DP:1049 takes a principal log at every step. A full loop gives delta 0, a jump of 6.23 and `max_step_phase = 0`.

**H4. The E-007 fix is one syntactic pattern (W3).**
DP:302–305 fires only when `b = EXP(PROJ_S(s))`. The three-term version, `exp a − Log(e^{A−log x} − (e^{A−log y} − e^A))` with `A = exp a`, is equally independent of `a`. It misses the pattern, falls to `LOG_F`, and fails by `2πi`. Fully factored, its value agrees to 15 digits across `a`. The rule was shaped on the seven failing laws, so 1,289/1,289 is a fit to the corpus rather than a held-out result. Without it the score is 1,282.
*Fix:* add closed `Q ± Q` operations.

**H5. `all_cut_free` does not mean the law holds in the flat plane (W5).**
`R(y, x) = L(x)` reports `all_cut_free=True` on Sheet probes, yet its flat sides differ by `2πi` at `y = 2 + 1.2i`. Of the 189 laws the JSON counts as cut-free, **125 are not flat-global**. No Lean or Python transfer theorem covers Scaled semantics.

### Medium

| ID | Finding |
|---|---|
| **M1** | **Commutativity fails under `LOG_Q` (W6).** `log(a+b) − log(b+a) = −2πi` at `w = (0, 1+3.5i)`. Sorting `ADD_SS_Q` children during canonicalization would be unsound. |
| **M2** | **Antisymmetry has no fixed sign (W7).** `log(a−b) − log(b−a)` is `−πi` or `+πi` depending on the phase. |
| **M3** | **Avoidable overflow (W8).** `Re(w2−w1) > 709` marks a probe invalid even when the answer is finite. `Scaled(-800, …)` projecting to `−1` becomes NaN. The path evaluator raises `OverflowError`. |
| **M4** | **Swallowed exceptions (W4).** At DP:1353 an mpmath `OverflowError` leaves a law failed with no counterexample. Substituting `x := exp(exp x)` triggers this on 6 true laws. The Jet branch (DP:1393) instead reports an exception as a confirmed counterexample. |
| **M5** | **Fail-open skips.** Jets above `1e12` count as matching (DP:1365). One valid probe is enough to pass (DP:1401). In this corpus every law had at least 129. |
| **M6** | **Signed zero (W20).** `LOG_F(NEG_F(1))` is `−πi` in NumPy and `+πi` in mpmath. Lean's principal value is `+πi`. `Log(exp(−πi))` is still `−πi` even in the mpmath path, from rounding. Gate 0's exact-phase evaluator is not used. |
| **M7** | **`cut_free` is stricter than documented.** `Re(r) > 0` is sufficient, not "iff" (DP:116): 1,030 of 21,924 `LOG_Q` site-probes are off the cut yet flagged. |
| **M8** | **False docstring.** DP:241 says the lifter emits `EML_FQ`. It never does. With Sheet variables, the corpus uses 11 of the 36 primitives. |

### Low

- Constants evaluated with an empty environment raise `StopIteration`.
- `DECK` without a parameter is accepted, then crashes at evaluation.
- Recursive traversal fails on a chain of depth 1,500.
- Unused `param` values defeat hash-consing: `ONE` with a junk parameter is a second node.
- RA's `const_shift_2pi_i` control compares a law with itself. The other four law controls are easy; none is a near miss.
- RA's "20-node" benchmark graph has 12 nodes. I did not re-time it, and it has no baseline to compare against.

## 3. Factoring by `w1` or by `max_re`?

I patched `SUB_SS_Q`/`ADD_SS_Q` in memory and reran the corpus on the 87 all-Sheet probes.

| Variant | Laws passing (float) | `all_cut_free` | Behaviour at the wall `Re w1 = Re w2` |
|---|---:|---:|---|
| Current, factor `w1` | 1,289 | 460 | No jump at the wall for phase ±1.2; the cut sits where `exp(w2−w1) > 1` |
| Tropical `max_re`, `+iπ` on swap | 1,289 | 510 | **Jumps by `2πi` with `cut_free=True` on both sides** |
| Dominant-term arithmetic, `w1` branch restored | 1,289 | 510 | Same function as the current one |

- **The 189 figure is mostly a probe artifact.** It mixes in Flat-variable probes, where every variable log is a `LOG_F`. On Sheet probes the count is 460. Only 510 laws have no `LOG_F` site, so 510 is the ceiling for any refactoring of `SUB_SS_Q`.
- **`max_re` makes the flag vacuous.** It moves the cut onto the wall, where `Re(r) > 0` cannot see it. The 50 extra laws are not better verified.
- **Recommendation:** keep the `w1` branch as the definition, *compute* it through the dominant term with an integer deck correction, and record the chamber and wall margin. My prototype had worst relative error `2.0e-16` over 3,000 random pairs with `Re w` in ±800, and returns `710 + πi` where the current code returns NaN.
- **`max_re` is still useful** as a separate `LSE_S` op, where it restores commutativity away from ties.

## 4. Lean

The theorems are correct. The prose around two of them is not.

1. **`wall_crossing_monodromy` (CS:215) does not prove an obstruction.** The `2πi` comes from choosing `w2 + iπ`. Choosing `w2 − iπ` makes the difference **0** on the same range; I proved this from the repo's own theorem, with standard axioms. An obstruction needs both signs of φ, or a proof that no continuous branch exists around the zero.
2. **`F₂` is misapplied.** The monodromy of `log(1 − u)` factors through `ℤ`. The non-abelian case needs a nested log, and nothing in Lean addresses it.
3. **`e007_family_scaled_indep` is about `emlScaled`.** Python emits `SUB_SS_Q` for these laws. The needed bridge, `emlScaled a (exp w) = subSheet a w`, is missing but short.
4. **Not imported.** `lean/EML.lean` imports `EML.Covering` but not `EML.CoveringScaled`, so the default target and any import-based axiom audit skip it.

**Missing theorems, in order of value:**
- a typed `Term` with `evalFSQ`, a proof that lowering is correct, and `rfl` bindings from Python;
- a flat-transfer theorem for `Scaled`, extending `NoSheetWrap`;
- congruence: equal logs are preserved in every context;
- syntactic `EXP` semantics, replacing the `if w = 0` test;
- Jet correctness, and invariance under a root deck shift only;
- holomorphy of `Scaled.log` on the open chamber;
- commutativity and antisymmetry with their explicit deck corrections;
- inverse soundness, including the `2πik` family;
- closed `Q ± Q` operations.

## 5. Completeness

**Expressiveness:** with field operations, `exp`, `log` and constants, the set can *express* the elementary functions; inverse trig follows from `log` and `sqrt`. **As a discovery system it is not complete or exhaustive.** Non-elementary functions (`Γ`, `erf`, `ζ`, Lambert `W`) cannot be expressed at all.

| Area | Missing |
|---|---|
| `Q` algebra | `ADD_QQ`, `SUB_QQ`, `NEG_Q`, `INV_Q`, `POW_QF`, `SQRT_Q`, `DECK_Q`, `EML_QS`, and `F → Q` promotion |
| Tropical | `LSE_S` and `LDE_S` (dominant-factored), n-ary sums, chamber and wall-margin metadata |
| Stable numerics | `EXPM1`, `LOG1P`, scaled projection, balanced `(w, r)` normalization |
| Elementary | `TAN`, `TANH`, `ASIN`, `ACOS`, `ATAN`, `ASINH`, `ACOSH`, `ATANH` with declared branches; `INV_F`, `SQR_F`, `POW_INT` |
| Constants | Exact integers, rationals, `π`, `e` |
| Real structure | `CONJ`, `RE`, `IM`, `ABS`, `ARG`, `MAX`, `MIN`; these are not holomorphic, so they need real Jets |
| Branch data | `UNWIND` (the floor `K`), `PRINCIPAL_S` (`F → S`), `LOG_Q` with an explicit floor |
| Special functions | `LAMBERT_W(k)`, `GAMMA`, `LOGGAMMA`, `ERF`, `POLYLOG` as opaque typed ops |
| Lowering | `LOWER_TO_EML` with operation counts, domain guards and Lean binding. Without it a DAG discovery is not an EML tree. |

**Missing or incorrect inverses.** Use a result type of `Exact`, `Family(2πik)`, `Infeasible` or `Unknown`, with an error bound:

| Op | Correct inverse |
|---|---|
| `SUB_SS_Q`, slot 0 | `w1 = goal_w`, then check `r = 1 − exp(w2 − w1)` |
| `SUB_SS_Q`, slot 1 | `w2 = w1 + log(1 − r) + 2πik`; infeasible at `r = 1` |
| `ADD_SS_Q` | As above with `r − 1` in place of `1 − r` |
| `EML_FS`, left | `a = log(goal + w) + 2πik` |
| `EML_FQ` | Left: `a = goal_w`, then check. Right: `b = exp(a)(1 − r)`, only if `a = goal_w` |
| `PROJ_S` | `w = log(goal) + 2πik`; infeasible at 0 |
| `LOG_F` | `z = exp(goal)`, only if `−π < Im goal ≤ π`; otherwise a sound prune |
| `LOG_Q`, `PROJ_Q` | One free parameter: fix `w`, solve for `r`, check the principal strip |
| `SIN_F`, `COS_F`, `SINH_F`, `COSH_F` | Two-branch periodic families |

**Rewrites.** None are applied today: `a+b` and `b+a`, `NEG(NEG x)`, and `LOG_S(EXP x)` all stay distinct.

- **Safe now:** `LOG_S∘EXP`, `EXP∘LOG_S`, double `NEG_F` and `INV_S`, commutativity/associativity of `MUL_S` and `ADD_F`, `DECK` fusion, `SQRT_S∘SQR_S`, `LOG_S(MUL_S) → ADD_F`, `PROJ_Q∘PROMOTE_SQ → PROJ_S`, `LOG_Q∘PROMOTE_SQ → LOG_S`, and `MUL_SQ(s, ADD_SS_Q(a,b)) → ADD_SS_Q(s·a, s·b)`.
- **Only with a deck correction:** swapping `ADD_SS_Q` or `SUB_SS_Q` children, `LOG_Q(MUL_QQ) → sum`, `LOG_Q(DIV_QQ) → difference`, `LOG_F(PROJ_S s) → LOG_S s`.

## 6. Prioritized fixes

| # | Action | Closes | Accept when |
|---:|---|---|---|
| 1 | Confirm accepted laws at high precision; return `PASS`, `FAIL` or `UNKNOWN`; remove both `except` shortcuts and the `1e12` Jet skip | C1, M4, M5 | W1 is rejected; W4 passes or returns `UNKNOWN` |
| 2 | Compare logs as well as projections; mark each law `root_only` or `congruent` | C2 | The 17 laws are `root_only` and cannot fire under `Log` |
| 3 | Replace `exact: bool` with the four-way result; add round-trip property tests for every declared slot | C3 | W15–W19 fixed; the spec count is computed from the tests |
| 4 | Fix the `VAR_S` Jet and Path in all three evaluators | H3 | W11 gives 1.5; W13 gives `2πi` |
| 5 | Certify path steps with enclosures and subdivision; raise at poles | H2 | W12 gives 32 or refuses; W14 raises |
| 6 | Add closed `Q ± Q`, then lower *every* subtraction through one rule | H4 | W3 passes; score a held-out set of n-term families |
| 7 | Compute `SUB_SS_Q`/`ADD_SS_Q` through the dominant term with a deck correction | M3 | W8 returns finite values |
| 8 | Use Gate 0 exact phases at `LOG_F` and `LOG_Q` | M6 | W20 agrees with Lean |
| 9 | Import `CoveringScaled` in `EML.lean`; add the bridge, transfer and congruence theorems | H5, §4 | Default build and axiom audit cover them |
| 10 | Add safe rewrites, `LOWER_TO_EML`, then the missing ops | §5 | Each rule has a Lean theorem or a stated grade |
| 11 | Generate the op table once (value, Jet, inverse) for NumPy, mpmath and Path | M8, H3 | No op semantics is written three times |

Items 1–4 should land before any search uses this module. They are local changes; items 6 and 9 are the substantial ones.

**Wording to correct now**

| Current | Supported |
|---|---|
| "Complete Exhaustive Typed Primitives" | "A typed primitive set that can express the elementary functions" |
| "Jets annihilate all outer branch cuts globally" | "Jets are invariant under constant deck shifts of the root" |
| "`< pi` => faithful lift" | "Faithful only if the true phase change per step is below π, which is not checked" |
| "Global Resolution of the E-007 Family" | "Resolves the two-term family under Scaled semantics; not a flat-plane result" |
| "Exact Topological Obstruction Theorem" | "Computes the offset between two chosen charts" |
| "1,289 / 1,289" | "1,289 / 1,289 probe-true at the root under FSQ; 17 fail inside a further `Log`" |

## 7. Limits of this audit

- The corpus results are probe evidence, not proofs. The high-precision recheck used 34 of RA's 130 probes per law.
- The context test used one wrapper, `eml(1, ·)`, so 17 is a lower bound on incongruent laws.
- I tested three substitutions for `x`. Two gave no failures; the third gave the six in M4.
- I did not re-time the throughput figures or review the literature for novelty.

## Appendix: executable witnesses

Save as `w.py` and run from the repository root with `PYTHONPATH=. .venv/bin/python w.py`.

```python
"""Run from the repo root: PYTHONPATH=. .venv/bin/python w.py   (every line asserts the defect it names)"""
import cmath, math, numpy as np
from eml.covering import _MULTI_SHEET_PROBES, parse_prefix as p, wide_probes
from eml.tree import EML as E
from eml.discovery_primitives import *
S, F = Sort.SHEET, Sort.FLAT; A = lambda *v: np.array(v, dtype=complex); O = A(1); tp = 2j * math.pi
P = list(_MULTI_SHEET_PROBES) + wide_probes(120, seed=20261229); SP = [q for q in P if q["x"].is_sheet and q["y"].is_sheet and q["z"].is_sheet]
one, x, e = p("1"), p("x"), p("E 1 1"); V = lambda l, r, q=P, **k: verify_law_fsq_and_jet(l, r, q, **k)
def ok(tag, c, *info): assert c, tag; print("CONFIRMED", tag, *info)
def J(d, n, z, s=F): return eval_dag_vec(d, n, {"x": (A(z), s)}, compute_jet=True, jet_vars=("x",)).jets["x"][0]
# W1  false law  K*x - log x = K*x,  K = exp(2e^e - 2e) ~ 6e10
A1 = E(e, E(E(one, x), one)); T = E(e, E(E(one, E(A1, one)), one)); r = V(E(T, x), E(T, one))
ok("W1 false positive on value AND jet", r["val_passed"] and r["jet_passed"], "valid", r["valid_probes"])
# W2  passes as a law, fails one Log deeper; the Scaled layer introduces it
l21, r21 = p("E E 1 E E 1 E x E x 1 1 y"), p("E E 1 E E 1 E x y 1 E x 1")
c = V(E(one, l21), E(one, r21)); c2 = V(E(one, l21), E(one, r21), use_scaled=False)
ok("W2 law_21 not a congruence", V(l21, r21)["val_passed"] and not c["val_passed"] and c2["val_passed"], c["val_counterexample"])
# W3  three-term member of the shared-scale family falls to LOG_F
g = lambda a: E(a, E(E(a, x), E(E(E(a, p("y")), E(E(E(a, one), one), one)), one)))
c = V(g(p("z")), g(one), SP); ok("W3 three-term false negative", not c["val_passed"] and c["jet_passed"], c["val_counterexample"])
# W4  true law instance rejected: the mp oracle overflows and the exception is swallowed
m = {"x": p("E E x 1 1")}
def sub(t): return m["x"] if t == x else (t if not isinstance(t, EML) else E(sub(t.left), sub(t.right)))
c = V(sub(p("E x E E x E 1 E E x 1 x 1")), sub(p("E 1 E E 1 E 1 E E x 1 x 1")))
ok("W4 swallowed mp exception", not c["val_passed"] and c["val_counterexample"] is None)
# W5  all_cut_free=True, false in the flat plane
c = V(p("E y E E y x 1"), p("E 1 E E 1 x 1"), SP); X, y = .7 + .4j, 2 + 1.2j; L = lambda b: cmath.exp(b) - cmath.log(cmath.exp(cmath.exp(b) - cmath.log(X)))
ok("W5 cut_free is not a flat certificate", c["val_passed"] and c["all_cut_free"] and abs(L(y) - L(1) - tp) < 1e-9, L(y) - L(1))
d = TypedDag(); xs, ys, xf = d.var_s("x"), d.var_s("y"), d.var_f("x")
def ev(n, a, b): return eval_dag_vec(d, n, {"x": (A(a), S), "y": (A(b), S)})
# W6-W8  Scaled algebra
w = ev(d.log_q(d.add_ss_q(xs, ys)), 0, 1 + 3.5j).w[0] - ev(d.log_q(d.add_ss_q(ys, xs)), 0, 1 + 3.5j).w[0]; ok("W6 log(a+b) != log(b+a)", abs(w + tp) < 1e-9, w)
D = d.sub_f(d.log_q(d.sub_ss_q(xs, ys)), d.log_q(d.sub_ss_q(ys, xs))); s = [ev(D, 0, .5 + 1j * k).w[0] for k in (1, -1)]; ok("W7 log(a-b)-log(b-a) flips +-i pi", abs(s[0] + s[1]) < 1e-9 and abs(s[0]) > 3, s)
ok("W8 finite answer lost to overflow", not ev(d.proj_q(d.sub_ss_q(xs, ys)), -800, 0).valid[0] and not ev(d.log_q(d.sub_ss_q(xs, ys)), 0, 710).valid[0])
# W9-W11  Jets
n = d.log_f(d.log_q(d.sub_ss_q(d.exp(xf), d.one()))); s = [J(d, n, -.5 + 1j * k) for k in (1e-9, -1e-9)]; ok("W9 jet of log(log(e^x-1)) jumps", abs(s[0] - s[1]) > .9, s)
n = d.mul_f(xf, d.log_f(xf)); s = [J(d, n, -2 + 1j * k) for k in (1e-12, -1e-12)]; ok("W10 jet of x*log x jumps by 2 pi i", abs(s[0] - s[1] - tp) < 1e-9)
n = d.add_f(d.log_s(xs), xf); ok("W11 VAR_S chain rule on FLAT env: d(log x + x) at 2", J(d, n, 2) == 2, "true 1.5")
# W12-W14  path lifting
z = xf
for _ in range(5): z = d.mul_f(z, z)
loop = lambda N: [{"x": (cmath.exp(tp * k / N), F)} for k in range(N + 1)]
n = d.log_f(z); q = eval_dag_path(d, n, loop(33)); ok("W12 aliasing: x^32 winding", round(q.cut_site_windings[n]) == -1 and q.max_step_phase < .2, "reports -1, max step", q.max_step_phase)
q = eval_dag_path(d, d.log_s(xs), loop(128)); ok("W13 VAR_S/FLAT path not lifted", abs(q.monodromy_delta) < 1e-9 and q.max_step_phase == 0)
q = eval_dag_path(d, d.log_f(xf), [{"x": (complex(v), F)} for v in np.linspace(-1, 1, 100)]); ok("W14 straight through x=0, no error", q.max_step_phase > 3.14)
# W15-W19  subgoals
G = lambda *a, **k: invert_subgoal(*a, **k)
ok("W15 declared exact, unimplemented", all(G(o, A(1), A(.7), i, (A(.5), O)) is None for o in ("ADD_SS_Q", "SUB_SS_Q") for i in (0, 1)))
s = [ev(d.sub_ss_q(xs, ys), 0, b) for b in (.3 + 1j, .3 + 1j + tp)]; ok("W16 SUB_SS_Q slot 1 is not injective", abs(s[0].r[0] - s[1].r[0]) < 1e-12 and s[0].w[0] == s[1].w[0])
ok("W17 infeasible goals returned exact", G("PROMOTE_SQ", O, A(5), 0).exact and G("MUL_SQ", O, A(5), 0, (A(0), A(3))).exact)
b = G("EML_FQ", A(0), A(2), 1, (A(tp), O)); ok("W18 EML_FQ inverse is off by a sheet", b.exact, "goal w=0, forward w=", tp)
b = G("EML_FS", np.exp(A(40)) - 1, O, 1, (A(40), O)); ok("W19 'exact' inverse returns 0, truth is 1", b.exact and b.w[0] == 0)
# W20  signed zero
n = d.log_f(d.neg_f(d.proj_s(d.one()))); u = eval_dag_vec(d, n, {"x": (O, F)}).w[0]; v = complex(eval_dag_mp(d, n, {"x": (1, F)})[0]); ok("W20 Log(-1): numpy vs mp oracle", abs(u - v + tp) < 1e-9, u, v)
```

Lean, run from `lean/` with `lake env lean N.lean`. Both theorems use only `propext`, `Classical.choice` and `Quot.sound`.

```lean
import EML.CoveringScaled
open EML.CoveringScaled Complex
-- A choice of floor for the right-hand chart that makes the "jump" vanish: the repo theorem's 2πi is a convention.
theorem no_jump (w₁ : ℂ) (φ : ℝ) (h0 : 0 < φ) (h2 : φ < 2 * Real.pi) :
    ((w₁ + (φ:ℂ)*I - (Real.pi:ℂ)*I) + Complex.log (1 - Complex.exp (w₁ - (w₁ + (φ:ℂ)*I))))
      - (Scaled.subSheet w₁ (w₁ + (φ:ℂ)*I)).log = 0 := by
  have h := Scaled.wall_crossing_monodromy w₁ φ h0 h2
  simp only at h
  linear_combination h
-- Scaled.log does not descend to the projected value.
theorem log_not_of_proj : ∃ p q : Scaled, p.proj = q.proj ∧ p.log ≠ q.log := by
  refine ⟨⟨0,1⟩, ⟨2*Real.pi*I,1⟩, ?_, ?_⟩
  · simp [Scaled.proj, Complex.exp_two_pi_mul_I]
  · simp [Scaled.log, Real.pi_ne_zero]
#print axioms no_jump
#print axioms log_not_of_proj
```
