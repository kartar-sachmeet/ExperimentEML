"""Universal-covering ("spiral staircase") semantics for EML trees.

Lifts the punctured plane ``C*`` onto the Riemann surface of the logarithm
``C~* ~= R_{>0} x R ~= C``, stored in log-polar coordinates ``w = u + i*theta``
(size ``r = exp(u)``, unwrapped total angle ``theta``).

Because multiplication, division, ``exp`` and ``Log`` lift globally onto ``C~*``
while subtraction lives in the flat additive plane ``C``, values are two-sorted:

  * ``Sheet(w)`` -- a point ``(e^{Re w}, Im w)`` on the spiral staircase ``C~*``,
    with covering projection ``pi(Sheet(w)) = exp(w)`` and exact cut-free
    logarithm ``Log_R(Sheet(w)) = w``.
  * ``Flat(z)``  -- a point ``z`` in the flat additive plane ``C``, with
    ``pi(Flat(z)) = z`` and principal-branch logarithm ``Log_R(Flat(z)) = Log(z)``.

Pure exponentials ``eml(a, 1)`` stay on the staircase (``Sheet(pi(a))``), so the
canonical logarithm template ``L(x) = eml(1, eml(eml(1, x), 1))`` equals
``Log_R(x)`` globally on every sheet (including ``x = -1`` on floor 0, where
``B = eml(e - i*pi, 1)`` stays at ``Sheet(e - i*pi)`` instead of wrapping).

This module mirrors ``lean/EML/Covering.lean`` and provides:
  1. Scalar (``complex`` and arbitrary-precision ``mpmath``) covering evaluation
     with exact floor tracking ``K(w) = ceil((Im(w) - pi) / (2*pi))``.
  2. Continuous path-lifting (homotopy continuation) ``eval_covering_path`` so
     even additive subexpressions carry unwrapped phase along trajectories.
  3. Vectorized NumPy evaluation ``eval_covering_vec`` alongside ``eml.exact_eval``.
  4. Zero-rerun offline lawbook lifting (``classify_law_covering`` and
     ``lift_lawbook_jsonl``) to reclassify saved lawbooks without re-mining.
"""
from __future__ import annotations

import argparse
import cmath
import gzip
import json
import math
import random
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Mapping, Sequence

import numpy as np

from eml.tree import EML, LEAF_IDS, LEAF_SYMBOLS, Leaf, Node

TWO_PI = 2.0 * math.pi

SEMANTICS_FLAT = "flat"
SEMANTICS_STAIRCASE = "staircase"
VALID_SEMANTICS = frozenset({SEMANTICS_FLAT, SEMANTICS_STAIRCASE})


def _is_one_leaf(node: Node) -> bool:
    return isinstance(node, Leaf) and node.id == 0


def _is_i_leaf(node: Node) -> bool:
    return isinstance(node, Leaf) and node.id == 8


def _is_var_leaf(node: Node) -> bool:
    return isinstance(node, Leaf) and 1 <= node.id <= 3


@dataclass(frozen=True)
class LogSite:
    """Static classification of a single ``Log`` site ``b`` inside ``EML(a, b)``.

    Under universal-covering (staircase) semantics ``Tree.evalR``:
      * ``sort == "sheet"``: ``b`` evaluates to ``Lifted.sheet w``, where
        ``Log_R(sheet w) = w`` is exact and cut-free — **no branch guard needed**.
      * ``sort == "flat"``: ``b`` may evaluate to ``Lifted.flat z``, where
        ``Log_R(flat z) = Complex.log z`` uses the principal branch — **guards
        (definedness / off-cut / accidental-zero) are needed only here**.
    """

    node: Node
    parent: EML
    sort: str                  # "sheet" | "flat"
    kind: str                  # "sheet_exp" | "sheet_i" | "sheet_var" | "flat_var" | "flat_additive"
    needs_guard: bool          # True iff sort == "flat"
    may_hit_sheet_zero: bool   # True iff flat_additive whose right child can evaluate to Sheet(0)


