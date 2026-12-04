# CLAUDE.md — EML Experiment 5: Guided Inverse Search

**Project:** Gödel-Indexed Tokenization for Mathematical Language Models
**Owner:** Ricky (Sachmeet Singh Bhatia), Kartar AI Labs Pvt Ltd
**Phase:** 1 of 6 — Foundation Architecture
**Experiment:** 5 — Reach beyond the brute-force wall with sound inverse search

(Experiments 1–4 specs archived as `CLAUDE_EXP{1,2,3,4}.md`.)

---

## What this experiment is

Brute-force enumeration (Exp 4) tops out at depth 6 on a laptop. The keystone
functions — `x+1`, `−x`, `1/x`, `x²`, `sqrt(x)`, `exp(−x)` — live deeper, but
they are **reachable, not impossible**: the single operator `eml(a,b) =
exp(a) − ln(b)` is expressively complete (the paper's thesis). The barrier is
depth, created by the obstruction that **`exp(a)` is never 0**, so no single
node yields a clean negation — every node carries a `+exp(a)` term that must be
cancelled by a matching term built elsewhere. `−x` and `x+1` are mutually
recursive at shallow depth; that is why Exp 4 found neither.

Exp 5 reaches them with a **sound inverse (meet-in-the-middle) search**:
algebraically invert the operator at each step, hash-look-up the required
complementary child in the existing depth-≤6 registry, and recurse on misses
as sub-goals, under **iterative deepening** so the depth reported is provably
minimal.

**Headline question:** What is the *true tree depth* of `x+1` (the keystone),
and does reaching it cascade into `−x`, `1/x`, `x²`, `sqrt(x)`, `exp(−x)`?
The paper's "K=17" for `−x` is RPN/Kolmogorov length, **not** tree depth — this
experiment measures the real tree depth independently.

## What this experiment is NOT

- Brute-force / exhaustive enumeration (that was Exp 4).
- Forward beam / MCTS search (inverse iterative-deepening only for v1).
- Non-principal-branch reasoning (`+2πik` per node) — explicitly deferred; the
  search is **sound but not complete** on the principal branch.
- LLM / tokenizer / transformer training (Phase 4).
- Symbolic simplification or inverse-symbolic constant lookup.
- Minting arbitrary intermediate functions ("the constant swamp") — only
  reference-meaningful, verified constructions are kept.

Surfaced ideas go to `FUTURE.md`.

## Reference

Odrzywołek (2026), arXiv:2603.21852v2. Its "K" column is Kolmogorov/RPN length,
**not** tree depth — Exp 5 reports real tree depths.

---

## Mandatory pre-work — two gates before any unknown-target search

### Gate 1 — Solver correctness on a known target

`experiments/exp5_gate1_known_target.py` runs the inverse solver against a
target whose minimal construction is already known: **`x_minus_1`** (Exp 4
rediscovered it at tree depth 4, `eml(ln(x), e)`). The solver must:
- find a construction, and
- report tree depth **4** (its known minimum), and
- produce a tree that re-evaluates to `x−1` within `1e-10` (mpmath @ 30 digits).

Commit the script and its output. If the solver cannot rediscover a *known*
construction, it is not trustworthy on `x+1` — fix the solver before Gate 2.

### Gate 2 — Gödel / int64 capacity for deeper trees

`experiments/exp5_gate2_godel_capacity.py` encodes representative construction
shapes at depths 7–12 (balanced and skewed, max leaf id) and compares against
2⁶³−1. Decision rule:
- All plausible construction shapes fit signed int64 → keep `token_id INTEGER`.
- Any overflow → **create and run** `experiments/exp5_schema_migration.py`
  (convert `token_id` to TEXT, preserving all existing rows) **before** minting
  any Exp 5 token. (No migration script exists yet — Exp 4 Gate 1 found int64
  sufficient and never built one; this gate is where it gets written, if needed.)

The runtime assertion `token_id < 2⁶³` in `Registry.mint` stays. If it fires
during Exp 5, abort and migrate. (This finally resolves the parked depth-≥7
Gödel-size item in `FUTURE.md`.)

---

## Components (after gates clear)

### 1. Inverse search core (`eml/inverse_search.py`)

- `invert_left(s_a, s_T) -> s_b | None`: `s_b = exp(exp(s_a) − s_T)` per probe.
- `invert_right(s_b, s_T) -> s_a | None`: `s_a = log(s_T + log(s_b))` per probe.
  Both return `None` on overflow / non-finite (same discipline as the enumerator).
- `Solver`:
  - **Atoms** (fixed-child set, ~150): the named tokens + all canonicals at
    depth ≤ 2.
  - **Oracle** (instant-termination set): the full registry signature index,
    loaded once into a dict `{rounded_signature: canonical_tree}`.
  - `solve_sig(target, budget, path)`: base case `target ∈ oracle`; memoized on
    `(rounded_sig, budget)`; cycle-guarded on the active `path`; iterates atoms
    in both child positions via the inverters; recurses at `budget−1`.
  - Iterative deepening over `D = 1 … MAX_D` (default `MAX_D = 10`); first `D`
    that succeeds is the minimal tree depth.
- **Construction extractor + verifier**: reassemble the `EML` tree from the memo
  on success; verify end-to-end with `eval_tree` and mpmath @ 30 digits; reject
  on mismatch.
- **Cost counters** (the Goal-B data): `solve_calls`, `inversions`,
  `oracle_hits`, `memo_hits`, `peak_path_depth`, `distinct_subgoals`,
  `total_runtime_seconds`, `peak_memory_mb`.

### 2. Registry growth + retroactive naming (`eml/registry.py`)

- Add `Registry.set_name(token_id, name)` (resolves the parked Exp 3 item).
- Mint verified finds with `source_experiment="exp5_inverse"`; reuse existing
  token_ids (Gödel is structure-pure); name retroactively if an oracle hit is an
  already-stored unnamed token whose signature matches a reference function.

### 3. Driver (`experiments/exp5_inverse_search.py`)

- Target list, run independently in order: `x_plus_1` (keystone), then `neg_x`,
  `inv_x`, `x_squared`, `sqrt_x`, `exp_neg_x`.
- Per target: found? / minimal depth / verified pretty-printed tree / cost
  counters. Text report + JSON summary.
- **Goal-B metric:** guided cost (`solve_calls` + `inversions`) to reach the
  target vs the brute-force class count required to reach the same depth
  (extrapolate the Exp 4 curve: depth 6 = 261,880 classes, ~3.5×/level). Report
  the ratio / orders-of-magnitude leverage; if depth ≥ 7, state plainly that
  brute force cannot complete on the laptop.
- **Discovery log** (`exp5_discovery_log.json`): every reference function the
  search proved constructible — target *or* incidental — with minimal depth and
  verified tree. Off-path captures are **reference-matches only**; arbitrary
  intermediates are counted in stats, never minted.

### 4. Reference-library note corrections (`eml/reference.py`)

Correct the Exp 4 notes that overstated the barrier (`"needs −x, same barrier"`,
`depth_estimate=None` framed as unreachable). New framing: *reachable but deep;
reduces to constructing `x+1`; true tree depth unknown until Exp 5 measures it
(paper K ≠ tree depth).* Do not invent depths — leave `depth_estimate=None`
until the solver returns one.

---

## Validation checks

1. **Inversion round-trip.** For random registry canonicals `T = eml(a,b)`,
   `invert_left(sig(a), sig(T))` equals `sig(b)` and `invert_right(sig(b),
   sig(T))` equals `sig(a)` to the 12-digit grid.
2. **Gate-1 known target.** Solver rediscovers `x_minus_1` at minimal depth 4,
   tree verified to `1e-10`.
3. **Soundness.** Every reported construction re-evaluates to its target within
   `1e-10` under mpmath @ 30 digits; no unverified tree is ever minted.
4. **Keystone.** `x+1` search returns either a verified minimal-depth tree, or an
   honest failure characterized by deepest budget reached + distinct-subgoal
   count + cycle structure (never a bare "not found").
5. **Cascade.** If `x+1` is found, `−x` and `1/x` are found, at depths consistent
   with building on `x+1`.
6. **Goal-B leverage.** Guided node-visits recorded and reported against the
   brute-force-to-same-depth extrapolation; leverage stated in orders of magnitude.
7. **Noise control.** Net new minted tokens this experiment == number of
   verified reference-function finds (plus their on-path intermediates); assert
   no arbitrary intermediate was minted.
8. **Integer-size invariant.** Every minted `token_id < 2⁶³`, or the TEXT
   migration was applied (Gate 2) and the guard is satisfied post-migration.
9. **Idempotency.** Re-running a target yields the same depth, same verified
   tree, same token_id.

## Known failure modes

- **Branch-cut incompleteness.** Inversion assumes the principal branch; a valid
  construction living only on a non-principal branch is missed. The search is
  sound, not complete — a failed `x+1` search is a *search* limitation, not a
  proof of unreachability. Mitigation: report it as such; optionally retry with
  an alternate probe set before declaring failure.
- **Memo / sub-goal explosion.** Distinct sub-goal signatures may blow memory.
  Target ≤ 4 GB; bound `MAX_D`, cap distinct memo entries (LRU on the
  `(sig,budget)` memo, never on the oracle), and cap a wall-clock budget.
- **Numerical false negatives.** A real oracle hit missed by last-digit rounding.
  Mitigation: mpmath verification on hits; if `x+1` fails suspiciously, widen the
  match to a small tolerance and re-verify.
- **Gödel overflow at depth ≥ 7.** Resolve via Gate 2 (TEXT migration) before
  minting.
- **Runtime.** Hard stop at `MAX_D = 10` and a wall-clock cap; escalate deeper
  targets or forward/MCTS search to a future experiment.

## Sequencing

```
1. Archive Exp 4 CLAUDE.md → CLAUDE_EXP4.md. Install this spec as CLAUDE.md. Commit.
2. Gate 1 (solver rediscovers x_minus_1) + Gate 2 (Gödel capacity). Commit. Write + run exp5_schema_migration.py only if Gate 2 overflows.
3. inverse_search.py with TDD: Check 1 (inversion round-trip) first, then Check 2 (Gate-1 target), then soundness.
4. Registry.set_name + exp5 minting path.
5. Driver + discovery log.
6. Run x+1. Commit if resolved (found or characterized). Then cascade: neg_x, inv_x, x_squared, sqrt_x, exp_neg_x.
7. FUTURE.md update + reference.py note corrections.
```

## Working agreement

Rules from Exp 1–4 carry over. Additions:

**8. The gates are not optional.** Commit both before any unknown-target search.
**9. Sound before deep.** The solver must rediscover a *known* construction
   (Gate 1) before any unknown target is trusted.
**10. No swamp.** Never mint an intermediate that is not a verified
   reference-function match (or an on-path intermediate of one).

## Definition of done

- Both gates committed (+ conditional TEXT migration).
- `eml/inverse_search.py`, `Registry.set_name`, driver, and discovery log
  importable / produced.
- All nine checks pass.
- `x+1` resolved: either a verified minimal-depth construction (and its tree
  depth recorded as the answer to the headline question) or a characterized
  failure with the branch-cut caveat stated.
- Goal-B leverage reported in orders of magnitude.
- Registry growth limited to verified reference finds; `reference.py` notes
  corrected; `FUTURE.md` updated.

## What counts as a win

An honest, measured answer to "how deep is `x+1` really," produced by a sound
inverse search that reaches a target brute force cannot — beating brute force by
orders of magnitude in node-visits — even if some cascade targets remain
branch-limited. Boring is good: the solver rediscovers `x_minus_1` first, then
tells us a real number for `x+1`, and the registry grows only by things that
actually mean something.
