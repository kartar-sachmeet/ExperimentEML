"""Exp 8 boundary counterexample search.

A candidate ``lhs = rhs`` whose two sides agree modulo ``2*pi*i`` has an
integer *defect* ``D = (lhs - rhs) / (2*pi*i)`` that is piecewise constant:
it can only jump where some ``Log`` argument crosses the negative real axis.
Uniform random points miss the cells of ``D`` that are thin (the size-5
real-line rule the n=6 soundness re-check caught fails only in a band next
to such a crossing on the imaginary axis).

So, for each claimed stratum, walk random lines inside the stratum, find
every point where a ``Log`` argument of either side crosses the cut, locate
it by bisection, and test the identity at a ladder of offsets on both sides
of the crossing.  Every float mismatch is re-checked at 50 digits
(``eml.laws._mp_compare``) before it counts.
"""
from __future__ import annotations

import numpy as np

from eml.lawlib import STRATA, sample, vec_eval
from eml.tree import EML, Leaf, Node

N_LINES = 192            # random lines per stratum
N_STEPS = 97             # grid points per line
SPAN = 2.0               # line parameter t in [-SPAN, SPAN]
BISECT = 48
MAX_CROSSINGS = 96       # per site (a random subset beyond this)
OFFSETS = np.array([1e-9, 1e-6, 1e-4, 1e-3, 1e-2, 3e-2, 0.1, 0.25])
RADIUS = 5.0


def log_sites(*trees: Node) -> list:
    """Every distinct ``Log`` argument (right child) of the trees, except ``1``."""
    out: list = []

    def walk(t):
        if isinstance(t, EML):
            walk(t.left)
            walk(t.right)
            r = t.right
            if not (isinstance(r, Leaf) and r.id == 0) and r not in out:
                out.append(r)
    for t in trees:
        walk(t)
    return out


def _direction(stratum: str, rng, n: int) -> np.ndarray:
    if stratum in ("pos_real", "neg_real"):
        return rng.choice([-1.0, 1.0], n) + 0j
    if stratum == "imag_axis":
        return 1j * rng.choice([-1.0, 1.0], n)
    d = rng.normal(size=n) + 1j * rng.normal(size=n)
    return d / np.abs(d)


def inside(z: np.ndarray, stratum: str) -> np.ndarray:
    """Points of the stratum's sampling region (open, bounded by ``RADIUS``)."""
    ok = np.abs(z) <= RADIUS
    if stratum == "strip":
        ok &= np.abs(z.imag) < np.pi
    elif stratum == "right_half":
        ok &= z.real > 0
    elif stratum == "pos_real":
        ok &= z.real > 1e-3
    elif stratum == "neg_real":
        ok &= z.real < -1e-3
    elif stratum == "imag_axis":
        ok &= np.abs(z.imag) > 1e-3
    elif stratum == "generic":
        ok &= np.abs(z) > 1e-3
    return ok


_LINES: dict = {}
SEED = 3000


def lines(stratum: str):
    """Deterministic random lines ``x0 + t*dx`` (likewise y, z) in a stratum:
    ``(starts, directions)``, each of shape ``(3, N_LINES)``."""
    key = (stratum, SEED)
    if key not in _LINES:
        rng = np.random.default_rng(SEED + STRATA.index(stratum))
        x0, y0 = sample(stratum, rng, N_LINES), sample(stratum, rng, N_LINES)
        dx, dy = _direction(stratum, rng, N_LINES), _direction(stratum, rng, N_LINES)
        z0, dz = sample(stratum, rng, N_LINES), _direction(stratum, rng, N_LINES)
        _LINES[key] = (np.stack([x0, y0, z0]), np.stack([dx, dy, dz]))
    return _LINES[key]


def _at(starts, dirs, t, idx=None):
    if idx is not None:
        starts, dirs = starts[:, idx], dirs[:, idx]
    return starts + t * dirs


