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
   the evaluable held-out, then main, probes until ``MIN_EXACT`` agree; a
   cut-ambiguous tree leaves the stratum unchecked, and so do fewer than
   ``MIN_EXACT`` conclusive comparisons (``exact-inconclusive``);
4. ``counterexample`` -- ``N_RANDOM`` random points of the stratum in float,
   every suspicious point re-checked at 50 digits before it counts; a
   suspect the re-check cannot settle leaves the stratum unchecked
   (``suspect-ambiguous`` / ``suspect-unevaluable``);
5. ``boundary``   -- points on both sides of every place where a ``Log``
   argument crosses the cut along random lines of the stratum
   (``eml.boundary``).  Float suspects and float-flagged points (the first
   ``MP_UNEVAL``, counted in ``Identity.flagged_boundary``) are re-checked in
   mpmath; no verdict -> ``boundary-ambiguous`` / ``boundary-unevaluable``.
   Random points miss thin cells of the unwinding defect; this targets them.
6. ``wide``       -- strata are **unbounded** regions (as the Lean guards,
   ``lawlib.in_domain`` and the e-graph's abstract guard state them; the
   ``|z| <= 5`` probes are where signatures are taken, not the claim), so
   every held stratum is also checked exactly (50 digits; an equal result
   is confirmed at 100, a 50-digit difference is final -- see
   ``_mp_compare_sides``) at ``wide_points``: 24 log-spaced magnitudes
   5 .. 1000, with every non-empty subset of the rule's variables far (the
   others at ordinary stratum values), both signs on the imaginary axis
   and the planes.  A difference fails the stratum; points with no verdict
   (overflow of exp towers, cut-ambiguous) are counted in ``Identity.wide``
   and make the rule ``sampled``.  A finite grid cannot certify an
   unbounded stratum (``F(z) = eml(z, eml(eml(z, eml(e, x)), 1))`` passes
   it yet ``F(i) = F(1)`` fails at ``x = 4e6``): the result is evidence
   (``EVIDENCE``), and only Lean-proved rules derive soundly (``eml.ruler``).