def infer_tree_sort(tree: Node, var_sorts: Mapping[str, str] | None = None) -> str:
    """Static covering sort (``"sheet"`` or ``"flat"``) of ``tree`` under ``Tree.evalR``.

    * ``1`` -> ``"sheet"`` (``Sheet(0)``)
    * ``i`` -> ``"sheet"`` (``Sheet(i*pi/2)``)
    * variable ``v`` -> ``"sheet"`` if ``var_sorts[v] == "sheet"`` else ``"flat"``
    * ``EML(a, 1)`` -> ``"sheet"`` (pure exponential ``Sheet(a.proj)``)
    * ``EML(a, b)`` with ``b != 1`` -> ``"flat"`` (additive subtraction; may only
      become ``Sheet`` at accidental zeros where ``b == Sheet(0)``).
    """
    if _is_one_leaf(tree) or _is_i_leaf(tree):
        return "sheet"
    if _is_var_leaf(tree):
        sym = LEAF_SYMBOLS[tree.id]
        if var_sorts is not None and var_sorts.get(sym) == "sheet":
            return "sheet"
        return "flat"
    if isinstance(tree, EML) and _is_one_leaf(tree.right):
        return "sheet"
    return "flat"


def classify_log_sites(
    tree: Node,
    var_sorts: Mapping[str, str] | None = None,
) -> list[LogSite]:
    """Classify every non-trivial ``Log`` site ``b`` (``b != 1``) in ``tree`` as Sheet or Flat.

    Returned in post-order (innermost sites first).
    """
    sites: list[LogSite] = []

    def rec(n: Node) -> None:
        if not isinstance(n, EML):
            return
        rec(n.left)
        rec(n.right)
        b = n.right
        if _is_one_leaf(b):
            return
        if _is_i_leaf(b):
            sites.append(LogSite(b, n, "sheet", "sheet_i", False, False))
        elif isinstance(b, EML) and _is_one_leaf(b.right):
            sites.append(LogSite(b, n, "sheet", "sheet_exp", False, False))
        elif _is_var_leaf(b):
            sym = LEAF_SYMBOLS[b.id]
            if var_sorts is not None and var_sorts.get(sym) == "sheet":
                sites.append(LogSite(b, n, "sheet", "sheet_var", False, False))
            else:
                sites.append(LogSite(b, n, "flat", "flat_var", True, False))
        else:
            assert isinstance(b, EML)
            br = b.right
            may_zero = (
                (isinstance(br, EML) and _is_one_leaf(br.right))
                or _is_var_leaf(br)
            )
            sites.append(LogSite(b, n, "flat", "flat_additive", True, may_zero))

    rec(tree)
    return sites


def sheet_log_sites(
    tree: Node,
    var_sorts: Mapping[str, str] | None = None,
) -> list[LogSite]:
    """All cut-free ``Sheet`` Log sites in ``tree`` (no branch guards needed)."""
    return [s for s in classify_log_sites(tree, var_sorts=var_sorts) if s.sort == "sheet"]


def flat_log_sites(
    tree: Node,
    var_sorts: Mapping[str, str] | None = None,
) -> list[LogSite]:
    """All ``Flat`` Log sites in ``tree`` (the only sites where guards can be needed)."""
    return [s for s in classify_log_sites(tree, var_sorts=var_sorts) if s.sort == "flat"]


def summarize_law_log_sites(
    lhs: Node,
    rhs: Node,
    var_sorts: Mapping[str, str] | None = None,
) -> dict[str, object]:
    """Summarize Sheet vs Flat Log sites across a candidate law ``lhs = rhs``.

    In staircase semantics (``Tree.evalR``):
      * ``sheet_sites`` never need branch guards (``Log_R(Sheet w) = w``).
      * ``flat_additive`` sites that occur with identical syntactic multiplicity
        on both sides cancel algebraically without opening ``Complex.log``.
      * ``unmatched_flat_additive_sites`` are the only additive sites whose
        principal-branch ``Complex.log`` (or accidental ``Sheet(0)`` branch)
        cannot cancel syntactically and therefore require explicit Flat-site
        guards.
    """
    ls = classify_log_sites(lhs, var_sorts=var_sorts)
    rs = classify_log_sites(rhs, var_sorts=var_sorts)
    all_sites = ls + rs
    l_add = Counter(s.node for s in ls if s.kind == "flat_additive")
    r_add = Counter(s.node for s in rs if s.kind == "flat_additive")
    unmatched_nodes = list((l_add - r_add).elements()) + list((r_add - l_add).elements())
    unmatched_set = set(unmatched_nodes)
    unmatched_sites = tuple(s for s in all_sites if s.kind == "flat_additive" and s.node in unmatched_set)
    accidental_zero_sites = tuple(s for s in unmatched_sites if s.may_hit_sheet_zero)
    return {
        "lhs_sites": tuple(ls),
        "rhs_sites": tuple(rs),
        "total_log_sites": len(all_sites),
        "sheet_log_sites": sum(1 for s in all_sites if s.sort == "sheet"),
        "flat_log_sites": sum(1 for s in all_sites if s.sort == "flat"),
        "flat_var_sites": sum(1 for s in all_sites if s.kind == "flat_var"),
        "flat_additive_sites": sum(1 for s in all_sites if s.kind == "flat_additive"),
        "unmatched_flat_additive_sites": unmatched_sites,
        "accidental_sheet_zero_sites": accidental_zero_sites,
        "guards_needed_at_flat_sites": len(unmatched_sites) > 0,
        "lhs_output_sort": infer_tree_sort(lhs, var_sorts=var_sorts),
        "rhs_output_sort": infer_tree_sort(rhs, var_sorts=var_sorts),
    }


