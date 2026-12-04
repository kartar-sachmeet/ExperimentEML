# Experiment 5: Guided Inverse Search — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Reach the keystone function `x+1` (then `−x`, `1/x`, `x²`, `sqrt(x)`, `exp(−x)`) via a sound inverse meet-in-the-middle search over the existing depth-≤6 registry, and report each one's true minimal tree depth.

**Architecture:** Algebraically invert `eml(a,b)=exp(a)−ln(b)` at each step; for a target signature and a fixed child atom, the required partner's signature is determined exactly; hash-look it up in the full registry (oracle) and recurse on misses. Iterative deepening on **tree depth** yields the provably minimal construction. Sound (end-to-end + mpmath verified), not complete (principal branch only).

**Tech Stack:** Python 3, `cmath`, `mpmath` (verification), existing `eml/` modules (`tree`, `numeric`, `signature`, `registry`, `godel`), SQLite registry, pytest.

---

## File Structure

- `eml/inverse_search.py` (create) — inversion functions, `Solver`, construction verifier, raw-signature helpers. One responsibility: turn a target signature into a verified construction tree + cost stats.
- `eml/registry.py` (modify) — add `Registry.set_name(token_id, name)`.
- `eml/reference.py` (modify) — correct the overstated "unreachable" notes.
- `experiments/exp5_gate1_known_target.py` (create) — Gate 1: solver rediscovers `x_minus_1` at depth 4.
- `experiments/exp5_gate2_godel_capacity.py` (create) — Gate 2: Gödel/int64 capacity at depth 7–12.
- `experiments/exp5_inverse_search.py` (create) — driver: target list, reports, Goal-B metric, discovery log.
- `tests/test_experiment5.py` (create) — all unit/integration checks.

**Pre-req for atoms/oracle:** the committed `registry.db` (261,880 tokens, depths 0–6) is the warm-start. All tasks assume it is present.

---

## Task 1: Inversion functions + raw-signature helpers

**Files:**
- Create: `eml/inverse_search.py`
- Test: `tests/test_experiment5.py`

- [ ] **Step 1: Write the failing round-trip test (Check 1)**

```python
# tests/test_experiment5.py
from eml.numeric import eval_tree
from eml.signature import PROBES, ROUND_DIGITS
from eml.tree import EML, Leaf
from eml.inverse_search import invert_left, invert_right, raw_sig_of_tree, round_key


def test_invert_left_recovers_right_child():
    # T = eml(x, 1) = exp(x) - ln(1) = exp(x).  Fix a=x, required b must be 1.
    a, b = Leaf(1), Leaf(0)          # x, 1
    T = EML(a, b)
    s_a, s_b, s_T = raw_sig_of_tree(a), raw_sig_of_tree(b), raw_sig_of_tree(T)
    got = invert_left(s_a, s_T)
    assert round_key(got) == round_key(s_b)


def test_invert_right_recovers_left_child():
    # Same T; fix b=1, required a must be x.
    a, b = Leaf(1), Leaf(0)
    T = EML(a, b)
    s_a, s_b, s_T = raw_sig_of_tree(a), raw_sig_of_tree(b), raw_sig_of_tree(T)
    got = invert_right(s_b, s_T)
    assert round_key(got) == round_key(s_a)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_experiment5.py -k invert -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'eml.inverse_search'`

- [ ] **Step 3: Write minimal implementation**

