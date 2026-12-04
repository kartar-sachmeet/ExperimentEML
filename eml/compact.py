"""Compact EML gadgets found by meet-in-the-middle search.

These builders mirror ``EML.Compact``.  All rest on one fact: the generated
logarithm template ``L(z) = eml(1, eml(eml(1, z), 1))`` satisfies
``exp(L(z)) = z`` for every nonzero ``z``, even off the principal branch.
"""
from __future__ import annotations

from eml.constants import log_template
from eml.tree import EML, Node, one


def ee_tree() -> Node:
    """``e^e`` in two operations."""
    return EML(EML(one(), one()), one())


def neg_log_tree(t: Node) -> Node:
    """``-log t`` for ``t != 0`` and ``log t != e``."""
    return EML(log_template(EML(one(), t)), ee_tree())


def reciprocal_tree(t: Node) -> Node:
    """``1/t`` for ``t != 0`` and ``log t != e``."""
    return EML(neg_log_tree(t), one())


def mul_tree(a: Node, b: Node) -> Node:
    """``a*b`` for ``a, b != 0`` and ``log a != e``."""
    return EML(EML(one(), EML(EML(log_template(EML(one(), a)), b), one())), one())


def square_tree(t: Node) -> Node:
    return mul_tree(t, t)


def neg_tree(t: Node) -> Node:
    """``-t`` for ``-pi < Im t <= pi`` and ``t != e``."""
    return neg_log_tree(EML(t, one()))


def subtract_tree(a: Node, b: Node) -> Node:
    """``a - b`` for ``a != 0`` and ``-pi < Im b <= pi``."""
    return EML(log_template(a), EML(b, one()))


def add_tree(a: Node, b: Node) -> Node:
    """``a + b`` for ``a != 0``, ``|Im b| < pi`` and ``b != e``."""
    return subtract_tree(a, neg_tree(b))


# --- Global versions: the only exact logarithm sees a constant. -----------

def e_tree() -> Node:
    return EML(one(), one())


def neg_one_tree() -> Node:
    """``-1 = -log e`` in eight operations."""
    return neg_log_tree(e_tree())


def neg_global_tree(t: Node) -> Node:
    """``-t = (-1)*t`` for every ``t != 0``."""
    return mul_tree(neg_one_tree(), t)


def plus_one_tree(z: Node) -> Node:
    """``z + 1`` for every ``z != 0``."""
    return subtract_tree(z, neg_one_tree())


def add_global_tree(a: Node, b: Node) -> Node:
    """``a + b = a*(b/a + 1)`` off ``a, b, a+b = 0`` and ``log a, log b = e``."""
    return mul_tree(a, plus_one_tree(mul_tree(b, reciprocal_tree(a))))


# --- Remaining Exp 6 finds (mirrors the second half of EML.Compact). -------

def div_tree(a: Node, b: Node) -> Node:
    """``a/b = exp(e - log b) / exp(e - log a)`` for ``a, b != 0``, ``log b != e``."""
    return EML(EML(log_template(EML(one(), b)), EML(EML(one(), a), one())), one())


def exp_neg_tree(t: Node) -> Node:
    """``exp(-t) = 1/exp(t)`` for ``t`` off ``e + 2*pi*i*Z``."""
    return reciprocal_tree(EML(t, one()))


def inv_e_tree() -> Node:
    """``1/e`` in nine operations, no variable."""
    return reciprocal_tree(e_tree())


def exp_plus_one_tree(t: Node) -> Node:
    """``exp(t) + 1 = exp(t) - log(exp(-1))`` for every ``t``."""
    return EML(t, EML(neg_one_tree(), one()))


def two_tree() -> Node:
    """``2 = 1 - (-1)`` in thirteen operations."""
    return plus_one_tree(one())


def minus_two_tree(t: Node) -> Node:
    """``t - 2`` for ``t != 0``."""
    return subtract_tree(t, two_tree())


# --- Exp 7 spine-search records (mirrors the last section of EML.Compact). --

def two_nine_tree() -> Node:
    """``2 = e - log(exp(exp(log(e - 1)) - log e))`` in nine operations."""
    return EML(one(), EML(EML(log_template(EML(one(), e_tree())), e_tree()), one()))


def dec_tree(t: Node) -> Node:
    """``t - 1 = exp(log t) - log e`` for ``t != 0``, five operations plus ``t``."""
    return EML(log_template(t), e_tree())


def ln_two_tree() -> Node:
    return log_template(two_nine_tree())


def half_tree() -> Node:
    return reciprocal_tree(two_nine_tree())


