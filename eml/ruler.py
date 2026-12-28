"""Exp 8 rule selection: keep an identity as a rule only if equality
saturation over the rules kept so far cannot derive it (Ruler, Nandi et al.
2021), within a stated budget.

Engine: a small in-house e-graph (union-find, hash-consing, rebuild by
re-canonicalisation).  egglog was not used: it is not in the environment, and
the rules here need a semantic side condition that is natural in-house:

* every e-class carries an **analysis**, its branch-exact values at the
  context's probe points (``eml.lawlib.step``);
* a rule ``A -> B`` fires on a match only if (a) its guard holds, i.e. it is
  **proved without probes**, for every context stratum, that the whole
  tuple of pattern-variable bindings lies in **one** stratum of the rule's
  scope (``Rule.scope``) -- the verifier only judged tuples with every
  variable in a common stratum; for ``generic`` the region is the plane
  minus the scope's missing strata, as ``lawlib.in_domain`` -- see
  *Abstract guard* below -- and (b) the instance is numerically true
  at every context probe (catches the finitely many excluded points, such as
  ``exp(L 0) != 0``, that a global rule still has).  Probe agreement (b) is
  only an extra filter, never the justification.

**Abstract guard.**  Each e-class gets a sound abstraction of its values
over the context: an exact real interval (with open ends), or the flags
"pure imaginary", "in the strip |Im| < pi", "in the right half-plane", "not
a negative real".
It is computed once per context stratum (all variables of an input lie in
one stratum; a derived identity is claimed stratum by stratum), and the
guard must hold for each.  Leaves: ``1`` is ``[1, 1]``; ``i`` is imaginary
and in the strip; a variable gets its stratum's abstraction (pos_real
``(0, inf)``, neg_real ``(-inf, 0)``, imag_axis imaginary, strip /
right_half their flag, generic nothing).  A planar-stratum input of a
context with ``generic`` but without ``neg_real`` is not a negative real
(``lawlib.in_domain``: that context's region is the plane minus the
negative axis).  ``eml(a, b)`` of a real ``a`` and a positive real ``b`` is real,
``[e^lo(a) - ln hi(b), e^hi(a) - ln lo(b)]`` rounded outward; with ``b = 1``
and ``a`` in the strip it is ``exp(a)``, not a negative real; with ``a``
real and ``b`` not a negative real, ``Im = -Arg b`` is in ``(-pi, pi)``, so
it is in the strip; anything else is unknown.  An end that overflows (``+inf`` lower or ``-inf`` upper bound)
makes the result unknown, never a proof.  A class takes the meet over its
nodes (depth-limited).  If membership is not proved, the rule does not
fire.  Global rules (every
stratum) need no guard.

A rule's scope is its held strata.  Only a rule that holds on every stratum
(``global``) is free of guard (a).

**Two derivability tiers** (Lean is the arbiter of identity; a finite probe
grid cannot certify an unbounded stratum -- e.g. ``F(z) = eml(z,
eml(eml(z, u), 1))`` with ``u = eml(e, x)`` passes every probe and every
wide point, yet ``F(i) = F(1)`` fails by ``2*pi*i`` at ``x = 4e6``):

* **sound** -- an instance is applied soundly only if the rule is
  **Lean-proved** (``Rule.lean``: a kernel-checked theorem stating exactly
  its two trees, ``eml.lean_laws``) and the abstract guard proves, for every
  context stratum, that each binding lies in that theorem's guard region
  (``EGraph.proves_lean``).  A ``tier="sound"`` rule fires only this way; a
  sound selection (``select(..., tier="sound")``) uses no probe-graded rule.
* **empirical** -- a probe-graded rule (or a Lean rule outside its proved
  region) fires under guard (a) on its held strata; the e-graph is then
  ``empirical`` for good (``EGraph.empirical``, sticky like unwinding), and
  every ``SatStats`` / selection says so.

Equalities are those of the Lean statements: the sides agree wherever both
are defined (``Tree.Defined``).

**Unwinding guards** (opt-in, ``select(..., unwinding=True)``; **unsound**,
labelled ``"unsound: unwinding"``): a rule whose sides differ by a multiple
of ``2*pi*i`` everywhere (``Identity.mod2pi``) is let fire on every stratum
the verifier checked (held or failing) wherever check (b) passes.  Check (b)
sees only the context's main probes, and a passing instance unions the
ordinary e-classes, so the rule can be applied off its held strata between
probes, and the union propagates into contexts where the ``2*pi*i`` is no
longer invisible: with lawi_0 alone, ``lhs = rhs`` and
``eml(1, lhs) = eml(1, rhs)`` are both "derived" on generic, though at its
stored witness the sides differ by ``2*pi*i`` and the contexts by about
``-0.55 - 3.15i``.  It never fires on a stratum left unchecked.  Every ``SatStats`` and
``Selection.stats`` carries ``derivability`` ("sound" / "empirical" /
"unsound: unwinding");
an e-graph that has seen an unwinding rule (applied or queued) stays
unsound for every later saturation (``EGraph.unsound``).

So a derivation is a chain of rule instances, each checked at the probes; its
grade is "derivable within budget B", never a proof.  A context is the
stratum profile of the identity being derived: its e-graph evaluates only on
those strata's main probes, and identities there only need to hold there.

Pattern variables: leaves ``x``, ``y``, ``z`` (schemas) are pattern variables.  A direction
``A -> B`` is used only if ``A`` is not a bare variable and ``vars(B)``
is a subset of ``vars(A)``.
"""
from __future__ import annotations

import multiprocessing as mp
import os
import time
from dataclasses import dataclass

import numpy as np

from eml.covering import (
    SEMANTICS_FLAT,
    SEMANTICS_STAIRCASE,
    VALID_SEMANTICS,
    Lifted,
    classify_law_covering,
    covering_counterexample,
    summarize_law_log_sites,
    wide_probes,
)
from eml.lawlib import STRATA, VAR_SYMS, Points, leaf_values, step
from eml.tree import EML, LEAF_IDS, LEAF_SYMBOLS, Leaf, Node, internal_count, is_var

STAIRCASE_STRATA = ("staircase_sheet", "staircase_flat")

REL = 1e-8


@dataclass(frozen=True)
class Budget:
    iterations: int = 8
    nodes: int = 20_000
    seconds: float = 60.0   # wall-clock safety only; ``work`` is the binding limit
    slack: int = 1          # new terms may exceed the context's largest size by this
    work: int = 300_000     # rule instances examined per saturation (deterministic)

    def scaled(self, f: float) -> "Budget":
        return Budget(int(self.iterations * f), int(self.nodes * f), self.seconds * f,
                      self.slack + (1 if f > 1 else 0), int(self.work * f))

    def describe(self) -> dict:
        return {"iterations": self.iterations, "enodes": self.nodes, "work": self.work,
                "seconds_safety": self.seconds if np.isfinite(self.seconds) else None,
                "term_size_slack": self.slack}


def _vars(p: Node) -> frozenset:
    if isinstance(p, Leaf):
        return frozenset({p.id}) if is_var(p) else frozenset()
    return _vars(p.left) | _vars(p.right)


_PAT_IDS: dict = {}
_PAT_NODES: list = []


def intern(p: Node) -> int:
    """Hash-cons a pattern into an integer id (shared across all rules)."""
    if isinstance(p, Leaf):
        key = ("v", p.id) if is_var(p) else ("c", VAR_SYMS[p.id])
    else:
        key = ("e", intern(p.left), intern(p.right))
    pid = _PAT_IDS.get(key)
    if pid is None:
        pid = len(_PAT_NODES)
        _PAT_IDS[key] = pid
        _PAT_NODES.append(key)
    return pid


