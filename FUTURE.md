# FUTURE.md — Out-of-scope items parked for later phases

Anything that does not belong to Experiment 1 (compositional tree substrate) lands here so the current scope stays clean.

## Parked

- **Memoization / DAG compression** of shared subtrees — Experiment 2.
- **Brute-force enumeration** of EML trees at depth ≤ 4 to reproduce the paper's exhaustive search — Experiment 2.
- **Dynamic Gödel-token minting** when a useful subtree is discovered — Phase 3.
- **Transformer over EML sequences** (training a mathematical LM) — Phase 4.
- **Symbolic regression on data** — Phase 5.
- **Trees of depth > 4**, including the deep identities listed in the paper's compiler output (e.g. -1 at depth 17, π at depth 193).
- **Batched embed_tree** with packed traversal for GPU efficiency.
- **JAX port** for vectorized enumeration.
- **Numerically robust principal-branch handling** at the cuts (currently we just trust `cmath`).
- **More identities from the paper's full table** (negation, multiplication, division, trig, π, i) — only the depth-≤3 ones live in `eml/identities.py` for v1.

## Surfaced during Experiment 2

- **Reaching depth ≥ 6.** `-x` (paper depth 17), `x+y` (27), `x*y` (41) cannot be rediscovered at depth ≤ 4. Need either a smarter enumerator (heuristic search / RL / beam) or a node-budget far above what brute force allows. This is the Phase 2 / 3 frontier.
- **Overflow handling.** ~7% of depth-≤4 trees overflow `cmath.exp` (right-leaning constant towers like `exp(exp(exp(e)))`). Currently we drop them. A sane alternative: switch to log-magnitude bookkeeping or `mpmath` for the few problem cases — but only if a missing rediscovery is traced to overflow.
- **Inverse symbolic calculator (RIES, OEIS lookup).** Auto-name unmatched clusters whose signatures look like familiar constants (π, ln 2, ζ(3), ...). Out of scope for Exp 2; useful in Exp 4+.
- **DAG / memoized enumeration.** At depth 4 we evaluate ~3 900 trees. At depth 5+ the count explodes and shared subtrees dominate. Memoizing by structural hash is the obvious next optimization.
- **mpmath precision.** Not needed at depth ≤ 4 — no signature collisions observed at 12 digits. Will likely be needed for depth ≥ 6 to keep Schanuel-style discrimination honest.
- **Symmetry-aware enumeration.** Many trees collapse to the same function via trivial rewrites; clustering catches them post-hoc but enumerating them is wasted work. Worth pruning at the source once depth grows.

## Surfaced during Experiment 3

- **Gödel integer size at depth ≥ 5.** At depth ≤ 4 the largest token_id observed is ~4.4 × 10⁷ — comfortably inside int32, far inside int64. Cantor pairing grows ~quadratically, so depth 5 should still fit int64 but depth 6+ probably won't. **Decision needed before Experiment 4 / 5:** either switch the `token_id` SQLite column to `TEXT` storing decimal digits of an arbitrary-precision int, or move to a hash-based content address (sha256 of `canonical_bytes`) as the primary ID and demote the Gödel integer to a metadata column. Hashing loses the structural-bijection property but trivially scales.
- **`-x`, `x+y`, `x*y` still missing.** They're already in `REFERENCE_FUNCTIONS` but their canonical EML trees live at depth 17/27/41 (per the paper), so they will not appear in any depth-≤6 sweep. Keep them in the reference library — they make the "unreachable" list a useful honest signal in every report.
- **Mint name-update policy.** `Registry.mint` is currently first-write-wins on `name`. If a later run extends the reference library, previously-unnamed tokens won't get retroactively named. Fix: add `Registry.set_name(token_id, name)` and have the driver call it for any unnamed-but-now-identifiable token. Out of scope for Exp 3.
- **Concurrent writers.** SQLite is single-writer. If we ever shard enumeration across processes (Exp 4+), need either a queue + single-writer pattern or move to a server-backed DB. Not urgent.
- **Schema migrations.** Currently a single `schema_version` row, no migration logic. Wire up a `_migrate(from_v, to_v)` dispatch when the schema first changes.

## Surfaced during Experiment 4