def unwinding_floor(theta: float) -> int:
    """Corless-Jeffrey unwinding floor ``K(w) = ceil((theta - pi) / (2*pi))``.

    Floor ``0`` is the principal strip ``(-pi, pi]``.
    """
    return math.ceil((theta - math.pi) / TWO_PI)


@dataclass(frozen=True)
class Lifted:
    """Two-sorted value over ``pi : C~* -> C* -> C``.

    ``is_sheet=True`` stores log-polar ``w = u + i*theta`` on the spiral staircase;
    ``is_sheet=False`` stores a flat additive complex number ``z`` in ``C``.
    """

    val: complex
    is_sheet: bool

    @classmethod
    def sheet(cls, w: complex) -> "Lifted":
        return cls(complex(w), True)

    @classmethod
    def from_polar(cls, r: float, theta: float) -> "Lifted":
        if r <= 0:
            raise ValueError(f"staircase modulus must be > 0, got {r}")
        return cls(complex(math.log(r), float(theta)), True)

    @classmethod
    def flat(cls, z: complex) -> "Lifted":
        return cls(complex(z), False)

    @classmethod
    def section(cls, z: complex) -> "Lifted":
        """Principal section ``sigma : C* -> C~*`` landing on floor 0."""
        z = complex(z)
        if z == 0:
            raise ZeroDivisionError("principal section undefined at 0")
        return cls(cmath.log(z), True)

    def proj(self) -> complex:
        """Covering projection ``pi : Lifted -> C``."""
        if self.is_sheet:
            return cmath.exp(self.val)
        return self.val

    def log(self) -> complex:
        """Cut-free staircase ``Log`` on ``Sheet``; principal ``Log`` on ``Flat``."""
        if self.is_sheet:
            return self.val
        if self.val == 0:
            raise ZeroDivisionError("log(0)")
        return cmath.log(self.val)

    def exp(self) -> "Lifted":
        """Lifted exponential: lands directly on the staircase at ``pi(self)``."""
        return Lifted.sheet(self.proj())

    def deck(self, k: int) -> "Lifted":
        """Deck-group action ``k in Z``: climbs ``k`` floors (``theta += 2*pi*k``)."""
        if self.is_sheet:
            return Lifted.sheet(self.val + 1j * (TWO_PI * int(k)))
        return self

    def floor(self) -> int:
        """Unwinding floor ``K`` (0 on the principal strip ``(-pi, pi]``)."""
        if self.is_sheet:
            return unwinding_floor(self.val.imag)
        return 0

    def polar(self) -> tuple[float, float]:
        """Return ``(size, total_angle)``; unwrapped for ``Sheet``, principal for ``Flat``."""
        if self.is_sheet:
            return (math.exp(self.val.real), self.val.imag)
        return (abs(self.val), cmath.phase(self.val))

    def mul(self, other: "Lifted") -> "Lifted":
        """Global staircase multiplication with zero cocycle defect."""
        return Lifted.sheet(self.log() + other.log())

    def inv(self) -> "Lifted":
        """Global staircase inverse ``(r, theta)^(-1) = (1/r, -theta)``."""
        return Lifted.sheet(-self.log())


ONE = Lifted.sheet(0j)


def eml_r(a: Lifted, b: Lifted, *, zero_tol: float = 0.0) -> tuple[Lifted, bool]:
    """Lifted EML operator matching ``lean/EML/Covering.lean``.

    Returns ``(result, used_flat_log)``, where ``used_flat_log`` is True iff
    ``b`` was a ``Flat`` additive value entering ``Log`` (the sole possible site
    of a branch cut in the two-sorted semantics).
    """
    ap = a.proj()
    if b.is_sheet:
        if abs(b.val) <= zero_tol:
            return Lifted.sheet(ap), False
        return Lifted.flat(cmath.exp(ap) - b.val), False
    return Lifted.flat(cmath.exp(ap) - b.log()), True


# ------------------------------------------------------------------ Tree parser

