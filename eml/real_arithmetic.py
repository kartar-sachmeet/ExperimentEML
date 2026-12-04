"""Zero-safe real arithmetic expression builders for the EML grammar.

These builders mirror ``EML.RealArithmetic``.  Their real-domain contracts
are proved in Lean; Python only constructs the corresponding syntax trees.
"""
from __future__ import annotations

from eml.tree import EML as EMLNode, Node, one
from eml.constants import subtract_tree, log_template


def exp_tree(t: Node) -> Node:
    """Return ``exp(t)`` using ``eml(t, 1)``."""
    return EMLNode(t, one())


def negate_real_tree(v: Node) -> Node:
    """Represent ``-v`` for any real ``v``, including zero."""
    ev = exp_tree(v)
    return subtract_tree(subtract_tree(ev, v), ev)


def add_real_tree(u: Node, v: Node) -> Node:
    """Represent ``u + v`` for arbitrary real operands, including zero."""
    eu = exp_tree(u)
    return subtract_tree(eu, subtract_tree(subtract_tree(eu, u), v))


def subtract_real_tree(u: Node, v: Node) -> Node:
    return add_real_tree(u, negate_real_tree(v))


def multiply_positive_tree(p: Node, q: Node) -> Node:
    """Represent ``p*q`` when both inputs are positive real values."""
    return exp_tree(add_real_tree(log_template(p), log_template(q)))


def multiply_real_tree(u: Node, v: Node) -> Node:
    """Represent ``u*v`` for arbitrary real operands, including zero."""
    pu, pv = exp_tree(u), exp_tree(v)
    qu, qv = subtract_tree(pu, u), subtract_tree(pv, v)
    return add_real_tree(
        subtract_real_tree(
            subtract_real_tree(multiply_positive_tree(pu, pv), multiply_positive_tree(pu, qv)),
            multiply_positive_tree(qu, pv),
        ),
        multiply_positive_tree(qu, qv),
    )


def reciprocal_positive_tree(q: Node) -> Node:
    """Represent ``1/q`` for positive real ``q``."""
    return exp_tree(negate_real_tree(log_template(q)))


def divide_positive_tree(p: Node, q: Node) -> Node:
    """Represent ``p/q`` for positive real ``p`` and ``q``."""
    return multiply_positive_tree(p, reciprocal_positive_tree(q))
