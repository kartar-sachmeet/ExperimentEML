# EML Wilkie / Finite-Basis Frontier: The Abelian-Inversion Variety $\mathcal{V}_{\mathrm{AbBij}}$, `STS(9)` Separation, and Distributive Obstruction

**Date:** 30 December 2026 · **Cost:** $0, local · **Lean 4 Proofs:** [WilkieFrontier.lean](../../lean/EML/WilkieFrontier.lean) · **Script:** [run_wilkie_frontier.py](../../experiments/wilkie_frontier/run_wilkie_frontier.py) · **Numbers:** [EML_WILKIE_FINITE_BASIS.json](EML_WILKIE_FINITE_BASIS.json) · **Tests:** [test_wilkie_frontier.py](../../tests/test_wilkie_frontier.py)

## Executive Summary

| Question | Answer | Epistemic Basis |
|---|---|---|
| What algebraic variety governs almost the entire `n = 6` and `n = 7` EML rulebooks? | **$\mathcal{V}_{\mathrm{AbBij}}$** (Abelian groups with a free bijection $h$, $y \star x = h^{-1}(h^2(y) - x)$): **`113 / 116` (`97.4%`)** of `n = 6`, **`29 / 29` (`100%`)** of historical `n = 6` Wilkie candidates, **`1,385 / 1,475` (`93.9%`)** of `n = 7`, and **`123 / 123` (`100%`)** of Track B `n = 7` Wilkie survivors are exact identities of $\mathcal{V}_{\mathrm{AbBij}}$. | Exact free-algebra normal form (`run_wilkie_frontier.py`) |
| Does $\mathcal{V}_{\mathrm{AbBij}}$ have a finite equational basis in the single-operator EML language $(\star, 1)$? | **Yes — 4 axioms of size $\le 5$:** `abBijAxioms = [law_0, law_1, law_6, law_10_z]`, where `law_10_z` is the 3-variable global size-5 law $\mathrm{eml}(L(\mathrm{eml}(z, y)), x) = \mathrm{eml}(L(\mathrm{eml}(z, x)), y)$. | **Lean 4 proved** (`abBij_of_axioms`, `axioms_of_abBij`, `law10z_sound_complex`) |
| Are the 10 remaining undecided size-6 Wilkie candidates (`law_48..law_111`) derivable from all 17 size-$\le 5$ rules (`law_0..law_16`)? | **No — none of the 10 (nor `law_10_z`) is derivable**, even if all guarded `real-line` laws of size $\le 5$ are assumed unconditionally. Separated simultaneously by one 10-element twisted Steiner loop `STS(9)` on $\{0\} \cup \mathrm{AG}(2, 3)$. Yet **all 10** are entailed by `abBijAxioms`. | **Lean 4 proved** (`not_derives_undecided_w6_and_law10z`, `abBij_entails_undecided_w6`) |
| Which rules genuinely escape $\mathcal{V}_{\mathrm{AbBij}}$, and can they be derived from $\mathcal{V}_{\mathrm{AbBij}}$? | **Exactly 3 at `n = 6`** (`law_63, law_114, law_115`) and **90 at `n = 7`** (all `real-line`, **0** `global`). **None** of the 93 is derivable from **any** set of $\mathcal{V}_{\mathrm{AbBij}}$-valid laws of arbitrary size and arity. Separated simultaneously by one 4-element Abelian-Inversion magma on $\mathbb{Z}/4\mathbb{Z}$ with transposition `(2 3)`. | **Lean 4 proved** for `law_63, law_114, law_115` (`not_derives_distributive_n6_from_abBij_valid`); exhaustive check on all 90 at `n = 7` |
| How much further does the sound dual-partition FSQ Rust e-graph collapse the 373 historical `n = 7` Wilkie candidates when `law_10_z` is added? | From **`373`** (flat) $\to$ **`123`** (Track B slack 2) $\to$ **`120`** (slack 3, no `law_10_z`) $\to$ **`77`** (slack 2 + `law_10_z`) $\to$ **`69`** (slack 3 + `law_10_z`), i.e. **`304 / 373` (`81.5%`) collapsed** with **`0` unsound merges**. | Sound dual-partition Rust e-graph (`--strict 1`, `unsound_merges = 0`) |

---

## 1. Exact Structural Theorem: The Abelian-Inversion Variety $\mathcal{V}_{\mathrm{AbBij}}$

