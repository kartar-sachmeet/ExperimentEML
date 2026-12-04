"""EML circuits: hash-consed DAGs in flat arrays.

A circuit stores each distinct subtree once.  Node ``i`` is either a leaf
(``left[i] < 0``, leaf id ``-left[i] - 1``) or ``eml(left[i], right[i])``.
Ids are assigned in creation order and children always exist first, so the
arrays are already in topological order: evaluation, sizes and depths are one
forward pass, with no recursion and no hashing of trees.  The only hash map is
the unique table ``(left, right) -> id``, keyed on two integers.

Several named outputs share one circuit; labels and other per-node data are
side columns indexed by id.  ``from_tree`` imports a ``eml.tree`` tree
(iteratively, memoised on object identity, so gadget-built trees with shared
argument objects are linear to import).
"""
from __future__ import annotations

from array import array

import mpmath as mp
import numpy as np

from eml.tree import EML, Leaf, Node


class Circuit:
    def __init__(self):
        self.left = array("i")
        self.right = array("i")
        self._unique: dict[tuple[int, int], int] = {}
        self.outputs: dict[str, int] = {}
        self.labels: dict[int, str] = {}

    def __len__(self) -> int:
        return len(self.left)

    # -------------------------------------------------------------- building

    def _intern(self, l: int, r: int) -> int:
        i = self._unique.get((l, r))
        if i is None:
            i = len(self.left)
            self._unique[(l, r)] = i
            self.left.append(l)
            self.right.append(r)
        return i

    def leaf(self, sym: int = 0) -> int:
        return self._intern(-sym - 1, -1)

    def eml(self, a: int, b: int) -> int:
        return self._intern(a, b)

    def is_leaf(self, i: int) -> bool:
        return self.left[i] < 0

    def from_tree(self, t: Node, memo: dict | None = None) -> int:
        """Import ``t``.  ``memo`` maps ``id(python node) -> circuit id``; a memo
        shared across calls is only valid while every tree imported with it is
        alive (CPython reuses the ids of collected objects), so the trees are
        kept in ``self._alive``."""
        memo = {} if memo is None else memo
        self.__dict__.setdefault("_alive", []).append(t)
        stack = [(t, False)]
        while stack:
            u, ready = stack.pop()
            if id(u) in memo:
                continue
            if isinstance(u, Leaf):
                memo[id(u)] = self.leaf(u.id)
            elif ready:
                memo[id(u)] = self.eml(memo[id(u.left)], memo[id(u.right)])
            else:
                stack += [(u, True), (u.right, False), (u.left, False)]
        return memo[id(t)]

    def to_tree(self, i: int) -> Node:
        """The tree at ``i`` with shared Python objects (linear in the DAG)."""
        built: dict[int, Node] = {}
        for j in sorted(self.reachable(i)):
            l, r = self.left[j], self.right[j]
            built[j] = Leaf(-l - 1) if l < 0 else EML(built[l], built[r])
        return built[i]

    # -------------------------------------------------------------- structure

    def reachable(self, *roots: int) -> set[int]:
        seen, stack = set(), list(roots)
        while stack:
            i = stack.pop()
            if i in seen:
                continue
            seen.add(i)
            if self.left[i] >= 0:
                stack += [self.left[i], self.right[i]]
        return seen

    def gates(self, root: int) -> int:
        """Internal nodes of the DAG under ``root`` (circuit size)."""
        return sum(1 for i in self.reachable(root) if self.left[i] >= 0)

    def sizes(self) -> list[int]:
        """Expanded internal-node count of every node (Python ints: no overflow)."""
        out = [0] * len(self)
        for i in range(len(self)):
            if self.left[i] >= 0:
                out[i] = 1 + out[self.left[i]] + out[self.right[i]]
        return out

    def depths(self) -> np.ndarray:
        out = np.zeros(len(self), dtype=np.int32)
        for i in range(len(self)):
            if self.left[i] >= 0:
                out[i] = 1 + max(out[self.left[i]], out[self.right[i]])
        return out

    def parents(self, *roots: int) -> dict[int, list[tuple[int, str]]]:
        """``child -> [(parent, 'l' | 'r')]`` inside the sub-DAG under ``roots``."""
        out: dict[int, list[tuple[int, str]]] = {}
        for i in self.reachable(*roots):
            if self.left[i] >= 0:
                out.setdefault(self.left[i], []).append((i, "l"))
                out.setdefault(self.right[i], []).append((i, "r"))
        return out

    # -------------------------------------------------------------- evaluation

    def evaluate(self, dps: int, env: dict | None = None, flip: bool = False,
                 known: dict | None = None):
        """mpmath value of every node and the ids whose ``Log`` argument lies on
        the negative real axis (relative tolerance ``10^(10 - dps)``).  There the
        principal branch ``+i pi`` is used, or ``-i pi`` with ``flip``; a
        result that does not change under ``flip`` does not depend on the cut.
        ``known`` supplies values (e.g. branch-exact ones) that are used as given."""
        env, known = env or {}, known or {}
        vals, sites = [None] * len(self), []
        with mp.workdps(dps):
            tol = mp.mpf(10) ** (10 - dps)
            for i in range(len(self)):
                if i in known:
                    vals[i] = mp.mpc(known[i])
                    continue
                l, r = self.left[i], self.right[i]
                if l < 0:
                    sym = -l - 1
                    vals[i] = mp.mpc(1) if sym == 0 else mp.mpc(env[sym])
                    continue
                a, b = vals[l], vals[r]
                if b == 0:
                    raise ZeroDivisionError(f"Log 0 at node {i}")
                if mp.re(b) < 0 and abs(mp.im(b)) <= tol * abs(b):
                    sites.append(i)
                    lb = mp.mpc(mp.log(-mp.re(b)), -mp.pi if flip else mp.pi)
                else:
                    lb = mp.log(b)
                vals[i] = mp.exp(a) - lb
        return vals, sites

    def evaluate_ball(self, prec: int, env: dict | None = None, known: dict | None = None,
                      flip: bool = False, only=None):
        """Rigorous enclosures (Arb ``acb`` rectangles) of every node at
        ``prec`` bits, and the ids whose ``Log`` argument's enclosure meets the
        negative real axis.

        Off those sites the principal ``Log`` of a ball is rigorous.  At a site
        the enclosure is entirely in ``Re < 0`` (else it would contain 0, which
        raises) and the branch ``Log(-b) + i pi`` is used: the principal value
        when the true argument is exactly on the axis, the other branch when it
        lies just below.  So the result at a root is a rigorous enclosure when
        there are no sites, or when ``cut_sites_safe`` holds (the value does not
        depend on the branch); otherwise it assumes those arguments are exactly
        on the axis.  ``flip`` uses ``Log(-b) - i pi`` at every site instead.
        ``env`` maps leaf ids to numbers; ``known`` supplies enclosures (or
        exact values) used as given.  With ``only`` (a set of ids), other nodes
        not in ``known`` are skipped (left as ``None``).
        """
        from flint import acb, arb, ctx

        env, known = env or {}, known or {}
        old = ctx.prec
        ctx.prec = prec
        try:
            pi_i = acb(0, arb.pi())
            vals, sites = [None] * len(self), []
            for i in range(len(self)):
                if only is not None and i not in only and i not in known:
                    continue
                if i in known:
                    v = known[i]
                    if not isinstance(v, acb):            # mpmath value: keep every digit
                        nd = int(prec / 3.32) + 5
                        v = acb(mp.nstr(mp.re(v), nd), mp.nstr(mp.im(v), nd))
                    vals[i] = v
                    continue
                l, r = self.left[i], self.right[i]
                if l < 0:
                    sym = -l - 1
                    vals[i] = acb(1) if sym == 0 else acb(env[sym])
                    continue
                a, b = vals[l], vals[r]
                if b.contains(0):
                    raise ZeroDivisionError(f"Log argument enclosure contains 0 at node {i}")
                if b.imag.contains(0) and b.real < 0:
                    sites.append(i)
                    lb = (-b).log() - pi_i if flip else (-b).log() + pi_i
                else:
                    lb = b.log()
                vals[i] = a.exp() - lb
            return vals, sites
        finally:
            ctx.prec = old

    # -------------------------------------------------------------- the log template

    def _one(self, i: int) -> bool:
        return self.left[i] == -1

    def template_root(self, i: int) -> bool:
        """``i`` is ``L(z) = eml(1, eml(eml(1, z), 1))``."""
        if self.left[i] < 0 or not self._one(self.left[i]):
            return False
        m = self.right[i]
        if self.left[m] < 0 or not self._one(self.right[m]):
            return False
        a = self.left[m]
        return self.left[a] >= 0 and self._one(self.left[a])

    def cut_sites_safe(self, root, sites) -> bool:
        """Every cut site is an inner log of a template ``L(z)`` that is only
        ever used as the left (exponentiated) child of an ``eml``.  Then
        ``exp(L z) = z`` on every branch (Lean ``exp_logTree_eval``), so the
        cut cannot change the value at ``root`` (an id, or several ids)."""
        roots = {root} if isinstance(root, int) else set(root)
        par = self.parents(*roots)
        for s in sites:
            ts = [s] if self.template_root(s) else []
            for p, side in par.get(s, []):          # s = eml(1, z) inside L(z)
                if side == "l" and self._one(self.right[p]):
                    ts += [g for g, side2 in par.get(p, [])
                           if side2 == "r" and self.template_root(g)]
            if not ts or roots & set(ts):          # a root's value is an output itself
                return False
            if any(side != "l" for t in ts for _, side in par.get(t, [])):
                return False
        return True