- **Depth-7 runtime projection — brute force is at its limit.** Per-layer enumerate times at `max_internals=6, max_const_depth=3`: depth-5 layer 332s, depth-6 layer 1170s → ~3.5× per level. A naive depth-7 layer projects to ~1.1h (total ~1.5h). **But that projection is a mirage:** `max_internals=6` cannot represent most depth-7 trees (they need ≥7 internals), and raising the bound to `max_internals=7` already balloons the depth-4 layer from 87k → 438k classes (~5×) and ~1 GB at depth 4 alone. A *genuine* depth-7 sweep therefore costs roughly 5× the time and memory at every level → multiple GB (past the 4 GB ceiling) and several hours. Depth 7 is the Experiment 5 frontier and demands guided/beam search, not a faster brute-force enumerator. Observed depth-6 was 261,876 classes / 552 MB / 25.5 min — comfortably on a laptop; depth 7 is not.
- **Gate 2 was right; the success criterion was not.** DoD asked for ≥3 newly named tokens per phase. Each phase delivered exactly 1 — `x_minus_1` (depth 4) at Phase 5, `ln_ln_x` (depth 6) at Phase 6 — both at exactly their Gate-2-constructed depths, so the reference-library depth calibration was accurate. The shortfall is entirely in the target list: `neg_x`, `inv_x`, `x_plus_1`, `x_squared`, `sqrt_x`, `exp_neg_x` all require a subtraction / negation / doubling primitive the single `eml` operator does not expose at depth ≤6. They cannot be rediscovered by enumeration alone at this depth; only `exp(a) − ln(b)` compositions that *happen* to cancel could surface them, and none do by depth 6. The "≥3 per phase" number was aspirational, not derived from Gate 2 — future specs should set rediscovery targets from the calibrated reference depths, not from hope.
- **Honest speedup verdict.** The memoized enumerator is ≥10× faster than Exp 2's tree-walk at matched depth 4 (test-enforced) and made depth 5/6 tractable at all (553 MB where the unbounded run hit 138 GB swap). But the cache hit rate plateaus at **66.7%, not the spec's 70%** — and 66.7% is the *structural ceiling*, not a shortfall: canonical-only enumeration produces exactly 1 miss + 2 child-reuse hits per new composite (2/3). The 70% target was written without accounting for this ceiling. The real scaling wall is **class-count growth, not per-op cost** — memoization solved per-op cost and source-pruning (rule 1 exact / rule 2 lossy) tamed memory, but neither changes the combinatorial explosion. Crossing it needs a search that grows only the subtrees on the path to a target (Exp 5), not exhaustive enumeration.

## Surfaced during Experiment 7 (spine search, exhaustive bounds)

