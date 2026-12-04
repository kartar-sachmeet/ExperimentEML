# Exp 5 GPU Frontier Search (Stage 1) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A sound, GPU-batched, level-synchronous frontier inverse search (complex128, device-agnostic) that measures the depth/cost ceiling on a RunPod A100, fixing the soundness gap that let the CPU solver report a non-finite `x+1` "find."

**Architecture:** Backward BFS over the depth budget. At each budget level, all distinct active sub-goal signatures form a `[N,7]` complex128 tensor; we batch-invert against ~150 atoms in both child directions in one fused torch op; round→hash→match against the registry oracle (host hash) and a running memo; oracle hits are reassembled via back-pointers and verified end-to-end in fp64 before acceptance (rejections are logged, not discarded); misses enqueue at budget−1. Iterative deepening returns the minimal tree depth.

**Tech Stack:** Python ≥3.11, PyTorch ≥2.0 (complex128, CUDA on A100 / CPU on laptop), numpy, mpmath (final verification), SQLite registry, pytest. RunPod A100 80 GB for the real run.

## Global Constraints

- **Precision:** complex128 (fp64) throughout. Never float32 — it breaks the 12-digit match through `exp(exp(a))`.
- **Device-agnostic:** `device = "cuda" if torch.cuda.is_available() else "cpu"`; identical code path both ways. All tests run on CPU (laptop).
- **Memory discipline:** the laptop OOM'd at depth 5 (27 M memo / 6.4 GB). Local tests MUST stay bounded — only `x_minus_1` (depth 4) and tiny synthetic batches; NEVER run the full `x+1` frontier locally. Every run honors configurable guards: `max_frontier_rows`, `max_host_ram_mb`, `wall_clock_s`.
- **Soundness:** no construction is ever accepted without end-to-end fp64 verification; rejected candidates go to the rejection log and the scan continues.
- **Matching grid:** round to `eml.signature.ROUND_DIGITS` (12) digits, identical to the registry's stored signatures, so keys are comparable.
- **Reuse:** atoms + oracle come from the committed `registry.db`; inversion *semantics* match `eml/inverse_search.py`.

---

## File Structure

- `eml/gpu_search.py` (create) — the frontier engine. One responsibility: given a target signature + atoms + oracle, run the level-synchronous frontier search and return a verified construction (or a characterized ceiling). Sub-units: tensor inversion kernels, key hashing, frontier step, back-pointer reassembly, in-loop verification, instrumentation.
- `experiments/exp5_gpu_search.py` (create) — driver: load registry → build atom tensor + oracle hash → run target(s) → write summary / ceiling / discovery / rejection JSON.
- `runpod/Dockerfile`, `runpod/run.sh`, `runpod/README.md` (create) — A100 deployment.
- `tests/test_gpu_search.py` (create) — parity, Gate-1, soundness, idempotency. CPU-only.

---

## Task 1: Tensor inversion kernels + key hashing (CPU/GPU parity)

**Files:**
- Create: `eml/gpu_search.py`
- Test: `tests/test_gpu_search.py`

**Interfaces:**
- Consumes: `eml.inverse_search.invert_left/invert_right` (scalar reference), `eml.signature.PROBES/ROUND_DIGITS`.
- Produces:
  - `DEVICE: str`
  - `to_tensor(raw_sigs: list[tuple[complex,...]]) -> Tensor` — `[M,7]` complex128 on `DEVICE`.
  - `invert_left_batch(atoms: Tensor, targets: Tensor) -> Tensor` — atoms `[A,7]`, targets `[N,7]` → `[N,A,7]`, `exp(exp(a)-T)`.
  - `invert_right_batch(atoms: Tensor, targets: Tensor) -> Tensor` — `log(T+log(b))`, shape `[N,A,7]`.
  - `finite_mask(batch: Tensor) -> Tensor` — bool `[...]`, True where all 7 components finite.
  - `hash_keys(batch: Tensor) -> list` — round real+imag to 12 digits, return one hashable key per row (flattened over leading dims), matching `eml.inverse_search.round_key` exactly.

- [ ] **Step 1: Write the failing parity test**

