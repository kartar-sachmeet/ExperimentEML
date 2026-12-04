"""Exp 8 rule selection: keep an identity as a rule only if equality
saturation over the rules kept so far cannot derive it (Ruler, Nandi et al.
2021), within a stated budget.

Engine: a small in-house e-graph (union-find, hash-consing, rebuild by
re-canonicalisation).  egglog was not used: it is not in the environment, and
the rules here need a semantic side condition that is natural in-house:

* every e-class carries an **analysis**, its branch-exact values at the
  context's probe points (``eml.lawlib.step``);
* a rule ``A -> B`` fires on a match only if (a) its guard holds, i.e. every
  pattern variable's values lie in the rule's domain (``lawlib.in_domain`` of
  the rule's stratum profile), and (b) the instance is numerically true at
  every context probe (catches the finitely many excluded points, such as
  ``exp(L 0) != 0``, that a global rule still has).

**Unwinding guards** (``select(..., unwinding=True)``, the default): a rule
whose sides differ by a multiple of ``2*pi*i`` everywhere (``Identity.mod2pi``)
holds exactly where its integer defect ``(lhs - rhs) / (2*pi*i)`` vanishes.
The defect is piecewise constant, so check (b) at the probes computes it
exactly there; such a rule fires wherever (b) passes, with no stratum guard.
Only rules that are not ``mod2pi`` keep the stratum guard (a).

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
from dataclasses import dataclass, field

import numpy as np

from eml.lawlib import STRATA, VAR_SYMS, Points, in_domain, leaf_values, step
from eml.tree import EML, Leaf, Node, internal_count, is_var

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
                "seconds_safety": self.seconds, "term_size_slack": self.slack}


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


@dataclass
class Rule:
    lhs: Node
    rhs: Node
    profile: tuple            # strata where the identity holds
    name: str = ""
    dirs: list = field(default_factory=list)
    identity: object = None   # the eml.laws.Identity it came from
    free: bool = False        # fires without a stratum guard (global or mod2pi)

    def __post_init__(self):
        self.global_ = set(self.profile) >= {"generic"} and len(self.profile) == len(STRATA)
        self.free = self.free or self.global_
        self.dirs = []
        for a, b in ((self.lhs, self.rhs), (self.rhs, self.lhs)):
            if is_var(a):
                continue
            if _vars(b) <= _vars(a):
                self.dirs.append((intern(a), b))


class EGraph:
    def __init__(self, x: np.ndarray, y: np.ndarray, z: np.ndarray | None = None):
        self.x, self.y, self.z = x, y, z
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
        if isinstance(node, str):
            return leaf_values(node, self.x, self.y, self.z)
        return step(*self.val[self.find(node[0])], *self.val[self.find(node[1])])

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
        if not _close(self.val[a], self.val[b]):
            self.unsound_merges += 1
        self.parent[b] = a
        self.nodes[a].extend(self.nodes.pop(b))
        va, vb = self.val[a], self.val.pop(b)
        fill = ~_good(va) & _good(vb)          # keep every evaluable probe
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
        if isinstance(p, Leaf):
            return leaf_values(VAR_SYMS[p.id], self.x, self.y, self.z)
        return step(*self.pattern_value(p.left, subst), *self.pattern_value(p.right, subst))

    def equiv(self, a: int, b: int) -> bool:
        return self.find(a) == self.find(b)


MIN_EVAL = 3


def _good(u) -> np.ndarray:
    return ~(u[2] | u[3])


def _close(u, w) -> bool:
    """Agreement at every probe where both are evaluable, with at least
    ``MIN_EVAL`` and half of the probes evaluable (the identity filters
    also judge a stratum on its evaluable probes; deep exp towers overflow
    at some)."""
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


def _depth(pid: int) -> int:
    kind = _PAT_NODES[pid]
    return 0 if kind[0] != "e" else 1 + max(_depth(kind[1]), _depth(kind[2]))


def saturate(eg: EGraph, rules: list[Rule], budget: Budget) -> SatStats:
    """Apply ``rules`` until nothing changes or the budget runs out.

    Incremental: if the graph is already saturated under a prefix of
    ``rules``, the first pass matches only the new rules; later passes match
    only at classes within pattern depth of something that changed in the
    previous pass.  Instances blocked by the term-size cap are kept and
    re-checked every pass (they may since have appeared and can be merged).
    """
    st = SatStats()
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
            if not r.free and not all(
                    in_domain(eg.val[eg.find(v)][0][_good(eg.val[eg.find(v)])], r.profile).all()
                    for v in s.values()):
                st.blocked_guard += 1
                continue
            if not _close(eg.val[target], eg.pattern_value(b, s)):
                st.blocked_numeric += 1
                continue
            d = eg.add_tree(b, s)
            if eg.union(target, d):
                changed = True
                st.applied += 1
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
    eg = EGraph(*context_points(pts, profile))
    eg.cap = max(internal_count(lhs), internal_count(rhs)) + budget.slack
    a, b = eg.add_tree(lhs), eg.add_tree(rhs)
    st = saturate(eg, rules, budget)
    return eg.equiv(a, b), st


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
    eg = EGraph(*context_points(pts, ctx))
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


def select(identities: list, budget: Budget, points: Points | None = None,
           verbose: bool = False, workers: int | None = None,
           chunk: int | None = None, unwinding: bool = True) -> Selection:
    """Ruler-style selection over identities sorted by size.

    Per size n and per context (stratum profile): put every candidate's two
    sides into one e-graph (node budget counted beyond its starting size),
    saturate with the rules so far, and keep the first underived candidate
    as a rule; re-saturate; repeat.  Minimisation runs in parallel.

    ``unwinding``: rules from ``mod2pi`` identities fire under the per-instance
    defect check only (see the module docstring); ``False`` gives the v1
    behaviour, every non-global rule guarded by its strata.
    """
    pts = points or Points.default()
    rules, derived = [], []
    sizes = sorted({i.size for i in identities})
    stats = {"saturations": 0, "stops": {}}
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
                eg = EGraph(*context_points(pts, ctx))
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
                             free=unwinding and getattr(idn, "mod2pi", False))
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
