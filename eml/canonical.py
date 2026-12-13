"""Byte-identical serialization of EML trees, plus the canonical-tree
selection rule used everywhere downstream (registry, hashing, Gödel encoding).

Format (prefix notation):
  Leaf(k)      -> single byte k        (k in 0..7, < 0x08)
  EML(L, R)    -> 0xFF ++ ser(L) ++ ser(R)

The leaf-id range (0..7) is disjoint from the EML marker (0xFF), so parsing
is unambiguous.
"""
from __future__ import annotations

from typing import Iterable

from eml.tree import EML, MACRO_LEAVES, Leaf, NUM_LEAVES, Node, node_count

EML_MARKER = 0xFF


def serialize(node: Node) -> bytes:
    """Prefix bytes of ``node``.  Iterative (no recursion limit)."""
    out = bytearray()
    stack = [node]
    while stack:
        n = stack.pop()
        if isinstance(n, Leaf):
            out.append(n.id)
        else:
            out.append(EML_MARKER)
            stack.append(n.right)
            stack.append(n.left)
    return bytes(out)


def deserialize(data: bytes) -> Node:
    """Inverse of ``serialize``.  Iterative (no recursion limit)."""
    pending: list[list[Node]] = []      # open EML nodes and their children so far
    leaves: dict[int, Leaf] = {}
    for pos, b in enumerate(data):
        if b == EML_MARKER:
            pending.append([])
            continue
        if not (0 <= b < NUM_LEAVES or b in MACRO_LEAVES):
            raise ValueError(f"invalid byte {b:#x} at position {pos}")
        node: Node = leaves.get(b) or leaves.setdefault(b, Leaf(b))
        while pending:
            top = pending[-1]
            top.append(node)
            if len(top) < 2:
                break
            pending.pop()
            node = EML(top[0], top[1])
        else:
            if pos + 1 != len(data):
                raise ValueError(f"trailing bytes after position {pos + 1}")
            return node
    raise ValueError("unexpected end of data")


def canonical_of_cluster(members: Iterable[Node]) -> Node:
    """Smallest tree by (node_count, serialized bytes). Fully deterministic."""
    return min(members, key=lambda t: (node_count(t), serialize(t)))
