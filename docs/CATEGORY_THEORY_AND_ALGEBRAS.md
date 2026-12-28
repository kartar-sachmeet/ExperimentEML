# Category Theory and Higher Algebras for ExperimentEML

**A research document on the algebraic and categorical structure of the single operator `eml(a, b) = exp(a) − Log(b)`**

Kartar AI Labs · ExperimentEML · 2026-12-06
Companion to [`README.md`](../README.md), [`TRUST_BOUNDARY.md`](../TRUST_BOUNDARY.md), [`FUTURE.md`](../FUTURE.md) and the Exp 8 spec in [`CLAUDE.md`](../CLAUDE.md).

---

## 0. Reading guide and epistemic conventions

This document follows the repository's rule of *evidence first, claims second*
([`TRUST_BOUNDARY.md`](../TRUST_BOUNDARY.md)). Each substantive statement has one of these tags:

| Tag | Meaning |
|---|---|
| **[repo]** | A fact about code, data or Lean files in this repository, checked against the working tree on 2026-12-06. File paths and numbers are quoted from source. |
| **[lean]** | A theorem that is kernel-checked in `lean/EML/*.lean` (Lean 4.19.0, Mathlib `v4.19.0`, standard axioms only). |
| **[thm]** | A published mathematical theorem, with a reference. It is not formalized here unless marked **[lean]**. |
| **[prop]** | A proposal: a definition, module or experiment that does not exist yet. |
| **[conj]** | A conjecture. It is stated with the evidence for it and is never presented as a result. |

All Lean code in §3.5 and §5 is a **sketch**. It is written against the pinned Mathlib API names (each one was checked
by grep in `lean/.lake/packages/mathlib`), but it has **not** been compiled. It is not part of `lake build` and
carries no `PROVED_LEAN4` grade until it builds with `sorry = 0` and passes the axiom audit in `eml/lean_verify.py`.

---

## 1. Executive thesis

### 1.1 What ExperimentEML has built

**[repo]** The project is built around one binary operation and one constant:

```
eml(a, b) = exp(a) − Log(b),     Log = principal complex logarithm, Arg ∈ (−π, π].
```

The Lean grammar (`lean/EML/Basic.lean`) is

```lean
inductive Tree where
  | one
  | var (index : Fin 3)
  | eml (left right : Tree)
```

with a total evaluator `Tree.eval` (Mathlib sets `log 0 = 0`) and a partiality predicate `Tree.Defined`, which
excludes every zero `Log` argument the way the Python evaluator does. The pieces built on this core:

| Layer | Where | What it is (quoted from source) |
|---|---|---|
| Exact semantics | `lean/EML/Basic.lean`, `eml/exact_eval.py` | `Tree.eval`, `Tree.Defined`, `OffCut`, `InStrip`; a cut-exact evaluator that tracks phase on the negative real axis (Exp 8, Gate 0). |
| Law book, n ≤ 6 over `{1,x,y}` | `laws/rules_n6_xy.json`, `lean/EML/Laws/Part0{0,1,2}.lean` | 116 basis rules: 39 global, 76 real-line, 1 strip. 35 Lean-proved as stated; **74/74** proved in exp-lifted form `exp(lhs) = exp(rhs)`; 113 of 116 flagged `mod2pi`. |
| Law book, n ≤ 7 | `experiments/exp8_laws_n7_xy_summary.json`, `laws/rules_n7_xy.json` | 3,137,844 trees; 75,955 surviving identities; basis **1,475** (802 with schemas); Lean 411 proved / 1,064 conjecture as stated, 782 proved exp-lifted; 373 Wilkie candidates; peak RSS 40.1 GB. |
| Learned proposer | `eml/law_proposer.py`, `experiments/exp9_law_proposer_summary.json`, `lean/EML/ProposedLaws*.lean` | A causal Transformer (656,137 parameters) with grammar-stack and **Dewey-path** embeddings (`PATH_VOCAB = 256`, a 7-level rolling binary L/R ancestor code). Lean is the sole arbiter. 60 new laws were accepted at sizes 7–10 (6/22/19/13), all global. Acceptance rose 4.4% → 12.5% → 20.6% over three rounds. |
| Quality-diversity evolution | `map_elites_laws/archive.py` | MAP-Elites with an island GA over niches `(family × compression × size)` = 6 × 3 × 7 = **126 cells, 49 reachable**. Admission requires a `LeanVerificationResult(accepted=True, status="proved")`. |
| Rust frontier enumeration | `eml-core-rs/src/eml_enum.rs`, `flip_graph.rs`, `alpha_vm.rs` | Joins two enumerated subtree frontiers at one EML root with mantissa-masked keys (`to_bits() & !0xffff`) and the canonical principal argument on the negative axis. Also integer rank-one tensor flips (Kauers–Moosbauer style) and an RPN formula VM. |
| Jumping compiler bridge | `eml/jumping_bridge.py` (adapted from `eml-chip/model/eml_compiler.py`, which is not in this repo) | Four "conjugate spaces" `z, exp z, Log z, 1/z` as features; DAG hash-consing (`dag_stats`, `dag_eval`); fixed-point cancellation of the gadget `eml(c, eml(eml(c,u),1)) ≡ Log u (mod 2πi)`. |
| Poincaré-disk atlas | `eml/poincare_atlas.py` | Laws drawn on the disk at radius `r = e^{−0.18 n}` (`boundary_one`) or `tanh(0.18 n)` (`center_one`), seven family sectors, and geodesics computed as circles orthogonal to the boundary. |
| Lean corpus | `lean/EML.lean` imports everything under `lean/EML/` | The README badge says **3,864 declarations / 117 modules / 0 sorry**. The v1.4.0 release commit (`1c2a8d7`) says **4,077**. A grep of `^theorem|^lemma` over the working tree gives **4,004** (this includes the uncommitted `ProposedLaws`). The counts use different definitions; quote the badge for anything external. |

### 1.2 The categorical structure that already exists in the repo

The central observation of this document is that category theory would not be bolted on from outside. The core
constructions of a Lawvere theory are **already proved in Lean** under other names:

| Categorical notion | Existing artifact | Status |
|---|---|---|
| Composition in a Lawvere theory (simultaneous substitution) | `EML.Tree.subst` (`lean/EML/Substitution.lean`) | **[lean]** |
| Associativity of composition | `EML.subst_comp` | **[lean]** |
| Semantics is a functor (`⟦t[σ]⟧ = ⟦t⟧ ∘ ⟦σ⟧`) | `EML.eval_subst` | **[lean]** |
| Definedness is preserved by composition (restriction structure) | `EML.defined_subst` | **[lean]** |
| Congruence of semantic equality under the generator | `EML.eml_congr` | **[lean]** |
| Morphisms `2 → 2` and their composite | `PairTree.__matmul__` in `eml/quat_tree.py`: `(F @ G)(u,v) = F(G.left, G.right)` | **[repo]** Python, Arb-checked |
| Endomorphism iteration and binary powers | `EML.Programs.binPow_eq`, `eval_flat` (`lean/EML/Programs.lean`) | **[lean]** |
| An involutive isomorphism of free theories `eml ↔ swapped` | `EML.SingleOperatorUniversality.mirror`, `mirror_mirror`, `mirror_eval`, `mirror_defined` | **[lean]** |
| An isomorphism of models (upper vs lower closed branch, through conjugation) | `lower_eval`, `lower_defined`; `EML.Symmetry.eval_conj` | **[lean]** |
| A 2-cell that holds only up to monodromy, strictified by a context | `law_k_exp`: `exp(lhs) = exp(rhs)`, i.e. `eml(lhs,1) = eml(rhs,1)` | **[lean]** 74/74 at n ≤ 6 |
| Left-slot invariance under the deck group `2πiℤ` | `EML.Symmetry.eml_periodic_left` | **[lean]** |
| The Weyl algebra relation `[D, X] = 1` acting on trees | `EML.Operators.ccr`, `EML.Operators.weyl` | **[lean]** |

### 1.3 Thesis

1. **Organizing claim.** ExperimentEML has been studying, without naming it, the *equational theory of a partial,
   branch-guarded, single-generator Lawvere theory* `T_EML` together with its models. The algebras in the repo
   (ℂ, dual numbers, quaternion pairs, Clifford, Lie, Hilbert space) are models of the *free* theory. Only some of
   them are models of the *quotient* theory carved out by the law book. Which laws survive in which model is a
   precise, measurable question (§2.3).
2. **Mathematical claim.** The `2πi` bookkeeping that caused every serious bug in Exps 6–8 is not noise. It is the
   **exponential exact sequence** `0 → 2πiℤ → ℂ → ℂ^× → 1`. Its set-theoretic section `Log` has a **2-cocycle**
   defect, and the natural home for laws "up to `2πi`" is a 2-category whose 2-cells carry integer decorations (§3.2,
   §4.2). Classical Lawvere theory, operads and Ruler-style rule inference all assume total operations and strict
   equations. EML supplies a large, Lean-checked corpus of guarded, monodromy-decorated equations that those
   frameworks do not yet model.
3. **Programmatic claim.** Recasting the pipeline in these terms turns the open questions into precise ones: the
   finite-basis question (Wilkie/Gurevič), the truth/proof gap (Richardson), the neural search space (string
   diagrams instead of trees), and the geometry of the atlas (hyperbolic capacity). Several of the needed tools
   already exist in Mathlib v4.19.0 (`CategoryTheory.Quotient`, `Bicategory`, `Tropical`, `HopfAlgebra`,
   `FieldTheory.Differential.Liouville`, `CliffordAlgebra`, `ExteriorAlgebra`); others (Lawvere theories, operads,
   octonions, p-adic `exp`/`log`, `IsCoveringMap Complex.exp`) are missing and would be useful contributions.

---

## 2. Audit of the algebras in ExperimentEML

### 2.1 Inventory of what is implemented