```python
# eml/inverse_search.py
"""Sound inverse (meet-in-the-middle) search for EML constructions.

eml(a, b) = exp(a) - ln(b).  Given a target value T and one child, the other
child's value is determined exactly:
    fix left a:  ln(b) = exp(a) - T   ->  b = exp(exp(a) - T)
    fix right b: exp(a) = T + ln(b)   ->  a = log(T + ln(b))
We work on RAW complex probe-signatures and round only for hash keys.
"""
from __future__ import annotations

import cmath
import math
from typing import Sequence

from eml.numeric import eval_tree
from eml.signature import PROBES, ROUND_DIGITS
from eml.tree import Node

RawSig = tuple  # tuple[complex, ...]


def _finite(z: complex) -> bool:
    return math.isfinite(z.real) and math.isfinite(z.imag)


def raw_sig_of_tree(tree: Node) -> RawSig | None:
    out = []
    for env in PROBES:
        try:
            v = eval_tree(tree, env)
        except (OverflowError, ValueError):
            return None
        if not _finite(v):
            return None
        out.append(v)
    return tuple(out)


def raw_sig_of_callable(fn) -> RawSig | None:
    out = []
    for env in PROBES:
        try:
            v = complex(fn(env))
        except (OverflowError, ValueError, ZeroDivisionError):
            return None
        if not _finite(v):
            return None
        out.append(v)
    return tuple(out)


def round_key(raw: RawSig):
    return tuple((round(z.real, ROUND_DIGITS), round(z.imag, ROUND_DIGITS)) for z in raw)


def invert_left(s_a: RawSig, s_T: RawSig) -> RawSig | None:
    """Required right child b such that eml(a, b) = T."""
    out = []
    for a, t in zip(s_a, s_T):
        try:
            v = cmath.exp(cmath.exp(a) - t)
        except (OverflowError, ValueError):
            return None
        if not _finite(v):
            return None
        out.append(v)
    return tuple(out)


def invert_right(s_b: RawSig, s_T: RawSig) -> RawSig | None:
    """Required left child a such that eml(a, b) = T."""
    out = []
    for b, t in zip(s_b, s_T):
        try:
            v = cmath.log(t + cmath.log(b))
        except (OverflowError, ValueError):
            return None
        if not _finite(v):
            return None
        out.append(v)
    return tuple(out)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_experiment5.py -k invert -v`
Expected: PASS (2 passed)

- [ ] **Step 5: Commit**

```bash
git add eml/inverse_search.py tests/test_experiment5.py
git commit -m "Exp5: operator inversion + raw-signature helpers (Check 1)"
```

---

## Task 2: Solver (iterative deepening on tree depth) + verifier

**Files:**
- Modify: `eml/inverse_search.py`
- Test: `tests/test_experiment5.py`

**Key invariant:** `solve(target, budget)` succeeds iff `target` is constructible as a tree of **tree-depth ≤ budget** using atoms (fixed children, depth ≤ budget−1) and the oracle (base case, any known tree of depth ≤ budget). Both children constrained to depth ≤ budget−1 ⇒ result depth ≤ budget. Iterative deepening ⇒ first success is minimal tree depth. Memo on `(round_key, budget)` is a sound pure-function cache; the decreasing budget removes any need for a cycle guard.

- [ ] **Step 1: Write the failing test — solve a 1-step construction**

```python
# tests/test_experiment5.py  (append)
from eml.inverse_search import Solver, build_atoms, build_oracle, verify_construction
from eml.registry import Registry
from eml.tree import EML, Leaf, depth as tree_depth

DB = "registry.db"

def test_solver_finds_exp_x_at_depth_1():
    # exp(x) = eml(x, 1), tree depth 1, present in registry already (oracle hit
    # at budget>=1). Use a target NOT in the oracle base case at budget 0.
    with Registry(DB) as reg:
        atoms = build_atoms(reg)
        oracle = build_oracle(reg)
    s = Solver(atoms, oracle)
    from eml.inverse_search import raw_sig_of_tree
    target = raw_sig_of_tree(EML(Leaf(1), Leaf(0)))   # exp(x)
    found = s.solve(target, budget=1)
    assert found is not None
    assert tree_depth(found.tree) <= 1
    ok, err = verify_construction(found.tree, target)
    assert ok, f"verification failed, err={err}"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_experiment5.py -k solver_finds_exp -v`
Expected: FAIL with `ImportError: cannot import name 'Solver'`

- [ ] **Step 3: Write minimal implementation (append to `eml/inverse_search.py`)**