7. ``witness``    -- retained witnesses (``laws/witnesses.json``: known
   counterexamples for this pair of trees, plus any the caller passes, e.g.
   the record's stored counterexamples on re-judging) are replayed at 80
   and 160 digits on every held stratum they lie in; a difference at both
   fails the stratum, anything else leaves it ``unchecked``
   (``witness-no-verdict``).
6. ``flagged``    -- the probes the float evaluator could not judge (a
   ``Log`` argument near 0, an overflow, a float-ambiguous cut) are not
   skipped: every such main/held-out probe is evaluated branch-exactly in
   mpmath.  A difference there fails the stratum.  A re-check that reaches
   no verdict -- a cut the exact evaluator cannot settle, or a point mpmath
   cannot evaluate either -- leaves the stratum ``unchecked``
   (``flagged-ambiguous`` / ``flagged-unevaluable``), never ``holds``.
   Flagged *random* points are re-checked the same way, but only the first
   ``MP_UNEVAL`` per stratum (there can be thousands, at ~20 ms each).  The
   cap is explicit: ``Identity.flagged_random`` counts flagged, re-checked,
   ambiguous and mpmath-unevaluable points per stratum, and
   ``Identity.verification`` is ``full`` only when every flagged random
   point of every held stratum was re-checked (``sampled`` otherwise,
   ``probes-only`` without the random search).
   (Before this filter, four ``{1,x,i}`` rules that differ by ``2*pi*i`` or
   by ~2.3 at ``x = +-0.37`` passed, because floats flagged exactly those
   probes.)

``judge`` (tree = tree) and ``profile_against`` (tree = target function)
run this one chain (``_judge_sides``); only the evaluators of the two sides
differ.  The boundary filter needs the ``Log`` arguments of both sides: a
target function without declared cut sites (``target_sites``) leaves every
otherwise-holding stratum ``unchecked`` (``boundary-incomplete``).

The labels follow the surviving profile: ``rejected`` (fails on every
stratum), ``unverified`` (holds nowhere, but some stratum is unchecked),
``global`` (holds on *every* stratum), ``generic-partial`` (holds on the generic plane, fails nowhere,
but some stratum is unchecked), ``off-cut`` (generic holds, a line fails),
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
import json
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import mpmath as mp
import numpy as np

from eml import boundary, exact_eval
from eml.canonical import serialize
from eml.godel import godel_encode
from eml.macros import has_macro
from eml.lawlib import N_HOLD, N_MAIN, STRATA, LawLibrary, Points, sample, vec_eval
from eml.tree import EML, Leaf, Node, internal_count, is_var, pretty, var

REL_FLOAT = 1e-9          # float agreement (values carry ~1e-13 relative error)
REL_MP = mp.mpf("1e-30")
MP_CONFIRM = 100          # digits for the second, noise-vs-difference evaluation
MIN_POINTS = 3            # evaluable main probes needed to judge a stratum
N_RANDOM = 10_000
SUSPECT = 1e-7            # float mismatch that triggers a 50-digit re-check
MP_RECHECK = 3
MP_SUSPECTS = 16          # float suspects re-checked in mpmath, per stratum and search
MP_UNEVAL = 8             # flagged random points re-checked in mpmath, per stratum

# Stamped on every record this module writes (rulebooks included).  Bump it
# whenever the chain changes in a way that can change a verdict; exporters
# (``eml.rulebook``) treat records without the current stamp as stale.
VERIFIER_VERSION = "laws-chain-2026-12-10.8"
# What a probe-graded verdict rests on (records and corpus rows carry it as
# ``evidence``; nothing probe-based is a proof -- only Lean is, ``eml.lean_laws``).
EVIDENCE = (f"probes(strata sampled at |z| <= 5: {N_MAIN} main + {N_HOLD} held-out each, "
            f"{N_RANDOM:,} random, boundary crossings; wide |z| 5..1000 at 24 log-spaced "
            f"magnitudes, every subset of variables far; exact 50/100 digits; retained "
            f"witnesses 80/160 digits; verifier {VERIFIER_VERSION})")

# Conclusive (equal) 50/100-digit comparisons a stratum needs at its
# evaluable main / held-out probes before it can hold.
MIN_EXACT = 2

# Unchecked causes that mean "a check was attempted and reached no verdict".
NO_VERDICT = ("flagged-ambiguous", "flagged-unevaluable", "boundary-incomplete",
              "boundary-ambiguous", "boundary-unevaluable", "suspect-ambiguous",
              "suspect-unevaluable", "exact-inconclusive")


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
    # stratum -> {flagged, rechecked, ambiguous, unevaluable}: flagged random
    # points and what the (capped) mpmath re-check made of them.
    flagged_random: dict = field(default_factory=dict)
    flagged_boundary: dict = field(default_factory=dict)    # same, boundary points
    suspects: dict = field(default_factory=dict)    # stratum -> {"found", "rechecked"}
    wide: dict = field(default_factory=dict)        # stratum -> {"points", "equal", "no_verdict"}
    witness: dict = field(default_factory=dict)     # stratum -> {"replayed", "equal"}
    random_searched: bool = False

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
            # no stratum verified: refuted only if none is left unchecked
            return "unverified" if self.unchecked else "rejected"
        if "generic" in h:
            if self.fails:
                return "off-cut"
            return "global" if len(h) == len(STRATA) else "generic-partial"
        if "strip" in h:
            return "strip"
        if "right_half" in h:
            return "half-plane"
        if h & {"pos_real", "neg_real"}:
            return "real-line"
        return "imag-axis"

    @property
    def verification(self) -> str:
        """``full``: every flagged random point of every held stratum was
        re-checked in mpmath with a verdict, and no stratum was left
        unchecked by a re-check without one.  ``sampled``: the ``MP_UNEVAL``
        cap left flagged points unchecked, or some re-check reached no
        verdict.  ``probes-only``: no random search was run."""
        if not self.random_searched:
            return "probes-only"
        if any(self.reason.get(s) in NO_VERDICT for s in self.unchecked):
            return "sampled"
        for s in self.holds:
            for f in (self.flagged_random.get(s), self.flagged_boundary.get(s, _NONE_FLAGGED)):
                if f is None or f["rechecked"] < f["flagged"] or f["ambiguous"] or f["unevaluable"]:
                    return "sampled"
            sus = self.suspects.get(s)
            if sus and sus["rechecked"] < sus["found"]:
                return "sampled"
            w = self.wide.get(s)
            if w is None or w["no_verdict"]:
                return "sampled"
        return "full"

    @property
    def size(self) -> int:
        return internal_count(self.lhs)

    def rejected_by(self) -> str | None:
        """The first filter that failed a stratum, in filter order."""
        for f in ("signature", "held-out", "mpmath", "counterexample", "boundary", "flagged"):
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
                "counterexamples": self.counterexamples or None,
                "verification": self.verification,
                "flagged_random": self.flagged_random or None,
                "flagged_boundary": self.flagged_boundary or None,
                "suspects": self.suspects or None,
                "wide": self.wide or None,
                "witness": self.witness or None,
                "evidence": (evidence_of(self.lhs, self.rhs) if self.holds
                             else "none (holds on no stratum)"),
                "verifier": VERIFIER_VERSION}


