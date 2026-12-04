"""Exp 8 identity miner: candidate identities from the term library, and the
filter chain every identity claim has to pass.

Candidates: within each stratum, trees with equal signatures (relative keys
at the main probes) form a class; each member gives ``member = rep``, the rep
being the class's smallest tree by (internals, token_id).

Each candidate is then judged *per stratum*: ``holds``, ``fails`` (with the
filter that failed it) or ``unchecked`` (too few evaluable points, or a cut
the exact evaluator cannot settle).  The filters, in order:

1. ``signature``  -- agreement at the main probes, ``REL_FLOAT``;
2. ``held-out``   -- agreement at the held-out probes;
3. ``mpmath``     -- 50-digit branch-exact evaluation (``eml.exact_eval``) at
   two held-out probes; a cut-ambiguous tree leaves the stratum unchecked;
4. ``counterexample`` -- ``N_RANDOM`` random points of the stratum in float,
   every suspicious point re-checked at 50 digits before it counts;
5. ``boundary``   -- points on both sides of every place where a ``Log``
   argument crosses the cut along random lines of the stratum
   (``eml.boundary``), re-checked the same way.  Random points miss thin
   cells of the unwinding defect; this targets them.
6. ``flagged``    -- the probes the float evaluator could not judge (a
   ``Log`` argument near 0, an overflow, a float-ambiguous cut) are not
   skipped: every such main/held-out probe, and up to ``MP_UNEVAL`` such
   random points, is evaluated branch-exactly in mpmath.  A difference there
   fails the stratum.  (Before this filter, four ``{1,x,i}`` rules that
   differ by ``2*pi*i`` or by ~2.3 at ``x = +-0.37`` passed, because floats
   flagged exactly those probes.)

The labels follow the surviving profile: ``global`` (holds on the generic
plane and fails nowhere), ``off-cut`` (generic holds, a line fails),
``strip``, ``half-plane``, ``real-line``, ``imag-axis``.  Where the generic
stratum fails by an exact multiple of ``2*pi*i`` the unwinding numbers are
recorded (``Log(exp z) = z - 2*pi*i*K(z)``).

``mod2pi``: the two sides differ by an integer multiple of ``2*pi*i`` at
every evaluable random point of every stratum, i.e. ``exp(lhs) = exp(rhs)``
everywhere -- a global law of its own, ``eml(lhs, 1) = eml(rhs, 1)``.  The
identity itself then holds exactly where the integer defect
``(lhs - rhs) / (2*pi*i)`` is zero, which ``eml.ruler`` checks per rule
instance instead of a stratum guard.
"""
from __future__ import annotations

import multiprocessing as mp_
import os
from dataclasses import dataclass, field
from functools import lru_cache

import mpmath as mp
import numpy as np

from eml import boundary, exact_eval
from eml.canonical import serialize
from eml.godel import godel_encode
from eml.macros import has_macro
from eml.lawlib import STRATA, LawLibrary, Points, sample, vec_eval
from eml.tree import Leaf, Node, internal_count, is_var, pretty

REL_FLOAT = 1e-9          # float agreement (values carry ~1e-13 relative error)
REL_MP = mp.mpf("1e-30")
MP_CONFIRM = 100          # digits for the second, noise-vs-difference evaluation
MIN_POINTS = 3            # evaluable main probes needed to judge a stratum
N_RANDOM = 10_000
SUSPECT = 1e-7            # float mismatch that triggers a 50-digit re-check
MP_RECHECK = 3
MP_UNEVAL = 8             # float-unevaluable random points re-checked in mpmath


def has_var(t: Node) -> bool:
    if isinstance(t, Leaf):
        return is_var(t)
    return has_var(t.left) or has_var(t.right)