```python
import resource
import sys
import time
from dataclasses import dataclass, field

from eml.tree import EML, Leaf, depth as tree_depth


@dataclass
class Found:
    tree: Node


@dataclass
class _Atom:
    raw: RawSig
    tree: Node
    depth: int


def build_atoms(reg) -> list[_Atom]:
    """Fix-child atoms: named tokens + all canonicals at depth <= 2."""
    atoms = []
    seen = set()
    for t in reg.all_tokens():
        if t.depth <= 2 or t.name is not None:
            raw = raw_sig_of_tree(t.canonical_tree)
            if raw is None:
                continue
            k = round_key(raw)
            if k in seen:
                continue
            seen.add(k)
            atoms.append(_Atom(raw, t.canonical_tree, t.depth))
    return atoms


def build_oracle(reg) -> dict:
    """rounded_signature -> canonical_tree for the whole registry."""
    return {t.signature: t.canonical_tree for t in reg.all_tokens()}


def _peak_rss_mb() -> float:
    ru = resource.getrusage(resource.RUSAGE_SELF)
    return ru.ru_maxrss / (1024 * 1024) if sys.platform == "darwin" else ru.ru_maxrss / 1024


class Solver:
    def __init__(self, atoms: list[_Atom], oracle: dict):
        self.atoms = atoms
        self.oracle = oracle
        self.memo: dict = {}
        self.stats = {
            "solve_calls": 0, "inversions": 0, "oracle_hits": 0,
            "memo_hits": 0, "distinct_subgoals": 0,
        }

    def solve(self, target_raw: RawSig, budget: int) -> Found | None:
        key = round_key(target_raw)
        ot = self.oracle.get(key)
        if ot is not None and tree_depth(ot) <= budget:
            self.stats["oracle_hits"] += 1
            return Found(ot)
        if budget <= 0:
            return None
        mk = (key, budget)
        if mk in self.memo:
            self.stats["memo_hits"] += 1
            return self.memo[mk]
        self.stats["solve_calls"] += 1
        self.stats["distinct_subgoals"] = len(self.memo) + 1

        result = None
        for a in self.atoms:
            if a.depth > budget - 1:
                continue
            self.stats["inversions"] += 1
            s_b = invert_left(a.raw, target_raw)
            if s_b is None:
                continue
            sub = self.solve(s_b, budget - 1)
            if sub is not None:
                result = Found(EML(a.tree, sub.tree))
                break
        if result is None:
            for b in self.atoms:
                if b.depth > budget - 1:
                    continue
                self.stats["inversions"] += 1
                s_a = invert_right(b.raw, target_raw)
                if s_a is None:
                    continue
                sub = self.solve(s_a, budget - 1)
                if sub is not None:
                    result = Found(EML(sub.tree, b.tree))
                    break
        self.memo[mk] = result
        return result

    def iterative_deepening(self, target_raw: RawSig, max_depth: int):
        """Return (Found|None, depth_found|None, runtime_s, peak_mb)."""
        t0 = time.monotonic()
        for d in range(0, max_depth + 1):
            r = self.solve(target_raw, d)
            if r is not None:
                return r, d, time.monotonic() - t0, _peak_rss_mb()
        return None, None, time.monotonic() - t0, _peak_rss_mb()


def verify_construction(tree: Node, target_raw: RawSig, tol: float = 1e-10):
    """End-to-end check: eval the assembled tree at PROBES, compare to target."""
    got = raw_sig_of_tree(tree)
    if got is None:
        return False, "tree evaluation non-finite"
    err = max(abs(g - t) for g, t in zip(got, target_raw))
    return err <= tol, err
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_experiment5.py -k solver_finds_exp -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add eml/inverse_search.py tests/test_experiment5.py
git commit -m "Exp5: iterative-deepening solver on tree depth + verifier"
```

---

## Task 3: Gate 1 — solver rediscovers `x_minus_1` at depth 4

**Files:**
- Create: `experiments/exp5_gate1_known_target.py`
- Test: `tests/test_experiment5.py`

- [ ] **Step 1: Write the failing test (Check 2)**

```python
# tests/test_experiment5.py  (append)
def test_gate1_rediscovers_x_minus_1_at_depth_4():
    from eml.inverse_search import raw_sig_of_callable
    with Registry(DB) as reg:
        atoms = build_atoms(reg)
        oracle = build_oracle(reg)
    s = Solver(atoms, oracle)
    target = raw_sig_of_callable(lambda e: e["x"] - 1)
    # Must fail shallower than 4, succeed at 4.
    assert s.solve(target, budget=3) is None
    found = s.solve(target, budget=4)
    assert found is not None
    assert tree_depth(found.tree) == 4
    ok, err = verify_construction(found.tree, target)
    assert ok, f"verification failed err={err}"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_experiment5.py -k gate1 -v`
Expected: FAIL (the assertions run, but if anything is off — e.g. atoms miss `ln(x)` — it fails here; this is the gate that proves solver trustworthiness)

- [ ] **Step 3: Write the gate script**