_NONE_FLAGGED = {"flagged": 0, "rechecked": 0, "ambiguous": 0, "unevaluable": 0}


def verdicts(idn: Identity) -> dict:
    """Stratum -> ``holds`` / ``fails: <filter>`` / ``unchecked: <cause>``.
    Without the random search a held stratum reads ``holds: probes-only``
    (never plain ``holds``)."""
    held = "holds" if idn.verification != "probes-only" else "holds: probes-only"
    return {s: held if idn.status.get(s) == "holds"
            else f"{idn.status.get(s, 'unchecked')}: {idn.reason.get(s) or 'not judged'}"
            for s in STRATA}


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


class _TreeSide:
    """One side of a comparison: a tree (float: ``vec_eval``; exact: mpmath)."""

    def __init__(self, tree: Node):
        self.tree = tree
        self.log_args = tuple(boundary.log_sites(tree))

    def vec(self, x, y, z):
        return vec_eval(self.tree, x, y, z=z)

    def at(self, x, y, z, dps):
        return _mp_value(self.tree, complex(x), complex(y), complex(z), dps)

    def random(self, stratum):
        return _random_values(self.tree, stratum)


class _FnSide:
    """One side of a comparison: a target function, ``fn(x)`` (``diagonal``)
    or ``fn(x, y, z)``.  Non-finite float values are flagged like overflow;
    ``exact_eval.Ambiguous`` from ``fn_mp`` is a cut-ambiguous point.

    ``log_args``: the trees whose crossings of the negative real axis are the
    function's branch cuts (``()`` for an entire function); ``None`` when
    unknown, which makes the boundary filter incomplete."""

    def __init__(self, fn_np, fn_mp, diagonal: bool = True, log_args=None):
        self.fn_np, self.fn_mp, self.diagonal = fn_np, fn_mp, diagonal
        self.log_args = None if log_args is None else tuple(log_args)
        self._rand: dict = {}

    def vec(self, x, y, z):
        with np.errstate(all="ignore"):
            v = self.fn_np(x) if self.diagonal else self.fn_np(x, y, z)
            v = np.asarray(v, dtype=complex) * np.ones(len(x))
        bad = ~np.isfinite(v)
        return v, None, bad, np.zeros(len(v), bool)

    def at(self, x, y, z, dps):
        with mp.workdps(dps):
            args = (mp.mpc(complex(x)),) if self.diagonal else \
                tuple(mp.mpc(complex(a)) for a in (x, y, z))
            try:
                v = mp.mpc(self.fn_mp(*args))
            except exact_eval.Ambiguous:
                return "ambiguous"
            except (exact_eval.EvalReject, ZeroDivisionError, OverflowError, ValueError):
                return None
            return v if mp.isfinite(v) else None

    def random(self, stratum):
        if stratum not in self._rand:
            self._rand[stratum] = self.vec(*random_points(stratum))
        return self._rand[stratum]


def _mp_compare(lhs, rhs, x, y, z=0j):
    """``_mp_compare_sides`` for two trees."""
    return _mp_compare_sides(_TreeSide(lhs), _TreeSide(rhs), x, y, z)


