# What the EML experiments have found, built, and still lack

Project: Gödel-Indexed Tokenization for Mathematical Language Models (Kartar AI Labs).
Operator: `eml(a, b) = exp(a) − Log(b)`; with the constant `1` it generates every
elementary function (Odrzywołek 2026, arXiv:2603.21852v2).

Updated 2026-11-24 (circuits and Arb, derivatives, Lie groups, symmetries, the flagged-probe fix). Details, tables and caveats live in
`README.md` (Exp 1–8 sections) and `FUTURE.md`; the Exp 8 spec is `CLAUDE.md`.

**Grades used below** (spec rule 11–14):
- **Lean** – kernel-checked theorem, no `sorry`;
- **exhaustive** – every tree up to the stated size was examined, subject to the library's pruning, value-dedup and precision limits (a search bound, not a Lean proof);
- **probe-true** – passed probes, 50/100-digit checks, random and cut-crossing searches;
- **measured** – a count or curve produced by a stated procedure and budget.

---

## A. Mathematical findings about EML

### Minimal sizes (Exp 6–7, re-audited in Exp 8 Gate 0)
| result | grade |
|---|---|
| `x + 1`: Lean-proved 13-internal construction; no tree with ≤ 12 internals found (complex-global, principal `Log`, no ±∞; Odrzywołek's Table 4 lists 9 internals under the paper's conventions) | exhaustive search under pruning, dedup and match-cap limits (≤ 12) + Lean (13) |
| `2 = 9`, `−1 = 8`, `1/e = 9`, `ln 2 = 12`, `3 = 14`, `1/2 = 15`, `4 = 19` | exhaustive-search minima (value-dedup and precision limits; not Lean lower bounds) |
| `i ≤ 33`, `−i ≤ 29`, `π ≤ 48` (Oct 2026 records were 75 and 126) | Lean |
| `−x ∈ [13, 16]`, `i, π ≥ 20` (Odrzywołek's timed-out float searches imply `i ≥ 28`, `π ≥ 27`; not re-checked branch-exactly) | exhaustive-search lower bound + construction |
| Ω = W(1), γ, ζ(3), Catalan G, golden ratio: no tree with ≤ 19 internals | exhaustive + MITM, no overflow |

### The laws of EML (Exp 8; n ≤ 6 internal nodes unless a row says n ≤ 7)
| finding | grade |
|---|---|
| Over `{1, x, y}`: 6,809 identities follow from **116 rules**, or **66** when three-variable schemas are allowed (61 of them schemas) | measured, derivable within budget |
| Over `{1, x, i}`: basis **1,173**, **113** with schemas (committed run; the flagged-probe fix refutes 4 of these, leaving 1,169; the 113-with-schemas figure has not been re-verified); adding `i` multiplies the basis and the gap statistic (0.012 → 0.116 at size 6) by ~10 (Richardson's direction) | measured |
| ~99% of all rules (113/116, 1,167/1,173, 156/157 schemas) are "exp and Log cancel, modulo 2πi": their content is their **exact domain** | measured (normal-form screen) |
| Every mod-2πi rule has a global form `exp(lhs) = exp(rhs)`: 657 of 658 proved | Lean |
| Exact domains are sectors: the log-lift example with `a=i, b=1` holds for `x ≠ 0` and `sin 1 − π ≤ Arg x < π`; earlier probes missed both endpoint conventions | **Lean** sufficient sector, exact Python tree binding; analytic interval union separately tested |
| Most compressive law: `eml(a, eml(eml(a, w), 1))` does not depend on `a` (for real `a`), support 645 rule pairs | probe-true; global exp-form Lean |
| Basis curves 0,0,1,7,17,116 (`{1,x,y}`) and 0,0,4,21,115,1173 (`{1,x,i}`): **no plateau yet** | measured |
| 29 (`{1,x,y}`) and 398 (`{1,x,i}`) Wilkie candidates: Lean-proved, not derivable from smaller rules at 10× budget | measured; not a non-derivability proof |
| At n ≤ 7 over `{1,x,y}`: basis 1,475 (802 with schemas), 411 Lean as stated, 1,064 conjectures; 3,107 of 3,269 saturations stopped on wall-clock time, and 371 of the 373 Wilkie candidates through n ≤ 7 had a numerically blocked rewrite | measured, **budget-bound**: an upper bound on the basis, not evidence about a finite basis |

### Structure and size
| finding | grade |
|---|---|
| Storing repeated subtrees once (DAG) shrinks certified constructions to 22%: π 48→28, sin 813→139, multiplication 2,831→106 | measured |
| Token-cost compression, with no hints, rediscovers the calculator ladder: `exp`, `Log`, `a − b`, `b / a`, `2`, `−1`; most useful token `e − a = eml(1, eml(a, 1))` | measured |
| Most compressive certified gadget: `eml(a, eml(eml(b,c),1)) = exp a − exp b + Log c (mod 2πi)` — the same shape as the top law | measured |

### Families, sums and the Riemann hypothesis
| finding | grade |
|---|---|
| 115 non-trivial sum/product closed forms (e.g. Σ log(1+1/k) = log(n+1), Σ 1/(k+k²) = n/(n+1), Π(1+1/k) = n+1) | 112 Lean (induction), 3 probe-true |
| **Closed-form gap**: 95.7% of k-dependent sums (99.3% of products) have no closed form within 4 operations | measured (budget-relative) |
| Divisibility inside EML: `Σ_{j<d} (1 + e^{−2πi jn/d}) = d + d·[d∣n]`, so σ(n) is an EML family with no number theory in the generator | numerical probes through n=24; compact circuit undefined at n=3 |
| **RH in EML form**: `RH_EML := ∀ n ≥ 2, gapT n is defined and evaluates to 0` (Lagarias 2002), a Lean `Prop` bound to the Python trees by `rfl` | compact assertion disproved at n=3 in RHDomainCheck.lean; see Programs.lean for the validated program |
| `gapT 24`: 2.4 × 10¹¹ nodes as a formula, 13,670 as a DAG — RH is a small circuit family, not a small formula family | measured |
| Lagarias inequality holds for 2 ≤ n ≤ 200,000; tightest at n = 12 (σ/B = 0.9886) | measured (known far beyond) |

### Self-similar (rational) trees: `fix F = F(F(F(...)))` (2026-11-15)
An infinite tree whose leaf `x` points back to the root; value `lim F^k(1)`, a limit of finite trees.
Sweep: every `F` over `{1, x}` with ≤ 9 internals (5.8M trees, 1.19M converge, 831,539 distinct limits at float resolution).
`experiments/exp8_rational_trees.py`, `eml/rational.py`, `lean/EML/Rational.lean`.

| finding | grade |
|---|---|
| The two slots are dynamically opposite: iterating `eml(z, c)` is the exponential family `λe^z` with `λ = 1/c` (Julia sets: all of ℂ at c = 1, Cantor bouquets of Hausdorff dimension 2 for c > e); `eml(a, z)` contracts where \|z\| > 1 | classical (Misiurewicz 1981, McMullen 1987) |
| `fix eml(1, x) = W(e^e) ≈ 2.01678`, size 1 | 50 + 300 digits |
| **Ω = W(1) at rational size 9**, while no finite tree with ≤ 19 internals equals Ω: `F(z) = log(e^z − log z − z)` | **Lean** (`omega_fixed`: fixed point); attracting, 300 digits |
| **ln 2 at rational size 6** (finite minimum 12): `F(z) = log(e^z − log(e^z − 1))`, superattracting (F′ = 0) | **Lean** (`lnTwo_fixed`) |
| **1/2 at rational size 9** (finite minimum 15): `F(z) = z·exp(e^{1−z} − e^z)` | **Lean** (`half_fixed`) |
| **`fix` is a root finder**: `eml(1, eml(eml(1, w), 1)) = log w`, so `F(z) = log(e^z − G(z))` is fixed exactly at the zeros of `G`; attracting when \|1 − G′(z)e^{−z}\| < 1. All three hits have this or a similar shape | Lean (per instance) |
| 15 constants with ≤ 7-internal `F` are cheaper as `fix` than as any finite tree (e.g. 6 vs 15, 7 vs 17) | 50 + 300 digits |
| 19,767 of 20,190 attracting limits with ≤ 7-internal `F` equal no finite constant with ≤ 17 internals | float (1e-9) |
| Not reached with ≤ 9: golden ratio, √2, 3, π, ±i, Dottie number, γ, ζ(3), Catalan G | exhaustive within the bound |
| **Golden ratio at rational size 19**: `fix log(e^z − log(z² − z))`; **√2 at 19**: `fix log(e^z − log(z² − 1))` (no finite tree ≤ 19 for either). Found by searching `H` with `H(t) = 1` (`eml/rootfind.py`, `exp8_root_fix`, library 8 + meet in the middle); `z²` comes from a 7-node `2 log z` | **Lean** (`golden_fixed`, `sqrt_two_fixed`, general `rootFix`); seed 1 converges, \|F′\| = 0.557 / 0.312 |
| π: no tree of the root-finder shape `L(eml(x, H))` with fix size ≤ 21 (library 8 + pairs). Real trees reach π only through iπ = Log(−1), and removing the i needs a halving or a squared copy of Log(−1), which the tree count charges twice | bound for this shape only |
| **The constant cloud is dense, not fractal in the limit**: largest gap among real constants in [0, 4] shrinks ~3× per size (1.14 at ≤5 → 5.1e-5 at ≤17); fitted box dimension rises 1.0 → 1.72 (finite, ≤17) and 1.77 → 1.94 (rational, ≤9). Fractal structure lives in the dynamics (Julia sets), not in the closure of the values | measured |

### The operator ladder (2026-11-19)
| finding | grade |
|---|---|
| A 7-node constant `C = e − log(e^e − log(e − e^e))` with `0 < Im e^C < π` makes `x + y` and `x − y` exact for **every** real pair (23 nodes each; compact trees exclude `y = e` or `x = 0`) | **Lean** (`add_xy_total`, `sub_xy_total`) |
| Every compact-gadget guard `exp 1 − log w ≠ 0` is exactly `w ≠ e^e` | **Lean** (`guard_of_ne`) |
| sin, cos, tan, cot, sec, csc on the complex plane off a discrete set (135–307 nodes, DAG 57–81), replacing `[0, 1]`-only sin/cos | **Lean** |
| arctan (= Mathlib `Complex.arctan`), arcsin, arccos, arsinh; xʸ, roots, log_y x, \|x\| | **Lean** |
| **The branch cut is a floor function**: `fract x` (244 nodes) and `⌊x⌋` (267) for every real `x`, so the arithmetic-term integer functions (Mazzanti), including `n!`, are EML-expressible | **Lean** (`fract_real`, `floor_real`); classical idea, EML construction ours |
| `Γ(s)` and `m!` are limits of a certified tree family equal to Mathlib's `GammaSeq` | **Lean** (`gamma_limit`, `factorial_limit`) |
| DFT on ℤ/2 = the total ± trees; `e^{−πx²}` (73 nodes) is a fixed point of Mathlib's Fourier integral | **Lean** (`dft_two`, `gauss_fourier_fixed`) |

### A math dictionary as circuits (Fungrim, 2026-11-19)
| finding | grade |
|---|---|
| 678 of 2,230 Fungrim equalities compile to EML circuits (median 29 gates, max 171); the whole dictionary is **one shared circuit of 5,014 gates** (27,910 as separate circuits) | 30-digit branch-exact checks on each entry's domain |
| In 529 entries one side has no finite circuit (infinite sum, integral, Γ, special function) and the identity supplies one, e.g. Bell GF = `exp(eˣ − 1)` | numeric |
| The smallest valid gadget depends on the domain: the 3-gate log and 9-gate real addition win most entries; complex-safe gadgets only where needed | measured |
| One hardware `eml` gate (shared shift-add datapath, no multiplier): 1,753 two-input gates + 91 flip-flops at 32 bits, ≤ 0.5 ulp, ~95 cycles | simulated + yosys synthesis |
| `1/(Γ(z)Γ(1−z)) = sin(πz)/π` is a finite EML circuit (Γ cancels by reflection) | **Lean** (`invRefl_spec`) |
| Γ is the limit of iterating **one** finite EML tree `P ↦ P((n+1)/n)^s/(1 + s/(n+1))` (a tree with a back-edge = a register loop) | **Lean** (`gamma_recurrent`) |
| A whole transformer block (LN, attention, GELU-tanh MLP, residuals; seq 2, d 2, d_ff 4, 44 inputs) is **one circuit of 1,967 `eml` gates**, equal to float64 to 3e-16; GELU-tanh is Lean-proved | numeric + **Lean** (`gelu_spec`) |
| Default zero-safe real transformer block costs 10,613 EML gates, about 5.4× the guarded version, with sampled error 3.3e-16; zero and near-constant inputs are covered by regression checks | numeric block; **Lean** bound primitives and all-real GELU, not a whole-block proof |
| Reversible real fixed-point EML oracle: errors certified against Arb balls. W10/F5/G8: ≤ 0.110 ulp on **all** 307,111 inputs. W24/F16/G8: 130,270 Toffolis, 11,979 qubits with workspace reuse (37,914 without), worst 2.74 ulp over 65,548 inputs (the old 36-sample check said 0.859) | exhaustive at 10 bits; sampled at 16/24; basis-state simulation, no quantum speedup claim |
| Complex `eml` gate (unified shift-add, principal Log incl. the negative axis): 4,266 gates + 206 flip-flops at 32 bits, ≤ 1.9 ulp | simulated + yosys |
| Exhaustive minima for 74 one-variable entries (≤ 9 internals); gadget circuits are minimal in all but 2 (`exp(eˣ − 1)` = 3 gates) | exhaustive (complex probes) |

### Circuits, derivatives and Lie groups (2026-11-23)
| finding | grade |
|---|---|
| Ramanujan's 1/π series: 30 terms are 626,498 written nodes but **3,335 shared gates**, and certify 239 digits of the partial sum | Arb ball enclosure; convergence to π is Ramanujan/Borwein, not formalised |
| `d eml(a, b) = exp(a) da − db/b` is branch-independent, so forward/reverse derivatives work on every circuit; the 10,613-gate transformer block's gradient passes the transposition identity to 4e-24 | Arb |
| su(2)…su(6) generators and all structure constants (375 nonzero for su(6)) recovered from group circuits by dual numbers, to 1e-54 | Arb |
| SO(3) from SU(2) by the adjoint map, generators `−2` times the standard basis, `[L_i, L_j] = c ε_ijk L_k` | Arb |
| Whole SU(n) elements as single circuits; four reductions take SU(6) from 85,132 to 50,662 gates (59.5%) | Arb vs matrix exponential, measured |

### Symmetries of the operator (2026-11-23)
| finding | grade |
|---|---|
| Periodicity, real translation `eml(a, b e^{−t}) = eml(a, b) + t`, conjugation (exact `−2πi` on the cut), the swap `Log a − exp b = −eml(b, a)`, the two substitution maps | **Lean** (`Symmetry.lean`, 17 theorems) |
| Every EML law holds in both branch conventions (conjugate input, lower-branch `Log`) | **Lean** (`law_conj_iff`) |
| x ↔ y and conjugation fix all 116 `{1,x,y}` rules; mirroring pairs 28; `i ↦ −i` breaks 23/1,169 `{1,x,i}` rules, the lower branch restores all | measured |
| No non-constant rotation-invariant tree with ≤ 6 internal nodes; `x² + y²` has 39 | exhaustive (≤ 6) + construction |

### Operators: the non-commutative layer (2026-11-24)
| finding | grade |
|---|---|
| No EML tree takes the value j or k (values are complex; only ±i square to −1); quaternion-valued EML stays in span(1, i, j) when started there | argument + exploratory checks |
| Matrix-valued EML is EML on the eigenvalues for one matrix (inverses, `exp(iH)`, `√U` work); no tree equals the product of two non-commuting matrices (`F(Aᵀ, Bᵀ) = F(A, B)ᵀ` for all 471 trees tested, false for `AB`) | exploratory (471 trees at 30 digits) + argument |
| A tree's derivative is `d eml(a, b) = exp(a)·a′ − b′/b` wherever its `log` arguments avoid the cut; `[X, d/dx] = −1`, `[X, P] = i` on every such tree; the Weyl relation; `(z + d/dz) e^{−z²/2} = 0` | **Lean** (`Operators.lean`) |
| With apply (substitution) and d/dx on EML states: `[X, P] = i`, Weyl, oscillator `Hψ_n = (n + ½)ψ_n` for n ≤ 7, `ψ_n = H_n e^{−x²/2}` | Arb (≤ 1e-51) |
| Qubit gates as substitutions: `XZ = −ZX`, `HZH = X`, Bell state; CHSH = 2√2 (Tsirelson) with non-commuting observables, 2 with commuting ones | Arb |
| Compiling commutes with apply (same circuit either way) | tested |

### Apply on sums, RH, Γ, integrals (2026-11-24)
| finding | grade |
|---|---|
| One step map + log₂ n apply nodes describes Ramanujan's π_30 in 572 (was 3,335 / 135,333), Lagarias `L_64` in 480 (was 93,970), Γ at 1,024 steps in 80, Simpson (N = 128) in 473 (flat 22,235); values unchanged | Arb, measured |
| The divisibility indicator `⌊n/d⌋ − ⌊(n−1)/d⌋` (1 if d divides n, else 0) with the Lean floor tree makes σ(n) a single loop: the executed RH circuit drops from quadratic to linear in n (5.5× at n = 64) | Arb (matches `rh.lagarias_value` for n ≤ 64); a Lean program of the same shape (certified total gadgets) is proved exact, `Programs.lean` |

### Apply programs in Lean; RH as a program (2026-11-24)
| finding | grade |
|---|---|
| Programs (step substitution, init, readout) have a semantics: the flat tree evaluates to the iterated step (`Program.eval_flat`), and composing by squaring builds the same tree (`binPow_eq`) | Lean-proved |
| A fixed-size program (harmonic step + divisor-sum step with the floor indicator, one readout) computes `L_n = H_n + exp(H_n) log H_n − σ(n)` exactly and is defined, for every n ≥ 1 (`lagarias_program`) | Lean-proved |
| "every program value `L_n` is ≥ 0" ⇔ `LagariasCriterion` (`rh_program_iff`); with Lagarias (2002) both are RH | Lean-proved (Lagarias's theorem itself not formalized) |

### Where "for all" lives (2026-11-24)
| finding | grade |
|---|---|
| A tree has no quantifier; the identity judgement `T₁ = T₂` is the universal quantifier | definition |
| `∀ n ∈ ℤᵏ, P(n) ≠ 0` ⇔ `∀ x ∈ ℝᵏ, exp(log G(x)) = G(x)`, `G = P² + Σ sin²(π xᵢ)`: a Π₁ sentence is one identity (`pi1_iff_identity`) | Lean-proved |
| With Davis–Matiyasevich–Robinson (1976), RH is one EML identity in finitely many real variables (polynomial not written out) | literature + Lean bridge |
| False Π₁ identities (`n² ≠ 4`, `n² ≠ 9`) pass 1,000/1,000 random probes and fail only at the integer roots; probing cannot establish ∀ | Arb, measured |

### Exp 9: corpus, rankers, a decoder (2026-11-24)
| finding | grade |
|---|---|
| Every tree over `{1,x}` to 8 internals (862,118) with branch-exact values; 560,220 classes; only 264 trees of size ≤ 6 equal a smaller one | measured (probe classes) |
| Inverse search on unseen functions of size 7–8 (larger than all training): a compositional tree encoder over structure only needs a median of **34** candidates (68% within 100, 90% within 1,000) vs 175,718 for cost order; whole-tree ID embeddings 431,502 | measured, held-out |
| A 659k-parameter GRU decoder trained on trees of size ≤ 6 writes a minimal-size tree in the target's signature class for 92% of unseen size-7 functions within 10,000 verified candidates (cost order: 0%); two rounds of generate → verify → retrain (after round 0) on pool targets lift unseen size-8 functions from 15% to 74% | measured, held-out (test classes never trained on) |

### Cross-reference with the literature (Fungrim)
- 152/152 evaluable elementary Fungrim entries hold at 30/80 digits, edge points included — **no table error found**.
- Fungrim identities in EML are large: median 447 nodes (DAG 113); a Machin-type π formula is 1.69M (DAG 442k).
- All 11 RH-equivalent statements in Fungrim need constructs no finite EML tree has (ζ, its zeros, π(x)+li, σ(n)+γ, Keiper–Li λ, de Bruijn–Newman Λ, Landau g).
- **No identity new modulo 2πi has been found.** What may be new is domains, counts, curves and bounds, subject to an itemized literature check: identities of exponential polynomials over ℂ follow from the exponential-ring axioms plus the true constant relations (van den Dries 1984; Henson–Rubel 1984), conditional rule inference exists (CHOMPY, FMCAD 2026; colored e-graphs), and operator diversity is studied in Odrzywołek arXiv:2609.11210. See README [Related work](README.md#related-work).

## B. Soundness findings (bugs in our own method, found and fixed)
1. Float `Log` picks the sign of `iπ` from rounding at exact negative reals → Gate 0 branch-exact evaluator (`eml/exact_eval.py`).
2. Absolute dedup grids and hash folds merged different constants (`−ln 2` vs a 9-node impostor 4e-9 away; `e − e^e` vs `e^e − e`).
3. Random counterexample search missed thin unwinding bands → cut-crossing boundary search; found 4 false rules and demoted 21 strata.
4. **Near-zero impostors**: `exp(exp u) = 0` (true to 1e-38) passed every filter → a 50-digit match must shrink at 100 digits.
5. Gadget compilation is undefined where an intermediate is exactly 0 or `e^e` (22 of 115 family laws).
6. **Deep impostors inside iteration**: `fix exp(exp(e − e^{e^{e^x}}) − x)` agrees with Ω to ~146 digits (the inner term is e^{−337}); it passed the 50-digit check. Fixed-point matches are now re-solved at 300 digits (`rational.confirm`), which rejected 8 such trees for Ω alone. Deeper towers can hide smaller gaps, so only the Lean theorems are proof.
7. **Flagged probes**: four `{1,x,i}` rules differed by `2πi` or ~2.3 at probes the float evaluator had flagged, and `judge` skipped flagged probes. Found by the symmetry study; flagged probes are now re-checked branch-exactly (filter `flagged`), and both n = 6 runs were redone.

## C. What was invented (tools and methods)
| invention | where |
|---|---|
| Branch-exact evaluator (exact `Im = kπ` tracking, cut-ambiguity flag) | `eml/exact_eval.py` |
| Laws pipeline: enumerate → mine (5 filters) → Ruler-style e-graph selection → Lean cascade | `eml/{lawlib,laws,ruler,certify_laws}.py` |
| Unwinding guards: mod-2πi rules rewrite anywhere their integer defect vanishes | `eml/ruler.py` |
| Exp-lifted Lean theorems (`law_k_exp`): global, nearly always automatic | `eml/certify_laws.py` |
| Cut-crossing counterexample search | `eml/boundary.py` |
| Two-precision zero test (noise shrinks, a real difference does not) | `eml/laws.py::_mp_compare` |
| Schemas: three-variable laws by anti-unification of rules | `eml/schemas.py` |
| Macro leaves (`i`) whose Gödel number is that of the certified expansion | `eml/macros.py` |
| DAG sizes and token-cost macro learning | `eml/vocab.py` |
| Static (never executed) Fungrim parser, numeric audit, EML translation, novelty screen | `eml/crossref.py` |
| Family layer: index generators, analysis inside the trees | `eml/family.py` |
| Family-laws engine with Lean induction proofs | `eml/family_laws.py` |
| Roots-of-unity divisor encoding; RH as an EML family in Python and Lean | `eml/rh.py`, `lean/EML/RH.lean` |
| Hash-consed circuits in flat arrays, Arb ball evaluation, structural cut-safety | `eml/circuit.py` |
| Forward/reverse differentiation and `d/dx` as a tree | `eml/dual.py` |
| Lie groups as circuits, algebras by dual numbers; SU(n) compiled with sign, diagonal, positive-multiply and Gauss reductions | `eml/lie.py`, `eml/lie_compile.py` |
| Operator symmetries and tree maps on the rule book | `eml/symmetry.py`, `lean/EML/Symmetry.lean` |
| Bit-sliced reversible simulation (one integer per qubit) with certified ulp intervals | `quantum/eml_reversible.py`, `experiments/quantum_eml_gate.py` |
| Expression layer with apply, d/dx and total-arithmetic compilation; Weyl algebra, oscillator, qubits as substitutions | `eml/operators.py`, `lean/EML/Operators.lean` |
| Programs: one step map iterated, description vs executed size | `eml/apply.py` |
| Program semantics, compose-by-squaring, certified Lagarias program | `lean/EML/Programs.lean` |
| Π₁ sentences as identities (∀ over ℤ via sin(πx); ≠ 0 via exp∘log) | `lean/EML/ForAll.lean`, `experiments/forall_identity.py` |
| Every tree with values; four-token strings; corpus and splits | `eml/corpus.py`, `experiments/exp9_corpus.py` |
| Three rankers on one candidate set; a GRU decoder with constrained best-first search | `eml/rankers.py`, `eml/decoder.py` |

Lean modules: `Compact`, `Laws`, `LawSchemas`, `LawsI`, `LawsISchemas`, `FamilyLaws`, `RH`, `Symmetry`, and others (all in `lake build`).

---

## D. Gap analysis: from here to predicting new mathematics

A system that *predicts* new mathematics needs five working stages. For each:
what exists, what is missing, and how to measure that the gap is closed.

### 1. Language — can it state the mathematics?
- **Have:** `eml` and `1`; macro leaves (`i`); certified gadget operators; families with Σ/Π over an index; Lean `Tree` semantics.
- **Missing:** operators beyond finite trees as first-class tokens — `fix` (Lambert W, Ω), `iter` with a variable count, `lim`, derivative `d/dx` as a Lean operator on trees (the derivative *rule* is now proved, `Operators.lean`; Python: `eml/dual.py`, `eml/operators.py`), sums with a variable bound as *functions* (digamma), integer variables inside laws (only one index `n`, no `n, m`), quantifiers over x. Zero-safe real arithmetic now exists in the transformer compiler; dictionary and family compilation still need to adopt it where appropriate.
- **Closed when:** every Fungrim elementary entry and the RH/Robin/Lagarias families compile without exceptional points; `fix` and `d/dx` exist with exact evaluators and Lean semantics.

### 2. Generation — can it propose candidates beyond enumeration?
- **Have:** exhaustive enumeration (n ≤ 6 trees, ≤ 4-operation families); schemas; macro vocabulary; Exp 9 design (`CLAUDE.md`, three-ranker comparison) and the four-token language-model plan (README, Experiment 9); a verifier fast enough for generate-and-check loops (`eml/circuit.py`, Arb).
- **Now (2026-11-24):** a compositional tree encoder ranks unseen size-7/8 solutions at a median of 34 candidates (cost order: 175,718); a constrained four-token decoder solves 92% of unseen size-7 and (after two self-improvement rounds) 74% of unseen size-8 functions within 10,000 candidates (`experiments/exp9_decoder.py`).
- **Missing (before):** **no learned proposer yet**. Enumeration stops at n = 7 for laws (Python e-graph; `{1,x,i}` schema selection took 2.4 h) and at 4 operations for families. No conjecture generator for families with free x, for inequalities, or for exact domains.
- **Closed when:** a proposer trained on n ≤ 6 predicts held-out n = 7 identities (precision/recall measurable, since n = 7 can be enumerated) better than the heuristic at equal compute (the spec's adoption rule), then produces Lean-verified laws at n ≥ 9 where enumeration is impossible.

### 3. Verification — can it certify what it proposes?
- **Have:** probes + 50/100-digit + random + cut-crossing searches; Lean cascade: mod-2πi forms ~100%, guarded statements 35/116 (`{1,x,y}`) and 412/1,173 (`{1,x,i}`), family laws 112/115.
- **Missing:** a general exact domain solver to give Lean the right guards. `eml/sectors.py` now solves one recurring log-lift schema, with a Lean sufficient-sector theorem. Still open: the general `K(z)` and `arg` lemma pack; the `eq_of_exp_eq` step from the exp-lifted to the guarded statement; a zero-safe replacement for the compact roots-of-unity sum (the current circuit fails at n=3; the program form is proved in `Programs.rh_program_iff`); Lean terms with sharing (`let`) for million-node trees.
- **Closed when:** guarded Lean share > 90%; every family compiles with proved gadget correctness; a replacement roots-of-unity circuit proved correct on every intended input.

### 4. Novelty — can it tell new from known?
- **Have:** normal-form screen (exp/Log mod 2πi), Fungrim audit, literature rule (spec 13).
- **Missing:** the screen lacks distributivity and `exp 0 = 1`; no DLMF/Mathlib/OEIS/ISC cross-reference; no check of family laws against summation databases (Gosper/WZ-decidable sums are not new). Today ~99% of small EML laws are cancellation: **the small-tree space is mostly mined out modulo 2πi**.
- **Closed when:** every reported result is tagged known/new against Fungrim + Mathlib + OEIS + a closed-form sum database, and "new" survives a manual literature check.

### 5. Targets — where new mathematics is actually likely
Ranked by expected payoff per effort:
1. **Exact domains and sector laws** (the real content of 99% of rules): a symbolic domain solver turns 1,000+ probe-graded rules into exact, provable statements — new, small, certain.
2. **Single-operator search** (which other binary operators are complete, and which is cheapest for x+1, −x, i, π): a direct extension of the enumerator; the paper's question, with costs.
3. **Family laws at larger budgets and with free x** (geometric and log sums, products): measured closed-form gap curve; separate provably non-elementary sums from merely large ones.
4. **Fixed-point constants**: push the Ω bound (MITM to 21–23) and enumerate fixed points of small trees as new constants, identified or not against constant tables.
5. **Wilkie candidates → a non-derivability theorem**: build a model satisfying the smaller rules but not the candidate.
6. **RH-type families**: proving the bridge makes RH a statement Lean can manipulate; proof of RH is not a realistic target, refutation by evaluation is impossible in practice (verified far beyond reach).

### 6. Infrastructure
- Compiled e-graph (egglog) for N = 7–8 and for `{1,x,i}` selection.
- DAG-native everything: Gödel numbers for macro trees are doubly exponential (mining sorts them by bytes); Lean proofs and family trees need sharing.
- A corpus for Exp 9: today 6.8k (`{1,x,y}`) + 6.7k (`{1,x,i}`) identities, 590 family laws, 152 Fungrim entries — small; N = 7 adds ~80k candidates.

**Bottom line.** The system can now *state* deep conjectures (RH) and *certify* small
laws, and it has shown that small EML identities are almost all one law in
different domains. Predicting genuinely new mathematics needs, in order:
exact domains (cheap, certain), a learned proposer validated on held-out n = 7,
new operators (`fix`, `d/dx`), and novelty checks against the literature.