| Algebra | Files | How EML enters | Grade |
|---|---|---|---|
| **ℂ** (principal branch) | `lean/EML/Basic.lean`, `Compact.lean`, `Symmetry.lean`, `eml/exact_eval.py` | The intended semantics. Symmetries: left-slot period `2πi` (`eml_periodic_left`); right-slot real translation `eml a (b·e^{−t}) = eml a b + t` (`eml_right_translate`); conjugation exact off the cut, with a `−2πi` defect on it (`eml_conj`, `eml_conj_cut`); `dml a b = −eml b a` (`dml_eq_neg_eml`). | **[lean]** |
| **Dual numbers** `ℂ[ε]/(ε²)` and adjoints | `eml/dual.py`, `lean/EML/Operators.lean` | `d eml(a,b) = e^a da − db/b`. Forward tangents and reverse adjoints on Arb balls; `derivative_tree` builds `d/dx` of a tree as another EML tree (closure under differentiation on gadget domains); `hasDerivAt_eval` holds where every Log argument is in the slit plane. `1/b` is branch-independent, so tangents are well defined at cut sites. | **[lean]** (`hasDerivAt_eval`) + Arb |
| **Quaternions ℍ** | `eml/quat_tree.py` | Not as scalars: EML values are commutative. ℍ appears as **endomorphisms of pairs** `(u,v) ∈ ℂ²` under substitution: `I(u,v) = (iu, −iv)`, `J(u,v) = (v, −u)`, `K = I@J`, `J@I = −K`, `I² = J² = K² = IJK = −Id`. `QuatSpinor` is the 2×2 Cayley–Dickson spinor form, with `q^n` by geometric squaring. | Arb (`exact_eval`) |
| **Clifford `Cl(p,q,r)`**, **Dirac `Cl(1,3)`** | `eml/clifford.py` | `Multivector` over the `2^(p+q+r)` blades; geometric and wedge products, contractions, rotors, the vector derivative `∇ = Σ e^k ∂_k` with `∇² =` Laplacian/d'Alembertian; Dirac/Weyl/Majorana `γ^μ`, `γ⁵`, `P_{L,R}`, `σ^{μν}`; checks `∂̸²ψ = □ψ`. Scalars are `CExpr` pairs over `eml.operators.Expr`, compiled to shared EML circuits. | Arb 256-bit |
| **Lie groups and algebras** `SO(2)`, `SU(2)→SO(3)`, `SU(n)` (n ≤ 6) | `eml/lie.py` | One-parameter subgroups `exp(itλ_k)` as EML trees in `t`. Generators come from dual-number tangents, `X_k = U_k(t₀)† U_k'(t₀)`. Brackets come from the adjoint action, and structure constants are read off the circuits. Per the docstring, matrix products are done "in ball arithmetic on the circuit outputs, not compiled into gates" (README §"Compiling matrix products into gates" covers later gate compilation). | Arb |
| **Splitting / Trotter / BCH order conditions** | `lean/EML/IntegratorAlgebra.lean`, `EML-based Products/eml-integrators/` | Words over `{a, b}` with the deconcatenation `cuts` (the coproduct of the **shuffle Hopf algebra**). Coefficients through degree four, `[B,[A,B]]` force-gradient terms, `eml4s_order_four`, `chin4a_order_four`. The integrator package itself is Arb-certified, not Lean-proved. | **[lean]** (order conditions) + Arb |
| **Hilbert space bra-ket, Clifford+T** | `eml/algebra_layer.py`, `eml/notation_predictor.py` | Typed ASTs (`Scalar, Quat, MV, Ket, Bra, Op`), collision mining on probes, compilation to EML circuits. Quantum gate words are mined both exactly (`U = V`) and **projectively** (`U ≡ e^{iφ}V`), which the source calls "the unitary analogue of `mod 2πi`". | Arb |
| **Weyl algebra** `A₁ = ℂ⟨X, D⟩/(DX − XD − 1)` | `lean/EML/Operators.lean` | `ccr`: `z·t' − (z·t)' = −t` on trees; `weyl`: `T_a M_b = e^{−iab} M_b T_a`; `phase_is_gate`: `exp w = eml w 1`; `ground_state`. The *relation* is proved, but `A₁` is not built as an algebra. | **[lean]** |
| **"F16"** | `lean/EML/F16.lean`, `eml/f16_compression.py` | **Not the finite field 𝔽₁₆.** It is the 16-member *signed operator family* `f16 s0 s1 s2 s3 x y = s0·exp(s1·x) + s2·log(s3·y)`, `sᵢ ∈ {±1}`, with `F0 = eml` and domain-guarded rewrite lemmas. The only finite-field arithmetic in the repo is GF(2) symplectic stabilizer simulation (`eml/willow_105.py`). | **[lean]** (15 theorems) |
| **Bilinear maps and tensor rank** | `lean/EML/BilinearKernels.lean`, `eml-core-rs/src/flip_graph.rs` | 11 fast bilinear kernels proved over any `CommRing R` by `ring`. Rank-one flip-graph search over integer schemes (`Term = [[i8; 9]; 3]`, `Scheme = [Term; 27]`). | **[lean]** |

### 2.2 Corrections to how these layers are sometimes described

1. **F16 ≠ 𝔽₁₆** (see the table). A finite-field model of EML would need `exp` and `log` on a finite field. The
   discrete exponential `x ↦ g^x` and discrete log are maps between `ℤ/(q−1)` and `𝔽_q^×`, not self-maps of a
   ring, so `eml` has no direct finite-field model. The nearest honest analogue is the **p-adic** one (§2.4(f)).
2. **ℍ is not an EML value algebra.** Every EML value is a complex number, so "quaternions via mirrored tree
   iteration" means quaternions act as *morphisms* `2 → 2` of the Lawvere theory, not as elements. This
   distinction decides what happens at the next Cayley–Dickson step (§2.4(d)).
3. **The Weyl relation is already proved.** The missing differential-algebra work (§2.4(c)) is the *algebraic
   packaging* (the Weyl algebra and D-modules) and the *structure theory* (Hardy fields, Liouville, Picard–Vessiot),
   not the commutation relation itself.

### 2.3 A transfer principle: which models inherit which laws

Every algebra above gives a model of the **free** EML theory: a set `A` together with a partial binary operation.
The real question is which of the 116 (or 1,475) laws hold in it.

**Proposition 2.3.1 (nilpotent transfer) [thm; standard; not formalized].** Let `R = ℂ ⊕ N` be a commutative
ℂ-algebra with `N` a nilpotent ideal, for example dual numbers, jets `ℂ[ε]/(ε^{k+1})`, or the even part of a
Grassmann algebra. Define `exp(z₀ + n) = e^{z₀} Σ_{j<k} n^j/j!` and
`Log(z₀ + n) = Log z₀ + Σ_{1≤j<k} (−1)^{j+1}(n/z₀)^j/j`, where `n^k = 0`. Let `s, t` be EML trees with `s = t` as
holomorphic functions on an open set `U ⊆ ℂ^m`. Take inputs whose bodies lie in `U` and such that every Log
argument has body off the closed cut `(−∞, 0]`. Then `s = t` in `R`.

*Proof sketch.* Both sides are finite Taylor polynomials of holomorphic functions at the body point. The two
functions agree on `U`, so all their derivatives agree there. ∎

So dual numbers and jets inherit **every** law, guarded or not, at interior points of the guard. That is why
`eml/dual.py` can differentiate without branch bookkeeping beyond the primal pass.

**Proposition 2.3.2 (Gelfand transfer) [thm].** Let `A` be a commutative semisimple unital Banach algebra, and
compute `exp` and `Log` by the holomorphic functional calculus. Then for every character `χ`, `χ(f(a)) = f(χ(a))`.
A law `s = t` therefore holds at `a ∈ A^m` exactly when it holds at every point of the joint spectrum, provided
the spectrum of every Log argument avoids `(−∞, 0]`. Semisimplicity makes the Gelfand transform injective, which
gives the "exactly when".

**Non-transfer in noncommutative models [thm].** The exp-lift proofs `law_k_exp` all go through the identity

```
exp(eml(a, b)) = exp(exp a) · b⁻¹,
```

which uses `exp(X − Y) = exp X · exp(−Y)`. In `M_n(ℂ)` this holds when `[exp A, Log B] = 0`, and generically
fails otherwise (§2.4(e)). So **matrix algebras are models of the free theory but not of `T_EML`**. The *set of
laws that survive in `M_n(ℂ)`* is a well-defined, mineable sub-theory, and the probe harness can measure it
directly **[prop]**. Note also that `eml` itself never multiplies its arguments: noncommutativity enters only through
*composition*. Depth-1 laws therefore always transfer, and the first failures appear at depth 2.

### 2.4 Missing algebras and their exact bridges to `eml`

Each subsection gives the definition, the exact bridge, what is new for EML, Mathlib readiness (checked in the
pinned `lean/.lake/packages/mathlib`), and a first milestone.

#### (a) Tropical, max-plus and min-plus semirings: Maslov dequantization

**Definition.** `ℝ_max = (ℝ ∪ {−∞}, ⊕ = max, ⊗ = +)`. Mathlib's `Tropical R` is the **min-plus** version
(`instance : Add (Tropical R) := ⟨fun x y => trop (min (untrop x) (untrop y))⟩`, in `Mathlib/Algebra/Tropical/Basic.lean`).
Max-plus is `Tropical (OrderDual ℝ)`.

**Bridge [thm] (Maslov; Litvinov 2005).** For a "Planck constant" `T > 0`, define

```
a ⊕_T b = T · log(e^{a/T} + e^{b/T}),        a ⊗_T b = a + b.
```

`x ↦ T log x` is a semiring isomorphism `(ℝ_{>0}, +, ×) → (ℝ, ⊕_T, ⊗_T)`, and

```
max(a, b)  ≤  a ⊕_T b  ≤  max(a, b) + T log 2,       so  a ⊕_T b → max(a, b)  as  T → 0⁺.
```

For k arguments the error is at most `T log k`. Softplus is `T·log(1 + e^{x/T}) = 0 ⊕_T x`, which tends to
`ReLU(x) = max(0, x)`.

**Where EML enters.** `exp`, `Log`, `+`, `×` and `÷` are all EML circuits on stated domains
(`Compact`/`Arithmetic` gadgets; `swapped_add`, `swapped_mul` in `SingleOperatorUniversality.lean`). So for each
fixed tree shape, `(a, b, T) ↦ a ⊕_T b` is a **single EML tree with `T` as a leaf variable**. The tropical semiring
is then the `T → 0⁺` boundary of a one-parameter family of EML-definable semiring structures on ℝ. Two concrete
consequences:

- **ReLU networks are tropical rational maps** **[thm]** (Zhang–Naitzat–Lim, ICML 2018). Every ReLU network is the
  `T → 0` limit of an EML circuit. For 1-Lipschitz layers, the error is uniformly at most
  `T · Σ_layers log(fan-in)` (each `max` is replaced by an LSE within `T log k`, and errors propagate
  non-expansively through `max`/`+`). That is an *exact certificate format* for "EML as smooth tropical geometry".
- **Tropical shadows of laws [prop].** A real-line law `s = t` between trees whose leaves are rescaled `x ↦ x/T`
  gives, after multiplying by `T` and letting `T → 0`, a piecewise-linear identity (when the limits exist). The
  *dequantization functor* `Deq` sends a sub-theory of real-line EML laws to a max-plus equational theory. The
  question of which laws have nontrivial tropical shadows is decidable on the max-plus side (linear arithmetic),
  so it can serve as a cheap **necessary** filter before Lean.

**Caveat.** `eml` itself is *not* tropicalizable termwise. Under `val_T(z) = T log|z|`, `val_T(exp a) = T·Re(a)`,
and doubly exponential towers have no finite tropical limit. Dequantization applies to the *log-semiring
sub-language* of EML, not to arbitrary trees.

**Mathlib readiness: high.** `Tropical`, `Real.log`/`Real.exp` bounds and `Filter.Tendsto` are all present.

**First milestone.** `EML.Tropical` with `lse`, the two-sided bound, the limit theorem, and a tree witness `lseTree`
whose `eval` equals `lse` on `T > 0` (§5).

#### (b) The Connes–Kreimer Hopf algebra of rooted trees and Butcher B-series

**Definition [thm] (Connes–Kreimer 1998).** `H_CK` is the free commutative algebra on non-planar rooted trees, with
coproduct

```
Δ(t) = t ⊗ 1 + 1 ⊗ t + Σ_{admissible cuts c} P^c(t) ⊗ R^c(t),
```

where `R^c(t)` is the trunk containing the root and `P^c(t)` is the forest that was cut off. Its characters form
the **Butcher group** (Butcher 1972). A B-series `B(a, y) = y + Σ_t h^{|t|} a(t) F(t)(y) / σ(t)` composes by the
convolution of characters. The order condition for a Runge–Kutta method is `Φ(t) = 1/γ(t)` for every tree with
`|t| ≤ p`, where `γ(•) = 1` and `γ([t₁…t_m]) = |t| ∏ γ(tᵢ)`. The number of conditions is `Σ_{k≤p} r_k`, with
`r_k = 1, 1, 2, 4, 9, 20, 48, …` (OEIS A000081): **8 conditions for order 4, 17 for order 5, 37 for order 6**.
Substitution of B-series (backward error analysis, modified equations) is governed by a second, interacting
coproduct (Chartier–Hairer–Vilmart 2010; Calaque–Ebrahimi-Fard–Manchon 2011). Lie-group and splitting methods use
the planar version (Munthe-Kaas–Wright 2008).

**Exact bridges to EML.**

1. **Grafting vs substitution.** EML trees are *planar binary* trees whose composition is **substitution at
   leaves** (`Tree.subst`), which is clone/operadic composition. Rooted trees with **grafting** form the *pre-Lie
   operad* (Chapoton–Livernet 2001), and `H_CK` is the graded dual of the enveloping algebra of the free pre-Lie
   algebra on one generator (Grossman–Larson). The EML analogue of the CK coproduct is the **dual of
   substitution**:
   ```
   Δ_EML(t) = Σ_{t = s[σ]} s ⊗ (σ(x₁) ⊗ … ⊗ σ(x_k)),
   ```
   summed over ways to cut `t` into a top piece `s` with holes and the subtrees plugged into them. This is the
   operadic (Faà di Bruno–type) Hopf algebra of the free clone. Its characters are formal "EML-series".