def _mp_compare_sides(L, R, x, y, z=0j):
    """'equal' / 'differ' / 'ambiguous' / None (unevaluable) at one point.

    A 50-digit difference (``|a - b| > 1e-30 (1 + |b|)``) is returned as
    ``differ`` without a 100-digit confirmation (rounding at 50 digits is
    far below that threshold for these trees); only an *equal* result is
    confirmed.

    Equal at 50 digits (``|a - b| <= 1e-30 (1 + |b|)``) is not enough near
    zero: a side that is 1e-38 but never 0 passes that test (the n = 6
    cross-reference found such "rules", e.g. ``exp(exp(u)) = 0``).  So a
    50-digit match is re-evaluated at 100 digits: rounding noise shrinks
    with precision, a real difference does not.  Equal only if the
    difference drops by ``1e20`` (or stays below ``1e-80`` from exact 0).
    """
    x, y, z = complex(x), complex(y), complex(z)
    a, b = L.at(x, y, z, 50), R.at(x, y, z, 50)
    if isinstance(a, str) or isinstance(b, str):
        return "ambiguous"
    if a is None or b is None:
        return None
    with mp.workdps(50):
        d1 = abs(a - b)
        if d1 > REL_MP * (1 + abs(b)):
            return "differ"
    a2, b2 = L.at(x, y, z, MP_CONFIRM), R.at(x, y, z, MP_CONFIRM)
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
          random_search: bool = True, witnesses=(), retained: bool = True) -> Identity:
    """Run the filter chain on one candidate ``lhs = rhs``.

    ``lv``/``rv`` are ``(v, k, bad, amb)`` at ``points`` (computed if absent).
    ``witnesses``: extra ``(x, y, z)`` points to replay (filter 7);
    ``retained``: also replay ``laws/witnesses.json`` for this pair.
    """
    pts = points or Points.default()
    L, R = _TreeSide(lhs), _TreeSide(rhs)
    lv = lv if lv is not None else L.vec(pts.x, pts.y, pts.z)
    rv = rv if rv is not None else R.vec(pts.x, pts.y, pts.z)
    idn = _judge_sides(Identity(lhs, rhs), L, R, lv, rv, pts, random_search,
                       witnesses, retained)
    if "generic" in idn.fails:
        idn.unwinding = _unwinding(lv, rv, pts.cols(["generic"]))
    if idn.alive and random_search:
        idn.mod2pi = _mod2pi(idn)
    return idn


def _judge_sides(idn: Identity, L, R, lv, rv, pts: Points, random_search: bool,
                 witnesses=(), retained: bool = True) -> Identity:
    """The filter chain proper, on two sides (``_TreeSide`` / ``_FnSide``),
    ending with the witness replay (filter 7): ``witnesses`` plus, for two
    trees and ``retained``, ``laws/witnesses.json`` -- so every entry point
    that exposes a verdict (``judge``, ``profile_identity`` /
    ``profile_against``) applies it."""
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
        # 50 digits, branch-exact, at evaluable probes (held-out first) until
        # MIN_EXACT agree; a comparison without a verdict does not count.
        order = np.concatenate([hcols[hev], cols[ev]])
        verdicts = []
        for c in order:
            v = _mp_compare_sides(L, R, pts.x[c], pts.y[c], pts.z[c])
            if v is None:
                continue
            verdicts.append(v)
            if v == "differ" or verdicts.count("equal") == MIN_EXACT:
                break
        if "differ" in verdicts:
            idn.status[s], idn.reason[s] = "fails", "mpmath"
        elif "ambiguous" in verdicts:
            idn.status[s], idn.reason[s] = "unchecked", "cut-ambiguous"
        elif verdicts.count("equal") < MIN_EXACT:
            idn.status[s], idn.reason[s] = "unchecked", "exact-inconclusive"
        else:
            idn.status[s], idn.reason[s] = "holds", ""
    if random_search:
        _counterexample_search(idn, L, R)
    _boundary_search(idn, L, R, search=random_search)
    _unevaluable_search(idn, lv, rv, pts, random_search, L, R)
    if random_search:
        _wide_search(idn, L, R)
    wit = [tuple(complex(c) for c in p) for p in witnesses]
    lt, rt = getattr(L, "tree", None), getattr(R, "tree", None)
    if retained and lt is not None and rt is not None:
        wit += retained_for(lt, rt)
    if wit:
        _witness_replay(idn, L, R, wit)
    return idn


WIDE_MAGS = np.geomspace(5.0, 1000.0, 24)
_WIDE: dict = {}


def _far(stratum: str, m: float, rng, sign: float = 1.0) -> complex:
    """A point of the (unbounded) stratum at magnitude about ``m``."""
    if stratum == "pos_real":
        return complex(m)
    if stratum == "neg_real":
        return complex(-m)
    if stratum == "imag_axis":
        return complex(0, sign * m)
    if stratum == "strip":
        return complex(sign * m, rng.uniform(-np.pi + 1e-3, np.pi - 1e-3))
    if stratum == "right_half":
        return m * np.exp(1j * rng.uniform(-np.pi / 2 + 1e-3, np.pi / 2 - 1e-3))
    return m * np.exp(1j * rng.uniform(-np.pi, np.pi))