def _merge(b1: tuple, b2: tuple):
    if not b1:
        return b2
    if not b2:
        return b1
    d = dict(b1)
    for v, c in b2:
        if d.setdefault(v, c) != c:
            return None
    return tuple(sorted(d.items()))


@dataclass(frozen=True, eq=False)
class Rule:
    """A rewrite rule, immutable once built.

    Admission (``__post_init__``) fixes everything saturation runs: the
    executable directions ``dirs`` (a tuple), the scope, and the Lean
    binding.  A Lean theorem is never taken from the caller: if ``lean`` is
    given, the rule resolves its own binding from the read-only index
    (``eml.lean_laws.lookup`` on its own trees), checks that the theorem's
    parsed trees are exactly its own, and requires the supplied object to be
    that index entry; otherwise ``ValueError``.  ``lean_regions`` /
    ``lean_joint`` are that theorem's guards."""
    lhs: Node
    rhs: Node
    profile: tuple            # strata where the identity holds
    name: str = ""
    identity: object = None   # the eml.laws.Identity it came from
    free: bool = False        # mod2pi: scope widens to the checked strata
    unchecked: tuple | None = None  # strata the verifier left unchecked (None: unknown)
    lean: object = None       # the index's LeanLaw stating exactly lhs = rhs (or None)
    tier: str = "empirical"   # "sound": fires only as a Lean rule inside its Lean region
    semantics: str = SEMANTICS_FLAT  # "flat" (Tree.eval) or "staircase" (Tree.evalR); kept separate

    def __post_init__(self):
        put = lambda k, v: object.__setattr__(self, k, v)   # noqa: E731
        if self.semantics not in VALID_SEMANTICS:
            raise ValueError(f"unknown rule semantics {self.semantics!r}; expected one of {sorted(VALID_SEMANTICS)}")
        site_summary = summarize_law_log_sites(self.lhs, self.rhs)
        put("log_site_summary", site_summary)
        put("sheet_log_sites", int(site_summary["sheet_log_sites"]))
        put("flat_log_sites", int(site_summary["flat_log_sites"]))
        put("unmatched_flat_log_sites", site_summary["unmatched_flat_additive_sites"])
        put("guards_needed_at_flat_sites", bool(site_summary["guards_needed_at_flat_sites"]))
        law = None
        if self.lean is not None:
            if self.semantics == SEMANTICS_STAIRCASE:
                # A flat Tree.eval theorem never binds a staircase Tree.evalR rule.
                if getattr(self.lean, "kind", None) != "evalR" or not self.lean.states(self.lhs, self.rhs):
                    raise ValueError(f"{getattr(self.lean, 'theorem', self.lean)!s} is not a "
                                     f"staircase (Tree.evalR) theorem stating this rule's trees")
                law = self.lean
            else:
                from eml import lean_laws
                law = lean_laws.lookup(self.lhs, self.rhs)
                if law is None or law is not self.lean or law.kind != "eq" \
                        or not law.states(self.lhs, self.rhs):
                    raise ValueError(f"{getattr(self.lean, 'theorem', self.lean)!s} is not the "
                                     f"indexed theorem stating this rule's trees")
        put("lean", law)
        put("lean_regions", None if law is None else law.regions)
        put("lean_joint", () if law is None else law.joint)
        put("profile", tuple(self.profile))
        if self.semantics == SEMANTICS_STAIRCASE:
            valid_strata = STAIRCASE_STRATA
            put("global_", set(self.profile) == set(valid_strata))
            scope = tuple(s for s in valid_strata if s in self.profile)
            put("scope", scope)
            put("unwinding", False)
            # On the staircase, Sheet Log sites need no branch guard; guards are
            # needed only when unmatched Flat additive Log sites remain.
            put("free", self.global_ and not self.guards_needed_at_flat_sites)
        else:
            put("global_", set(self.profile) == set(STRATA))
            if self.global_:
                scope = tuple(STRATA)
            elif not self.profile:              # holds nowhere: no scope at all
                scope = ()
            elif self.free and self.unchecked is not None:
                scope = tuple(s for s in STRATA if s not in self.unchecked)
            else:
                scope = tuple(self.profile)
            put("scope", tuple(s for s in STRATA if s in scope))
            # Opt-in unwinding: the scope reaches beyond the held strata (unsound).
            put("unwinding", bool(set(self.scope) - set(self.profile)))
            # Free of the stratum guard only if its scope is every stratum.
            put("free", set(self.scope) == set(STRATA))
        dirs = []
        if not (self.tier == "sound" and law is None):   # no Lean theorem: never fires soundly
            for a, b in ((self.lhs, self.rhs), (self.rhs, self.lhs)):
                if not self.scope and law is None:
                    break                   # holds nowhere (e.g. refuted): never fires
                if is_var(a):
                    continue
                if _vars(b) <= _vars(a):
                    dirs.append((intern(a), b))
        put("dirs", tuple(dirs))


# ---------------------------------------------------------------- abstract guard

INF = float("inf")


@dataclass(frozen=True)
class Abs:
    """Sound abstraction of a value set: ``real`` with ``lo``/``hi`` (open
    ends ``lo_open``/``hi_open``), or flags ``imag`` (Re = 0), ``strip``
    (|Im| < pi), ``rhalf`` (Re > 0).  The default is "nothing known".
    ``imag`` means on the imaginary-axis line ``Re = 0, Im != 0`` (0 is on
    no line); a real value is therefore never on it."""
    real: bool = False
    lo: float = -INF
    hi: float = INF
    lo_open: bool = True
    hi_open: bool = True
    imag: bool = False
    strip: bool = False
    rhalf: bool = False
    nnr: bool = False         # not a negative real (Arg != pi)
    npr: bool = False         # not a positive real
    nim: bool = False         # not on the imaginary axis (Re != 0)

    @property
    def positive(self) -> bool:
        return self.real and (self.lo > 0 or (self.lo == 0 and self.lo_open))

    @property
    def negative(self) -> bool:
        return self.real and (self.hi < 0 or (self.hi == 0 and self.hi_open))


TOP = Abs()


def _norm(a: Abs) -> Abs:
    pos = a.real and (a.lo > 0 or (a.lo == 0 and a.lo_open))
    neg = a.real and (a.hi < 0 or (a.hi == 0 and a.hi_open))
    nnr = a.nnr or a.imag or a.rhalf or (a.real and a.lo >= 0)
    npr = a.npr or a.imag or (a.real and a.hi <= 0)
    nim = a.nim or a.rhalf or a.real
    if not a.real:
        return Abs(False, -INF, INF, True, True, a.imag, a.strip, a.rhalf, nnr, npr, nim)
    return Abs(True, a.lo, a.hi, a.lo_open, a.hi_open, a.imag, True, a.rhalf or pos,
               nnr, npr, nim)


def _real(lo, hi, lo_open=False, hi_open=False) -> Abs:
    return _norm(Abs(True, lo, hi, lo_open, hi_open))


_STRATUM_ABS = {"generic": TOP, "strip": Abs(strip=True), "right_half": _norm(Abs(rhalf=True)),
                "pos_real": _real(0.0, INF, True, True), "neg_real": _real(-INF, 0.0, True, True),
                "imag_axis": _norm(Abs(imag=True))}
PLANAR = ("generic", "strip", "right_half")


def _lower(a: Abs, b: Abs, pick_max: bool):
    if a.lo == b.lo:
        return a.lo, (a.lo_open or b.lo_open) if pick_max else (a.lo_open and b.lo_open)
    q = (a if a.lo > b.lo else b) if pick_max else (a if a.lo < b.lo else b)
    return q.lo, q.lo_open


