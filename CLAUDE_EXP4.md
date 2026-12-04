# CLAUDE.md — EML Depth-5/6 Push (Memoized Enumeration)

**Project:** Gödel-Indexed Tokenization for Mathematical Language Models
**Owner:** Ricky (Sachmeet Singh Bhatia), Kartar AI Labs Pvt Ltd
**Phase:** 1 of 6 — Foundation Architecture
**Experiment:** 4 — Push enumeration past the depth-4 wall, grow the registry

(Experiments 1–3 specs archived as `CLAUDE_EXP{1,2,3}.md`.)

---

## What this experiment is

Break past the depth-4 ceiling. Extend enumeration to depth 5 and then depth 6, writing new discoveries into the existing Gödel registry from Experiment 3. Make the enumerator fast enough for depth 6 on a laptop in minutes via **subtree signature + canonical-bytes memoization** — each unique subtree is canonicalized, signatured, and dedup-hashed exactly once.

This is the first experiment where the registry **grows** across runs. Depth-4 tokens keep their IDs; depth-5/6 classes add tokens on top.

**Headline question:** Does depth 6 rediscover any of `-x`, `1/x`, `x²`, `sqrt(x)`, `exp(-x)`, `ln(ln(x))`, and what does depth-6 runtime project about depth 7+?

## What this experiment is NOT

- Beyond depth 6 (Exp 5).
- Guided / beam / MCTS search.
- LLM / tokenizer usage.
- Parallel / GPU acceleration.
- DAG-aware embeddings.
- Symbolic simplification / inverse-symbolic lookup.
- Romanticizing unmatched depth-6 classes.

Surfaced ideas go to `FUTURE.md`.

## Reference

Odrzywołek (2026), arXiv:2603.21852v2. Its "K" column is Kolmogorov/RPN length, **not** tree depth — Gate 2 calibrates real tree depths independently.

---

## Mandatory pre-work — two gates before any enumeration

### Gate 1 — Gödel integer probe

`experiments/exp4_godel_probe.py` encodes worst-case depth-5 and depth-6 shapes (balanced and right-skewed, with max leaf id in the enumeration set) and compares against 2⁶³−1. Commit the script and its output regardless of result.

Decision rule:
- Worst-case canonical shapes fit in signed int64 → keep `token_id INTEGER`.
- Overflow → run `experiments/exp4_schema_migration.py` to convert `token_id` to TEXT before any new minting.

Even if "monster" shapes overflow, add a runtime assertion `token_id < 2⁶³` in `Registry.mint`. If it fires during depth-5/6, abort and migrate.

### Gate 2 — Reference depth calibration

For every new reference function, hand-construct an EML tree from known identities, numerically verify at the Exp 2 probe points, count real tree depth, and record it as a comment in `reference.py`. If construction isn't obvious, mark `depth_estimate=None` — not a rediscovery target.

Record format:

```python
# neg_x: -x
#   Constructed: <tree literal or "none found">
#   Verified depth: N   (or None if not constructed)
#   Numerically verified at PROBES: YES / NO
```

---

## Components (after gates clear)

### 1. Memoized enumerator (`eml/enumerate_memo.py`)

Bottom-up, one depth level at a time. Invariant: every depth-d candidate is `EML(canon_a, canon_b)` where `canon_a`, `canon_b` are canonicals of classes at depth ≤ d-1. Signatures compose directly: `new_sig[i] = exp(sa[i]) − ln(sb[i])`. No tree-walk re-evaluation.

Returns `(list[EquivalenceClass], stats_dict)`.

Required stats:
- `canonical_bytes_cache_hits`, `canonical_bytes_cache_misses`
- `signature_cache_hits`, `signature_cache_misses`
- `unique_subtrees_per_depth: dict[int, int]`
- `total_runtime_seconds`, `peak_memory_mb`

### 2. Extended reference library (`eml/reference.py`)

