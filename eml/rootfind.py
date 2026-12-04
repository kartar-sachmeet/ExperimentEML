"""Rational trees as root finders: ``fix L(eml(x, H))`` lands where ``H = 1``.

``L(w) = eml(1, eml(eml(1, w), 1)) = log w`` (3 internals, ``log_template`` in
Lean), so ``F(z) = L(eml(z, H(z))) = log(e^z - log H(z))`` has ``F(t) = t``
exactly when ``log H(t) = 0``, i.e. ``H(t) = 1``, and then
``F'(t) = 1 - H'(t) e^{-t}``.  ``|fix F| = |H| + 4``.

So a small rational tree for a constant ``t`` needs only a small one-variable
tree ``H`` with ``H(t) = 1`` (and an attracting multiplier).  Two searches:

* direct: every function in the exhaustive library (``eml.funclib``),
  evaluated at ``t`` bottom-up with the branch-exact kernels;
* meet in the middle: ``H = eml(A, B)`` with ``A, B`` from the library, which
  needs ``log B(t) = e^{A(t)} - 1``: one sorted 1-D match.

A hit is a numerical coincidence at one point until ``rational.refine`` (50
digits, branch-exact, attracting), ``rational.confirm`` (300 digits) and a
seed-1 basin check accept it; a Lean proof of ``F(t) = t`` is the final grade.
"""
from __future__ import annotations

import cmath

import numpy as np

from eml.exact_eval import UNK, exp_exact, leaf_k, log_exact
from eml.tree import EML, Leaf, Node, one, var

ZERO = 1e-10


def L(w: Node) -> Node:
    return EML(one(), EML(EML(one(), w), one()))


def fix_tree(H: Node) -> Node:
    """``F = L(eml(x, H))``: fixed exactly where ``H = 1``."""
    return L(EML(var("x"), H))


def values_at(lib, points: np.ndarray):
    """Every library row evaluated at ``points`` (Q,): ``(vals (N, Q), ok (N, Q))``.

    ``ok`` is False where the value is undefined (log of ~0, overflow) or rests
    on an unresolved branch (log argument on the negative real axis with no
    exactness proof)."""
    N, Q = len(lib), len(points)
    V = np.zeros((N, Q), complex)
    K = np.full((N, Q), UNK, np.int8)
    ok = np.zeros((N, Q), bool)
    pts = np.asarray(points, complex)
    leaf_rows = np.nonzero(lib.left < 0)[0]
    for r in leaf_rows:
        v = np.ones(Q, complex) if lib.left[r] == -1 else pts
        V[r], K[r], ok[r] = v, leaf_k(v), True
    lv = lib.internals
    for n in range(1, int(lv.max()) + 1):
        idx = np.nonzero(lv == n)[0]
        for lo in range(0, len(idx), 2_000_000):
            rows = idx[lo:lo + 2_000_000]
            a, b = lib.left[rows], lib.right[rows]
            with np.errstate(all="ignore"):
                E, real = exp_exact(V[a], K[a])
                G, kG, amb, _ = log_exact(V[b], K[b])
                v = E - G
            kv = np.where(real & (kG != UNK), -kG.astype(np.int16), UNK).astype(np.int8)
            v = np.where(kv != UNK, v.real + 1j * np.pi * kv, v)
            good = (ok[a] & ok[b] & ~amb & (np.abs(V[b]) >= ZERO) & np.isfinite(v)
                    & (np.abs(v) < 1e12))
            V[rows], K[rows], ok[rows] = v, kv, good
    return V, ok


NEAR = (0.137, -0.071 + 0.05j)    # nearby points: H = 1 there too means H == 1 locally


def points_for(t: complex) -> np.ndarray:
    """Evaluation points for target ``t``: ``t`` and two nearby points."""
    return np.array([t] + [t + d for d in NEAR], complex)


def direct(vals: np.ndarray, ok: np.ndarray, internals: np.ndarray, tol: float = 1e-9):
    """Rows with ``H(t) = 1`` (float) that are not identically 1 near ``t``,
    cheapest first.  ``vals``/``ok`` are (N, 3) at ``points_for(t)``."""
    hit = ok[:, 0] & (np.abs(vals[:, 0] - 1) <= tol)
    trivial = (ok[:, 1:] & (np.abs(vals[:, 1:] - 1) <= 1e-6)).any(1)
    idx = np.nonzero(hit & ~trivial)[0]
    return idx[np.argsort(internals[idx], kind="stable")]


