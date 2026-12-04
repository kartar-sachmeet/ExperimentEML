"""Branch-cut sensitivity: which logarithms can actually break an identity.

``eml(a, b) = exp(a) - Log(b)``.  Crossing the cut of one ``Log`` changes its
output by exactly ``2*pi*i``.  So inject ``+2*pi*i`` at one log site at a time
and re-evaluate: if the root never moves, that site's cut is *absorbed* (an
``exp`` downstream kills it, possibly through ``exp(L(z)) = z`` pass-throughs
that no syntactic rule sees).

If every variable-dependent site is absorbed, the tree is continuous across all
of its cuts, hence analytic off the zero set of its log arguments.  Agreement
with an analytic target on an open set then extends to the whole connected
domain (identity theorem).  Otherwise the identity holds on the connected
region, containing the verified points, of the complement of the unabsorbed
sites' cuts ``{arg in (-inf, 0]}``.

This is numerical evidence for the classification; Lean is still the proof.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import mpmath as mp

from eml import exact_eval
from eml.strict_verify import DPS, HELD_OUT, MAX_EXP_ARG
from eml.tree import EML, LEAF_SYMBOLS, Node, pretty

_SHIFT_TOL = mp.mpf("1e-30")


@dataclass(frozen=True)
class LogSite:
    index: int          # postorder index of the EML node owning this Log
    argument: str       # pretty-printed argument subtree
    variable: bool      # argument depends on x or y
    absorbed: bool      # +2*pi*i here never reaches the root


@dataclass(frozen=True)
class DomainReport:
    sites: tuple[LogSite, ...] = field(default=())

    @property
    def grade(self) -> int:
        """Number of variable-dependent cuts that reach the root; 0 = global."""
        return sum(1 for s in self.sites if s.variable and not s.absorbed)

    @property
    def is_global(self) -> bool:
        return self.grade == 0

    @property
    def cuts(self) -> list[str]:
        return [s.argument for s in self.sites if s.variable and not s.absorbed]

    def describe(self) -> str:
        if self.is_global:
            return "global: off the zero set of log arguments"
        return "; ".join(f"Log({c}) off its cut" for c in self.cuts)


def _eval(node: Node, env: dict, inject: int, ctr: list[int]) -> mp.mpc:
    """Branch-exact value (``eml.exact_eval``) with ``+2*pi*i`` added to the
    log at postorder site ``inject``; unsettled branches raise ValueError."""
    try:
        return exact_eval.evaluate(node, env, inject=inject, max_exp=MAX_EXP_ARG)
    except OverflowError as exc:
        raise ValueError("exp overflow") from exc


def _sites(tree: Node) -> list[tuple[str, bool]]:
    out: list[tuple[str, bool]] = []

    def walk(n: Node) -> bool:
        if isinstance(n, EML):
            left = walk(n.left)
            right = walk(n.right)
            out.append((pretty(n.right), right))
            return left or right
        return LEAF_SYMBOLS[n.id] != "1"

    walk(tree)
    return out


def classify(tree: Node, points=None) -> DomainReport:
    pts = (points or HELD_OUT)[:3]
    sites = _sites(tree)
    out = []
    with mp.workdps(DPS):
        try:
            base = [_eval(tree, p, -1, [0]) for p in pts]
        except (ValueError, ZeroDivisionError):
            return DomainReport(tuple(LogSite(i, a, v, not v) for i, (a, v) in enumerate(sites)))
        for i, (arg, variable) in enumerate(sites):
            absorbed = True
            if variable:
                for p, b in zip(pts, base):
                    try:
                        moved = abs(_eval(tree, p, i, [0]) - b) > _SHIFT_TOL * (1 + abs(b))
                    except (ValueError, ZeroDivisionError):
                        moved = True
                    if moved:
                        absorbed = False
                        break
            out.append(LogSite(i, arg, variable, absorbed))
    return DomainReport(tuple(out))