@dataclass
class Identity:
    lhs: Node
    rhs: Node
    status: dict = field(default_factory=dict)     # stratum -> holds/fails/unchecked
    reason: dict = field(default_factory=dict)     # stratum -> filter or cause
    unwinding: list | None = None
    counterexamples: dict = field(default_factory=dict)
    mod2pi: bool = False
    schema: bool = False        # a three-variable law from eml.schemas

    @property
    def holds(self) -> tuple:
        return tuple(s for s in STRATA if self.status.get(s) == "holds")

    @property
    def fails(self) -> tuple:
        return tuple(s for s in STRATA if self.status.get(s) == "fails")

    @property
    def unchecked(self) -> tuple:
        return tuple(s for s in STRATA if self.status.get(s) == "unchecked")

    @property
    def alive(self) -> bool:
        return bool(self.holds)

    @property
    def category(self) -> str:
        if not has_var(self.lhs) and not has_var(self.rhs):
            return "ground"
        return "constant" if not has_var(self.rhs) else "law"

    @property
    def label(self) -> str:
        h = set(self.holds)
        if not h:
            return "rejected"
        if "generic" in h:
            return "global" if not self.fails else "off-cut"
        if "strip" in h:
            return "strip"
        if "right_half" in h:
            return "half-plane"
        if h & {"pos_real", "neg_real"}:
            return "real-line"
        return "imag-axis"

    @property
    def size(self) -> int:
        return internal_count(self.lhs)

    def rejected_by(self) -> str | None:
        """The first filter that failed a stratum, in filter order."""
        for f in ("signature", "held-out", "mpmath", "counterexample", "boundary"):
            if f in self.reason.values():
                return f
        return None

    def record(self) -> dict:
        return {"lhs": pretty(self.lhs), "rhs": pretty(self.rhs),
                "lhs_hex": serialize(self.lhs).hex(), "rhs_hex": serialize(self.rhs).hex(),
                "lhs_token": _token(self.lhs), "rhs_token": _token(self.rhs),
                "size": self.size, "rhs_size": internal_count(self.rhs),
                "category": self.category, "label": self.label, "holds": list(self.holds),
                "fails": {s: self.reason[s] for s in self.fails},
                "unchecked": {s: self.reason[s] for s in self.unchecked},
                "unwinding": self.unwinding, "mod2pi": self.mod2pi,
                "schema": self.schema,
                "counterexamples": self.counterexamples or None}


# ---------------------------------------------------------------- helpers

def _token(t: Node) -> str | None:
    """Gödel number as a string; None for trees with macro leaves (their
    token is that of the expansion; the hex record identifies them)."""
    return None if has_macro(t) else str(godel_encode(t))


def _agree(lv, rv, cols, tol=REL_FLOAT):
    """(evaluable mask, all-agree) over the given columns."""
    (a, _, ba, aa), (b, _, bb, ab) = lv, rv
    ev = ~(ba[cols] | aa[cols] | bb[cols] | ab[cols])
    with np.errstate(all="ignore"):
        close = np.abs(a[cols] - b[cols]) <= tol * (1 + np.abs(b[cols]))
    return ev, bool(close[ev].all())


@lru_cache(maxsize=1 << 16)
def _mp_value(tree: Node, x: complex, y: complex, z: complex = 0j, dps: int = 50):
    with mp.workdps(dps):
        try:
            return exact_eval.evaluate(tree, {"x": mp.mpc(x), "y": mp.mpc(y), "z": mp.mpc(z)},
                                       max_exp=1e5, underflow=mp.mpf("1e-200"))
        except exact_eval.Ambiguous:
            return "ambiguous"
        except (exact_eval.EvalReject, ZeroDivisionError, OverflowError, ValueError):
            return None


def _mp_compare(lhs, rhs, x, y, z=0j):
    """'equal' / 'differ' / 'ambiguous' / None (unevaluable) at one point.

    Equal at 50 digits (``|a - b| <= 1e-30 (1 + |b|)``) is not enough near
    zero: a side that is 1e-38 but never 0 passes that test (the n = 6
    cross-reference found such "rules", e.g. ``exp(exp(u)) = 0``).  So a
    50-digit match is re-evaluated at 100 digits: rounding noise shrinks
    with precision, a real difference does not.  Equal only if the
    difference drops by ``1e20`` (or stays below ``1e-80`` from exact 0).
    """
    x, y, z = complex(x), complex(y), complex(z)
    a, b = _mp_value(lhs, x, y, z), _mp_value(rhs, x, y, z)
    if isinstance(a, str) or isinstance(b, str):
        return "ambiguous"
    if a is None or b is None:
        return None
    with mp.workdps(50):
        d1 = abs(a - b)
        if d1 > REL_MP * (1 + abs(b)):
            return "differ"
    a2, b2 = _mp_value(lhs, x, y, z, MP_CONFIRM), _mp_value(rhs, x, y, z, MP_CONFIRM)
    if isinstance(a2, str) or isinstance(b2, str):
        return "ambiguous"
    if a2 is None or b2 is None:
        return None
    with mp.workdps(MP_CONFIRM):
        d2 = abs(a2 - b2)
        if d1 == 0:
            return "equal" if d2 <= mp.mpf("1e-80") * (1 + abs(b2)) else "differ"
        return "equal" if d2 <= d1 * mp.mpf("1e-20") else "differ"


