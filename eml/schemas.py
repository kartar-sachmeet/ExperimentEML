"""Exp 8 schemas: three-variable laws inferred from the two-variable basis.

With leaves ``{1, x, y}`` a law in three independent subterms cannot be
stated, so it shows up in the basis as many specialisations, one for every
way of filling the third slot from ``1``, ``x``, ``y`` and small trees.  Each
specialisation is underivable from the others, so the basis grows.

Anti-unification recovers the general law: the least general generalisation
(lgg) of two rules ``l1 = r1`` and ``l2 = r2`` keeps their common structure
and replaces each differing pair of subterms by a variable, the same pair by
the same variable on both sides.  A generalisation with exactly three
variables (``x``, ``y``, ``z``; Lean's ``Env`` has three) is a **schema
candidate**.  It is judged by the full filter chain of ``eml.laws`` with
three independent probe variables, so a schema is held to the same evidence
grade as any identity, then joins the candidates for rule selection.

The basis computed with schemas available is the **schema basis**; its size
curve is the basis curve with the specialisation artifact removed.
"""
from __future__ import annotations

import multiprocessing as mp
import os
from collections import Counter
from dataclasses import dataclass

from eml import laws
from eml.canonical import serialize
from eml.lawlib import Points
from eml.tree import EML, Leaf, Node, internal_count, is_var, pretty

MAX_VARS = 3
MAX_JUDGE = 4000          # schema candidates judged, highest support first


def _is_var(t) -> bool:
    return isinstance(t, tuple) or is_var(t)


def lgg(a, b, table: dict):
    """Least general generalisation; differing pairs become ``('m', k)``."""
    if a == b and not _is_var(a):
        return a
    if isinstance(a, EML) and isinstance(b, EML):
        return EML(lgg(a.left, b.left, table), lgg(a.right, b.right, table))
    if a == b:
        return a                      # the same variable in both
    return ("m", table.setdefault((a, b), len(table)))


def canonical(lhs, rhs):
    """Rename variables to ``x, y, z`` by first occurrence (lhs, then rhs);
    ``None`` if more than ``MAX_VARS`` are needed."""
    names: dict = {}

    def walk(t):
        if isinstance(t, EML):
            return EML(walk(t.left), walk(t.right))
        if _is_var(t):
            if t not in names:
                if len(names) == MAX_VARS:
                    raise OverflowError
                names[t] = Leaf(len(names) + 1)
            return names[t]
        return t
    try:
        return walk(lhs), walk(rhs), len(names)
    except OverflowError:
        return None


def candidates(rules: list) -> Counter:
    """Schema candidates ``(lhs, rhs)`` from every pair of rules, with the
    number of pairs that produced each (its support)."""
    canon_rules = set()
    for r in rules:
        c = canonical(r.lhs, r.rhs)
        if c:
            canon_rules.add(c[:2])
    out: Counter = Counter()
    for i, a in enumerate(rules):
        for b in rules[i + 1:]:
            table: dict = {}
            g = canonical(lgg(a.lhs, b.lhs, table), lgg(a.rhs, b.rhs, table))
            if g is None or g[2] != MAX_VARS:
                continue
            lhs, rhs, _ = g
            if lhs == rhs or _is_var(lhs) or (lhs, rhs) in canon_rules:
                continue
            if internal_count(rhs) > internal_count(lhs):
                lhs, rhs = rhs, lhs
            out[(lhs, rhs)] += 1
    return out


@dataclass
class SchemaResult:
    candidates: int
    judged: list               # Identity, every judged candidate
    alive: list                # Identity with .schema = True that passed
    support: dict              # (lhs, rhs) -> pairs of rules generalised


_POOL = None


def _judge(k: int):
    pairs, pts = _POOL
    lhs, rhs = pairs[k]
    return laws.judge(lhs, rhs, points=pts)


def mine(rules: list, points: Points | None = None, verbose: bool = False,
         workers: int | None = None, limit: int = MAX_JUDGE) -> SchemaResult:
    global _POOL
    pts = points or Points.default()
    sup = candidates(rules)
    order = sorted(sup, key=lambda p: (-sup[p], internal_count(p[0]), pretty(p[0]), pretty(p[1])))
    todo = order[:limit]
    if verbose:
        print(f"  {len(sup):,} schema candidates; judging {len(todo):,}", flush=True)
    workers = min(workers or os.cpu_count() or 1, max(1, len(todo) // 50))
    _POOL = (todo, pts)
    try:
        if workers <= 1:
            judged = [_judge(k) for k in range(len(todo))]
        else:
            with mp.get_context("fork").Pool(workers) as pool:
                judged = pool.map(_judge, range(len(todo)),
                                  chunksize=max(1, len(todo) // (workers * 8)))
    finally:
        _POOL = None
    for idn in judged:
        idn.schema = True
    alive = [i for i in judged if i.alive]
    return SchemaResult(len(sup), judged, alive, {p: sup[p] for p in todo})


def report(res: SchemaResult, before, after, n: int) -> dict:
    """Summary: schema candidates and survivors; basis curves without and
    with schemas; which schemas entered the basis."""
    def curve(sel):
        sizes = Counter(internal_count(r.lhs) for r in sel.rules)
        acc, out = 0, []
        for m in range(1, n + 1):
            acc += sizes[m]
            out.append(acc)
        return out
    in_basis = [r for r in after.rules if getattr(r.identity, "schema", False)]
    old = {(r.lhs, r.rhs) for r in before.rules}
    kept_old = sum((r.lhs, r.rhs) in old for r in after.rules)
    return {
        "candidates": res.candidates,
        "judged": len(res.judged),
        "valid": len(res.alive),
        "rejected_by_filter": dict(Counter(i.rejected_by() for i in res.judged if not i.alive)),
        "labels": dict(Counter(i.label for i in res.alive)),
        "basis_without": len(before.rules),
        "basis_with": len(after.rules),
        "schemas_in_basis": len(in_basis),
        "two_variable_rules_kept": kept_old,
        "basis_curve_without": curve(before),
        "basis_curve_with": curve(after),
        "schema_rules": [{"lhs": pretty(r.lhs), "rhs": pretty(r.rhs),
                          "lhs_hex": serialize(r.lhs).hex(), "rhs_hex": serialize(r.rhs).hex(),
                          "size": internal_count(r.lhs), "label": r.identity.label,
                          "mod2pi": r.identity.mod2pi,
                          "support": res.support.get((r.lhs, r.rhs))}
                         for r in in_basis],
    }
