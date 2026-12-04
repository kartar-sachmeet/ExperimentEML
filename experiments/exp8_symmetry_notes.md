# Exp 8 symmetry thread: symmetries of the EML operator and of its laws

Date: 2026-11-23. Files: `eml/symmetry.py`, `experiments/exp8_symmetry.py`
(→ `exp8_symmetry_summary.json`, `exp8_symmetry_output.log`),
`tests/test_symmetry.py`, `lean/EML/Symmetry.lean` (imported from `lean/EML.lean`;
the full `lake build` passes and no theorem uses `sorry`).

Grades: **Lean** = kernel-checked; **probe-true** = Arb balls (160–200 bits, cut
sites taken as exactly on the axis) at random or stratum points; **derivable
within B** = `eml.ruler` saturation with `Budget()` = 8 iterations, 20k e-nodes,
300k work, slack 1; **exhaustive** = every tree up to the stated size, with a float
screen and Arb re-verification of every hit.

## 1. Pointwise symmetries of the operator `eml(a, b) = exp a − Log b`

| symmetry | exact domain | grade |
|---|---|---|
| left periodicity `eml(a + 2πin, b) = eml(a, b)` | all `a, b`, `n ∈ ℤ` | **Lean** `eml_periodic_left`; 1000/1000 Arb |
| right translation `eml(a, b·e^{−t}) = eml(a, b) + t` | `t ∈ ℝ`, `b ≠ 0` | **Lean** `eml_right_translate`; 1000/1000 Arb |
| same, `t ∈ ℂ` | holds iff `Arg b − Im t ∈ (−π, π]`; in general `+ t − 2πiK`, with `K = ⌊(π − Arg b + Im t)/2π⌋` | 1000/1000 Arb with `K` (naive form fails in 250/1000) |
| conjugation `eml(ā, b̄) = conj eml(a, b)` | `Arg b ≠ π`, i.e. `b ∉ (−∞, 0)` | **Lean** `eml_conj`; 1000/1000 Arb |
| conjugation on the cut | `Arg b = π`: `eml(ā, b̄) = conj eml(a, b) − 2πi` | **Lean** `eml_conj_cut`; 250/250 Arb (naive form 0/250) |
| conjugation of whole trees: `T(z̄) = conj T_low(z)` | **every** tree and leaf assignment, no hypothesis; `T_low` uses `Log_low z = conj Log(conj z)` (`Arg ∈ [−π, π)`) | **Lean** `eval_conj`; Arb: 0 differ in 2,906 decided cases (62 undecided because of precision) |
| `T(z̄) = conj T(z)` | when no `Log` in the evaluation sees a negative real (`NoCut`) | **Lean** `eval_conj_of_noCut`, `eval_real_of_noCut` |
| ... and where it fails | from real inputs: 399 of 982 random trees reach the cut, and the naive form fails in 345 cases | measured |
| laws transfer: `s(z̄) = t(z̄) ⟺ s_low(z) = t_low(z)` | all trees | **Lean** `law_conj_iff` |
| exp/Log swap `dml(a, b) = Log a − exp b = −eml(b, a)` | all | **Lean** `dml_eq_neg_eml`; this is the paper's "−EML" variant (Odrzywołek, Eq. 4c), so it is **not new** |
| `σ_L ∘ σ_exp = id` on values (`x ↦ exp(L x)`) | `x ≠ 0` | **Lean** `subst_exp_then_log` |
| `σ_exp ∘ σ_L = id` (`x ↦ L(exp x)`) | strip `|Im x| < π` only | **Lean** `subst_log_then_exp` |
| mirror `μ` (swap the children at every node) sends `L(exp t)` to `exp(L μt)` | syntactic; the value is `μt` when `μt ≠ 0` | **Lean** `mirror_logExp`, `mirror_logExp_eval`, `mirror_mirror` |

