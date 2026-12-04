"""Gödel encoding of EML trees via Catalan-product Cantor pairing.

Two layers:

  1. shape_to_index: the bare tree shape (no leaf labels) maps recursively
     into the naturals via Cantor pairing on subtree shape indices.
        shape_to_index(Leaf)         = 0
        shape_to_index(EML(L, R))    = 1 + pair(s2i(L), s2i(R))

  2. leaf_assignment_int: walk the leaves left-to-right (DFS) and read the
     leaf IDs as base-8 digits, MSB first.

  godel(tree) = pair(leaf_assignment_int, shape_to_index(tree))

This is an injection from EML trees into the naturals. It is deterministic
(no FP, no Python iteration order), depends only on tree structure, and
recovers the original tree via godel_decode.

Sanity values:
  godel(Leaf(0))                       = 0
  godel(Leaf(1))                       = 1
  godel(EML(Leaf(0), Leaf(0)))         = 2
  godel(Leaf(7))                       = 28
"""
from __future__ import annotations

from math import isqrt

from eml.tree import EML, Leaf, NUM_LEAVES, Node


# ---- Cantor pairing --------------------------------------------------------

def pair(a: int, b: int) -> int:
    s = a + b
    return s * (s + 1) // 2 + b


def unpair(z: int) -> tuple[int, int]:
    w = (isqrt(8 * z + 1) - 1) // 2
    t = w * (w + 1) // 2
    b = z - t
    a = w - b
    return a, b


# ---- Shape encoding --------------------------------------------------------

def shape_to_index(node: Node) -> int:
    if isinstance(node, Leaf):
        return 0
    return 1 + pair(shape_to_index(node.left), shape_to_index(node.right))


def _shape_from_index(n: int) -> Node:
    """Reconstruct just the shape; leaves are placeholders (Leaf(0))."""
    if n == 0:
        return Leaf(0)
    a, b = unpair(n - 1)
    return EML(_shape_from_index(a), _shape_from_index(b))


# ---- Leaf assignment -------------------------------------------------------

def _collect_leaves(node: Node) -> list[int]:
    out: list[int] = []
    _walk(node, out)
    return out


def _walk(node: Node, out: list[int]) -> None:
    if isinstance(node, Leaf):
        out.append(node.id)
    else:
        _walk(node.left, out)
        _walk(node.right, out)


def _leaf_assignment_int(leaf_ids: list[int]) -> int:
    val = 0
    for lid in leaf_ids:
        if not 0 <= lid < NUM_LEAVES:
            raise ValueError(f"leaf id {lid} out of range")
        val = val * NUM_LEAVES + lid
    return val


def _count_leaves(node: Node) -> int:
    if isinstance(node, Leaf):
        return 1
    return _count_leaves(node.left) + _count_leaves(node.right)


# ---- Public API ------------------------------------------------------------

def godel_encode(tree: Node) -> int:
    """Gödel number of the pure-EML tree (macro leaves are expanded first)."""
    from eml.macros import expand
    tree = expand(tree)
    leaves = _collect_leaves(tree)
    return pair(_leaf_assignment_int(leaves), shape_to_index(tree))


def godel_decode(n: int) -> Node:
    leaf_int, shape_idx = unpair(n)
    shape = _shape_from_index(shape_idx)
    L = _count_leaves(shape)
    digits: list[int] = []
    tmp = leaf_int
    for _ in range(L):
        digits.append(tmp % NUM_LEAVES)
        tmp //= NUM_LEAVES
    if tmp != 0:
        raise ValueError(
            f"leaf integer {leaf_int} too large for shape with {L} leaves"
        )
    digits.reverse()
    it = iter(digits)
    return _fill_leaves(shape, it)


def _fill_leaves(shape: Node, digits) -> Node:
    if isinstance(shape, Leaf):
        return Leaf(next(digits))
    return EML(_fill_leaves(shape.left, digits), _fill_leaves(shape.right, digits))