_RANDOM: dict = {}


def random_points(stratum: str, seed: int = 2000):
    """``(x, y, z)``: ``N_RANDOM`` random points of a stratum per variable."""
    if stratum not in _RANDOM:
        rng = np.random.default_rng(seed + STRATA.index(stratum))
        x, y = sample(stratum, rng, N_RANDOM), sample(stratum, rng, N_RANDOM)
        _RANDOM[stratum] = (x, y, sample(stratum, rng, N_RANDOM))
    return _RANDOM[stratum]


@lru_cache(maxsize=512)
def _random_values(tree: Node, stratum: str):
    x, y, z = random_points(stratum)
    return vec_eval(tree, x, y, z=z)


def _unwinding(lv, rv, cols):
    (a, _, ba, aa), (b, _, bb, ab) = lv, rv
    ev = ~(ba[cols] | aa[cols] | bb[cols] | ab[cols])
    if ev.sum() < MIN_POINTS:
        return None
    d = (a[cols] - b[cols])[ev] / (2j * np.pi)
    n = np.round(d.real)
    if np.all(np.abs(d - n) < 1e-7) and np.any(n != 0):
        return [int(v) for v in n]
    return None


# ---------------------------------------------------------------- the chain

def judge(lhs: Node, rhs: Node, lv=None, rv=None, points: Points | None = None,
          random_search: bool = True) -> Identity:
    """Run the filter chain on one candidate ``lhs = rhs``.

    ``lv``/``rv`` are ``(v, k, bad, amb)`` at ``points`` (computed if absent).
    """
    pts = points or Points.default()
    lv = lv if lv is not None else vec_eval(lhs, pts.x, pts.y, z=pts.z)
    rv = rv if rv is not None else vec_eval(rhs, pts.x, pts.y, z=pts.z)
    idn = Identity(lhs, rhs)
    for s in STRATA:
        cols = pts.cols([s])
        ev, agree = _agree(lv, rv, cols)
        amb = (lv[3][cols] | rv[3][cols]).any()
        if ev.sum() < MIN_POINTS:
            idn.status[s], idn.reason[s] = "unchecked", "cut-ambiguous" if amb else "unevaluable"
            continue
        if not agree:
            idn.status[s], idn.reason[s] = "fails", "signature"
            continue
        hcols = pts.cols([s], "hold")
        hev, hagree = _agree(lv, rv, hcols)
        if not hagree:
            idn.status[s], idn.reason[s] = "fails", "held-out"
            continue
        # 50 digits, branch-exact, at two evaluable probes (held-out first).
        order = np.concatenate([hcols[hev], cols[ev]])
        verdicts = []
        for c in order:
            v = _mp_compare(lhs, rhs, pts.x[c], pts.y[c], pts.z[c])
            if v is not None:
                verdicts.append(v)
            if len(verdicts) == 2:
                break
        if "differ" in verdicts:
            idn.status[s], idn.reason[s] = "fails", "mpmath"
        elif "ambiguous" in verdicts or not verdicts:
            idn.status[s] = "unchecked"
            idn.reason[s] = "cut-ambiguous" if "ambiguous" in verdicts else "unevaluable"
        else:
            idn.status[s], idn.reason[s] = "holds", ""
    if random_search:
        _counterexample_search(idn)
        _boundary_search(idn)
    _unevaluable_search(idn, lv, rv, pts, random_search)
    if "generic" in idn.fails:
        idn.unwinding = _unwinding(lv, rv, pts.cols(["generic"]))
    if idn.alive and random_search:
        idn.mod2pi = _mod2pi(idn)
    return idn


