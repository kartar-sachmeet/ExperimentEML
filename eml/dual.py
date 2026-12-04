"""Primal and dual passes over EML circuits: forward tangents and reverse adjoints.

Every EML circuit is a composition of one holomorphic gate,

    g = eml(a, b) = exp(a) - Log(b),     dg = exp(a) da - db / b,

so derivatives need nothing beyond the gate itself:

* ``forward`` carries dual numbers ``v + dv eps`` (``eps^2 = 0``): the *primal*
  value and its *tangent* along a chosen direction, through the circuit in one
  pass (forward-mode AD, a Jacobian-vector product).
* ``reverse`` runs the primal pass, then propagates *adjoints* (cotangents)
  backwards: ``a_bar += g_bar exp(a)``, ``b_bar -= g_bar / b`` (reverse mode, a
  vector-Jacobian product).  The two are transposes of each other:
  ``<w, J v> = <J^T w, v>`` is checked in the tests.
* ``derivative_tree`` builds ``d/dx`` of a tree as another EML tree from the
  same rule (the derivative is closed in EML), with the compact gadgets, so it
  holds on the gadgets' domains (checked against ``forward``).

``1/b`` does not depend on the branch of ``Log``, so tangents and adjoints are
branch-independent even at cut sites; the primal values use the same branch
rule as ``Circuit.evaluate_ball``.  Values are Arb balls (python-flint).
"""
from __future__ import annotations

from eml import compact as C
from eml.circuit import Circuit
from eml.tree import EML, Leaf, Node


def _primal_gate(a, b, i, pi_i):
    if b.contains(0):
        raise ZeroDivisionError(f"Log argument enclosure contains 0 at node {i}")
    if b.imag.contains(0) and b.real < 0:
        return a.exp() - ((-b).log() + pi_i), True
    return a.exp() - b.log(), False


def forward(c: Circuit, prec: int, env: dict, tangent: dict, known: dict | None = None,
            known_tangent: dict | None = None, only=None):
    """Primal values and tangents of every node.  ``env`` / ``tangent`` map leaf
    ids to values / tangent components (missing tangents are 0; the leaf 1 has
    tangent 0).  ``known`` nodes take given values with tangent from
    ``known_tangent`` (default 0: constants).  Returns ``(vals, dvals, sites)``."""
    from flint import acb, arb, ctx
    known, known_tangent = known or {}, known_tangent or {}
    old, ctx.prec = ctx.prec, prec
    try:
        pi_i = acb(0, arb.pi())
        zero = acb(0)
        vals, dvals, sites = [None] * len(c), [None] * len(c), []
        for i in range(len(c)):
            if only is not None and i not in only and i not in known:
                continue
            if i in known:
                vals[i], dvals[i] = acb(known[i]), acb(known_tangent.get(i, 0))
                continue
            l, r = c.left[i], c.right[i]
            if l < 0:
                sym = -l - 1
                vals[i] = acb(1) if sym == 0 else acb(env[sym])
                dvals[i] = acb(tangent.get(sym, 0)) if sym != 0 else zero
                continue
            a, b = vals[l], vals[r]
            g, cut = _primal_gate(a, b, i, pi_i)
            if cut:
                sites.append(i)
            ea = a.exp()
            vals[i] = g
            dvals[i] = ea * dvals[l] - dvals[r] / b
        return vals, dvals, sites
    finally:
        ctx.prec = old


def reverse(c: Circuit, prec: int, env: dict, seeds: dict, known: dict | None = None, only=None):
    """Primal pass, then adjoints from ``seeds`` (``{node id: cotangent}``).
    Returns ``(vals, leaf_adjoints)`` with ``leaf_adjoints[sym]`` summed over
    every use of that leaf (the leaf 1 and ``known`` nodes are not
    differentiated: they are constants)."""
    from flint import acb, ctx
    vals, _ = c.evaluate_ball(prec, env=env, known=known, only=only)
    old, ctx.prec = ctx.prec, prec
    try:
        adj = [None] * len(c)
        for i, s in seeds.items():
            adj[i] = acb(s) if adj[i] is None else adj[i] + acb(s)
        out: dict = {}
        known = known or {}
        for i in range(len(c) - 1, -1, -1):
            g = adj[i]
            if g is None or i in known:
                continue
            l, r = c.left[i], c.right[i]
            if l < 0:
                sym = -l - 1
                if sym != 0:
                    out[sym] = out[sym] + g if sym in out else g
                continue
            da, db = g * vals[l].exp(), -g / vals[r]
            adj[l] = da if adj[l] is None else adj[l] + da
            adj[r] = db if adj[r] is None else adj[r] + db
        return vals, out
    finally:
        ctx.prec = old


