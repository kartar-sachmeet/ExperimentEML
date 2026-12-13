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


@dataclass(frozen=True, eq=False)
class EML:
    left: "Node"
    right: "Node"
    _hash: int | None = None

    def __hash__(self) -> int:
        h = self._hash
        if h is not None:
            return h
        computed = fold(
            self,
            lambda lf: hash((0, lf.id)),
            lambda lh, rh: hash((1, lh, rh)),
        )
        object.__setattr__(self, "_hash", computed)
        return computed

    def __eq__(self, other: object) -> bool:
        if self is other:
            return True
        if not isinstance(other, EML):
            return False
        stack: list[tuple[Node, Node]] = [(self, other)]
        seen: set[tuple[int, int]] = set()
        while stack:
            a, b = stack.pop()
            if a is b:
                continue
            if type(a) is not type(b):
                return False
            if isinstance(a, Leaf):
                if a.id != b.id:  # type: ignore[union-attr]
                    return False
                continue
            pair_id = (id(a), id(b))
            if pair_id in seen:
                continue
            seen.add(pair_id)
            stack.append((a.right, b.right))  # type: ignore[union-attr]
            stack.append((a.left, b.left))    # type: ignore[union-attr]
        return True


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


def fold(node: Node, leaf_fn, node_fn):
    """Bottom-up fold over a tree, iterative and memoized by object identity.

    ``leaf_fn(leaf)`` gives a leaf's value, ``node_fn(left_value, right_value)``
    an internal node's.  A subtree object shared at several positions (a DAG,
    as in ``eml.compact``) is folded once.  No Python recursion, so depth is
    bounded only by memory.
    """
    memo: dict[int, object] = {}
    stack = [node]
    while stack:
        n = stack[-1]
        k = id(n)
        if k in memo:
            stack.pop()
            continue
        if isinstance(n, Leaf):
            memo[k] = leaf_fn(n)
            stack.pop()
            continue
        l, r = n.left, n.right
        if id(l) not in memo:
            stack.append(l)
        elif id(r) not in memo:
            stack.append(r)
        else:
            memo[k] = node_fn(memo[id(l)], memo[id(r)])
            stack.pop()
    return memo[id(node)]


def depth(node: Node) -> int:
    if isinstance(node, Leaf):
        return 0
    return fold(node, lambda _: 0, lambda a, b: 1 + (a if a > b else b))


def node_count(node: Node) -> int:
    if isinstance(node, Leaf):
        return 1
    return fold(node, lambda _: 1, lambda a, b: 1 + a + b)


def internal_count(node: Node) -> int:
    if isinstance(node, Leaf):
        return 0
    return fold(node, lambda _: 0, lambda a, b: 1 + a + b)


def is_var(node: Node) -> bool:
    """A variable leaf (x, y, z); ``1`` and macro leaves are constants."""
    return isinstance(node, Leaf) and node.id in VAR_IDS
