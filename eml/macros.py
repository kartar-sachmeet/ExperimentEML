"""Macro leaves: single tokens standing for certified pure-EML trees.

``i`` (leaf id 8) is ``compact.i_compact_tree()``, 33 internals, proved equal
to ``Complex.I`` in Lean (``EML.Compact.i_thirty_three``).  A macro is a
triple: the expansion, its value, and its Lean binding.  Expansion is exact,
so a tree with macros has the Gödel number of its expansion.
"""
from __future__ import annotations

from functools import lru_cache

from eml.tree import EML, MACRO_LEAVES, Leaf, Node

LEAN = {8: ("EML.Compact.iCompactTree", "iC_eval", "iC_defined")}
VALUE = {8: 1j}


@lru_cache(maxsize=None)
def expansion(leaf_id: int) -> Node:
    from eml import compact
    return {8: compact.i_compact_tree}[leaf_id]()


def has_macro(t: Node) -> bool:
    """True if any leaf of ``t`` is a macro.  Iterative; shared subtrees once."""
    seen: set[int] = set()
    stack = [t]
    while stack:
        n = stack.pop()
        if id(n) in seen:
            continue
        seen.add(id(n))
        if isinstance(n, Leaf):
            if n.id in MACRO_LEAVES:
                return True
        else:
            stack.append(n.right)
            stack.append(n.left)
    return False


def expand(t: Node) -> Node:
    """Replace every macro leaf by its pure-EML expansion.

    Iterative and memoized by object identity.  Subtrees without macros are
    returned as the same objects, so ``expand(t) is t`` when ``t`` has none,
    and sharing in the input is kept in the output.
    """
    if isinstance(t, Leaf):
        return expansion(t.id) if t.id in MACRO_LEAVES else t
    memo: dict[int, Node] = {}
    stack = [t]
    while stack:
        n = stack[-1]
        k = id(n)
        if k in memo:
            stack.pop()
            continue
        if isinstance(n, Leaf):
            memo[k] = expansion(n.id) if n.id in MACRO_LEAVES else n
            stack.pop()
            continue
        l, r = n.left, n.right
        if id(l) not in memo:
            stack.append(l)
        elif id(r) not in memo:
            stack.append(r)
        else:
            el, er = memo[id(l)], memo[id(r)]
            memo[k] = n if (el is l and er is r) else EML(el, er)
            stack.pop()
    return memo[id(t)]