def ln_tree(t: Node) -> Node:
    """Principal ``log t = -(-log t)`` for ``t != 0, 1`` and ``log t != e``."""
    return mul_tree(neg_one_tree(), neg_log_tree(t))


# --- Exp 7 compositions. -----------------------------------------------------

def cube_tree(t: Node) -> Node:
    return mul_tree(t, square_tree(t))


def pow_self_tree(t: Node) -> Node:
    """Principal ``t**t = exp(t log t)``."""
    return EML(mul_tree(t, ln_tree(t)), one())


def sqrt_tree(t: Node) -> Node:
    """Principal ``sqrt t = exp(log t / 2)``."""
    return EML(div_tree(ln_tree(t), two_nine_tree()), one())


def add_real_tree(a: Node, b: Node) -> Node:
    """``a + b`` for real ``a, b`` with ``b != e``, nine operations plus leaves."""
    return EML(one(), EML(EML(log_template(EML(one(), EML(b, one()))), EML(a, one())), one()))


# --- Hyperbolic functions: (exp(2t) -+ 1) / (2 exp t), compositions. -------

def exp_two_minus_one_tree(t: Node) -> Node:
    return EML(mul_tree(two_nine_tree(), t), e_tree())


def exp_two_plus_one_tree(t: Node) -> Node:
    return exp_plus_one_tree(mul_tree(two_nine_tree(), t))


def two_exp_tree(t: Node) -> Node:
    return mul_tree(two_nine_tree(), EML(t, one()))


def sinh_tree(t: Node) -> Node:
    return div_tree(exp_two_minus_one_tree(t), two_exp_tree(t))


def cosh_tree(t: Node) -> Node:
    return div_tree(exp_two_plus_one_tree(t), two_exp_tree(t))


def tanh_tree(t: Node) -> Node:
    return div_tree(exp_two_minus_one_tree(t), exp_two_plus_one_tree(t))


# --- Exp 7 exact-minimal constants. ------------------------------------------

def neg_ln_two_tree() -> Node:
    """``-log 2 = e - log(e^e - log(exp(-e^e)))`` in fourteen operations."""
    neg_ee = neg_log_tree(EML(ee_tree(), one()))
    return EML(one(), EML(e_tree(), EML(neg_ee, one())))


def half_fifteen_tree() -> Node:
    """``1/2 = exp(-log 2)`` in fifteen operations."""
    return EML(neg_ln_two_tree(), one())


def e_minus_tree(k: int) -> Node:
    """``e - k``: ``eml(1, e)`` then ``k - 1`` decrements."""
    if k == 0:
        return e_tree()
    t = EML(one(), e_tree())
    for _ in range(k - 1):
        t = dec_tree(t)
    return t


def nat_tree(k: int) -> Node:
    """The natural number ``k = e - log(exp(e - k))``, ``5k - 1`` operations for ``k >= 1``."""
    return EML(one(), EML(e_minus_tree(k), one()))


def neg_nat_tree(k: int) -> Node:
    """``-k = exp(log(e - k)) - log(e^e)``, ``5k + 3`` operations for ``k >= 1``."""
    return EML(log_template(e_minus_tree(k)), ee_tree())


def plus_nat_tree(t: Node, k: int) -> Node:
    """``t + k = t - (-k)`` for ``t != 0``, ``5k + 8`` operations plus ``t``."""
    return subtract_tree(t, neg_nat_tree(k))


def e_minus_logs_tree(t: Node, k: int) -> Node:
    """``e - (k + 1) log t``: ``eml(1, t)``, then ``k`` steps ``p -> eml(log p, t)``."""
    p = EML(one(), t)
    for _ in range(k):
        p = EML(log_template(p), t)
    return p


def pow_tree(t: Node, k: int) -> Node:
    """``t**(k + 1) = exp(e - log(exp(e - (k + 1) log t)))``, ``4(k + 1)`` operations."""
    return EML(EML(one(), EML(e_minus_logs_tree(t, k), one())), one())


def neg_pi_i_tree() -> Node:
    """``-pi*i = L(-1)``, eleven operations."""
    return log_template(neg_one_tree())


def neg_i_tree() -> Node:
    """``-i = exp(-pi*i / 2)``, twenty-nine operations."""
    return EML(div_tree(neg_pi_i_tree(), two_nine_tree()), one())


def i_compact_tree() -> Node:
    """``i = exp(-pi*i / -2)``, thirty-three operations."""
    return EML(div_tree(neg_pi_i_tree(), neg_nat_tree(2)), one())


def pi_compact_tree() -> Node:
    """``pi = -pi*i / -i``, forty-eight operations."""
    return div_tree(neg_pi_i_tree(), neg_i_tree())
