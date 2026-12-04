"""Meet-in-the-middle construction search over a library of EML classes,
indexed by internal-node count (the paper's K = 2*internals + 1).

Given a target T, ``eml(A, B) = T`` determines one child from the other:

    fix A:  log(B) = exp(A) - T      -> look up the library keyed by log(sig)
    fix B:  exp(A) = T + log(B)      -> look up the library keyed by exp(sig)

Keying on ``log``/``exp`` of stored signatures, instead of inverting through a
principal log, matches the evaluator's own branch exactly, so no 2*pi*i
solutions are lost.  One level covers every tree whose two children are both
in the library; two levels add trees ``eml(s, eml(A, B))`` / ``eml(eml(A, B), s)``
with ``s`` small.  Hash hits are pre-filtered at the float probes and must then
pass ``strict_verify``.

The library is read-only with respect to the registry: augmenting it with
verified gadgets is an in-memory operation and mints nothing.
"""
from __future__ import annotations

import cmath
import json
import sqlite3
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from eml.canonical import deserialize
from eml.domain import DomainReport, classify
from eml.inverse_search import raw_sig_of_tree
from eml.numeric import eval_tree
from eml.signature import PROBES
from eml.strict_verify import MpFn, strict_verify
from eml.tree import EML, Leaf, LEAF_IDS, Node, depth, internal_count, pretty

QUANT = 1e6          # hash grid: 1e-6 absolute
MAX_ABS = 1e9        # values beyond this are not hashed
FLOAT_TOL = 1e-8     # cheap pre-filter before the 50-digit gate

_FNV = np.uint64(0x100000001B3)


def _hash(v: np.ndarray) -> np.ndarray:
    """(..., P) complex -> int64 key; -1 marks unhashable rows."""
    with np.errstate(all="ignore"):
        re, im = np.round(v.real * QUANT), np.round(v.imag * QUANT)
        ok = (np.isfinite(re).all(-1) & np.isfinite(im).all(-1)
              & (np.abs(v) < MAX_ABS).all(-1))
        re = np.where(ok[..., None], re, 0).astype(np.int64).astype(np.uint64)
        im = np.where(ok[..., None], im, 0).astype(np.int64).astype(np.uint64)
        h = np.zeros(v.shape[:-1], dtype=np.uint64)
        for p in range(v.shape[-1]):
            h = (h ^ re[..., p]) * _FNV
            h = (h ^ im[..., p]) * _FNV
    h = h.view(np.int64)
    return np.where(ok & (h != -1), h, -1)


class _Table:
    def __init__(self, values: np.ndarray):
        h = _hash(values)
        order = np.argsort(h, kind="stable")
        self.keys, self.rows = h[order], order

    def lookup(self, queries: np.ndarray):
        """Return (query_index, row) for every query whose key is present."""
        h = _hash(queries)
        i = np.minimum(np.searchsorted(self.keys, h), len(self.keys) - 1)
        hit = (self.keys[i] == h) & (h != -1)
        q = np.nonzero(hit)[0]
        return q, self.rows[i[hit]]