def _upper(a: Abs, b: Abs, pick_min: bool):
    if a.hi == b.hi:
        return a.hi, (a.hi_open or b.hi_open) if pick_min else (a.hi_open and b.hi_open)
    q = (a if a.hi < b.hi else b) if pick_min else (a if a.hi > b.hi else b)
    return q.hi, q.hi_open


def join(a: Abs, b: Abs) -> Abs:
    """Holds for every value of ``a`` and of ``b`` (the hull)."""
    flags = (a.imag and b.imag, a.strip and b.strip, a.rhalf and b.rhalf, a.nnr and b.nnr,
             a.npr and b.npr, a.nim and b.nim)
    if not (a.real and b.real):
        return Abs(False, -INF, INF, True, True, *flags)
    (lo, lo_open), (hi, hi_open) = _lower(a, b, False), _upper(a, b, False)
    return _norm(Abs(True, lo, hi, lo_open, hi_open, *flags))


def meet(a: Abs, b: Abs) -> Abs:
    """Both hold of the same values."""
    flags = (a.imag or b.imag, a.strip or b.strip, a.rhalf or b.rhalf, a.nnr or b.nnr,
             a.npr or b.npr, a.nim or b.nim)
    if a.real and b.real:
        (lo, lo_open), (hi, hi_open) = _lower(a, b, True), _upper(a, b, True)
        return _norm(Abs(True, lo, hi, lo_open, hi_open, *flags))
    q = a if a.real else b if b.real else None
    if q is None:
        return Abs(False, -INF, INF, True, True, *flags)
    return _norm(Abs(True, q.lo, q.hi, q.lo_open, q.hi_open, *flags))


_OFF_LINE = {"pos_real": Abs(npr=True), "neg_real": Abs(nnr=True), "imag_axis": Abs(nim=True)}


def abstract_leaf(sym: str, strata, context=None) -> Abs:
    """``1``, ``i`` exactly; a variable by the join over ``strata``.  In a
    ``context``, a planar-stratum input avoids every line stratum the context
    does not claim (``lawlib.in_domain``: a planar claim excludes the
    unclaimed lines, which the verifier judges as strata of their own)."""
    if sym == "1":
        return _real(1.0, 1.0)
    if sym == "i":
        return _norm(Abs(imag=True, strip=True))
    out = None
    for s in strata:
        a = _STRATUM_ABS[s]
        if context is not None and s in PLANAR:
            for line, flag in _OFF_LINE.items():
                if line not in context:
                    a = _norm(meet(a, flag))
        out = a if out is None else join(out, a)
    return out or TOP


def _out(v: float, up: bool) -> float:
    if not np.isfinite(v):
        return v
    d = 1e-9 * (1 + abs(v))
    return v + d if up else v - d


def abstract_eml(a: Abs, b: Abs) -> Abs:
    """``exp(a) - Log(b)``: real when ``a`` is real and ``b`` positive real;
    ``exp(a)`` (not a negative real) when ``b = 1`` and ``a`` is in the strip;
    in the strip when ``a`` is real and ``b`` not a negative real."""
    if not (a.real and b.positive):
        if b.real and b.lo == b.hi == 1.0 and a.strip:
            return _norm(Abs(nnr=True))
        if a.real and b.nnr:
            return Abs(strip=True)
        return TOP
    with np.errstate(all="ignore"):
        ea_lo, ea_hi = np.exp(a.lo), np.exp(a.hi)
        lb_lo = -INF if b.lo <= 0 else np.log(b.lo)
        lb_hi = np.log(b.hi)
        lo, hi = float(ea_lo - lb_hi), float(ea_hi - lb_lo)
    if np.isnan(lo) or np.isnan(hi) or lo == INF or hi == -INF:
        return TOP                     # overflow: not a finite bound, never a proof
    # exp / log at 0, 1, +-inf are exact: keep the end (open unless attained);
    # otherwise round it outward and close it.
    if a.lo in (-INF, 0.0) and b.hi in (1.0, INF):
        lo_open = a.lo_open or b.hi_open or a.lo == -INF or b.hi == INF
    else:
        lo, lo_open = _out(lo, False), False
    if a.hi in (0.0, INF) and b.lo in (0.0, 1.0):
        hi_open = a.hi_open or b.lo_open or a.hi == INF or b.lo == 0.0
    else:
        hi, hi_open = _out(hi, True), False
    return _real(lo, hi, lo_open, hi_open)


def _avoids(a: Abs, s: str) -> bool:
    return {"pos_real": a.npr, "neg_real": a.nnr, "imag_axis": a.nim,
            "right_half": a.npr and (a.imag or (a.real and a.hi <= 0)),
            "strip": False}[s]


def _in_generic_region(a: Abs, scope) -> bool:
    """In the plane minus every stratum missing from ``scope``."""
    return all(_avoids(a, s) for s in STRATA if s not in scope)


def _member(a: Abs, s: str, scope=()) -> bool:
    """In stratum ``s`` of a rule with ``scope``: a line is itself; a planar
    stratum excludes every line stratum missing from ``scope``."""
    if s in ("pos_real", "neg_real", "imag_axis"):
        return {"pos_real": a.positive, "neg_real": a.negative, "imag_axis": a.imag}[s]
    inside = {"strip": a.strip, "right_half": a.rhalf}[s]
    return inside and all(_avoids(a, ln) for ln in _OFF_LINE if ln not in scope)


def proves_joint(abss, scope) -> bool:
    """Is the whole tuple ``abss`` provably in **one** stratum of ``scope``
    (``generic``: the plane minus the scope's missing strata, per
    ``lawlib.in_domain``)?"""
    scope = set(scope)
    if scope >= set(STRATA):
        return True
    if "generic" in scope:
        # the claim is the plane minus the missing strata (lawlib.in_domain),
        # not a union with the held lines: a held line inside a missing
        # planar stratum is not in it
        return all(_in_generic_region(a, scope) for a in abss)
    return any(all(_member(a, s, scope) for a in abss) for s in STRATA if s in scope)


_LEAN_COND = {
    "real": lambda a: a.real,
    "rhalf": lambda a: a.rhalf,
    "lhalf": lambda a: a.negative,
    "strip": lambda a: a.strip,
    "offpos": lambda a: a.imag or a.negative,
    "offneg": lambda a: a.imag or a.positive or a.rhalf,
    "reNZ": lambda a: a.positive or a.negative or a.rhalf,
    "imNZ": lambda a: a.imag,
    "re0": lambda a: a.imag,
}


def proves_lean_region(a: "Abs", conds) -> bool:
    """Is every value of ``a`` provably in the Lean guard region ``conds``
    (``eml.lean_laws``; strict: a guard that excludes 0 needs a nonzero proof)?"""
    return all(_LEAN_COND[c](a) for c in conds)


def proves_in(a: Abs, scope) -> bool:
    """``proves_joint`` for one value."""
    return proves_joint([a], scope)


ABS_DEPTH = 6


