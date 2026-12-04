"""Spine search: exact inverse search down one root-to-subtree path.

Every EML tree has a *spine* from the root to some subtree ``C`` along which
each node's other child (the *sibling*) is small.  Fixing the siblings
determines what ``C`` must compute, exactly:

    need A = V        A = eml(C, s):  exp(C) = V + Log s          -> need exp(C)
                      A = eml(s, C):  Log C = exp(s) - V = U       -> need C = exp(U)
                                      (only if -pi < Im U <= pi: Log's range)
    need exp(A) = W   A = eml(C, s):  exp(exp(C)) = W * s          -> need exp(exp(C))
                      A = eml(s, C):  C = exp(exp(s)) / W          -> need C
    need exp(exp(A)) = Z              exp(A) = Log Z + 2*pi*i*n    -> need exp(A)

Only the last step picks a branch (``n`` in ``BRANCHES``, the same at every
probe); every other step is exact, and the ``exp`` / ``exp(exp)`` modes are
looked up directly so branch choices downstream of an ``exp`` are never lost.
At every state the remainder is looked up in a function library (the Exp 4
registry plus certified gadgets) and, when it is constant across the probes,
in the exhaustive constant library (``eml.constlib``).

Cost is internal nodes: each spine step costs ``1 + internals(sibling)`` and
the search runs best-first by spine cost, so the first verified global hit
in the pool is the cheapest in the spine class:

    trees with a root-to-subtree path whose siblings are all in the sibling
    set, whose spine cost is <= ``cmax``, and whose end subtree is in a
    library.

Absence is a statement about that class only, and within it is subject to
float tolerance misses and the uniform-``n`` branch restriction.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

import mpmath as mp
import numpy as np

from eml.constlib import ConstLibrary
from eml.canonical import serialize
from eml.domain import classify
from eml.keys import value_keys
from eml.mitm import Library, _float_close, _one_level, _one_level_exp
from eml.strict_verify import MpFn, strict_verify
from eml.tree import EML, Node, depth, internal_count, pretty

VAL, EXP, EXPEXP = 0, 1, 2
ROOT, OP_L, OP_R, OP_BRANCH = -1, 0, 1, 2
FUNC, CONST = 0, 1
# Half-constant terminals: one child from the function library (t), the other
# a constant B from the constant library.
HALF_A = 2   # need V,      A = eml(t, B):  V - exp(t) = -Log B     (shift match)
HALF_B = 3   # need V,      A = eml(B, t):  V + Log t = exp(B)      (shift match)
HALF_D = 4   # need exp(A), A = eml(t, B):  W = exp(exp(t)) / B     (scale match)
HALF_E = 5   # need exp(A), A = eml(B, t):  W * t = exp(exp(B))     (scale match)
PAIR = 6     # A = eml(t1, t2), both from the function library (full one-level MITM)
BRANCHES = (0, 1, -1)

TOL = 1e-7           # lookup tolerance (relative to 1 + |value|)
CONST_TOL = 1e-9     # a state is constant if its probe values agree this well
MAX_ABS = 1e8
MIN_ABS = 1e-10      # exp-mode targets must be nonzero
STRIP_EPS = 1e-12
CAND_CAP = 16        # candidates per query inside the tolerance window
HALF_CAP = 2048
MAX_WINDOW = 5_000_000   # larger tolerance windows are truncated and counted
MITM_KEEP = 200      # cheapest function x function pairs kept per state
HITS_PER_STATE = 64  # cheapest library hits kept per (state, lookup kind)
CHILDREN_PER_CHUNK = 1_000_000


# Real test points on both sides of 0, 1 and e, for the "valid on the real
# line" grade of constructions whose complex domain has cuts.
REAL_POINTS = [{"x": mp.mpc(x), "y": mp.mpc(y)} for x, y in
               (("-3.7", "1.3"), ("-1.3", "-0.7"), ("-0.45", "2.4"), ("0.27", "-3.1"),
                ("0.8", "0.55"), ("1.45", "-1.9"), ("2.6", "4.2"), ("4.1", "-0.3"))]


def real_line_ok(tree: Node, fn: MpFn) -> bool:
    """Exact (50 digits) at every real test point, including negative ones."""
    return strict_verify(tree, fn, points=REAL_POINTS).ok


def _dense_points() -> list:
    rng = np.random.default_rng(20261108)
    pts = rng.uniform(-6, 6, size=(48, 4))
    out = [{"x": mp.mpc(a, b), "y": mp.mpc(c, d)} for a, b, c, d in pts]
    # On and either side of the negative real axis, for x and for x + 1.
    for re in ("-0.7", "-2.5", "-1.6"):
        for im in ("0", "1e-6", "-1e-6", "0.01", "-0.01"):
            out.append({"x": mp.mpc(re, im), "y": mp.mpc("0.9", "0.4")})
    return out


DENSE_POINTS = _dense_points()


def dense_ok(tree: Node, fn: MpFn) -> bool:
    """Exact (50 digits) at 63 points filling [-6, 6]^2, including targets' cuts.

    A tree whose own cuts are not the target's disagrees on a whole region
    beyond one of them, and the box reaches |Im| = 6 > pi, so this rejects
    strip-limited constructions.  Passing it is the acceptance test for
    principal-branch targets that have cuts themselves (log, sqrt, x^x),
    which the cut-absorption classifier can never call global.
    """
    return strict_verify(tree, fn, points=DENSE_POINTS).ok


def _log_arguments(tree: Node) -> list:
    """Right children in the postorder used by ``eml.domain`` site indices."""
    out: list = []

    def walk(n: Node) -> None:
        if isinstance(n, EML):
            walk(n.left)
            walk(n.right)
            out.append(n.right)

    walk(tree)
    return out


def cuts_are_targets(tree: Node, dom, cut_fns) -> bool:
    """Every unabsorbed variable cut is the cut of one of ``cut_fns``.

    Then the tree is analytic wherever the target is (off isolated zeros of
    log arguments), so agreement on an open set extends to the whole domain;
    on the cut itself both take the principal (counterclockwise) limit.
    """
    if not cut_fns:
        return False
    args = _log_arguments(tree)
    for site in dom.sites:
        if site.variable and not site.absorbed:
            if not any(strict_verify(args[site.index], f).ok for f in cut_fns):
                return False
    return True


PHI = 0.6180339887498949


class Table:
    """Tolerance lookup of (M, P) complex queries against (N, P) rows.

    Rows are sorted on one scalar key that mixes *every* column,
    ``sum_p w_p (Re v_p + PHI Im v_p)``.  Keys built from one column crowd:
    every unit-modulus constant shares ``Re Log = 0`` (this hid
    ``4 = eml(1, exp(e - 4))``), and many exp-tower functions sit within 1e-7
    of 1 at the first probe while differing at the others; the candidate cap
    then truncated real matches.  A window above the cap is now checked in
    full for that query; only windows above ``MAX_WINDOW`` are truncated, and
    ``overflows`` counts those (an exhaustiveness claim needs it to be 0).

    ``rel=True`` compares ``|v - q| <= tol |q|`` instead of ``tol (1 + |q|)``,
    for libraries crowded near 0 (tiny constants).
    """

    def __init__(self, values: np.ndarray, costs: np.ndarray, cap: int = CAND_CAP,
                 tol: float = TOL, rel: bool = False, max_abs: float = MAX_ABS):
        self.cap, self.tol, self.rel = cap, tol, rel
        self.overflows = 0
        with np.errstate(all="ignore"):
            ok = (np.isfinite(values).all(1) & (np.abs(values) < max_abs).all(1))
        rows = np.nonzero(ok)[0]
        v = values[rows]
        self.w = _WEIGHTS[: v.shape[1]] if v.ndim == 2 else _WEIGHTS[:1]
        key = self._key(v)
        order = np.argsort(key, kind="stable")
        self.v, self.rows = v[order], rows[order]
        self.k = key[order]
        self.costs = costs[self.rows]
        # Per-column bound on stored moduli: larger queries cannot match.
        self.vmax = np.abs(self.v).max(0) if len(self.v) else np.zeros(v.shape[1])

    def _key(self, v: np.ndarray) -> np.ndarray:
        return (v.real + PHI * v.imag) @ self.w

    def _scale(self, q: np.ndarray) -> np.ndarray:
        return np.abs(q) if self.rel else 1 + np.abs(q)

    def lookup(self, q: np.ndarray):
        """Return (query_index, row, cost) for every row within tolerance."""
        if not len(q) or not len(self.k):
            e = np.zeros(0, dtype=np.int64)
            return e, e, e
        with np.errstate(all="ignore"):
            return self._lookup(q)

    def _lookup(self, q: np.ndarray):
        # |dRe| + PHI |dIm| <= (1 + PHI) |dv|, so a match's key lies within
        # sum_p w_p (1 + PHI) tol scale(q_p) of the query's.
        tol0 = (self.tol * (1 + PHI)) * (self._scale(q) @ self.w)
        kq = self._key(q)
        lo = np.searchsorted(self.k, kq - tol0, "left")
        hi = np.searchsorted(self.k, kq + tol0, "right")
        reach = self.vmax + self.tol * self._scale(self.vmax) * 2
        hopeless = ~(np.abs(q) <= reach).all(1)
        hi[hopeless] = lo[hopeless]
        over = hi - lo > self.cap
        extra_q, extra_pos = [], []
        for i in np.nonzero(over)[0]:
            # Crowded window: check all of it for this one query, unless absurd.
            if hi[i] - lo[i] > MAX_WINDOW:
                self.overflows += 1
                mid = np.searchsorted(self.k, kq[i])
                lo[i] = np.clip(mid - self.cap // 2, lo[i], hi[i] - self.cap)
                continue
            seg = self.v[lo[i]:hi[i]]
            ok = (np.abs(seg - q[i]) <= self.tol * self._scale(q[i])).all(1)
            p = lo[i] + np.nonzero(ok)[0]
            extra_q.append(np.full(len(p), i))
            extra_pos.append(p)
            hi[i] = lo[i]
        cnt = np.minimum(hi - lo, self.cap)
        qi = np.repeat(np.arange(len(q)), cnt)
        start = np.repeat(np.cumsum(cnt) - cnt, cnt)
        pos = lo[qi] + (np.arange(len(qi)) - start)
        qq = q[qi]
        close = (np.abs(self.v[pos] - qq) <= self.tol * self._scale(qq)).all(1)
        qi, pos = qi[close], pos[close]
        if extra_q:
            qi = np.concatenate([qi] + extra_q)
            pos = np.concatenate([pos] + extra_pos)
        return qi, self.rows[pos], self.costs[pos]


# Distinct positive column weights for the Table sort key.
_WEIGHTS = 1.0 / (1.0 + 0.7548776662466927 * np.arange(64))


def _shift(g: np.ndarray) -> np.ndarray:
    with np.errstate(all="ignore"):
        return g[:, 1:] - g[:, :1]


def _scale(g: np.ndarray) -> np.ndarray:
    with np.errstate(all="ignore"):
        return g[:, 1:] / g[:, :1]


def _half_tables(sigs: np.ndarray, costs: np.ndarray) -> dict:
    """Normalized tables of the non-constant library rows, keyed so that an
    unknown constant child cancels out of the key."""
    with np.errstate(all="ignore"):
        spread = np.abs(sigs - sigs[:, :1]).max(1)
        rows = np.nonzero(spread > CONST_TOL * (1 + np.abs(sigs[:, 0])))[0]
        t = sigs[rows]
        e = np.exp(t)
        g = {HALF_A: e, HALF_B: -np.log(t),
             HALF_D: np.where(np.abs(e.real) < 700, np.exp(e), np.nan), HALF_E: 1 / t}
    out = {}
    for kind, gk in g.items():
        norm = _shift(gk) if kind in (HALF_A, HALF_B) else _scale(gk)
        # Every constant multiple (or shift) of a function shares one key, so
        # windows here are crowded: keep them all.
        out[kind] = (Table(norm, costs[rows], cap=HALF_CAP), rows, gk[:, 0])
    return out


def _tables(values: np.ndarray, costs: np.ndarray) -> dict:
    with np.errstate(all="ignore"):
        e = np.exp(values)
        ee = np.where(np.abs(e.real) < 700, np.exp(e), np.nan)
    return {VAL: Table(values, costs), EXP: Table(e, costs), EXPEXP: Table(ee, costs)}


@dataclass
class Libraries:
    """Function library, constant library, and sibling set for a search."""
    flib: Library
    clib: ConstLibrary
    sib_trees: list
    sib_sigs: np.ndarray        # (S, P)
    sib_cost: np.ndarray        # (S,) internals
    _ft: dict = field(default=None, repr=False)
    _ct: dict = field(default=None, repr=False)
    _ht: dict = field(default=None, repr=False)

    def __post_init__(self):
        self._ft = _tables(self.flib.sigs, self.flib.internals)
        self._ct = _tables(self.clib.vals[:, None], self.clib.internals)
        self._ht = _half_tables(self.flib.sigs, self.flib.internals)


@dataclass
class _Bucket:
    V: np.ndarray
    mode: np.ndarray
    pb: np.ndarray      # parent bucket
    pi: np.ndarray      # parent index
    op: np.ndarray
    sib: np.ndarray     # sibling index, or branch n for OP_BRANCH

    @classmethod
    def concat(cls, parts: list) -> "_Bucket":
        return cls(*(np.concatenate([getattr(p, f) for p in parts])
                     for f in ("V", "mode", "pb", "pi", "op", "sib")))

    def take(self, idx) -> "_Bucket":
        return _Bucket(self.V[idx], self.mode[idx], self.pb[idx], self.pi[idx],
                       self.op[idx], self.sib[idx])

    def __len__(self) -> int:
        return len(self.mode)


@dataclass
class SpineResult:
    tree: Node | None
    internals: int | None
    depth: int | None
    domain: str | None
    nonglobal: list
    spine_cmax: int
    states: list            # states per spine-cost bucket
    hits: int
    float_passed: int
    strict_rejected: dict
    seconds: float
    truncated: bool


def _keys(V: np.ndarray, mode: np.ndarray) -> np.ndarray:
    h = value_keys(V, bits=36) ^ (mode.astype(np.int64) * 0x5BD1E995)
    h = np.where(h == -1, -2, h)                 # -1 is reserved for "unhashable"
    return np.where(np.isfinite(V).all(1), h, -1)


def _sanitize(b: _Bucket) -> _Bucket:
    with np.errstate(all="ignore"):
        a = np.abs(b.V)
        ok = np.isfinite(b.V).all(1) & (a < MAX_ABS).all(1)
        ok &= (b.mode == VAL) | (a > MIN_ABS).all(1)
    return b.take(np.nonzero(ok)[0])


def _expand(b: _Bucket, bucket: int, sigs: np.ndarray, sidx: np.ndarray) -> list:
    """Children of every state in ``b`` through every sibling in ``sidx``."""
    out = []
    S = sigs[sidx]
    n, k = len(b), len(sidx)
    if not n or not k:
        return out
    with np.errstate(all="ignore"):
        logS, expS = np.log(S), np.exp(S)
        eeS = np.where(np.abs(expS.real) < 700, np.exp(expS), np.nan)

    def emit(rows, V, mode, op):
        si = np.tile(np.arange(k), len(rows))
        r = np.repeat(rows, k)
        out.append(_Bucket(V.reshape(-1, V.shape[-1]), np.full(len(r), mode, np.int8),
                           np.full(len(r), bucket, np.int32), r.astype(np.int64),
                           np.full(len(r), op, np.int8), sidx[si].astype(np.int32)))

    v = np.nonzero(b.mode == VAL)[0]
    if len(v):
        V = b.V[v][:, None, :]
        with np.errstate(all="ignore"):
            emit(v, V + logS[None], EXP, OP_L)
            U = expS[None] - V
            ok = ((U.imag > -np.pi + STRIP_EPS) & (U.imag <= np.pi + STRIP_EPS)).all(-1)
            C = np.where(ok[..., None], np.exp(U), np.nan)
        emit(v, C, VAL, OP_R)
    e = np.nonzero(b.mode == EXP)[0]
    if len(e):
        W = b.V[e][:, None, :]
        with np.errstate(all="ignore"):
            emit(e, W * S[None], EXPEXP, OP_L)
            emit(e, eeS[None] / W, VAL, OP_R)
    return [_sanitize(p) for p in out]


def _branches(b: _Bucket, bucket: int) -> _Bucket | None:
    z = np.nonzero(b.mode == EXPEXP)[0]
    if not len(z):
        return None
    with np.errstate(all="ignore"):
        L = np.log(b.V[z])
    parts = []
    for n in BRANCHES:
        parts.append(_Bucket(L + 2j * np.pi * n, np.full(len(z), EXP, np.int8),
                             np.full(len(z), bucket, np.int32), z.astype(np.int64),
                             np.full(len(z), OP_BRANCH, np.int8),
                             np.full(len(z), n, np.int32)))
    return _sanitize(_Bucket.concat(parts))


def _half(libs: Libraries, b: _Bucket):
    """Half-constant matches: (state_index, kind, row, const_row, cost)."""
    out = []
    for kind, mode in ((HALF_A, VAL), (HALF_B, VAL), (HALF_D, EXP), (HALF_E, EXP)):
        m = np.nonzero(b.mode == mode)[0]
        if not len(m):
            continue
        q = b.V[m]
        table, rows, g0 = libs._ht[kind]
        norm = _shift(q) if kind in (HALF_A, HALF_B) else _scale(q)
        qi, r, tcost = table.lookup(norm)
        if not len(qi):
            continue
        v0 = q[qi, 0]
        with np.errstate(all="ignore"):
            if kind == HALF_A:          # Log B = exp(t) - V must lie in Log's range
                beta = g0[r] - v0
                ok = (beta.imag > -np.pi + STRIP_EPS) & (beta.imag <= np.pi + STRIP_EPS)
                c, cmode = np.where(ok, np.exp(beta), np.nan), VAL
            elif kind == HALF_B:        # exp(B) = V + Log t
                c, cmode = v0 - g0[r], EXP
            elif kind == HALF_D:        # B = exp(exp(t)) / W
                c, cmode = g0[r] / v0, VAL
            else:                       # exp(exp(B)) = W * t
                c, cmode = v0 / g0[r], EXPEXP
        ci, crow, ccost = libs._ct[cmode].lookup(c[:, None])
        out.append((m[qi[ci]], np.full(len(ci), kind), rows[r[ci]], crow,
                    1 + tcost[ci] + ccost))
    return out


def _terminal(libs: Libraries, b: _Bucket):
    """(state_index, kind, row, const_row, cost) of every library match."""
    out = []
    for mode in (VAL, EXP, EXPEXP):
        m = np.nonzero(b.mode == mode)[0]
        if not len(m):
            continue
        q = b.V[m]
        qi, rows, cost = libs._ft[mode].lookup(q)
        out.append((m[qi], np.full(len(qi), FUNC), rows, np.full(len(qi), -1), cost))
        spread = np.abs(q - q[:, :1]).max(1)
        c = np.nonzero(spread <= CONST_TOL * (1 + np.abs(q[:, 0])))[0]
        if len(c):
            qi, rows, cost = libs._ct[mode].lookup(q[c, :1])
            out.append((m[c[qi]], np.full(len(qi), CONST), rows, np.full(len(qi), -1), cost))
    out += _half(libs, b)
    if not out:
        e = np.zeros(0, dtype=np.int64)
        return e, e, e, e, e
    return tuple(np.concatenate(x) for x in zip(*out))


def spine_search(libs: Libraries, target: np.ndarray, fn: MpFn, *, cmax: int = 7,
                 sib_max: int | None = None, want_global: bool = True,
                 cuts: tuple = (), mitm_cmax: int = -1,
                 max_states: int = 6_000_000, max_verify: int = 200_000,
                 deadline: float | None = None) -> SpineResult:
    """Cheapest verified construction of ``target`` in the spine class."""
    t0 = time.monotonic()
    T = np.asarray(target, dtype=complex)
    sidx_all = np.arange(len(libs.sib_cost))
    if sib_max is not None:
        sidx_all = sidx_all[libs.sib_cost <= sib_max]
    by_cost = {int(c): sidx_all[libs.sib_cost[sidx_all] == c]
               for c in np.unique(libs.sib_cost[sidx_all])}

    buckets: dict[int, _Bucket] = {}
    pending: dict[int, list] = {0: [_Bucket(T[None, :], np.array([VAL], np.int8),
                                            np.array([-1], np.int32), np.array([-1]),
                                            np.array([ROOT], np.int8), np.array([-1], np.int32))]}
    seen = np.zeros(0, dtype=np.int64)
    pool: list[tuple] = []          # (total, bucket, index, kind, row, const_row)
    counts, truncated = [], False
    stats = {"hits": 0, "float_passed": 0, "rejected": {}, "verified": 0}
    nonglobal: list = []
    best = None
    tried: set = set()

    def tree_of(c: int, i: int, kind: int, row: int, crow: int) -> Node:
        if kind == FUNC:
            node = libs.flib.tree(row)
        elif kind == CONST:
            node = libs.clib.tree(row)
        elif kind == PAIR:
            node = EML(libs.flib.tree(row), libs.flib.tree(crow))
        elif kind in (HALF_A, HALF_D):
            node = EML(libs.flib.tree(row), libs.clib.tree(crow))
        else:
            node = EML(libs.clib.tree(crow), libs.flib.tree(row))
        while True:
            b = buckets[c]
            op = int(b.op[i])
            if op == ROOT:
                return node
            if op == OP_L:
                node = EML(node, libs.sib_trees[int(b.sib[i])])
            elif op == OP_R:
                node = EML(libs.sib_trees[int(b.sib[i])], node)
            c, i = int(b.pb[i]), int(b.pi[i])

    def verify_upto(limit: int):
        """Verify pool hits with total < limit, cheapest first."""
        nonlocal best, pool
        pool.sort(key=lambda h: h[0])
        keep = []
        for h in pool:
            if h[0] >= limit or best is not None or stats["verified"] >= max_verify:
                keep.append(h)
                continue
            tree = tree_of(*h[1:])
            sig = serialize(tree)
            if sig in tried:            # same tree reached along another path
                continue
            tried.add(sig)
            stats["verified"] += 1
            if internal_count(tree) != h[0] or not _float_close(tree, T):
                continue
            stats["float_passed"] += 1
            res = strict_verify(tree, fn)
            if not res.ok:
                key = res.reason.split(" ")[0]
                stats["rejected"][key] = stats["rejected"].get(key, 0) + 1
                continue
            dom = classify(tree)
            grade = "global" if dom.is_global else (
                "principal" if cuts_are_targets(tree, dom, cuts) and dense_ok(tree, fn)
                else "cut-limited")
            if want_global and grade == "cut-limited":
                if len(nonglobal) < 10 and pretty(tree) not in {n["tree"] for n in nonglobal}:
                    nonglobal.append({"internals": h[0], "tree": pretty(tree),
                                      "domain": dom.describe(),
                                      "real_line": real_line_ok(tree, fn)})
                continue
            best = (tree, dom if grade == "global" else
                    "principal: every unabsorbed cut is the target's own cut ("
                    + "; ".join(dom.cuts) + ")")
        pool = [h for h in keep if best is None]

    for c in range(cmax + 1):
        verify_upto(c)
        if best is not None:
            break
        if deadline is not None and time.monotonic() > deadline:
            truncated = True
            break
        parts = pending.pop(c, [])
        if not parts:
            counts.append(0)
            continue
        b = _Bucket.concat(parts)
        k = _keys(b.V, b.mode)
        _, first = np.unique(k, return_index=True)
        first.sort()
        b = b.take(first[(k[first] != -1) & ~np.isin(k[first], seen)])
        br = _branches(b, c)       # parents are rows of the compacted b
        if br is not None:
            kb = _keys(br.V, br.mode)
            _, fb = np.unique(kb, return_index=True)
            fb.sort()
            fb = fb[(kb[fb] != -1) & ~np.isin(kb[fb], seen)]
            b = _Bucket.concat([b, br.take(fb)])
        if len(b) > max_states:
            truncated = True
            b = b.take(np.arange(max_states))
        buckets[c] = b
        seen = np.union1d(seen, _keys(b.V, b.mode))
        counts.append(len(b))
        si, kind, row, crow, cost = _terminal(libs, b)
        stats["hits"] += len(si)
        if len(si):
            # Keep the cheapest HITS_PER_STATE per (state, lookup kind): crowded
            # tolerance windows return thousands of near-identical pairs.
            order = np.lexsort((cost, kind, si))
            si, kind, row, crow, cost = (a[order] for a in (si, kind, row, crow, cost))
            new_group = np.r_[True, (si[1:] != si[:-1]) | (kind[1:] != kind[:-1])]
            start = np.maximum.accumulate(np.where(new_group, np.arange(len(si)), 0))
            keep = (np.arange(len(si)) - start) < HITS_PER_STATE
            si, kind, row, crow, cost = (a[keep] for a in (si, kind, row, crow, cost))
        for s, kd, r, cr, cs in zip(si.tolist(), kind.tolist(), row.tolist(),
                                    crow.tolist(), cost.tolist()):
            pool.append((c + int(cs), c, s, kd, r, cr))
        if c <= mitm_cmax:
            # Function x function children: O(library) per state, so only near
            # the root.  Both lookups are branch-exact (see eml.mitm).
            for s_i in np.nonzero(b.mode != EXPEXP)[0]:
                level = _one_level if b.mode[s_i] == VAL else _one_level_exp
                pc, pl, pr = level(libs.flib, b.V[s_i])
                for k in np.argsort(pc, kind="stable")[:MITM_KEEP]:
                    pool.append((c + int(pc[k]), c, int(s_i), PAIR, int(pl[k]), int(pr[k])))
                stats["hits"] += len(pc)
        for sc, sidx in by_cost.items():
            nb = c + 1 + sc
            if nb > cmax:
                continue
            step = max(1, CHILDREN_PER_CHUNK // max(1, len(sidx)))
            for lo in range(0, len(b), step):
                chunk = np.arange(lo, min(lo + step, len(b)))
                for child in _expand(b.take(chunk), c, libs.sib_sigs, sidx):
                    child.pi = chunk[child.pi]
                    pending.setdefault(nb, []).append(child)
    if best is None:
        verify_upto(10 ** 9)
    tree, dom = best if best is not None else (None, None)
    if dom is not None and not isinstance(dom, str):
        dom = dom.describe()
    return SpineResult(tree, internal_count(tree) if tree else None,
                       depth(tree) if tree else None, dom,
                       nonglobal, cmax, counts, stats["hits"], stats["float_passed"],
                       stats["rejected"], time.monotonic() - t0, truncated)
