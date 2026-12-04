"""Binary tree representation of EML expressions.

Grammar: S -> 1 | x | y | z | eml(S, S), plus structural markers.
Only two node variants: Leaf(id) and EML(left, right).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Union

LEAF_SYMBOLS: dict[int, str] = {
    0: "1",
    1: "x",
    2: "y",
    3: "z",
    4: "[START]",
    5: "[END]",
    6: "[EQ]",
    7: "[SEP]",
    8: "i",
}

LEAF_IDS: dict[str, int] = {sym: i for i, sym in LEAF_SYMBOLS.items()}

NUM_LEAVES = 8          # the pure alphabet (and the Gödel digit base)

# Macro leaves: atoms that stand for a certified pure-EML tree (``eml.macros``).
# The laws engine treats them as constants; ``godel_encode`` and Lean expand
# them, so token IDs stay the exact identity of the underlying EML tree.
MACRO_LEAVES = frozenset({8})
VAR_IDS = frozenset({1, 2, 3})


@dataclass(frozen=True)
class Leaf:
    id: int

    def __post_init__(self) -> None:
        if not (0 <= self.id < NUM_LEAVES or self.id in MACRO_LEAVES):
            raise ValueError(f"Leaf id must be in [0, {NUM_LEAVES}) or a macro; got {self.id}")


@dataclass(frozen=True)
class EML:
    left: "Node"
    right: "Node"


Node = Union[Leaf, EML]


def leaf(sym: str) -> Leaf:
    if sym not in LEAF_IDS:
        raise KeyError(f"Unknown leaf symbol: {sym!r}")
    return Leaf(LEAF_IDS[sym])


def one() -> Leaf:
    return Leaf(0)


def var(name: str) -> Leaf:
    if name not in {"x", "y", "z"}:
        raise ValueError(f"var() expects one of x, y, z; got {name!r}")
    return Leaf(LEAF_IDS[name])


def pretty(node: Node) -> str:
    if isinstance(node, Leaf):
        return LEAF_SYMBOLS[node.id]
    return f"eml({pretty(node.left)}, {pretty(node.right)})"


def depth(node: Node) -> int:
    if isinstance(node, Leaf):
        return 0
    return 1 + max(depth(node.left), depth(node.right))


def node_count(node: Node) -> int:
    if isinstance(node, Leaf):
        return 1
    return 1 + node_count(node.left) + node_count(node.right)


def internal_count(node: Node) -> int:
    if isinstance(node, Leaf):
        return 0
    return 1 + internal_count(node.left) + internal_count(node.right)


def is_var(node: Node) -> bool:
    """A variable leaf (x, y, z); ``1`` and macro leaves are constants."""
    return isinstance(node, Leaf) and node.id in VAR_IDS
