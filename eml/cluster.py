"""Group EML trees into equivalence classes by their probe signature."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

from eml.canonical import canonical_of_cluster
from eml.signature import Signature, signature
from eml.tree import Node, node_count


@dataclass
class EquivalenceClass:
    signature: Signature
    members: list[Node] = field(default_factory=list)
    # Memoized enumeration does not materialize every member tree; it sets
    # this explicit count to the number of observed candidates while keeping
    # `members` populated only with the canonical representative.
    size_override: int | None = None

    @property
    def size(self) -> int:
        if self.size_override is not None:
            return self.size_override
        return len(self.members)

    @property
    def canonical(self) -> Node:
        # Smallest by node count, ties broken by lexicographic serialized bytes.
        return canonical_of_cluster(self.members)


def cluster_trees(
    trees: Iterable[Node],
) -> tuple[list[EquivalenceClass], int]:
    """Group trees by signature.

    Returns (classes, num_excluded), where num_excluded counts trees with
    a None signature (overflow/NaN at some probe).
    """
    buckets: dict[Signature, EquivalenceClass] = {}
    excluded = 0
    for t in trees:
        sig = signature(t)
        if sig is None:
            excluded += 1
            continue
        cls = buckets.get(sig)
        if cls is None:
            cls = EquivalenceClass(signature=sig)
            buckets[sig] = cls
        cls.members.append(t)
    classes = list(buckets.values())
    classes.sort(key=lambda c: (-c.size, node_count(c.canonical)))
    return classes, excluded