# ------------------------------------------------------------------ symbolic derivative

_ONE = Leaf(0)
_E = EML(_ONE, _ONE)
_EE = EML(_E, _ONE)
_NEG_ONE = EML(EML(_ONE, EML(EML(_ONE, _E), _ONE)), _EE)


def _match_log_template(t: Node) -> Node | None:
    if (isinstance(t, EML) and t.left == _ONE and isinstance(t.right, EML)
            and t.right.right == _ONE and isinstance(t.right.left, EML)
            and t.right.left.left == _ONE):
        return t.right.left.right
    return None


def _match_neg_log(t: Node) -> Node | None:
    """Match ``neg_log_tree(u) = EML(L(EML(1, u)), ee_tree())`` and return ``u``."""
    if isinstance(t, EML) and t.right == _EE:
        lt = _match_log_template(t.left)
        if isinstance(lt, EML) and lt.left == _ONE:
            return lt.right
    return None


def _match_gadget(u: Node):
    """Recognize compact arithmetic/log gadgets so higher-order symbolic
    derivatives differentiate the mathematical operation instead of constant-piece
    branch internals."""
    if isinstance(u, Leaf):
        return None
    if u.right == _ONE:
        inner = _match_neg_log(u.left)
        if inner is not None:
            return ("recip", inner)
        # mul_tree(a, b) = EML(EML(1, EML(EML(L(EML(1, a)), b), 1)), 1)
        if isinstance(u.left, EML) and u.left.left == _ONE and isinstance(u.left.right, EML):
            mid = u.left.right
            if mid.right == _ONE and isinstance(mid.left, EML):
                la = _match_log_template(mid.left.left)
                if isinstance(la, EML) and la.left == _ONE:
                    return ("mul", la.right, mid.left.right)
        # div_tree(a, b) = EML(EML(L(EML(1, b)), EML(EML(1, a), 1)), 1)
        if isinstance(u.left, EML) and isinstance(u.left.right, EML) and u.left.right.right == _ONE:
            if isinstance(u.left.right.left, EML) and u.left.right.left.left == _ONE:
                inner_b = _match_log_template(u.left.left)
                if isinstance(inner_b, EML) and inner_b.left == _ONE:
                    return ("div", u.left.right.left.right, inner_b.right)
    # add_real_tree(a, b) = EML(1, EML(EML(L(EML(1, EML(b, 1))), EML(a, 1)), 1))
    if u.left == _ONE and isinstance(u.right, EML) and u.right.right == _ONE:
        mid = u.right.left
        if isinstance(mid, EML) and isinstance(mid.right, EML) and mid.right.right == _ONE:
            inner = _match_log_template(mid.left)
            if (isinstance(inner, EML) and inner.left == _ONE and isinstance(inner.right, EML)
                    and inner.right.right == _ONE):
                return ("add_real", mid.right.left, inner.right.left)
    # L(u)
    lt = _match_log_template(u)
    if lt is not None:
        return ("log", lt)
    # neg_log(u) / neg_tree(u)
    nl = _match_neg_log(u)
    if nl is not None:
        if isinstance(nl, EML) and nl.right == _ONE:
            return ("neg", nl.left)
        return ("neg_log", nl)
    # dec_tree(u) = EML(L(u), E)
    if u.right == _E:
        lt = _match_log_template(u.left)
        if lt is not None:
            return ("id_shift", lt)
    # exp_plus_one_tree(u) = EML(u, EML(neg_one, 1))
    if isinstance(u.right, EML) and u.right.right == _ONE and u.right.left == _NEG_ONE:
        return ("exp", u.left)
    # subtract_tree(a, b) = EML(L(a), EML(b, 1)), plus_one_tree(a), add_tree(a, b)
    if isinstance(u.right, EML) and u.right.right == _ONE:
        la = _match_log_template(u.left)
        if la is not None:
            if u.right.left == _NEG_ONE:
                return ("id_shift", la)
            neg_b = _match_neg_log(u.right.left)
            if neg_b is not None and isinstance(neg_b, EML) and neg_b.right == _ONE:
                return ("add", la, neg_b.left)
            return ("sub", la, u.right.left)
    return None


def _has_var(t: Node, var: int) -> bool:
    stack, seen = [t], set()
    while stack:
        u = stack.pop()
        if id(u) in seen:
            continue
        seen.add(id(u))
        if isinstance(u, Leaf):
            if u.id == var:
                return True
        else:
            stack.append(u.left)
            stack.append(u.right)
    return False


def _comb_add(x: Node | None, y: Node | None) -> Node | None:
    if x is None:
        return y
    if y is None:
        return x
    return C.add_tree(x, y)