def parse_prefix(spec: str) -> Node:
    """Parse prefix notation used in ``corpus/laws.jsonl.gz`` (e.g. ``'E 1 E E 1 x 1'``)."""
    tokens = spec.strip().split()
    if not tokens:
        raise ValueError("empty prefix tree")
    idx = 0

    def rec() -> Node:
        nonlocal idx
        if idx >= len(tokens):
            raise ValueError(f"truncated prefix tree: {spec!r}")
        tok = tokens[idx]
        idx += 1
        if tok == "E":
            left = rec()
            right = rec()
            return EML(left, right)
        if tok not in LEAF_IDS:
            raise ValueError(f"unknown token {tok!r} in {spec!r}")
        return Leaf(LEAF_IDS[tok])

    tree = rec()
    if idx != len(tokens):
        raise ValueError(f"trailing tokens in prefix tree: {spec!r}")
    return tree


def to_prefix(tree: Node) -> str:
    """Serialize a ``Node`` back to space-separated prefix notation."""
    if isinstance(tree, Leaf):
        return LEAF_SYMBOLS[tree.id]
    return f"E {to_prefix(tree.left)} {to_prefix(tree.right)}"


# ------------------------------------------------------------------ Scalar evaluation

@dataclass(frozen=True)
class CoveringTrace:
    """Evaluation result plus exact diagnostic counts of staircase vs flat-cut sites."""

    value: Lifted
    sheet_logs: int
    flat_logs: int
    max_abs_floor: int


def _coerce_lifted(v: Lifted | complex | float | int) -> Lifted:
    if isinstance(v, Lifted):
        return v
    return Lifted.flat(complex(v))


def eval_covering(
    tree: Node,
    env: Mapping[str, Lifted | complex | float | int],
    *,
    zero_tol: float = 0.0,
) -> CoveringTrace:
    """Evaluate ``tree`` in the two-sorted Riemann-surface covering semantics."""
    memo: dict[int, Lifted] = {}
    sheet_logs = 0
    flat_logs = 0
    max_floor = 0

    stack: list[tuple[Node, bool]] = [(tree, False)]
    while stack:
        node, ready = stack.pop()
        nid = id(node)
        if nid in memo:
            continue
        if isinstance(node, Leaf):
            sym = LEAF_SYMBOLS[node.id]
            if sym == "1":
                memo[nid] = ONE
            elif sym == "i":
                memo[nid] = Lifted.sheet(1j * (math.pi / 2.0))
            else:
                if sym not in env:
                    raise KeyError(f"missing variable {sym!r} in environment")
                memo[nid] = _coerce_lifted(env[sym])
            continue
        if not ready:
            stack.append((node, True))
            stack.append((node.right, False))
            stack.append((node.left, False))
            continue
        lv = memo[id(node.left)]
        rv = memo[id(node.right)]
        if rv.is_sheet:
            if abs(rv.val) > zero_tol:
                sheet_logs += 1
                max_floor = max(max_floor, abs(rv.floor()))
        else:
            flat_logs += 1
        res, _ = eml_r(lv, rv, zero_tol=zero_tol)
        if res.is_sheet:
            max_floor = max(max_floor, abs(res.floor()))
        memo[nid] = res

    return CoveringTrace(memo[id(tree)], sheet_logs, flat_logs, max_floor)


def eval_covering_mp(
    tree: Node,
    env: Mapping[str, tuple[object, bool] | complex | float | int],
    *,
    dps: int = 50,
) -> tuple[object, bool]:
    """Arbitrary-precision ``mpmath`` evaluator for the two-sorted covering semantics.

    Returns ``(mp.mpc_val, is_sheet)``.
    """
    import mpmath as mp

    with mp.workdps(dps):
        memo: dict[int, tuple[mp.mpc, bool]] = {}
        stack: list[tuple[Node, bool]] = [(tree, False)]
        while stack:
            node, ready = stack.pop()
            nid = id(node)
            if nid in memo:
                continue
            if isinstance(node, Leaf):
                sym = LEAF_SYMBOLS[node.id]
                if sym == "1":
                    memo[nid] = (mp.mpc(0), True)
                elif sym == "i":
                    memo[nid] = (mp.mpc(0, mp.pi / 2), True)
                else:
                    raw = env[sym]
                    if isinstance(raw, Lifted):
                        memo[nid] = (mp.mpc(raw.val), raw.is_sheet)
                    elif isinstance(raw, tuple) and len(raw) == 2 and isinstance(raw[1], bool):
                        memo[nid] = (mp.mpc(raw[0]), raw[1])
                    else:
                        memo[nid] = (mp.mpc(raw), False)
                continue
            if not ready:
                stack.append((node, True))
                stack.append((node.right, False))
                stack.append((node.left, False))
                continue
            lv, l_sheet = memo[id(node.left)]
            rv, r_sheet = memo[id(node.right)]
            ap = mp.exp(lv) if l_sheet else lv
            if r_sheet:
                if rv == 0:
                    memo[nid] = (ap, True)
                else:
                    memo[nid] = (mp.exp(ap) - rv, False)
            else:
                if rv == 0:
                    raise ZeroDivisionError("log(0)")
                memo[nid] = (mp.exp(ap) - mp.log(rv), False)
        return memo[id(tree)]


