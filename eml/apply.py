"""Apply as a program operator: one EML step map, iterated.

A flat EML circuit has to write every term of a sum, every factor of a product
and every step of a limit: hash-consing shares equal subtrees, but the terms of
``sum_k f(k)`` are different trees, so a sum of ``n`` terms costs about ``n``
copies of ``f``.  With **apply** (``@ f g = f(g)``) the step is written once:

    state_{k+1} = F(state_k, params),        result = R(state_n, params)

and ``F^n`` is described by ``F`` plus ``O(log n)`` apply nodes (compose by
squaring: ``F^2 = F @ F``, ``F^4 = F^2 @ F^2``, ...).  ``Program`` holds such a
description:

* ``description_size()``: gates of the step, init and readout circuits plus the
  apply nodes of the binary composition chain (what a program stores, and what
  the four-token model would read and write);
* ``executed_gates()``: ``n`` times the step plus init and readout (the work);
* ``expand()``: the same computation as one flat circuit (substitution
  ``n`` times), to check that the two agree and to count the flat size;
* ``run()``: compile the step once and iterate it in Arb, feeding the output
  balls back as inputs.

Apply compresses the *description* (logarithmically in the iteration count);
it does not reduce the executed gate count, which only a better formula does.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from eml import transformer as T
from eml.circuit import Circuit
from eml.operators import substitute_tree
from eml.tree import Leaf, Node


def apply_nodes(n: int) -> int:
    """``@`` nodes to describe ``F^n`` applied to an initial state: squarings
    ``bit_length - 1``, combinations ``popcount - 1``, and one application."""
    if n <= 0:
        return 0
    return (n.bit_length() - 1) + (bin(n).count("1") - 1) + 1


def _gates(c: Circuit, roots) -> int:
    return sum(1 for i in c.reachable(*roots) if c.left[i] >= 0)


@dataclass
class Program:
    """``state`` leaves (ids) -> step trees; ``init`` leaves -> trees (in the
    params) or numbers; ``params`` leaves stay fixed; ``readout`` is a tree in
    state and params; ``count`` iterations."""
    step: dict
    init: dict
    readout: Node
    count: int
    params: tuple = ()
    name: str = ""
    _cache: dict = field(default_factory=dict, repr=False)

    # ---------------------------------------------------------------- sizes
    def _parts(self):
        c = Circuit()
        memo: dict = {}
        step = [c.from_tree(t, memo) for t in self.step.values()]
        init = [c.from_tree(t, memo) for t in self.init.values() if isinstance(t, (Leaf,)) or hasattr(t, "left")]
        read = [c.from_tree(self.readout, memo)]
        return c, step, init, read

    def step_gates(self) -> int:
        c, step, _, _ = self._parts()
        return _gates(c, step)

    def description_size(self) -> int:
        c, step, init, read = self._parts()
        return _gates(c, step + init + read) + apply_nodes(self.count)

    def executed_gates(self) -> int:
        """``count`` x the step gates that depend on the state or params, plus
        every constant gate once (constants do not change between iterations),
        plus init and readout."""
        c, step, init, read = self._parts()
        inputs = set(self.step) | set(self.params)
        dep = [False] * len(c)
        for i in range(len(c)):
            if c.left[i] < 0:
                dep[i] = (-c.left[i] - 1) in inputs
            else:
                dep[i] = dep[c.left[i]] or dep[c.right[i]]
        reach = c.reachable(*step)
        varying = sum(1 for i in reach if c.left[i] >= 0 and dep[i])
        fixed = sum(1 for i in reach if c.left[i] >= 0 and not dep[i])
        return self.count * varying + fixed + _gates(c, init + read)

    # ---------------------------------------------------------------- flat form
    def expand(self) -> Node:
        """One tree: the step substituted ``count`` times, then the readout."""
        state = {k: (v if hasattr(v, "left") or isinstance(v, Leaf) else T._to_acb(v)) for k, v in self.init.items()}
        if any(not (hasattr(v, "left") or isinstance(v, Leaf)) for v in state.values()):
            raise ValueError("expand needs tree initial values")
        for _ in range(self.count):
            sigma = dict(state)
            state = {k: substitute_tree(t, sigma) for k, t in self.step.items()}
        return substitute_tree(self.readout, state)

    def flat_gates(self) -> int:
        c = Circuit()
        return _gates(c, [c.from_tree(self.expand())])

    # ---------------------------------------------------------------- run
    def run(self, params: dict, prec: int, max_prec: int | None = None):
        """Iterate in Arb, starting at ``prec`` bits and doubling (up to
        ``max_prec``, default ``16 * prec``) while a ``Log`` argument's ball
        contains 0.  ``params``: leaf id -> number.  Returns
        ``(readout ball, max radius seen)``; the bits used are in ``last_prec``."""
        max_prec = 16 * prec if max_prec is None else max_prec
        p = prec
        while True:
            try:
                out = self._run(params, p)
                self.last_prec = p
                return out
            except ZeroDivisionError:
                if 2 * p > max_prec:
                    raise
                p *= 2

    def _run(self, params: dict, prec: int):
        from flint import ctx
        old, ctx.prec = ctx.prec, prec
        try:
            pv = {k: T._to_acb(v) for k, v in params.items()}
            keys = list(self.step)
            cp = T.Compiled([self.step[k] for k in keys])
            cr = T.Compiled([self.readout])
            ci = {k: T.Compiled([t]) for k, t in self.init.items() if hasattr(t, "left") or isinstance(t, Leaf)}
            state = {}
            for k, v in self.init.items():
                if k in ci:
                    vals, _ = ci[k].c.evaluate_ball(prec, env=dict(pv), known=ci[k].constants(prec),
                                                    only=ci[k].dep_nodes)
                    state[k] = vals[ci[k].roots[0]]
                else:
                    state[k] = T._to_acb(v)
            known = cp.constants(prec)
            worst = 0.0
            for _ in range(self.count):
                vals, _ = cp.c.evaluate_ball(prec, env={**pv, **state}, known=known, only=cp.dep_nodes)
                state = {k: vals[r] for k, r in zip(keys, cp.roots)}
                worst = max(worst, max(float(z.rad()) for z in state.values()))
            vals, _ = cr.c.evaluate_ball(prec, env={**pv, **state}, known=cr.constants(prec), only=cr.dep_nodes)
            return vals[cr.roots[0]], worst
        finally:
            ctx.prec = old
