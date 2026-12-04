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
    if isinstance(t, Leaf):
        return t.id in MACRO_LEAVES
    return has_macro(t.left) or has_macro(t.right)


def expand(t: Node) -> Node:
    if isinstance(t, Leaf):
        return expansion(t.id) if t.id in MACRO_LEAVES else t
    if not has_macro(t):
        return t
    return EML(expand(t.left), expand(t.right))
