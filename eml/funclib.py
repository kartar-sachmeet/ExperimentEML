"""Exhaustive single-variable EML library by internal-node count.

Bottom-up dynamic program over leaves ``1`` and ``x``: level ``n`` holds every
value signature first reached by a tree with ``n`` internal nodes, with that
cheapest tree.  A tree's signature depends only on its children's signatures,
so keeping one cheapest representative per signature is exact: the level at
which a signature appears is the minimal size of *any* tree with that
signature.

Signatures are taken at ``WIDE_PROBES``, which reach ``|Im x| ~ 4.6 > pi``, so
constructions valid only in a strip do not share a class with the global
function they imitate.  Absence of a target's signature up to ``n`` internals
is therefore a lower bound ``n + 1`` on the size of every tree computing the
target (globally or not), with these caveats:

  * trees with an intermediate of modulus >= ``MAX_ABS``, an ``exp`` argument
    outside [EXP_LO, EXP_HI], or a log argument below ``ZERO`` at some probe
    are not enumerated;
  * signatures are compared on a relative 36-bit grid (~1.5e-11) in float64;
    an absolute 1e-7 grid was found to merge distinct exp-tower functions.

Since Exp 8 Gate 0 the branch of ``Log`` on the negative real axis is settled
exactly where the tree's structure proves a value real (``eml.exact_eval``;
before, plain float ``Log`` mislabelled e.g. every tree containing
``L(e - e^e)``).  Rows whose log argument sits on the axis without such a
proof keep *both* branches and are flagged ``amb``; exact and ambiguous rows
are deduplicated separately.  ``find`` uses exact rows only; a lower bound
must also check ``find_ambiguous``.
"""
from __future__ import annotations

import time
from dataclasses import dataclass

import mpmath as mp
import numpy as np

from eml.exact_eval import UNK, exp_exact, leaf_k, log_exact
from eml.keys import value_keys
from eml.tree import EML, Node, one, var

WIDE_PROBES = np.array([0.37 + 0.81j, -1.73 + 0.42j, 2.41 - 1.17j, -0.58 - 2.36j,
                        1.12 + 3.94j, -2.07 - 4.61j, 0.66 - 0.29j, -0.9 + 1.7j])
KEY_BITS = 36        # relative dedup grid (~1.5e-11)
MAX_ABS = 1e10
ZERO = 1e-10
EXP_LO, EXP_HI = -460.0, 700.0
PAIRS_PER_CHUNK = 4_000_000

def keys(v: np.ndarray) -> np.ndarray:
    """(N, P) complex -> int64 key on a relative grid of ``KEY_BITS`` bits."""
    return value_keys(v, bits=KEY_BITS, tiny=ZERO)


def target_signature(fn, probes: np.ndarray = WIDE_PROBES) -> np.ndarray:
    with mp.workdps(30):
        return np.array([complex(fn(mp.mpc(z.real, z.imag))) for z in probes])


