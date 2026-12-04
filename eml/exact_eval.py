"""Branch-exact evaluation of EML trees on the negative real axis (Exp 8 Gate 0).

Principal ``Log`` jumps by ``2*pi*i`` across the negative real axis, and a
floating-point value that is *exactly* a negative real usually carries a
roundoff imaginary part whose sign is noise.  The canonical case is
``L(-1) = e - Log(exp(e - Log(-1)))``: ``exp(e - i*pi)`` is exactly ``-e^e``,
but float evaluation gives ``-e^e - 4e-15i``, so ``Log`` returns ``e - i*pi``
instead of ``e + i*pi`` and ``L(-1)`` comes out as ``+pi*i`` instead of the
exact ``-pi*i`` (Lean: ``EML.ComplexConstants.wTree_eval``).

The fix tracks, alongside every value, an integer ``k`` with ``Im(v) = k*pi``
*exactly*, when the tree's structure proves it:

* the leaf ``1`` has ``k = 0``, and so does a variable at a real probe;
* ``exp(a)`` with ``k_a`` known is exactly real, of sign ``(-1)**k_a``;
* ``Log(b)`` with ``b`` exactly real (``k_b = 0``) is ``log|b| + i*pi*[b < 0]``,
  so its imaginary part is exactly ``0`` or ``pi``;
* ``eml(a, b) = exp(a) - Log(b)`` has ``k = -k_Log`` when both parts are exact.

These are the only exact phases the operator produces on its own, so ``k``
takes the values ``0`` and ``-1`` (``UNK`` otherwise).  A value with unknown
``k`` that lies within ``CUT_TOL`` (relative) of the negative real axis is
**ambiguous**: the tracker cannot certify which side it is on.  Scalar
evaluation raises ``Ambiguous`` (or returns every branch with
``evaluate_branches``); the vector kernel returns both candidates, so a
library can keep both and stay a superset of the true values.
"""
from __future__ import annotations

from typing import Mapping

import mpmath as mp
import numpy as np

from eml.tree import EML, LEAF_SYMBOLS, Node

UNK = np.int8(99)       # Im(v) / pi is not known exactly
CUT_TOL = 1e-10         # float64: relative distance to the negative real axis
MAX_BRANCHES = 256
MAX_EXP_ARG = 1e4       # scalar: larger exp arguments raise OverflowError


class Ambiguous(ValueError):
    """A log argument sits on the negative real axis without an exactness proof."""


# --------------------------------------------------------------------------
# numpy kernel, used by the exhaustive libraries
# --------------------------------------------------------------------------

def leaf_k(v: np.ndarray) -> np.ndarray:
    """``k`` for leaf values: exact 0 where the value is real, else unknown."""
    return np.where(np.asarray(v).imag == 0, 0, UNK).astype(np.int8)


def exp_exact(a: np.ndarray, ka: np.ndarray):
    """``(exp(a), exactly_real)``; exact sign where ``Im(a) = k*pi`` is known."""
    E = np.exp(a)
    known = ka != UNK
    if known.any():
        sign = np.where(ka % 2 == 0, 1.0, -1.0)
        E = np.where(known, sign * np.exp(a.real) + 0j, E)
    return E, known


def log_exact(b: np.ndarray, kb: np.ndarray):
    """Principal ``Log`` with the branch settled exactly for known-real ``b``.

    Returns ``(G, kG, amb, G_alt)``.  ``amb`` marks untracked arguments within
    ``CUT_TOL`` of the negative real axis: ``G`` then takes the principal
    ``+i*pi`` (as if exactly on the axis) and ``G_alt`` the ``-i*pi`` side.
    Elsewhere ``G_alt == G``.
    """
    with np.errstate(all="ignore"):
        G = np.log(b)
        neg = b.real < 0
        real = kb == 0
        G = np.where(real, np.log(np.abs(b.real)) + 1j * np.pi * neg, G)
        kG = np.where(real, neg, UNK).astype(np.int8)
        amb = (kb == UNK) & neg & (np.abs(b.imag) <= CUT_TOL * np.abs(b))
        lnb = np.log(np.abs(b))
        G = np.where(amb, lnb + 1j * np.pi, G)
        G_alt = np.where(amb, lnb - 1j * np.pi, G)
    return G, kG, amb, G_alt


def eml_exact(a: np.ndarray, ka: np.ndarray, b: np.ndarray, kb: np.ndarray):
    """``eml(a, b)`` elementwise (with broadcasting).

    Returns ``(v, kv, amb, v_alt)``; ``v_alt`` differs from ``v`` only where
    ``amb`` is set.
    """
    E, real = exp_exact(a, ka)
    G, kG, amb, G_alt = log_exact(b, kb)
    with np.errstate(all="ignore"):
        v = E - G
        v_alt = E - G_alt
    kv = np.where(real & (kG != UNK), -kG.astype(np.int16), UNK).astype(np.int8)
    exact = kv != UNK
    if exact.any():
        v = np.where(exact, v.real + 1j * np.pi * kv, v)
        v_alt = np.where(exact, v, v_alt)
    return v, kv, amb, v_alt


