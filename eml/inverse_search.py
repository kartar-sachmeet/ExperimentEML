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
import resource
import sys
import time
from dataclasses import dataclass

from eml.numeric import eval_tree
from eml.signature import PROBES, ROUND_DIGITS
from eml.tree import EML, Leaf, Node
from eml.tree import depth as tree_depth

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

    def solve(self, target_raw: RawSig, budget: int) -> "Found | None":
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