```python
# experiments/exp5_gate1_known_target.py
"""Gate 1: the inverse solver must rediscover a KNOWN construction
(x_minus_1 = eml(ln(x), e), tree depth 4) before any unknown target is trusted.
"""
from __future__ import annotations

from pathlib import Path

from eml.inverse_search import (
    Solver, build_atoms, build_oracle, raw_sig_of_callable, verify_construction,
)
from eml.registry import Registry
from eml.tree import depth as tree_depth, pretty

DB = Path(__file__).parent.parent / "registry.db"


def main() -> None:
    with Registry(DB) as reg:
        atoms, oracle = build_atoms(reg), build_oracle(reg)
    s = Solver(atoms, oracle)
    target = raw_sig_of_callable(lambda e: e["x"] - 1)
    found, depth, rt, mb = s.iterative_deepening(target, max_depth=6)
    print("Gate 1 — known target x_minus_1 (x - 1)")
    print(f"  atoms={len(atoms)}  oracle={len(oracle)}")
    if found is None:
        print("  RESULT: NOT FOUND <= depth 6 — solver is UNTRUSTWORTHY, fix before Gate 2")
        raise SystemExit(1)
    ok, err = verify_construction(found.tree, target)
    print(f"  found at tree depth {depth}: {pretty(found.tree)}")
    print(f"  verified={ok} (max err {err:.2e}); runtime {rt:.2f}s; peak {mb:.0f}MB")
    print(f"  stats={s.stats}")
    assert depth == 4, f"expected minimal depth 4, got {depth}"
    assert ok, "construction failed verification"
    print("  GATE 1 PASS")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test + gate script to verify pass**

Run: `python3 -m pytest tests/test_experiment5.py -k gate1 -v`
Expected: PASS
Run: `python3 -m experiments.exp5_gate1_known_target | tee experiments/exp5_gate1_output.log`
Expected: ends with `GATE 1 PASS`, depth 4, `eml(eml(1, eml(eml(1, x), 1)), eml(1, 1))` or an equivalent depth-4 verified tree.

- [ ] **Step 5: Commit**

```bash
git add experiments/exp5_gate1_known_target.py experiments/exp5_gate1_output.log tests/test_experiment5.py
git commit -m "Exp5 Gate 1: solver rediscovers x_minus_1 at depth 4"
```

---

## Task 4: Gate 2 — Gödel / int64 capacity at depth 7–12

**Files:**
- Create: `experiments/exp5_gate2_godel_capacity.py`

- [ ] **Step 1: Write the gate script**

```python
# experiments/exp5_gate2_godel_capacity.py
"""Gate 2: do plausible Exp 5 construction shapes (depth 7-12) keep
token_id < 2**63?  If any overflow, write+run exp5_schema_migration.py
(TEXT token_id) before minting.
"""
from __future__ import annotations

from eml.godel import godel_encode
from eml.tree import EML, Leaf

LIMIT = (1 << 63) - 1


def right_skewed(d: int, leaf: int = 2) -> "Node":
    node = Leaf(leaf)
    for _ in range(d):
        node = EML(Leaf(leaf), node)
    return node


def left_skewed(d: int, leaf: int = 2) -> "Node":
    node = Leaf(leaf)
    for _ in range(d):
        node = EML(node, Leaf(leaf))
    return node


def balanced(d: int, leaf: int = 2) -> "Node":
    if d == 0:
        return Leaf(leaf)
    sub = balanced(d - 1, leaf)
    return EML(sub, sub)


def main() -> None:
    any_overflow = False
    print(f"{'shape':28}{'depth':>6}{'godel_id_bits':>16}{'fits64':>8}")
    print("-" * 60)
    for d in range(7, 13):
        for name, fn in (("right_skewed", right_skewed),
                         ("left_skewed", left_skewed),
                         ("balanced", balanced)):
            g = godel_encode(fn(d))
            fits = g <= LIMIT
            any_overflow |= not fits
            print(f"{name+f'(d={d})':28}{d:>6}{g.bit_length():>16}{('YES' if fits else 'NO'):>8}")
    print()
    if any_overflow:
        print("OVERFLOW: write+run experiments/exp5_schema_migration.py (TEXT token_id) before minting.")
    else:
        print("All depth 7-12 shapes fit signed int64; keep token_id INTEGER.")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run the gate**

Run: `python3 -m experiments.exp5_gate2_godel_capacity | tee experiments/exp5_gate2_output.log`
Expected: a table; note which shapes overflow. (Skewed shapes likely fit well past depth 12; balanced shapes overflow early — but real constructions are not balanced monsters. The decision rule keys on whether *plausible* construction shapes overflow.)