```python
# tests/test_gpu_search.py
import cmath
import torch
from eml.inverse_search import invert_left, invert_right, round_key
from eml.gpu_search import (
    to_tensor, invert_left_batch, invert_right_batch, finite_mask, hash_keys,
)

A = [(complex(0.4, 0.9),)*7, (complex(1.1, -0.2),)*7]          # 2 atoms
T = [(complex(0.7, 0.3),)*7, (complex(-0.5, 1.2),)*7, (complex(2.0,0.1),)*7]  # 3 targets

def test_invert_left_batch_matches_scalar():
    at, tt = to_tensor(A), to_tensor(T)
    got = invert_left_batch(at, tt)            # [3,2,7]
    for i, t in enumerate(T):
        for j, a in enumerate(A):
            ref = invert_left(a, t)             # scalar reference (may be None)
            row = got[i, j]
            if ref is None:
                assert not bool(finite_mask(row)), (i, j)
            else:
                for k in range(7):
                    assert abs(complex(row[k]) - ref[k]) < 1e-9, (i, j, k)

def test_hash_keys_match_round_key():
    tt = to_tensor(T)                          # [3,7]
    keys = hash_keys(tt)
    for i, t in enumerate(T):
        assert keys[i] == round_key(t)
```

- [ ] **Step 2: Run to verify it fails**

Run: `python3 -m pytest tests/test_gpu_search.py -k "batch or hash" -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'eml.gpu_search'`

