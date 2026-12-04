"""Exhaustive enumeration of EML trees up to a given depth / internal-node budget.

Convention: depth(leaf) = 0, depth(EML(a,b)) = 1 + max(depth(a), depth(b)).
"""
from __future__ import annotations

from typing import Iterator, Sequence

from eml.tree import EML, Leaf, Node, internal_count


def enumerate_trees(
    max_depth: int,
    leaves: Sequence[int],
    max_internals: int | None = None,
) -> Iterator[Node]:
    """Yield every distinct EML tree with depth <= max_depth, optionally
    capped at max_internals internal nodes.

    Trees are yielded in order of increasing depth. Output is duplicate-free
    by construction (each (left, right) pair is unique among generated subtrees).
    """
    if max_depth < 0:
        return

    leaf_nodes: list[Node] = [Leaf(i) for i in leaves]
    by_depth: list[list[Node]] = [leaf_nodes]
    for t in leaf_nodes:
        yield t

    for d in range(1, max_depth + 1):
        cur: list[Node] = []
        # A tree of depth exactly d is EML(a, b) with max(depth(a), depth(b)) = d-1.
        for a_d in range(d):
            for b_d in range(d):
                if max(a_d, b_d) != d - 1:
                    continue
                for a in by_depth[a_d]:
                    for b in by_depth[b_d]:
                        t = EML(a, b)
                        if max_internals is not None and internal_count(t) > max_internals:
                            continue
                        cur.append(t)
                        yield t
        by_depth.append(cur)


def count_trees(max_depth: int, num_leaves: int) -> int:
    """Closed-form count: T(0)=L, T(d) = L + T(d-1)**2."""
    t = num_leaves
    for _ in range(max_depth):
        t = num_leaves + t * t
    return t