def wide_points(stratum: str, nvars: int = 3) -> list:
    """Deterministic ``(x, y, z)`` points far out in an unbounded stratum:
    per magnitude and sign, every non-empty subset of the first ``nvars``
    variables far (alternating signs among them), the rest at ordinary
    stratum values."""
    key = (stratum, nvars)
    if key not in _WIDE:
        rng = np.random.default_rng(4000 + STRATA.index(stratum))
        signs = (1.0, -1.0) if stratum in ("imag_axis", "strip", "generic", "right_half") \
            else (1.0,)
        subsets = [[k for k in range(nvars) if mask >> k & 1] for mask in range(1, 1 << nvars)]
        out = []
        for m in WIDE_MAGS:
            for sg in signs:
                for sub in subsets:
                    p = [complex(t) for t in sample(stratum, rng, 3)]
                    for j, k in enumerate(sub):
                        p[k] = _far(stratum, m, rng, sg * (-1) ** j)
                    out.append(tuple(p))
        _WIDE[key] = out
    return _WIDE[key]


def _nvars(side) -> int:
    """Variables a side can depend on (x, y, z prefix; 3 if unknown)."""
    tree = getattr(side, "tree", None)
    if tree is None:
        return 3
    ids = _var_ids(tree)
    return max(ids) if ids else 1


def _var_ids(t: Node) -> set:
    if isinstance(t, Leaf):
        return {t.id} if is_var(t) else set()
    return _var_ids(t.left) | _var_ids(t.right)


def _wide_search(idn: Identity, L=None, R=None) -> None:
    L, R = _sides(idn, L, R)
    nv = max(_nvars(L), _nvars(R))
    for s in idn.holds:
        c = {"points": 0, "equal": 0, "no_verdict": 0}
        for p in wide_points(s, nv):
            v = _mp_compare_sides(L, R, *p)
            c["points"] += 1
            if v == "differ":
                idn.status[s], idn.reason[s] = "fails", "wide"
                idn.counterexamples[s] = [repr(complex(t)) for t in p]
                break
            c["equal" if v == "equal" else "no_verdict"] += 1
        idn.wide[s] = c


# ---------------------------------------------------------------- witnesses

WITNESS_FILE = Path(__file__).resolve().parent.parent / "laws" / "witnesses.json"
WITNESS_DPS = (80, 160)


@lru_cache(maxsize=1)
def retained_witnesses() -> tuple:
    """``laws/witnesses.json``: known counterexamples, one per rule-stratum."""
    if not WITNESS_FILE.exists():
        return ()
    return tuple(json.loads(WITNESS_FILE.read_text()))


@lru_cache(maxsize=1)
def _witness_index() -> dict:
    out: dict = {}
    for w in retained_witnesses():
        p = tuple(complex(c) for c in w["point"])
        out.setdefault((w["lhs_hex"], w["rhs_hex"]), []).append(p)
        out.setdefault((w["rhs_hex"], w["lhs_hex"]), []).append(p)
    return out


def retained_for(lhs: Node, rhs: Node) -> list:
    return list(_witness_index().get((serialize(lhs).hex(), serialize(rhs).hex()), ()))