@dataclass
class Library:
    sigs: np.ndarray                 # (N, P) complex at eml.signature.PROBES
    internals: np.ndarray            # (N,) int
    _trees: list                     # Node or serialized bytes (lazy)
    complete_up_to: int = 0          # every class with <= this many internals present
    _tables: dict = field(default_factory=dict, repr=False)

    @classmethod
    def from_registry(cls, db: str | Path, complete_up_to: int = 6) -> "Library":
        uri = f"file:{Path(db).resolve()}?mode=ro"
        rows = sqlite3.connect(uri, uri=True).execute(
            "SELECT canonical_bytes, signature_json, node_count FROM tokens").fetchall()
        sigs = np.array([[complex(r, i) for r, i in json.loads(s)] for _, s, _ in rows])
        internals = np.array([(nc - 1) // 2 for *_, nc in rows])
        return cls(sigs, internals, [r[0] for r in rows], complete_up_to)

    def __len__(self) -> int:
        return len(self.internals)

    def tree(self, i: int) -> Node:
        t = self._trees[i]
        if isinstance(t, (bytes, memoryview)):
            t = self._trees[i] = deserialize(bytes(t))
        return t

    def add(self, tree: Node) -> bool:
        """Add a verified construction (in memory only)."""
        raw = raw_sig_of_tree(tree)
        if raw is None:
            return False
        self.sigs = np.vstack([self.sigs, np.array(raw)[None, :]])
        self.internals = np.append(self.internals, internal_count(tree))
        self._trees.append(tree)
        self._tables.clear()
        return True

    def table(self, kind: str) -> _Table:
        if kind not in self._tables:
            with np.errstate(all="ignore"):
                f = {"val": lambda s: s, "log": np.log, "exp": np.exp,
                     "expexp": lambda s: np.exp(np.exp(s))}[kind]
                self._tables[kind] = _Table(f(self.sigs))
        return self._tables[kind]


@dataclass
class SearchResult:
    tree: Node | None
    internals: int | None
    depth: int | None
    hash_hits: int
    float_passed: int
    strict_rejected: dict
    seconds: float
    # No tree with fewer internals exists, *if* the library really holds every
    # class up to ``complete_up_to`` internals.  The Exp 4 registry truncates
    # constants (max_const_depth=3) and prunes lossily, so treat this as a
    # search bound, not a theorem.
    exhaustive_below: int
    domain: DomainReport | None = None
    # Right formula on the wrong branch somewhere: candidates for expansion.
    branch_flags: list = field(default_factory=list)
    # Verified but not global, skipped because want_global=True.
    nonglobal: list = field(default_factory=list)


def _one_level(lib: Library, T: np.ndarray):
    """Candidates (A, B) with eml(A, B) = T, as arrays (cost, left, right)."""
    with np.errstate(all="ignore"):
        qa, rb = lib.table("log").lookup(np.exp(lib.sigs) - T)
        qb, ra = lib.table("exp").lookup(T + np.log(lib.sigs))
    left = np.concatenate([qa, ra])
    right = np.concatenate([rb, qb])
    return lib.internals[left] + lib.internals[right] + 1, left, right


def _one_level_exp(lib: Library, W: np.ndarray):
    """Candidates (A, B) with exp(eml(A, B)) = W, i.e. exp(e^A) / B = W."""
    with np.errstate(all="ignore"):
        qa, rb = lib.table("val").lookup(np.exp(np.exp(lib.sigs)) / W)
        qb, ra = lib.table("expexp").lookup(W * lib.sigs)
    left = np.concatenate([qa, ra])
    right = np.concatenate([rb, qb])
    return lib.internals[left] + lib.internals[right] + 1, left, right


def _candidates(lib: Library, T: np.ndarray, levels: int, small_max: int):
    """Yield (cost, builder) lazily in nondecreasing cost order."""
    parts = []
    _, direct = lib.table("val").lookup(T[None, :])   # T already in the library
    parts.append((lib.internals[direct], np.full_like(direct, 3), direct,
                  np.full_like(direct, -1), np.full_like(direct, -1)))
    c, l, r = _one_level(lib, T)
    parts.append((c, np.zeros_like(c), l, r, np.full_like(c, -1)))
    if levels >= 2:
        for s in np.nonzero(lib.internals <= small_max)[0]:
            with np.errstate(all="ignore"):
                V = np.exp(lib.sigs[s]) - T          # T = eml(s, R): log R = V
                if np.all(np.abs(V.imag) < np.pi):
                    c, l, r = _one_level(lib, np.exp(V))
                    parts.append((c + lib.internals[s] + 1, np.ones_like(c), l, r, np.full_like(c, s)))
                W = T + np.log(lib.sigs[s])          # T = eml(L, s): exp L = W
                c, l, r = _one_level_exp(lib, W)
                parts.append((c + lib.internals[s] + 1, np.full_like(c, 2), l, r, np.full_like(c, s)))
    cost, shape, left, right, small = (np.concatenate(x) for x in zip(*parts))
    for k in np.argsort(cost, kind="stable"):
        yield int(cost[k]), int(shape[k]), int(left[k]), int(right[k]), int(small[k])


def _build(lib: Library, shape: int, left: int, right: int, small: int) -> Node:
    if shape == 3:
        return lib.tree(left)
    inner = EML(lib.tree(left), lib.tree(right))
    if shape == 0:
        return inner
    if shape == 1:
        return EML(lib.tree(small), inner)
    return EML(inner, lib.tree(small))


_UNDERFLOW_FLOAT = 1e-250


def _eval_guarded(node: Node, env: dict) -> complex:
    """Float evaluation that refuses underflowed exponentials.

    ``exp(-huge)`` rounds to 0.0 and fakes the impossible ``exp(a) = 0``; such
    trees would only be rejected later by the 50-digit gate.
    """
    if isinstance(node, EML):
        ea = cmath.exp(_eval_guarded(node.left, env))
        if abs(ea) < _UNDERFLOW_FLOAT:
            raise ValueError("exp underflow")
        return ea - cmath.log(_eval_guarded(node.right, env))
    return eval_tree(node, env)


def _float_close(tree: Node, T: np.ndarray) -> bool:
    try:
        got = np.array([_eval_guarded(tree, env) for env in PROBES])
    except (OverflowError, ValueError, ZeroDivisionError):
        return False
    return bool(np.all(np.isfinite(got)) and np.max(np.abs(got - T)) <= FLOAT_TOL * (1 + np.max(np.abs(T))))


def search(lib: Library, target: np.ndarray, fn: MpFn, *, levels: int = 2,
           small_max: int = 3, max_strict: int = 3000,
           want_global: bool = False, max_nonglobal: int = 5000) -> SearchResult:
    """Cheapest construction of ``target`` that passes the 50-digit gate.

    With ``want_global``, verified trees with a reachable variable branch cut
    are recorded in ``nonglobal`` and the search continues.
    """
    t0 = time.monotonic()
    T = np.asarray(target, dtype=complex)
    hits = passed = 0
    rejected: dict[str, int] = {}
    flags: list = []
    nonglobal: list = []
    n_nonglobal = 0

    def done(tree, cost, bound, dom=None):
        return SearchResult(tree, cost, depth(tree) if tree is not None else None, hits,
                            passed, rejected, time.monotonic() - t0, bound, dom, flags,
                            nonglobal)

    for cost, shape, left, right, small in _candidates(lib, T, levels, small_max):
        hits += 1
        tree = _build(lib, shape, left, right, small)
        if not _float_close(tree, T):
            continue
        passed += 1
        res = strict_verify(tree, fn)
        if res.ok:
            dom = classify(tree)
            if want_global and not dom.is_global:
                n_nonglobal += 1
                if len(nonglobal) < 20:
                    nonglobal.append({"internals": cost, "tree": pretty(tree),
                                      "domain": dom.describe()})
            else:
                bound = cost if not nonglobal else nonglobal[0]["internals"]
                return done(tree, cost, min(bound, lib.complete_up_to + 2), dom)
        elif res.reason == "branch":
            flags.append({"internals": cost, "tree": pretty(tree), "branch_ks": list(res.branch_ks)})
        else:
            key = res.reason.split(" ")[0]
            rejected[key] = rejected.get(key, 0) + 1
        if sum(rejected.values()) + len(flags) >= max_strict or n_nonglobal >= max_nonglobal:
            return done(None, None, min(cost, lib.complete_up_to + 2))
    # One level over a library complete to c internals covers every tree of
    # <= c + 1 internals, so absence there is exhaustive for that shape space.
    return done(None, None, lib.complete_up_to + 2)


def substitute(tree: Node, var: str, repl: Node) -> Node:
    if isinstance(tree, EML):
        return EML(substitute(tree.left, var, repl), substitute(tree.right, var, repl))
    return repl if tree.id == LEAF_IDS[var] else tree


def x_leaf() -> Leaf:
    return Leaf(LEAF_IDS["x"])