2. **Elementary differentials are EML trees.** Take an ODE `y' = f(y)` with `f` an EML tree. Every elementary
   differential `F(t)` is a polynomial in derivatives of `f`, and derivatives of EML trees are EML trees
   (`dual.derivative_tree`; `Operators.hasDerivAt_eval`). So every B-series coefficient of every RK or splitting
   method applied to an EML vector field is an EML tree on the gadget domains.
3. **Splitting methods are already in the repo in word form.** `IntegratorAlgebra.lean` works with words over
   `{a, b}` and the deconcatenation `cuts`, which is the shuffle Hopf algebra fragment. The number of independent
   order conditions at degree `n` for two-operator splittings is the necklace number
   `M(2,n) = (1/n) Σ_{d|n} μ(d) 2^{n/d} = 2, 1, 2, 3, 6, 9, …` (Witt's formula). Moving from words to trees links
   `eml-integrators` to the general RK/B-series theory, and turns the integrators' Arb-certified orders into
   Lean-checkable statements.

**Mathlib readiness: medium.** `HopfAlgebra`, `Bialgebra`, `MvPolynomial` and `FreeAlgebra` exist. Rooted trees,
admissible cuts and the Butcher group do not.

**First milestone.** `EML.HopfTrees`: rooted trees, `γ`, elementary weights for an explicit tableau over ℚ, and
`rk4_order_four` (8 conditions, decidable over ℚ). Then the planar/word bridge to `IntegratorAlgebra.lean`.

#### (c) Differential and Weyl algebras, Hardy fields, Liouvillian extensions, Picard–Vessiot theory

**Already present.** `Operators.lean` proves the CCR and the Weyl relation on trees, and `dual.py` closes trees
under `d/dx`. What is missing is the *structure theory*.

**Bridges.**

1. **Weyl algebra and D-modules.** EML-definable germs at a point are closed under multiplication by `z` and under
   `d/dz`, so they form a left module over `A₁ = ℂ⟨X, D⟩/(DX − XD − 1)`. `ccr` is the statement that this action is
   well defined. **The module is not holonomic.** `exp(eᶻ)` (= `eml(eml(x,1),1)`, size 2) has infinite order of
   growth, while D-finite entire functions have finite order, so it is not D-finite **[thm]**. The **D-finite
   submodule** (EML trees satisfying a linear ODE with polynomial coefficients) is a natural sub-object. *Which tree
   sizes and shapes are D-finite* is a sharp, mineable question **[prop]**, and D-finite laws are decidable by
   holonomic methods (Zeilberger 1990), which gives an independent check on the law book.
2. **Hardy fields [thm] (Hardy 1910/1912; Rosenlicht).** Logarithmico-exponential functions are eventually
   comparable and form a Hardy field. Every *real-line* EML tree that is real on a ray therefore defines a germ at
   `+∞` with a well-defined asymptotic class. The class map is a valuation (`v(f+g) ≥ min(v f, v g)`), which
   connects back to the tropical picture in (a). Germs expand as LE-series / transseries
   (van den Dries–Macintyre–Marker 1997; Aschenbrenner–van den Dries–van der Hoeven 2017), and `ℝ_exp` is
   o-minimal (Wilkie 1996). Practical consequence **[prop]**: an *asymptotic signature* (the leading transmonomial
   at `+∞` and `0⁺`) is a rigorous-in-principle invariant of a tree's germ. It is cheaper than Lean, and unlike
   random probes it is immune to measure-zero failure sets.
3. **Liouville and Risch [thm] (Liouville; Rosenlicht 1972; Risch 1969).** One-variable EML trees generate, on
   domains, the *elementary* functions over `ℂ(x)`. An integrand `f` has an elementary antiderivative iff
   `f = v' + Σ cᵢ uᵢ'/uᵢ` with `v, uᵢ` in the base field extended by constants. So **"is there an EML tree for
   `∫f`?" is Liouville's question**, and `∫e^{−x²}` has no EML tree of any size. Mathlib v4.19.0 contains
   `FieldTheory/Differential/Liouville.lean` (`IsLiouville`, `isLiouville_of_finiteDimensional`), the algebraic core
   of this.
4. **Picard–Vessiot [thm] (Kolchin; Singer 1981; van der Put–Singer 2003).** A linear ODE over `ℂ(x)` has
   Liouvillian solutions iff the identity component of its differential Galois group is solvable. Kovacic's
   algorithm decides the second-order case. For EML this gives *impossibility certificates* for the open targets in
   `CLAUDE.md` (Exp 9 benchmarks). A non-Liouvillian special function, for example a generic Bessel function, has
   no EML tree at any size. That is a size lower bound of ∞, provable rather than searched.

**Mathlib readiness: medium.** `Differential`, `Derivation`, `IsLiouville`, `RingQuot` and `FreeAlgebra` exist.
Hardy fields, D-finiteness and Picard–Vessiot do not.

**First milestone.** `EML.Differential`: the Weyl algebra as `RingQuot` of `FreeAlgebra ℂ Bool`, its action on tree
germs (built from `ccr`), and a `DFinite` predicate with `exp_is_dfinite` and the target statement
`expExp_not_dfinite` (§5).

#### (d) Non-associative algebras: octonions 𝕆, G₂, E₈ and Jordan algebras

**Octonions [thm].** Cayley–Dickson doubling `(a, b)(c, d) = (ac − d b*, a* d + c b)` with `(a, b)* = (a*, −b)`
(Baez 2002 convention) takes ℍ to 𝕆. 𝕆 is a division algebra that is **alternative but not associative**:
`x(xy) = (xx)y`, `(yx)x = y(xx)`, and the Moufang identities `(xy)(zx) = x((yz)x)` hold. `Aut(𝕆) = G₂`
(dimension 14). The 240 units of an integral octonion order form the **E₈** root system (Coxeter 1946).

**The obstruction for EML is structural, and exact.** `quat_tree.py` realizes ℍ as morphisms `2 → 2` under
substitution, and *composition in any category is associative*. **No faithful representation of 𝕆 by composition
of endomorphisms exists**: if `L: 𝕆 → End(V)` satisfied `L_{xy} = L_x ∘ L_y`, then 𝕆 would be associative. The
Cayley–Dickson ladder of `quat_tree.py` therefore stops at ℍ. Octonions can enter EML only in these ways:

1. **As a bilinear map, not a composite.** Octonion multiplication `𝕆 × 𝕆 → 𝕆` is a tensor in `ℝ^{8×8×8}`. That is
   exactly the object `BilinearKernels.lean` and `flip_graph.rs` handle. The real bilinear rank of quaternion
   multiplication is 8 (Howell–Lafon 1975, already credited in the README). Determining the **rank of octonion
   multiplication** with a Lean-certified scheme is a well-posed target for the flip-graph engine **[prop]**. We do
   not quote a value.
2. **Through Clifford algebras.** Left multiplications `L_a` by imaginary octonions satisfy `L_a² = −|a|²`, so they
   generate `Cl(0,7) ≅ M₈(ℝ) ⊕ M₈(ℝ)`, and 𝕆 ≅ ℝ⁸ is a `Cl(0,7)`-module. `clifford.py` already supports arbitrary
   `Cl(p,q,r)`, so this route needs no new EML machinery. Associativity is recovered at the cost of passing to the
   enveloping associative algebra.

**Jordan algebras [thm].** `x ∘ y = (xy + yx)/2`, with the Jordan identity `(x∘y)∘(x∘x) = x∘(y∘(x∘x))`. The
finite-dimensional formally real (Euclidean) ones are classified (Jordan–von Neumann–Wigner 1934): spin factors,
`H_n(ℝ, ℂ, ℍ)`, and the exceptional Albert algebra `H₃(𝕆)` (dimension 27, `Aut = F₄`). The bridge to EML is
precise: **on a Euclidean Jordan algebra `J`, `exp` is a diffeomorphism from `J` onto the interior of its symmetric
cone Ω, and `Log: Ω → J` is its global inverse with no branch cut** (Faraut–Korányi; Koecher–Vinberg).
For `J = H_n(ℂ)` this is Hermitian matrices ↔ positive-definite matrices. **Every EML real-line law transfers to
the commutative subalgebra generated by one element of `J`** (spectral theorem plus §2.3), so symmetric cones are
the noncommutative setting in which EML's `Log` loses its cut. The *joint* behaviour of two non-commuting elements
is §2.4(e). Mathlib has `IsJordan`/`IsCommJordan` (`Mathlib/Algebra/Jordan/Basic.lean`) but no octonions.

**Mathlib readiness: low for 𝕆 (absent), medium for Jordan (axioms only).**

#### (e) C*-algebras, operator algebras and free probability

**Setting.** In a unital C*-algebra, `exp` is entire and `Log B` is defined by the holomorphic functional calculus
when `σ(B) ∩ (−∞, 0] = ∅`. So `eml(A, B) = exp(A) − Log(B)` is defined for any `A` and any such `B`.

**The failure of the scalar laws [thm].**
- *Zassenhaus:* `e^{t(X+Y)} = e^{tX} e^{tY} e^{−(t²/2)[X,Y]} e^{(t³/6)(2[Y,[X,Y]] + [X,[X,Y]])} ⋯`.
  So `exp(eml(A,B)) = exp(e^A − Log B)` differs from `exp(e^A)·B⁻¹` by commutator corrections in
  `[e^A, Log B]`. This is the exact mechanism by which the `law_k_exp` family fails in `M_n(ℂ)`.
- *BCH:* `log(e^X e^Y) = X + Y + ½[X,Y] + (1/12)([X,[X,Y]] + [Y,[Y,X]]) + ⋯` for small `‖X‖, ‖Y‖`. Beyond the
  convergence radius it adds *matrix unwinding*, the noncommutative version of `K(z)`.
- *Golden–Thompson:* for Hermitian `A, B`, `tr e^{A+B} ≤ tr(e^A e^B)`.
- *Lieb's concavity (1973):* for Hermitian `H`, `A ↦ tr exp(H + log A)` is concave on positive-definite `A`.
  Since `log(A⁻¹) = −log A` for `A > 0`, **`A ↦ tr exp(eml(K, A⁻¹))` is concave for every Hermitian `K`**. This is
  a one-gate EML statement of Lieb's theorem, with `H = e^K`.

**Free probability: an exact, computable model [thm, Voiculescu].** Let `A` be self-adjoint and `B` positive, with
`A, B` freely independent (for example, large independent GUE/Wishart matrices). Then `e^A` and `−Log B` are
self-adjoint and free, so

```
μ_{eml(A,B)} = μ_{exp A} ⊞ μ_{−Log B},
```

and the free additive convolution `⊞` linearizes under the R-transform. By induction, for every **read-once** EML
tree (each variable occurs once, so sibling subtrees involve disjoint, hence free, inputs) with a positive operand
at every right child, the limiting spectral distribution is computed by alternating push-forwards (`exp`, `−Log`)
and `⊞`. This gives EML an infinite-dimensional semantics in which **trees are exact, laws are approximate**: the
deviation of a scalar law in the free model is a measurable "noncommutative defect" **[prop]**.

**Mathlib readiness: medium.** `NormedSpace.exp`, `Matrix.exp_add_of_commute` and the `CStarAlgebra` hierarchy
exist. A grep finds no Golden–Thompson, no Lieb concavity and no free probability.

#### (f) p-adic numbers ℚ_p and ultrametric `exp_p`, `log_p`

**Facts [thm].** `exp_p(x) = Σ xⁿ/n!` converges iff `v_p(x) > 1/(p−1)`. `log_p(1+x) = Σ (−1)^{n+1} xⁿ/n` converges
for `v_p(x) > 0`. On `D_r = p^r ℤ_p` (`r ≥ 1` for odd `p`, `r ≥ 2` for `p = 2`) they are mutually inverse
isomorphisms `(D_r, +) ≅ (1 + D_r, ×)`. The **Iwasawa logarithm** extends `log_p` to a homomorphism
`ℂ_p^× → ℂ_p` by setting `log_p(p) = 0`. Unlike complex `Log`, it satisfies `log_p(xy) = log_p x + log_p y`
**exactly, with no cocycle**. *Strassmann's theorem:* a nonzero power series `Σ aₙxⁿ` with `aₙ → 0` has finitely
many zeros in ℤ_p, at most the last index `N` at which `|a_N|_p` is maximal.

**The naive p-adic EML is empty, and why that matters.** The leaf `1` has `v_p(1) = 0`, so `exp_p(1)` diverges, and
`exp_p(a) ∈ 1 + D` has valuation 0, so it can never re-enter the left slot. The literal `eml` therefore has **no
non-trivial closed p-adic terms**. "Zero branch cuts" is true of `log_p`, but the p-adic world replaces cuts with
**convergence disks**: a guard is a valuation inequality rather than an argument bound.

**A well-defined rescaled operator [prop] (our definition, not from the literature).** For odd `p`, set

```
eml_p(a, b) = exp_p(p·a) − (1/p)·log_p(b),       a ∈ ℤ_p,  b ∈ ℤ_p^×  (Iwasawa log).
```

Then `exp_p(pa) ∈ 1 + pℤ_p` and `log_p(b) ∈ pℤ_p`, so `eml_p: ℤ_p × ℤ_p^× → ℤ_p` is total. The output is a unit,
so it can feed the right slot, iff `(1/p) log_p(b) ≢ 1 (mod p)`. **The `Defined` guard becomes a congruence
condition: a clopen set, not a measure-zero cut.** Three consequences worth testing:

- The `2πi` monodromy disappears. `log_p(exp_p x) = x` on the whole convergence disk and `exp_p` is injective
  there, so `eml_p` has no analogue of the complex split between *stated* and *exp-lifted* laws. (`eml_p` is a
  different operator, so its law book has to be mined separately. The 116 complex laws do not transfer verbatim.)
- Strassmann is the ultrametric analogue of `Khovanskii.lean`: finite zero counts give **finite-point
  certification** of one-variable p-adic laws, which is exactly what fails for `sin` over ℝ (`sin_infinite_zeros_barrier`).
- Probing at p-adic points (`mod p^k` arithmetic) is exact integer computation, with no float or ball error.

**Mathlib readiness: medium-low.** `Padic`, `PadicInt`, `PadicVal` and the Mahler basis exist. `exp_p`, `log_p`,
the Iwasawa log and Strassmann do not (grep finds none).

#### (g) Grassmann algebras, superalgebras and exterior differential forms

**Facts [thm].** `Λ(θ₁…θ_n)`, with `θᵢθⱼ = −θⱼθᵢ`, is ℤ/2-graded. Its even part is commutative with a nilpotent
"soul". By Proposition 2.3.1, **every EML law transfers to the even part of a Grassmann algebra** at inputs with
admissible body. Dual numbers are `Λ(θ)` with one generator, so `eml/dual.py` is the `n = 1` case. Odd elements
satisfy `exp(θ) = 1 + θ`. Berezin integration `∫dθ θ = 1` makes superdeterminants and fermionic Gaussians
available.

**Bridge to forms and monodromy.** On `Ω^•(U)`, `d(e^f) = e^f df` and `d Log f = df/f`, so
`d eml(a, b) = e^a da − db/b`, the same rule `dual.py` uses but now with antisymmetry and `d² = 0`. The form
`db/b` is **closed but not exact** on `ℂ^×`, and

```
(1/2πi) ∮_γ d log b = winding number of b∘γ around 0 ∈ ℤ.
```

So **the unwinding defect of a law along a loop is a period of a closed 1-form.** The integer `K` that Exp 8 records
is a de Rham/Čech class, not an ad hoc correction, and its jumps sit exactly where some Log argument crosses
`(−∞, 0]`. That is the set `eml/boundary.py` searches.

**Clifford ↔ exterior.** Chevalley's isomorphism `Cl(V) ≅ Λ(V)` as vector spaces (Mathlib:
`CliffordAlgebra.equivExterior`, needs `Invertible 2`) underlies `clifford.py`'s wedge product.