In complex/real EML, $\mathrm{eml}(y, x) = e^y - \log x = \log(e^{e^y} / x)$ can be written in terms of the multiplicative Abelian group $(\mathbb{C}^\times, \cdot, 1)$ and the formal bijection $h = \exp$, $h^{-1} = \log$ as
$$y \star x = h^{-1}\!\big(h(h(y)) - x\big)$$
(writing the Abelian group additively with identity $0 = c_1$). This view completely separates **group-bijection identities** (which never use ring distributivity or $e^{a+b} = e^a e^b$ across an additive difference inside $\log$) from **distributive exponential-field identities**.

Define the 3-variable, size-5 EML law **`law_10_z`** (generalizing 2-variable `law_10` at $z=1$ and `law_11` at $z=x$):
$$\mathrm{eml}\big(L(\mathrm{eml}(z, y)),\, x\big) = \mathrm{eml}\big(L(\mathrm{eml}(z, x)),\, y\big), \qquad L(u) := \mathrm{eml}(1, \mathrm{eml}(\mathrm{eml}(1, u), 1)).$$

In [WilkieFrontier.lean](../../lean/EML/WilkieFrontier.lean), we prove:
1. **`law10z_sound_complex`:** `law_10_z` holds **globally on $\mathbb{C}$** in flat principal-branch `EML.eml` whenever $\mathrm{eml}(z, y) \neq 0$ and $\mathrm{eml}(z, x) \neq 0$ (zero strip or real-line guard; uses only `Complex.exp_log`).
2. **`abBij_of_axioms` & `axioms_of_abBij`:** A magma $(M, \star, c_1)$ satisfies `abBijAxioms = [law_0, law_1, law_6, law_10_z]` **if and only if** there exist an `AddCommGroup M` with $0 = c_1$ and a bijection $h : M \xrightarrow{\sim} M$ ($h(u) = u \star c_1$) such that $y \star x = h^{-1}(h(h(y)) - x)$.
   - Algebraically, `{law_0, law_1, law_6}` alone force $g_y(x) := h(y \star x)$ to be a family of involutions ($a \ominus 0 = a$, $a \ominus (a \ominus b) = b$ for $a \ominus b := g_{h^{-2}(a)}(b)$). Adding `law_10_z` supplies right-commutativity of subtraction $(a \ominus b) \ominus c = (a \ominus c) \ominus b$, which forces $(M, \ominus, 0)$ to be an Abelian group.
3. **`law13_of_law0_law1_law6_law10`:** Even without `law_10_z`, `{law_0, law_1, law_6, law_10}` already implies `law_13` in every magma (explaining why `law_13` survived `below` at size 5 only because `law_10` also has size 5, and why `law_1 + law_10` implies `law_13` in every finite magma).

### Free-Algebra Classification of the Rulebooks

Evaluating both sides in the free algebra of $\mathcal{V}_{\mathrm{AbBij}}$ yields an exact partition:

| Corpus | Total | Exact in $\mathcal{V}_{\mathrm{AbBij}}$ | Escaping $\mathcal{V}_{\mathrm{AbBij}}$ (Distributive) | Global laws escaping $\mathcal{V}_{\mathrm{AbBij}}$ |
|---|---:|---:|---:|---:|
| `laws/rules_n6_xy.json` | 116 | **113** (97.4%) | **3** (`law_63, law_114, law_115`, all `real-line`) | **0** |
| Historical `n = 6` Wilkie candidates | 29 | **29** (100%) | **0** | **0** |
| `laws/rules_n7_xy.json` | 1,475 | **1,385** (93.9%) | **90** (all `real-line`) | **0** |
| Track B `n = 7` Wilkie survivors | 123 | **123** (100%) | **0** | **0** |

---

## 2. Complete Resolution of the 29 Historical `n = 6` Wilkie Candidates (The `STS(9)` Counter-Model)

Prior work ([WILKIE_FINITE_COUNTERMODELS.md](WILKIE_FINITE_COUNTERMODELS.md), [EML_MATH_FRONTIER.md](EML_MATH_FRONTIER.md)) left **24 size-6 Wilkie candidates** (`law_32..law_111`) undecided because Z3 timed out searching unstructured magmas of order $k \ge 5$.

Using the involution decomposition, all **29** historical `n = 6` Wilkie candidates are now completely resolved:

| Group | Count | Rules | Resolution |
|---|---:|---|---|
| Size 5, `global` | 3 | `law_7, law_8, law_9` | Independent of smaller global `{law_1..law_5}` via infinite $\mathbb{N}$ magma ([WilkieMagma.lean](../../experiments/eml_math_frontier/WilkieMagma.lean)); implied by `{law_0, law_1}` or `{law_1, law_6}` and in every finite magma. |
| Size 5, `real-line` | 2 | `law_12, law_13` | Independent of `{law_0..law_6}` via `k = 3` magma; **`law_13` proved implied by `{law_0, law_1, law_6, law_10}`** (`EML.WilkieFrontier`). |
| Size 6, `global` | 14 | `law_32..law_45` | All 14 derived from size $\le 5$ in the sound FSQ dual-partition e-graph (`both_1` / `both_2`, `0` unsound merges) and valid in $\mathcal{V}_{\mathrm{AbBij}}$. |
| Size 6, `real-line` | **10** | `law_48, 53, 55, 58, 59, 60, 61, 77, 80, 111` | **All 10 proved NOT derivable from ALL 17 size-$\le 5$ rules (`law_0..law_16`, even unconditionally)** by the order-10 `STS(9)` counter-model below (`not_derives_undecided_w6_and_law10z`), AND **all 10 proved entailed by `abBijAxioms`** (`abBij_entails_undecided_w6`)! |

### The Order-10 `STS(9)` Counter-Model

Let $(L, \cdot, 0)$ be the unique **Steiner loop of order 10** constructed from the affine plane $\mathrm{AG}(2, 3) = (\mathbb{Z}/3\mathbb{Z})^2$ ($0$ is the identity, $x \cdot x = 0$, and distinct nonzero points multiply to the third point on their line). Every pair of elements generates an associative subgroup of order 4 (diassociative), yet three non-collinear points fail to associate. Twist $L$ by the involution $h = (0\,1)(2\,3)$ (fixing $4\dots 9$):
$$y \star x := h(L(y, x)), \qquad c_1 := 0.$$
Because $h^2 = \mathrm{id}$ and $h^2(0) = 0$, every 2-variable identity of size $\le 5$ only ever combines elements inside a single 2-generated associative subloop, so **all 17 rules `law_0..law_16` hold identically** (`STS9.holds_all_le5`). Meanwhile, `law_10_z` fails at $(x, y, z) = (1, 2, 4)$ and **all 10** undecided size-6 Wilkie candidates fail at $(2, 4)$ (or $(4, 2)$ for `law_80`). Across the full corpora, this single order-10 magma falsifies **`78 / 99`** size-6 rules, **`91 / 123`** Track B `n = 7` Wilkie survivors (**`93 / 123`** with $h = (0\,1)(2\,3)(4\,5)$), and **`997 / 1,475`** (**`1,034 / 1,475`** with 3 swaps) of all `n = 7` rules.

This explains mathematically why 2-variable e-graph saturation stalled at `n = 6` (`21/116` derived identically at slack 1, 2, 3, and 4) and at `n = 7` (`123 → 120` from slack 2 to slack 3): **2-variable size-$\le 5$ identities strictly cannot express 3-variable associativity (`law_10_z`)**.

---

## 3. Universal Separation of the Distributive Frontier (`Fin 4` Counter-Model)

The 3 size-6 laws (`law_63, law_114, law_115`) and 90 size-7 laws that escape $\mathcal{V}_{\mathrm{AbBij}}$ are the first EML identities that genuinely require **distributivity** ($\log(e^a u - e^a v) = a + \log(u - v)$) and/or $h(0) = 1$: e.g., `law_63` expresses
$$e^y - \log\!\left(\frac{e^{e^y}}{x} - e^{e^y}\right) = e - \log\!\left(\frac{e^e}{x} - e^e\right) = -\log\!\left(\frac{1}{x} - 1\right).$$

Take $(G, +, 0) = (\mathbb{Z}/4\mathbb{Z}, +, 0)$ with the involution `swap23 = (2 3)`, defining $y \star x := \mathrm{swap}_{23}(y - x)$ (`Z4Swap.op`). By `axioms_of_abBij`, this 4-element magma lies in $\mathcal{V}_{\mathrm{AbBij}}$ — hence satisfies **every** $\mathcal{V}_{\mathrm{AbBij}}$-valid identity of arbitrary size and arity (`113/116` of `n = 6`, `1,385/1,475` of `n = 7`). Yet at $(x, y) = (0, 1)$ it falsifies **all 3** size-6 distributive laws (`law_63, law_114, law_115`, proved in Lean 4 as `Z4Swap.not_derives_distributive_n6_from_abBij_valid`) and exhaustively falsifies **all `90 / 90`** size-7 distributive laws (`93 / 93` total).

