# Finite Counter-Models for `n6_xy` Wilkie Candidates (Item 8)

**Date:** 25 December 2026 · **Script:** [find_countermodels.py](../../experiments/wilkie_countermodels/find_countermodels.py) · **Machine-readable output:** [WILKIE_FINITE_COUNTERMODELS.json](WILKIE_FINITE_COUNTERMODELS.json) · **Tests:** [test_wilkie_countermodels.py](../../tests/test_wilkie_countermodels.py)

## Summary

We searched finite magmas $(M, \star, c_1=0)$ of sizes $k \in \{2, 3, 4, 5, 6\}$ using Z3 `EnumSort` + `Function` across all **29** Lean-proved Wilkie candidates in `experiments/exp8_laws_n6_xy_summary.json` (`17` global/unguarded + `12` real-line/guarded), checking **two** axiom sets for each candidate $w$:
1. **`unguarded_smaller`:** all smaller unguarded (`label == "global"`) rules with `size < size(w)`.
2. **`all_smaller_unconditional`:** **all** smaller rules (both unguarded and guarded treated unconditionally) — a strictly stronger proof of non-derivability because any model satisfying guarded rules unconditionally satisfies them under any guard.

Every discovered model was independently verified by a separate zero-Z3 pure-Python exhaustive evaluator over all $k^2$ input pairs.

| Result Class | Count | Rules | Epistemic Meaning |
|---|---:|---|---|
| **Verified finite counter-model (`k = 3`)** | **2 / 29** | `law_12`, `law_13` (`size=5`, `real-line`) | **Proved not derivable** in equational logic from all 7 smaller rules (`law_0..law_6`), even when guarded rules are assumed unconditionally. |
| **No finite counter-model possible (exact algebraic obstruction!)** | **3 / 29** | `law_7`, `law_8`, `law_9` (`size=5`, `global`) | **Proved impossible in ANY finite magma ($k < \infty$):** `law_1` forces $h(u) = u \star 1$ to be surjective, hence bijective on every finite set, which forces `y * h(y * h(x)) = x` and therefore `law_7`, `law_8`, `law_9` in every finite model! |
| **No model found up to `k = 6`** | **24 / 29** | `law_32..law_111` (`size=6`) | **Proves nothing.** Confirmed `unsat` at $k \le 4$ on spot checks (`law_32`, `law_48`), solver `unknown` (3s/5s timeout) at $k \in \{5, 6\}$; could be derivable, need $k \ge 5$, or suffer from the same finite-bijection obstruction as `law_7..law_9`. |

## 1. Verified `k = 3` Counter-Model for `law_12` and `law_13`

A single 3-element magma $(M = \{0, 1, 2\}, \star, c_1 = 0)$ falsifies **both** `law_12` and `law_13` while satisfying all 7 smaller rules (`law_0` through `law_6`, both global and guarded) on all $3^2 = 9$ pairs:

| $\star$ | `0` (`c1`) | `1` | `2` |
|---|---:|---:|---:|
| **`0`** | `2` | `1` | `0` |
| **`1`** | `0` | `2` | `1` |
| **`2`** | `1` | `2` | `0` |

- **`law_12`** (`eml(y, eml(eml(x, eml(eml(1, 1), 1)), 1)) = eml(1, eml(eml(x, eml(eml(y, 1), 1)), 1))`): fails at `(x = 1, y = 2)` with `LHS = 2 ≠ 0 = RHS`.
- **`law_13`** (`eml(y, eml(eml(1, eml(eml(x, 1), 1)), 1)) = eml(x, eml(eml(1, eml(eml(y, 1), 1)), 1))`): fails at `(x = 1, y = 2)` with `LHS = 0 ≠ 2 = RHS`.

*(Guard disclosure: `law_12` and `law_13` are `real-line` guarded laws in `rules_n6_xy.json`. This `k=3` model proves neither is equationally derivable from `law_0..law_6`, even if `law_0` and `law_6` are strengthened to hold globally everywhere.)*

## 2. Why Finite Counter-Models Cannot Separate `law_7`, `law_8`, `law_9` from `law_1`

Let $h(u) := u \star 1$. Size-4 global axiom `law_1` asserts:
$$\forall x, y \in M,\quad h\big(y \star h(y \star x)\big) = x.$$
1. Therefore $h : M \to M$ is **surjective** (every $x$ is in the image of $h$).
2. On any **finite** set $M$, every surjective self-map is **injective** (pigeonhole principle).
3. Substituting $x \mapsto h(x)$ into `law_1` gives $h\big(y \star h(y \star h(x))\big) = h(x)$; cancelling the injective $h$ yields $y \star h(y \star h(x)) = x$, from which `law_7`, `law_8`, and `law_9` follow immediately in **every finite magma of every size $k < \infty$**.

In **infinite** magmas (and in $\mathbb{C}$, where $\exp$ is not injective!), surjective $h$ need not be injective — so proving non-derivability of `law_7..law_9` requires an **infinite** counter-model (e.g., on $\mathbb{N}$ or $\mathbb{Z}$), not finite-model finding.