**Mathlib readiness: high.** `ExteriorAlgebra`, `CliffordAlgebra`, `GradedAlgebra` and `DualNumber` exist.

### 2.5 Prioritized roadmap

Scores run from 1 (low) to 5 (high). *EML synergy* is how directly the algebra reuses existing EML code and
theorems. *Lean readiness* is what the pinned Mathlib already provides. *Payoff* is the expected research value for
the open Exp 8/9 questions.

| Rank | Algebra | EML synergy | Lean/Mathlib readiness | Payoff | Main deliverable |
|:-:|---|:-:|:-:|:-:|---|
| 1 | **Monodromy / exponential sequence** (cross-cutting: §3.2, §4.2) | 5 | 4 (`exp_eq_exp_iff_exists_int`, `eml_periodic_left`) | 5 | Defect calculus; left-whisker strictification theorem. |
| 2 | **(c) Differential / Weyl / Liouville** | 5 | 3 | 5 | D-finite submodule; Liouville impossibility certificates for Exp 9 targets. |
| 3 | **(a) Tropical / max-plus** | 4 | 5 | 4 | `lse` family, ReLU limit certificates, tropical-shadow filter. |
| 4 | **(b) Connes–Kreimer / B-series** | 4 | 3 | 4 | `rk4_order_four` in Lean; tree ↔ word bridge to `IntegratorAlgebra.lean`. |
| 5 | **(g) Grassmann / forms** | 4 | 5 | 3 | Nilpotent transfer theorem (formal); defect-as-period theorem. |
| 6 | **(e) C\*/free probability** | 3 | 3 | 4 | Commutator-ideal measurement of the law book; Lieb-in-EML; free-model defects. |
| 7 | **(f) p-adic** | 3 | 2 | 3 | `eml_p` operator; Strassmann certification. |
| 8 | **(d) Octonions / Jordan** | 2 | 1 (𝕆) / 3 (Jordan) | 3 | Octonion bilinear rank via flip graph; symmetric-cone transfer. |

---

## 3. What category theory implies for ExperimentEML

### 3.1 EML as a single-generator Lawvere theory

**Definition 3.1.1 (the free theory `L_EML`) [prop; formalizes existing [lean] content].** Objects are natural
numbers (contexts). A morphism `m → n` is an `n`-tuple of EML trees in variables `x₁…x_m` over the leaf `1`.
Composition is simultaneous substitution, and identities are the variable tuples. `L_EML` has finite products
(`n = 1 × ⋯ × 1`) and is the **free Lawvere theory on one constant and one binary operation** (Lawvere 1963).
Associativity of composition is `EML.subst_comp`. In the repo the variable set is fixed at `Fin 3`; §3.5
generalizes it to `Fin n`.

**Definition 3.1.2 (models).** A model is a finite-product-preserving functor `F: L_EML → C`, determined by an
object `F(1)` with a point and a binary operation. The standard semantics `Tree.eval` is such a functor into
`Type` (functoriality is `EML.eval_subst`).

**Definition 3.1.3 (the quotient theory).** For a set of laws `E`, let `≈_E` be the least congruence on `L_EML`
containing `E`, where a congruence is closed under composition on both sides (`CategoryTheory.Congruence` in
Mathlib). Then `T_EML(E) = L_EML / ≈_E` (Mathlib: `CategoryTheory.Quotient`). The **semantic theory** is the kernel
congruence of the evaluation functor, `T_EML^sem = L_EML / sem.homRel`. Mathlib supplies
`Functor.congruence_homRel`, so this is a congruence for free. Exp 8 searches for a small `E` with
`≈_E = ker(sem)` restricted to size ≤ n.

**Lawvere theory, not operad.** A (symmetric) operad allows each variable exactly once. Most EML laws duplicate
variables: the first seed law,
`law_0: eml(y, eml(eml(y, x), 1)) = eml(1, eml(eml(1, x), 1))`, uses `y` twice. Duplication and deletion are the
cartesian structure (the diagonal `Δ` and the discard map `!`). By **Fox's theorem (1976)**, a symmetric monoidal
category is cartesian iff every object carries a natural commutative comonoid (copy/delete). So the correct
framework is a **clone / Lawvere theory**. The **operad** is its *linear (read-once) fragment*, which is also
exactly the fragment where the free-probability model of §2.4(e) is exact.

**The guard problem: partiality.** `T_EML^sem` uses the *total* Mathlib semantics (`log 0 = 0`), which differs from
the Python semantics at zero Log arguments. The faithful setting is a **restriction category** (Cockett–Lack
2002): each morphism `f` has a restriction idempotent `f̄`, the partial identity on its domain of definition. For an
EML tuple, `f̄` is the identity on `{env | ∀j, (f j).Defined env}`, and `EML.defined_subst` is precisely the
restriction-category axiom for composites. Equivalently, `T_EML` is a theory in **partial Horn logic** (Palmgren–Vickers
2007), an essentially algebraic theory.

**All the algebras of §2 are models.**

| Model functor `F: L_EML → C` | `F(1)` | Respects `T_EML`? |
|---|---|---|
| `Tree.eval` | `ℂ` (partial) | Yes, by definition. |
| Upper/lower branch (`EML.Symmetry`, `lower_eval`) | `ℂ` with `Arg ∈ [−π, π)` | Isomorphic to the above via `conj` (`eval_conj`): a model isomorphism. |
| Swapped operator via `mirror` | `ℂ` with `exp y − Log x` | Equivalent theory: `mirror` is an involutive isomorphism `L_EML ≅ L_swapped`. |
| Dual numbers, jets, Grassmann even part | `ℂ ⊕ N` | Yes, at admissible bodies (Prop. 2.3.1). |
| Commutative semisimple Banach algebras | `A` | Yes, spectrally (Prop. 2.3.2). |
| Pairs `ℂ²` (`quat_tree.PairTree`) | morphisms `2 → 2` | Not a new model: these are morphisms *inside* `L_EML`. |
| `M_n(ℂ)` / C*-algebras | `A` (partial) | **No.** It is a model of the free theory; the surviving sub-theory is measurable (§2.3). |
| p-adic `eml_p` | `ℤ_p` | A different operator. It needs its own law book (§2.4(f)). |
| Max-plus (limit) | `ℝ ∪ {−∞}` | Only for the log-semiring fragment, through `Deq`. |

**Gödel numbering is an arithmetization of hom-sets.** `token_id` (`eml/godel.py`) is a computable bijection
between ℕ and trees in a fixed context, so `Hom(m, 1) ≅ ℕ` effectively. That is the setting in which recursion-theoretic
statements about `T_EML` (§4.3) are well posed.

### 3.2 The jumping compiler: the exponential sequence, a cocycle, and a Galois connection

The four conjugate spaces of `jumping_bridge.py` (`z`, `exp z`, `Log z`, `1/z`) are often described as an
"adjunction `exp ⊣ Log`". That description needs care: `exp` and `Log` are maps of sets, not functors between
non-trivial categories. Here is the precise structure.

**(i) The exponential exact sequence [thm].**

```
0 ──→ 2πiℤ ──→ ℂ ──exp──→ ℂ^× ──→ 1
```

`exp` is a group homomorphism `(ℂ, +) → (ℂ^×, ×)` and the **universal covering map** of `ℂ^×`, with deck group
`2πiℤ`. `Log` is a set-theoretic **section**: `exp ∘ Log = id` on `ℂ^×` exactly and globally (`Complex.exp_log`;
this is the content of `EML.Laws.exp_eml_log_gadget`). `Log ∘ exp = id` holds only on the strip
`−π < Im z ≤ π` (`Complex.log_exp`).

**(ii) The cocycle [thm].** The failure of `Log` to be a homomorphism is the 2-cocycle

```
c(a, b) = (Log(ab) − Log a − Log b) / 2πi  ∈ {−1, 0, 1},       c(a, b) = −K(Log a + Log b),
```

where `K(z) = ⌈(Im z − π)/2π⌉` is the Corless–Jeffrey unwinding number. `c` represents the extension class of the
sequence above in `H²(ℂ^×; ℤ)` (group cohomology of the discrete group). **Every `mod 2πi` law in the repo is a
statement that some composite of cocycle values vanishes or is constant.**

**(iii) The Galois connection that does exist [thm].** For any map `f: X → Y`, direct image is left adjoint to
preimage on subset lattices, `f_! ⊣ f^*`. For `exp`:

```
unit:    U ⊆ exp^* exp_!(U) = U + 2πiℤ          (saturation by the deck group: the monodromy)
counit:  exp_! exp^*(V) = V                       (V ⊆ ℂ^×; exp is surjective)
```

The **unit is the identity exactly on `2πiℤ`-saturated sets**. On subsets of a fundamental strip, `exp_!` is
injective and `Log` restricts to an honest inverse. "Exact on the principal strip, lax globally" is therefore a
precise statement: the unit of `exp_! ⊣ exp^*` is invertible on saturated sets, and `Log` picks one sheet of the
saturation.

**(iv) Covering-space form [thm].** Covering spaces of `ℂ^×` are equivalent to `π₁(ℂ^×) = ℤ`-sets. `exp: ℂ → ℂ^×`
corresponds to the regular ℤ-set `ℤ`. Unwinding numbers are deck-transformation labels.
**Mathlib gap:** `IsCoveringMap Complex.exp` is not in v4.19.0. A TODO in
`Mathlib/Analysis/SpecialFunctions/Complex/Circle.lean` asks for the circle version. Contributing it upstream would
give `EML.Category` a clean foundation.

**(v) The four spaces as conjugations.** Write `φ ↦ ψ ∘ φ ∘ ψ⁻¹` for transporting a map into another space.

| Transport | Effect | Strict or lax | Lean anchor |
|---|---|---|---|
| linear → exp (`exp ∘ – ∘ Log`) | `+ ↦ ×`: `exp(Log a + Log b) = ab` | **Strict** (global off 0) | `Complex.exp_log` |
| exp → linear (`Log ∘ – ∘ exp`) | `× ↦ +`: `Log(e^a e^b) = a + b − 2πi K(a+b)` | **Lax**, by the cocycle `K` | `Complex.log_exp` + strip |
| linear → harmonic (`z ↦ 1/z`) | involution | Strict on `ℂ^×` | – |
| log ∘ harmonic | `Log(1/z) = −Log z`, except `+2πi` on `(−∞, 0)` | **Lax on the cut** | `lower_eml`, `eml_conj_cut` |
| left slot `eml(−, b)` | kills `2πiℤ` | **Strictifies** | `eml_periodic_left` |

The last row is the key structural fact that the jumping compiler exploits without naming it.
`optimize_eml_tree` Rule 1 (`eml(gadget(c,u), 1) → u`) is sound **globally** because the gadget's `2πi` ambiguity
is fed straight into a left slot. Rule 3 (`Log(exp u) → u`) needs `assume_strip` because its ambiguity is
exposed. The README already states the consequence for laws: a `mod2pi` identity is "a global law of its own,
`eml(lhs, 1) = eml(rhs, 1)`" (`eml/laws.py` docstring). In categorical language, **left-whiskering by
`eml(−, 1)` strictifies every monodromy-decorated 2-cell** (Theorem 4.2.2).

**(vi) Implemented two-sorted universal-covering semantics (`EML.Covering`, `eml/covering.py`) [thm].**
Lifting the punctured plane `ℂ^×` onto its universal cover `C̃* ≅ ℝ_{>0} × ℝ ≅ ℂ` (log-polar `(ln r, θ)` with
unwrapped angle `θ`) makes `exp` and `Log` global inverses, while keeping subtraction in the flat additive plane
`ℂ`. Because addition does not lift canonically to the multiplicative group `C̃*`, the exact core algebra is
two-sorted (`Lifted := sheet w | flat z`, formalized and compiled in `lean/EML/Covering.lean` with Python mirror
`eml/covering.py`):

- Pure exponentials `emlR a (sheet 0) = sheet a.proj` stay on the spiral staircase; `Lifted.log (sheet w) = w`
  globally with no branch cut and no unwinding defect (`log_exp_global`, `log_mul_global`, `log_inv_global`).
- `log_template_global` and `lift_collapse_global` prove `(R(y, x)).proj = x.log` for *every* `x, y : Lifted` on
  *every* sheet (including `x = sheet(iπ)` projecting to `−1`, `log_template_at_neg_one`), dropping `OffCut`,
  `InStrip`, and `real-line` guards completely.
- Genuine additive mixtures `emlR a b` (`b ≠ sheet 0`) return `flat (exp a.proj − b.log)`; a branch cut /
  unwinding number `K` can *only* enter when a `flat` additive value is subsequently fed into `Log` (or removed
  along trajectories by path-lifting `eval_covering_path`).
- **Zero-rerun transfer (`evalR_proj_eq_eval`):** whenever no staircase `Log` leaves the principal strip
  (`NoSheetWrap`), `π(t.evalR env) = t.eval (projEnv env)` on the nose. All existing Lean proofs in `EML.Basic` /
  `EML.Laws*` remain valid without modification, and offline reclassification of all 1,289 saved laws in
  `corpus/laws.jsonl.gz` (`docs/research/COVERING_LAWBOOK_LIFT.md`) shows that **668 of 675** non-global laws
  (`98.96%`) hold on every covering probe (evidence, not a proof of each law). **7** have confirmed counterexamples on
  `C̃*`: `law_63`, `law_114`, `law_115`, `lawi_932`, `lawi_960`, `lawi_1156`, `lawi_1172`.

### 3.3 Symmetric monoidal categories, string diagrams, hypergraphs and ZX

**Terms vs diagrams.** In a cartesian category a term is a tree, and a shared subterm is copied. A string diagram
(Joyal–Street) for the same morphism uses an explicit copy node, so sharing is a DAG.
`jumping_bridge.dag_stats` measures exactly this: `compression_ratio = tree_internals / dag_internals`. Term graphs
are the arrows of **gs-monoidal categories** (Corradini–Gadducci 1999), the right semantics for DAGs with sharing
and garbage. Rewriting modulo the symmetric monoidal axioms is **DPO rewriting of hypergraphs with interfaces**
(Bonchi–Gadducci–Kissinger–Sobociński–Zanasi, *String Diagram Rewrite Theory I–III*).

**Why the proposer should emit diagrams, not trees [prop].** There are four precise sources of redundancy in the
current prefix-tree tokenization (`law_proposer.TREE_TOKENS = ("E","1","x","y")`):

1. **Duplication.** Iterated substitution (`Programs.binPow_eq`) builds trees exponential in the number of steps,
   while the DAG is linear. A proposer over trees must emit every copy token by token, and its loss pays for each.
2. **Variable naming.** `canonical_vars` and `swap_xy` already quotient by renaming. In a diagram, variables are
   input *wires*, and renaming is not even expressible.
3. **Context noise.** `peel_common_context(s)` strips shared outer contexts. In a 2-categorical presentation
   (§3.4), a law in context is a *whiskered* 2-cell, and only the un-whiskered generator needs to be proposed.
4. **Derived associativity/commutativity.** `eml` itself is neither associative nor commutative, so there is
   **no AC noise at the primitive level**. AC noise lives in the *derived* `+` and `×` gadgets. A diagrammatic
   proposer that may use `+`/`×` boxes (each a certified EML macro) quotients that away by construction.

The Dewey-path embedding (`law_structural_coords`) is a positional code for tree addresses. On a DAG, a node has
*several* addresses, so the right replacement is a **port-graph positional encoding**: for example, Laplacian
eigenvectors of the hypergraph, or the multiset of root paths truncated at the 7 levels the current code uses.

**ZX-calculus [thm].** The ZX-calculus (Coecke–Duncan) is a complete graphical language for qubit linear maps: for
the Clifford+T fragment (Jeandel–Perdrix–Vilmart 2018) and universally (Hadzihasanovic–Ng–Wang 2018). Its phase
spiders carry angles in `ℝ/2πℤ`. Two exact links to EML:

- **The phase is one gate:** `exp(iα) = eml(iα, 1)` (`Operators.phase_is_gate`). The left-slot periodicity
  `eml_periodic_left` *is* the statement that phases live in `ℝ/2πℤ`.
- **Projective equality is monodromy.** `notation_predictor.py` mines `U ≡ e^{iφ}V`. ZX equations hold "up to
  non-zero scalar" by default. The scalar-free fragment of ZX and the `mod 2πi` law book are the same kind of
  object: equations in a quotient by a phase group. A ZX-style rewriting front-end for `predict_quantum_identities`
  would replace probe hashing with complete diagrammatic reasoning for Clifford+T **[prop]**.

### 3.4 2-categories and higher rewriting

**The 2-category of trees and proofs [prop].**

| Level | Object | In the repo |
|---|---|---|
| 0-cells | Domains / strata: `generic, strip, right_half, pos_real, neg_real, imag_axis` (`laws.py` strata; proposer tokens `<global> <strip> <real> <pos_real>`) | `DOMAIN_PROFILES` |
| 1-cells | Tuples of EML trees (or DAGs) mapping a domain into a domain, with `Defined` as restriction | `Tree`, `PairTree`, `Programs.Subst` |
| 2-cells | **Rewrite derivations** `s ⇒ t`: zig-zags of rule instances in context | e-graph explanations (`eml/ruler.py`) |
| 3-cells | Equivalences between derivations: confluence diagrams of critical pairs | none yet |

**Proof irrelevance warning.** In Lean, `s.eval env = t.eval env` is a `Prop`, and all its proofs are
definitionally equal. Taking 2-cells to be Lean *proofs* gives a **locally posetal (thin) 2-category**, which is
the same information as the quotient 1-category. To obtain genuine higher structure, 2-cells must be *data*:
derivations as an inductive `Type` (§3.5, `Deriv`). The Lean kernel then remains the arbiter of *soundness* of each
generating 2-cell (each rule), while the derivation records *how* an identity follows. This also separates two
kinds of evidence the repo already produces:

- **syntactic 2-cells**: Ruler/e-graph derivations from the basis (`D_n`);
- **semantic 2-cells**: Lean tactic proofs (`simp`/`field_simp`/`Complex.log_exp`) that bypass the basis entirely.

A **Wilkie candidate** in the precise sense of `CLAUDE.md` is a semantic 2-cell with no syntactic 2-cell of bounded
size from `B_{<n}`.

**E-graphs are 1-categorical quotients.** An e-graph after saturation represents the restriction of the congruence
`≈_E` to the terms it contains: e-classes are morphisms of a finite truncation of `T_EML(E)`. Saturation is a
fixpoint computation of a congruence closure (egg: Willsey et al. 2021; Ruler: Nandi et al. 2021; Enumo: Pal et
al. 2023). The e-graph forgets *which* path proved an equality, so it is a 1-categorical object, and explanations
recover particular 2-cells.

**Squier theory: the tool for "finite basis" questions [thm].** Squier (1987; Squier–Otto–Kobayashi 1994): if a
monoid has a finite convergent presentation, it has *finite derivation type* (finitely many 3-cells generate all
relations between derivations) and its homology satisfies `FP₃`. Burroni's polygraphs and Guiraud–Malbos extend
this to higher dimensions, and Malbos–Mimram (FSCD 2016) carry homological finiteness invariants over to term
rewriting systems and Lawvere theories. **This is the only known family of techniques that can turn "no finite
convergent basis" into a theorem by computing an invariant**, rather than by constructing a separating model in the
Gurevič style. Its application to guarded theories is open (§4.3).

**Neural proof synthesis as 2-cell pathfinding [prop].** Given a target law `s = t`, a proof is a path in the
rewrite graph whose vertices are trees and whose edges are rule instances in context. The learned proposer
currently predicts *targets* (1-cells `t` for a prompt `s`). The natural next step is to predict *paths*: a
sequence of (rule, position, substitution) triples, each step checked syntactically and the generating rules
Lean-proved. This turns the proposer into a **2-cell generator** whose outputs need no Lean call per law, only per
new rule. It addresses the measured bottleneck: in `exp9_law_proposer_summary.json`, verifying 60 laws took
85.4 s and the module build plus axiom audit another 68.7 s.

### 3.5 Lean 4 + Mathlib formalization sketch (`EML.Category`)

> Sketch against Mathlib `v4.19.0` API names (`SmallCategory`, `Functor.homRel`, `CategoryTheory.Quotient`,
> `Complex.exp_eq_exp_iff_exists_int`, `EML.Symmetry.eml_periodic_left`). **Not compiled.**