def _compare_at(L, R, p, dps: int):
    """'equal' / 'differ' / 'ambiguous' / None at ``dps`` digits."""
    a, b = L.at(*p, dps), R.at(*p, dps)
    if isinstance(a, str) or isinstance(b, str):
        return "ambiguous"
    if a is None or b is None:
        return None
    with mp.workdps(dps):
        return "differ" if abs(a - b) > mp.mpf(10) ** (-(dps // 2)) * (1 + abs(b)) else "equal"


def _in_claim(p, s: str, holds, used) -> bool:
    """Does the point lie in stratum ``s`` of a rule holding on ``holds``:
    every used variable in that stratum's part of the claim
    (``lawlib.in_claimed``, the same region ``in_domain`` states)?"""
    from eml.lawlib import in_claimed
    vals = np.array([p[k - 1] for k in sorted(used)]) if used else np.array([p[0]])
    return bool(in_claimed(vals, s, holds).all())


def _used_vars(side) -> set:
    tree = getattr(side, "tree", None)
    if tree is not None:
        return _var_ids(tree)
    return {1} if getattr(side, "diagonal", False) else {1, 2, 3}


def _witness_replay(idn: Identity, L, R, points) -> None:
    used = _used_vars(L) | _used_vars(R)
    for s in list(idn.holds):
        c = {"replayed": 0, "equal": 0}
        for p in points:
            if not _in_claim(p, s, idn.holds, used):
                continue
            c["replayed"] += 1
            v = [_compare_at(L, R, p, d) for d in WITNESS_DPS]
            if v == ["differ", "differ"]:
                idn.status[s], idn.reason[s] = "fails", "witness"
                idn.counterexamples[s] = [repr(complex(t)) for t in p]
                break
            if v != ["equal", "equal"]:
                idn.status[s], idn.reason[s] = "unchecked", "witness-no-verdict"
                break
            c["equal"] += 1
        if c["replayed"]:
            idn.witness[s] = c


def evidence_of(lhs: Node, rhs: Node) -> str:
    """``lean(<theorem> @ <file>)`` if a kernel-checked theorem states exactly
    ``lhs = rhs`` (``eml.lean_laws``), else ``EVIDENCE`` (probes)."""
    from eml import lean_laws
    law = lean_laws.lookup(lhs, rhs)
    return f"lean({law.theorem} @ {law.file})" if law is not None else EVIDENCE


def _count_suspects(idn: Identity, s: str, found: int, rechecked: int) -> None:
    """Float suspects (relative mismatch > ``SUSPECT``) seen and re-checked;
    a stratum that holds with fewer re-checked than seen is ``sampled``."""
    c = idn.suspects.setdefault(s, {"found": 0, "rechecked": 0})
    c["found"] += found
    c["rechecked"] += rechecked


def _recheck(L, R, points) -> tuple:
    """mpmath at each ``(x, y, z)``: ``(first differing point or None,
    ambiguous count, unevaluable count, points checked)``."""
    amb = unev = n = 0
    for p in points:
        v = _mp_compare_sides(L, R, *p)
        n += 1
        if v == "differ":
            return p, amb, unev, n
        amb += v == "ambiguous"
        unev += v is None
    return None, amb, unev, n


def _sides(idn: Identity, L, R):
    return (L or _TreeSide(idn.lhs)), (R or _TreeSide(idn.rhs))


def _no_verdict(ambiguous: int, unevaluable: int) -> str | None:
    if ambiguous:
        return "flagged-ambiguous"
    return "flagged-unevaluable" if unevaluable else None


def _unevaluable_search(idn: Identity, lv, rv, pts: Points, random_search: bool,
                        L=None, R=None) -> None:
    """Branch-exact mpmath at every probe the float evaluator flagged (bad or
    ambiguous on either side), main and held-out; then at the first
    ``MP_UNEVAL`` flagged random points (counted in ``idn.flagged_random``).
    A ``differ`` fails the stratum; a re-check with no verdict (ambiguous, or
    unevaluable in mpmath too) leaves it ``unchecked``."""
    L, R = _sides(idn, L, R)
    idn.random_searched = idn.random_searched or random_search
    for s in idn.holds:
        cols = np.concatenate([pts.cols([s]), pts.cols([s], "hold")])
        flagged = cols[lv[2][cols] | lv[3][cols] | rv[2][cols] | rv[3][cols]]
        found, amb, unev = None, 0, 0
        for c in flagged:
            v = _mp_compare_sides(L, R, pts.x[c], pts.y[c], pts.z[c])
            if v == "differ":
                found = (pts.x[c], pts.y[c], pts.z[c])
                break
            amb += v == "ambiguous"
            unev += v is None
        if found is None and not (amb or unev) and random_search:
            x, y, z = random_points(s)
            (_, _, ba, aa), (_, _, bb, ab) = L.random(s), R.random(s)
            idx = np.flatnonzero(ba | aa | bb | ab)
            stats = {"flagged": int(len(idx)), "rechecked": 0, "ambiguous": 0, "unevaluable": 0}
            for i in idx[:MP_UNEVAL]:
                v = _mp_compare_sides(L, R, x[i], y[i], z[i])
                stats["rechecked"] += 1
                if v == "differ":
                    found = (x[i], y[i], z[i])
                    break
                stats["ambiguous"] += v == "ambiguous"
                stats["unevaluable"] += v is None
            idn.flagged_random[s] = stats
            amb, unev = stats["ambiguous"], stats["unevaluable"]
        if found is not None:
            idn.status[s], idn.reason[s] = "fails", "flagged"
            idn.counterexamples[s] = [repr(complex(v)) for v in found]
        elif _no_verdict(amb, unev):
            idn.status[s], idn.reason[s] = "unchecked", _no_verdict(amb, unev)


def _boundary_search(idn: Identity, L=None, R=None, search: bool = True) -> None:
    """``eml.boundary``: test points either side of every cut crossing of a
    ``Log`` argument of either side.  Float suspects, and the first
    ``MP_UNEVAL`` float-flagged points, are re-checked in mpmath: a
    difference fails the stratum, a re-check without a verdict leaves it
    unchecked.  If a side's cut sites are unknown the search is incomplete
    and no stratum may hold (``boundary-incomplete``) -- with or without
    ``search``."""
    L, R = _sides(idn, L, R)
    complete = L.log_args is not None and R.log_args is not None
    sites: list = []
    for t in (L.log_args or ()) + (R.log_args or ()):
        if t not in sites:
            sites.append(t)
    for s in idn.holds:
        if not complete:
            idn.status[s], idn.reason[s] = "unchecked", "boundary-incomplete"
            continue
        if not search:
            continue
        pts = boundary.crossings_at(sites, s) if sites else np.zeros((3, 0), complex)
        if not pts.shape[1]:
            continue
        a, _, ba, aa = L.vec(pts[0], pts[1], pts[2])
        b, _, bb, ab = R.vec(pts[0], pts[1], pts[2])
        ev = ~(ba | aa | bb | ab)
        with np.errstate(all="ignore"):
            err = np.where(ev, np.abs(a - b) / (1 + np.abs(b)), 0.0)
        suspects = [i for i in np.argsort(-err)[:MP_SUSPECTS] if err[i] > SUSPECT]
        flagged = np.flatnonzero(~ev)
        found, amb, unev, n = _recheck(L, R, (tuple(pts[:, i]) for i in suspects))
        _count_suspects(idn, s, int((err > SUSPECT).sum()), n)
        stats = {"flagged": int(len(flagged)), "rechecked": 0, "ambiguous": 0, "unevaluable": 0}
        if found is None:
            found, fa, fu, n = _recheck(L, R, (tuple(pts[:, i]) for i in flagged[:MP_UNEVAL]))
            stats.update(rechecked=n, ambiguous=fa, unevaluable=fu)
            amb, unev = amb + fa, unev + fu
        idn.flagged_boundary[s] = stats
        if found is not None:
            idn.status[s], idn.reason[s] = "fails", "boundary"
            idn.counterexamples[s] = [repr(complex(v)) for v in found]
        elif amb or unev:
            idn.status[s] = "unchecked"
            idn.reason[s] = "boundary-ambiguous" if amb else "boundary-unevaluable"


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


def _counterexample_search(idn: Identity, L=None, R=None) -> None:
    L, R = _sides(idn, L, R)
    for s in idn.holds:
        x, y, z = random_points(s)
        (a, _, ba, aa), (b, _, bb, ab) = L.random(s), R.random(s)
        ev = ~(ba | aa | bb | ab)
        with np.errstate(all="ignore"):
            err = np.where(ev, np.abs(a - b) / (1 + np.abs(b)), 0.0)
        worst = [i for i in np.argsort(-err)[:MP_SUSPECTS] if err[i] > SUSPECT]
        found, amb, unev, n = _recheck(L, R, ((x[i], y[i], z[i]) for i in worst))
        _count_suspects(idn, s, int((err > SUSPECT).sum()), n)
        if found is not None:
            idn.status[s], idn.reason[s] = "fails", "counterexample"
            idn.counterexamples[s] = [repr(complex(v)) for v in found]
        elif amb or unev:
            idn.status[s] = "unchecked"
            idn.reason[s] = "suspect-ambiguous" if amb else "suspect-unevaluable"


def fresh_pass(identities, seed: int = 99, boundary_seed: int = 7000) -> list:
    """Fresh random and boundary counterexample searches (new seeds) on every
    claimed stratum.  Returns one probe ``Identity`` per identity, carrying
    the statuses after the fresh searches.  The pipeline (validation 5) and
    the rulebook re-judge demote every held stratum the probe loses."""
    saved, saved_seed = dict(_RANDOM), boundary.SEED
    _RANDOM.clear()
    _random_values.cache_clear()
    boundary.SEED = boundary_seed
    out = []
    try:
        for s in STRATA:
            random_points(s, seed)
        for idn in identities:
            probe = Identity(idn.lhs, idn.rhs, dict(idn.status), dict(idn.reason),
                                  idn.unwinding, dict(idn.counterexamples), idn.mod2pi)
            _counterexample_search(probe)
            _boundary_search(probe)
            out.append(probe)
    finally:
        _RANDOM.clear()
        _RANDOM.update(saved)
        _random_values.cache_clear()
        boundary.SEED = saved_seed
    return out


def demote_lost(identities, seed: int = 99, boundary_seed: int = 7000) -> list:
    """``fresh_pass`` and demotion in place: every held stratum the fresh
    pass loses (to ``fails`` or ``unchecked``) takes the probe's status.
    Returns ``(identity, lost strata)`` for each identity demoted."""
    out = []
    for idn, p in zip(identities, fresh_pass(identities, seed, boundary_seed)):
        lost = [s for s in idn.holds if s not in p.holds]
        if lost:
            for s in lost:
                idn.status[s], idn.reason[s] = p.status[s], p.reason[s]
                if s in p.counterexamples:
                    idn.counterexamples[s] = p.counterexamples[s]
            out.append((idn, lost))
    return out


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

def _diagonal(t: Node) -> Node:
    """``t`` with ``y`` and ``z`` replaced by ``x``."""
    if isinstance(t, Leaf):
        return var("x") if t in (var("y"), var("z")) else t
    return EML(_diagonal(t.left), _diagonal(t.right))


def profile_identity(tree: Node, fn_np, fn_mp=None, points: Points | None = None, *,
                     diagonal: bool = True, random_search: bool = True,
                     target_sites=None, witnesses=(), retained: bool = True) -> Identity:
    """Per stratum, does ``tree`` compute the function ``fn``?

    The same chain as ``judge`` (``_judge_sides``), with the target function
    as the right-hand side: the same relative comparison, the same 50/100-digit
    mpmath confirmation, flagged probes re-checked (never masked), the random
    counterexample, boundary and flagged-point searches.  ``fn_np`` acts on
    numpy arrays, ``fn_mp`` on ``mpc``; both take ``x`` (``diagonal``: the
    tree is evaluated at ``y = z = x``) or ``(x, y, z)``.  ``fn_mp`` may raise
    ``exact_eval.Ambiguous``.

    The target may instead be a tree: ``profile_against(tree, target_tree)``
    is judged like ``judge(tree, target_tree)`` (on the diagonal if asked).

    ``target_sites`` (callable targets only): the ``Log`` arguments (trees)
    whose crossings of the negative real axis are the target's branch cuts
    -- ``()`` for an entire function.  It is **trusted**: completeness of a
    caller-supplied tuple cannot be checked for an opaque callable.  Left
    ``None``, the boundary filter cannot see the target's cuts, and no
    stratum can come out ``holds`` (``unchecked: boundary-incomplete``).
    For a tree target the sites are derived from the tree and
    ``target_sites`` is ignored.

    Returns the judged ``Identity`` (rhs ``None``); ``profile_against``
    gives its ``verdicts``.
    """
    pts = points or Points.default()
    if diagonal:
        tree = _diagonal(tree)
        if target_sites is not None:
            target_sites = [_diagonal(t) for t in target_sites]
    if isinstance(fn_np, Node):
        R = _TreeSide(_diagonal(fn_np) if diagonal else fn_np)
    else:
        R = _FnSide(fn_np, fn_mp, diagonal, target_sites)
    L = _TreeSide(tree)
    lv, rv = L.vec(pts.x, pts.y, pts.z), R.vec(pts.x, pts.y, pts.z)
    return _judge_sides(Identity(tree, None), L, R, lv, rv, pts, random_search,
                        witnesses, retained)


def profile_against(tree: Node, fn_np, fn_mp=None, points: Points | None = None, *,
                    diagonal: bool = True, random_search: bool = True,
                    target_sites=None, witnesses=(), retained: bool = True) -> dict:
    """``verdicts(profile_identity(...))``: stratum -> ``holds`` /
    ``fails: <filter>`` / ``unchecked: <cause>``."""
    return verdicts(profile_identity(tree, fn_np, fn_mp, points, diagonal=diagonal,
                                     random_search=random_search, target_sites=target_sites,
                                     witnesses=witnesses, retained=retained))