- **Dedup keys were lossy across the codebase.** Two distinct failures, both fixed for Exp 7 code by `eml/keys.py` (relative mantissa grid + splitmix64): (1) an absolute grid merges genuinely different values. Real constants crowd onto a line, so near-coincidences are common: −ln 2 was folded into the 9-internal impostor −0.6931471762…, and exp-tower functions differing by ~1e-12 at every probe were merged. (2) FNV-style `(h ^ v) * prime` folding collides structurally (`e − e^e` and `e^e − e` got one key). **Still open:** `eml/mitm.py::_hash` (Exp 6) uses the same FNV fold on an absolute 1e-6 grid, and the Exp 4 registry rounds signatures to 12 absolute digits. Neither can accept a false identity (everything is re-verified), but both can silently miss constructions and overstate "not found" or lower bounds. Port both to `eml.keys.value_keys`; re-derive any registry-based minimality claim.
- **Lower bounds stop at N + 2.** `exp7_exhaustive_bounds.py` is exhaustive through 12 internals for single-variable targets (N = 10 library, ~22.5M classes, ~15 GB). Going further needs either N = 11 (~140M classes, beyond RAM without sharding) or a third covering step, which hits the `exp(exp(·))` branch problem: inverting `exp(exp(eml(A, B))) = Z` needs a per-probe branch choice that cannot be hashed. −x sits in [13, 16] because of this.
- **Constants i, −i, π, √2 need ≥ 20 internals; 1/3 ∈ [20, 22], iπ ∈ [20, 23]** (exhaustive through 17, MITM + leaf step through 19, zero truncated windows). No tree for i or π was found at any size the MITM reaches (≤ 36). An 18-internal constant library is ~70M values (~1.1 GB), a 19-internal one ~220M; sharded enumeration or a constant-only spine search would push these bounds.
- **sinh / cosh / tanh are compositions (45 / 53 / 54), not search results.** No spine-search hit at cost ≤ 6. These are Lean-certified upper bounds only.
- **x³ = 12 has one truncated lookup window** (a window above 5M rows in the N = 10 run), so an 11-internal x³ is not fully excluded. Every other bound in `exp7_bounds_summary.json` has `window_overflows == 0`.
- **The spine search missed x³ = 12** (it found 16); the exhaustive search found it. Its cheapest spine reaches a registry entry (`e − 2·log x`, 5 internals) only at spine cost 7, beyond the sweep's `--cmax 6`. Deeper spines cost ~9× states per level; the exhaustive library is the better tool below 13 internals.
- **Real-line grade is numerical.** `real_line_ok` checks 8 real points, including negative ones. The Lean real-domain theorems (`add_xy_real`, `x_plus_one_real`) cover what was proved; other real-line finds (e.g. −x in 8) are only Lean-proved where a strip theorem already exists.
- **Paper comparison.** Odrzywołek's K for −x (17) equals our real-line −x (8 internals); our real-line x+y is K = 19 (paper 27), global x·y K = 17 (paper 41). Check whether the paper's table assumes real arguments before quoting these as improvements.
- **Float branch sign at exact cuts — fixed for the Exp 7 pipeline (Exp 8 Gate 0).** `eml/exact_eval.py`; constlib, funclib, `strict_verify`, `domain` and both Exp 7 scripts are branch-exact, and the rerun changed no bound (`experiments/exp8_gate0_summary.json`). **Still plain float Log:** `eml/mitm.py` (Exp 6), `eml/spine.py` (Exp 7 spine search), `eml/numeric.py` and the Exp 4–5 registry/inverse search. These can now only miss constructions (verification is exact), but their "not found" results inherit the old hazard.
- **The integer family `n = 5n − 1` is not minimal from `n = 8`:** `8 = 2·4` and `9 = 3·3` take 36 internals with the 8-internal product (60-digit check, not Lean-certified).


## Surfaced during Experiment 8 (laws of EML)

- **Exp 9, next (2026-11-24; README `#exp9-results`).** (1) The decoder
  at scale on a GPU (RunPod): a transformer with a key/value cache per search
  node (a GRU is used on CPU because best-first search extends prefixes one
  token at a time); (2) targets beyond the enumerable sizes: the open gaps
  `−x ∈ [13, 16]`, `i ∈ [20, 33]`, `π ∈ [20, 48]`, with every hit verified in
  Arb and Lean; (3) the compositional encoder as a value function inside
  best-first search (it ranks complete trees; extend it to partial trees with
  holes); (4) `{1, x, y}` and the simplification task (Exp 8 identities), and
  the `@` token; (5) the corpus over `{1, x, i}`.
- **For all, next (2026-11-24; README `#forall`).** (1) Write out the
  Davis–Matiyasevich–Robinson polynomial for RH (or for a smaller Π₁ target,
  e.g. Goldbach up to a register-machine encoding) as one EML identity and
  count its gates; (2) Lean: the tree-level statement (an EML circuit for
  `G`, certified with the `fract` / `sinZ` gadgets) rather than the value-level
  `pi1_iff_identity`.
- **Law mining speed (2026-11-24).** At n = 7 the `flagged` filter dominates
  judging: most probes of deep trees overflow in float, and each flagged probe
  is re-evaluated in mpmath at 50 and 100 digits (up to ~60 per identity).
  Safe speed-ups that keep the filter's strength: memoize `_mp_value` per
  (tree, point, digits), since class representatives recur across thousands of
  candidate pairs, and memoize shared subtrees inside `exact_eval`.
- **Apply programs, next (2026-11-24; README `#apply`).** (1) Done: Lean
  semantics and the RH program form (`Programs.lean`, `rh_program_iff`); still
  open: bind the Python `eml/apply.py` Lagarias step to the Lean step trees by
  `rfl` (they use different gadgets today); (2) binary
  integers in `ladder.gamma_seq` / `rh` (unary `5k − 1` integers dominate
  their flat sizes); (3) faster Γ: Stirling or Lanczos as a step map instead
  of the O(1/m) Euler product; (4) Gauss–Legendre quadrature; (5) the
  four-token corpus with `@` (programs instead of flat circuits).