```lean
import Mathlib.CategoryTheory.Category.Basic
import Mathlib.CategoryTheory.Functor.Basic
import Mathlib.CategoryTheory.Quotient
import Mathlib.CategoryTheory.Types
import EML.Symmetry

namespace EML.Category
open CategoryTheory

/-- EML trees in `n` variables. `EML.Tree` is the case `n = 3`. -/
inductive TreeN (n : ℕ) where
  | one
  | var (i : Fin n)
  | eml (a b : TreeN n)
  deriving DecidableEq, Repr

namespace TreeN

def subst {m n : ℕ} (σ : Fin n → TreeN m) : TreeN n → TreeN m
  | .one     => .one
  | .var i   => σ i
  | .eml a b => .eml (subst σ a) (subst σ b)

@[simp] theorem subst_var {n} (t : TreeN n) : t.subst TreeN.var = t := by
  induction t with
  | one => rfl
  | var i => rfl
  | eml a b iha ihb => simp [subst, iha, ihb]

/-- Generalizes `EML.subst_comp` from `Fin 3` to arbitrary arities. -/
theorem subst_subst {k m n} (σ : Fin n → TreeN m) (τ : Fin m → TreeN k) (t : TreeN n) :
    (t.subst σ).subst τ = t.subst (fun i => (σ i).subst τ) := by
  induction t with
  | one => rfl
  | var i => rfl
  | eml a b iha ihb => simp [subst, iha, ihb]

noncomputable def eval {n} : TreeN n → (Fin n → ℂ) → ℂ
  | .one, _       => 1
  | .var i, env   => env i
  | .eml a b, env => _root_.EML.eml (a.eval env) (b.eval env)

def Defined {n} : TreeN n → (Fin n → ℂ) → Prop
  | .one, _       => True
  | .var _, _     => True
  | .eml a b, env => a.Defined env ∧ b.Defined env ∧ b.eval env ≠ 0

@[simp] theorem eval_subst {m n} (σ : Fin n → TreeN m) (t : TreeN n) (env : Fin m → ℂ) :
    (t.subst σ).eval env = t.eval (fun i => (σ i).eval env) := by
  induction t with
  | one => rfl
  | var i => rfl
  | eml a b iha ihb => simp [subst, eval, iha, ihb]

end TreeN

/-- Objects of the free Lawvere theory: arities. -/
structure Ctx where
  arity : ℕ

/-- `L_EML`: a morphism `A ⟶ B` is a `B.arity`-tuple of trees in `A.arity` variables;
composition is simultaneous substitution. -/
instance : SmallCategory Ctx where
  Hom A B := Fin B.arity → TreeN A.arity
  id _ := TreeN.var
  comp f g := fun j => (g j).subst f
  id_comp g := by funext j; exact TreeN.subst_var (g j)
  comp_id _ := by funext j; rfl
  assoc f g h := by funext j; exact (TreeN.subst_subst g f (h j)).symm

/-- The (total, Mathlib `log 0 = 0`) semantics as a functor; functoriality is `eval_subst`. -/
noncomputable def sem : Ctx ⥤ Type where
  obj A := Fin A.arity → ℂ
  map f := fun env j => (f j).eval env
  map_id _ := rfl
  map_comp f g := by funext env; funext j; simp [TreeN.eval_subst]; rfl

/-- `T_EML^sem`: the quotient of `L_EML` by the kernel congruence of the semantics. -/
abbrev TSem := CategoryTheory.Quotient sem.homRel

/-! ### Guarded and monodromy-decorated equality -/

/-- `s ≈[S] t`: equal wherever both are defined, on the stratum `S`. -/
def GuardedEq {n} (S : Set (Fin n → ℂ)) (s t : TreeN n) : Prop :=
  ∀ env ∈ S, s.Defined env → t.Defined env → s.eval env = t.eval env

/-- A monodromy-decorated 2-cell: equal up to an integer multiple of `2πi`. -/
def UnwindEq {n} (S : Set (Fin n → ℂ)) (s t : TreeN n) : Prop :=
  ∀ env ∈ S, s.Defined env → t.Defined env →
    ∃ k : ℤ, s.eval env = t.eval env + k * (2 * Real.pi * Complex.I)

/-- Pointwise, decorated equality is exactly equality after `exp`
(this is what every `law_k_exp` theorem states). -/
theorem unwind_iff_exp (u v : ℂ) :
    (∃ k : ℤ, u = v + k * (2 * Real.pi * Complex.I)) ↔ Complex.exp u = Complex.exp v :=
  Complex.exp_eq_exp_iff_exists_int.symm

/-- **Left-slot strictification.** Whiskering a decorated 2-cell into the left slot of
`eml` yields a strict guarded equality. Specializing to `b = one` recovers the
`law_k_exp` family. -/
theorem whisker_left_slot {n} (S : Set (Fin n → ℂ)) (s t b : TreeN n)
    (h : UnwindEq S s t) : GuardedEq S (.eml s b) (.eml t b) := by
  intro env hS hs ht
  obtain ⟨k, hk⟩ := h env hS hs.1 ht.1
  simp only [TreeN.eval, hk]
  exact EML.Symmetry.eml_periodic_left _ _ k

/-! ### 2-cells as data: rewrite derivations -/

/-- A rule in `k` variables (guards are omitted in this sketch). -/
structure Rule where
  k : ℕ
  lhs : TreeN k
  rhs : TreeN k

/-- One-hole contexts: positions at which a rule instance can fire. -/
inductive Hole (n : ℕ) where
  | here
  | inL (c : Hole n) (b : TreeN n)   -- inside the exp slot
  | inR (a : TreeN n) (c : Hole n)   -- inside the Log slot

def Hole.plug {n} : Hole n → TreeN n → TreeN n
  | .here, u => u
  | .inL c b, u => .eml (c.plug u) b
  | .inR a c, u => .eml a (c.plug u)

/-- Derivations: the 2-cells of the free (2,1)-category on the rule set `R`.
They are `Type`-valued, so distinct derivations are distinct 2-cells (no proof irrelevance). -/
inductive Deriv (R : List Rule) {n : ℕ} : TreeN n → TreeN n → Type
  | refl (t : TreeN n) : Deriv R t t
  | fwd {r : Rule} (hr : r ∈ R) (c : Hole n) (σ : Fin r.k → TreeN n) :
      Deriv R (c.plug (r.lhs.subst σ)) (c.plug (r.rhs.subst σ))
  | bwd {r : Rule} (hr : r ∈ R) (c : Hole n) (σ : Fin r.k → TreeN n) :
      Deriv R (c.plug (r.rhs.subst σ)) (c.plug (r.lhs.subst σ))
  | trans {s t u : TreeN n} : Deriv R s t → Deriv R t u → Deriv R s u

/-- Soundness: if every rule is a total semantic identity, every derivation is. -/
theorem Deriv.sound {R : List Rule} {n} {s t : TreeN n}
    (hR : ∀ r ∈ R, ∀ σ : Fin r.k → TreeN n, ∀ env,
      (r.lhs.subst σ).eval env = (r.rhs.subst σ).eval env)
    (d : Deriv R s t) : ∀ env, s.eval env = t.eval env := by
  sorry -- induction on `d` + a `Hole.plug` congruence lemma (to be written)

end EML.Category
```

The `sorry` is deliberate: it marks the one lemma in the sketch whose proof is not yet written. It is listed as
milestone C3 in §5 and must be discharged before the module is added to `lean/EML.lean`. The ledger rejects any
`sorry`.

---

## 4. What ExperimentEML implies for category theory (the converse)

### 4.1 Partial, branch-guarded Lawvere theories, empirically

Classical universal algebra and Lawvere theory study total operations and unconditional equations. Restriction
categories and partial Horn logic allow partiality, but the literature has few large, natural examples of
**equational theories whose laws are stratified by domain**. ExperimentEML has produced one, with machine-checked
statuses:

| | n ≤ 6 (`rules_n6_xy.json`) | n ≤ 7 (`exp8_laws_n7_xy_summary.json`) |
|---|---|---|
| Basis rules | 116 | 1,475 |
| global / real-line / strip / off-cut | 39 / 76 / 1 / 0 | 559 / 914 / 1 / 1 |
| Lean, stated | 35 proved / 81 conjecture | 411 proved / 1,064 conjecture |
| Lean, exp-lifted (`mod 2πi`) | 74 / 74 proved | 782 proved / 65 conjecture |
| Rules flagged `mod2pi` | 113 of 116 | – (1,406 `mod2pi` rules; 49,356 `mod2pi` identities) |
| Cut-ambiguous trees (generic stratum) | – | 6,777 |

**What this data says about the mathematics.**

1. **Guards are not a congruence.** `GuardedEq S` is closed under substitution *into* variables only when the
   substituted trees map `S` into `S`. It is closed under the left context `eml(−, b)` only in the decorated form,
   and under the right context `eml(a, −)` only when the 2-cell is strict (§4.2). So the "theory" is not a quotient
   of `L_EML` by a congruence. It is a **presheaf of congruences over the poset of strata**, with restriction maps
   given by inclusion of strata. Classical theory has no standard name for this. We propose **stratified Lawvere
   theory**: a functor `Strata^op → Cong(L_EML)` together with, for each 1-cell, the strata it maps between.
2. **Validity is local over strata.** The six strata overlap (the strip contains parts of the axes). Guarded
   validity is a pointwise statement, so a law holds on a union of strata iff it holds on each one. The
   assignment `S ↦ {laws valid on S}` is therefore a sheaf on the poset of strata. Exp 8's "domain profile" (the
   set of strata where a law holds) records the largest union on which the section exists. The non-trivial
   structure lies in item 1: how these per-stratum theories interact with composition.
3. **Two models related by an anti-holomorphic involution.** `lower_eval` proves that the lower-closed-branch
   semantics equals `conj ∘ eval ∘ conj`. Together with `mirror` (an isomorphism of the free theories of `eml` and
   `swapped`), this gives a `(ℤ/2)²` action on the 2-category of models, generated by **theory automorphism ×
   model conjugation**. The law book is invariant under the subgroup that fixes the stated branch convention, and
   `law_conj_iff` (in `Symmetry.lean`) is the formal statement for laws.

### 4.2 Monodromy-decorated 2-categories

**Definition 4.2.1 [prop].** A *decorated 2-cell* `(s ⇒ t; k)` on a stratum `S` is a pair of 1-cells with a locally
constant `k: S \ Σ → ℤ` (Σ the cut locus) such that `s = t + 2πi·k`. Strict 2-cells are those with `k = 0`.

- **Vertical composition** adds decorations: `(s ⇒ t; k) ∘ (t ⇒ u; k') = (s ⇒ u; k + k')`.
- The decorations of a law are recorded at probe points by `laws._unwinding`. For `law_0` the record is
  `[-1, 0, 0, 0, 2, 0]` at the six generic probes, so **defects are not confined to `{−1, 0, 1}`**: composites of
  cocycles accumulate.

**Theorem 4.2.2 (left-slot strictification) [lean ingredients; formal statement in §3.5].** If `(s ⇒ t; k)` is
decorated on `S`, then `eml(s, b) = eml(t, b)` on `S` wherever defined, for every 1-cell `b`.
*Proof.* `eml(t + 2πik, b) = eml(t, b)` by `EML.Symmetry.eml_periodic_left`. ∎

**Proposition 4.2.3 (right-slot obstruction) [thm; a concrete counterexample].** Right whiskering does **not**
preserve decorated 2-cells. Take `s = Log(exp z)` (the tree of `EML.log_template_exp`) and `t = z`, so
`(s ⇒ t; −K(z))`. At `z = 4i`: `s = (4 − 2π)i ≈ −2.283i` and `t = 4i`, so `k = −1`. Then

```
Log s = ln(2π − 4) − iπ/2 ≈ 0.8255 − 1.5708 i,     Log t = ln 4 + iπ/2 ≈ 1.3863 + 1.5708 i,
```

and their difference is **not** in `2πiℤ` (the real parts differ). So `eml(a, s)` and `eml(a, t)` are not related by
any decorated 2-cell.