@dataclass
class FuncLibrary:
    vals: np.ndarray         # (N, P) complex at ``probes``
    internals: np.ndarray    # (N,) int8
    left: np.ndarray         # (N,) int32; -1 = leaf 1, -2 = leaf x
    right: np.ndarray
    probes: np.ndarray
    level_sizes: list
    k: np.ndarray = None     # (N, P) int8: Im = k*pi exactly, or UNK
    amb: np.ndarray = None   # (N,) bool: rests on an unresolved branch choice

    def __len__(self) -> int:
        return len(self.internals)

    def tree(self, i: int) -> Node:
        l = int(self.left[i])
        if l == -1:
            return one()
        if l == -2:
            return var("x")
        return EML(self.tree(l), self.tree(int(self.right[i])))

    def _close(self, target: np.ndarray, tol: float) -> np.ndarray:
        d = np.abs(self.vals - target[None, :]).max(1)
        return d <= tol * (1 + np.abs(target).max())

    def find(self, target: np.ndarray, tol: float = 1e-7) -> int | None:
        """Cheapest exact (branch-settled) row matching ``target``."""
        close = self._close(target, tol)
        if self.amb is not None:
            close &= ~self.amb
        ok = np.nonzero(close)[0]
        return None if not len(ok) else int(ok[np.argmin(self.internals[ok])])

    def find_ambiguous(self, target: np.ndarray, tol: float = 1e-7) -> int | None:
        """Cheapest ambiguous row matching ``target``: it may be the target on
        the branch the floats cannot settle, so a lower bound stops there."""
        if self.amb is None:
            return None
        ok = np.nonzero(self._close(target, tol) & self.amb)[0]
        return None if not len(ok) else int(ok[np.argmin(self.internals[ok])])

    @classmethod
    def build(cls, max_internals: int, probes: np.ndarray = WIDE_PROBES,
              verbose: bool = False) -> "FuncLibrary":
        P = len(probes)
        levels = [np.vstack([np.ones(P, complex), probes])]
        klev = [np.vstack([np.zeros(P, np.int8), leaf_k(probes)])]
        alev = [np.zeros(2, bool)]
        lefts, rights = [np.array([-1, -2], np.int32)], [np.array([-1, -2], np.int32)]
        offsets = [0]
        seen_exact = np.sort(keys(levels[0]))
        seen_any = seen_exact.copy()
        total = 2
        for n in range(1, max_internals + 1):
            t0 = time.monotonic()
            parts = []          # (vals, k, amb, left, right) candidates
            for i in range(n):
                A, B = levels[i], levels[n - 1 - i]
                kA, kB = klev[i], klev[n - 1 - i]
                aA, aB = alev[i], alev[n - 1 - i]
                ia = offsets[i] + np.arange(len(A))
                ib = offsets[n - 1 - i] + np.arange(len(B))
                oka = ((A.real > EXP_LO) & (A.real < EXP_HI)).all(1)
                okb = (np.abs(B) >= ZERO).all(1)
                A, kA, aA, ia = A[oka], kA[oka], aA[oka], ia[oka]
                B, kB, aB, ib = B[okb], kB[okb], aB[okb], ib[okb]
                if not len(A) or not len(B):
                    continue
                eA, realA = exp_exact(A, kA)
                lB, kL, site, lB_alt = log_exact(B, kB)
                site_row = site.any(1)
                alt_rows = np.nonzero(site_row)[0]
                step = max(1, PAIRS_PER_CHUNK // len(B))
                for lo in range(0, len(A), step):
                    sl = slice(lo, lo + step)
                    with np.errstate(all="ignore"):
                        v = eA[sl, None, :] - lB[None, :, :]
                    kv = np.where(realA[sl, None, :] & (kL[None, :, :] != UNK),
                                  -kL[None, :, :].astype(np.int16), UNK).astype(np.int8)
                    exact = kv != UNK
                    v = np.where(exact, v.real + 1j * np.pi * kv, v)
                    am = aA[sl, None] | aB[None, :] | site_row[None, :]
                    na = v.shape[0]
                    v, kv, am = v.reshape(-1, P), kv.reshape(-1, P), am.reshape(-1)
                    li = np.repeat(ia[sl], len(B)).astype(np.int32)
                    ri = np.tile(ib, na).astype(np.int32)
                    if len(alt_rows):
                        with np.errstate(all="ignore"):
                            w = (eA[sl, None, :] - lB_alt[None, alt_rows, :]).reshape(-1, P)
                        v = np.concatenate([v, w])
                        kv = np.concatenate([kv, np.full(w.shape, UNK, np.int8)])
                        am = np.concatenate([am, np.ones(len(w), bool)])
                        li = np.concatenate([li, np.repeat(ia[sl], len(alt_rows)).astype(np.int32)])
                        ri = np.concatenate([ri, np.tile(ib[alt_rows], na).astype(np.int32)])
                    ok = np.isfinite(v).all(1) & (np.abs(v) < MAX_ABS).all(1)
                    pos = np.nonzero(ok)[0]
                    v, kv, am, li, ri = v[pos], kv[pos], am[pos], li[pos], ri[pos]
                    k = keys(v)
                    _, f = np.unique(k, return_index=True)
                    # Keep the first exact and the first ambiguous row per key.
                    f = np.union1d(f, np.nonzero(~am)[0][np.unique(k[~am], return_index=True)[1]])
                    f = f[np.where(am[f], ~np.isin(k[f], seen_any), ~np.isin(k[f], seen_exact))]
                    parts.append((v[f], kv[f], am[f], k[f], li[f], ri[f]))
            v, kv, am, k, li, ri = (np.concatenate(x) for x in zip(*parts))
            ex = np.nonzero(~am)[0]
            fe = ex[np.unique(k[ex], return_index=True)[1]]
            ab = np.nonzero(am)[0]
            fa = ab[np.unique(k[ab], return_index=True)[1]]
            fa = fa[~np.isin(k[fa], k[fe])]
            f = np.sort(np.concatenate([fe, fa]))
            levels.append(v[f])
            klev.append(kv[f])
            alev.append(am[f])
            lefts.append(li[f])
            rights.append(ri[f])
            seen_exact = np.union1d(seen_exact, k[fe])
            seen_any = np.union1d(seen_any, k[f])
            offsets.append(total)
            total += len(f)
            if verbose:
                print(f"  x-functions with {n:2d} internals: {len(f):10d}  "
                      f"({len(fa)} ambiguous)  ({time.monotonic() - t0:.1f}s)", flush=True)
        internals = np.concatenate([np.full(len(v), n, np.int8) for n, v in enumerate(levels)])
        return cls(np.concatenate(levels), internals, np.concatenate(lefts),
                   np.concatenate(rights), probes, [len(v) for v in levels],
                   np.concatenate(klev), np.concatenate(alev))