def _unevaluable_search(idn: Identity, lv, rv, pts: Points, random_search: bool) -> None:
    """Branch-exact mpmath at every probe the float evaluator flagged (bad or
    ambiguous on either side), main and held-out; plus up to ``MP_UNEVAL``
    flagged random points.  A ``differ`` fails the stratum."""
    for s in idn.holds:
        cols = np.concatenate([pts.cols([s]), pts.cols([s], "hold")])
        flagged = cols[lv[2][cols] | lv[3][cols] | rv[2][cols] | rv[3][cols]]
        found = None
        for c in flagged:
            if _mp_compare(idn.lhs, idn.rhs, pts.x[c], pts.y[c], pts.z[c]) == "differ":
                found = (pts.x[c], pts.y[c], pts.z[c])
                break
        if found is None and random_search:
            x, y, z = random_points(s)
            (_, _, ba, aa), (_, _, bb, ab) = _random_values(idn.lhs, s), _random_values(idn.rhs, s)
            for i in np.flatnonzero(ba | aa | bb | ab)[:MP_UNEVAL]:
                if _mp_compare(idn.lhs, idn.rhs, x[i], y[i], z[i]) == "differ":
                    found = (x[i], y[i], z[i])
                    break
        if found is not None:
            idn.status[s], idn.reason[s] = "fails", "flagged"
            idn.counterexamples[s] = [repr(complex(v)) for v in found]


def _boundary_search(idn: Identity) -> None:
    for s in idn.holds:
        ce = boundary.search(idn.lhs, idn.rhs, s, _mp_compare, SUSPECT, MP_RECHECK + 1)
        if ce is not None:
            idn.status[s], idn.reason[s] = "fails", "boundary"
            idn.counterexamples[s] = [repr(v) for v in ce]


MOD2PI_TOL = 1e-7


def _mod2pi(idn: Identity) -> bool:
    """``lhs - rhs`` is in ``2*pi*i*Z`` at every evaluable random point of
    every stratum (and at least one point is evaluable)."""
    seen = False
    for s in STRATA:
        (a, _, ba, aa), (b, _, bb, ab) = _random_values(idn.lhs, s), _random_values(idn.rhs, s)
        ev = ~(ba | aa | bb | ab)
        if not ev.any():
            continue
        d = a[ev] - b[ev]
        n = np.round(d.imag / (2 * np.pi))
        with np.errstate(all="ignore"):
            if not np.all(np.abs(d - 2j * np.pi * n) <= MOD2PI_TOL * (1 + np.abs(b[ev]))):
                return False
        seen = True
    return seen


def _counterexample_search(idn: Identity) -> None:
    for s in idn.holds:
        x, y, z = random_points(s)
        (a, _, ba, aa), (b, _, bb, ab) = _random_values(idn.lhs, s), _random_values(idn.rhs, s)
        ev = ~(ba | aa | bb | ab)
        with np.errstate(all="ignore"):
            err = np.where(ev, np.abs(a - b) / (1 + np.abs(b)), 0.0)
        worst = np.argsort(-err)[:MP_RECHECK]
        for i in worst:
            if err[i] <= SUSPECT:
                break
            if _mp_compare(idn.lhs, idn.rhs, x[i], y[i], z[i]) == "differ":
                idn.status[s], idn.reason[s] = "fails", "counterexample"
                idn.counterexamples[s] = [repr(complex(v[i])) for v in (x, y, z)]
                break


# ---------------------------------------------------------------- mining

@dataclass
class MineResult:
    identities: list           # every judged candidate (alive or not)
    classes: dict              # stratum -> number of classes per max size
    ambiguous_trees: dict      # stratum -> trees with a cut-ambiguous probe
    candidates: int