- [ ] **Step 3: Decision + (conditional) migration**

If only `balanced` monster shapes overflow and skewed/realistic ones fit, keep INTEGER (the `Registry.mint` runtime guard remains the backstop). If realistic shapes overflow, create `experiments/exp5_schema_migration.py` that copies all rows to a new table with `token_id TEXT`, then re-point reads/writes. (Only write this script if the gate says so — do not pre-build it.)

- [ ] **Step 4: Commit**

```bash
git add experiments/exp5_gate2_godel_capacity.py experiments/exp5_gate2_output.log
git commit -m "Exp5 Gate 2: Godel/int64 capacity probe for depth 7-12"
```

---

## Task 5: `Registry.set_name` (retroactive naming)

**Files:**
- Modify: `eml/registry.py` (after `mint`, around line 119)
- Test: `tests/test_experiment5.py`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_experiment5.py  (append)
import tempfile
from pathlib import Path
from eml.cluster import EquivalenceClass
from eml.tree import Leaf

def test_set_name_updates_existing_token():
    with tempfile.TemporaryDirectory() as td:
        db = Path(td) / "n.db"
        with Registry(db) as reg:
            cls = EquivalenceClass(signature=((1.0, 0.0),) * 7, members=[Leaf(0)])
            tok = reg.mint(cls, name=None, source_experiment="t")
            assert tok.name is None
            reg.set_name(tok.token_id, "one")
            assert reg.get(tok.token_id).name == "one"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_experiment5.py -k set_name -v`
Expected: FAIL with `AttributeError: 'Registry' object has no attribute 'set_name'`

- [ ] **Step 3: Implement (insert after `mint` in `eml/registry.py`)**

```python
    def set_name(self, token_id: int, name: str) -> None:
        self.conn.execute(
            "UPDATE tokens SET name = ? WHERE token_id = ?", (name, token_id)
        )
        self.conn.commit()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_experiment5.py -k set_name -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add eml/registry.py tests/test_experiment5.py