How `eml` and `dml` trees relate: `dml = −eml ∘ swap` is not a homomorphism of
trees. Writing a `dml` tree as an `eml` tree needs a negation at every node, and
`−x` costs 13–16 nodes. The constants over `{1}` are almost disjoint. New values
per size 1..9: `eml` 1, 2, 5, 11, 27, 76, 219, 644, 1930; `dml` 1, 2, 5, 13, 36,
103, 310, 961, 3047. The two sets share only three values (0, −1 and 0.179374…),
and five `dml` values are negatives of `eml` values (measured, Arb, rounded to
1e-12).

The only "duality" of the operator is therefore conjugation, which exchanges the
two closed branches of `Log`. The exp↔Log swap gives a different algebra
(the −EML cousin).

## 2. Symmetries of the law set

Conjugation acts on values, not on trees. For **`{1,x,y}`** the constants are real
and every stratum is conjugation-symmetric. By `law_conj_iff`, a rule therefore
holds on a stratum with `Log` iff it holds there with `Log_low`. Measured on all
116 rules of `laws/rules_n6_xy.json` (main + held-out + 6 random probes per
claimed stratum): 116/116 hold with the other branch, and 3,264/3,264 side checks
of `eval_conj` are equal. **Conjugation fixes every `{1,x,y}` rule statement.**
Corollary (Lean-provable from `eval_conj` + `evalLow_eq_eval`): the exact domain
of a `{1,x,y}` law is conjugation-symmetric away from the preimage of the cut.

For **`{1,x,i}`**, conjugation sends `i ↦ −i`. Among the 1,169 rules of
`laws/rules_n6_xi.json` that are sound at our probes, 1,146 still hold with
`−i` (principal branch) and **23 do not**: 20 real-line rules and 3 half-plane
rules, all failing on `neg_real`. Example:
`lawi_82: eml(eml(i,i), eml(eml(eml(i,i),x),1)) = L(x)`. With `−i` and `Log_low`,
every rule holds again (0 failures, as `law_conj_iff` requires). So `i ↦ −i` is
an isomorphism from the principal law set onto the `Log_low` law set. It is
**not** an automorphism of the principal one: 23/1,169 (2.0%) rules leave the
set. All 575 global rules are invariant.

**Soundness finding (rule 14).** Four stored rules in `laws/rules_n6_xi.json`
fail on a claimed stratum at that stratum's own main probes. The float pipeline
marked those probes *bad* (a `Log` argument below 1e-10 or an `exp` out of range)
or *ambiguous*, so they were skipped:
- `lawi_1149` (pos_real, neg_real): at `x = −0.37` the sides differ by exactly
  `2πi`, and at `x = 0.04` by `5·2πi`.
- `lawi_1161`, `lawi_1162`, `lawi_1165` (pos_real): at `x = 0.37` the sides
  differ by about 2.3 whichever branch is taken.

All four are confirmed by `exact_eval` at 60 digits, by mpmath `Circuit.evaluate`
in both branch modes, and by Arb. `laws.judge` still reports them as holding
today. All four are Lean *conjectures*, so no Lean theorem is affected. The fix
belongs in the main pipeline: an unevaluable probe should trigger an mpmath
re-evaluation, not an exclusion. Not fixed here (existing files untouched).

**Tree maps on the `{1,x,y}` basis** (116 rules; each image is re-judged by
`laws.judge`, then checked for derivability from the basis within B on its own
stratum profile):

| map | images judged | laws | profile kept or grown | derivable within B | notes |
|---|---|---|---|---|---|
| swap `x↔y` | 0 (116 fixed up to renaming) | — | — | — | rules are patterns, so the swap is the identity on the basis |
| mirror `μ` | 116 | **37** | 21 | 35 | 79 fail at signature probes; 28 images are themselves basis rules; 2 are not derivable (see below) |
| `x → exp x` | 116 | 116 | 61 | 114 | 2 stop on budget (work); strip → real-line once |
| `y → exp y` | 115 (+1 fixed) | 115 | 72 | 113 | 2 stop on budget |
| `x, y → exp` | 116 | 99 | 25 | 99 | 17 are **unevaluable** in floats (`exp∘exp` overflow) on every claimed stratum, none refuted |
| `x → L x` | 116 | 116 | 95 | 113 | 3 stop on budget; strip → global once |
| `y → L y` | 115 | 115 | 81 | 112 | 3 stop on budget |
| `x, y → L` | 116 | 116 | 95 | 113 | 3 stop on budget; real-line → strip 3× |
| `x → exp(L x)` (`σ_L σ_exp`) | 116 | 116 | **116** | 116 | the value map is the identity (Lean) |
| `x → L(exp x)` (`σ_exp σ_L`) | 116 | 116 | **116** | 116 | strip → global once; identity on the strip (Lean) |
| `y → x` | 83 (+32 trivial, 1 fixed) | 83 | 83 | 83 | |
| `y → 1` | 86 (+29 trivial, 1 fixed) | 86 | 86 | 85 | 5 real-line → global; 1 **saturated** (below) |