**Consequence.** Decorated 2-cells form a structure closed under vertical composition, left whiskering
(strictifying) and substitution of strict 2-cells, but **not** under right whiskering. This is a **2-category with a
one-sided whiskering ideal**: the contexts form a monoid (one-hole contexts `Hole n` under plugging), and only the
submonoid generated by `inL` contexts acts on decorated cells. To our knowledge this one-sided structure, which comes
from a covering map acting on only one input of the generator, has not been studied as such in higher category
theory. *Literature check required before any novelty claim (working agreement rule 13).*

**Measurable predictions [prop].**
- Among `mod2pi` rules, the fraction whose decoration is killed by the *ambient* contexts in which they fire during
  e-graph saturation predicts which can be used unguarded. The ruler already does this numerically
  (`ruler.select(..., unwinding=True)`); the 2-categorical form makes it a syntactic check on the `Hole` path (all
  `inL` above the redex ⇒ safe).
- The closed form `(1/2πi)∮ d log b` (§2.4(g)) predicts that decorations jump only across real-codimension-1 walls
  where a Log argument crosses `(−∞, 0]`. `eml/boundary.py` tests that prediction directly.

### 4.3 Single-operator generation vs finite bases

**What `SingleOperatorUniversality.lean` actually proves [lean].** The file does *not* contain a minimal-generator
theorem in the abstract. It contains:

1. `mirror_eval`, `mirror_defined`, `mirror_gates`, `mirror_mirror`: the swapped operator `exp y − Log x` generates
   an isomorphic free theory, with gate counts preserved.
2. Generation of the field operations, transported through `mirror` from the `Compact` gadgets on stated domains:
   `swapped_exp`, `swapped_ln` (needs `OffCut`), `swapped_neg` (8 gates, on `−π < Im ≤ π` and `≠ e`),
   `swapped_global_neg` (16 gates, off 0), `swapped_sub`, `swapped_add` (real inputs, `b ≠ e`), `swapped_mul`.
   `neg_witness_sizes` decides the gate counts 8 and 16.
3. Two **negative** results about alternative single operators: the closed terms of `quotient(x, y) = Log y / exp x`
   take only the values `0` or `1` (`quotient_closed_values`), so `e` is not a closed term
   (`quotient_no_closed_e`); and the "interpolated" operator specializes to `exp` and `−log`, but with a polynomial
   guard.
4. `lower_eml`: the lower-branch operator is conjugate to `eml`.

As a categorical statement: **the free Lawvere theory on one binary operation and one constant admits a model
functor into (partial) ℂ whose image generates, on stated domains, the elementary-function clone**. The repo
proves the generating gadgets. Odrzywołek (2026) is the source of the completeness claim.

**The contrast with Wilkie and Gurevič [thm].** Tarski's high-school identities (HSI) for `⟨ℕ⁺, 1, +, ×, ↑⟩`: Wilkie
(1981) exhibited the identity

```
(A^x + B^x)^y · (C^y + D^y)^x = (A^y + B^y)^x · (C^x + D^x)^y,
A = 1 + x,  B = 1 + x + x²,  C = 1 + x³,  D = 1 + x² + x⁴,
```

true in ℕ⁺ but not derivable from the eleven high-school axioms. Gurevič (1990) proved that **no finite set of
axioms** suffices. Burris–Yeats (2004) survey the problem.

**The EML data so far [repo].**

| n | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| trees of size n, `Catalan(n)·3^{n+1}` | 9 | 54 | 405 | 3,402 | 30,618 | 288,684 | 2,814,669 |
| `B_n` (new basis rules) | 0 | 0 | 1 | 6 | 10 | 98 | 1,360 |
| cumulative basis (no schemas) | 0 | 0 | 1 | 7 | 17 | 115 | 1,475 |
| cumulative basis (with schemas) | 0 | 0 | 1 | 4 | 10 | 68 | 802 |
| `B_n` / trees of size n | – | – | 2.5e-3 | 1.8e-3 | 3.3e-4 | 3.4e-4 | 4.8e-4 |
| gap (stated) | – | – | 0.167 | 0 | 0.0088 | 0.0120 | 0.0142 |
| gap (no proof even `mod 2πi`) | – | – | 0 | 0 | 0.0035 | 0.0027 | 0.0045 |

(The n ≤ 7 run reports a cumulative basis of 115 at n = 6. The earlier n ≤ 6 run reported 116. The difference
comes from re-running selection. Both numbers are quoted from their own summaries.)

**Reading.** Under a finite basis, `B_n` would eventually be 0. Instead, `B_n` is a roughly constant-to-rising
fraction of all trees of size n from n = 5 to n = 7. **Budget caveat:** at n ≤ 6 every saturation reached a
fixpoint, so the budget did not bind. At n ≤ 7, 3,107 of 3,269 saturations stopped on the time limit, so the n = 7
basis (and its 373 Wilkie candidates) is an **upper bound inflated by budget**. This is evidence against a plateau,
not a proof.

**Proposition 4.3.1 (a Richardson-type obstruction, conditional) [thm, given hypothesis H].** Let `𝒥^tot_ℝ` be the
set of pairs of EML trees `(s, t)` such that `s(x) = t(x)` for all real `x ∈ ℝ^k`, under the **total** Mathlib
semantics (`log 0 = 0`).

> **(H)** There is a computable translation taking each expression built from integer constants, `+`, `×`, `sin(π·)`,
> `exp` and total `log` to an EML tree with *identical total values on all of ℝ^k*, including the integer points.

If (H) holds, then `𝒥^tot_ℝ` is Π₁-hard, hence not recursively enumerable. Consequently **no finite (or r.e.) set
of rules generates `𝒥^tot_ℝ` under equational logic**, or under any proof system with r.e. theorems.

*Proof.* `EML.ForAll.pi1_iff_identity` **[lean]** reduces each sentence `∀n ∈ ℤ^k, P(n) ≠ 0` (P an integer
polynomial; every Π₁ sentence has this form by MRDP) to the identity `exp(log G(x)) = G(x)` on ℝ^k, with
`G = P² + Σ sin²(πxᵢ)`. By (H) this is a computable member-or-not instance of `𝒥^tot_ℝ`. If `𝒥^tot_ℝ` were r.e.,
every Π₁ set would be r.e., hence recursive, which is false. A finite rule set under equational logic has r.e.
consequences. ∎

**Why (H) is not yet established, and why it matters.** The repository's gadgets hold on *domains* (`addRealTree`
needs `b ≠ e`, `mulTree` needs non-zero arguments, and so on). Richardson's device concentrates all information on
the **integer points**, so a gadget exception set that meets ℤ^k breaks the reduction. Discharging (H) means
building *total, exception-free* EML circuits for `+`, `×` and `sin(π·)` on ℝ, or proving that none exist. That is a
concrete Lean milestone (W1 in §5). In the guarded Python semantics the encoding fails outright (at zeros of `G`,
`exp(log G)` is undefined and the guarded identity is vacuously true), so **the real-line law book and the total
semantics really are different theories**.

**Conjecture 4.3.2 [conj].** The *complex-global* fragment (laws valid on all of `ℂ^k` off zero Log arguments) has
no finite basis under unguarded equational logic plus decorated 2-cells. In 2-categorical terms, `T_EML^glob` has
irreducible generating 2-cells at unboundedly large sizes.

*Evidence:* the growth table above, restricted to global rules (39 at n ≤ 6, 559 at n ≤ 7).
*Why this fragment is the right one:* complex-global trees are piecewise holomorphic, so Richardson's real-variable
device does not apply. Zero-testing for exp-log *germs* is decidable relative to constants (Risch structure theorem;
Shackell; van der Hoeven), and constants are decidable under Schanuel's conjecture (Richardson 1997). So the
complex-global fragment plausibly has a **decidable** identity problem on each connected component off the cut
locus, which is the Wilkie/Gurevič regime (finite-basis failure without undecidability), not the Richardson regime.
*Routes to a proof:* (i) Gurevič-style separating models, i.e. for each n a partial magma satisfying every global
law of size ≤ n but failing a larger one; the noncommutative and p-adic models of §2.4 are natural candidates;
(ii) Squier/Malbos–Mimram homological invariants of the convergent completions, if the guarded setting can be made
to fit.

### 4.4 Neural 2-cell discovery with kernel arbitration as a measurable scaling law

Automated equational-theory exploration (Ruler/Enumo) and automated coherence proofs exist separately. ExperimentEML
adds a **learned generator** whose every accepted output is kernel-checked, which makes discovery rate a measurable
quantity.

**Current measurements [repo].** Proposer: 656,137 parameters (default `d = 128`, 3 layers, 4 heads). It was
trained on the 116-rule seed book. Over three self-improvement rounds of 160 Lean checks each, it accepted
7 → 20 → 33 laws (4.4% → 12.5% → 20.6%), all `<global>`, at sizes 7–10.

**Honest scope.** The proposer's novelty filter is *syntactic* (reflexivity, duplicates, outer congruence wrappers,
one-step substitution instances: `LawBook.novelty_rejection_reason`). The summary JSON reports no e-graph
derivability check of the 60 laws against the 116-rule basis. So "Lean-accepted" means **true**, not **basis-new**.

**Proposed scaling law [prop].** Define, for a proposer of size `P` trained with compute `C`:

- `A(P, C)`: Lean acceptance rate (true laws per check);
- `N(P, C)`: rate of **basis-new** laws, i.e. accepted laws not derivable from the current basis within the
  stated e-graph budget (rule 12 of the working agreement);
- `W(P, C)`: rate of **Wilkie-type** 2-cells, i.e. basis-new laws with no derivation even at 10× budget.

The categorical framing fixes what to count: `A` counts 2-cells, `N` counts *generating* 2-cells of the
presentation, and `W` estimates generators at the frontier of the 3-cell structure. A power law in `N` versus
compute, measured across n = 7…12 with the MAP-Elites niche coverage (49 reachable niches) as the diversity
control, is the first quantitative test of "how Gödelian" the theory is in practice.

### 4.5 Hyperbolic geometry of free theories and rewriting quotients

**Why hyperbolic [thm].** The number of trees of size n over three leaves is `Catalan(n)·3^{n+1} ~ 3·12ⁿ/(√π n^{3/2})`,
which is exponential. Trees embed in the hyperbolic plane with arbitrarily small distortion (Sarkar 2011) but not
in any fixed-dimensional Euclidean space with bounded distortion. Poincaré embeddings (Nickel–Kiela 2017) use this
in machine learning.

**What the atlas does now [repo].** In `center_one` mode, the ring of size-n laws sits at Euclidean radius
`r = tanh(αn)`, which is hyperbolic distance

```
d_H(0, r) = 2·artanh(r) = 2αn = 0.36 n        (α = 0.18),
```

exactly linear in size. A hyperbolic circle of radius `d` has circumference `2π sinh d ≈ π e^{d}`. So at fixed
hyperbolic node spacing δ, ring n holds about `(π/δ) e^{2αn}` nodes.

**Capacity matching [prop].** To hold all trees of size n at constant spacing needs `e^{2α} ≥ 12`, i.e.
**α ≥ ½ ln 12 ≈ 1.24**. To hold the *observed basis growth* from n = 6 to 7 (1,475/115 ≈ 12.8) needs
α ≈ ½ ln 12.8 ≈ 1.27. The current α = 0.18 is a readability choice for ~180 plotted nodes. A geometry-faithful
mode would set α by the measured growth rate of whatever is plotted.

**Rewriting quotients and δ-hyperbolicity [prop].** The *free* space of trees with subtree-inclusion edges is
tree-like (0-hyperbolic). The *quotient* by the law book (vertices = classes, edges = single rule applications)
is not obviously so: confluence squares are 4-cycles. The Gromov δ of this quotient graph, measured size by size,
is a geometric invariant of the presentation. Small δ would justify hyperbolic embeddings for the proposer's
latent space; growth of δ would locate where the theory stops being "tree-like" and starts having 3-cell
structure (§3.4).

---

## 5. Next-milestone blueprint

Each milestone states its file(s), its content and its acceptance criterion. Lean milestones count as done only
under the repository gate: `lake build` passes, `sorry = 0`, axioms ⊆ `{propext, Classical.choice, Quot.sound}`
(`eml/lean_verify.py`), and the module is imported by `lean/EML.lean`.