def mine(lib: LawLibrary, random_search: bool = True, verbose: bool = False,
         workers: int | None = None) -> MineResult:
    tokens = {}

    def order_key(i):
        # (internals, Gödel number); trees with macro leaves (whose Gödel
        # number is that of the expansion, far too large to compute in bulk)
        # sort after pure trees of the same size, by serialized bytes.
        if i not in tokens:
            t = lib.tree(i)
            tokens[i] = (True, serialize(t)) if has_macro(t) else (False, godel_encode(t))
        return (int(lib.internals[i]), tokens[i])

    pairs: dict = {}
    classes = {}
    for s in STRATA:
        ok = np.nonzero(lib.ok(s))[0]
        keys = lib.keys(s)[ok]
        order = np.argsort(keys, kind="stable")
        ks, starts = np.unique(keys[order], return_index=True)
        classes[s] = len(ks)
        bounds = list(starts) + [len(order)]
        for g in range(len(ks)):
            members = ok[order[bounds[g]:bounds[g + 1]]]
            if len(members) < 2:
                continue
            members = sorted((int(m) for m in members), key=order_key)
            for m in members[1:]:
                pairs.setdefault((m, members[0]), None)
    if verbose:
        print(f"  {len(pairs):,} candidate pairs", flush=True)
    by_rhs = sorted(pairs, key=lambda p: (order_key(p[1]), order_key(p[0])))
    workers = min(workers or os.cpu_count() or 1, max(1, len(by_rhs) // 200))
    if workers <= 1:
        out = _judge_chunk(lib, by_rhs, random_search, verbose)
    else:
        # Contiguous chunks keep candidates sharing a rhs together (caches);
        # results are concatenated in candidate order, so output does not
        # depend on the worker count.  Fork shares the library copy-on-write.
        global _POOL_LIB
        _POOL_LIB = lib
        size = -(-len(by_rhs) // (workers * 8))
        chunks = [(by_rhs[i:i + size], random_search) for i in range(0, len(by_rhs), size)]
        out = []
        with mp_.get_context("fork").Pool(workers) as pool:
            for part in pool.imap(_judge_pool, chunks):
                out += part
                if verbose:
                    print(f"  judged {len(out):,} / {len(by_rhs):,}", flush=True)
        _POOL_LIB = None
    amb = {s: int(lib.ambiguous(s).sum()) for s in STRATA}
    return MineResult(out, classes, amb, len(pairs))


_POOL_LIB = None


def _judge_pool(args):
    pairs, random_search = args
    return _judge_chunk(_POOL_LIB, pairs, random_search, False)


def _judge_chunk(lib: LawLibrary, pairs, random_search: bool, verbose: bool) -> list:
    pts, out = lib.points, []
    for n, (l, r) in enumerate(pairs):
        lv = (lib.vals[l], lib.k[l], lib.bad[l], lib.amb[l])
        rv = (lib.vals[r], lib.k[r], lib.bad[r], lib.amb[r])
        out.append(judge(lib.tree(l), lib.tree(r), lv, rv, pts, random_search))
        if verbose and (n + 1) % 2000 == 0:
            print(f"  judged {n + 1:,}", flush=True)
    return out


# ---------------------------------------------------------------- gadget specs

def profile_against(tree: Node, fn_np, fn_mp, points: Points | None = None) -> dict:
    """Per stratum, does ``tree`` compute the function ``fn``?

    Same chain as ``judge``: main probes, held-out probes, two 50-digit
    branch-exact points, then ``N_RANDOM`` random points with every suspect
    re-checked at 50 digits.  ``fn_np`` acts on numpy arrays, ``fn_mp`` on
    one ``mpc``.  Returns stratum -> ``holds`` / ``fails: <filter>`` /
    ``unchecked``.
    """
    pts = points or Points.default()
    out = {}

    def compare(x, v, bad, amb, tol):
        with np.errstate(all="ignore"):
            want = fn_np(x)
            ev = ~(bad | amb) & np.isfinite(want)
            err = np.where(ev, np.abs(v - want) / (1 + np.abs(want)), 0.0)
        return ev, err

    def mp_ok(x):
        with mp.workdps(50):
            got = _mp_value(tree, complex(x), complex(x))
            if got is None or isinstance(got, str):
                return got
            want = fn_mp(mp.mpc(x))
            return "equal" if abs(got - want) <= REL_MP * (1 + abs(want)) else "differ"

    v, _, bad, amb = vec_eval(tree, pts.x, pts.x)
    for s in STRATA:
        cols, hcols = pts.cols([s]), pts.cols([s], "hold")
        ev, err = compare(pts.x[cols], v[cols], bad[cols], amb[cols], REL_FLOAT)
        if ev.sum() < MIN_POINTS:
            out[s] = "unchecked"
            continue
        if (err > REL_FLOAT).any():
            out[s] = "fails: signature"
            continue
        hev, herr = compare(pts.x[hcols], v[hcols], bad[hcols], amb[hcols], REL_FLOAT)
        if (herr > REL_FLOAT).any():
            out[s] = "fails: held-out"
            continue
        verdicts = [r for r in (mp_ok(pts.x[c]) for c in np.concatenate([hcols[hev], cols[ev]])[:2])
                    if r is not None]
        if "differ" in verdicts:
            out[s] = "fails: mpmath"
            continue
        if not verdicts or "ambiguous" in verdicts:
            out[s] = "unchecked"
            continue
        x, _, _ = random_points(s)
        rv, _, rb, ra = vec_eval(tree, x, x)
        rev, rerr = compare(x, rv, rb, ra, SUSPECT)
        out[s] = "holds"
        for i in np.argsort(-rerr)[:MP_RECHECK]:
            if rerr[i] <= SUSPECT:
                break
            if mp_ok(x[i]) == "differ":
                out[s] = "fails: counterexample"
                break
    return out