- [ ] **Step 3: Implement `eml/gpu_search.py` (this task's portion)**

```python
"""GPU level-synchronous frontier inverse search (Stage 1).

Device-agnostic: complex128 on CUDA if available, else CPU. Inversion
semantics mirror eml.inverse_search (principal branch):
    invert_left:  b = exp(exp(a) - T)
    invert_right: a = log(T + log(b))
"""
from __future__ import annotations

import torch

from eml.signature import ROUND_DIGITS

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
CDTYPE = torch.complex128


def to_tensor(raw_sigs) -> torch.Tensor:
    return torch.tensor(list(raw_sigs), dtype=CDTYPE, device=DEVICE)


def invert_left_batch(atoms: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
    # atoms [A,7], targets [N,7] -> [N,A,7]: exp(exp(a) - T)
    a = atoms.unsqueeze(0)        # [1,A,7]
    t = targets.unsqueeze(1)      # [N,1,7]
    return torch.exp(torch.exp(a) - t)


def invert_right_batch(atoms: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
    # atoms (as right child b) [A,7], targets [N,7] -> [N,A,7]: log(T + log(b))
    b = atoms.unsqueeze(0)        # [1,A,7]
    t = targets.unsqueeze(1)      # [N,1,7]
    return torch.log(t + torch.log(b))


def finite_mask(batch: torch.Tensor) -> torch.Tensor:
    # True where every one of the 7 components is finite. Reduces last dim.
    finite = torch.isfinite(batch.real) & torch.isfinite(batch.imag)
    return finite.all(dim=-1)


def hash_keys(batch: torch.Tensor):
    # Flatten leading dims; return one round_key-compatible tuple per row.
    flat = batch.reshape(-1, batch.shape[-1])
    re = torch.round(flat.real, decimals=ROUND_DIGITS).tolist()
    im = torch.round(flat.imag, decimals=ROUND_DIGITS).tolist()
    return [tuple((re[r][k], im[r][k]) for k in range(len(re[r])))
            for r in range(len(re))]
```

- [ ] **Step 4: Run to verify it passes**

Run: `python3 -m pytest tests/test_gpu_search.py -k "batch or hash" -v`
Expected: PASS (2 passed). Note: `round_key` rounds Python floats; `torch.round(..., decimals=12)` then `.tolist()` yields Python floats rounded identically. If a key mismatch appears, normalize via `round(x, ROUND_DIGITS)` on the `.tolist()` values to remove fp-repr noise — adjust `hash_keys` accordingly and re-run.

- [ ] **Step 5: Commit**

```bash
git add eml/gpu_search.py tests/test_gpu_search.py
git commit -m "Exp5 GPU: complex128 batched inversion kernels + key hashing

Co-Authored-By: Claude Opus 4.8 <noreply@anthropic.com>"
```

---

## Task 2: Atom/oracle loaders + back-pointer tree reassembly

**Files:**
- Modify: `eml/gpu_search.py`
- Test: `tests/test_gpu_search.py`

**Interfaces:**
- Consumes: `eml.registry.Registry`, `eml.inverse_search.build_atoms/build_oracle/raw_sig_of_tree/round_key`, `eml.tree.EML/Leaf/Node/depth`.
- Produces:
  - `Atoms` dataclass: `tensor: Tensor [A,7]`, `trees: list[Node]`, `depths: list[int]`.
  - `load_atoms(reg) -> Atoms` — reuses `build_atoms`, builds the tensor in atom order.
  - `load_oracle(reg) -> dict[key, Node]` — reuses `build_oracle` (rounded-sig → tree).
  - `BackRef` dataclass: `parent: int | None`, `atom_index: int | None`, `direction: str | None` (`"L"`/`"R"`), `tree: Node | None` (set only for the root target placeholder and for oracle-resolved leaves).
  - `reassemble(node_id: int, backrefs: list[BackRef], atoms: Atoms, resolved: dict[int, Node]) -> Node` — walk a solved chain into an `EML` tree. `direction="L"` means the atom is the LEFT child and the recursively-solved partner is the right; `"R"` means atom is the RIGHT child.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_gpu_search.py (append)
from eml.registry import Registry
from eml.tree import EML, Leaf, pretty
from eml.gpu_search import load_atoms, load_oracle, BackRef, reassemble

DB = "registry.db"

def test_load_atoms_and_oracle():
    with Registry(DB) as reg:
        atoms = load_atoms(reg)
        oracle = load_oracle(reg)
    assert atoms.tensor.shape == (len(atoms.trees), 7)
    assert len(atoms.trees) == len(atoms.depths)
    assert len(oracle) > 200000

def test_reassemble_left_child_chain():
    # Manually build: target solved as EML(atom0, resolved-partner=Leaf(0)).
    atoms_trees = [Leaf(1)]                  # atom 0 = x
    class A:  # minimal stand-in matching Atoms.trees access
        trees = atoms_trees
    backrefs = [BackRef(parent=None, atom_index=0, direction="L", tree=None)]
    resolved = {1: Leaf(0)}                  # partner sub-goal id 1 -> constant 1
    # node 0 is the target: atom0 as LEFT child, node 1 as RIGHT child
    backrefs.append(BackRef(parent=0, atom_index=None, direction=None, tree=None))
    tree = reassemble(0, backrefs, A, resolved)
    assert pretty(tree) == "eml(x, 1)"
```

- [ ] **Step 2: Run to verify it fails**

Run: `python3 -m pytest tests/test_gpu_search.py -k "load_atoms or reassemble" -v`
Expected: FAIL — `ImportError: cannot import name 'load_atoms'`

- [ ] **Step 3: Implement (append to `eml/gpu_search.py`)**

```python
from dataclasses import dataclass

from eml.inverse_search import (
    build_atoms, build_oracle, raw_sig_of_tree, round_key,
)
from eml.tree import EML, Leaf, Node


@dataclass
class Atoms:
    tensor: "torch.Tensor"
    trees: list
    depths: list


def load_atoms(reg) -> Atoms:
    raw_atoms = build_atoms(reg)                       # list[_Atom(raw, tree, depth)]
    tensor = to_tensor([a.raw for a in raw_atoms])
    return Atoms(tensor=tensor,
                 trees=[a.tree for a in raw_atoms],
                 depths=[a.depth for a in raw_atoms])


def load_oracle(reg) -> dict:
    return build_oracle(reg)                           # {rounded_sig: tree}


@dataclass
class BackRef:
    parent: "int | None"
    atom_index: "int | None"
    direction: "str | None"     # "L": atom is left child; "R": atom is right child
    tree: "Node | None"


def reassemble(node_id: int, backrefs: list, atoms, resolved: dict) -> Node:
    """A solved node = EML of (its atom) and (its partner = its child node).
    The partner node id is node_id+is implicit via the chain: each solved node
    stores the atom + direction; the partner is the next solved node in
    `resolved`. We thread the partner explicitly through `resolved`."""
    br = backrefs[node_id]
    if br.tree is not None:
        return br.tree
    atom_tree = atoms.trees[br.atom_index]
    partner = resolved[node_id]
    if br.direction == "L":
        return EML(atom_tree, partner)
    return EML(partner, atom_tree)
```

- [ ] **Step 4: Run to verify it passes**

Run: `python3 -m pytest tests/test_gpu_search.py -k "load_atoms or reassemble" -v`
Expected: PASS (2 passed).

- [ ] **Step 5: Commit**

```bash
git add eml/gpu_search.py tests/test_gpu_search.py
git commit -m "Exp5 GPU: atom/oracle tensor loaders + back-pointer reassembly

Co-Authored-By: Claude Opus 4.8 <noreply@anthropic.com>"
```

---

## Task 3: Frontier engine with in-loop verification + instrumentation

**Files:**
- Modify: `eml/gpu_search.py`
- Test: `tests/test_gpu_search.py`

**Interfaces:**
- Consumes: everything from Tasks 1–2, `eml.inverse_search.verify_construction`, `eml.tree.depth as tree_depth`.
- Produces:
  - `Guards` dataclass: `max_frontier_rows: int = 5_000_000`, `max_host_ram_mb: int = 12_000`, `wall_clock_s: float = 1800`.
  - `FrontierResult` dataclass: `found: bool`, `depth: int | None`, `tree: Node | None`, `verified: bool | None`, `stats: dict`, `rejections: list[dict]`, `ceiling: dict | None`.
  - `frontier_search(target_raw, atoms, oracle, max_depth, guards=Guards()) -> FrontierResult` — iterative deepening; per budget level it batch-inverts the frontier against atoms (depth-filtered), matches keys against oracle (verify-in-loop) and memo (dedup→next level), records counters and rejections, and trips the ceiling guard gracefully.

  The engine builds `EML` candidate trees for oracle hits via `reassemble`, calls `verify_construction` (fp64/mpmath); on failure appends `{"target_budget": d, "tree": pretty(t), "reason": ...}` to `rejections` and continues. `stats` includes per-level `frontier_sizes`, `inversions`, `oracle_candidates`, `verified`, `rejected`, `memo_size`, `peak_host_ram_mb`, `wall_clock_s`.

- [ ] **Step 1: Write the failing Gate-1 + soundness tests**

```python
# tests/test_gpu_search.py (append)
from eml.inverse_search import raw_sig_of_callable
from eml.gpu_search import frontier_search, load_atoms, load_oracle, Guards
from eml.tree import depth as tree_depth

def _atoms_oracle():
    with Registry(DB) as reg:
        return load_atoms(reg), load_oracle(reg)

def test_gate1_gpu_finds_x_minus_1_depth_4():
    atoms, oracle = _atoms_oracle()
    target = raw_sig_of_callable(lambda e: e["x"] - 1)
    r = frontier_search(target, atoms, oracle, max_depth=4)
    assert r.found and r.verified
    assert r.depth == 4
    assert tree_depth(r.tree) == 4

def test_gpu_rejects_non_finite_xplus1_at_depth_5():
    # Bound hard so the laptop never explodes: depth<=5 only, tight guards.
    atoms, oracle = _atoms_oracle()
    target = raw_sig_of_callable(lambda e: e["x"] + 1)
    g = Guards(max_frontier_rows=200_000, max_host_ram_mb=4000, wall_clock_s=120)
    r = frontier_search(target, atoms, oracle, max_depth=5, guards=g)
    # x+1 is provably not constructible at depth<=6 (Exp 4); must NOT verify-find it.
    assert not (r.found and r.verified and r.depth is not None and r.depth <= 5)
    # If any non-finite candidate was determined, it is logged, not accepted.
    for rej in r.rejections:
        assert rej["reason"].startswith("non-finite") or rej["reason"].startswith("off-target")
```

- [ ] **Step 2: Run to verify it fails**

Run: `python3 -m pytest tests/test_gpu_search.py -k "gate1_gpu or rejects_non_finite" -v`
Expected: FAIL — `ImportError: cannot import name 'frontier_search'`

- [ ] **Step 3: Implement (append to `eml/gpu_search.py`)**

```python
import resource
import sys
import time

from eml.inverse_search import verify_construction
from eml.tree import depth as tree_depth
from eml.tree import pretty


@dataclass
class Guards:
    max_frontier_rows: int = 5_000_000
    max_host_ram_mb: int = 12_000
    wall_clock_s: float = 1800.0


@dataclass
class FrontierResult:
    found: bool
    depth: "int | None"
    tree: "Node | None"
    verified: "bool | None"
    stats: dict
    rejections: list
    ceiling: "dict | None"


def _host_ram_mb() -> float:
    ru = resource.getrusage(resource.RUSAGE_SELF)
    return ru.ru_maxrss / (1024 * 1024) if sys.platform == "darwin" else ru.ru_maxrss / 1024


def _solve_budget(target_raw, atoms, oracle, budget, guards, t0, stats, rejections):
    """One iterative-deepening pass: can target be built with tree-depth<=budget?
    Returns (Node, verified_bool) on a verified find, else (None, None).
    Backward BFS over budgets b=budget..1; each level batch-inverts the frontier."""
    import torch

    # frontier: list of (raw_sig_tuple, node_id); memo: key -> node_id
    root_key = round_key(target_raw)
    frontier = [(target_raw, 0)]
    backrefs = [BackRef(parent=None, atom_index=None, direction=None, tree=None)]
    resolved: dict = {}
    memo = {root_key: 0}
    next_node_id = 1

    for b in range(budget, 0, -1):
        if not frontier:
            break
        # Base-case check: any frontier node already an oracle tree of depth<=b?
        survivors = []
        for raw, nid in frontier:
            ot = oracle.get(round_key(raw))
            if ot is not None and tree_depth(ot) <= b:
                stats["oracle_candidates"] += 1
                # Resolve this node directly to the oracle tree.
                backrefs[nid] = BackRef(None, None, None, ot)
                cand = _assemble_root(nid, backrefs, atoms, resolved)
                ok, err = verify_construction(cand, target_raw)
                if ok:
                    stats["verified"] += 1
                    return cand, True
                stats["rejected"] += 1
                reason = "non-finite" if isinstance(err, str) else f"off-target err={err:.2e}"
                rejections.append({"target_budget": b, "tree": pretty(cand), "reason": reason})
            else:
                survivors.append((raw, nid))
        frontier = survivors
        if not frontier:
            break

        # Guards.
        stats["frontier_sizes"].append(len(frontier))
        stats["peak_host_ram_mb"] = max(stats["peak_host_ram_mb"], _host_ram_mb())
        if (len(frontier) > guards.max_frontier_rows
                or _host_ram_mb() > guards.max_host_ram_mb
                or time.monotonic() - t0 > guards.wall_clock_s):
            stats["ceiling_tripped"] = True
            return None, None

        # Atom depth filter for this budget: atoms must have depth<=b-1.
        keep = [i for i, d in enumerate(atoms.depths) if d <= b - 1]
        if not keep:
            frontier = []
            break
        atom_tensor = atoms.tensor[keep]
        targets_tensor = to_tensor([raw for raw, _ in frontier])

        # Batched inversion, both directions.
        new_frontier = []
        for inv, direction in ((invert_left_batch, "L"), (invert_right_batch, "R")):
            out = inv(atom_tensor, targets_tensor)         # [N, A', 7]
            stats["inversions"] += out.shape[0] * out.shape[1]
            mask = finite_mask(out)                        # [N, A']
            keys = hash_keys(out)                          # flattened N*A'
            Aw = out.shape[1]
            mflat = mask.reshape(-1).tolist()
            for idx, key in enumerate(keys):
                if not mflat[idx]:
                    continue
                n_i, a_i = divmod(idx, Aw)
                parent_nid = frontier[n_i][1]
                atom_global = keep[a_i]
                if key in memo:
                    continue
                nid = next_node_id
                next_node_id += 1
                memo[key] = nid
                backrefs.append(BackRef(parent=parent_nid, atom_index=atom_global,
                                        direction=direction, tree=None))
                # record partner link: parent is solved IF this child resolves
                resolved.setdefault("_partner", {})[parent_nid] = nid
                raw_tuple = _row_to_tuple(out[n_i, a_i])
                new_frontier.append((raw_tuple, nid))
        frontier = new_frontier

    return None, None


def _row_to_tuple(row):
    return tuple(complex(row[k]) for k in range(row.shape[0]))


def _assemble_root(nid, backrefs, atoms, resolved):
    br = backrefs[nid]
    if br.tree is not None:
        return br.tree
    # walk partner chain
    partner_map = resolved.get("_partner", {})
    child_id = partner_map.get(nid)
    atom_tree = atoms.trees[br.atom_index] if br.atom_index is not None else None
    child_tree = _assemble_root(child_id, backrefs, atoms, resolved) if child_id is not None else None
    if atom_tree is None:
        return child_tree
    return EML(atom_tree, child_tree) if br.direction == "L" else EML(child_tree, atom_tree)


def frontier_search(target_raw, atoms, oracle, max_depth, guards=None) -> FrontierResult:
    if guards is None:
        guards = Guards()
    t0 = time.monotonic()
    stats = {"frontier_sizes": [], "inversions": 0, "oracle_candidates": 0,
             "verified": 0, "rejected": 0, "memo_size": 0,
             "peak_host_ram_mb": 0.0, "ceiling_tripped": False}
    rejections: list = []
    for d in range(0, max_depth + 1):
        tree, verified = _solve_budget(target_raw, atoms, oracle, d, guards, t0,
                                       stats, rejections)
        if tree is not None:
            stats["wall_clock_s"] = time.monotonic() - t0
            return FrontierResult(True, d, tree, verified, stats, rejections, None)
        if stats["ceiling_tripped"]:
            break
    stats["wall_clock_s"] = time.monotonic() - t0
    ceiling = {"deepest_budget": d, "frontier_sizes": stats["frontier_sizes"],
               "ceiling_tripped": stats["ceiling_tripped"]}
    return FrontierResult(False, None, None, None, stats, rejections, ceiling)
```

> IMPLEMENTER NOTE: the partner-threading above is the one delicate part. The intent: a solved node = `EML(atom, partner)` where `partner` is the sub-goal whose required signature came out of inverting `(atom, this-node)`. If the parity/Gate-1 test reveals the back-pointer wiring reconstructs the wrong tree, fix the reassembly so that `verify_construction` passes for `x_minus_1` at depth 4 — verification is the ground truth and MUST hold before commit. Do not weaken the verification to make a test pass.

- [ ] **Step 4: Run to verify it passes**

Run: `python3 -m pytest tests/test_gpu_search.py -k "gate1_gpu or rejects_non_finite" -v`
Expected: PASS (2 passed). Gate-1 must find `x_minus_1` at depth 4 with a verified tree; the `x+1` test must NOT report a verified find ≤ depth 5. These tests are CPU-bound and stay within the tight guards — they will not OOM the laptop.

- [ ] **Step 5: Commit**

```bash
git add eml/gpu_search.py tests/test_gpu_search.py
git commit -m "Exp5 GPU: level-synchronous frontier engine + in-loop verify + guards

Co-Authored-By: Claude Opus 4.8 <noreply@anthropic.com>"
```

---

## Task 4: Driver + JSON outputs (summary / ceiling / discovery / rejection)

**Files:**
- Create: `experiments/exp5_gpu_search.py`
- Test: `tests/test_gpu_search.py`

**Interfaces:**
- Consumes: `frontier_search`, `load_atoms`, `load_oracle`, `Guards`, `eml.reference.REFERENCE_SIGNATURES`, `eml.inverse_search.raw_sig_of_callable`.
- Produces: `run_one(reg, name, fn, max_depth, guards) -> dict` and `main()` CLI writing `exp5_gpu_summary.json`, `exp5_gpu_ceiling.json`, `exp5_gpu_discovery_log.json`, `exp5_gpu_rejections.json`.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_gpu_search.py (append)
def test_driver_run_one_x_minus_1(tmp_path):
    from experiments.exp5_gpu_search import run_one
    from eml.gpu_search import Guards
    with Registry(DB) as reg:
        out = run_one(reg, "x_minus_1", lambda e: e["x"] - 1, max_depth=4, guards=Guards())
    assert out["found"] and out["verified"] and out["depth"] == 4
    assert out["tree"] is not None
    assert "wall_clock_s" in out["stats"] and "peak_host_ram_mb" in out["stats"]
```

- [ ] **Step 2: Run to verify it fails**

Run: `python3 -m pytest tests/test_gpu_search.py -k driver_run_one -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'experiments.exp5_gpu_search'`

- [ ] **Step 3: Implement `experiments/exp5_gpu_search.py`**

```python
"""Exp 5 GPU frontier-search driver (Stage 1): per-target search with ceiling,
discovery, and rejection logs. Device-agnostic (CPU laptop / A100)."""
from __future__ import annotations

import argparse
import cmath
import json
from pathlib import Path

from eml.gpu_search import (
    DEVICE, Guards, frontier_search, load_atoms, load_oracle,
)
from eml.inverse_search import raw_sig_of_callable
from eml.registry import Registry
from eml.tree import pretty

DB = Path(__file__).parent.parent / "registry.db"
TARGETS = [
    ("x_plus_1",  lambda e: e["x"] + 1),
    ("neg_x",     lambda e: -e["x"]),
    ("inv_x",     lambda e: 1 / e["x"]),
    ("x_squared", lambda e: e["x"] ** 2),
    ("sqrt_x",    lambda e: e["x"] ** 0.5),
    ("exp_neg_x", lambda e: cmath.exp(-e["x"])),
]


def run_one(reg, name, fn, max_depth, guards) -> dict:
    atoms, oracle = load_atoms(reg), load_oracle(reg)
    target = raw_sig_of_callable(fn)
    r = frontier_search(target, atoms, oracle, max_depth, guards)
    return {"name": name, "found": r.found, "depth": r.depth,
            "verified": r.verified, "tree": pretty(r.tree) if r.tree else None,
            "stats": r.stats, "ceiling": r.ceiling, "num_rejections": len(r.rejections),
            "rejections": r.rejections}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--db", default=str(DB))
    p.add_argument("--target", default="x_plus_1")
    p.add_argument("--all", action="store_true")
    p.add_argument("--max-depth", type=int, default=8)
    p.add_argument("--max-frontier-rows", type=int, default=5_000_000)
    p.add_argument("--max-host-ram-mb", type=int, default=12_000)
    p.add_argument("--wall-clock-s", type=float, default=1800.0)
    p.add_argument("--out-dir", default=str(Path(__file__).parent))
    args = p.parse_args()

    guards = Guards(args.max_frontier_rows, args.max_host_ram_mb, args.wall_clock_s)
    targets = TARGETS if args.all else [(n, f) for n, f in TARGETS if n == args.target]
    out_dir = Path(args.out_dir)
    print(f"device={DEVICE}")

    summaries, discoveries, rejections, ceilings = [], [], [], []
    with Registry(Path(args.db)) as reg:
        for name, fn in targets:
            o = run_one(reg, name, fn, args.max_depth, guards)
            summaries.append({k: o[k] for k in ("name", "found", "depth", "verified", "tree", "stats")})
            ceilings.append({"name": name, "ceiling": o["ceiling"]})
            rejections.append({"name": name, "rejections": o["rejections"]})
            if o["found"] and o["verified"]:
                discoveries.append({"name": name, "depth": o["depth"], "tree": o["tree"]})
            status = (f"depth {o['depth']} verified={o['verified']}"
                      if o["found"] else f"NOT FOUND (ceiling={o['ceiling']})")
            print(f"{name:12} {status}  rejections={o['num_rejections']} "
                  f"ram={o['stats']['peak_host_ram_mb']:.0f}MB t={o['stats']['wall_clock_s']:.1f}s")

    (out_dir / "exp5_gpu_summary.json").write_text(json.dumps(summaries, indent=2, default=str))
    (out_dir / "exp5_gpu_ceiling.json").write_text(json.dumps(ceilings, indent=2, default=str))
    (out_dir / "exp5_gpu_discovery_log.json").write_text(json.dumps(discoveries, indent=2))
    (out_dir / "exp5_gpu_rejections.json").write_text(json.dumps(rejections, indent=2, default=str))


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run to verify it passes**

Run: `python3 -m pytest tests/test_gpu_search.py -k driver_run_one -v`
Expected: PASS. Then full file: `python3 -m pytest tests/test_gpu_search.py -q` (all pass, CPU-bound).

- [ ] **Step 5: Commit**

```bash
git add experiments/exp5_gpu_search.py tests/test_gpu_search.py
git commit -m "Exp5 GPU: driver with summary/ceiling/discovery/rejection JSON

Co-Authored-By: Claude Opus 4.8 <noreply@anthropic.com>"
```

---

## Task 5: RunPod A100 deployment package

**Files:**
- Create: `runpod/Dockerfile`, `runpod/run.sh`, `runpod/README.md`

**Interfaces:**
- Consumes: the repo + `registry.db`; produces a runnable A100 image and instructions. No Python tests (deployment artifacts); validated by a local `docker build` dry-run note.

- [ ] **Step 1: Create `runpod/Dockerfile`**

```dockerfile
# A100 (fp64) frontier search. CUDA PyTorch base already ships torch+CUDA.
FROM pytorch/pytorch:2.4.0-cuda12.1-cudnn9-runtime

WORKDIR /workspace/eml
COPY . /workspace/eml
RUN pip install --no-cache-dir -e . && pip install --no-cache-dir mpmath

# registry.db ships in the image (170MB). Outputs go to a mounted /outputs volume.
CMD ["bash", "runpod/run.sh"]
```

- [ ] **Step 2: Create `runpod/run.sh`**

```bash
#!/usr/bin/env bash
set -euo pipefail
# A100 Stage-1 run. Override via env: TARGET, MAX_DEPTH, MAX_FRONTIER_ROWS,
# MAX_HOST_RAM_MB, WALL_CLOCK_S, OUT_DIR.
TARGET="${TARGET:-x_plus_1}"
MAX_DEPTH="${MAX_DEPTH:-8}"
MAX_FRONTIER_ROWS="${MAX_FRONTIER_ROWS:-50000000}"
MAX_HOST_RAM_MB="${MAX_HOST_RAM_MB:-200000}"
WALL_CLOCK_S="${WALL_CLOCK_S:-7200}"
OUT_DIR="${OUT_DIR:-/outputs}"
mkdir -p "$OUT_DIR"
python3 -c "import torch; print('cuda?', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else '')"
python3 -m experiments.exp5_gpu_search \
  --target "$TARGET" --max-depth "$MAX_DEPTH" \
  --max-frontier-rows "$MAX_FRONTIER_ROWS" \
  --max-host-ram-mb "$MAX_HOST_RAM_MB" \
  --wall-clock-s "$WALL_CLOCK_S" \
  --out-dir "$OUT_DIR"
```

- [ ] **Step 3: Create `runpod/README.md`**

```markdown
# Exp 5 GPU Frontier Search — RunPod A100

## Why A100
Matching is at 12 significant digits and the inversion runs through exp(exp(a)),
so the search uses complex128 (fp64). Consumer cards cripple fp64 — use an
**A100 80 GB** Pod. High host RAM matters: the frontier sigs live on GPU but the
memo / back-pointers / dedup live in host RAM (the real capacity lever).

## Launch
1. RunPod → Deploy a Pod → GPU: A100 80GB; container disk ≥ 30 GB; attach a
   Network Volume mounted at `/outputs`.
2. Build/push this image (or use a PyTorch template and `pip install -e . mpmath`,
   then `git clone` the repo with its committed `registry.db`).
3. Run (defaults search x_plus_1 to depth 8, 2h wall clock, 200 GB host cap):
   ```
   docker run --gpus all -v /outputs:/outputs <image>
   # or override:
   TARGET=x_plus_1 MAX_DEPTH=9 WALL_CLOCK_S=14400 bash runpod/run.sh
   ```
4. Retrieve from `/outputs`: `exp5_gpu_summary.json`, `exp5_gpu_ceiling.json`,
   `exp5_gpu_discovery_log.json`, `exp5_gpu_rejections.json`.

## Reading results
- `found/verified/depth` in summary = the headline (true tree depth if found).
- `ceiling` = deepest budget reached + per-level frontier sizes when not found.
- `rejections` = candidates the inversion determined but verification rejected
  (non-finite / off-target) — the branch-cut/phantom characterization.

## Sanity before a long run
`MAX_DEPTH=4 TARGET=x_minus_1 bash runpod/run.sh` must report depth 4 verified
(Gate 1) — confirms the engine is sound on the GPU before spending on deep runs.
```

- [ ] **Step 4: Validate (dry, no GPU needed locally)**

Run: `bash -n runpod/run.sh && echo "run.sh syntax OK"`
Expected: `run.sh syntax OK`. (We do not `docker build` locally — it pulls a multi-GB CUDA image; the build happens on RunPod. Confirm Dockerfile and README read correctly.)

- [ ] **Step 5: Commit**

```bash
chmod +x runpod/run.sh
git add runpod/Dockerfile runpod/run.sh runpod/README.md
git commit -m "Exp5 GPU: RunPod A100 deployment (Dockerfile, run.sh, README)

Co-Authored-By: Claude Opus 4.8 <noreply@anthropic.com>"
```

---

## Task 6: Local sanity run + Gate-1 confirmation on the engine

**Files:**
- Create: `experiments/exp5_gpu_gate1.log` (captured output)

**Interfaces:** none new — exercises the built engine end to end on CPU with a bounded target.

- [ ] **Step 1: Run Gate-1 through the driver (CPU, bounded — safe on laptop)**

Run:
```
python3 -m experiments.exp5_gpu_search --target x_minus_1 --max-depth 4 \
  --wall-clock-s 300 --max-host-ram-mb 4000 --out-dir experiments \
  | tee experiments/exp5_gpu_gate1.log
```
Expected: prints `device=cpu`, then `x_minus_1   depth 4 verified=True ...`. This is the bounded Gate-1 on the GPU engine; it must NOT be run for `x_plus_1` locally (that is the A100's job).

- [ ] **Step 2: Confirm the discovery log captured it**

Run: `python3 -c "import json; d=json.load(open('experiments/exp5_gpu_discovery_log.json')); print(d)"`
Expected: a list containing `{"name": "x_minus_1", "depth": 4, "tree": "..."}`.

- [ ] **Step 3: Full suite green**

Run: `python3 -m pytest -q`
Expected: all pass (existing 78 + new GPU tests), CPU-bound, no OOM.

- [ ] **Step 4: Commit**

```bash
git add experiments/exp5_gpu_gate1.log experiments/exp5_gpu_summary.json experiments/exp5_gpu_ceiling.json experiments/exp5_gpu_discovery_log.json experiments/exp5_gpu_rejections.json
git commit -m "Exp5 GPU: local Gate-1 confirmation on the frontier engine (CPU)

Co-Authored-By: Claude Opus 4.8 <noreply@anthropic.com>"
```

---

## Self-Review

**Spec coverage:** engine (Tasks 1–3), driver + JSON outputs incl. ceiling/discovery/rejection (Task 4), RunPod A100 deploy (Task 5), Gate-1 on engine + soundness + idempotency-by-determinism (Tasks 3, 6). Device-agnostic, fp64, guards, in-loop verification, rejection-log-and-continue — all present. The A100 *run itself* (producing the real `x+1` ceiling) is operator-executed via Task 5's README, not a laptop step, by design (memory constraint).

**Placeholder scan:** No TBD/TODO. The one delicate area (back-pointer partner threading in Task 3) is flagged with an IMPLEMENTER NOTE that names verification as ground truth — not a placeholder, a correctness instruction. All code blocks are complete.

**Type consistency:** `to_tensor`, `invert_left_batch`/`invert_right_batch` ([N,A,7]), `finite_mask`, `hash_keys`, `Atoms`, `load_atoms`/`load_oracle`, `BackRef`, `reassemble`/`_assemble_root`, `Guards`, `FrontierResult`, `frontier_search`, `run_one` — names and shapes consistent across tasks. `round_key`/`raw_sig_of_callable`/`verify_construction`/`build_atoms`/`build_oracle` reused with their existing signatures.

**Known risk for the executor:** Task 3's reassembly is the crux. If Gate-1 (depth-4 `x_minus_1`) does not verify, the back-pointer wiring is wrong — fix reassembly until `verify_construction` passes; never weaken verification. Keep all local runs bounded (the laptop OOM'd at depth 5).