New entries: `neg_x`, `inv_x`, `x_plus_1`, `x_minus_1`, `x_squared`, `sqrt_x`, `ln_ln_x`, `exp_neg_x`. Stretch: `sinh_x`, `cosh_x`. Signatures always computed from direct Python calls at probe points — never from a guessed tree.

### 3. Registry growth (`eml/registry.py`)

Mint new tokens with `source_experiment="exp4_depth5"` or `"exp4_depth6"`. Existing depth-4 tokens untouched (Gödel encoding is a pure function of structure).

### 4. Driver (`experiments/exp4_depth6_sweep.py --phase {5,6}`)

Phases run independently. Depth 5 commits before depth 6.

---

## Validation checks

1. **Memoization correctness** — memoized enumerator at depth 4 produces the same canonical-tree set (by `serialize` bytes) as Exp 2.
2. **Registry preservation** — the 11 named depth-≤3 tokens retain identical token_id, canonical_bytes, signature.
3. **Depth-5 rediscovery** — at least one of `x_minus_1`, `x_plus_1`, `neg_x`, `inv_x` newly named (investigate failure by Gate 2 → reference library → enumerator completeness, in that order).
4. **Depth-6 rediscovery** — at least one of `x_squared`, `sqrt_x`, `exp_neg_x` newly named, plus `ln_ln_x` expected.
5. **Unreachable-reference sanity** — `x*y`, `sin`, `cos` and any `depth_estimate>6` entries remain unfound.
6. **Speedup & hit rate** — memoized ≥10× faster than Exp 2 baseline at matched depth; cache hit rates ≥70%.
7. **Idempotency across reruns** — same token count, IDs, canonicals after re-running a phase.
8. **Integer-size invariant** — every minted `token_id < 2⁶³` (runtime check in mint).
9. **Class-count sanity** — depth-5 class count within [3 × 10⁴, 4 × 10⁵]. Out of range → investigate before depth 6.

## Known failure modes

- **Cache explosion at depth 6.** Target ≤ 4 GB peak. If exceeded, LRU-bound signature cache only (never canonical_bytes, which must be exact).
- **Numerical precision.** Exclusion rate > 5% → verify with mpmath at 30 digits on the verification pass.
- **Runtime at depth 6.** Target ≤ 60 min, hard stop at 2 h. If exceeded, profile serialize/dict; restrict by `max_internals`; escalate to Exp 5.

## Sequencing

```
1. Archive CLAUDE_EXP3.md → CLAUDE_EXP3.md. Install this spec as CLAUDE.md. Commit.
2. Gate 1: exp4_godel_probe.py + output log. Commit. Migrate if needed.
3. Gate 2: extended reference.py with calibrated depths. Commit.
4. enumerate_memo.py with full instrumentation.
5. test_experiment4.py, Check 1 first (memoization vs. Exp 2 baseline).
6. Phase 5. Checks 1,2,3,5,6,7,8,9. Commit if green.
7. Phase 6. Checks 2,4,5,7,8. Commit if green.
8. FUTURE.md updates: depth-7 runtime projection, Gate 2 miscalibrations, honest speedup verdict.
```

## Working agreement

Rules 1–7 carry over. Additions:

**8. Depth escalation is sequential.** Finish and commit depth 5 before starting depth 6.
**9. The gates are not optional.** Commit both before enumerator code runs.

## Definition of done

- Both gates committed.
- All five deliverables (+ conditional migration script) importable.
- All nine checks pass for their respective phases.
- Registry holds tokens at depths 0–6; depth-4 IDs unchanged.
- Phase 5 adds ≥3 named tokens; phase 6 adds ≥3 more.
- Text reports + JSON summaries produced.
- FUTURE.md updated with the three step-8 bullets.

## What counts as a win

Boring things: memoization hits targets, IDs are stable, ~6–10 new named tokens, a depth-to-runtime curve that tells us what Exp 5 will cost. That's it.
