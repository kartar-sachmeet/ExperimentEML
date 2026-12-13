"""Jumping-compiler bridge for ExperimentEML (adapted from `eml-chip/model/eml_compiler.py`).

Brings two core mechanisms from the EML jumping compiler into tree synthesis,
law canonicalization, and fast verification:

1. **Four-Space Conjugate Representations (`conjugate_space_features`):**
   Represents every probe value simultaneously across the four spaces that EML
   jumps between in a single gate:
     - linear:      `z`
     - exponential: `exp(z)`
     - logarithmic: `Log(z)`
     - harmonic:    `1 / z`
   giving neural tree decoders direct visibility into which conjugate space a
   target or subgoal naturally lives in.

2. **Fixed-Point DAG Canonicalization & Structural CSE (`optimize_eml_tree`,
   `dag_stats`, `dag_eval`):**
   Applies structural common-subexpression elimination (hash-consing) and
   exact kernel-certified EML cancellation rewrites (`exp(Log_u(x)) -> x`,
   canonical base normalization, and optional principal-strip `Log(exp(x)) -> x`)
   to fixed point in O(n) time.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from eml.exact_eval import leaf_k
from eml.lawlib import step as eml_step
from eml.tree import EML, Leaf, Node, internal_count

_ONE = Leaf(0)


# ------------------------------------------------------------------ DAG & CSE

@dataclass(frozen=True)
class DagStats:
    tree_internals: int
    dag_internals: int
    shared_subtrees: int
    compression_ratio: float


def dag_stats(node: Node) -> DagStats:
    """Measure structural CSE sharing (formula internals vs unique DAG internals)."""
    tree_n = internal_count(node)
    seen: set[Node] = set()
    stack = [node]
    while stack:
        u = stack.pop()
        if isinstance(u, EML) and u not in seen:
            seen.add(u)
            stack.append(u.left)
            stack.append(u.right)
    dag_n = len(seen)
    ratio = (tree_n / dag_n) if dag_n > 0 else 1.0
    return DagStats(
        tree_internals=tree_n,
        dag_internals=dag_n,
        shared_subtrees=max(0, tree_n - dag_n),
        compression_ratio=round(ratio, 3),
    )


def dag_eval(node: Node, x: np.ndarray, y: np.ndarray | None = None, z: np.ndarray | None = None):
    """Evaluate an EML tree via structural CSE DAG memoization (each unique subterm once)."""
    x = np.asarray(x, dtype=np.complex128)
    y_arr = np.zeros_like(x) if y is None else np.asarray(y, dtype=np.complex128)
    z_arr = np.zeros_like(x) if z is None else np.asarray(z, dtype=np.complex128)
    ones = np.ones_like(x)
    zero_k = np.zeros(x.shape, dtype=np.int8)
    false_m = np.zeros(x.shape, dtype=bool)
    leaf_cache = {
        0: (ones, zero_k, false_m, false_m),
        1: (x, leaf_k(x), false_m, false_m),
        2: (y_arr, leaf_k(y_arr), false_m, false_m),
        3: (z_arr, leaf_k(z_arr), false_m, false_m),
    }
    memo: dict[Node, tuple] = {}

    def walk(u: Node):
        res = memo.get(u)
        if res is not None:
            return res
        if isinstance(u, Leaf):
            res = leaf_cache[u.id]
        else:
            va, ka, ba, aa = walk(u.left)
            vb, kb, bb, ab = walk(u.right)
            res = eml_step(va, ka, ba, aa, vb, kb, bb, ab)
        memo[u] = res
        return res

    return walk(node)


# ------------------------------------------------------------------ Fixed-point algebraic optimizer

def _is_one(t: Node) -> bool:
    return isinstance(t, Leaf) and t.id == 0


def _match_exp_log_gadget(t: Node) -> tuple[Node, Node] | None:
    """Match ``eml(c, eml(eml(c, u), 1))`` (which equals ``Log(u)`` mod ``2*pi*i``).

    Returns ``(c, u)`` when matched, else ``None``.
    """
    if not isinstance(t, EML):
        return None
    c = t.left
    r = t.right
    if isinstance(r, EML) and _is_one(r.right) and isinstance(r.left, EML):
        if r.left.left == c:
            return c, r.left.right
    return None


def optimize_eml_tree(node: Node, *, assume_strip: bool = False, normalize_base: bool = True) -> Node:
    """Apply jumping-compiler exact EML cancellations to fixed point.

    Exact global rewrites (preserving semantics off zero log arguments):
      1. ``eml(eml(c, eml(eml(c, u), 1)), 1) -> u``  (``exp(Log_c(u)) = u``)
      2. When ``normalize_base=True``:
         ``eml(eml(c, eml(eml(c, u), 1)), b) -> eml(eml(1, eml(eml(1, u), 1)), b)``
         (replaces any base ``c`` with canonical base ``1`` inside ``exp(...)``).
      3. When ``assume_strip=True`` (``|Im(u)| < pi``):
         ``eml(1, eml(eml(1, eml(u, 1)), 1)) -> u``  (``Log(exp(u)) = u``).
    """
    cur = node
    for _ in range(16):
        changed = False
        memo: dict[Node, Node] = {}

        def rw(t: Node) -> Node:
            nonlocal changed
            hit = memo.get(t)
            if hit is not None:
                return hit
            if isinstance(t, Leaf):
                memo[t] = t
                return t
            a = rw(t.left)
            b = rw(t.right)
            res: Node = EML(a, b)

            # Rule 1: exp(Log_c(u)) = u globally (eml(eml(c, eml(eml(c, u), 1)), 1) -> u)
            if _is_one(b):
                m = _match_exp_log_gadget(a)
                if m is not None:
                    changed = True
                    res = m[1]
                    memo[t] = res
                    return res

            # Rule 2: canonicalize base inside exp(Log_c(u)) - Log(b)
            if normalize_base and not _is_one(b):
                m = _match_exp_log_gadget(a)
                if m is not None and not _is_one(m[0]):
                    changed = True
                    res = EML(EML(_ONE, EML(EML(_ONE, m[1]), _ONE)), b)
                    memo[t] = res
                    return res

            # Rule 3 (strip-guarded): Log_1(exp(u)) -> u
            if assume_strip:
                m = _match_exp_log_gadget(res)
                if m is not None and _is_one(m[0]):
                    u = m[1]
                    if isinstance(u, EML) and _is_one(u.right):
                        changed = True
                        res = u.left
                        memo[t] = res
                        return res

            memo[t] = res
            return res

        nxt = rw(cur)
        cur = nxt
        if not changed:
            break
    return cur


def analyze_law_jump_motifs(lhs: Node, rhs: Node) -> dict[str, Any]:
    """Inspect a candidate law with the jumping-compiler normalizer."""
    opt_l = optimize_eml_tree(lhs, assume_strip=False, normalize_base=True)
    opt_r = optimize_eml_tree(rhs, assume_strip=False, normalize_base=True)
    sl, sr = dag_stats(lhs), dag_stats(rhs)
    return {
        "lhs_tree_size": sl.tree_internals,
        "lhs_dag_size": sl.dag_internals,
        "rhs_tree_size": sr.tree_internals,
        "rhs_dag_size": sr.dag_internals,
        "lhs_reduced_by": sl.tree_internals - internal_count(opt_l),
        "rhs_reduced_by": sr.tree_internals - internal_count(opt_r),
        "equal_after_global_norm": opt_l == opt_r,
    }


# ------------------------------------------------------------------ Four-space conjugate features

def conjugate_space_features(vals: np.ndarray, abs_cap: float = 1e6) -> np.ndarray:
    """Project complex probe array ``vals`` of shape ``(..., P)`` into the four
    jumping-compiler conjugate spaces: ``(z, exp(z), Log(z), 1/z)``.

    Returns float32 array of shape ``(..., P, 8)`` with safe ``arcsinh`` scaling
    for ``(Re, Im)`` in each of the four spaces (zeroed where non-finite/huge).
    """
    z = np.asarray(vals, dtype=np.complex128)
    ok_z = np.isfinite(z) & (np.abs(z) < abs_cap)
    z_safe = np.where(ok_z, z, 0.0 + 0.0j)

    with np.errstate(all="ignore"):
        # Exponential space: exp(z)
        ok_exp = ok_z & (z_safe.real > -30.0) & (z_safe.real < 20.0)
        ez = np.where(ok_exp, np.exp(np.where(ok_exp, z_safe, 0.0)), 0.0 + 0.0j)
        ok_exp = ok_exp & np.isfinite(ez) & (np.abs(ez) < abs_cap)
        ez = np.where(ok_exp, ez, 0.0 + 0.0j)

        # Logarithmic space: Log(z)
        ok_log = ok_z & (np.abs(z_safe) > 1e-10)
        lz = np.where(ok_log, np.log(np.where(ok_log, z_safe, 1.0)), 0.0 + 0.0j)
        ok_log = ok_log & np.isfinite(lz) & (np.abs(lz) < abs_cap)
        lz = np.where(ok_log, lz, 0.0 + 0.0j)

        # Harmonic space: 1 / z
        ok_harm = ok_z & (np.abs(z_safe) > 1e-6)
        hz = np.where(ok_harm, 1.0 / np.where(ok_harm, z_safe, 1.0), 0.0 + 0.0j)
        ok_harm = ok_harm & np.isfinite(hz) & (np.abs(hz) < abs_cap)
        hz = np.where(ok_harm, hz, 0.0 + 0.0j)

    feats = np.stack(
        [
            np.arcsinh(z_safe.real),
            np.arcsinh(z_safe.imag),
            np.arcsinh(ez.real),
            np.arcsinh(ez.imag),
            np.arcsinh(lz.real),
            np.arcsinh(lz.imag),
            np.arcsinh(hz.real),
            np.arcsinh(hz.imag),
        ],
        axis=-1,
    )
    return np.nan_to_num(feats, nan=0.0, posinf=0.0, neginf=0.0).astype(np.float32)
