# Universal-Covering ("Spiral Staircase") Semantics & Zero-Rerun Lawbook Lift

[Lean formalization](../../lean/EML/Covering.lean) · [Python implementation](../../eml/covering.py) · [Unit tests](../../tests/test_covering.py) · [Machine-readable audit](COVERING_LAWBOOK_LIFT.json) · [Category theory](../../docs/CATEGORY_THEORY_AND_ALGEBRAS.md)

## Core mathematical structure

In the flat punctured plane $\mathbb{C}^\times$, looping around $0$ returns to the same point and forgets the total angle turned, so $\mathrm{Log}(\exp w) = w - 2\pi i K(w)$ jumps across $(-\infty, 0)$. Lifting $\mathbb{C}^\times$ onto its universal cover (the Riemann surface of the logarithm, $\widetilde{\mathbb{C}^\times} \cong \mathbb{R}_{>0} \times \mathbb{R} \cong \mathbb{C}$, stored as unwrapped log-polar coordinates $w = u + i\theta$ with size $r = e^u$ and total angle $\theta$) eliminates the branch cut on $\exp$, $\mathrm{Log}$, multiplication, division, and powers.

Because $\widetilde{\mathbb{C}^\times}$ is a multiplicative group rather than a vector space, subtraction in $\mathrm{eml}(a, b) = \exp(a) - \mathrm{Log}(b)$ does not lift canonically onto the staircase. The exact core algebra is therefore **two-sorted** over $\pi : \widetilde{\mathbb{C}^\times} \to \mathbb{C}^\times \hookrightarrow \mathbb{C}$:

- **`Sheet(w)`**: point $(e^{\mathrm{Re}\,w}, \mathrm{Im}\,w)$ on $\widetilde{\mathbb{C}^\times}$, with covering projection $\pi(\mathrm{Sheet}(w)) = e^w$, deck action $\mathrm{deck}_k(\mathrm{Sheet}(w)) = \mathrm{Sheet}(w + 2\pi i k)$, and exact cut-free logarithm $\mathrm{Log}_R(\mathrm{Sheet}(w)) = w$.
- **`Flat(z)`**: additive value $z \in \mathbb{C}$, with $\pi(\mathrm{Flat}(z)) = z$ and principal logarithm $\mathrm{Log}_R(\mathrm{Flat}(z)) = \mathrm{Log}_{\mathrm{prin}}(z)$.
- **`emlR(a, b)`**: when $b = \mathrm{Sheet}(0)$ (`1` on floor `0`), $\mathrm{emlR}(a, \mathrm{Sheet}(0)) = \mathrm{Sheet}(\pi(a))$ stays on the staircase; otherwise $\mathrm{emlR}(a, b) = \mathrm{Flat}(e^{\pi(a)} - \mathrm{Log}_R(b))$.

A branch cut (unwinding floor $K \in \mathbb{Z}$) can therefore **only** enter when a genuine additive `Flat` value is fed into `Log`—and along continuous trajectories even that is removed by homotopy path-lifting (`eval_covering_path`).

## Lean 4 theorems (`lean/EML/Covering.lean`)

Compiled cleanly with `lake build EML.Covering` (zero edits to `EML.Basic` or any existing Lean module; standard axioms `[propext, Classical.choice, Quot.sound]`, zero `sorry`):

| Theorem | Statement (informal) |
|---|---|
| `proj_emlR` | `(emlR a b).proj = exp(a.proj) - b.log` unconditionally |
| `log_template_global` | `(L(x)).proj = x.log` for **every** `x : Lifted` (no `OffCut` or `InStrip`) |
| `log_template_at_neg_one` | At `x = sheet(πi)` (`x.proj = -1`), `(L(x)).proj = +πi` (no sign flip) |
| `lift_collapse_global` | `(R(y, x)).proj = x.log` for **every** complex `y` and sheet `x` |
| `log_template_exp_global` | `(L(exp(w))).proj = w` for **every** `w : ℂ` on **every** floor |
| `log_mul_global` / `log_inv_global` | Zero multiplicative/inversion cocycle on $\widetilde{\mathbb{C}^\times}$ |
| `emlR_deck_left` / `emlR_left_log_template_deck` | Left-slot whiskering kills deck shifts globally |
| `evalR_proj_eq_eval` | **Zero-rerun transfer:** under `NoSheetWrap`, `π(t.evalR env) = t.eval (projEnv env)` |

## Zero-rerun offline lift of `corpus/laws.jsonl.gz` (1,289 laws)

Running `python3 -m eml.covering --lift-corpus corpus/laws.jsonl.gz --out docs/research/COVERING_LAWBOOK_LIFT.json` (about 30 s, zero re-mining, zero GPU calls) first applies 10 fixed multi-sheet probes (floors `−2..+2`, exact negative real axis on floors `0` and `−1`, and flat additive inputs). Laws that pass are then tested on 600 seeded random probes, and each float mismatch is confirmed at 350 digits before it counts:

| Flat-plane label | Total | `flat_global` | `staircase_lifted_global` | `wide_probe_counterexample` | `genuine_additive_cut` |
|---|---:|---:|---:|---:|---:|
| `global` | 614 | 614 | 0 | 0 | 0 |
| `real-line` | 663 | 0 | **657** | **4** | **2** |
| `half-plane` | 9 | 0 | **9** | 0 | 0 |
| `strip` | 2 | 0 | **2** | 0 | 0 |
| `imag-axis` | 1 | 0 | 0 | 0 | **1** |
| **Total** | **1,289** | **614** | **668** | **4** | **3** |

> **Correction (24 December 2026, [E-007](../../ERRATA.md)).** This report first claimed `671` lifted laws from the 10 fixed probes alone. `lawi_932`, `lawi_960` and `lawi_1156` passed those 10 but fail elsewhere by `2πi·k`, and `law_63`, listed as global on `Sheet` inputs, fails there too.

**Key structural finding:** Of the **675** non-global laws, **668 (`98.96%`)** hold on every covering probe. This is probe evidence: `Covering.lean` proves the general identities above, not each of the 668 laws. They were previously confined to `real-line`, `half-plane` or `strip` because flat-plane `Log(exp(w))` forgets the floor (exemplified by `law_0`: `R(y, x) = L(x)`, proved globally by `lift_collapse_global`).

**7 laws (`1.04%` of the 675)** have a confirmed counterexample even on $\widetilde{\mathbb{C}^\times}$:

- `law_63`: `E y E E y x E E E y 1 1 1 = E 1 E E 1 x E E E 1 1 1 1`
- `lawi_932`: `E x E E x x E E E x 1 1 1 = E 1 E E 1 x E E E 1 1 1 1` (`law_63` with `y := x`)
- `lawi_960`: `E x E E x i E E E x 1 1 1 = E 1 E E 1 i E E E 1 1 1 1` (`law_63` with `y := x`, `x := i`)
- `law_114`: `E y E E y 1 E E E y x 1 1 = E x E E x 1 E E E x x 1 1`
- `lawi_1156`: `E i E E i 1 E E E i i 1 1 = E x E E x 1 E E E x i 1 1`
- `law_115`: `E y E E y x E E E y y 1 1 = E x E E x x E E E x y 1 1`
- `lawi_1172`: `E i E E i x E E E i i 1 1 = E x E E x x E E E x i 1 1`

In each, an inner `eml` subtracts a non-trivial `Log`, so its result is `Flat` and the outer `Log` has to use the principal branch. Every counterexample found is an integer multiple of `2πi`.