- **Operators, next (2026-11-24; README `#operators`).** (1) Complex
  amplitudes: qubit maps with phases need the compact gadgets or zero-safe
  complex arithmetic; (2) precision growth of total multiplication (32,768
  bits for the n = 7 oscillator at x = 2.3): a multiplication that does not
  exponentiate large factors (e.g. sign/magnitude split with `log |a|`);
  (3) Lean: the oscillator ladder `a† ψ_n = ψ_{n+1}` on trees, and a
  `Tree.subst` statement of the Weyl relation (`weyl` is stated for functions);
  (4) the apply token `@` in the four-token corpus (`E 1 x y @`).
- **derivative_tree through gadgets.** Nested symbolic derivatives through
  compact gadgets meet pieces that are constant on regions, which have zero
  derivative there; `eml.operators` sidesteps this by differentiating
  operations. A gadget-aware `derivative_tree` (recognise gadget patterns and
  use their semantic rule) would fix the tree-level path.

- **A language model on four tokens (2026-11-24; README, Experiment 9).**
  The alphabet `E 1 x y` in prefix order, with constrained decoding by the
  open-slot counter, so every output is a valid tree. Open, in order:
  (1) a corpus exporter: every Exp 8 class, identity and rule, the dictionary
  circuits and the gadgets as prefix strings with stratum tags, size 7 held
  out; (2) a tokenizer study (raw prefix vs circuits with back-references vs
  `vocab.py` macros: length and held-out loss); (3) one small decoder on
  simplification, value → tree, and next rewrite; (4) the CLAUDE.md
  comparison with the cost heuristic at equal compute; (5) generate → Arb →
  exact → Lean loop on the open gaps (`−x`, `i`, `π`, the smallest
  SO(2)-invariant tree, between 7 and 39 nodes).
- **Flagged probes (2026-11-24).** `laws.judge` now re-checks every
  float-flagged probe in mpmath (filter `flagged`). Open: `laws.profile_against`
  also drops flagged points (`ev = ~(bad | amb)`), and `boundary.search` skips
  crossings next to a flagged point; both should re-check them the same way.
- **Zero-safe real trig gadgets.** The 40 cut sites left in compiled SU(6)
  (and the `cos`/`sin` rows of the ladder) come from `ladder.cos_z`/`sin_z`
  evaluated at real arguments. Real-argument versions built from total real
  arithmetic would remove them and lift the `|θ| < π/2` domain of the
  positive-multiply reduction.
- **Lie groups, next (2026-11-23).** Coordinates of the first kind
  (`exp` of a general algebra element) need eigenvalues or a limit, so there
  is no single finite circuit; a certified scaling-and-squaring family would
  be the analogue of the Γ limit. Also: Sp(n), SO(n) directly (not via
  SU(2)), and a Lean statement for one compiled SU(2) element.
- **Symmetries (2026-11-23; `experiments/exp8_symmetry_notes.md`).** Three
  size-≤6 identities are probe-true but not derivable from the n ≤ 6 basis
  at 10× budget: basis gaps or Wilkie-type candidates. The translation law
  for complex `t` needs its unwinding correction proved. The minimal
  non-constant SO(2)-invariant tree lies in [7, 39].
- **Reversible oracle, next.** Certified errors exist now
  (`quantum_eml_gate_summary.json`); open: a proof of the error bound for all
  inputs at 16 and 24 bits (exhaustive is 2^32 / 2^48 pairs), and a Lean or
  SAT check of one small configuration's reversibility.

- **Ramanujan's series as circuits; `eml/circuit.py` (2026-11-23).**
  `experiments/ramanujan_pi.py`: partial sums π_1..π_30 of the 1914 series,
  structural and via the dictionary compiler, evaluated in Arb balls
  (`python-flint`, optional extra `ball`): every ball encloses the exact
  rational partial sum, π_30 certifies 239 digits from 3,335 structural gates
  (the compiler needs 135,333: folded literals share nothing), every cut site
  sits inside `exp(L z)`. `eml/circuit.py`: hash-consed DAG in flat arrays,
  one-pass mpmath or Arb evaluation, structural cut-safety check.
  `experiments/circuit_benchmark.py`: Arb 10–17× faster than mpmath on the
  same circuit and ~100× faster than `exact_eval`, which overflows on these
  trees from K = 2. Open: (1) `dictionary._const_int` folds at the ambient
  mpmath precision, so raising `MAX_INT` past 2^53 folds wrong integers (fix:
  exact int/`Fraction` folding); (2) `_int` always builds the unary `5k − 1`
  circuit, infeasible for large `k`; (3) `Circuit.from_tree` is now the
  bottleneck (1.1 s at 135k nodes vs 0.5 s Arb): build gadgets directly on
  circuit ids instead of importing Python trees; (4) move `vocab.py`, the laws
  engine and `exact_eval`'s phase tracking onto `Circuit` + Arb; (5) Lean
  binding of π_K to its rational partial sum via the `Compact` gadget specs.