def log_rows(vals: np.ndarray, k: np.ndarray):
    """``Log`` of every library row, plus a second row for each ambiguous one.

    ``vals``/``k`` are (N,) or (N, P).  Returns ``(G, index, amb)``: ``G`` has
    N + A rows, ``index`` maps each to its library entry, and ``amb`` marks
    rows that rest on an unresolved branch choice.  For (N, P) libraries the
    two candidates flip every ambiguous probe of a row together.
    """
    G, _, amb, G_alt = log_exact(vals, k)
    amb_row = amb if amb.ndim == 1 else amb.any(1)
    alt = np.nonzero(amb_row)[0]
    index = np.concatenate([np.arange(len(vals)), alt])
    return np.concatenate([G, G_alt[alt]]), index, np.concatenate([amb_row, np.ones(len(alt), bool)])


# --------------------------------------------------------------------------
# scalar mpmath evaluator with exact forms, used for verification
# --------------------------------------------------------------------------
#
# Each value carries a *form*: an integer combination of terms plus 2*pi*i*n,
# where a term is the leaf 1, a variable, exp(u) or Log(w) for an earlier
# form u, w.  Two rewrites are exact:
#
#     exp(Log(w) + 2*pi*i*n) = w        Log(exp(u)) = u - 2*pi*i*K(u)
#
# with K(u) the unwinding number, exact when Im(u)/pi is known and otherwise
# read off Im(u) (ambiguous only within tolerance of an odd multiple of pi).
# Identical terms cancel, so e.g. the product gadget at a real point is seen
# to have Im = -pi exactly.  Im(v)/pi is exact when every remaining term's is.


class EvalReject(ValueError):
    """Evaluation outside the verifier's numeric range (overflow, log 0, ...)."""


class _V:
    __slots__ = ("value", "terms", "n", "k", "key")

    def __init__(self, value, terms, n, k):
        self.value, self.terms, self.n, self.k = value, terms, n, k
        self.key = (tuple(sorted(terms.items())), n)


def _term_k(term, ctx):
    return ctx["term_k"].get(term)


def _form_k(terms, n, ctx):
    total = 2 * n
    for t, c in terms.items():
        tk = _term_k(t, ctx)
        if tk is None:
            return None
        total += c * tk
    return total


def _make(value, terms, n, ctx):
    terms = {t: c for t, c in terms.items() if c}
    k = _form_k(terms, n, ctx)
    if k is not None:
        value = mp.mpc(value.real, k * mp.pi)
    if not terms and n == 0:
        value = mp.mpc(0)
    return _V(value, terms, n, k)


def _add(*parts):
    out = {}
    for sign, terms in parts:
        for t, c in terms.items():
            out[t] = out.get(t, 0) + sign * c
    return out


def _leaf_v(node, ctx):
    sym = LEAF_SYMBOLS[node.id]
    if sym == "1":
        ctx["term_k"][("1",)] = 0
        return _V(mp.mpc(1), {("1",): 1}, 0, 0)
    if sym == "i":                                   # macro leaf: the constant i
        z, term = mp.mpc(0, 1), ("const", "i")
        ctx["term_k"][term] = None
        return _V(z, {term: 1}, 0, None)
    z = mp.mpc(ctx["env"][sym])
    term = ("var", sym)
    ctx["term_k"][term] = 0 if z.imag == 0 else None
    return _V(z, {term: 1}, 0, ctx["term_k"][term])


def _exp(a: _V, ctx) -> _V:
    if len(a.terms) == 1:
        (t, c), = a.terms.items()
        if c == 1 and t[0] == "L":
            return ctx["forms"][t[1]]                    # exp(Log w + 2 pi i n) = w
    if not a.terms:
        return _leaf_v(_ONE, ctx)                        # exp(2 pi i n) = 1
    if a.k is not None:
        value = mp.mpc((1 if a.k % 2 == 0 else -1) * mp.exp(a.value.real))
    else:
        value = mp.exp(a.value)
    term = ("E", a.key)
    ctx["forms"][a.key] = a
    ctx["term_k"][term] = 0 if a.k is not None else None
    return _V(value, {term: 1}, 0, ctx["term_k"][term])