Budget stops (`work`, `iterations`, `seconds`) are "not derivable within B" only;
the images are 3–12 nodes larger than the rule. Three images **saturate**: the
e-graph closes without deriving them, at B and again at 10× B (all
`saturated`). Each is probe-true and has at most 6 internal nodes:
- `μ(law_21)`: `eml(y, L-shape(eml(eml(1,x),x))) = eml(eml(1,x), …)` on pos+neg
  real (mod 2πi);
- `μ(law_24)`: likewise (mod 2πi);
- `law_114[y := 1]` on neg_real:
  `eml(1, eml(eml(1,1), eml(eml(eml(1,x),1),1))) = eml(x, eml(eml(x,1), eml(eml(eml(x,x),1),1)))`.

These are **candidate gaps of the n ≤ 6 `{1,x,y}` basis**: identities of size ≤ 6
that the 116 rules do not derive. The likely cause is that mining only pairs each
member with its class representative. They are not proved non-derivable
(budget-relative, rule 12).

**The group and its orbits.**
- Automorphisms of the law set: `G = S₂ (x↔y) × Z₂ (conjugation)`.
  - On the 116 rules up to renaming, `G` acts trivially: 116 orbits of size 1,
    because rules are patterns and conjugation fixes every `{1,x,y}` statement.
  - On concrete identities (no renaming), 6 rules are swap-fixed. These are
    exactly the commutativity laws (e.g. `law_10`: `e − Log y − Log x` is
    symmetric). The swap closure of the basis therefore has 6 + 2·110 = 226
    concrete identities.
- Endomorphisms (not invertible on the law set):
  - The substitutions `σ_exp`, `σ_L` generate a monoid with `σ_L σ_exp = 1`
    globally (Lean). `σ_exp σ_L = 1` holds only on the strip (Lean). This is
    the bicyclic relation `qp = 1 ≠ pq`, which becomes `ℤ` on the strip.
  - Images under them are always laws and always derivable (one rule
    instance). Their content is **domain transport**: for example, `σ_exp`
    sends the strip rule `L(exp x) = x` to a real-line law, and `σ_L` sends it
    to a global law.
- The **mirror** is not a symmetry: most mirrored rules are not laws.
  Of the 116 mirrored rules, 37 are laws (79 fail at the signature probes).
  - Inside the basis the mirror pairs 28 rules into **14 two-element orbits**,
    for example `law_10 ↔ law_13` and `law_11 ↔ law_14`. Under `⟨μ⟩` the basis
    therefore falls into **102 orbits (88 singletons + 14 pairs)**.
  - A mirror pair almost always exchanges the profile. In 30 of the 37 laws one
    side is global and the other real-line, or the reverse.
  - The mechanism is `mirror_logExp` (Lean): `μ(L(exp t)) = exp(L(μt))`. The
    strip-only cancellation `L(exp x) = x` becomes the global `exp(L x) = x`;
    `law_6` mirrors to it.
  - A mod-2πi defect absorbed by `exp` in a left slot becomes an exact identity
    in a right slot, and conversely.
  - So `μ` is a *partial* symmetry: an involution on trees that maps 32% of the
    basis to laws, with the domains changed. It is not an automorphism.

## 3. Continuous groups