def _comb_sub(x: Node | None, y: Node | None) -> Node | None:
    if y is None:
        return x
    if x is None:
        return C.neg_tree(y)
    return C.subtract_tree(x, y)


def _comb_mul(x: Node | None, y: Node | None) -> Node | None:
    if x is None or y is None:
        return None
    if x == _ONE:
        return y
    if y == _ONE:
        return x
    return C.mul_tree(x, y)


def _derivative_gadget(g, deriv, var: int) -> Node | None:
    kind = g[0]
    if kind == "id_shift":
        return deriv(g[1])
    if kind == "neg":
        du = deriv(g[1])
        return None if du is None else C.neg_tree(du)
    if kind == "exp":
        du = deriv(g[1])
        return _comb_mul(EML(g[1], _ONE), du)
    if kind == "log":
        du = deriv(g[1])
        return None if du is None else C.div_tree(du, g[1])
    if kind == "neg_log":
        du = deriv(g[1])
        return None if du is None else C.neg_tree(C.div_tree(du, g[1]))
    if kind == "recip":
        u = g[1]
        du = deriv(u)
        if du is None:
            return None
        return C.neg_tree(C.div_tree(du, C.square_tree(u)))
    if kind in ("add", "add_real"):
        return _comb_add(deriv(g[1]), deriv(g[2]))
    if kind == "sub":
        return _comb_sub(deriv(g[1]), deriv(g[2]))
    if kind == "mul":
        a, b = g[1], g[2]
        da, db = deriv(a), deriv(b)
        return _comb_add(_comb_mul(da, b), _comb_mul(a, db))
    if kind == "div":
        a, b = g[1], g[2]
        da, db = deriv(a), deriv(b)
        num = _comb_sub(_comb_mul(da, b), _comb_mul(a, db))
        return None if num is None else C.div_tree(num, C.square_tree(b))
    raise ValueError(kind)


def derivative_tree(t: Node, var: int, *, gadget_aware: bool = False) -> Node | None:
    """``d t / d x_var`` as an EML tree (``None`` when it is identically 0).

    ``d eml(a, b) = exp(a) a' - b'/b`` with the compact gadgets: ``mul_tree``,
    ``div_tree``, ``subtract_tree`` and ``neg_tree``.  Each excludes isolated
    points (a zero factor, ``Log`` of a value equal to ``e``, a strip bound), so
    the tree equals the derivative on those gadgets' domains: check it against
    ``forward`` at the points of interest.  Memoised on shared subtrees, and
    iterative (no recursion limit on deep trees).

    With ``gadget_aware=True``, compact gadget patterns (``L``, ``neg_log_tree``,
    ``reciprocal_tree``, ``mul_tree``, ``div_tree``, ``neg_tree``,
    ``subtract_tree``, ``add_tree``, ``add_real_tree``, ``dec_tree``,
    ``plus_one_tree``, ``exp_plus_one_tree``) are differentiated via their
    semantic rules instead of descending into constant-region branch internals.
    That keeps higher-order derivatives (2nd, 3rd, ...) compact and avoids
    constant-piece zero collapses.
    """
    if gadget_aware:
        memo: dict = {}

        def go(u: Node) -> Node | None:
            k = id(u)
            if k in memo:
                return memo[k]
            if isinstance(u, Leaf):
                res = _ONE if u.id == var else None
                memo[k] = res
                return res
            if not _has_var(u, var):
                memo[k] = None
                return None
            g = _match_gadget(u)
            if g is not None:
                res = _derivative_gadget(g, go, var)
                memo[k] = res
                return res
            da, db = go(u.left), go(u.right)
            ea = EML(u.left, _ONE)
            left = _comb_mul(ea, da)
            right = None if db is None else C.div_tree(db, u.right)
            res = _comb_sub(left, right)
            memo[k] = res
            return res

        return go(t)

    memo = {}
    stack = [(t, False)]
    while stack:
        u, ready = stack.pop()
        if id(u) in memo:
            continue
        if isinstance(u, Leaf):
            memo[id(u)] = Leaf(0) if u.id == var else None
            continue
        if not ready:
            stack += [(u, True), (u.right, False), (u.left, False)]
            continue
        da, db = memo[id(u.left)], memo[id(u.right)]
        ea = EML(u.left, Leaf(0))
        left = None if da is None else (ea if da == Leaf(0) else C.mul_tree(ea, da))
        right = None if db is None else C.div_tree(db, u.right)
        if left is None and right is None:
            res = None
        elif right is None:
            res = left
        elif left is None:
            res = C.neg_tree(right)
        else:
            res = C.subtract_tree(left, right)
        memo[id(u)] = res
    return memo[id(t)]