# ------------------------------------------------------------------ Path lifting

def eval_covering_path(
    tree: Node,
    path_envs: Sequence[Mapping[str, Lifted | complex | float | int]],
) -> list[Lifted]:
    """Analytic continuation (homotopy lifting) of ``tree`` along a discrete path.

    On ``Sheet`` nodes, ``Log`` is already exact and cut-free. On ``Flat`` nodes
    fed into ``Log``, each step unwraps the phase increment
    ``dtheta = arg(z_t / z_{t-1}) in (-pi, pi]`` relative to the previous step,
    eliminating branch jumps even across additive subexpressions as long as the
    path avoids 0 and step phase increments stay below ``pi``.
    """
    prev_flat_log: dict[int, complex] = {}
    outputs: list[Lifted] = []

    for env in path_envs:
        memo: dict[int, Lifted] = {}
        stack: list[tuple[Node, bool]] = [(tree, False)]
        while stack:
            node, ready = stack.pop()
            nid = id(node)
            if nid in memo:
                continue
            if isinstance(node, Leaf):
                sym = LEAF_SYMBOLS[node.id]
                if sym == "1":
                    memo[nid] = ONE
                elif sym == "i":
                    memo[nid] = Lifted.sheet(1j * (math.pi / 2.0))
                else:
                    memo[nid] = _coerce_lifted(env[sym])
                continue
            if not ready:
                stack.append((node, True))
                stack.append((node.right, False))
                stack.append((node.left, False))
                continue
            lv = memo[id(node.left)]
            rv = memo[id(node.right)]
            ap = lv.proj()
            if rv.is_sheet:
                if rv.val == 0:
                    memo[nid] = Lifted.sheet(ap)
                else:
                    memo[nid] = Lifted.flat(cmath.exp(ap) - rv.val)
            else:
                z = rv.val
                if z == 0:
                    raise ZeroDivisionError("path hit logarithm singularity at 0")
                rid = id(node.right)
                if rid not in prev_flat_log:
                    w = cmath.log(z)
                else:
                    w_prev = prev_flat_log[rid]
                    # Unwrap relative to previous angle on the path
                    z_prev = cmath.exp(w_prev)
                    dtheta = cmath.phase(z / z_prev)
                    w = complex(math.log(abs(z)), w_prev.imag + dtheta)
                prev_flat_log[rid] = w
                memo[nid] = Lifted.flat(cmath.exp(ap) - w)
        outputs.append(memo[id(tree)])
    return outputs


# ------------------------------------------------------------------ Vectorized NumPy kernel

