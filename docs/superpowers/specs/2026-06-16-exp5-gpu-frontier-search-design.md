# Exp 5 — GPU Frontier Search (Stage 1) Design

**Project:** Gödel-Indexed Tokenization for Mathematical Language Models — Experiment 5
**Date:** 2026-06-16
**Status:** Approved design, pre-implementation

---

## Why

The CPU inverse solver (committed: `eml/inverse_search.py`) rediscovered the known
`x_minus_1` at depth 4 (Gate 1 ✓) but cannot reach the keystone `x+1`:

1. **Soundness gap.** `solve()` matched sub-goals on rounded 12-digit signature
   keys and returned the first match without end-to-end verification. On `x+1` it
   "found" a depth-5 tree `eml(eml(1,1), eml(1, eml(1, eml(eml(1,1),1))))` that
   evaluates to non-finite (`eml(1,0)=e−ln(0)=+∞`). Cross-check: that tree has 6
   internals, so Exp 4's Phase-6 sweep (`max_internals=6`) already enumerated and
   dropped it — Exp 4 proves `x+1 ∉ depth ≤6`, so any depth-5 "find" is spurious.
2. **Explosion.** Unguided iterative deepening grew ~24×/level: depth 5 hit
   **27 M memo entries / 6.4 GB / 43 min**. Depth ≥7 (where `x+1` lives) is
   infeasible on the laptop.

**Decision:** build a GPU level-synchronous frontier engine with the soundness
fix, run it on a RunPod A100, and **measure the depth/cost ceiling**. This is
**Stage 1**. Stage 2 (pruning/heuristics to actually reach `x+1`) is a separate
spec, written only if Stage 1 stalls.

## Scope

**In scope (Stage 1):**
- Sound, GPU-batched, level-synchronous frontier inverse search (complex128).
- In-loop end-to-end verification (the soundness fix).
- Ceiling instrumentation + rejection log.
- RunPod A100 deployment.
- Device-agnostic engine (torch `cuda` if available else `cpu`) so tests run on
  the laptop and the real run uses the A100.

**Out of scope (deferred to Stage 2 / future):**
- Heuristic / best-first / pruned search to beat the ~24×/level explosion.
- Multi-GPU / distributed frontier.
- fp32 fast-paths (precision rules them out — see below).

## Decisions locked during brainstorming

- **Objective:** both, staged — Stage 1 measures the hardware ceiling first;
  Stage 2 pruning only if Stage 1 stalls.
- **Execution model:** level-synchronous frontier (backward BFS over the depth
  budget), GPU-batched inversion — not recursive DFS (150-row batches waste a GPU).
- **Precision:** complex128 (fp64) throughout. float32 gives ~7 digits and
  shatters the 12-digit match through `exp(exp(a))`; fp64 forces a data-center
  GPU. **A100 80 GB only** (consumer cards cripple fp64).
- **Rejected candidates are logged, not discarded** — a candidate the inversion
  determines (rounded-key oracle hit) but verification rejects (non-finite /
  off-target) is recorded with its tree + reason; the scan continues.

## Components

- `eml/gpu_search.py` — frontier engine: torch complex128 inversion kernels,
  level-synchronous expansion, oracle/memo matching, in-loop verification,
  back-pointer tree reconstruction, cost/ceiling instrumentation. Device-agnostic.
- `experiments/exp5_gpu_search.py` — driver: load `registry.db` → atoms + oracle
  (tensors + host hash) → run target(s) → ceiling report + discovery log +
  rejection log + Goal-B metric.
- `runpod/Dockerfile`, `runpod/run.sh`, `runpod/README.md` — A100 Pod deployment.
- `tests/test_gpu_search.py` — CPU/GPU parity, Gate-1 rediscovery, soundness
  (x+1 false positive lands in the rejection log, not as a hit), idempotency.

**Reused unchanged:** `registry.db` (atoms + oracle source), inversion *semantics*
from `inverse_search.py`, `reference.py` targets, the mpmath end-to-end verifier.

## Engine design

**Sub-goal state.** A row holds: the 7-complex signature (inversion input), a
unique id, and a back-pointer `(parent_id, atom_index, direction L|R)` for tree
reassembly without storing trees for millions of nodes. A host dict
`{rounded_sig_key → id}` is the memo/dedup (one entry per distinct sub-goal).