def mitm(vals3: np.ndarray, ok3: np.ndarray, internals: np.ndarray, max_total: int,
         tol: float = 1e-9, chunk: int = 1_000_000):
    """Pairs ``(size, A, B)`` with ``e^{A(t)} - log B(t) = 1`` (float) and
    ``size = |A| + |B| + 1 <= max_total``, sorted by size.  ``log`` is
    principal (the library resolved the rows' own branches; the outer log is
    decided again at 50 digits).  ``vals3``/``ok3`` are at ``points_for(t)``;
    pairs whose ``H`` is also 1 at a nearby point are locally trivial and
    dropped."""
    vals, ok = vals3[:, 0], ok3[:, 0]
    a_idx = np.nonzero(ok & (vals.real < 700))[0]
    b_idx = np.nonzero(ok & (np.abs(vals) >= ZERO))[0]
    with np.errstate(all="ignore"):
        X = np.exp(vals[a_idx]) - 1                 # need log B = X
        Y = np.log(vals[b_idx])
    good = np.isfinite(X)
    a_idx, X = a_idx[good], X[good]
    order = np.argsort(Y.real, kind="stable")
    Yr, Ys, bs = Y.real[order], Y[order], b_idx[order]
    found = []
    for c in range(0, len(X), chunk):
        Xc, ac = X[c:c + chunk], a_idx[c:c + chunk]
        w = tol * (1 + np.abs(Xc))
        lo = np.searchsorted(Yr, Xc.real - w)
        hi = np.searchsorted(Yr, Xc.real + w)
        cnt = hi - lo
        if not cnt.sum():
            continue
        ii = np.repeat(np.arange(len(Xc)), cnt)
        jj = np.arange(cnt.sum()) - np.repeat(np.cumsum(cnt) - cnt, cnt) + lo[ii]
        keep = np.abs(Ys[jj] - Xc[ii]) <= w[ii]
        A, B = ac[ii[keep]], bs[jj[keep]]
        size = internals[A].astype(np.int32) + internals[B] + 1
        sel = size <= max_total
        A, B, size = A[sel], B[sel], size[sel]
        with np.errstate(all="ignore"):
            h = np.exp(vals3[A, 1:]) - np.log(vals3[B, 1:])
        trivial = (ok3[A, 1:] & ok3[B, 1:] & (np.abs(h - 1) <= 1e-6)).any(1)
        found.append(np.stack([size[~trivial], A[~trivial], B[~trivial]], 1))
    if not found:
        return np.zeros((0, 3), np.int64)
    out = np.concatenate(found)
    return out[np.lexsort((out[:, 2], out[:, 1], out[:, 0]))]


def seed_one_limit(F: Node, iters: int = 4000):
    """Float iteration of ``F`` from 1: the defining value of ``fix F``."""
    def ev(t, z):
        if isinstance(t, Leaf):
            return 1.0 + 0j if t.id == 0 else z
        return cmath.exp(ev(t.left, z)) - cmath.log(ev(t.right, z))
    z = 1.0 + 0j
    try:
        for _ in range(iters):
            zn = ev(F, z)
            if abs(zn - z) <= 1e-14 * (1 + abs(z)):
                return zn
            z = zn
    except (OverflowError, ValueError, ZeroDivisionError):
        return None
    return None


def constants_table() -> dict:
    """Reference mathematical constants for cross-referencing fixed-point limits."""
    import mpmath as mp
    return {
        "omega": lambda: mp.lambertw(1).real,
        "W(2)": lambda: mp.lambertw(2).real,
        "ln 2": lambda: mp.log(2),
        "1/2": lambda: mp.mpf("0.5"),
        "phi": lambda: (1 + mp.sqrt(5)) / 2,
        "sqrt(2)": lambda: mp.sqrt(2),
        "sqrt(3)": lambda: mp.sqrt(3),
        "sqrt(5)": lambda: mp.sqrt(5),
        "1 + sqrt(2)": lambda: 1 + mp.sqrt(2),
        "pi": lambda: +mp.pi,
        "e": lambda: +mp.e,
        "euler_gamma": lambda: +mp.euler,
        "zeta(3)": lambda: mp.zeta(3),
        "catalan": lambda: +mp.catalan,
        "khinchin": lambda: +mp.khinchin,
        "glaisher": lambda: +mp.glaisher,
        "dottie": lambda: mp.findroot(lambda z: mp.cos(z) - z, mp.mpf("0.739")),
        "e^pi": lambda: mp.exp(mp.pi),
        "pi^e": lambda: mp.pi ** mp.e,
        "ln(pi)": lambda: mp.log(mp.pi),
        "plastic": lambda: mp.findroot(lambda z: z ** 3 - z - 1, mp.mpf("1.3247")),
    }


def identify_constant(val, tol: float = 1e-10) -> tuple[str, float] | None:
    """Match a complex/real value against ``constants_table()`` (at 30 digits)."""
    import mpmath as mp
    with mp.workdps(30):
        v = mp.mpc(val)
        for name, fn in constants_table().items():
            ref = mp.mpc(fn())
            err = abs(v - ref)
            if err <= mp.mpf(tol) * (1 + abs(ref)):
                return name, float(err)
    return None