def eval_covering_vec(
    tree: Node,
    env: Mapping[str, tuple[np.ndarray, np.ndarray]],
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Vectorized covering evaluator complementary to ``eml.exact_eval``.

    ``env[name]`` is ``(val_complex_array, is_sheet_bool_array)``.
    Returns ``(val_complex, is_sheet_bool, used_flat_log_bool)``.
    """
    sample = next(iter(env.values()))[0]
    shape = np.asarray(sample).shape
    memo: dict[int, tuple[np.ndarray, np.ndarray]] = {}
    flat_cut = np.zeros(shape, dtype=bool)

    stack: list[tuple[Node, bool]] = [(tree, False)]
    while stack:
        node, ready = stack.pop()
        nid = id(node)
        if nid in memo:
            continue
        if isinstance(node, Leaf):
            sym = LEAF_SYMBOLS[node.id]
            if sym == "1":
                memo[nid] = (np.zeros(shape, dtype=np.complex128), np.ones(shape, dtype=bool))
            elif sym == "i":
                memo[nid] = (
                    np.full(shape, 1j * (math.pi / 2.0), dtype=np.complex128),
                    np.ones(shape, dtype=bool),
                )
            else:
                v, sh = env[sym]
                memo[nid] = (np.asarray(v, dtype=np.complex128), np.asarray(sh, dtype=bool))
            continue
        if not ready:
            stack.append((node, True))
            stack.append((node.right, False))
            stack.append((node.left, False))
            continue
        lv, l_sh = memo[id(node.left)]
        rv, r_sh = memo[id(node.right)]
        with np.errstate(all="ignore"):
            ap = np.where(l_sh, np.exp(lv), lv)
            is_one = r_sh & (rv == 0)
            flat_cut |= ~r_sh
            r_log = np.where(r_sh, rv, np.log(rv))
            out_sh = is_one
            out_v = np.where(is_one, ap, np.exp(ap) - r_log)
        memo[nid] = (out_v, out_sh)

    v, sh = memo[id(tree)]
    return v, sh, flat_cut


# ------------------------------------------------------------------ Zero-rerun offline lawbook lifter

# Multi-sheet probes: includes negative reals on floor 0 (+pi) and floor -1 (-pi),
# non-zero floors (|Im| > 3*pi), and general off-cut complex points.
_MULTI_SHEET_PROBES: list[dict[str, Lifted]] = [
    # Floor 0 off-cut generic
    {"x": Lifted.sheet(0.31 + 0.77j), "y": Lifted.sheet(-0.42 + 1.19j), "z": Lifted.sheet(0.18 - 0.91j)},
    {"x": Lifted.sheet(-0.55 - 1.43j), "y": Lifted.sheet(0.62 - 0.68j), "z": Lifted.sheet(-0.27 + 2.04j)},
    # Exact negative real axis: floor 0 (+pi) and floor -1 (-pi)
    {"x": Lifted.sheet(0.25 + math.pi * 1j), "y": Lifted.sheet(-0.35 + math.pi * 1j), "z": Lifted.sheet(0.10 - math.pi * 1j)},
    {"x": Lifted.sheet(0.0 + math.pi * 1j), "y": Lifted.sheet(0.40 - math.pi * 1j), "z": Lifted.sheet(-0.20 + math.pi * 1j)},
    # Higher & lower floors (|Im| > pi, up to +/- 3*pi..5*pi)
    {"x": Lifted.sheet(0.19 + (TWO_PI + 0.83) * 1j), "y": Lifted.sheet(-0.28 + (-TWO_PI - 1.11) * 1j), "z": Lifted.sheet(0.33 + 3.7 * 1j)},
    {"x": Lifted.sheet(-0.41 + (-2 * TWO_PI + 0.52) * 1j), "y": Lifted.sheet(0.22 + (TWO_PI + 2.41) * 1j), "z": Lifted.sheet(-0.15 - 4.9 * 1j)},
    {"x": Lifted.sheet(0.51 + (3 * math.pi) * 1j), "y": Lifted.sheet(-0.14 - (3 * math.pi) * 1j), "z": Lifted.sheet(0.08 + (5 * math.pi) * 1j)},
    # Flat additive inputs (variables entering as Flat rather than Sheet)
    {"x": Lifted.flat(0.37 + 0.81j), "y": Lifted.flat(1.46 - 0.63j), "z": Lifted.flat(-0.88 + 1.91j)},
    {"x": Lifted.flat(-1.23 + 3.85j), "y": Lifted.flat(0.71 - 4.12j), "z": Lifted.flat(2.15 + 0.44j)},
    {"x": Lifted.flat(-1.0 + 0j), "y": Lifted.flat(-2.5 + 0j), "z": Lifted.flat(0.5 + 0j)},
]


def _close(a: complex, b: complex, rtol: float = 1e-7, atol: float = 1e-9) -> bool:
    if not (math.isfinite(a.real) and math.isfinite(a.imag) and math.isfinite(b.real) and math.isfinite(b.imag)):
        return False
    return abs(a - b) <= atol + rtol * max(abs(a), abs(b))


def classify_law_covering(
    lhs: Node,
    rhs: Node,
    *,
    flat_label: str | None = None,
    probes: Sequence[Mapping[str, Lifted]] = _MULTI_SHEET_PROBES,
) -> dict[str, object]:
    """Post-hoc classification of a saved law ``lhs = rhs`` under covering semantics.

    Zero re-mining required: evaluates the existing tree pair on multi-sheet probes
    (sheet inputs on floors -2..+2 including ``(-1, +pi)`` and ``(-1, -pi)``, plus
    flat inputs) and separates flat-plane branch-cut artifacts from genuine
    additive cuts or lower-dimensional strata.
    """
    valid = 0
    exact_proj = 0
    exact_sheet = 0
    mod2pi_shifts: list[int] = []
    flat_log_hits = 0
    sheet_log_hits = 0
    sheet_probe_valid = 0
    sheet_probe_exact = 0

    for idx, env in enumerate(probes):
        is_sheet_probe = all(v.is_sheet for v in env.values())
        try:
            lt = eval_covering(lhs, env)
            rt = eval_covering(rhs, env)
            lp = lt.value.proj()
            rp = rt.value.proj()
        except (OverflowError, ZeroDivisionError, ValueError):
            continue
        if not (math.isfinite(lp.real) and math.isfinite(lp.imag) and math.isfinite(rp.real) and math.isfinite(rp.imag)):
            continue
        if max(abs(lp), abs(rp)) > 1e12:
            continue

        valid += 1
        flat_log_hits += lt.flat_logs + rt.flat_logs
        sheet_log_hits += lt.sheet_logs + rt.sheet_logs
        if is_sheet_probe:
            sheet_probe_valid += 1

        proj_ok = _close(lp, rp)
        if proj_ok:
            exact_proj += 1
            if is_sheet_probe:
                sheet_probe_exact += 1
            if lt.value.is_sheet and rt.value.is_sheet and _close(lt.value.val, rt.value.val):
                exact_sheet += 1
            elif not lt.value.is_sheet and not rt.value.is_sheet:
                exact_sheet += 1
            mod2pi_shifts.append(0)
        else:
            diff = lp - rp
            if abs(diff.real) <= 1e-6 * max(1.0, abs(lp), abs(rp)):
                k_float = diff.imag / TWO_PI
                k_int = round(k_float)
                if abs(k_float - k_int) <= 1e-5:
                    mod2pi_shifts.append(k_int)

    all_exact = valid > 0 and exact_proj == valid
    sheet_exact = sheet_probe_valid > 0 and sheet_probe_exact == sheet_probe_valid
    all_mod2pi = valid > 0 and len(mod2pi_shifts) == valid
    const_shift = all_mod2pi and len(set(mod2pi_shifts)) == 1 and mod2pi_shifts[0] != 0

    if valid == 0:
        covering_class = "overflow_or_undefined"
    elif all_exact:
        covering_class = "flat_global" if flat_label == "global" else "staircase_lifted_global"
    elif sheet_exact:
        covering_class = "staircase_sheet_global"
    elif const_shift:
        covering_class = "staircase_constant_shift"
    elif all_mod2pi:
        covering_class = "genuine_additive_cut" if flat_log_hits > 0 else "sheet_dependent_mod2pi"
    else:
        covering_class = "domain_specific"

    return {
        "covering_class": covering_class,
        "valid_probes": valid,
        "exact_proj_probes": exact_proj,
        "exact_sheet_probes": exact_sheet,
        "sheet_probe_exact": sheet_probe_exact,
        "sheet_probe_valid": sheet_probe_valid,
        "flat_log_sites": flat_log_hits,
        "sheet_log_sites": sheet_log_hits,
        "shifts": sorted(set(mod2pi_shifts)) if all_mod2pi else None,
    }


def wide_probes(n: int, seed: int = 20261224) -> list[dict[str, Lifted]]:
    """``n`` seeded random probes: sheets on many floors, flat points, and ``k*pi`` rays.

    The ten hand-picked probes above are a fast filter only: they missed the cuts of
    ``lawi_932``, ``lawi_960`` and ``lawi_1156``.
    """
    rng = random.Random(seed)

    def draw(kind: int, s: float) -> Lifted:
        if kind == 0:
            return Lifted.sheet(complex(rng.uniform(-s, s), rng.uniform(-15.0, 15.0)))
        if kind == 1:
            return Lifted.flat(complex(rng.uniform(-2 * s, 2 * s), rng.uniform(-2 * s, 2 * s)))
        return Lifted.sheet(complex(rng.uniform(-s, s), rng.choice((-3, -1, 1, 3)) * math.pi))

    return [
        {v: draw(j % 3, (0.5, 1.2, 2.0)[j // 3 % 3]) for v in ("x", "y", "z")}
        for j in range(n)
    ]


def covering_counterexample(
    lhs: Node, rhs: Node, probes: Sequence[Mapping[str, Lifted]]
) -> dict[str, object] | None:
    """First probe where ``lhs`` and ``rhs`` differ, confirmed in high precision.

    A float mismatch may be cancellation, so it only counts once ``eval_covering_mp``
    reproduces it. ``None`` means no counterexample was found, which is not a proof.
    """
    import mpmath as mp

    for env in probes:
        try:
            lp = eval_covering(lhs, env).value.proj()
            rp = eval_covering(rhs, env).value.proj()
        except (OverflowError, ZeroDivisionError, ValueError):
            continue
        if not (cmath.isfinite(lp) and cmath.isfinite(rp)) or _close(lp, rp):
            continue
        dps = 350  # intermediates below the float overflow limit cancel exactly enough
        with mp.workdps(dps):
            (lv, ls), (rv, rs) = (eval_covering_mp(t, env, dps=dps) for t in (lhs, rhs))
            diff = (mp.exp(lv) if ls else lv) - (mp.exp(rv) if rs else rv)
            if abs(diff) <= mp.mpf(10) ** -20:
                continue
            shift = diff / (2j * mp.pi)
            k = int(mp.nint(shift.real))
            return {
                "env": {v: str(env[v]) for v in sorted(env)},
                "shift": k if abs(shift - k) < mp.mpf(10) ** -15 else None,
                "all_sheet": all(v.is_sheet for v in env.values()),
            }
    return None


def lift_lawbook_jsonl(path: Path, *, wide: int = 600) -> dict[str, object]:
    """Reclassify an entire saved ``laws.jsonl[.gz]`` lawbook offline with zero reruns.

    Laws that pass the ten fixed probes are then tested on ``wide`` random probes; a
    confirmed counterexample reclassifies them as ``wide_probe_counterexample``.
    """
    extra = wide_probes(wide)
    counterexamples: list[dict[str, object]] = []
    opener = gzip.open if path.suffix == ".gz" else open
    counts: Counter[str] = Counter()
    by_flat_label: dict[str, Counter[str]] = {}
    lifted_examples: list[dict[str, object]] = []
    cut_examples: list[dict[str, object]] = []
    total = 0

    with opener(path, "rt", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            total += 1
            lhs = parse_prefix(rec["lhs"])
            rhs = parse_prefix(rec["rhs"])
            flat_label = rec.get("label", "unknown")
            res = classify_law_covering(lhs, rhs, flat_label=flat_label)
            cls = str(res["covering_class"])
            if cls in ("flat_global", "staircase_lifted_global", "staircase_sheet_global"):
                tests = [e for e in extra if e["x"].is_sheet] if cls == "staircase_sheet_global" else extra
                cx = covering_counterexample(lhs, rhs, tests)
                if cx is not None:
                    counterexamples.append({
                        "name": rec.get("name"), "flat_label": flat_label, "fixed_probe_class": cls,
                        "lhs": rec["lhs"], "rhs": rec["rhs"], **cx,
                    })
                    cls = "wide_probe_counterexample"
            counts[cls] += 1
            by_flat_label.setdefault(flat_label, Counter())[cls] += 1
            if cls in ("staircase_lifted_global", "staircase_sheet_global") and len(lifted_examples) < 15:
                lifted_examples.append({
                    "name": rec.get("name"),
                    "flat_label": flat_label,
                    "flat_holds": rec.get("holds"),
                    "lean_status": rec.get("lean_status"),
                    "lhs": rec["lhs"],
                    "rhs": rec["rhs"],
                    "covering_class": cls,
                    "exact_proj": f"{res['exact_proj_probes']}/{res['valid_probes']}",
                    "sheet_exact": f"{res['sheet_probe_exact']}/{res['sheet_probe_valid']}",
                    "flat_log_sites": res["flat_log_sites"],
                    "sheet_log_sites": res["sheet_log_sites"],
                })
            elif cls == "genuine_additive_cut" and len(cut_examples) < 10:
                cut_examples.append({
                    "name": rec.get("name"),
                    "flat_label": flat_label,
                    "lhs": rec["lhs"],
                    "rhs": rec["rhs"],
                    "shifts": res["shifts"],
                    "flat_log_sites": res["flat_log_sites"],
                })

    return {
        "source": str(path),
        "total_laws": total,
        "covering_counts": dict(counts),
        "by_flat_label": {k: dict(v) for k, v in sorted(by_flat_label.items())},
        "lifted_examples": lifted_examples,
        "genuine_additive_cut_examples": cut_examples,
        "wide_probes_per_law": wide,
        "wide_probe_counterexamples": counterexamples,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lift-corpus", type=Path, default=Path("corpus/laws.jsonl.gz"))
    parser.add_argument("--out", type=Path, help="optional JSON output path")
    args = parser.parse_args(argv)
    report = lift_lawbook_jsonl(args.lift_corpus)
    text = json.dumps(report, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k not in ("lifted_examples", "genuine_additive_cut_examples")}, indent=2))
    print(f"Lifted examples captured: {len(report['lifted_examples'])}, genuine additive cuts: {len(report['genuine_additive_cut_examples'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
