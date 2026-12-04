"""The Riemann hypothesis as a statement about a family of EML trees.

Lagarias (2002): RH holds iff for every n >= 1

    sigma(n) <= H_n + exp(H_n) * log(H_n),

with equality only at n = 1 (sigma the divisor sum, H_n the harmonic
number).  So RH holds iff L_n > 0 for every n >= 2, where

    L_n = H_n + exp(H_n) log(H_n) - sigma(n).

Everything is built inside EML trees from certified gadgets; the generator
only loops over indices and forms integers from them:

* ``H_n``      = sum_{k=1}^{n} 1/k                        (``harmonic``)
* ``S_n``      = sum_{d=1}^{n} sum_{j=0}^{d-1} (1 + exp(-2 pi i j n / d))
               = sigma(n) + n(n+1)/2,
  since sum_j exp(-2 pi i j n/d) = d if d | n else 0 (roots of unity).  The
  shift by 1 keeps every partial sum away from 0 (Re > 0), where the
  addition gadget is undefined; the j = 0 term is the tree for 2.
* ``L_n``      = (H_n + exp(H_n) log(H_n) + n(n+1)/2) - S_n
* ``G_n``      = L_n - sqrt(L_n * L_n)   (= 0 iff L_n > 0, for real L_n != 0)

**Statement:** RH  <=>  for every n >= 2, G_n is defined and G_n = 0.
(Lagarias's theorem is literature, not formalised here; the gadget
correctness that makes ``G_n`` compute this is proved per gadget in
``Compact.lean``, but the bridge for the whole family is not yet proved.)

Every function here mirrors a Lean definition in ``lean/EML/RH.lean``
node for node (left folds, the same gadgets), so the trees are the same.
"""
from __future__ import annotations

from functools import lru_cache

import mpmath as mp

from eml import compact
from eml.family import nat, neg_pi_i
from eml.tree import EML, Leaf, Node

ONE = Leaf(0)


def sum_t(terms: list) -> Node:
    """Lean ``sumT``: left fold with ``addGlobalTree``; empty sum is ``natTree 0``."""
    if not terms:
        return nat(0)
    out = terms[0]
    for t in terms[1:]:
        out = compact.add_global_tree(out, t)
    return out


@lru_cache(maxsize=None)
def harmonic_t(n: int) -> Node:
    return sum_t([compact.reciprocal_tree(nat(k + 1)) for k in range(n)])


@lru_cache(maxsize=None)
def root_t(p: int, d: int) -> Node:
    """``1 + exp(-2 pi i p/d)`` (Lean ``rootT``)."""
    q = compact.div_tree(nat(p), nat(d))
    return compact.plus_one_tree(EML(compact.mul_tree(neg_pi_i(), compact.mul_tree(nat(2), q)), ONE))


def divisor_t(n: int, d: int) -> Node:
    """``sum_{j<d} (1 + exp(-2 pi i j n/d)) = d + d [d | n]`` (Lean ``divisorT``)."""
    return sum_t([nat(2)] + [root_t((j + 1) * n, d) for j in range(d - 1)])


def sigma_shift_t(n: int) -> Node:
    """``sigma(n) + n(n+1)/2`` (Lean ``sigmaShiftT``)."""
    return sum_t([divisor_t(n, d + 1) for d in range(n)])


def lagarias_t(n: int) -> Node:
    H = harmonic_t(n)
    B = compact.add_global_tree(H, compact.mul_tree(EML(H, ONE), compact.ln_tree(H)))
    return compact.subtract_tree(compact.add_global_tree(B, nat(n * (n + 1) // 2)),
                                 sigma_shift_t(n))


def gap_t(n: int) -> Node:
    L = lagarias_t(n)
    return compact.subtract_tree(L, compact.sqrt_tree(compact.mul_tree(L, L)))


# ------------------------------------------------------------------ reference values

def sigma(n: int) -> int:
    s, d = 0, 1
    while d * d <= n:
        if n % d == 0:
            s += d + (n // d if d * d != n else 0)
        d += 1
    return s


def lagarias_value(n: int, dps: int = 40):
    """``L_n`` from sigma and H_n directly (mpmath)."""
    with mp.workdps(dps):
        H = mp.fsum(mp.mpf(1) / k for k in range(1, n + 1))
        return H + mp.exp(H) * mp.log(H) - sigma(n)


def sigma_by_roots(n: int, dps: int = 40):
    """The roots-of-unity encoding, evaluated directly (checks the identity)."""
    with mp.workdps(dps):
        S = mp.fsum(1 + mp.exp(mp.mpc(0, -2) * mp.pi * j * n / d)
                    for d in range(1, n + 1) for j in range(d))
        return S - n * (n + 1) // 2