class EGraph:
    def __init__(self, x: np.ndarray, y: np.ndarray, z: np.ndarray | None = None,
                 context=(), semantics: str = SEMANTICS_FLAT):
        if semantics not in VALID_SEMANTICS:
            raise ValueError(f"unknown e-graph semantics {semantics!r}")
        self.semantics = semantics
        self.x, self.y, self.z = x, y, z
        self.context = tuple(context)          # strata of the inputs (abstract guard)
        self._abs: dict = {}
        self.unsound = False                   # an unwinding rule was applied or queued
        self.empirical = False                 # a probe-graded rule instance was applied
        self.parent: list[int] = []
        self.memo: dict = {}                  # canonical node -> class
        self.nodes: dict[int, list] = {}      # root -> nodes
        self.val: dict[int, tuple] = {}       # root -> (v, k, bad, amb)
        self.cost: dict[int, int] = {}        # root -> smallest internals in class
        self.cap = 10 ** 9                    # rewrites may not create larger terms
        self.node_base = 0                    # node budget counts growth beyond this
        self.work_base = 0                    # extra work allowance (shared e-graphs)
        self.touched: set = set()             # classes created or merged this pass
        self.clean: list = []                 # rules the graph is saturated under
        self.retry: dict = {}                 # size-blocked instances, re-checked
        self.unsound_merges = 0

    # -- union-find
    def find(self, a: int) -> int:
        while self.parent[a] != a:
            self.parent[a] = self.parent[self.parent[a]]
            a = self.parent[a]
        return a

    def size(self) -> int:
        return sum(len(n) for n in self.nodes.values())

    def _canon(self, node):
        return node if isinstance(node, str) else (self.find(node[0]), self.find(node[1]))

    def _value(self, node):
        if self.semantics == SEMANTICS_STAIRCASE:
            return self._value_staircase(node)
        if isinstance(node, str):
            return leaf_values(node, self.x, self.y, self.z)
        return step(*self.val[self.find(node[0])], *self.val[self.find(node[1])])

    def _value_staircase(self, node):
        """Two-sorted covering evaluation (``Tree.evalR``) returning
        ``(proj_val, is_sheet, bad, raw_val)`` where ``bad`` flags overflow/log(0)."""
        if isinstance(node, str):
            x_v, x_sh = self.x
            shape = x_v.shape
            if node == "1":
                raw = np.zeros(shape, dtype=np.complex128)
                sh = np.ones(shape, dtype=bool)
                return np.ones(shape, dtype=np.complex128), sh, np.zeros(shape, dtype=bool), raw
            if node == "i":
                raw = np.full(shape, 1j * (np.pi / 2.0), dtype=np.complex128)
                sh = np.ones(shape, dtype=bool)
                return np.full(shape, 1j, dtype=np.complex128), sh, np.zeros(shape, dtype=bool), raw
            pair = {"x": self.x, "y": self.y, "z": self.z}[node]
            if pair is None:
                raise KeyError(f"missing staircase variable {node!r}")
            raw, sh = pair
            with np.errstate(all="ignore"):
                proj = np.where(sh, np.exp(raw), raw)
            bad = ~(np.isfinite(proj.real) & np.isfinite(proj.imag)) | (np.abs(proj) > 1e10)
            return proj, sh, bad, raw
        la = self.val[self.find(node[0])]
        lb = self.val[self.find(node[1])]
        return _staircase_step(la, lb)

    def add_node(self, node) -> int:
        node = self._canon(node)
        if node in self.memo:
            return self.find(self.memo[node])
        c = len(self.parent)
        self.parent.append(c)
        self.memo[node] = c
        self.nodes[c] = [node]
        self.val[c] = self._value(node)
        self.cost[c] = 0 if isinstance(node, str) else \
            1 + self.cost[self.find(node[0])] + self.cost[self.find(node[1])]
        self.touched.add(c)
        return c

    def add_tree(self, t: Node, subst: dict | None = None) -> int:
        if isinstance(t, Leaf):
            if is_var(t) and subst is not None:
                return self.find(subst[t.id])
            return self.add_node(VAR_SYMS[t.id])
        return self.add_node((self.add_tree(t.left, subst), self.add_tree(t.right, subst)))

    def union(self, a: int, b: int) -> bool:
        a, b = self.find(a), self.find(b)
        if a == b:
            return False
        if b < a:
            a, b = b, a
        if not _close(self.val[a], self.val[b], semantics=self.semantics):
            self.unsound_merges += 1
        self.parent[b] = a
        self.nodes[a].extend(self.nodes.pop(b))
        va, vb = self.val[a], self.val.pop(b)
        fill = ~_good(va, semantics=self.semantics) & _good(vb, semantics=self.semantics)
        if fill.any():
            self.val[a] = tuple(np.where(fill, p, q) for q, p in zip(va, vb))
        self.cost[a] = min(self.cost[a], self.cost.pop(b))
        self.touched.add(a)
        return True

    def ancestors(self, classes, depth: int) -> set:
        """``classes`` and every class within ``depth`` parent steps above them."""
        find = self.find
        par: dict = {}
        for c, ns in self.nodes.items():
            for n in ns:
                if not isinstance(n, str):
                    par.setdefault(find(n[0]), set()).add(c)
                    par.setdefault(find(n[1]), set()).add(c)
        out = {find(c) for c in classes}
        frontier = set(out)
        for _ in range(depth):
            nxt = set()
            for c in frontier:
                nxt |= par.get(c, set())
            nxt -= out
            if not nxt:
                break
            out |= nxt
            frontier = nxt
        return out

    def rebuild(self) -> None:
        while True:
            memo, merges = {}, []
            for c in sorted(self.nodes):
                if self.find(c) != c:
                    continue
                seen = set()
                for n in self.nodes[c]:
                    n = self._canon(n)
                    if n in seen:
                        continue
                    seen.add(n)
                    if n in memo and self.find(memo[n]) != c:
                        merges.append((memo[n], c))
                    memo[n] = c
            for a, b in merges:
                self.union(a, b)
            if not merges:
                break
        self.memo = {}
        for c in sorted(self.nodes):
            uniq = []
            for n in self.nodes[c]:
                n = self._canon(n)
                if n not in self.memo:
                    self.memo[n] = c
                    uniq.append(n)
            self.nodes[c] = uniq

    # -- matching
    def matcher(self, pids=()):
        """Memoised e-matching for one read phase: ``M(pid, c)`` is every
        binding (sorted ``(var, class)`` pairs) under which interned pattern
        ``pid`` matches class ``c``.  Rules share subpatterns (``L(?0)``,
        ``e``, ...), so each (subpattern, class) pair is matched once.

        Returns ``(M, S)``.  ``S[pid]`` is the set of classes the pattern can
        match (ignoring repeated-variable consistency), computed bottom-up for
        ``pids`` and their subpatterns; ``None`` means every class.  ``M``
        uses it to skip children that cannot match.
        """
        memo: dict = {}
        consts = {k: self.find(c) for k, c in self.memo.items() if isinstance(k, str)}
        nodes, find = self.nodes, self.find
        S = self._match_sets(pids, consts)

        def M(pid: int, c: int):
            key = (pid, c)
            r = memo.get(key)
            if r is not None:
                return r
            kind = _PAT_NODES[pid]
            if kind[0] == "c":
                r = ((),) if c == consts.get(kind[1]) else ()
            elif kind[0] == "v":
                r = (((kind[1], c),),)
            else:
                out = set()
                sl, sr = S.get(kind[1]), S.get(kind[2])
                for n in nodes[c]:
                    if isinstance(n, str):
                        continue
                    l, rr = find(n[0]), find(n[1])
                    if (sl is not None and l not in sl) or (sr is not None and rr not in sr):
                        continue
                    A = M(kind[1], l)
                    if not A:
                        continue
                    for b2 in M(kind[2], rr):
                        for b1 in A:
                            m = _merge(b1, b2)
                            if m is not None:
                                out.add(m)
                r = tuple(sorted(out))
            memo[key] = r
            return r
        return M, S

    def _match_sets(self, pids, consts) -> dict:
        """Bottom-up: classes each pattern (and subpattern) can match."""
        need: set = set()
        stack = list(pids)
        while stack:
            q = stack.pop()
            if q in need:
                continue
            need.add(q)
            kind = _PAT_NODES[q]
            if kind[0] == "e":
                stack += [kind[1], kind[2]]
        find = self.find
        left_par: dict = {}
        right_par: dict = {}
        for c, ns in self.nodes.items():
            for n in ns:
                if isinstance(n, str):
                    continue
                l, r = find(n[0]), find(n[1])
                left_par.setdefault(l, []).append((r, c))
                right_par.setdefault(r, []).append((l, c))
        S: dict = {}
        for q in sorted(need):           # interned children precede parents
            kind = _PAT_NODES[q]
            if kind[0] == "c":
                c = consts.get(kind[1])
                S[q] = set() if c is None else {c}
            elif kind[0] == "v":
                S[q] = None
            else:
                sl, sr = S[kind[1]], S[kind[2]]
                out = set()
                if sl is None and sr is None:
                    for c, ns in self.nodes.items():
                        if any(not isinstance(n, str) for n in ns):
                            out.add(c)
                elif sl is None or (sr is not None and len(sr) < len(sl)):
                    for r in sr:
                        for l, c in right_par.get(r, ()):
                            if sl is None or l in sl:
                                out.add(c)
                else:
                    for l in sl:
                        for r, c in left_par.get(l, ()):
                            if sr is None or r in sr:
                                out.add(c)
                S[q] = out
        return S

    def lookup(self, p: Node, subst: dict):
        """Class of the instance ``p[subst]`` if it is already present, else None."""
        if isinstance(p, Leaf):
            if not is_var(p):
                c = self.memo.get(VAR_SYMS[p.id])
                return None if c is None else self.find(c)
            return self.find(subst[p.id])
        a = self.lookup(p.left, subst)
        b = a is not None and self.lookup(p.right, subst)
        if a is None or b is None or b is False:
            return None
        c = self.memo.get((a, b))
        return None if c is None else self.find(c)

    def pattern_cost(self, p: Node, subst: dict) -> int:
        if isinstance(p, Leaf):
            return self.cost[self.find(subst[p.id])] if is_var(p) else 0
        return 1 + self.pattern_cost(p.left, subst) + self.pattern_cost(p.right, subst)

    def pattern_value(self, p: Node, subst: dict):
        c = self.lookup(p, subst)
        if c is not None:
            return self.val[c]
        if self.semantics == SEMANTICS_STAIRCASE:
            if isinstance(p, Leaf):
                return self._value_staircase(VAR_SYMS[p.id])
            return _staircase_step(self.pattern_value(p.left, subst),
                                   self.pattern_value(p.right, subst))
        if isinstance(p, Leaf):
            return leaf_values(VAR_SYMS[p.id], self.x, self.y, self.z)
        return step(*self.pattern_value(p.left, subst), *self.pattern_value(p.right, subst))

    def equiv(self, a: int, b: int) -> bool:
        return self.find(a) == self.find(b)

    def abstract(self, c: int, stratum: str, depth: int = ABS_DEPTH) -> Abs:
        """Sound abstraction of class ``c`` for inputs in ``stratum``: the meet
        over its nodes, ``depth`` levels down (any iterate is sound; merges
        only join classes already derived equal).

        The meet assumes **every union in this e-graph is valid** on the
        context strata: one unsound union (an opt-in unwinding rule, see
        ``EGraph.unsound``) lets a node's interval stand for a different
        value, so guard proofs in an unsound e-graph are not sound either."""
        c = self.find(c)
        key = (c, stratum, depth)
        r = self._abs.get(key)
        if r is not None:
            return r
        out = TOP
        for n in self.nodes[c]:
            if isinstance(n, str):
                out = meet(out, abstract_leaf(n, (stratum,), self.context))
            elif depth > 0:
                out = meet(out, abstract_eml(self.abstract(n[0], stratum, depth - 1),
                                             self.abstract(n[1], stratum, depth - 1)))
        self._abs[key] = out
        return out

    def mode(self) -> str:
        return ("unsound: unwinding" if self.unsound else
                "empirical" if self.empirical else "sound")

    def proves_lean(self, subst: dict, regions: dict, joint=()) -> bool:
        """For inputs of every context stratum, does each binding lie in its
        variable's Lean guard region (``regions``: var index -> conditions),
        and does every ``joint`` group of variables share one real sign?"""
        if not self.context:
            return False
        if any(v + 1 not in subst for v in regions) or \
                any(v + 1 not in subst for g in joint for v in g):
            return False                # a guard with no binding to check it against
        for s in self.context:
            for v, c in subst.items():
                conds = regions.get(v - 1)
                if conds and not proves_lean_region(self.abstract(c, s), conds):
                    return False
            for g in joint:
                abss = [self.abstract(subst[v + 1], s) for v in g if v + 1 in subst]
                if len(abss) != len(g) or not (all(a.positive for a in abss)
                                               or all(a.negative for a in abss)):
                    return False
        return True

    def proves_staircase_flat_sites(self, rule: Rule, subst: dict) -> bool:
        """Staircase guard check: Sheet Log sites need no guard; only unmatched
        Flat additive Log sites require verification.

        If ``rule.unmatched_flat_log_sites`` is empty, no Flat-site guard is
        needed (returns True on any non-empty staircase context inside
        ``rule.scope``).  Otherwise, each unmatched Flat site must avoid both
        ``log(0)`` and accidental ``Sheet(0)`` promotion (or carry a matching
        Lean ``evalR`` guard satisfied on the context).
        """
        if self.semantics != SEMANTICS_STAIRCASE or not self.context:
            return False
        if not set(self.context) <= set(rule.scope):
            return False
        if not rule.guards_needed_at_flat_sites:
            return True
        # Unmatched Flat additive sites remain: only allow if every unmatched
        # Flat site is provably non-zero and non-accidental-sheet-zero (never
        # passes for E-007 additive-cut rules whose scope is empty).
        for site in rule.unmatched_flat_log_sites:
            # If the site is not an accidental-zero site (e.g., genuine additive
            # cut), no probe-free staircase guard can discharge it.
            if not site.may_hit_sheet_zero:
                return False
            # Evaluate the inner sheet-argument subtree v of E(u, E(v, 1)):
            br = site.node.right
            if isinstance(br, EML) and isinstance(br.right, Leaf) and br.right.id == 0:
                v_proj, _, v_bad, _ = self.pattern_value(br.left, subst)
                ev = ~v_bad
                if not ev.any() or bool(np.any(np.abs(v_proj[ev]) <= 1e-12)):
                    return False
            else:
                return False
        return True

    def proves(self, cs, scope) -> bool:
        """For inputs of every context stratum, is the tuple of classes ``cs``
        (or one class) in one stratum of ``scope``?"""
        cs = [cs] if isinstance(cs, int) else list(cs)
        return bool(self.context) and all(
            proves_joint([self.abstract(c, s) for c in cs], scope) for s in self.context)


