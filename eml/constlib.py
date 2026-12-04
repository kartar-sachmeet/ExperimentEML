"""Exhaustive library of EML constants: trees whose only leaf is ``1``.

Constant trees are a tiny slice of tree space (one leaf symbol instead of
three), and deduplicating by value keeps growth near 3x per internal node, so
they can be enumerated far deeper than the Exp 4 registry, which truncated
constants at depth 3.  Entry ``i`` is either the leaf (``left[i] == -1``) or
``eml(entry[left[i]], entry[right[i]])``; the first tree found for a value is
the one kept, so every entry is a cheapest tree for its value.

Dedup is on a *relative* grid of ``MANT_BITS`` mantissa bits (~1e-14).  Real
constants crowd onto a line, so a coarse absolute grid merges genuinely
different values: on a 1e-8 grid, -log 2 (16 internals) was folded into a
9-internal impostor -0.69314717623...  A fine grid can only split equal values
that were computed with large float error, which costs memory, not
correctness.  Report minimal sizes through ``min_internals``, which re-checks
the candidate at 50 digits.

Values are complex128, with the branch of ``Log`` on the negative real axis
settled by ``eml.exact_eval``: each entry carries ``k`` (``Im = k*pi`` exactly,
when its structure proves it) and an ``amb`` flag.  Where a log argument sits
on the axis without such a proof, *both* branches are kept, flagged ``amb``;
exact and ambiguous entries are deduplicated separately, so the library is a
superset of the true values (sound for lower bounds) while ``min_internals``
reports only exact entries.  (Before Exp 8 an imaginary-part snap chose the
``+i*pi`` side, which is right only when the value is exactly real.)  Every
construction built from this library still has to pass ``strict_verify``; the
floats here are search keys, not evidence.
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from eml.exact_eval import UNK, eml_exact
from eml.keys import value_keys
from eml.tree import EML, Node, one

MANT_BITS = 46       # relative dedup grid
TINY = 1e-12         # |v| below this is snapped to an exact 0
MAX_ABS = 1e10       # larger values are dropped
SNAP = 1e-10         # relative imaginary-part snap
ZERO = 1e-10         # |b| below this is treated as an exact zero (no log)
EXP_LO, EXP_HI = -460.0, 700.0   # keep exp(a) away from underflow/overflow

def _keys(v: np.ndarray) -> np.ndarray:
    return value_keys(v, bits=MANT_BITS, tiny=TINY)


def _snap(v: np.ndarray) -> np.ndarray:
    small = np.abs(v.imag) < SNAP * (1 + np.abs(v.real))
    v = np.where(small, v.real + 0j, v)
    return np.where(np.abs(v) < TINY, 0j, v)


@dataclass
class ConstLibrary:
    vals: np.ndarray        # (N,) complex
    internals: np.ndarray   # (N,) int
    left: np.ndarray        # (N,) int, -1 for the leaf
    right: np.ndarray
    k: np.ndarray = None    # (N,) int8: Im = k*pi exactly, or exact_eval.UNK
    amb: np.ndarray = None  # (N,) bool: rests on an unresolved branch choice

    def __len__(self) -> int:
        return len(self.vals)

    def tree(self, i: int) -> Node:
        if self.left[i] < 0:
            return one()
        return EML(self.tree(int(self.left[i])), self.tree(int(self.right[i])))

    @classmethod
    def build(cls, max_internals: int, verbose: bool = False) -> "ConstLibrary":
        vals = [np.array([1 + 0j])]
        ks, ambs = [np.array([0], np.int8)], [np.array([False])]
        idx = [np.array([0])]
        lefts, rights = [np.array([-1])], [np.array([-1])]
        key0 = _keys(vals[0])
        seen_exact, seen_any = np.sort(key0), np.sort(key0)
        offset = 1
        for n in range(1, max_internals + 1):
            t0 = time.monotonic()
            vs, kk, aa, ls, rs = [], [], [], [], []
            for i in range(n):
                a, b = vals[i], vals[n - 1 - i]
                ka, kb = ks[i], ks[n - 1 - i]
                am_a, am_b = ambs[i], ambs[n - 1 - i]
                ia, ib = idx[i], idx[n - 1 - i]
                okb = np.abs(b) >= ZERO
                oka = (a.real > EXP_LO) & (a.real < EXP_HI)
                a, ka, am_a, ia = a[oka], ka[oka], am_a[oka], ia[oka]
                b, kb, am_b, ib = b[okb], kb[okb], am_b[okb], ib[okb]
                if not len(a) or not len(b):
                    continue
                v, kv, site, v_alt = eml_exact(a[:, None], ka[:, None], b[None, :], kb[None, :])
                inherited = am_a[:, None] | am_b[None, :]
                for val, kval, flag, mask in ((v, kv, inherited | site, None), (v_alt, None, None, site)):
                    ok = np.isfinite(val) & (np.abs(val) < MAX_ABS)
                    if mask is not None:
                        ok &= mask
                    ai, bi = np.nonzero(ok)
                    vs.append(val[ai, bi])
                    kk.append(kval[ai, bi] if kval is not None else np.full(len(ai), UNK, np.int8))
                    aa.append(flag[ai, bi] if flag is not None else np.ones(len(ai), bool))
                    ls.append(ia[ai])
                    rs.append(ib[bi])
            v = _snap(np.concatenate(vs))
            kv, am = np.concatenate(kk), np.concatenate(aa)
            l, r = np.concatenate(ls), np.concatenate(rs)
            key = _keys(v)
            # Exact entries first (dedup against exact entries only), then
            # ambiguous ones (dedup against everything).
            keep = []
            ex = np.nonzero(~am)[0]
            _, f = np.unique(key[ex], return_index=True)
            f = ex[f]
            keep.append(f[~np.isin(key[f], seen_exact)])
            exact_keys = key[f]
            amb_i = np.nonzero(am)[0]
            _, f = np.unique(key[amb_i], return_index=True)
            f = amb_i[f]
            f = f[~np.isin(key[f], seen_any) & ~np.isin(key[f], exact_keys)]
            keep.append(f)
            fresh = np.sort(np.concatenate(keep))
            seen_exact = np.union1d(seen_exact, key[fresh][~am[fresh]])
            seen_any = np.union1d(seen_any, key[fresh])
            vals.append(v[fresh])
            ks.append(kv[fresh])
            ambs.append(am[fresh])
            idx.append(np.arange(offset, offset + len(fresh)))
            lefts.append(l[fresh])
            rights.append(r[fresh])
            offset += len(fresh)
            if verbose:
                print(f"  constants with {n:2d} internals: {len(fresh):9d}  "
                      f"({int(am[fresh].sum())} ambiguous)  "
                      f"({time.monotonic() - t0:.1f}s)", flush=True)
        internals = np.concatenate([np.full(len(v), n) for n, v in enumerate(vals)])
        return cls(np.concatenate(vals), internals, np.concatenate(lefts),
                   np.concatenate(rights), np.concatenate(ks), np.concatenate(ambs))

    def scan(self, value, tol: float = 1e-9) -> dict:
        """Smallest verified entry equal to ``value``, and the smallest entry
        that matches numerically but whose branch cannot be settled.

        Every numerical match, flagged or not, is re-checked by the
        branch-exact 50-digit evaluator (``strict_verify._eval``), which
        settles most rows the vector kernel had to flag.  ``ambiguous_at`` is
        where a lower bound must stop.  ``value`` is a zero-argument callable
        returning an mpmath number (exact check to 1e-30) or a plain number
        (1e-13 relative).
        """
        import mpmath as mp
        from eml.strict_verify import _eval, _Reject
        exact = callable(value)
        with mp.workdps(50):          # mpc() rounds to the working precision
            want = mp.mpc(value() if exact else value)
            tol50 = mp.mpf("1e-30") if exact else mp.mpf("1e-13")
        v = complex(want)
        cand = np.nonzero(np.abs(self.vals - v) <= tol * (1 + abs(v)))[0]
        out = {"min": None, "ambiguous_at": None}
        for i in cand[np.argsort(self.internals[cand], kind="stable")]:
            try:
                with mp.workdps(50):
                    got = _eval(self.tree(int(i)), {})
                    if abs(got - want) <= tol50 * (1 + abs(want)):
                        out["min"] = int(self.internals[i]), int(i)
                        return out
            except _Reject as exc:
                if str(exc).startswith("cut-ambiguous") and out["ambiguous_at"] is None:
                    out["ambiguous_at"] = int(self.internals[i])
        return out

    def min_internals(self, value, tol: float = 1e-9):
        """Smallest verified entry equal to ``value`` (see ``scan``)."""
        return self.scan(value, tol)["min"]

    def save(self, path: str | Path) -> None:
        np.savez_compressed(path, vals=self.vals, internals=self.internals,
                            left=self.left, right=self.right, k=self.k, amb=self.amb)

    @classmethod
    def load(cls, path: str | Path) -> "ConstLibrary":
        z = np.load(path)
        return cls(z["vals"], z["internals"], z["left"], z["right"],
                   z["k"] if "k" in z else None, z["amb"] if "amb" in z else None)

    @classmethod
    def cached(cls, max_internals: int, cache_dir: str | Path, verbose: bool = False):
        path = Path(cache_dir) / f"constlib_exact_{max_internals}.npz"
        if path.exists():
            return cls.load(path)
        lib = cls.build(max_internals, verbose=verbose)
        path.parent.mkdir(parents=True, exist_ok=True)
        lib.save(path)
        return lib