**U(1) on one variable** (`x ↦ e^{iθ}x`). Exhaustive over `{1,x}` with at most 7
internal nodes: 77,041 classes in which `x` is evaluable at every probe. A float
screen marked 1,023; each was re-verified at 200 bits in Arb, with exact
rotations at θ = 0.05, 0.11 (local) and 2π/3 (global):
- Constant (locally): 77.
- **Homogeneous, global:**
  - degree 1: 15 classes (e.g. `x`, `exp(L x)`);
  - degree −1: 21 classes (smallest: `eml(eml(1,x),1) = e/x`, size 2);
  - degree −2: 2 classes (size 6: `eml(eml(eml(1, eml(eml(1, eml(1,x)),1)), x), 1)`).
- **Homogeneous, local only:**
  - degree 0: 1 class (piecewise constant mod 2πi);
  - degree −1: 1 class;
  - degree **−e^{e−e^e} ≈ −3.973×10⁻⁶**: 1 class at size 7, a non-integer power
    `c·x^λ`, which is necessarily multivalued.
- **Log type (`T(e^{iθ}x) = T(x) + iμθ`), always local only:**
  - μ = −1 (97 classes), 1 (32), ±2 (6);
  - μ = −e^{e^e−e} ≈ −251,697, −(1 + e^{e^e−e}), −e^{e−e^e};
  - other transcendental constants: −0.0575, −1.0575, −17.40, −18.40.
- The rest, 76,776 classes (99.7%), have no U(1) covariance.

So the characters that occur are integer degrees (global) plus a few transcendental
local degrees, and every log-type covariance is broken globally by the cut
(monodromy `2πiμ`).

**Two variables** `{1,x,y}`, at most 6 internal nodes (323,175 trees, 314,288 classes):
- **Diagonal U(1)** `(x,y) ↦ e^{iθ}(x,y)`, among classes that use both variables:
  - homogeneous of degree 1, global: 7;
  - degree −2, global: 1;
  - log type: μ = −1 (7), 1 (4), −2 (2), −e^{e^e−e} (2);
  - locally constant: 5;
  - no degree-0 (that is, `f(x/y)`) non-constant class at ≤ 6.
- **SO(2) on real `(x, y)`:** no non-constant invariant class with ≤ 6 internal
  nodes. The float screen proposed 6; Arb rejected all 6.
- The certified-gadget tree `x² + y²` (39 internal nodes) is invariant: 40/40
  Arb checks equal `x² + y²` exactly, with rotation error ≤ 2.1×10⁻¹⁶ in
  floats.
- So the smallest SO(2) invariant has between 7 and 39 internal nodes
  (exhaustive lower bound, constructive upper bound).
- **x ↔ y symmetric** classes that use both variables: 13 with ≤ 6 internal
  nodes. Example: `eml(x, eml(eml(1, eml(eml(y,1),1)),1)) = e^x + e^y − e` (on the
  strip of `e^y`); others are symmetric through `Log x + Log y`.

What is and is not established:
- **Established (classical analysis, not formalised).** Off the cut preimages a
  tree is holomorphic in its complex leaves. A tree that is locally invariant
  under U(1) (`z ↦ e^{iθ}z`) is therefore locally constant. So is one locally
  invariant under SU(n) on ℂⁿ, n ≥ 2: the complexified Lie algebra sl(n) spans
  the tangent space at every `z ≠ 0`.
- **Covariance.** U(1)-covariance means `z·T′ = λT` (homogeneous, `T = c z^λ`)
  or `z·T′ = μ` (log type, `T = μ Log z + c`) locally.
  - Only integer degrees `λ` were found, and only those are **global**
    (monodromy).
  - Log-type trees are never global, because the cut makes them jump by
    `2πiμ`.
- **Real rotations do have invariants.** SO(2) on real `(x, y)` and SO(n) on ℝⁿ
  have invariants `f(|x|²)`, which EML can express on real inputs:
  `x² + y² = add_total(sq x, sq y)` with 39 internal nodes from certified
  gadgets (`EML.Compact.mul`, `EML.Ladder.add_xy_total`). SO(3) adds one more
  `add_total` and `sq`.
