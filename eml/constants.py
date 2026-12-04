"""Finite EML-only integer constructions, with 1 as the only leaf.

The subtraction macro uses exp(logTemplate(a)) = a, even on the negative
real axis. Its first input must be nonzero and second input must be real.
These are construction templates, not a claim of blind rediscovery.
"""
from functools import lru_cache

from eml.tree import EML, Leaf


def log_template(tree):
    one = Leaf(0)
    return EML(one, EML(EML(one, tree), one))


def subtract_tree(left, right):
    return EML(log_template(left), EML(right, Leaf(0)))


def negative_seed():
    one = Leaf(0)
    e = EML(one, one)
    exp_e = EML(e, one)
    return EML(one, EML(exp_e, one))


@lru_cache(maxsize=None)
def minus_one():
    c = negative_seed()
    return subtract_tree(subtract_tree(c, Leaf(0)), c)


@lru_cache(maxsize=None)
def integer_tree(number: int):
    """Build a nonnegative integer without numeric or imaginary leaves."""
    if isinstance(number, bool) or not isinstance(number, int) or number < 0:
        raise ValueError("Expected a nonnegative integer")
    one = Leaf(0)
    if number == 0:
        return EML(one, EML(EML(one, one), one))
    result = one
    for _ in range(number - 1):
        result = subtract_tree(result, minus_one())
    return result


def exp_tree(tree):
    return EML(tree, Leaf(0))


def negate_tree(tree):
    """Negation template: requires branch and nonzero intermediate guards."""
    c = negative_seed()
    return subtract_tree(subtract_tree(c, tree), c)


@lru_cache(maxsize=None)
def imaginary_unit_tree():
    """Candidate exact i construction; floating branch signs can be unstable."""
    w = log_template(minus_one())
    half_w = exp_tree(subtract_tree(log_template(w), log_template(integer_tree(2))))
    return negate_tree(exp_tree(half_w))


@lru_cache(maxsize=None)
def pi_constant_tree():
    """Candidate real π construction with no numeric or imaginary leaf."""
    w = log_template(minus_one())
    return exp_tree(subtract_tree(log_template(imaginary_unit_tree()), negate_tree(log_template(w))))
