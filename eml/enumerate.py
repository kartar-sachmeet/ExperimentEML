"""Exhaustive enumeration of EML trees up to a given depth / internal-node budget.

Convention: depth(leaf) = 0, depth(EML(a,b)) = 1 + max(depth(a), depth(b)).
"""
from __future__ import annotations

from typing import Iterator, Sequence

from eml.tree import EML, Leaf, Node


def enumerate_trees(
    max_depth: int,
    leaves: Sequence[int],
    max_internals: int | None = None,
) -> Iterator[Node]:
    """Yield every distinct EML tree with depth <= max_depth, optionally
    capped at max_internals internal nodes.

    Trees are yielded in order of increasing depth. Output is duplicate-free
    by construction (each (left, right) pair is unique among generated subtrees).

    A tree of depth exactly ``d`` is ``EML(a, b)`` with
    ``(a, b) in (exact_{d-1} x <=_{d-1})  U  (<_{d-1} x exact_{d-1})``, so each
    level pairs only against the previous frontier.  With ``max_internals``,
    every tree carries its internal count and the right operands of ``a`` are
    the trees of each depth with at most ``max_internals - 1 - internals(a)``
    internals, kept per ``(depth, cap)`` in generation order: no over-budget
    pair is ever built, and the emitted order is the same as filtering the
    full product.
    """
    if max_depth < 0:
        return

    leaf_nodes: list[Node] = [Leaf(i) for i in leaves]
    by_depth: list[list[Node]] = [leaf_nodes]
    for t in leaf_nodes:
        yield t

    if max_internals is None:
        for d in range(1, max_depth + 1):
            cur: list[Node] = []
            prev = by_depth[d - 1]
            # a shallower than d-1, b exactly d-1
            for a_d in range(d - 1):
                for a in by_depth[a_d]:
                    for b in prev:
                        t = EML(a, b)
                        cur.append(t)
                        yield t
            # a exactly d-1, b any depth <= d-1
            for b_d in range(d):
                rights = by_depth[b_d]
                for a in prev:
                    for b in rights:
                        t = EML(a, b)
                        cur.append(t)
                        yield t
            by_depth.append(cur)
        return

    # ics[d][j] = internal count of by_depth[d][j]
    ics: list[list[int]] = [[0] * len(leaf_nodes)]
    capped: dict[tuple[int, int], list[tuple[Node, int]]] = {}

    def within(b_d: int, cap: int) -> list[tuple[Node, int]]:
        """Trees of depth ``b_d`` with <= ``cap`` internals, in generation order."""
        key = (b_d, cap)
        got = capped.get(key)
        if got is None:
            got = [(t, c) for t, c in zip(by_depth[b_d], ics[b_d]) if c <= cap]
            capped[key] = got
        return got

    for d in range(1, max_depth + 1):
        if not by_depth[d - 1]:
            break                      # nothing of depth d-1 fits, so nothing deeper
        cur, cur_ic = [], []
        for a_d in range(d):
            b_depths = range(d) if a_d == d - 1 else (d - 1,)
            for b_d in b_depths:
                for a, ca in zip(by_depth[a_d], ics[a_d]):
                    cap = max_internals - 1 - ca
                    if cap < 0:
                        continue
                    for b, cb in within(b_d, cap):
                        t = EML(a, b)
                        cur.append(t)
                        cur_ic.append(1 + ca + cb)
                        yield t
        by_depth.append(cur)
        ics.append(cur_ic)


def count_trees(max_depth: int, num_leaves: int) -> int:
    """Closed-form count: T(0)=L, T(d) = L + T(d-1)**2."""
    t = num_leaves
    for _ in range(max_depth):
        t = num_leaves + t * t
    return t
