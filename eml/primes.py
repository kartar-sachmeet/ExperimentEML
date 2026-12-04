"""A prime detector as a family of EML trees (Lean: ``lean/EML/Primes.lean``).

    primeT n = sum_{d=2}^{n-1} (floor((2n+1)/2d) - floor((2n-1)/2d))

counts the divisors of ``n`` in ``[2, n)``, so ``primeT n = 0`` iff ``n`` is
prime (``primeT_eq_zero_iff``).  The odd numerators keep every floor argument
``>= 1/(2d)`` away from an integer, where the floor gadget's ``Log`` sits on
its cut.  Every function mirrors a Lean definition node for node;
``tests/test_primes.py`` binds small instances by ``rfl``.
"""
from __future__ import annotations

from functools import lru_cache

from eml import compact, ladder
from eml.family import nat
from eml.tree import Node


@lru_cache(maxsize=None)
def quot_t(n: int, d: int) -> Node:
    return compact.div_tree(nat(n), nat(d))


@lru_cache(maxsize=None)
def floor_quot_t(n: int, d: int) -> Node:
    return ladder.floor(quot_t(n, d))


def dvd_t(n: int, d: int) -> Node:
    return ladder.sub_total(floor_quot_t(2 * n + 1, 2 * d), floor_quot_t(2 * n - 1, 2 * d))


def count_t(n: int, m: int) -> Node:
    out = nat(0)
    for k in range(m):
        out = ladder.add_total(out, dvd_t(n, k + 2))
    return out


def prime_t(n: int) -> Node:
    return count_t(n, max(n - 2, 0))
