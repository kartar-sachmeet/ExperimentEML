"""Analytic argument sectors for recurring EML exp/log cancellation schemas.

Write ``R(a, x) = eml(a, eml(eml(a, x), 1))``. For ``x != 0``,
``R(a, x) = Log(x) + 2*pi*i*k`` exactly when

    Im(exp(a))/pi - 1 - 2*k <= Arg(x)/pi
        < Im(exp(a))/pi + 1 - 2*k.

Thus ``R(a, x) = R(b, x)`` iff the two half-open windows overlap for
the same integer k. Intersecting with the principal argument range
``(-1, 1]`` gives the sectors below. Fractions give exact rational endpoints;
floating inputs retain their usual rounding. No probe strata are involved.

Generalizations in this module:
- ``match_lift`` / ``match_log_template`` / ``match_exp`` recognize the
  cancellation shapes inside arbitrary EML trees.
- ``lift_phase_ball`` uses ``Circuit`` + Arb to enclose ``Im(exp(a))/pi`` for
  any constant subtree ``a`` (including macro leaf ``i``).
- ``extract_lift_sectors`` extracts certified ``ArgSector`` unions for any
  ``R(a, u) = R(b, u)`` pair with constant ``a, b``, automatically increasing
  Arb precision if an interval straddles a boundary.
- ``extract_rule_domain`` classifies ``R(a, u) = R(b, u)``,
  ``R(a, exp(u)) = u``, and ``exp(R(a, u)) = u`` into exact analytic conditions.

``EML.Sectors.liftTree_eval_shift`` kernel-checks the window-to-value step.
This covers these cancellation schemas, not arbitrary EML equations.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import floor, isfinite
from numbers import Rational

from eml import compact as C
from eml.circuit import Circuit
from eml.tree import EML, Leaf, Node


@dataclass(frozen=True)
class ArgSector:
    """An interval for ``Arg(x)/pi``, including endpoint closure."""

    lower: object
    upper: object
    lower_closed: bool
    upper_closed: bool

    def contains(self, phase) -> bool:
        return (phase > self.lower or self.lower_closed and phase == self.lower) and (
            phase < self.upper or self.upper_closed and phase == self.upper)


@dataclass(frozen=True)
class RuleDomain:
    """Analytic domain extracted structurally from a cancellation identity."""

    kind: str
    target: Node
    sectors: tuple[ArgSector, ...] = ()
    alpha: object = None
    beta: object = None
    strip_center: object = None
    nonzero_required: bool = True
    prec: int | None = None
    note: str = ""


def lift_tree(a: Node, x: Node) -> Node:
    """``R(a, x)``; given Defined subtrees, only ``x = 0`` is excluded."""
    return EML(a, EML(EML(a, x), Leaf(0)))


def _is_one(t: Node) -> bool:
    return isinstance(t, Leaf) and t.id == 0


def match_exp(t: Node) -> Node | None:
    """Return ``u`` if ``t`` is syntactically ``eml(u, 1)``."""
    if isinstance(t, EML) and _is_one(t.right):
        return t.left
    return None


def match_lift(t: Node) -> tuple[Node, Node] | None:
    """Return ``(a, x)`` if ``t`` is syntactically ``eml(a, eml(eml(a, x), 1))``."""
    if not isinstance(t, EML):
        return None
    inner = match_exp(t.right)
    if isinstance(inner, EML) and inner.left == t.left:
        return t.left, inner.right
    return None


def match_log_template(t: Node) -> Node | None:
    """Return ``x`` if ``t`` is ``L(x) = R(1, x)``."""
    m = match_lift(t)
    if m is not None and _is_one(m[0]):
        return m[1]
    return None


def has_variables(t: Node) -> bool:
    """True if ``t`` contains any variable leaf (``x``, ``y``, or ``z``)."""
    stack = [t]
    while stack:
        u = stack.pop()
        if isinstance(u, Leaf):
            if u.id in (1, 2, 3):
                return True
        else:
            stack.append(u.left)
            stack.append(u.right)
    return False


def _expand_macros(t: Node) -> Node:
    """Replace macro leaf ``i`` (id 8) with ``C.i_compact_tree()``."""
    memo: dict = {}
    stack = [(t, False)]
    while stack:
        u, ready = stack.pop()
        if id(u) in memo:
            continue
        if isinstance(u, Leaf):
            memo[id(u)] = C.i_compact_tree() if u.id == 8 else u
        elif not ready:
            stack += [(u, True), (u.right, False), (u.left, False)]
        else:
            memo[id(u)] = EML(memo[id(u.left)], memo[id(u.right)])
    return memo[id(t)]


def unwinding_k(im_over_pi) -> int:
    """Exact unwinding integer ``K(z) = ceil((Im(z)/pi - 1) / 2)``."""
    if isinstance(im_over_pi, Rational):
        num = im_over_pi - 1
        # ceil(q / 2) for rational q = a / b with b > 0
        a, b = num.numerator, 2 * num.denominator
        return -((-a) // b)
    from mpmath import ceil as mp_ceil, mpf
    return int(mp_ceil((mpf(im_over_pi) - 1) / 2))


def lift_winding(alpha, phase) -> int:
    """Winding integer ``k`` in ``R(a, x) = Log(x) + 2*pi*i*k`` at ``Arg(x)/pi = phase``."""
    return unwinding_k(alpha - phase)


def lift_phase_ball(a: Node, prec: int = 128):
    """Enclose ``alpha = Im(exp(a)) / pi`` as an Arb ``arb`` ball for constant ``a``."""
    if has_variables(a):
        raise ValueError("lift_phase_ball requires a constant subtree")
    from flint import ctx
    c = Circuit()
    root = c.from_tree(_expand_macros(a))
    old, ctx.prec = ctx.prec, prec
    try:
        vals, _ = c.evaluate_ball(prec)
        ea = vals[root].exp()
        return ea.imag / ea.imag.pi()
    finally:
        ctx.prec = old


def _ball_crosses_half_grid(ball, step_k: int) -> bool:
    """Return True if an uncertain ``arb`` ball straddles an even integer."""
    if ball.rad() == 0:
        return False
    from flint import arb
    lo = int(floor(float(ball.lower()))) - 1
    hi = int(floor(float(ball.upper()))) + 1
    for m in range(lo, hi + 1):
        if m % 2 == 0 and ball.contains(arb(m)):
            return True
    return False


def _equal_lift_sectors_from_balls(aball, bball, prec: int) -> tuple[ArgSector, ...]:
    """Compute ``ArgSector`` union from certified Arb balls, rejecting ambiguous boundary balls."""
    from flint import arb, ctx
    import mpmath as mp
    old, ctx.prec = ctx.prec, prec
    try:
        if (aball - bball).contains(arb(0)):
            raise ValueError("balls overlap; cannot decide ordering between alpha and beta")
        if _ball_crosses_half_grid(aball, 0) or _ball_crosses_half_grid(bball, 0):
            raise ValueError("phase ball straddles an even-integer cut boundary")
        if (aball - bball).abs_lower() <= 0:
            raise ValueError("cannot separate alpha and beta")
        # Even if alpha and beta are ordered, check that max(alpha, beta) - min(alpha, beta)
        # does not straddle 2 (empty vs boundary-point ambiguity).
        diff = abs(aball - bball)
        if diff.contains(arb(2)):
            raise ValueError("phase difference ball straddles 2")
        dps = max(50, int(prec * 0.30103) + 15)
        with mp.workdps(dps):
            alpha = mp.mpf(aball.mid().str(dps, radius=False))
            beta = mp.mpf(bball.mid().str(dps, radius=False))
            return equal_lift_sectors(alpha, beta)
    finally:
        ctx.prec = old


def extract_lift_sectors(lhs: Node, rhs: Node, prec: int = 128, max_prec: int = 1024) -> RuleDomain:
    """Extract certified ``Arg(u)/pi`` equality sectors for ``R(a, u) = R(b, u)``."""
    ml, mr = match_lift(lhs), match_lift(rhs)
    if ml is None or mr is None:
        raise ValueError("both sides must match R(a, u) = eml(a, eml(eml(a, u), 1))")
    a, u1 = ml
    b, u2 = mr
    if u1 != u2:
        raise ValueError("lift target subtrees do not match")
    if a == b:
        return RuleDomain("lift_equal", u1, (ArgSector(-1, 1, False, True),),
                          note="identical lift parameter; holds for all u != 0")
    if has_variables(a) or has_variables(b):
        return RuleDomain("lift_equal_parametric", u1,
                          note="non-constant lift parameters; sector depends on Im(exp(a)), Im(exp(b))")
    p = prec
    last_err = None
    while p <= max_prec:
        aball = lift_phase_ball(a, p)
        bball = lift_phase_ball(b, p)
        try:
            secs = _equal_lift_sectors_from_balls(aball, bball, p)
            import mpmath as mp
            dps = max(50, int(p * 0.30103) + 15)
            with mp.workdps(dps):
                alpha = mp.mpf(aball.mid().str(dps, radius=False))
                beta = mp.mpf(bball.mid().str(dps, radius=False))
            return RuleDomain("lift_equal", u1, secs, alpha=alpha, beta=beta, prec=p,
                              note=f"Arb-certified at {p} bits")
        except ValueError as exc:
            last_err = exc
            p *= 2
    raise ValueError(f"could not certify lift sectors up to {max_prec} bits: {last_err}")


def strip_common_context(lhs: Node, rhs: Node) -> tuple[Node, Node, tuple[str, ...]]:
    """Peel identical outer ``EML`` wrappers to expose the inner differing subtrees."""
    path: list[str] = []
    while isinstance(lhs, EML) and isinstance(rhs, EML):
        if lhs.left == rhs.left and lhs.right != rhs.right:
            path.append("R")
            lhs, rhs = lhs.right, rhs.right
        elif lhs.right == rhs.right and lhs.left != rhs.left:
            path.append("L")
            lhs, rhs = lhs.left, rhs.left
        else:
            break
    return lhs, rhs, tuple(path)


def extract_unwinding_sites(t: Node) -> list[dict]:
    """Collect every ``R(a, u)`` and ``Log(exp(w))`` cancellation site inside ``t``."""
    sites: list[dict] = []
    seen: set[Node] = set()
    stack = [t]
    while stack:
        u = stack.pop()
        if u in seen or isinstance(u, Leaf):
            continue
        seen.add(u)
        m = match_lift(u)
        if m is not None:
            a, inner = m
            w = match_exp(inner)
            if w is not None:
                sites.append({"kind": "lift_exp", "a": a, "arg": w,
                              "guard": "Im(exp(a)) - pi <= Im(w) < Im(exp(a)) + pi"})
            else:
                sites.append({"kind": "lift", "a": a, "arg": inner,
                              "guard": "Arg(arg) in winding window of Im(exp(a))"})
        stack.append(u.left)
        stack.append(u.right)
    return sites


def extract_rule_domain(lhs: Node, rhs: Node, prec: int = 128, max_prec: int = 1024) -> RuleDomain | None:
    """Attempt structural domain extraction for exp/log cancellation schemas,
    including rules wrapped in a shared outer ``EML`` context and nested sites."""
    dom = _extract_direct_domain(lhs, rhs, prec, max_prec)
    if dom is not None:
        return dom
    l_in, r_in, ctx_path = strip_common_context(lhs, rhs)
    if ctx_path:
        dom = _extract_direct_domain(l_in, r_in, prec, max_prec)
        if dom is not None:
            note = (f"under shared context {''.join(ctx_path)}: {dom.note}"
                    if dom.note else f"under shared context {''.join(ctx_path)}")
            return RuleDomain(f"{dom.kind}_nested", dom.target, dom.sectors, dom.alpha,
                              dom.beta, dom.strip_center, dom.nonzero_required, dom.prec, note)
    sites_l = extract_unwinding_sites(lhs)
    sites_r = extract_unwinding_sites(rhs)
    if sites_l or sites_r:
        return RuleDomain("unwinding_sites", lhs, nonzero_required=True,
                          note=f"{len(sites_l)} lhs and {len(sites_r)} rhs cancellation sites")
    return None


def _extract_direct_domain(lhs: Node, rhs: Node, prec: int, max_prec: int) -> RuleDomain | None:
    if match_lift(lhs) is not None and match_lift(rhs) is not None:
        try:
            return extract_lift_sectors(lhs, rhs, prec=prec, max_prec=max_prec)
        except ValueError:
            return None
    # R(a, exp(u)) = u  or symmetric u = R(a, exp(u))
    for side, other in ((lhs, rhs), (rhs, lhs)):
        m = match_lift(side)
        if m is not None:
            a, inner = m
            u = match_exp(inner)
            if u is not None and u == other:
                if has_variables(a):
                    return RuleDomain("lift_exp_cancel_parametric", u, nonzero_required=False,
                                      note="Im(exp(a)) - pi <= Im(u) < Im(exp(a)) + pi")
                aball = lift_phase_ball(a, prec)
                import mpmath as mp
                dps = max(50, int(prec * 0.30103) + 15)
                with mp.workdps(dps):
                    alpha = mp.mpf(aball.mid().str(dps, radius=False))
                return RuleDomain("lift_exp_cancel", u, alpha=alpha, strip_center=alpha,
                                  nonzero_required=False, prec=prec,
                                  note="(alpha - 1)*pi <= Im(u) < (alpha + 1)*pi")
            # exp(R(a, u)) = u
        eu = match_exp(side)
        if eu is not None:
            m2 = match_lift(eu)
            if m2 is not None and m2[1] == other:
                return RuleDomain("exp_lift_cancel", other, nonzero_required=True,
                                  note="global where u != 0 and inner subtrees defined")
    return None


def equal_lift_sectors(alpha, beta) -> tuple[ArgSector, ...]:
    """Equality sectors given ``alpha = Im(exp(a))/pi`` and likewise beta.

    Both inputs must be finite real numbers. The returned union is relative
    to ``x != 0``. Endpoints are analytic expressions in the supplied phases;
    evaluating a transcendental phase numerically does not certify its digits.
    """
    for phase in (alpha, beta):
        # Integers and Fractions are finite without a lossy float cast.
        # mpmath's own predicate also avoids overflow for large finite mpfs.
        if isinstance(phase, Rational):
            continue
        from mpmath import isfinite as mp_isfinite
        try:
            finite = mp_isfinite(phase)
        except (TypeError, ValueError):
            finite = isfinite(phase)
        if not finite:
            raise ValueError("phases must be finite real numbers")
    # Arg(x)/pi spans one period, so each phase needs at most two adjacent
    # winding numbers. Three candidates also cover the exceptional endpoint
    # at Arg(x) = pi without using a floating-point epsilon.
    center = alpha // 2 if isinstance(alpha, Rational) else floor(alpha / 2)
    parts = []
    for k in range(center - 1, center + 2):
        lo, hi = max(alpha, beta) - 1 - 2 * k, min(alpha, beta) + 1 - 2 * k
        lower, upper = max(-1, lo), min(1, hi)
        lc, uc = lo > -1, hi > 1
        if lower < upper or lower == upper and lc and uc:
            parts.append(ArgSector(lower, upper, lc, uc))
    parts.sort(key=lambda s: s.lower)
    merged = []
    for part in parts:
        if merged and merged[-1].upper == part.lower and (
                merged[-1].upper_closed or part.lower_closed):
            prev = merged.pop()
            part = ArgSector(prev.lower, part.upper, prev.lower_closed, part.upper_closed)
        merged.append(part)
    return tuple(merged)
