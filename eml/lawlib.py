"""Exp 8 term enumerator: every EML tree over a leaf set, with values on
domain strata.

An identity of ``eml(a, b) = exp(a) - Log(b)`` may hold everywhere, or only
on part of the plane: ``L(exp z) = z`` needs ``|Im z| < pi``; ``L(z) = Log z``
fails on the negative real axis.  So every tree is evaluated on six
**strata**, each a separate probe set (both variables drawn from it):

* ``generic``    complex, ``|z| <= 5``, several points with ``|Im z| > pi``;
* ``strip``      ``|Im z| < pi``;
* ``right_half`` ``Re z > 0``, several points with ``|Im z| > pi``;
* ``pos_real``, ``neg_real``, ``imag_axis``.

Each stratum has ``N_MAIN`` main probes (signatures) and ``N_HOLD`` held-out
probes (a second filter).  Values use the branch-exact numpy kernel
(``eml.exact_eval``).  A value is *bad* at a point if it is non-finite, has
modulus above ``MAX_ABS``, takes ``exp`` of an argument outside
``[EXP_LO, EXP_HI]`` (overflow, or an underflow artifact that fakes
``exp(a) = 0``), or ``Log`` of something below ``ZERO``; it is *ambiguous*
if a log argument sits on the negative real axis without an exactness proof.

Unlike ``eml.funclib`` the library keeps **every** tree, not one per class:
each member of a class is a candidate identity ``member = representative``.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import cached_property

import numpy as np

from eml.exact_eval import eml_exact, leaf_k
from eml.godel import godel_encode
from eml.keys import value_keys
from eml.tree import EML, LEAF_IDS, Leaf, Node

STRATA = ("generic", "strip", "right_half", "pos_real", "neg_real", "imag_axis")
N_MAIN, N_HOLD = 6, 4
MAX_ABS = 1e10
ZERO = 1e-10
EXP_LO, EXP_HI = -460.0, 700.0
KEY_BITS = 36           # relative signature grid (~1.5e-11), as in eml.funclib
CHUNK = 2_000_000

# Hand-picked main probes: every stratum that allows it reaches |Im| > pi,
# both signs of Re, and avoids 0, 1, e and e^e.  x and y use different points.
_MAIN = {
    "generic": ([0.37 + 0.81j, -1.73 + 0.42j, 2.41 - 1.17j, -0.58 - 2.36j, 1.12 + 3.94j,
                 -2.07 - 4.31j],
                [1.46 - 0.63j, -0.88 + 1.91j, 0.52 + 4.27j, -3.05 - 0.71j, 2.83 + 1.36j,
                 -0.41 - 3.62j]),
    "strip": ([0.37 + 0.81j, -1.73 + 0.42j, 2.41 - 1.17j, -0.58 - 2.36j, 1.12 + 2.94j,
               -3.07 - 2.71j],
              [1.46 - 0.63j, -0.88 + 1.91j, 0.52 + 2.77j, -3.05 - 0.71j, 2.83 + 1.36j,
               -0.41 - 2.62j]),
    "right_half": ([0.37 + 0.81j, 1.73 + 0.42j, 2.41 - 1.17j, 0.58 - 4.36j, 1.12 + 3.94j,
                    3.07 - 2.71j],
                   [1.46 - 0.63j, 0.88 + 1.91j, 0.52 + 4.27j, 3.05 - 0.71j, 2.83 + 3.36j,
                    0.41 - 3.62j]),
    "pos_real": ([0.37, 1.73, 2.41, 0.58, 1.12, 2.07], [1.46, 0.88, 0.52, 2.25, 1.93, 0.21]),
    "neg_real": ([-0.37, -1.73, -2.41, -0.58, -4.12, -3.07],
                 [-1.46, -0.88, -0.52, -3.05, -2.33, -4.41]),
    "imag_axis": ([0.81j, -0.42j, 1.17j, -2.36j, 3.94j, -4.31j],
                  [-0.63j, 1.91j, -4.27j, 0.71j, 1.36j, 3.62j]),
}


def sample(stratum: str, rng: np.random.Generator, n: int) -> np.ndarray:
    """``n`` random points of a stratum (for held-out and counterexample search)."""
    if stratum == "generic":
        r = 5 * np.sqrt(rng.uniform(0.002, 1, n))
        return r * np.exp(1j * rng.uniform(-np.pi, np.pi, n))
    if stratum == "strip":
        return rng.uniform(-5, 5, n) + 1j * rng.uniform(-np.pi + 1e-3, np.pi - 1e-3, n)
    if stratum == "right_half":
        return rng.uniform(1e-3, 5, n) + 1j * rng.uniform(-5, 5, n)
    t = rng.uniform(0.02, 5, n)
    if stratum == "pos_real":
        return t + 0j
    if stratum == "neg_real":
        return -t + 0j
    if stratum == "imag_axis":
        return 1j * t * rng.choice([-1.0, 1.0], n)
    raise KeyError(stratum)


def in_stratum(z: np.ndarray, stratum: str) -> np.ndarray:
    """Membership of values in a stratum's (unbounded) region.  Exact, like
    the e-graph's abstract guard: the lines are the open rays ``Im = 0``,
    ``Re > 0`` / ``Re < 0`` and ``Re = 0, Im != 0`` (0 is on no line; the
    verifier never samples it there)."""
    z = np.asarray(z)
    real = z.imag == 0
    if stratum == "generic":
        return np.isfinite(z)
    if stratum == "strip":
        return np.abs(z.imag) < np.pi
    if stratum == "right_half":
        return z.real > 0
    if stratum == "pos_real":
        return real & (z.real > 0)
    if stratum == "neg_real":
        return real & (z.real < 0)
    if stratum == "imag_axis":
        return (z.real == 0) & (z.imag != 0)
    raise KeyError(stratum)


LINES = ("pos_real", "neg_real", "imag_axis")


def in_domain(z: np.ndarray, profile) -> np.ndarray:
    """Where an identity with this stratum profile is claimed to hold
    (strata are unbounded regions).

    With ``generic`` the claim is the whole plane minus the region of every
    stratum not in the profile (failed or unchecked: a line such as a cut,
    or a planar region such as the strip); without it, the union of the
    claimed strata, where a planar stratum (strip, right half) excludes the
    lines not in the profile -- the verifier judges planar strata at random
    points, never on a line, and each line as a stratum of its own.
    """
    z = np.asarray(z)
    if "generic" in profile:
        return in_claimed(z, "generic", profile)
    ok = np.zeros(z.shape, bool)
    for s in profile:
        ok |= in_claimed(z, s, profile)
    return ok


def in_claimed(z: np.ndarray, stratum: str, profile) -> np.ndarray:
    """The part of ``in_domain(z, profile)`` that stratum ``stratum`` of the
    profile claims: ``generic`` -- the plane minus every stratum not in the
    profile; a line -- itself; a planar stratum -- itself minus the lines
    not in the profile.  (Witness replay tests membership with this, so a
    point outside the declared region never demotes a claim.)"""
    z = np.asarray(z)
    if stratum == "generic":
        ok = np.isfinite(z)
        for s in STRATA:
            if s not in profile:
                ok &= ~in_stratum(z, s)
        return ok
    ok = in_stratum(z, stratum)
    if stratum not in LINES:
        for s in LINES:
            if s not in profile:
                ok &= ~in_stratum(z, s)
    return ok


@dataclass(frozen=True)
class Points:
    """Probe points for x, y and z, with the column slices of each stratum.

    ``z`` (the third pattern variable, used by schemas) takes the stratum's
    x probes rotated by three places, and its own held-out draws; x and y are
    unchanged by its presence.
    """
    x: np.ndarray
    y: np.ndarray
    main: dict = field(default_factory=dict)     # stratum -> slice
    hold: dict = field(default_factory=dict)
    z: np.ndarray | None = None

    @staticmethod
    def default() -> "Points":
        xs, ys, zs, main, hold = [], [], [], {}, {}
        for i, s in enumerate(STRATA):
            mx, my = _MAIN[s]
            main[s] = slice(len(xs), len(xs) + N_MAIN)
            xs += list(mx)
            ys += list(my)
            zs += list(np.roll(np.array(mx, complex), 3))
        for i, s in enumerate(STRATA):
            rng = np.random.default_rng(1000 + i)
            hold[s] = slice(len(xs), len(xs) + N_HOLD)
            xs += list(sample(s, rng, N_HOLD))
            ys += list(sample(s, rng, N_HOLD))
            zs += list(sample(s, np.random.default_rng(1500 + i), N_HOLD))
        return Points(np.array(xs, complex), np.array(ys, complex), main, hold,
                      np.array(zs, complex))

    def cols(self, strata, which: str = "main") -> np.ndarray:
        sl = self.main if which == "main" else self.hold
        return np.concatenate([np.arange(len(self.x))[sl[s]] for s in strata]) \
            if strata else np.zeros(0, int)


def step(a, ka, bad_a, amb_a, b, kb, bad_b, amb_b):
    """One ``eml`` node over arrays: ``(v, k, bad, amb)``."""
    with np.errstate(all="ignore"):
        bad = bad_a | bad_b | (a.real < EXP_LO) | (a.real > EXP_HI) | (np.abs(b) < ZERO)
        v, kv, amb, _ = eml_exact(a, ka, b, kb)
        bad |= ~np.isfinite(v) | (np.abs(v) > MAX_ABS)
    return v, kv, bad, amb_a | amb_b | amb


VAR_SYMS = {0: "1", 1: "x", 2: "y", 3: "z", 8: "i"}       # leaf id -> symbol


def leaf_values(sym: str, x: np.ndarray, y: np.ndarray, z: np.ndarray | None = None):
    if sym == "1":
        v = np.ones(x.shape, complex)
    elif sym == "i":
        v = np.full(x.shape, 1j)
    else:
        v = {"x": x, "y": y, "z": z}[sym]
        if v is None:
            raise ValueError("tree uses z but no z values were given")
        v = np.array(v, complex)
    z = np.zeros(v.shape, bool)
    return v, leaf_k(v), z, z.copy()


def vec_eval(tree: Node, x: np.ndarray, y: np.ndarray | None = None, memo=None,
             z: np.ndarray | None = None):
    """``(v, k, bad, amb)`` of any tree at points ``x`` (and ``y``, ``z``)."""
    y = x if y is None else y
    memo = {} if memo is None else memo
    if tree in memo:
        return memo[tree]
    if isinstance(tree, Leaf):
        out = leaf_values(VAR_SYMS[tree.id], x, y, z)
    else:
        out = step(*vec_eval(tree.left, x, y, memo, z), *vec_eval(tree.right, x, y, memo, z))
    memo[tree] = out
    return out


@dataclass
class LawLibrary:
    leaves: tuple
    points: Points
    left: np.ndarray        # (N,) int32; -1 for leaves
    right: np.ndarray
    internals: np.ndarray   # (N,) int8
    vals: np.ndarray        # (N, P) complex
    k: np.ndarray           # (N, P) int8
    bad: np.ndarray         # (N, P) bool
    amb: np.ndarray         # (N, P) bool

    def __len__(self) -> int:
        return len(self.internals)

    @staticmethod
    def build(max_internals: int, leaves=("1", "x"), points: Points | None = None,
              verbose: bool = False) -> "LawLibrary":
        pts = points or Points.default()
        cols = [leaf_values(s, pts.x, pts.y, pts.z) for s in leaves]
        vals = [np.stack([c[0] for c in cols])]
        ks = [np.stack([c[1] for c in cols])]
        bads = [np.stack([c[2] for c in cols])]
        ambs = [np.stack([c[3] for c in cols])]
        left = [np.full(len(leaves), -1, np.int32)]
        right = [np.full(len(leaves), -1, np.int32)]
        levels = [np.arange(len(leaves))]
        n_rows = len(leaves)
        V, K, B, A = vals[0], ks[0], bads[0], ambs[0]
        for n in range(1, max_internals + 1):
            lv = []
            for kl in range(n):
                L, R = levels[kl], levels[n - 1 - kl]
                li = np.repeat(L, len(R)).astype(np.int32)
                ri = np.tile(R, len(L)).astype(np.int32)
                for c0 in range(0, len(li), CHUNK):
                    a, b = li[c0:c0 + CHUNK], ri[c0:c0 + CHUNK]
                    v, kv, bad, amb = step(V[a], K[a], B[a], A[a], V[b], K[b], B[b], A[b])
                    vals.append(v), ks.append(kv), bads.append(bad), ambs.append(amb)
                    left.append(a), right.append(b)
                    lv.append(np.arange(n_rows, n_rows + len(a)))
                    n_rows += len(a)
            levels.append(np.concatenate(lv))
            V, K, B, A = (np.concatenate(z) for z in (vals, ks, bads, ambs))
            vals, ks, bads, ambs = [V], [K], [B], [A]
            if verbose:
                print(f"  level {n}: {len(levels[-1]):,} trees", flush=True)
        internals = np.concatenate([np.full(len(l), n, np.int8) for n, l in enumerate(levels)])
        return LawLibrary(tuple(leaves), pts, np.concatenate(left), np.concatenate(right),
                          internals, V, K, B, A)

    def tree(self, i: int) -> Node:
        l = int(self.left[i])
        if l < 0:
            return Leaf(LEAF_IDS[self.leaves[i]])
        return EML(self.tree(l), self.tree(int(self.right[i])))

    @cached_property
    def has_var(self) -> np.ndarray:
        out = np.zeros(len(self), bool)
        for i, s in enumerate(self.leaves):
            out[i] = s in ("x", "y", "z")
        for i in range(len(self.leaves), len(self)):     # children precede parents
            out[i] = out[self.left[i]] or out[self.right[i]]
        return out

    def token_id(self, i: int) -> int:
        return godel_encode(self.tree(i))

    def ok(self, stratum: str, which: str = "main") -> np.ndarray:
        """Rows with a good, unambiguous value at every probe of the stratum."""
        c = self.points.cols([stratum], which)
        return ~(self.bad[:, c] | self.amb[:, c]).any(1)

    def ambiguous(self, stratum: str) -> np.ndarray:
        c = self.points.cols([stratum])
        return self.amb[:, c].any(1) & ~self.bad[:, c].any(1)

    def keys(self, stratum: str) -> np.ndarray:
        c = self.points.cols([stratum])
        return value_keys(self.vals[:, c], bits=KEY_BITS, tiny=ZERO)