- **Three-thread continuation (2026-11-19).** Done: zero-safe real transformer
  primitives with Python-bound Lean contracts and an all-real GELU theorem;
  the 10,613-gate block is numerically checked, including a 44-input zero case.
  The reversible real EML oracle now has tested arithmetic, domain validation,
  workspace cleanup and a reproducible guard-bit/resource comparison. The
  log-lift sector schema has analytic intervals and a bound Lean proof for the
  corrected sine sector. Next: port the total primitives into dictionary/family
  compilation, test fixed-point execution of whole circuits, reuse reversible
  workspace, and extend sector extraction beyond this schema. The new code does
  not establish a quantum speedup, a whole-block proof, or a learned proposer.

- **Next after unwinding guards + schemas (n ≤ 6 over `{1,x,y}`: basis 824 → 123 → 73 with schemas).**
  - *Guarded statement from the exp-lifted one.* 74/74 `law_k_exp` are proved, but only 35/123 guarded statements. `exp L = exp R` gives `L = R + 2πik`; when both sides have the shape `eml(a, b)` with `exp a` real, both imaginary parts lie in `[−π, π)`, so `k = 0`. A Lean lemma `eq_of_exp_eq_of_im_window` plus "`exp a` is real on the real line" (the `log_im`/`exp_ofReal_im` pack below) would turn most real-line conjectures into proofs.
  - *Schemas with more than three variables.* Lean's `Env` is `Fin 3 → ℂ` and the leaf alphabet has only `x, y, z`. Anti-unifications that need four variables are dropped (`schemas.MAX_VARS`). Widening `Env` (and adding leaf ids) may compress the basis further.
  - *Schemas of schemas.* Anti-unify the schema basis again; generalise to the e-graph's derived identities, not just the basis.
  - *N = 7.* Selection is now 77 s at n = 6, all in Python; candidate count grows about 11×. The mining step (boundary search, 5 min at n = 6) parallelises; selection likely fits in hours, not days. Try it before writing a compiled e-graph.
  - *Wilkie candidates (29 at n = 6).* All saturated, i.e. the term-size cap n + 1 (not the e-node or work budget) is what blocks them. Re-run with slack 2–3; anything that survives is a target for a semantic non-derivability argument (a model satisfying the smaller rules but not the candidate).
- **Surfaced by the `{1,x,i}` run, the vocabulary and the Fungrim cross-reference (2026-11-13).**
  - *Exact domains are sectors, not strata.* `eml(i, eml(eml(i, x), 1)) = eml(1, eml(eml(1, x), 1))` holds for `x ≠ 0` and `sin 1 − π ≤ Arg x < π`; the earlier strict lower bound missed the endpoint and incorrectly retained the negative axis. This schema now has a sector solver and Lean sufficient-sector proof (`eml/sectors.py`, `EML.Sectors`). General sector extraction from unwinding normal forms remains open.
  - *Trigonometry needs n ≥ 8 or a better token.* With `i` as a leaf, `sin`/`cos` still need `i·x` (about 8 more nodes). Candidate leaves: `−iπ` (11 nodes) or a learned macro `i·a`. Learned macros as leaves generally (`e − a = eml(1, eml(a, 1))`, `exp a − b`) would let the laws engine reach deeper identities at the same n.
  - *Wilkie candidates over `{1,x,i}`: 398*, against 29 for `{1,x,y}`; most should fall to schemas plus the sector domains. Re-run the Wilkie check against the schema basis.
  - *Normaliser gaps.* The novelty screen does not pull common factors out of `Log` (`Log(A·B − A·C)`) or apply `exp(0) = 1`; the 10 "non-trivial" rules are all of that kind. Add both before calling anything new.
  - *RH and friends need a new language.* All 11 Fungrim RH-equivalents need ζ, prime counting, σ(n), λ_n or Λ. A Σ/limit operator (or `n` as a quantified integer leaf with σ) would make Robin/Lagarias instances expressible; the universal statement still needs a proof, not enumeration.
  - *Gödel numbers of macro trees* are the numbers of their expansions (exact identity) but are astronomically large (doubly exponential in depth). Mining sorts macro trees by bytes; a compact macro-aware encoding is needed before tokens of macro trees are used anywhere in bulk.
  - *Translated Fungrim identities are huge* (median 447 nodes, DAG 113; a Machin-type π formula 1.69M, DAG 442k). Proving them needs DAG-shared Lean terms (`let`), not literal trees.
