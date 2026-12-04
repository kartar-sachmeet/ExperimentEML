"""Rational EML trees: infinite trees with finitely many distinct subtrees.

The simplest kind is ``fix F = F(F(F(...)))`` for a one-variable tree ``F(x)``:
the leaf ``x`` is a back-edge to the root.  Its value is ``lim F^k(1)``.  The
truncations ``F^k(1)`` are ordinary finite constant trees with ``k*|F|``
internals, so the value is a limit of EML constants, and it exists when the
iteration settles on an attracting fixed point of ``F``.

This is where the self-similar ("fractal") side of EML lives.  The left slot
of ``eml`` expands (iterating ``eml(z, c)`` is the exponential family
``lambda*e^z`` with ``lambda = 1/c``, whose Julia sets are fractals), and the
right slot contracts (``eml(a, z)`` has derivative ``-1/z``), so fixed points
of mixed trees can be attracting.  Examples: ``fix eml(1, x) = W(e^e)`` and
``fix exp(-x) = Omega = W(1)``; no finite tree with <= 19 internals gives
Omega (exp8_fixed_constants).

Grades: a sweep limit is float evidence; ``refine`` re-solves ``F(z) = z`` at
50 digits with the branch-exact evaluator (cut-ambiguous points are rejected,
not resolved by roundoff) and checks ``|F'(z)| < 1``.  Nothing here is a Lean
proof.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import mpmath as mp
import numpy as np

from eml.keys import value_keys
from eml.tree import EML, Node, one, var

CONV_TOL = 1e-13      # |F(z) - z| <= CONV_TOL * (1 + |z|) counts as converged
AGREE_TOL = 1e-9      # seeds agree on the limit
SEEDS = (1.0 + 0j, 0.5 + 0.5j, 2.0 + 0j)   # seed 1 defines the value; the others test robustness


@lru_cache(maxsize=None)
def shapes(n: int) -> tuple:
    """Every binary tree shape with ``n`` internals (``None`` is a leaf)."""
    if n == 0:
        return (None,)
    return tuple((l, r) for k in range(n) for l in shapes(k) for r in shapes(n - 1 - k))


def _program(shape) -> list:
    """Postfix program: ``j`` pushes leaf ``j`` (left to right), ``-1`` applies eml."""
    prog, count = [], [0]

    def walk(s):
        if s is None:
            prog.append(count[0])
            count[0] += 1
        else:
            walk(s[0])
            walk(s[1])
            prog.append(-1)
    walk(shape)
    return prog


def tree_of(shape, bits: int) -> Node:
    """The tree with ``shape`` whose leaf ``j`` is ``x`` if bit ``j`` is set, else ``1``."""
    count = [0]

    def build(s):
        if s is None:
            j = count[0]
            count[0] += 1
            return var("x") if bits >> j & 1 else one()
        left = build(s[0])
        return EML(left, build(s[1]))
    return build(shape)


def _apply(prog, mask, z):
    """Evaluate one shape for all labelings at once: ``mask`` (B, m) bool, ``z`` (B, S)."""
    stack = []
    for op in prog:
        if op >= 0:
            stack.append(np.where(mask[:, op, None], z, 1.0 + 0j))
        else:
            b = stack.pop()
            a = stack.pop()
            stack.append(np.exp(a) - np.log(b))
    return stack[0]


@dataclass
class SweepRow:
    size: int
    shape: tuple
    bits: int
    value: complex      # limit from seed 1
    robust: bool        # every seed converged to the same limit

    def tree(self) -> Node:
        return tree_of(self.shape, self.bits)


def sweep_shape(shape, size: int, max_iter: int = 600, check_every: int = 25):
    """Iterate every labeling of ``shape`` that uses ``x``.  Returns
    ``(bits, limits, robust)`` for the labelings whose seed-1 iteration
    converged, and the count of labelings."""
    m = size + 1
    bits = np.arange(1, 1 << m, dtype=np.int64)
    mask = (bits[:, None] >> np.arange(m)) & 1 == 1
    prog = _program(shape)
    z = np.broadcast_to(np.array(SEEDS), (len(bits), len(SEEDS))).copy()
    act = np.arange(len(bits))
    with np.errstate(all="ignore"):
        for it in range(max_iter):
            z[act] = _apply(prog, mask[act], z[act])
            if (it + 1) % check_every == 0:
                za = z[act]
                fz = _apply(prog, mask[act], za)
                done = ((np.abs(fz - za) <= CONV_TOL * (1 + np.abs(za))) | ~np.isfinite(za)).all(axis=1)
                act = act[~done]
                if not len(act):
                    break
        fz = _apply(prog, mask, z)
        conv = np.isfinite(z) & np.isfinite(fz) & (np.abs(fz - z) <= CONV_TOL * (1 + np.abs(z)))
        ok = conv[:, 0]
        robust = conv.all(axis=1) & (np.abs(z - z[:, :1]) <= AGREE_TOL * (1 + np.abs(z[:, :1]))).all(axis=1)
    return bits[ok], z[ok, 0], robust[ok], len(bits)


KEY_BITS = 40         # float dedup grid for limits (~1e-12 relative)
NEAR_TOL = 1e-6       # rows this close to a target are kept undeduplicated
_TARGETS = np.zeros(0, complex)


def _sweep_job(args):
    n, si = args
    b, v, r, total = sweep_shape(shapes(n)[si], n)
    near = []
    if len(_TARGETS) and len(v):
        d = np.abs(v[:, None] - _TARGETS[None, :]) <= NEAR_TOL * (1 + np.abs(_TARGETS[None, :]))
        for i, t in zip(*np.nonzero(d)):
            near.append((int(t), n, si, int(b[i]), complex(v[i])))
    keys = value_keys(v, bits=KEY_BITS) if len(v) else np.zeros(0, np.int64)
    _, first = np.unique(keys, return_index=True)       # first labeling per limit
    first.sort()
    return si, keys[first], b[first], v[first], r[first], total, len(v), int(r.sum()), near


def sweep(max_size: int, verbose: bool = False, workers: int | None = None, targets=()):
    """Distinct limits of ``fix F`` over all one-variable ``F`` with <= ``max_size``
    internals, each kept with its first (smallest, then shape-, then
    labeling-ordered) ``F``.  "Distinct" is at float resolution
    (``KEY_BITS``): two limits closer than ~1e-12 relative share a row, so
    target matching must not go through this dedup.  Every row within
    ``NEAR_TOL`` of a ``targets`` value is returned in ``near`` instead.

    Returns ``(rows, stats, near)``; ``stats[n]`` counts trees, converged,
    robust and new limits at size ``n``; ``near[t]`` lists ``SweepRow``s
    near target ``t`` in size order."""
    from multiprocessing import get_context
    global _TARGETS
    _TARGETS = np.array([complex(t) for t in targets], dtype=complex)
    seen: dict[int, SweepRow] = {}
    near: dict[int, list] = {t: [] for t in range(len(_TARGETS))}
    stats = {}
    with get_context("fork").Pool(workers) as pool:
        for n in range(1, max_size + 1):
            jobs = [(n, si) for si in range(len(shapes(n)))]
            res = sorted(pool.imap_unordered(_sweep_job, jobs, chunksize=4), key=lambda t: t[0])
            tot = conv = rob = new = 0
            for si, keys, b, v, r, t, c, rb, nr in res:
                tot, conv, rob = tot + t, conv + c, rob + rb
                for key, bb, vv, rr in zip(keys.tolist(), b.tolist(), v.tolist(), r.tolist()):
                    if key not in seen:
                        seen[key] = SweepRow(n, shapes(n)[si], bb, vv, rr)
                        new += 1
                for ti, nn, ssi, bb, vv in nr:
                    near[ti].append(SweepRow(nn, shapes(nn)[ssi], bb, vv, False))
            stats[n] = {"trees": tot, "converged": conv, "robust": rob, "new_limits": new}
            if verbose:
                print(f"  size {n:2d}: {tot:>11,} F  {conv:>10,} converge  {rob:>10,} robust  "
                      f"{new:>9,} new limits", flush=True)
    return list(seen.values()), stats, near


def _f(F: Node):
    from eml.strict_verify import _eval
    return lambda z: _eval(F, {"x": z})


def refine(F: Node, z0: complex, dps: int = 50) -> dict:
    """Re-solve ``F(z) = z`` at ``dps`` digits from the float limit ``z0``, with
    the branch-exact evaluator.  ``status`` is ``ok`` (an attracting fixed
    point), ``ambiguous`` (a log argument on the cut), ``not-attracting`` or
    ``failed``."""
    from eml.strict_verify import _Reject
    f = _f(F)
    with mp.workdps(dps + 10):
        try:
            z = mp.mpc(z0)
            if z.imag == 0 or abs(z.imag) < 1e-12 * (1 + abs(z.real)):
                # Real seed and a real limit: iterate on the real line, where
                # the value is exactly real and the evaluator can settle cuts.
                z = mp.mpf(z.real)
            for _ in range(3000):                 # fixed-point iteration: the definition
                zn = f(z)
                if isinstance(z, mp.mpf) and abs(mp.im(zn)) <= mp.mpf(10) ** (-dps):
                    zn = mp.re(zn)
                if abs(zn - z) <= mp.mpf(10) ** (-dps - 5) * (1 + abs(z)):
                    z = zn
                    break
                z = zn
            else:
                # Slow contraction: finish with a secant solve from the iterate.
                z = mp.findroot(lambda t: f(t) - t, z, tol=mp.mpf(10) ** (-2 * dps))
            resid = abs(f(z) - z)
            deriv = abs(mp.diff(f, z)) if isinstance(z, mp.mpf) else abs(
                (f(z + mp.mpf(10) ** (-dps // 2)) - f(z)) / mp.mpf(10) ** (-dps // 2))
        except _Reject as exc:
            return {"status": "ambiguous" if str(exc).startswith("cut-ambiguous") else "failed",
                    "reason": str(exc)}
        except (ValueError, ZeroDivisionError, OverflowError) as exc:
            return {"status": "failed", "reason": str(exc)}
        if resid > mp.mpf(10) ** (-dps + 5) * (1 + abs(z)):
            return {"status": "failed", "reason": f"residual {mp.nstr(resid, 3)}"}
        status = "ok" if deriv < 1 else "not-attracting"
        return {"status": status, "value": mp.mpc(z), "deriv": float(deriv)}


CONFIRM_DPS = 300


def confirm(F: Node, value, other, dps: int = CONFIRM_DPS) -> bool:
    """Re-solve ``F(z) = z`` at ``dps`` digits from a refined ``value`` and
    check it against ``other()`` (a zero-argument callable evaluated at that
    precision) to ``10^-(dps - 20)``.

    A 50-digit match is not enough: ``exp(e - e^(e^(e^z)))`` is ~1e-147 near
    omega, so ``fix exp(exp(e - e^(e^(e^x))) - x)`` agrees with omega to 146
    digits without being equal.  Escalation catches gaps above 1e-280; deeper
    towers can hide smaller ones, so a match here is still evidence, not proof.
    """
    from eml.strict_verify import _Reject
    f = _f(F)
    with mp.workdps(dps + 20):
        try:
            z = mp.mpc(value)
            if z.imag == 0:
                z = mp.mpf(z.real)
                g = lambda t: mp.re(f(t)) - t if abs(mp.im(f(t))) < mp.mpf(10) ** (-dps) else f(t) - t
            else:
                g = lambda t: f(t) - t
            z = mp.findroot(g, z, tol=mp.mpf(10) ** (-2 * dps))
            want = mp.mpc(other())
        except (_Reject, ValueError, ZeroDivisionError, OverflowError):
            return False
        return abs(z - want) <= mp.mpf(10) ** (-(dps - 20)) * (1 + abs(want))


class FiniteIndex:
    """Fast float lookup of values in a ``ConstLibrary``, confirmed at 50 digits."""

    def __init__(self, lib):
        self.lib = lib
        self.order = np.argsort(lib.vals.real, kind="stable")
        self.re = lib.vals.real[self.order]

    def candidates(self, v: complex, tol: float = 1e-9) -> np.ndarray:
        if not (abs(v.real) < 1e12 and abs(v.imag) < 1e12):     # library stops at |v| <= 1e10
            return np.zeros(0, np.int64)
        w = tol * (1 + abs(v))
        lo, hi = np.searchsorted(self.re, [v.real - w, v.real + w])
        idx = self.order[lo:hi]
        idx = idx[np.abs(self.lib.vals[idx] - v) <= w]
        return idx[np.argsort(self.lib.internals[idx], kind="stable")]

    def min_internals(self, value: mp.mpc, accept=None):
        """Smallest exact library entry equal to ``value`` (to 1e-30) for which
        ``accept(tree)`` holds (the precision-escalation check), or None."""
        from eml.strict_verify import _eval, _Reject
        for i in self.candidates(complex(value)):
            tree = self.lib.tree(int(i))
            try:
                with mp.workdps(50):
                    got = _eval(tree, {})
                    if abs(got - value) > mp.mpf("1e-30") * (1 + abs(value)):
                        continue
            except _Reject:
                continue
            if accept is None or accept(tree):
                return int(self.lib.internals[i]), int(i)
        return None


def box_counts(vals: np.ndarray, radius: float = 4.0, levels=range(0, 16)) -> dict:
    """Occupied boxes of side ``2*radius/2^j`` among ``vals`` inside the square
    ``|Re|, |Im| <= radius``, per level ``j``."""
    v = vals[np.isfinite(vals) & (np.abs(vals.real) <= radius) & (np.abs(vals.imag) <= radius)]
    out = {"points": int(len(v))}
    for j in levels:
        cells = 1 << j
        ix = np.minimum(((v.real + radius) / (2 * radius) * cells).astype(np.int64), cells - 1)
        iy = np.minimum(((v.imag + radius) / (2 * radius) * cells).astype(np.int64), cells - 1)
        out[j] = int(len(np.unique(ix * cells + iy)))
    return out