def crossings(lhs: Node, rhs: Node, stratum: str, rng=None) -> np.ndarray:
    """Test points next to every place where a ``Log`` argument of either
    side crosses the negative real axis along the stratum's lines: an array
    of shape ``(3, m)`` holding x, y, z (``m`` may be 0)."""
    return crossings_at(log_sites(lhs, rhs), stratum, rng)


def crossings_at(sites, stratum: str, rng=None) -> np.ndarray:
    """``crossings`` for an explicit list of ``Log`` arguments (trees)."""
    P0, D = lines(stratum)
    t = np.linspace(-SPAN, SPAN, N_STEPS)
    P = P0[:, :, None] + t[None, None, :] * D[:, :, None]       # (3, lines, steps)
    ok = inside(P[0], stratum) & inside(P[1], stratum) & inside(P[2], stratum)
    memo: dict = {}
    xf, yf, zf = (P[i].ravel() for i in range(3))
    rng = rng or np.random.default_rng(0)
    found_t, found_line = [], []
    for site in sites:
        v, _, bad, _ = vec_eval(site, xf, yf, memo, zf)
        v, bad = v.reshape(ok.shape), bad.reshape(ok.shape) | ~ok
        with np.errstate(invalid="ignore"):
            s = np.sign(v.imag)
            hit = (v.real[:, :-1] < 0) & (v.real[:, 1:] < 0) & (s[:, :-1] * s[:, 1:] < 0) \
                & ~bad[:, :-1] & ~bad[:, 1:]
        li, si = np.nonzero(hit)
        if len(li) > MAX_CROSSINGS:
            pick = np.sort(rng.choice(len(li), MAX_CROSSINGS, replace=False))
            li, si = li[pick], si[pick]
        if not len(li):
            continue
        lo, hi = t[si].copy(), t[si + 1].copy()
        s_lo = np.sign(v.imag[li, si])
        for _ in range(BISECT):
            mid = 0.5 * (lo + hi)
            q = _at(P0, D, mid, li)
            w, _, _, _ = vec_eval(site, q[0], q[1], z=q[2])
            same = np.sign(w.imag) == s_lo
            lo, hi = np.where(same, mid, lo), np.where(same, hi, mid)
        found_t.append(0.5 * (lo + hi))
        found_line.append(li)
    if not found_t:
        return np.zeros((3, 0), complex)
    tc, lc = np.concatenate(found_t), np.concatenate(found_line)
    off = np.concatenate([-OFFSETS, OFFSETS])
    tt = (tc[:, None] + off[None, :]).ravel()
    q = _at(P0, D, tt, np.repeat(lc, len(off)))
    keep = inside(q[0], stratum) & inside(q[1], stratum) & inside(q[2], stratum)
    return q[:, keep]


def search(lhs: Node, rhs: Node, stratum: str, mp_compare, suspect: float = 1e-7,
           recheck: int = 4):
    """A counterexample ``(x, y, z)`` next to a cut crossing, or ``None``.

    ``mp_compare(lhs, rhs, x, y, z)`` is the 50-digit judge
    (``'equal'``/``'differ'``/``'ambiguous'``/``None``).
    """
    pts = crossings(lhs, rhs, stratum)
    if not pts.shape[1]:
        return None
    a, _, ba, aa = vec_eval(lhs, pts[0], pts[1], z=pts[2])
    b, _, bb, ab = vec_eval(rhs, pts[0], pts[1], z=pts[2])
    ev = ~(ba | aa | bb | ab)
    with np.errstate(all="ignore"):
        err = np.where(ev, np.abs(a - b) / (1 + np.abs(b)), 0.0)
    for i in np.argsort(-err)[:recheck]:
        if err[i] <= suspect:
            break
        if mp_compare(lhs, rhs, pts[0, i], pts[1, i], pts[2, i]) == "differ":
            return tuple(complex(v) for v in pts[:, i])
    return None