### 5.1 Lean 4

| ID | Module | Content | Acceptance |
|---|---|---|---|
| **C1** | `lean/EML/Category.lean` | `TreeN`, `subst`, `subst_var`, `subst_subst`, `eval_subst`, `Defined`; `Ctx`, `SmallCategory Ctx`; `sem : Ctx ⥤ Type`; `TSem := Quotient sem.homRel`. | Builds. Plus a bridge lemma that `TreeN 3` with `EML.Tree.subst` agrees with `EML.Tree`/`EML.Tree.subst` (an equivalence of types commuting with `eval`). |
| **C2** | same | `GuardedEq`, `UnwindEq`, `unwind_iff_exp`, `whisker_left_slot`; restate every `law_k_exp` as `whisker_left_slot` applied to a decorated cell. | 74/74 n ≤ 6 exp-lifted laws re-derived through `whisker_left_slot`. |
| **C3** | same | `Hole`, `plug`, `Deriv`, `Deriv.sound` (no `sorry`); a `right_slot_counterexample` theorem formalizing Prop. 4.2.3 at `z = 4i`. | Builds; counterexample uses `Complex.log` bounds only. |
| **C4** | `lean/EML/CategoryRestriction.lean` | Restriction-category structure (Cockett–Lack axioms R1–R4) on `Ctx` with `f̄ = Defined`. | R1–R4 proved from `defined_subst`. |
| **T1** | `lean/EML/Tropical.lean` | `lse T a b := T * Real.log (Real.exp (a/T) + Real.exp (b/T))`; `max_le_lse`, `lse_le_max_add_log_two`; `tendsto_lse_max : Tendsto (fun T => lse T a b) (𝓝[>] 0) (𝓝 (max a b))`; softplus → ReLU; the link to `Tropical (OrderDual ℝ)`. | Builds. |
| **T2** | same | `lseTree : Tree`, an EML witness with `lseTree.eval ![T, a, b] = lse T a b` for `T > 0` and real `a, b`, built from `Compact`/`Arithmetic` gadgets with their guards discharged. | Builds; gate count recorded. |
| **H1** | `lean/EML/HopfTrees.lean` | `RTree` (nested inductive), `order`, `gamma`, elementary weights `Φ` for a tableau over ℚ, the list of the 8 trees of order ≤ 4, `rk4_order_four`. | `decide`/`norm_num` closes all 8 conditions. |
| **H2** | same | Admissible cuts; `Δ` on `MvPolynomial RTree ℚ`; coassociativity on trees of order ≤ 4 (by computation); a word → planar-tree embedding matching `IntegratorAlgebra.cuts`. | Builds; `eml4s_order_four` restated through the embedding. |
| **D1** | `lean/EML/Differential.lean` | `Weyl := RingQuot WeylRel` over `FreeAlgebra ℂ Bool`; the action on tree germs (from `Operators.ccr`); `DFinite`; `exp_dfinite`. | Builds. |
| **D2** | same | `expExp_not_dfinite` (growth-order argument). Stretch: use Mathlib's `IsLiouville` to state that `∫ e^{−x²}` has no elementary antiderivative over `ℂ(x)`. | D2a builds. D2b is research-grade: report a status, never a silent `sorry`. |
| **W1** | `lean/EML/TotalGadgets.lean` | Hypothesis (H) of Prop. 4.3.1: total, exception-free EML circuits for `+`, `×` and `sin(π·)` on ℝ in the total semantics, or a theorem that some cannot exist. | Either outcome is a result. |

Following the repo's one-topic-per-file convention, `EML.Category`, `EML.Tropical`, `EML.HopfTrees` and
`EML.Differential` are sibling namespaces, each its own module, imported from `lean/EML.lean` only once green.

### 5.2 Python and Rust integration

| ID | File | Content | Acceptance |
|---|---|---|---|
| **P1** | `eml/lawvere.py` (new) | `Ctx`, tuples of trees, composition by `operators.substitute_tree`; export of a tree/DAG as a **hypergraph with interfaces** (nodes = values, hyperedges = `eml` gates, copy made explicit). | Round-trip tree → hypergraph → tree is the identity on the n ≤ 7 corpus; `dag_stats` reproduced. |
| **P2** | `eml/defect.py` (new) | Cocycle `c(a, b)`, `K(z)`, decoration vectors (vectorizing `laws._unwinding`), and the **`Hole`-path strictness check** (all `inL` above the redex ⇒ decoration killed). | Agrees with `ruler.select(..., unwinding=True)` decisions on the n ≤ 6 and n ≤ 7 books. |
| **P3** | `eml/law_proposer.py` (extension) | (i) a `<mod2pi>` domain token for decorated 2-cells; (ii) a DAG/hypergraph tokenizer with port-graph positional codes replacing Dewey paths when sharing exists; (iii) a *derivation head* proposing `(rule, hole, σ)` steps. Lean remains the sole judge of rules; derivations are checked syntactically. | On held-out sizes, basis-new rate `N` (§4.4) reported next to the acceptance rate `A`, with the e-graph budget stated. |
| **P4** | `map_elites_laws/archive.py` (extension) | A fourth descriptor axis, **defect class** ∈ {strict, left-strictifiable, guarded-only}, keeping the reachable-niche logic explicit. | Niche counts reported; Lean-only admission unchanged. |
| **P5** | `eml/tropical.py` (new) | `lse_T` networks, the tropical-shadow filter `Deq` for real-line laws, and ReLU-limit certificates in Arb. | Filter never rejects a Lean-proved real-line law (soundness of a necessary condition). |
| **P6** | `eml/free_model.py` (new) | Matrix/free-probability model: evaluation of laws on random GUE/Wishart inputs; the commutator-ideal census (which laws survive in `M_n(ℂ)`); read-once trees via `⊞`. | Census of the 116-rule book with per-law max residuals as a function of `n`. |
| **R1** | `eml-core-rs/src/eml_enum.rs` (extension) | Evaluation modes besides complex float: dual numbers (tangent column), p-adic `mod p^k` integers for `eml_p`, and max-plus (for `Deq`). | Bit-identical keys to the Python reference on the n ≤ 6 corpus. |
| **R2** | `eml-core-rs/src/flip_graph.rs` (extension) | Octonion multiplication tensor (`8×8×8`) as a flip-graph target; the best scheme exported for a `ring`-checked Lean proof in the style of `BilinearKernels.lean`. | A Lean-proved scheme, with its rank reported as an upper bound only. |

### 5.3 Sequencing

```
1. C1–C2 (category + decorated cells)        ← smallest, highest leverage; reuses Symmetry/Substitution
2. P2 (defect.py) + P4 (defect-class niche)   ← immediate payoff in the existing ruler/MAP-Elites loops
3. T1–T2 + P5 (tropical)                       ← Mathlib-ready; certified ReLU limits
4. D1 + H1 (Weyl algebra, RK4 order conditions)
5. P1 + P3 (hypergraph proposer, derivation head)
6. W1 (hypothesis H) and C3–C4
7. P6, R1, R2, D2, H2 (research-grade)
8. Literature check (rule 13) on: stratified Lawvere theories, one-sided whiskering ideals,
   eml_p, tropical shadows; README/FUTURE.md updates only after that check.
```

### 5.4 Risks and what would falsify the thesis

- **The categorical layer adds no search power.** Test: P3's basis-new rate `N` must beat the current proposer
  at equal compute. Exp 9's adoption rule applies: better structure alone does not justify the switch.
- **Decorated 2-cells are rare in practice.** Contradicted already by the data: 113/116 seed rules and
  1,406/1,475 n ≤ 7 rules are flagged `mod2pi`.
- **(H) fails.** Then Prop. 4.3.1 is vacuous for the total semantics, and the finite-basis question for real-line
  laws reverts to the Wilkie regime. That is a clean outcome either way.
- **Budget artefacts.** All n = 7 derivability claims are within a budget that bound in 3,107/3,269 saturations.
  Every claim inherits that qualifier (rule 12).

---

## References

**Operator and project.** Odrzywołek (2026), arXiv:2603.21852v2. Nandi et al. (2021), *Rewrite Rule Inference Using
Equality Saturation* (Ruler), OOPSLA. Willsey et al. (2021), *egg*, POPL. Pal et al. (2023), *Equality Saturation
Theory Exploration à la Carte* (Enumo), OOPSLA. Mouret & Clune (2015), *Illuminating search spaces by mapping elites*.

**Categories and rewriting.** Lawvere (1963), *Functorial Semantics of Algebraic Theories*. Fox (1976), *Coalgebras
and cartesian categories*. Cockett & Lack (2002), *Restriction categories I*. Palmgren & Vickers (2007), *Partial
Horn logic and cartesian categories*. Corradini & Gadducci (1999), *An algebraic presentation of term graphs, via
gs-monoidal categories*. Bonchi, Gadducci, Kissinger, Sobociński & Zanasi, *String Diagram Rewrite Theory I–III*.
Squier (1987); Squier, Otto & Kobayashi (1994), *A finiteness condition for rewriting systems*. Burroni (1993),
*Higher-dimensional word problems*. Guiraud & Malbos, *Polygraphs of finite derivation type*. Malbos & Mimram
(2016), *Homological computations for term rewriting systems*, FSCD.
Coecke & Duncan (2011), *Interacting quantum observables*. Jeandel, Perdrix & Vilmart (2018), LICS.
Hadzihasanovic, Ng & Wang (2018), LICS.

**Algebras.** Litvinov (2005), *The Maslov dequantization, idempotent and tropical mathematics*. Zhang, Naitzat &
Lim (2018), *Tropical geometry of deep neural networks*, ICML. Connes & Kreimer (1998), *Hopf algebras,
renormalization and noncommutative geometry*. Butcher (1972), *An algebraic theory of integration methods*.
Hairer, Lubich & Wanner, *Geometric Numerical Integration*. Chartier, Hairer & Vilmart (2010). Calaque,
Ebrahimi-Fard & Manchon (2011). Munthe-Kaas & Wright (2008). Chapoton & Livernet (2001), *Pre-Lie algebras and the
rooted trees operad*. Grossman & Larson (1989). Baez (2002), *The Octonions*. Coxeter (1946), *Integral Cayley
numbers*. Jordan, von Neumann & Wigner (1934). Faraut & Korányi, *Analysis on Symmetric Cones*. Lieb (1973),
*Convex trace functions and the Wigner–Yanase–Dyson conjecture*. Golden (1965); Thompson (1965). Voiculescu, Dykema
& Nica, *Free Random Variables*. Robert, *A Course in p-adic Analysis* (Strassmann, Iwasawa log). Howell & Lafon
(1975).

**Differential algebra and logic.** Hardy (1910), *Orders of Infinity*. Rosenlicht (1972), *Integration in finite
terms*; Rosenlicht (1983), *Hardy fields*. Risch (1969). Singer (1981); Kovacic (1986); van der Put & Singer (2003),
*Galois Theory of Linear Differential Equations*. Stanley (1980), *Differentiably finite power series*. Zeilberger
(1990), *A holonomic systems approach to special function identities*. Wilkie (1996), *Model completeness results
for expansions of the ordered field of real numbers*. van den Dries, Macintyre & Marker (1997). Aschenbrenner, van
den Dries & van der Hoeven (2017). Corless, Jeffrey et al., the unwinding number. Richardson (1968); Richardson
(1997), *How to recognize zero*. Macintyre & Wilkie (1996). Wilkie (1981); Gurevič (1990); Burris & Yeats (2004),
*The saga of the high school identities*. Matiyasevich (1970); Davis, Matiyasevich & Robinson (1976).

**Geometry.** Gromov (1987), *Hyperbolic groups*. Sarkar (2011), *Low distortion Delaunay embedding of trees in
hyperbolic plane*. Nickel & Kiela (2017), *Poincaré embeddings for learning hierarchical representations*.

---

*Grade of this document:* a research plan with repository-grounded facts. No new theorem here is `PROVED_LEAN4`
until the milestones in §5 build. Literature-dependent novelty statements (§4.1–§4.2) await the rule-13 check.
