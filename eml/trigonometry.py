"""Primitive-free trigonometric expression trees built from the angle leaf.

The constructions use only EML, the one leaf, and the angle variable. Lean
certifies ``ix_tree``, ``sin_tree``, and ``cos_tree`` on ``x ∈ [0, 1]``,
including zero, with every intermediate logarithm defined. Floating point
evaluation can be sensitive to the branch cut in the derived imaginary-unit
tree; these exact identities do not certify numerical rounding error.
"""
from __future__ import annotations

from functools import lru_cache

from eml.constants import imaginary_unit_tree, log_template, subtract_tree
from eml.real_arithmetic import exp_tree, negate_real_tree, reciprocal_positive_tree
from eml.tree import EML as EMLNode, Node, one, var


def angle_x_tree() -> Node:
    """The real angle input ``x`` (leaf only)."""
    return var("x")


def _ip_tree(p: Node) -> Node:
    """Represent ``i*p`` for a positive real tree ``p``."""
    i = imaginary_unit_tree()
    return exp_tree(subtract_tree(log_template(i), negate_real_tree(log_template(p))))


@lru_cache(maxsize=1)
def ix_tree() -> Node:
    """Represent ``i*x`` on the real interval ``0 <= x <= 1``.

    Put ``p=exp(x)`` and ``q=exp(x)-x``.  Both are positive throughout this
    closed interval, including at zero, and ``i*p-i*q = i*x``.
    """
    x = angle_x_tree()
    p = exp_tree(x)
    q = subtract_tree(p, x)
    return subtract_tree(_ip_tree(p), _ip_tree(q))


def _neg_complex(t: Node) -> Node:
    # Same EML construction as the established complex-constant builder.
    from eml.constants import negate_tree

    return negate_tree(t)


def _half_factor(sign: int) -> Node:
    """Represent ``sign/2`` for sign ±1."""
    if sign == 1:
        return reciprocal_positive_tree(_two_tree())
    from eml.constants import minus_one

    return exp_tree(subtract_tree(log_template(minus_one()), log_template(_two_tree())))


@lru_cache(maxsize=1)
def _two_tree() -> Node:
    from eml.constants import minus_one

    return subtract_tree(one(), minus_one())


def _complex_product(a: Node, b: Node) -> Node:
    """Represent ``a*b`` where the principal logs used below are defined."""
    return exp_tree(subtract_tree(log_template(a), _neg_complex(log_template(b))))


@lru_cache(maxsize=1)
def sin_tree() -> Node:
    """Build the Euler-formula EML expression for ``sin(x)``."""
    ix = ix_tree()
    minus_ix = _neg_complex(ix)
    e_plus, e_minus = exp_tree(ix), exp_tree(minus_ix)
    minus_i = _neg_complex(imaginary_unit_tree())
    half_minus_i = exp_tree(subtract_tree(log_template(minus_i), log_template(_two_tree())))
    # (e^(ix) - e^(-ix))/(2i) = (-i/2)(e^(ix) - e^(-ix)).
    return subtract_tree(_complex_product(half_minus_i, e_plus),
                         _complex_product(half_minus_i, e_minus))


@lru_cache(maxsize=1)
def cos_tree() -> Node:
    """Build the Euler-formula EML expression for ``cos(x)``."""
    ix = ix_tree()
    minus_ix = _neg_complex(ix)
    e_plus, e_minus = exp_tree(ix), exp_tree(minus_ix)
    half = _half_factor(1)
    return subtract_tree(_complex_product(half, e_plus),
                         _neg_complex(_complex_product(half, e_minus)))