**One budget level (BFS from budget D down to 0):**
1. Frontier tensor `F`: `[N, 7]` complex128 on device — the N distinct active
   sub-goal sigs at this budget.
2. Batched inversion: broadcast `F` against the `[A≈150, 7]` atom tensor in both
   directions → `[N·A·2, 7]` in one fused op:
   `invert_left = exp(exp(a) − T)`, `invert_right = log(T + log(b))`. Mask out
   non-finite rows.
3. Round to 12 digits on device → hash each row to int64 → move keys to host.
   Match against the **oracle hash** (261,880 keys) and the **running memo**:
   oracle hit → candidate (verify, step 5); memo miss → new sub-goal → enqueue at
   budget−1 with its back-pointer.
4. Atom-depth filter exactly as the CPU solver (`atom.depth ≤ budget−1`) so
   assembled tree depth ≤ budget — preserves the minimal-tree-depth guarantee.
5. **In-loop verification (soundness fix):** every oracle-hit candidate is
   reassembled via back-pointers and re-evaluated end-to-end in fp64 (mpmath for
   final accept). Non-finite or off-target → **rejected and logged**, scan
   continues. Verified → the find.

**Iterative deepening:** run the frontier loop for D = 1, 2, …; first D with a
*verified* hit is the minimal tree depth. Memo persists across D (sound, keyed on
`(sig, budget)`).

## Instrumentation, caps, rejection log

- **Counters:** per-level frontier size, inversions, oracle candidates, verified
  hits, rejections, memo size, peak GPU VRAM, peak host RAM, wall-clock.
- **Ceiling:** run until a verified find or a configurable guard trips
  (max host-RAM / max frontier rows / wall-clock); stop gracefully; report the
  deepest budget reached + the frontier-growth curve. That curve is the Stage-1
  deliverable.
- **Rejection log** (`exp5_gpu_rejections.json`): each oracle-key candidate that
  failed fp64 verification → `{target, budget, assembled_tree, reason:
  "non-finite" | "off-target err=…", probe_values}`. The depth-5 `x+1` phantom
  lands here instead of being falsely reported.

## RunPod A100 deployment

- One RunPod Pod, **A100 80 GB** + high host RAM (frontier sigs on GPU;
  memo/back-pointers/dedup in host RAM — the real capacity lever).
- `runpod/Dockerfile`: CUDA PyTorch base, copy repo + `registry.db`,
  `pip install -e .`.
- `runpod/run.sh`: invoke `exp5_gpu_search.py` with target / max-depth / caps;
  write JSON outputs to a mounted volume.
- `runpod/README.md`: launch Pod → attach volume → run → retrieve summary /
  ceiling / discovery / rejection JSON.

## Testing (device-agnostic)

The engine selects `device = "cuda" if torch.cuda.is_available() else "cpu"`,
complex128 either way — same code, laptop tests on CPU, real run on A100.
- **CPU/GPU inversion parity:** torch fp64 invert matches `cmath` invert on a
  random batch within tight tolerance.
- **Gate-1 on the engine:** frontier search rediscovers `x_minus_1` at depth 4,
  verified end-to-end.
- **Soundness:** for `x+1`, the engine returns **no verified find at depth 5**
  and the non-finite tree appears in the **rejection log**, not as a hit.
- **Idempotency:** same target → same depth, same verified tree.

## Honest expectation

The A100 frontier buys throughput and ~1–2 depth levels over the laptop's depth-5
wall; it does **not** defeat the ~24×/level explosion. The ceiling it reaches is
the result — it tells us whether `x+1` (depth ≥7) is within hardware reach or
whether Stage 2 pruning is required.

## Definition of done (Stage 1)

- `eml/gpu_search.py`, `experiments/exp5_gpu_search.py`, `runpod/*` produced.
- All `tests/test_gpu_search.py` checks pass on CPU (laptop).
- Gate-1 rediscovery reproduced on the engine.
- A documented A100 run producing: ceiling report (deepest budget + growth curve),
  discovery log, rejection log (incl. the `x+1` depth-5 phantom), Goal-B counters.
- A plain statement of whether `x+1` was reached or Stage 2 is needed.