*(Deformed-base note: in the analytic family $\mathrm{eml}_{\alpha,\beta}(a, b) = \beta e^{\alpha a} - \alpha^{-1}\log b$, changing the base via $\alpha = 2, \beta = 1$ still satisfies all `93/93` distributive laws, whereas breaking $h(0)=1$ via $\alpha=1, \beta=2$ falsifies all `3/3` size-6 and `69/90` size-7 distributive laws while preserving `21/90` purely shift-homogeneous laws.)*

---

## 4. Dual-Partition FSQ Rust E-Graph Runs (Slack 3 & 4, and Adding `law_10_z`)

All runs below used `rust_fsq_egraph` with `--strict 1` and 16 CPU threads (`$0` local):

| Experiment | Mode | Slack | Wall (s) | Derived | Wilkie Remaining (of 373) | Unsound Merges | Stops |
|---|---|---:|---:|---:|---:|---:|---|
| `n = 6` (`116` rules) | `both` `below` | 3 | 0.16 | 21 / 116 | — | **0** | 116 saturated |
| `n = 6` (`116` rules) | `both` `below` | 4 | 0.30 | 21 / 116 | — | **0** | 116 saturated |
| `n = 6` (`116` rules) | `both` `minimise` (LOO) | 2 | 0.73 | 31 / 116 (basis 88) | — | **0** | 116 saturated |
| `n = 6` (`116` rules) | `both` `minimise` (LOO) | 3 | 2.63 | 40 / 116 (basis 82) | — | **0** | 116 saturated |
| `n = 7` 123 survivors vs size $\le 6$ | `both` `below` | 3 | 1.96 | +3 of 123 | **120** (253 collapsed) | **0** | 226 saturated |
| `n = 7` 123 survivors vs size $\le 6$ + **`law_10_z`** | `both` `below` | 2 | 16.49 | **+46** of 123 | **77** (296 collapsed) | **0** | 227 saturated |
| `n = 7` 123 survivors vs size $\le 6$ + **`law_10_z`** | `both` `below` | 3 | 116.15 | **+54** of 123 | **69** (304 collapsed, **81.5%**) | **0** | 210 saturated, 17 work |

### Honest Caveats & What Remains Open
1. **Root cause of the slack-4 probe-conflict panic on `n = 7` (now explained!):** Running the full `n = 7` `both below` corpus at slack 3 (`probe conflict before full merge 35 645`) and the `size <= 6 + 123` subset at slack 4 (`probe conflict before full merge 3 26`) triggered `--strict 1` probe-conflict panics inside `rust_fsq_egraph`. Section 5 below explains the exact mathematical root cause: `law_63` and `law_114` were labeled `CONGRUENT` without a pole guard $x \neq 1$, and `[law_0, law_1, law_10, law_63]` syntactically derives $x = y$ once $x := 1$ is instantiated! Those panicking runs are excluded; every reported e-graph collapse above ran cleanly with `unsound_merges = 0` and `--strict 1`.
2. **Flat/guarded vs unguarded magma semantics:** [WilkieFrontier.lean](../../lean/EML/WilkieFrontier.lean) and [DistributiveFrontier.lean](../../lean/EML/DistributiveFrontier.lean) prove equational non-derivability and singularity collapses in **unguarded** Birkhoff equational logic (stronger for negative/independence results, and proving why domain guards are mandatory for distributive laws).
3. **Full EML finite-basis problem:** We now account for **`1,587 / 1,587` (`100%`)** of all true rules across `n = 6` and `n = 7` via just **5 axioms** (`abBijAxioms` + partial scaling homogeneity `Hom(h)`), and caught 4 false underflow phantoms (`law7_1222..1225`). Whether the full partial equational theory of $(\mathbb{R}, \mathrm{eml}, 1)$ at arbitrary term depth $n \ge 8$ (cf. Wilkie 2000 / Gurevič 1985) admits a finite basis remains open.

---

## 5. Complete Resolution of the Distributive Frontier (`DistributiveFrontier.lean`)

