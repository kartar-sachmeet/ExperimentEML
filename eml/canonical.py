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
    out = bytearray()
    _ser(node, out)
    return bytes(out)


def _ser(node: Node, out: bytearray) -> None:
    if isinstance(node, Leaf):
        out.append(node.id)
    else:
        out.append(EML_MARKER)
        _ser(node.left, out)
        _ser(node.right, out)


def deserialize(data: bytes) -> Node:
    pos = [0]
    tree = _deser(data, pos)
    if pos[0] != len(data):
        raise ValueError(f"trailing bytes after position {pos[0]}")
    return tree


def _deser(data: bytes, pos: list[int]) -> Node:
    if pos[0] >= len(data):
        raise ValueError("unexpected end of data")
    b = data[pos[0]]
    pos[0] += 1
    if b == EML_MARKER:
        left = _deser(data, pos)
        right = _deser(data, pos)
        return EML(left, right)
    if 0 <= b < NUM_LEAVES or b in MACRO_LEAVES:
        return Leaf(b)
    raise ValueError(f"invalid byte {b:#x} at position {pos[0] - 1}")


def canonical_of_cluster(members: Iterable[Node]) -> Node:
    """Smallest tree by (node_count, serialized bytes). Fully deterministic."""
    return min(members, key=lambda t: (node_count(t), serialize(t)))