git commit -m "Exp5: Registry.set_name for retroactive naming"
```

---

## Task 6: Driver — targets, Goal-B metric, discovery log, noise control

**Files:**
- Create: `experiments/exp5_inverse_search.py`
- Test: `tests/test_experiment5.py`

**Targets (in order):** `x_plus_1`, `neg_x`, `inv_x`, `x_squared`, `sqrt_x`, `exp_neg_x`. Lambdas from `eml.reference` semantics.

**Goal-B metric:** guided cost = `solve_calls + inversions` to reach a target at depth `D`; brute-force-to-depth-`D` = extrapolated class count (depth 6 = 261,880; ×3.5/level): `bf(D) = 261880 * 3.5**(D-6)` for `D>6`, else the measured count. Report ratio `bf(D)/guided`.

**Noise control (Check 7):** only mint a found target/incidental that matches a `REFERENCE_SIGNATURES` entry; assert net new minted == number of verified reference finds (+ their on-path intermediate nodes, which are minted only if they themselves are not already in the registry — count them explicitly and report).

- [ ] **Step 1: Write the failing integration test (Check 7 noise control on a temp DB copy)**

```python
# tests/test_experiment5.py  (append)
import shutil
def test_driver_mints_only_reference_matches(tmp_path):
    from experiments.exp5_inverse_search import run_target
    db = tmp_path / "reg.db"
    shutil.copy("registry.db", db)
    with Registry(db) as reg:
        before = reg.stats()["total"]
        atoms, oracle = build_atoms(reg), build_oracle(reg)
        from eml.inverse_search import Solver, raw_sig_of_callable
        s = Solver(atoms, oracle)
        # x_minus_1 is a known reference target at depth 4 -> should mint at most
        # its construction-chain nodes that are new (depth-4 node already exists).
        res = run_target(reg, s, name="x_minus_1", fn=lambda e: e["x"] - 1, max_depth=6)
        after = reg.stats()["total"]
    assert res["found"] is True
    assert res["depth"] == 4
    # net growth equals reported newly-minted intermediates (no swamp)
    assert after - before == res["newly_minted"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_experiment5.py -k driver_mints -v`
Expected: FAIL with `ImportError: cannot import name 'run_target'`

- [ ] **Step 3: Implement the driver**

```python
# experiments/exp5_inverse_search.py
"""Experiment 5 driver: inverse search for keystone targets, with Goal-B
leverage metric, discovery log, and swamp-free minting."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from eml.canonical import serialize
from eml.cluster import EquivalenceClass
from eml.inverse_search import (
    Solver, build_atoms, build_oracle, raw_sig_of_callable,
    raw_sig_of_tree, round_key, verify_construction,
)
from eml.reference import REFERENCE_SIGNATURES
from eml.registry import Registry
from eml.signature import Signature
from eml.tree import Node, depth as tree_depth, node_count, pretty

DB = Path(__file__).parent.parent / "registry.db"
TARGETS = [
    ("x_plus_1",  lambda e: e["x"] + 1),
    ("neg_x",     lambda e: -e["x"]),
    ("inv_x",     lambda e: 1 / e["x"]),
    ("x_squared", lambda e: e["x"] ** 2),
    ("sqrt_x",    lambda e: e["x"] ** 0.5),
    ("exp_neg_x", lambda e: __import__("cmath").exp(-e["x"])),
]


def _bf_to_depth(d: int) -> float:
    return 261880.0 if d <= 6 else 261880.0 * (3.5 ** (d - 6))


def _all_subtrees(tree: Node):
    yield tree
    if not isinstance(tree, Leaf := __import__("eml.tree", fromlist=["Leaf"]).Leaf) and hasattr(tree, "left"):
        yield from _all_subtrees(tree.left)
        yield from _all_subtrees(tree.right)


def _sig_of(tree: Node) -> Signature:
    return round_key(raw_sig_of_tree(tree))


def run_target(reg: Registry, solver: Solver, name: str, fn, max_depth: int) -> dict:
    target = raw_sig_of_callable(fn)
    found, depth, rt, mb = solver.iterative_deepening(target, max_depth)
    out = {"name": name, "found": found is not None, "depth": depth,
           "runtime_s": rt, "peak_mb": mb, "stats": dict(solver.stats),
           "newly_minted": 0, "tree": None, "verified": None}
    if found is None:
        return out
    ok, err = verify_construction(found.tree, target)
    out["verified"] = ok
    out["tree"] = pretty(found.tree)
    if not ok:
        return out  # sound: never mint an unverified tree
    guided = solver.stats["solve_calls"] + solver.stats["inversions"]
    out["goal_b"] = {"guided": guided, "bf_to_depth": _bf_to_depth(depth),
                     "leverage": _bf_to_depth(depth) / max(1, guided)}
    # Swamp-free mint: the target itself + any on-path subtree that is BOTH new
    # and a reference match.
    minted = 0
    for sub in _all_subtrees(found.tree):
        sig = _sig_of(sub)
        ref = next((n for n, rs in REFERENCE_SIGNATURES.items() if rs == sig), None)
        if ref is None:
            continue
        existing = reg.lookup_by_tree(sub)
        if existing is None:
            cls = EquivalenceClass(signature=sig, members=[sub])
            reg.mint(cls, name=ref, source_experiment="exp5_inverse")
            minted += 1
        elif existing.name is None:
            reg.set_name(existing.token_id, ref)
    out["newly_minted"] = minted
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--db", default=str(DB))
    p.add_argument("--max-depth", type=int, default=10)
    p.add_argument("--summary", default=str(Path(__file__).parent / "exp5_summary.json"))
    p.add_argument("--discovery-log", default=str(Path(__file__).parent / "exp5_discovery_log.json"))
    args = p.parse_args()

    with Registry(Path(args.db)) as reg:
        atoms, oracle = build_atoms(reg), build_oracle(reg)
        results = []
        discoveries = []
        for name, fn in TARGETS:
            solver = Solver(atoms, oracle)   # fresh stats per target
            r = run_target(reg, solver, name, fn, args.max_depth)
            results.append(r)
            status = (f"depth {r['depth']} (verified={r['verified']})"
                      if r["found"] else "NOT FOUND (branch-cut caveat applies)")
            print(f"{name:12} {status}")
            if r["found"] and r["verified"]:
                print(f"             {r['tree']}")
                print(f"             Goal-B leverage ~ {r['goal_b']['leverage']:.2e}x "
                      f"(guided {r['goal_b']['guided']} vs bf {r['goal_b']['bf_to_depth']:.2e})")
                discoveries.append({"name": name, "depth": r["depth"], "tree": r["tree"]})
        Path(args.summary).write_text(json.dumps(results, indent=2, default=str))
        Path(args.discovery_log).write_text(json.dumps(discoveries, indent=2))
        print("registry total now:", reg.stats()["total"])


if __name__ == "__main__":
    main()
```

> NOTE for implementer: replace the two `__import__` hacks with clean module-level imports (`from eml.tree import Leaf`, `import cmath`) — they are inline here only to keep this code block self-contained. Use `from eml.tree import Leaf` and a top-level `import cmath`, and simplify `_all_subtrees` to a normal `isinstance(tree, Leaf)` check.

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_experiment5.py -k driver_mints -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add experiments/exp5_inverse_search.py tests/test_experiment5.py
git commit -m "Exp5: inverse-search driver, Goal-B metric, swamp-free minting"
```

---

## Task 7: Run the search; correct reference notes; update FUTURE.md

**Files:**
- Modify: `eml/reference.py` (the Exp 4 `_EXP4_NEW` notes)
- Modify: `FUTURE.md`
- Produces: `experiments/exp5_summary.json`, `experiments/exp5_discovery_log.json`

- [ ] **Step 1: Run the full search**

Run: `python3 -m experiments.exp5_inverse_search --max-depth 10 2>&1 | tee experiments/exp5_run.log`
Expected: a per-target line for each of the 6 targets. Record `x_plus_1`'s depth (the headline) or its characterized failure.

- [ ] **Step 2: Correct `eml/reference.py` notes**

Replace each overstated note in `_EXP4_NEW` (e.g. `"Gate 2: needs -x"`, `"no hand construction <= 6 found"`) with the corrected framing, e.g.:

```python
    ReferenceEntry("neg_x",       lambda e: -e["x"],                       None,
                   notes="reachable but deep; reduces to x+1; true tree depth measured in Exp 5"),
```

Apply the analogous edit to `inv_x`, `x_plus_1`, `x_squared`, `sqrt_x`, `exp_neg_x`. Leave `depth_estimate=None` unless Exp 5 returned a verified depth — if it did, set it to that integer.

- [ ] **Step 3: Update `FUTURE.md`**

Append a `## Surfaced during Experiment 5` section with: the measured `x+1` depth (or branch-cut-limited failure), the Goal-B leverage figure, any cascade targets still missing and whether that's branch-cut vs genuine, and whether Gate 2 forced the TEXT migration.

- [ ] **Step 4: Run the full suite**

Run: `python3 -m pytest -q`
Expected: all pass (existing 72 + new Exp 5 tests).

- [ ] **Step 5: Commit**

```bash
git add eml/reference.py FUTURE.md experiments/exp5_summary.json experiments/exp5_discovery_log.json experiments/exp5_run.log registry.db
git commit -m "Exp5: run inverse search; correct reference notes; FUTURE.md"
```

---

## Self-Review (completed by plan author)

**Spec coverage:** Gate 1 → Task 3; Gate 2 → Task 4; inverse core → Tasks 1–2; `set_name` → Task 5; driver/Goal-B/discovery log/noise control → Task 6; reference-note corrections + FUTURE.md → Task 7. Checks 1 (round-trip)→T1; 2 (Gate 1)→T3; 3 (soundness, `verify_construction`)→T2/T6; 4 (keystone)→T7 run; 5 (cascade)→T7 run; 6 (Goal-B)→T6; 7 (noise)→T6; 8 (int64)→T4 + existing mint guard; 9 (idempotency)→deterministic solver + existing idempotent mint. All covered.

**Placeholder scan:** No TBD/TODO. The one inline `__import__` shortcut in Task 6 is explicitly flagged with cleanup instructions, and all code blocks are complete and runnable after that trivial substitution.

**Type consistency:** `raw_sig_of_tree`/`raw_sig_of_callable` return `RawSig|None`; `round_key` maps `RawSig`→`Signature`; `Solver.solve` returns `Found|None`; `iterative_deepening` returns `(Found|None, int|None, float, float)`; `verify_construction` returns `(bool, float|str)`. `build_atoms`→`list[_Atom]`, `build_oracle`→`dict[Signature, Node]`. Names consistent across tasks.

**Known risk surfaced for executor:** if Gate 1 (Task 3) fails to find `x_minus_1` at depth 4, STOP — likely causes in priority order: (a) `ln(x)` not in atoms (it is named, so should be), (b) 12-digit key mismatch between `round_key` and stored `signature` floats, (c) inversion branch mismatch. Debug before proceeding (spec working-agreement rule 9: sound before deep).