Adding the single partial scaling-homogeneity law **`Hom(h)`** — $T_s(u - v) = T_s(u) - T_s(v)$ for $u \neq v$, where $T_s(v) := h(s + h^{-1}(v))$ (equivalently, distributivity of the multiplicative group $(M, \cdot, 1)$ over the induced additive subtraction $a \boxminus b := h^{-1}(h(a)/h(b))$) — achieves a **100% exact partition of all 93 non-$\mathcal{V}_{\mathrm{AbBij}}$ rules**:

| Stratum | Count | Rules | Exact Algebraic Status |
|---|---:|---|---|
| **Schema A: Affine-Distributive ($\mathcal{V}_{\mathrm{AffBij}}$)** | **17** | `law7_739, 740, 1135..1142, 1167..1173` | Hold in real EML (verified `< 5e-101` at 100 dps) **and** in every total affine-bijection magma $h(u) = \alpha(u) + d$ (`affBij_holds_affDistSample`). Strictly above $\mathcal{V}_{\mathrm{AbBij}}$ via `Z4Swap` (`not_derives_aff_distributive_from_abBij_valid`), strictly below Schema B via `Z2Id` (`ZMod 2`, `y ^ x`). |
| **Schema B: Scaling-Homogeneity (`Hom(h)`)** | **72** | `law_63, law_114, law_115` + `69` at `n = 7` | All `72 / 72` proved by $\mathcal{V}_{\mathrm{AbBij}} + \mathrm{Hom}(h)$. All `72 / 72` falsified by 2-element `Z2Id` (`not_derives_schemaB_from_affBij_valid`). **Syntactic total-magma collapse:** `[law_0, law_1, law_10, law_63]` and `[law_0, law_1, law_10, law_114]` syntactically derive `x = y` (`derives_x_eq_y_of_law63`, `derives_x_eq_y_of_law114`); `abBijAxioms + law7_638` forces `Subsingleton M` via surjectivity of $h$ (`subsingleton_of_abBij_law7_638`); and total `Hom(h)` forces `Subsingleton G` (`subsingleton_of_total_distributive`). |
| **False `neg_real` Underflow Phantoms** | **4** | `law7_1222, law7_1223, law7_1224, law7_1225` | **Mathematically FALSE** on `neg_real`! Flagged uniquely as the only 4 rules out of `1,591` escaping $\mathcal{V}_{\mathrm{AbBij}} + \mathrm{Hom}(h)$. At `(-0.5, -0.7)` (500-digit `mpmath`), `|LHS - RHS|` is `1.14e-291` to `6.00e-228` (`4.84e-116` at `(-5, -1)`) — an $\exp(-670)$ underflow that fooled the historical 100-digit verifier. |

### Strict 4-Tier Equational Hierarchy (All Proved in Lean 4)

$$\mathcal{T}_{\le 5}\;(\texttt{law\_0..law\_16}) \;\underset{\texttt{STS(9)}\;(\text{order }10)}{\subsetneq}\; \mathcal{V}_{\mathrm{AbBij}}\;(\texttt{abBijAxioms}) \;\underset{\texttt{Z4Swap}\;(\text{order }4)}{\subsetneq}\; \mathcal{V}_{\mathrm{AffBij}} \;\underset{\texttt{Z2Id}\;(\text{order }2)}{\subsetneq}\; \text{Partial Real EML }\big(\mathcal{V}_{\mathrm{AbBij}} + \mathrm{Hom}(h)\big)$$

Meanwhile, in stark contrast to the total-magma inconsistency `derives_x_eq_y_of_law63`, [DistributiveFrontier.lean](../../lean/EML/DistributiveFrontier.lean) proves `law63_sound_real`: `law_63` holds identically on $\mathbb{R}$ for every $y \in \mathbb{R}$ and every $x \in (0, 1)$, establishing formally that the singularity guard $x \neq 1$ (avoiding $\log 0$) is both necessary for consistency and sufficient for exact real validity.

---

## 6. Parallel Size 8–23+ Discovery: Exhaustive Rust `n = 8` & Targeted Polynomial Factorizations ([PostHomFrontier.lean](../../lean/EML/PostHomFrontier.lean))

Because `V_AbBij + Hom(h)` captures `100%` of all true identities up to `n = 7`, we launched two parallel `$0` local discovery tracks to find the first post-monomial identities at `n ≥ 8`:

### Track A: Exhaustive 16-Core Rust `n = 8` Miner ([rust_n8_miner](../../experiments/wilkie_frontier/rust_n8_miner/src/main.rs), [track_a_n8_audit.json](../../experiments/wilkie_frontier/track_a_n8_audit.json))
- Using an anti-absorption / anti-underflow evaluation window (`|a| ≤ 14` so $e^a \in [8.3\times 10^{-7}, 1.2\times 10^6]$ across 6 calibrated positive-real probes) and canonical-child deduplication:
  - **`n = 7` self-check:** `0.59s` Rust (`9,761` collisions), `1.72s` 16-core filter $\to$ **`0`** true identities escaping monomial `V_AbBij + Hom(h)` (100% consistent with Section 5).
  - **`n = 8` exhaustive scan (`14,571,198` canonical-child pairs):** **`4.20s` Rust** (`76,484` collisions), `19.63s` 16-core filter + 500-digit `mpmath` audit $\to$ **discovered `7` exact size-`(8, 7)` identities** verified to **`≤ 2.44 × 10^{-501}`** at 500 digits!
- **All 7 are instances of ONE 3-variable rational fraction-clearing master schema** (`fracClearMaster`):
  $$\mathrm{eml}\Big(\mathrm{eml}\big(a,\, D\big),\, h(c)\Big) = \mathrm{eml}\Big(\mathrm{eml}\big(b,\, D\big),\, 1\Big), \quad D = \mathrm{eml}\big(\mathrm{eml}(a, c),\, h^2(\mathrm{eml}(b, c))\big) = \frac{e^{e^a} - e^{e^b}}{c},$$
  which expresses the fundamental rational field identity $\frac{c U}{U - V} - c = \frac{c V}{U - V}$ (`U = e^{e^a}, V = e^{e^b}`).
- **Lean 4 theorems (`PostHomFrontier.lean`):**
  - **`fracClear_master_sound_real`:** Proved identically on `ℝ` for all `b < a` and `0 < c` (plus corollaries `fracClear_n8_1var_sound_real` for `x < 1` and `fracClear_n8_xy_sound_real` for `x < y, 0 < y`).
  - **`derives_x_eq_y_of_law1_fracClear_xy` (2-Axiom Syntactic Collapse!):** Even sharper than `[law0, law1, law10, law63]`, **just two axioms `[law1, fracClear_n8_xy]`** (without `law0`, `law6`, or `law10`) syntactically derive `x = y` in Birkhoff equational logic!

### Track B: Targeted Size 8–23+ Polynomial-Factorization Synthesis ([synth_size8_23.py](../../experiments/wilkie_frontier/synth_size8_23.py), [track_b_size8_23.json](../../experiments/wilkie_frontier/track_b_size8_23.json))
All 5 synthesized identities escape monomial `V_AbBij + Hom(h)` and are verified to **`< 10^{-200}`** at 200 digits (with the two sub-23 champions proved formally on `ℝ` in Lean 4):

| Identity | Algebraic Content | Sizes `(LHS, RHS)` | 200-dps Error | Lean 4 Theorem |
|---|---|---:|---:|---|
| `diffOfSquaresExpX` | $e - \log(e^{2x}-1) = e - \log(e^x-1) - \log(e^x+1)$ | **`(12, 17)`** | `1.63e-201` | `diffOfSquaresExpX_sound_real` (`0 < x < e`) |
| `bilinearFactorPureMinus` | $e - \log((e^{x+y}-e^x)-(e^y-1)) = e - \log(e^x-1) - \log(e^y-1)$ | **`(20, 9)`** | `7.35e-201` | `bilinearFactorPureMinus_sound_real` (`0 < x, y; x+y < e`) |
| `diff_of_squares_inv_y` | $e - \log(e^e(y^{-2}-1)) = e - \log(e^e(y^{-1}-1)) - \log(y^{-1}+1)$ | `(10, 27)` | `1.73e-201` | 200-dps verified |
| `diff_of_cubes_exp_x` | $(e^x-1)(e^{2x}+e^x+1) = e^{3x}-1$ | `(17, 35)` | `8.17e-201` | 200-dps verified |
| `wilkie_cyclotomic_core_exp_x` | $(1+u)(1+u^2+u^4) = (1+u+u^2)(1+u^3)$, $u = e^x$ | `(61, 57)` | `3.27e-201` | 200-dps verified |

All four Lean-formalized post-monomial laws (`fracClear_n8_1var`, `fracClear_n8_xy`, `bilinearFactorPureMinus`, `diffOfSquaresExpX`) are also proved non-derivable from any set of `V_AffBij`-valid identities (`not_derives_postHom_from_affBij_valid`, via `ZMod 2` and `ZMod 3` with `h(u) = u + 1`).