- **Families and RH (2026-11-13).**
  - *The bridge `LagariasCriterion ↔ RH_EML`.* Needs the gadget specs (`addGlobalTree`, `mulTree`, `divTree`, `lnTree`, `sqrtTree`, `plusOneTree`, `natTree`, `negPiITree`) applied along `harmonicT`, `divisorT`, `sigmaShiftT` by induction, plus that no intermediate hits a gadget's excluded point (0, or log = e). Some of those side conditions (e.g. H_n + e^{H_n} log H_n ≠ e^e) are transcendence-type facts; choose gadgets without them (e.g. a real-only addition) before attempting the proof.
  - *Gadgets fail at exact 0.* 22 of 115 family laws cannot be compiled through the global addition/division gadgets because an intermediate is exactly 0 (k − 1 at k = 1). A zero-safe addition (for real arguments, `addRealTree`) or shifting the body would fix the compilation.
  - *Family-law search at larger budgets* (Σ k², Σ k·2^k, Π (1 − 1/k²) need 5–7 operations), and with a free variable x (geometric sums Σ e^{kx}). Unproved: Π k/(1+k) and Σ log(k/(1+k)) (cascade lacks `Real.log_div` with a reciprocal), Σ k·log 4 (needs `log 4 = 2 log 2`).
  - *Closed-form gap curve.* 95.7% of k-dependent sums have no closed form within 4 operations; measure the curve against the budget and separate the provably non-elementary (Σ 1/k: digamma) from the merely large.
  - *Operator ladder (2026-11-19, `lean/EML/Ladder*.lean`).* Done: + to Fourier, Lean-certified (see README). Next: (a) a lifted, zero-safe multiplication (`x·y` via `exp` of products of never-zero values, as rung 1 does for ±), then re-derive the upper rungs without isolated exclusions; (b) `n!` for integer `n` as a single tree through floor-based arithmetic terms (Mazzanti 2002; Prunescu & Sauras-Altuzarra give explicit factorial terms), Lean-certified for small `n`; (c) `e^e ∉ ℕ` (15 < e^e < 16) to shrink the factorial constant from `natTree n!` to a product; (d) DFT for N = 3, 4 (needs more than three variables in `Env`); (e) more certified Fourier pairs (`1/(1+x²) ↔ π e^{−2π|ξ|}` needs \|x\| total); (f) minimal sizes per operator (spine/MITM search against these upper bounds); (g) `d/dx` as a tree-to-tree map (closed in EML: `d eml(a,b) = e^a a' − b'/b`).
  - *Limits by selection, and the transformer (2026-11-19).* Γ is now a Lean-proved recurrent circuit (one step tree iterated, `gamma_recurrent`) and the complex `eml` gate exists in hardware. Next: (a) **Γ token + functional equations** (shift, reflection, duplication, Γ(½) = √π) as Lean-proved rewrite rules in `eml/ruler.py`, with Γ tokens costed high, so the e-graph extracts Γ-free forms (the reflection case is `invRefl_spec`); same for the ζ functional equation and θ modular transforms (243 Fungrim entries); (b) **selection among recurrences**: for each limit entry, the smallest step circuit that reaches a target precision in the fewest iterations (Euler 1/n vs Stirling/Lanczos), giving a gates × iterations vs digits curve; (c) **transformer math as EML circuits**: softmax (exp, sum, div), layer norm (mean, variance, √), attention (sums of products), GELU (erf is not elementary: the tanh form is, or erf as a recurrent circuit), compiled with `eml/dictionary.py` and run on the hardware gate; (d) a bit-serial / floating-point gate and a lower bound on gate area.
  - *Fixed-point operator.* Ω, γ, ζ(3), G have no EML tree with ≤ 19 internals (exhaustive + MITM, no overflow). Push the bound (N = 21 MITM). **Done in part (2026-11-15, `exp8_rational_trees`):** `fix` reaches Ω at 9, ln 2 at 6, 1/2 at 9 (Lean-proved fixed points). Next: (a) prove convergence in Lean (contraction on an interval, Banach), not only the fixed-point equation; (b) search `F = log(e^x − G)` directly over G (the root-finder shape) — **done for library 8 (2026-11-17)**: φ and √2 at 19, Lean-proved; π none ≤ 21. The library-10 run (fix ≤ 25) was stopped by memory pressure (library 10 + values at 3 points + pair matching needs ~15–20 GB free); rerun `experiments/exp8_root_fix.py --lib 10 --max-fix 25` on an idle machine. For π, try a DAG-size count (the copied Log(−1) subtree is what costs) or a shape with `z² = −Log(−1)²`; (c) rational trees with two back-edges (systems), and `fix` inside larger trees (a `fix` macro token for Exp 9); (d) the number class `fix`-EML vs Chow's EL numbers: Ω is not EL under Schanuel, so `fix` strictly extends the reachable constants if Schanuel holds; (e) the cut-ambiguous (82 at size 7) and failed (199) refinements.