MIN_EVAL = 3


def _staircase_step(la, lb):
    """Vectorized two-sorted ``emlR`` step matching ``eml.covering.eval_covering_vec``."""
    lp, _lsh, lbad, _lraw = la
    rp, rsh, rbad, rraw = lb
    with np.errstate(all="ignore"):
        is_one = rsh & (rraw == 0)
        flat_zero = (~rsh) & (np.abs(rp) <= 1e-12)
        r_log = np.where(rsh, rraw, np.where(flat_zero, np.nan, np.log(rp)))
        out_sh = is_one
        out_raw = np.where(is_one, lp, np.exp(lp) - r_log)
        out_proj = np.where(out_sh, np.exp(out_raw), out_raw)
    bad = (
        lbad | rbad | flat_zero
        | ~(np.isfinite(out_proj.real) & np.isfinite(out_proj.imag))
        | (np.abs(out_proj) > 1e10)
    )
    return out_proj, out_sh, bad, out_raw


def _good(u, semantics: str = SEMANTICS_FLAT) -> np.ndarray:
    if semantics == SEMANTICS_STAIRCASE:
        return ~u[2]
    return ~(u[2] | u[3])


def _close(u, w, semantics: str = SEMANTICS_FLAT) -> bool:
    """Agreement at every probe where both are evaluable, with at least
    ``MIN_EVAL`` and half of the probes evaluable (the identity filters
    also judge a stratum on its evaluable probes; deep exp towers overflow
    at some)."""
    if semantics == SEMANTICS_STAIRCASE:
        a, _, ba, _ = u
        b, _, bb, _ = w
        ev = ~(ba | bb)
    else:
        (a, _, ba, aa), (b, _, bb, ab) = u, w
        ev = ~(ba | aa | bb | ab)
    if ev.sum() < max(MIN_EVAL, (len(ev) + 1) // 2):
        return False
    return bool(np.all(np.abs(a[ev] - b[ev]) <= REL * (1 + np.abs(b[ev]))))


@dataclass
class SatStats:
    iterations: int = 0
    saturated: bool = False
    stop: str = ""
    blocked_guard: int = 0
    blocked_numeric: int = 0
    blocked_size: int = 0
    applied: int = 0
    work: int = 0
    derivability: str = "sound"      # the e-graph's mode: sound / empirical / unsound: unwinding
    applied_lean: int = 0            # instances applied as Lean rules in their Lean region
    semantics: str = SEMANTICS_FLAT  # "flat" (Tree.eval) or "staircase" (Tree.evalR)
    sheet_sites_unguarded: int = 0   # Sheet Log sites discharged without branch guards
    flat_sites_guarded: int = 0      # Flat Log sites checked by guards


def _depth(pid: int) -> int:
    kind = _PAT_NODES[pid]
    return 0 if kind[0] != "e" else 1 + max(_depth(kind[1]), _depth(kind[2]))


def saturate(eg: EGraph, rules: list[Rule], budget: Budget) -> SatStats:
    """Apply ``rules`` until nothing changes or the budget runs out;
    ``derivability`` is the e-graph's mode afterwards (sticky)."""
    st = _saturate(eg, rules, budget)
    st.derivability = eg.mode()
    return st


def _saturate(eg: EGraph, rules: list[Rule], budget: Budget) -> SatStats:
    """Apply ``rules`` until nothing changes or the budget runs out.

    Incremental: if the graph is already saturated under a prefix of
    ``rules``, the first pass matches only the new rules; later passes match
    only at classes within pattern depth of something that changed in the
    previous pass.  Instances blocked by the term-size cap are kept and
    re-checked every pass (they may since have appeared and can be merged).
    """
    st = SatStats(semantics=eg.semantics)
    for r in rules:
        if r.semantics != eg.semantics:
            raise ValueError(
                f"cannot apply {r.semantics!r} rule {r.name!r} in a {eg.semantics!r} e-graph "
                f"(flat Tree.eval and staircase Tree.evalR rules must stay separate)"
            )
    if any(r.unwinding for r in rules) or any(m[0].unwinding for m in eg.retry.values()):
        eg.unsound = True
    t0 = time.monotonic()
    k = len(eg.clean)
    if k > len(rules) or any(p is not q for p, q in zip(eg.clean, rules)):
        k = 0
    eg.clean = []
    pids = [pid for r in rules for pid, _ in r.dirs]
    depth = max((_depth(pid) for pid in pids), default=0)
    done: set = set()        # (rule, dir, class, binding) instances already merged
    dirty = None             # classes to match at (None: all)
    find = eg.find
    for it in range(budget.iterations):
        eg._abs = {}
        st.iterations = it + 1
        matches = []
        roots = sorted(eg.nodes)
        M, S = eg.matcher([pid for r in rules[k:] for pid, _ in r.dirs] if it == 0 else pids)
        for ri, r in enumerate(rules):
            if it == 0 and ri < k:
                continue
            scope = None if it == 0 else dirty
            for di, (pid, b) in enumerate(r.dirs):
                sp = S[pid]
                if sp is None:
                    cs = roots if scope is None else sorted(scope)
                else:
                    cs = sorted(sp if scope is None else sp & scope)
                for c in cs:
                    for bind in M(pid, c):
                        matches.append((r, b, c, bind, (ri, di)))
            if time.monotonic() - t0 > budget.seconds:
                st.stop = "seconds"
                return st
        # Size-blocked instances can only appear after the graph changes; on
        # an incremental first pass it has not changed since they were checked.
        if it > 0 or k == 0:
            retry, eg.retry = eg.retry, {}
            matches += retry.values()
        st.work += len(matches)
        if st.work > budget.work + eg.work_base:
            eg.retry.update(retry if (it > 0 or k == 0) else {})
            st.stop = "work"
            return st
        changed = False
        eg.touched = set()
        done = {(k_[0], k_[1], find(k_[2]), tuple((v, find(x)) for v, x in k_[3])) for k_ in done}
        for r, b, c, bind, rd in matches:
            target = find(c)
            key = (rd[0], rd[1], target, tuple((v, find(x)) for v, x in bind))
            if key in done:
                continue
            s = dict(bind)
            found = eg.lookup(b, s)
            if found == target:
                done.add(key)
                continue
            if found is None and eg.pattern_cost(b, s) > eg.cap:
                st.blocked_size += 1
                eg.retry[key] = (r, b, c, bind, rd)
                continue
            if eg.semantics == SEMANTICS_STAIRCASE:
                lean_ok = (
                    r.lean is not None
                    and getattr(r.lean, "kind", None) == "evalR"
                    and (not r.guards_needed_at_flat_sites or eg.proves_staircase_flat_sites(r, s))
                )
                if not lean_ok:
                    if r.tier == "sound":
                        st.blocked_guard += 1
                        continue
                    if not r.free and not eg.proves_staircase_flat_sites(r, s):
                        st.blocked_guard += 1
                        continue
                if not _close(eg.val[target], eg.pattern_value(b, s), semantics=eg.semantics):
                    st.blocked_numeric += 1
                    continue
                st.sheet_sites_unguarded += r.sheet_log_sites
                if r.guards_needed_at_flat_sites:
                    st.flat_sites_guarded += len(r.unmatched_flat_log_sites)
            else:
                lean_ok = r.lean_regions is not None and eg.proves_lean(s, r.lean_regions,
                                                                        r.lean_joint)
                if not lean_ok and (r.tier == "sound" or (
                        not r.free and not eg.proves(list(s.values()), r.scope))):
                    st.blocked_guard += 1
                    continue
                if not _close(eg.val[target], eg.pattern_value(b, s), semantics=eg.semantics):
                    st.blocked_numeric += 1
                    continue
            d = eg.add_tree(b, s)
            if eg.union(target, d):
                changed = True
                st.applied += 1
                if lean_ok:
                    st.applied_lean += 1
                else:
                    eg.empirical = True     # a probe-graded instance: sticky
            done.add(key)
            if eg.size() > budget.nodes + eg.node_base:
                break
        eg.rebuild()
        if not changed:
            st.saturated, st.stop = True, "saturated"
            eg.clean = list(rules)
            return st
        if eg.size() > budget.nodes + eg.node_base:
            st.stop = "enodes"
            return st
        if time.monotonic() - t0 > budget.seconds:
            st.stop = "seconds"
            return st
        dirty = eg.ancestors(eg.touched, depth)
    st.stop = "iterations"
    return st


def context_points(points: Points, profile) -> tuple:
    cols = points.cols(list(profile))
    return points.x[cols], points.y[cols], None if points.z is None else points.z[cols]


def derivable(lhs: Node, rhs: Node, profile, rules: list[Rule], budget: Budget,
              points: Points | None = None) -> tuple[bool, SatStats]:
    """Can ``lhs = rhs`` be derived on ``profile`` from ``rules`` within budget?"""
    pts = points or Points.default()
    eg = EGraph(*context_points(pts, profile), context=profile)
    eg.cap = max(internal_count(lhs), internal_count(rhs)) + budget.slack
    a, b = eg.add_tree(lhs), eg.add_tree(rhs)
    st = saturate(eg, rules, budget)
    return eg.equiv(a, b), st


def staircase_probe_arrays(
    profile: tuple[str, ...] = STAIRCASE_STRATA,
    n_wide: int = 24,
    seed: int = 20261224,
) -> tuple[tuple[np.ndarray, np.ndarray], tuple[np.ndarray, np.ndarray], tuple[np.ndarray, np.ndarray]]:
    """Vectorized covering probe arrays for a staircase ``EGraph`` context."""
    from eml.covering import _MULTI_SHEET_PROBES
    pool = list(_MULTI_SHEET_PROBES) + wide_probes(n_wide, seed=seed)
    want_sheet = "staircase_sheet" in profile
    want_flat = "staircase_flat" in profile
    selected = [
        env for env in pool
        if (want_sheet and all(v.is_sheet for v in env.values()))
        or (want_flat and not all(v.is_sheet for v in env.values()))
    ]
    if not selected:
        selected = pool[:10]

    def pack(sym: str) -> tuple[np.ndarray, np.ndarray]:
        vals = np.array([env[sym].val for env in selected], dtype=np.complex128)
        sh = np.array([env[sym].is_sheet for env in selected], dtype=bool)
        return vals, sh

    return pack("x"), pack("y"), pack("z")


def derivable_staircase(
    lhs: Node,
    rhs: Node,
    rules: list[Rule],
    budget: Budget,
    profile: tuple[str, ...] = STAIRCASE_STRATA,
    n_wide: int = 24,
) -> tuple[bool, SatStats]:
    """Can ``lhs = rhs`` be derived on the staircase (``Tree.evalR``) from
    ``semantics="staircase"`` rules?  Kept strictly separate from flat ``derivable``."""
    x_p, y_p, z_p = staircase_probe_arrays(profile, n_wide=n_wide)
    eg = EGraph(x_p, y_p, z_p, context=profile, semantics=SEMANTICS_STAIRCASE)
    eg.cap = max(internal_count(lhs), internal_count(rhs)) + budget.slack
    a, b = eg.add_tree(lhs), eg.add_tree(rhs)
    st = saturate(eg, rules, budget)
    return eg.equiv(a, b), st


def staircase_rule_from_trees(
    lhs: Node,
    rhs: Node,
    *,
    name: str = "",
    flat_label: str | None = None,
    wide: int = 600,
    lean: object = None,
    tier: str = "empirical",
) -> tuple[Rule, dict[str, object]]:
    """Build a ``semantics="staircase"`` ``Rule`` via ``eml.covering``.

    Keeps the flat label (``flat_label``) strictly separate from the staircase
    label (``info["staircase_label"]``).  Any law with a confirmed covering
    counterexample (including the 7 E-007 laws) receives ``profile=()`` so it
    stays rejected and never fires.
    """
    info = classify_law_covering(lhs, rhs, flat_label=flat_label)
    cls = str(info["covering_class"])
    cx = None
    if cls in ("flat_global", "staircase_lifted_global", "staircase_sheet_global"):
        extra = wide_probes(wide)
        tests = [e for e in extra if e["x"].is_sheet] if cls == "staircase_sheet_global" else extra
        cx = covering_counterexample(lhs, rhs, tests)
        if cx is not None:
            cls = "wide_probe_counterexample"
    if cls in ("flat_global", "staircase_lifted_global"):
        profile: tuple[str, ...] = STAIRCASE_STRATA
        staircase_label = "staircase_lifted_global" if cls == "staircase_lifted_global" else "staircase_from_flat_global"
    elif cls == "staircase_sheet_global":
        profile = ("staircase_sheet",)
        staircase_label = "staircase_sheet_global"
    else:
        profile = ()
        staircase_label = f"staircase_rejected:{cls}"
    rule = Rule(
        lhs,
        rhs,
        profile,
        name=name,
        lean=lean,
        tier=tier,
        semantics=SEMANTICS_STAIRCASE,
    )
    meta = {
        "flat_label": flat_label,
        "staircase_label": staircase_label,
        "covering_class": cls,
        "counterexample": cx,
        "sheet_log_sites": rule.sheet_log_sites,
        "flat_log_sites": rule.flat_log_sites,
        "guards_needed_at_flat_sites": rule.guards_needed_at_flat_sites,
    }
    return rule, meta


_JOB = None


def _derive_one(k: int):
    jobs, rules, budget, pts = _JOB
    lhs, rhs, profile, skip, below = jobs[k]
    rs = [q for j, q in enumerate(rules)
          if j != skip and (below is None or internal_count(q.lhs) < below)]
    ok, st = derivable(lhs, rhs, profile, rs, budget, pts)
    return ok, st


def derivable_all(jobs: list, rules: list, budget: Budget, pts: Points,
                  workers: int | None = None) -> list:
    """``derivable`` for many jobs in parallel; returns ``[(ok, SatStats)]``.

    A job is ``(lhs, rhs, profile, skip, below)``: use every rule except
    index ``skip`` (``-1`` for none) whose lhs has fewer than ``below``
    internals (``None`` for no limit).  Each job gets its own e-graph and the
    full budget, so answers do not depend on the worker count (except
    through the wall-clock limit).
    """
    global _JOB
    workers = min(workers or os.cpu_count() or 1, max(1, len(jobs) // 16))
    _JOB = (jobs, rules, budget, pts)
    try:
        if workers <= 1:
            return [_derive_one(k) for k in range(len(jobs))]
        with mp.get_context("fork").Pool(workers) as pool:
            return pool.map(_derive_one, range(len(jobs)),
                            chunksize=max(1, len(jobs) // (workers * 8)))
    finally:
        _JOB = None


@dataclass
class Selection:
    rules: list                  # Rule, in selection order (each with .identity)
    derived: list                # Identity
    removed_in_minimisation: list
    stats: dict


def _chunk_job(k: int) -> list:
    chunks, rules, budget, pts, ctx, n = _JOB
    group = chunks[k]
    eg = EGraph(*context_points(pts, ctx), context=ctx)
    eg.cap = n + budget.slack
    sides = [(eg.add_tree(i.lhs), eg.add_tree(i.rhs)) for i in group]
    eg.node_base = eg.size()
    eg.work_base = budget.work * (len(group) - 1)
    saturate(eg, rules, budget)
    return [eg.equiv(a, b) for a, b in sides]


def prefilter(group: list, ctx, n: int, rules: list, budget: Budget, pts: Points,
              chunk: int, workers: int | None = None) -> list:
    """Saturate chunks of ``chunk`` candidates (one shared e-graph each) with
    ``rules``, in parallel; returns derived flags in ``group`` order."""
    global _JOB
    chunks = [group[i:i + chunk] for i in range(0, len(group), chunk)]
    workers = min(workers or os.cpu_count() or 1, len(chunks))
    _JOB = (chunks, rules, budget, pts, ctx, n)
    try:
        if workers <= 1:
            parts = [_chunk_job(k) for k in range(len(chunks))]
        else:
            with mp.get_context("fork").Pool(workers) as pool:
                parts = pool.map(_chunk_job, range(len(chunks)), chunksize=1)
    finally:
        _JOB = None
    return [f for part in parts for f in part]


def _unchecked_of(rec: dict) -> tuple | None:
    """The record's unchecked strata, or ``None`` (unknown) unless it is a
    well-formed ``{stratum: non-empty cause}`` mapping."""
    u = rec.get("unchecked")
    if isinstance(u, dict) and all(k in STRATA and isinstance(v, str) and v for k, v in u.items()):
        return tuple(u)
    return None


def rule_from_record(rec: dict, name: str | None = None, unwinding: bool = False,
                     tier: str = "empirical") -> Rule:
    """A ``Rule`` from a rulebook record (``Identity.record``).  Sound by
    default: the rule fires on its held strata only.  ``unwinding=True``
    (unsound, see the module docstring) widens a ``mod2pi`` rule to the
    strata the record shows were checked; null or malformed ``unchecked``
    metadata never widens it.  The rule is Lean-bound if a theorem states
    exactly its trees (``eml.lean_laws``); ``tier="sound"`` uses it only so."""
    from eml import lean_laws
    from eml.canonical import deserialize
    return Rule(deserialize(bytes.fromhex(rec["lhs_hex"])),
                deserialize(bytes.fromhex(rec["rhs_hex"])),
                tuple(rec["holds"]), name=name if name is not None else rec.get("name", ""),
                free=unwinding and bool(rec.get("mod2pi")), unchecked=_unchecked_of(rec),
                lean=lean_laws.lookup_hex(rec["lhs_hex"], rec["rhs_hex"]), tier=tier)


def select(identities: list, budget: Budget, points: Points | None = None,
           verbose: bool = False, workers: int | None = None,
           chunk: int | None = None, unwinding: bool = False,
           allow_probes_only: bool = False, tier: str = "empirical",
           lean: bool = True) -> Selection:
    """Ruler-style selection over identities sorted by size.

    Per size n and per context (stratum profile): put every candidate's two
    sides into one e-graph (node budget counted beyond its starting size),
    saturate with the rules so far, and keep the first underived candidate
    as a rule; re-saturate; repeat.  Minimisation runs in parallel.

    ``unwinding`` (default ``False``): every non-global rule is guarded by
    its held strata (sound).  ``True`` lets rules from ``mod2pi`` identities
    fire on every checked stratum under the probe-only defect check -- this
    is **unsound** (module docstring) and ``stats["derivability"]`` says so.

    ``tier``: ``"empirical"`` (default) lets probe-graded rules fire (the
    selection's derivations are empirical); ``"sound"`` lets only Lean-bound
    rules fire, inside their Lean regions -- every other candidate stays in
    the (sound) basis.  ``lean``: bind rules to Lean theorems (``eml.lean_laws``).

    Only identities that hold somewhere enter; ``probes-only`` identities
    (no random search) only with ``allow_probes_only``.  Refused ones are
    listed in ``stats["refused"]``.
    """
    pts = points or Points.default()
    rules, derived = [], []
    refused = [i for i in identities if not i.holds or (
        not allow_probes_only and getattr(i, "verification", "full") == "probes-only")]
    if refused:
        gone = {id(i) for i in refused}
        identities = [i for i in identities if id(i) not in gone]
    sizes = sorted({i.size for i in identities})
    if tier not in ("sound", "empirical") or (tier == "sound" and unwinding):
        raise ValueError(f"tier {tier!r} (unwinding={unwinding})")
    if lean:
        from eml import lean_laws
        lean_laws.index()               # parse once, before any worker forks
    stats = {"saturations": 0, "stops": {}, "refused": len(refused), "tier": tier,
             "derivability": "unsound: unwinding" if unwinding else tier}
    for n in sizes:
        cands = [i for i in identities if i.size == n]
        by_ctx: dict = {}
        for i in cands:
            by_ctx.setdefault(i.holds, []).append(i)
        for ctx in sorted(by_ctx, key=lambda p: (-len(p), [STRATA.index(s) for s in p])):
            group = by_ctx[ctx]
            batch_limit = max(chunk * 16, 8000) if chunk else 0
            while group:
                if chunk and rules and len(group) > chunk:
                    flags = prefilter(group, ctx, n, rules, budget, pts, chunk, workers)
                    derived += [i for i, f in zip(group, flags) if f]
                    stats["prefiltered"] = stats.get("prefiltered", 0) + sum(flags)
                    group = [i for i, f in zip(group, flags) if not f]
                    if not group:
                        break
                if batch_limit and len(group) > batch_limit:
                    sub, group = group[:batch_limit], group[batch_limit:]
                else:
                    sub, group = group, []
                eg = EGraph(*context_points(pts, ctx), context=ctx)
                eg.cap = n + budget.slack
                sides = [(eg.add_tree(i.lhs), eg.add_tree(i.rhs)) for i in sub]
                eg.node_base = eg.size()
                eg.work_base = budget.work * (len(sub) - 1)
                pending = list(range(len(sub)))
                st = saturate(eg, rules, budget)
                stats["saturations"] += 1
                stats["stops"][st.stop] = stats["stops"].get(st.stop, 0) + 1
                while pending:
                    still = []
                    for j in pending:
                        if eg.equiv(*sides[j]):
                            derived.append(sub[j])
                        else:
                            still.append(j)
                    if not still:
                        break
                    j = still.pop(0)
                    idn = sub[j]
                    r = Rule(idn.lhs, idn.rhs, idn.holds, name=f"r{len(rules)}", identity=idn,
                             free=unwinding and getattr(idn, "mod2pi", False),
                             unchecked=tuple(getattr(idn, "unchecked", ())),
                             lean=lean_laws.lookup(idn.lhs, idn.rhs) if lean else None,
                             tier=tier)
                    rules.append(r)
                    if verbose > 1:
                        from eml.tree import pretty
                        print(f"  n={n} {idn.label:10} {pretty(idn.lhs)} = {pretty(idn.rhs)}",
                              flush=True)
                    pending = still
                    if pending:
                        st = saturate(eg, rules, budget)
                        stats["saturations"] += 1
                        stats["stops"][st.stop] = stats["stops"].get(st.stop, 0) + 1
        if verbose:
            print(f"  size {n}: {len(rules)} rules, {len(derived)} derived", flush=True)
    removed = minimise(rules, budget, pts, workers)
    derived += [r.identity for r in removed]
    return Selection(rules, derived, removed, stats)


def minimise(rules: list, budget: Budget, pts: Points, workers: int | None = None) -> list:
    """Drop rules derivable from the others (largest first); returns them.

    A parallel pre-pass checks every rule against all the others; a rule
    that fails there is kept (fewer rules derive no more, budget effects
    aside).  The rest are re-checked one by one, largest first, against the
    rules still kept.
    """
    flagged = derivable_all([(r.lhs, r.rhs, r.profile, k, None) for k, r in enumerate(rules)],
                            rules, budget, pts, workers)
    maybe = {id(r) for r, (f, _) in zip(rules, flagged) if f}
    removed = []
    for r in sorted(rules, key=lambda r: (-internal_count(r.lhs), -int(r.name[1:]))):
        if id(r) not in maybe:
            continue
        others = [q for q in rules if q is not r]
        ok, _ = derivable(r.lhs, r.rhs, r.profile, others, budget, pts)
        if ok:
            rules.remove(r)
            removed.append(r)
    return removed