def _unwind(u: _V, tol):
    """K(u) = ceil((Im u - pi) / (2 pi)); a list of candidates if Im u sits
    on an odd multiple of pi without an exact phase."""
    if u.k is not None:
        return [-((1 - u.k) // 2)]                       # exact: ceil((k - 1) / 2)
    t = (u.value.imag - mp.pi) / (2 * mp.pi)
    K = int(mp.ceil(t))
    if abs(t - mp.nint(t)) * 2 * mp.pi <= tol * (1 + abs(u.value)):
        m = int(mp.nint(t))
        return [m, m + 1]
    return [K]


def _log(b: _V, ctx) -> list:
    """List of ``(_V, ambiguous)`` candidates for Log(b)."""
    if b.value == 0 or (not b.terms and b.n == 0):
        raise EvalReject("log(0)")
    if len(b.terms) == 1 and b.n == 0:
        (t, c), = b.terms.items()
        if c == 1 and t[0] == "E":                       # Log(exp u) = u - 2 pi i K(u)
            u = ctx["forms"][t[1]]
            Ks = _unwind(u, ctx["tol"])
            return [(_make(u.value - 2j * mp.pi * K, u.terms, u.n - K, ctx), len(Ks) > 1)
                    for K in Ks]
        if c == 1 and t == ("1",):
            return [(_V(mp.mpc(0), {}, 0, 0), False)]    # Log 1 = 0
    term = ("L", b.key)
    ctx["forms"][b.key] = b
    if b.k == 0:
        if b.value.real == 0:
            raise EvalReject("log(0)")
        neg = b.value.real < 0
        ctx["cut"][0] += neg
        ctx["term_k"][term] = int(neg)
        return [(_V(mp.mpc(mp.log(abs(b.value.real)), mp.pi if neg else 0), {term: 1}, 0,
                    int(neg)), False)]
    ctx["term_k"][term] = None
    if b.value.real < 0 and abs(b.value.imag) <= ctx["tol"] * abs(b.value):
        ctx["cut"][1] += 1
        lnb = mp.log(abs(b.value))
        out = []
        for side, im in (("+", mp.pi), ("-", -mp.pi)):
            t2 = ("L" + side, b.key)
            ctx["term_k"][t2] = None
            out.append((_V(mp.mpc(lnb, im), {t2: 1}, 0, None), True))
        return out
    return [(_V(mp.log(b.value), {term: 1}, 0, None), False)]


def _node(node: Node, ctx) -> list:
    memo = ctx["memo"]
    if memo is not None:
        cached = memo.get(id(node))
        if cached is not None:
            return cached
    if not isinstance(node, EML):
        out = [_leaf_v(node, ctx)]
        if memo is not None:
            memo[id(node)] = out
        return out
    out = []
    for a in _node(node.left, ctx):
        if abs(a.value.real) > ctx["max_exp"]:
            raise OverflowError("exp argument out of range")
        if ctx["underflow"] is not None and mp.exp(a.value.real) < ctx["underflow"]:
            raise EvalReject("intermediate exp underflow")
        E = _exp(a, ctx)
        for b in _node(node.right, ctx):
            site = ctx["site"]
            ctx["site"] += 1
            for G, _ in _log(b, ctx):
                if site == ctx["inject"]:
                    G = _make(G.value + 2j * mp.pi, G.terms, G.n + 1, ctx)
                v = _make(E.value - G.value, _add((1, E.terms), (-1, G.terms)), E.n - G.n, ctx)
                if not (mp.isfinite(v.value.real) and mp.isfinite(v.value.imag)):
                    raise EvalReject("non-finite intermediate")
                out.append(v)
    if len(out) > MAX_BRANCHES:
        raise Ambiguous(f"more than {MAX_BRANCHES} branch combinations")
    if memo is not None:
        memo[id(node)] = out
    return out


from eml.tree import one as _one_leaf  # noqa: E402

_ONE = _one_leaf()


def _run(tree, env, inject=-1, max_exp=MAX_EXP_ARG, underflow=None, memoize=False):
    ctx = {"env": env or {}, "tol": mp.mpf(10) ** (10 - mp.mp.dps), "forms": {},
           "term_k": {}, "cut": [0, 0], "site": 0, "inject": inject,
           "max_exp": max_exp, "underflow": underflow,
           "memo": {} if (memoize and inject < 0) else None}
    return _node(tree, ctx), ctx["cut"]


def evaluate_branches(tree: Node, env: Mapping | None = None) -> list:
    """Every value the tree can take under the unresolved branch choices
    (one value when nothing is ambiguous), at the current mpmath precision."""
    vals, _ = _run(tree, env, memoize=True)
    return [v.value for v in vals]


def evaluate(tree: Node, env: Mapping | None = None, *, return_cut_sites: bool = False,
             inject: int = -1, max_exp: float = MAX_EXP_ARG, underflow=None):
    """Branch-exact value of ``tree`` at the current mpmath precision.

    Raises ``Ambiguous`` if a branch cannot be settled (a log argument on the
    negative real axis, or an unwinding number at an odd multiple of pi,
    without an exact phase).  ``inject`` adds ``2*pi*i`` to the log at that
    postorder site (branch-sensitivity probes).  With ``return_cut_sites``,
    also returns how many logs were taken of a known-exact negative real.
    """
    vals, cut = _run(tree, env, inject, max_exp, underflow, memoize=not return_cut_sites)
    if len(vals) > 1:
        raise Ambiguous(f"{len(vals)} branch candidates "
                        "(log argument on the negative real axis without an exactness proof)")
    return (vals[0].value, cut[0]) if return_cut_sites else vals[0].value