- **Near-zero impostors (fixed).** Absolute tolerance near 0 let `exp(exp(u)) = 0` (1e-38 on the negative reals) pass at 50 digits; a 50-digit match is now confirmed at 100 digits (noise shrinks, a real difference does not). Signatures still merge values below 1e-10 into key 0, so such pairs still become candidates; they are rejected later.
- **Instance checks use evaluable probes only (changed).** A rule instance must agree at ≥ max(3, half) of the context probes where both sides evaluate, matching the identity filters; classes merge their evaluable probe values. Before, an exp tower overflowing at one probe blocked every rewrite of it, inflating the basis.
- **One-variable rules do not generalise. (Addressed: two-variable rules + schemas; Gate 1 basis 239 → 17 with schemas.)** At n ≤ 6 over `{1, x}` the basis has 239 rules. Most are one identity placed in different contexts: `eml(A, t) = eml(B, t)` whenever `exp A = exp B`, which needs the two-variable law `eml(a, b) = eml(L(exp a), b)`. Run the pipeline over `{1, x, y}` before reading anything into the basis curve or the 113 "Wilkie candidates". Expect e-graph blow-up from `eml(?a, ?b)` patterns; the term-size cap (n + 1) is what keeps saturation finite now.
- **Lean automation stops at `arg`.** 121/239 rules proved by the cascade. The 118 conjectures are mostly real-line rules where `Log` of a negative real (`Im = π`) unwinds the same way on both sides. Needed: lemmas `Complex.log_im` of a real `= 0 or π` from the sign, `Complex.exp_ofReal_im`, and the unwinding number `K(z)` as a Lean definition with `log (exp z) = z − 2πi K(z)`. Then most real-line and off-cut rules should close automatically.
- **Strata are probe sets, not regions.** Real-line strata lose many exp-tower trees to overflow (`pos_real` uses |x| ≤ 2.4); an unevaluable stratum is reported as unchecked, never as holding. Half-plane identities only appear if the `right_half` probes catch them; no rule at n ≤ 6 is half-plane-only.
- **Derivability is probe-checked rewriting.** A rule instance fires only if it is numerically true at every context probe, which blocks the excluded points of "global" rules (e.g. `exp(L 0) ≠ 0`). It is evidence of derivability, not a proof; Lean is still the arbiter.
- **The Oct 2026 fake 1/x was not saved.** Gate 1 uses a stand-in near-miss built the same way (`1/x − 1.04e-12`). Keep impostor trees in the repo from now on.
- **Define full-range C99 bilinear arithmetic.** In `eml-fast-bilinear/c99/fast_bilinear_kernels.h`, Cl(3,0) and its reference compute products and sums in `int64_t`. Signed overflow at int32-scale inputs is undefined behaviour in C. The current harness only exercises inputs within ±6000. Use defined arithmetic and check full-range vectors against an exact integer reference.