- **Not established.**
  - The minimal size of an SO(2)-invariant tree: we have only the bracket
    (6, 39].
  - Lean proofs of the U(1) classification.
  - Whether integer degrees other than ±1 and −2 (for example +2, from
    `exp(2 Log x)`) appear by size 8. A non-integer local degree already
    appears at size 7.

## 4. Literature check (rule 13)

- **Odrzywołek 2026, arXiv:2603.21852v2** (read online, HTML v2). It defines
  three cousins: EML with constant 1; EDL `exp x / ln y` with constant e; and
  −EML `ln x − exp y = −eml(y, x)` with constant −∞.
  - Our exp/Log swap is exactly −EML, so it is **known**.
  - The paper notes that the 2πi jump of the simplest `ln` form on the negative
    axis gives the wrong sign of `i`, and that one fix is to "redefine the
    branch for EML itself". That is our `Log_low`.
  - It does not discuss conjugation symmetry, translation covariance, laws
    under tree maps, or group actions. It mentions chirality ("clockwise variant
    is valid as well") for its diagram notation only.
- **Stachowiak, arXiv:2604.23893**, "Algebraic structure behind Odrzywołek's EML
  operator". It writes `S(x, y) = M(f x, f⁻¹ y)` with `M` an abelian-group
  subtraction (axioms: neutral element, `M(x,x) = e`, anti-associativity). It
  notes that the periodicity of exp makes `ln(exp z) = z` "only formal".
  - Our right-translation covariance is the group translation of this
    structure, made exact for real `t` with the unwinding number for complex
    `t`. The underlying idea is therefore **known in spirit**. The Lean
    statements and the unwinding form are ours.
- **Carney, arXiv:2605.01636**, "Inexpressibility in Exp-Minus-Log": shows that
  every EML number is computable (EML is equivalent to Chow's EL numbers). No
  symmetry content.
- **Conjugation and branch cuts.**
  - Mathlib `Complex.log_conj_eq_ite` already states the defect of
    `log(conj z)` on the cut.
  - Kahan, *Branch Cuts for Complex Elementary Functions* (1987), discusses
    conjugation symmetry on cuts via signed zeros.
  - Corless, Jeffrey et al. introduced the unwinding number.
  - The operator-level and tree-level conjugation theorems are direct
    consequences; we claim them only as EML formalisations, not as new
    mathematics.
- **Ruler / Enumo** (Nandi et al. 2021; Pal et al. 2023). Rules are kept up to
  variable renaming, as here. No symmetry-group analysis of rule sets was found
  in the abstracts and README searched.
- **Hardy fields / exp-log identities.** Richardson (1968) and Macintyre–Wilkie
  (1996) appear in the spec; no specific symmetry results were searched beyond
  those.
- **Possibly new (needs a deeper check before any claim):**
  1. The 23/1,169 measurement that `i ↦ −i` is not a symmetry of the principal
     `{1,x,i}` law set.
  2. The mirror pairing of basis rules, i.e. the exchange
     `L(exp t) ↔ exp(L t)`.
  3. The U(1) census of small trees.
  4. Three identities of size ≤ 6 that the stored basis does not derive.
  All three are small measured facts, not theorems of general interest.

## 5. Open questions

1. Is every mirror-law pair explained by `mirror_logExp` (`L∘exp ↔ exp∘L`)
   together with left-slot absorption (`exp` kills the `2πi`)? A Lean schema
   would make this a theorem.
2. A Lean statement of the U(1) classification for trees, and of the absence of
   holomorphic SU(n) invariants.
3. The smallest SO(2)-invariant non-constant tree: somewhere in (6, 39].
   Search sizes 7–12 with the meet-in-the-middle tools.
4. The branch-symmetric operator `eml_sym(a, b) = exp a − (Log b + Log_low b)/2`
   is conjugation-equivariant everywhere. Is it still complete with constant 1?
   (It is single-valued only off the cut; on the cut it equals `ln|b|`.)
5. Fix the four unsound stored `{1,x,i}` rules (mpmath re-evaluation at
   unevaluable probes), then re-run selection.
