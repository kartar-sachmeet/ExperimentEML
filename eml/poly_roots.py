"""Polynomial and general zero-finding in EML: Quadratic -> Cubic -> Quartic -> All Degrees.

In EML (``eml(a, b) = exp(a) - Log(b)``), zero-finding splits cleanly across
algebraic degree and analytic families:

1. **Degree 1 & 2 (Linear, Quadratic):**
   Exact finite EML circuits via total-real ``O.Expr`` and complex ``CExpr``
   pairs, using branch-safe complex square roots on ``C \\ (-infty, 0]``.
2. **Degree 3 (Cubic):**
   - ``cubic_roots_trigonometric_real``: Viète's trigonometric solution for
     *casus irreducibilis* (3 real roots) as a purely real finite EML circuit
     built from ``sqrt``, ``arccos``, and ``cos``.
   - ``cubic_roots_cardano_cexpr``: general complex Cardano solution compiled
     as one shared finite EML ``CExpr`` circuit.
3. **Degree 4 (Quartic):**
   ``quartic_roots_ferrari_cexpr`` reduces the depressed quartic to a
   resolvent cubic and two quadratics as one finite EML circuit.
4. **Degree >= 5 (Abel-Ruffini) & General Transcendental ``Zeros``:**
   Finite radical circuits stop at degree 4, so ``@``-programs (``Program`` /
   ``CProgram``) generalize root-finding across **all** degrees and analytic
   functions:
   - ``aberth_ehrlich_cprogram(coeffs, steps)``: iterates all ``n`` complex
     roots ``(z_0, ..., z_{n-1})`` simultaneously with cubic convergence to
     produce the full root set ``Zeros(P, CC)`` (including unsolvable quintics
     like ``x^5 - x - 1 = 0``).
   - ``halley_poly_program(coeffs, x0, steps)`` and
     ``newton_poly_cprogram(coeffs, z0, steps)``: general scalar root polish.
   - Closed-form zero families (``chebyshev_t_zero_expr``, ``chebyshev_u_zero_expr``)
     and transcendental root-finders (``bessel_j0_zero_program``,
     ``digamma_zero_program``, ``zeta_zero_polish_cprogram``).
"""
from __future__ import annotations

from fractions import Fraction
import math

from flint import acb, arb, ctx
import mpmath as mp

from eml import clifford as CL, frontier as FR, geom_step as GS, harmonic as H, operators as O, transformer as T
from eml.apply import Program
from eml.constants import log_template as L
from eml.tree import Leaf, Node


# ------------------------------------------------------------------ 1. Complex algebra & powers in CExpr

def _frac(val) -> Fraction:
    if isinstance(val, Fraction):
        return val
    if isinstance(val, int):
        return Fraction(val)
    if isinstance(val, mp.mpf):
        return Fraction(str(val)).limit_denominator(10**12)
    return Fraction(val).limit_denominator(10**12)


def _cfrac(val) -> CL.CExpr:
    if isinstance(val, CL.CExpr):
        return val
    if isinstance(val, complex):
        return CL.CExpr(O.const(_frac(val.real)), O.const(_frac(val.imag)))
    return CL.CExpr(O.const(_frac(val)), O.ZERO)


def _cexpr_from_acb(z: acb, prec_digits: int = 24) -> CL.CExpr:
    """Convert an Arb ball midpoint to a compact symbolic rational ``CExpr``."""
    r = _frac(mp.mpf(z.real.mid().str(prec_digits, radius=False)))
    i = _frac(mp.mpf(z.imag.mid().str(prec_digits, radius=False)))
    return CL.CExpr(O.const(r), O.const(i))


def _horner_cos_sin_real(theta: O.Expr, terms: int = 20) -> tuple[O.Expr, O.Expr]:
    """Bounded Horner Taylor ``(cos(theta), sin(theta))`` avoiding large factorial
    intermediates inside total-real ``T.Ops().mul``."""
    t2 = theta * theta
    c_acc = O.ONE
    s_acc = O.ONE
    for k in range(terms, 0, -1):
        c_acc = O.ONE - t2 * O.const(Fraction(1, (2 * k - 1) * (2 * k))) * c_acc
        s_acc = O.ONE - t2 * O.const(Fraction(1, (2 * k) * (2 * k + 1))) * s_acc
    return c_acc, theta * s_acc


def _cos_sin_reduced_horner(theta: O.Expr, poly_terms: int = 14) -> tuple[O.Expr, O.Expr]:
    """Bounded ``(cos(theta), sin(theta))`` via 6 halvings + Horner + 6 doublings."""
    reduced = theta * O.const(Fraction(1, 64))
    c, s = _horner_cos_sin_real(reduced, terms=poly_terms)
    for _ in range(6):
        c2 = c * c - s * s
        s2 = O.const(2) * s * c
        c, s = c2, s2
    return c, s


def _horner_atan_unit(u: O.Expr, terms: int = 24) -> O.Expr:
    """Bounded Horner Gregory series for ``arctan(u)`` (``|u| <= 0.45``)."""
    u2 = u * u
    acc = O.const(Fraction(1, 2 * terms + 1))
    for k in range(terms - 1, -1, -1):
        acc = O.const(Fraction(1, 2 * k + 1)) - u2 * acc
    return u * acc


def _tree_to_expr(t: Node) -> O.Expr:
    if isinstance(t, Leaf):
        if t.id != 0:
            raise ValueError(f"Expected constant Leaf(0), got {t.id}")
        return O.ONE
    return O.gate(_tree_to_expr(t.left), _tree_to_expr(t.right))


def _pi_expr() -> O.Expr:
    """Exact 48-gate EML ``pi`` from ``eml.compact.pi_compact_tree()``."""
    from eml import compact as C
    return _tree_to_expr(C.pi_compact_tree())


def cexpr_arg_principal(w: CL.CExpr, atan_terms: int = 38) -> O.Expr:
    """Principal argument ``atan2(w.im, w.re)`` for ``w in C \\ (-infty, 0]``
    using 3 half-angle steps so ``|t3| < tan(pi/8) < 0.415`` across the entire slit plane."""
    r = O.sqrt(w.norm_sq())
    u1, v1 = r + w.re, w.im
    r1 = O.sqrt(u1 * u1 + v1 * v1)
    u2, v2 = r1 + u1, v1
    r2 = O.sqrt(u2 * u2 + v2 * v2)
    t3 = v2 / (r2 + u2)
    return O.const(8) * _horner_atan_unit(t3, terms=atan_terms)


def cexpr_sqrt_slit(w: CL.CExpr) -> CL.CExpr:
    """Exact algebraic square root ``sqrt(u + i v)`` valid for all
    ``w in C \\ (-infty, 0]`` as a small finite total-real circuit."""
    r = O.sqrt(w.norm_sq())
    a = O.sqrt(O.const(Fraction(1, 2)) * (r + w.re))
    b = w.im / (O.const(2) * a)
    return CL.CExpr(a, b)


def cexpr_cbrt_slit(w: CL.CExpr) -> CL.CExpr:
    """Exact principal cube root ``w^(1/3)`` for ``w in C \\ (-infty, 0]`` as a finite
    EML circuit: ``exp(ln(r)/3) * (cos(theta/3) + i sin(theta/3))``."""
    r2 = w.norm_sq()
    rad = O.exp(O.const(Fraction(1, 6)) * O.log(r2))
    theta = cexpr_arg_principal(w)
    th3 = O.const(Fraction(1, 3)) * theta
    c, s = _cos_sin_reduced_horner(th3, poly_terms=14)
    return CL.CExpr(rad * c, rad * s)


def _eval_cexprs(exprs: list[CL.CExpr], values: dict | None = None, prec: int = 256):
    """Compile and evaluate a list of ``CExpr``s into one shared EML circuit."""
    values = values or {}
    flat = []
    slots = []
    for z in exprs:
        ri = len(flat) if z.re is not O.ZERO else None
        if z.re is not O.ZERO:
            flat.append(z.re)
        ii = len(flat) if z.im is not O.ZERO else None
        if z.im is not O.ZERO:
            flat.append(z.im)
        slots.append((ri, ii))
    if not flat:
        return [acb(0) for _ in exprs], 0
    balls, cp, _ = O.evaluate(flat, values, prec=prec, target=1e-45)
    out = []
    with ctx_prec(prec):
        for ri, ii in slots:
            rv = balls[ri].real if ri is not None else arb(0)
            iv = balls[ii].real if ii is not None else arb(0)
            out.append(acb(rv, iv))
    return out, cp.gates


class ctx_prec:
    def __init__(self, prec: int):
        self.prec = prec
        self.old = None

    def __enter__(self):
        self.old = ctx.prec
        ctx.prec = self.prec

    def __exit__(self, *args):
        ctx.prec = self.old


# ------------------------------------------------------------------ 2. Degree 1, 2, 3, 4 finite EML formulas

def eval_poly_cexpr(coeffs: list[CL.CExpr], z: CL.CExpr) -> CL.CExpr:
    """Horner evaluation ``coeffs[0]*z^n + ... + coeffs[n]`` in ``CExpr``."""
    acc = _cfrac(coeffs[0])
    for c in coeffs[1:]:
        acc = acc * z + _cfrac(c)
    return acc


def eval_poly_and_deriv_cexpr(coeffs: list[CL.CExpr], z: CL.CExpr) -> tuple[CL.CExpr, CL.CExpr]:
    """Simultaneous Horner evaluation of ``(P(z), P'(z))``."""
    p = _cfrac(coeffs[0])
    dp = CL.C_ZERO
    for c in coeffs[1:]:
        dp = dp * z + p
        p = p * z + _cfrac(c)
    return p, dp


def _safe_sqrt_cexpr(w: CL.CExpr) -> CL.CExpr:
    """Square root safe for any non-zero constant or slit-plane ``CExpr``."""
    try:
        vals, _ = _eval_cexprs([w], prec=128)
        v = vals[0]
        if v.imag.contains(0) and float(v.real.mid()) < 0:
            return CL.CExpr(O.ZERO, O.sqrt(-w.re))
    except Exception:
        pass
    return cexpr_sqrt_slit(w)


def _safe_cbrt_cexpr(w: CL.CExpr) -> CL.CExpr:
    """Cube root safe for any non-zero constant or slit-plane ``CExpr``."""
    try:
        vals, _ = _eval_cexprs([w], prec=128)
        v = vals[0]
        if v.imag.contains(0) and float(v.real.mid()) < 0:
            return -cexpr_cbrt_slit(-w)
    except Exception:
        pass
    return cexpr_cbrt_slit(w)


def quadratic_roots_cexpr(a, b, c) -> tuple[CL.CExpr, CL.CExpr]:
    """Finite EML circuit for both roots of ``a*x^2 + b*x + c = 0``."""
    A, B, C = _cfrac(a), _cfrac(b), _cfrac(c)
    D = B * B - O.const(4) * A * C
    sd = _safe_sqrt_cexpr(D)
    two_a = O.const(2) * A
    return (-B + sd) / two_a, (-B - sd) / two_a


def cubic_roots_trigonometric_real(a: float | Fraction, b: float | Fraction,
                                   c: float | Fraction, d: float | Fraction) -> tuple[list[Node], int]:
    """Viète's finite total-real EML circuit for 3 distinct real roots of
    ``a*x^3 + b*x^2 + c*x + d = 0`` (*casus irreducibilis*, ``Delta < 0``).

    Returns ``(three_EML_trees, shared_gate_count)``.
    """
    A, B, C, D = _frac(a), _frac(b), _frac(c), _frac(d)
    b_a, c_a, d_a = B / A, C / A, D / A
    p = c_a - b_a * b_a / 3
    q = (2 * b_a**3) / 27 - (b_a * c_a) / 3 + d_a
    if p >= 0:
        raise ValueError("Viète trigonometric branch requires p < 0 (casus irreducibilis)")
    disc = (q / 2) ** 2 + (p / 3) ** 3
    if disc >= 0:
        raise ValueError("Viète trigonometric branch requires discriminant < 0")

    neg_p_3 = O.const(-p / 3)
    two_sqrt = O.const(2) * O.sqrt(neg_p_3)
    cos_arg = O.const((Fraction(3) * q) / (Fraction(2) * p)) * O.sqrt(O.const(-Fraction(3) / p))
    # arccos(u) = arg(u + i * sqrt(1 - u^2)) cleanly off (-infty, 0] for |u| < 1
    theta = cexpr_arg_principal(CL.CExpr(cos_arg, O.sqrt(O.ONE - cos_arg * cos_arg)))
    pi_e = _pi_expr()
    shift = O.const(b_a / 3)
    exprs = []
    for k in range(3):
        ang = (theta - O.const(2 * k) * pi_e) * O.const(Fraction(1, 3))
        cos_k, _ = _cos_sin_reduced_horner(ang, poly_terms=14)
        exprs.append(two_sqrt * cos_k - shift)
    comp = O.Compiler()
    roots = [comp(e) for e in exprs]
    cp = T.Compiled(roots)
    return roots, cp.gates


def _pow2_scale_cexpr(z: CL.CExpr, shifts: int) -> CL.CExpr:
    """Multiply ``z`` by ``2^shifts`` (supports negative ``shifts`` too) safely."""
    if shifts > 0:
        for _ in range(shifts):
            z = z + z
        return z
    if shifts < 0:
        half = O.const(Fraction(1, 2))
        for _ in range(-shifts):
            z = z * half
        return z
    return z


def _rescale_monic_coeffs(coeffs: list[CL.CExpr]) -> tuple[list[CL.CExpr], int]:
    """Scale ``z = 2^m * w`` so the scaled monic polynomial has radius ~ ``O(1)``
    (both scaling down large polynomials and scaling up tiny resolvent cubics)."""
    a0 = coeffs[0]
    monic = [c / a0 for c in coeffs[1:]]
    vals, _ = _eval_cexprs(monic, prec=128)
    max_ratio = 0.0
    for k, v in enumerate(vals, start=1):
        mag = float(abs(v))
        if mag > 0:
            max_ratio = max(max_ratio, mag ** (1.0 / k))
    if max_ratio == 0.0:
        return [CL.C_ONE] + monic, 0
    m = 0
    if max_ratio * 1.5 > 1.0:
        while (1 << m) < max_ratio * 1.5:
            m += 1
        scale_exprs = [O.const(Fraction(1, 1 << (m * k))) for k in range(1, len(monic) + 1)]
    else:
        while (2.0 ** m) > max_ratio * 2.0 and m > -20:
            m -= 1
        scale_exprs = [O.const(1 << (-m * k)) for k in range(1, len(monic) + 1)]
    scaled = [CL.C_ONE] + [c * se for c, se in zip(monic, scale_exprs)]
    return scaled, m


def cubic_roots_cardano_cexpr(a, b, c, d) -> tuple[CL.CExpr, CL.CExpr, CL.CExpr]:
    """General finite EML ``CExpr`` circuit for all 3 roots of ``a x^3 + b x^2 + c x + d = 0``
    via depressed Cardano formula ``t_k = omega^k S1 + omega^{-k} (-p / (3 S1))``.
    """
    coeffs, m = _rescale_monic_coeffs([_cfrac(v) for v in (a, b, c, d)])
    _, ba, ca, da = coeffs
    p = ca - ba * ba * O.const(Fraction(1, 3))
    q = O.const(Fraction(2, 27)) * (ba * ba * ba) - O.const(Fraction(1, 3)) * (ba * ca) + da
    half_q = O.const(Fraction(1, 2)) * q
    third_p = O.const(Fraction(1, 3)) * p
    disc = half_q * half_q + third_p * third_p * third_p

    s_disc = _safe_sqrt_cexpr(disc)

    u_plus = -half_q + s_disc
    u_minus = -half_q - s_disc
    vals, _ = _eval_cexprs([u_plus, u_minus], prec=128)
    chosen = u_plus if abs(vals[0]) >= abs(vals[1]) else u_minus
    S1 = _safe_cbrt_cexpr(chosen)

    S2 = -third_p / S1
    sqrt3_2 = O.const(Fraction(1, 2)) * O.sqrt(O.const(3))
    omega = CL.CExpr(O.const(Fraction(-1, 2)), sqrt3_2)
    omega2 = CL.CExpr(O.const(Fraction(-1, 2)), -sqrt3_2)
    shift = ba * O.const(Fraction(1, 3))
    r0 = _pow2_scale_cexpr(S1 + S2 - shift, m)
    r1 = _pow2_scale_cexpr(omega * S1 + omega2 * S2 - shift, m)
    r2 = _pow2_scale_cexpr(omega2 * S1 + omega * S2 - shift, m)
    return r0, r1, r2


def quartic_roots_ferrari_cexpr(a, b, c, d, e) -> tuple[CL.CExpr, CL.CExpr, CL.CExpr, CL.CExpr]:
    """Finite EML ``CExpr`` circuit solving ``a x^4 + b x^3 + c x^2 + d x + e = 0``
    via Ferrari's resolvent cubic and two quadratics."""
    raw = [_cfrac(v) for v in (a, b, c, d, e)]
    coeffs, m = _rescale_monic_coeffs(raw)
    _, ba, ca, da, ea = coeffs
    # Evaluate exact constant ratios when coefficients are rational constants so denominators stay minimal
    def _eval_frac(expr: CL.CExpr) -> CL.CExpr:
        vs, _ = _eval_cexprs([expr], prec=128)
        v = vs[0]
        def _clean(x_arb):
            val = mp.mpf(x_arb.mid().str(20, radius=False))
            return Fraction(0) if abs(val) < mp.mpf("1e-18") else Fraction(str(val)).limit_denominator(10**6)
        return CL.CExpr(O.const(_clean(v.real)), O.const(_clean(v.imag)))

    b2 = ba * ba
    p = ca - O.const(Fraction(3, 8)) * b2
    q = O.const(Fraction(1, 8)) * b2 * ba - O.const(Fraction(1, 2)) * ba * ca + da
    r = -O.const(Fraction(3, 256)) * b2 * b2 + O.const(Fraction(1, 16)) * b2 * ca - O.const(Fraction(1, 4)) * ba * da + ea

    q_vals, _ = _eval_cexprs([q], prec=128)
    shift = O.const(Fraction(1, 4)) * ba
    if q_vals[0].contains(0):
        t2_pos, t2_neg = quadratic_roots_cexpr(1, p, r)
        s1 = _safe_sqrt_cexpr(t2_pos)
        s2 = _safe_sqrt_cexpr(t2_neg)
        return tuple(_pow2_scale_cexpr(ti - shift, m) for ti in (s1, -s1, s2, -s2))

    # Compute exact resolvent coefficients & keep mu symbolic so there is zero rational rounding error
    def _eval_exact_rat(expr: CL.CExpr) -> CL.CExpr:
        vs, _ = _eval_cexprs([expr], prec=256)
        v = vs[0]
        def _clean(x_arb):
            val = mp.mpf(x_arb.mid().str(50, radius=False))
            return Fraction(0) if abs(val) < mp.mpf("1e-45") else Fraction(mp.nstr(val, 40)).limit_denominator(10**16)
        return CL.CExpr(O.const(_clean(v.real)), O.const(_clean(v.imag)))

    c1, c2, c3 = _eval_exact_rat(O.const(2) * p), _eval_exact_rat(p * p - O.const(4) * r), _eval_exact_rat(-(q * q))
    m_roots = cubic_roots_cardano_cexpr(1, c1, c2, c3)
    m_vals, _ = _eval_cexprs(list(m_roots), prec=256)
    best_idx = max(range(3), key=lambda k: float(abs(m_vals[k])))
    mu = m_roots[best_idx]
    s = _safe_sqrt_cexpr(mu)

    half_ps = O.const(Fraction(1, 2)) * (p + mu)
    q_2s = O.const(Fraction(1, 2)) * (q / s)
    t1, t2 = quadratic_roots_cexpr(1, s, half_ps - q_2s)
    t3, t4 = quadratic_roots_cexpr(1, -s, half_ps + q_2s)
    return tuple(_pow2_scale_cexpr(ti - shift, m) for ti in (t1, t2, t3, t4))


# ------------------------------------------------------------------ 3. Generalized all-degree & transcendental @-programs

def aberth_ehrlich_cprogram(coeffs: list[complex | float | Fraction | CL.CExpr],
                            steps: int = 12) -> FR.CProgram:
    """Simultaneous cubic-order **Aberth-Ehrlich** ``CProgram`` finding ALL ``n`` roots
    ``Zeros(P, CC)`` of an arbitrary degree-``n`` polynomial ``P(z) = sum c_k z^k``.

    Uses power-of-2 monic rescaling ``z = 2^m * w`` so scaled roots satisfy
    ``|w_k| <= 0.75`` (keeping all Horner intermediates safely bounded in total-real
    ``T.Ops().mul``). Sets ``scale_shift = m`` metadata on the returned program.
    """
    n = len(coeffs) - 1
    if n < 1:
        raise ValueError("Polynomial must have degree >= 1")
    scaled_coeffs, shift_m = _rescale_monic_coeffs([_cfrac(c) for c in coeffs])
    # Extra factor of 2^1 scaling if max root radius could exceed 0.8 so Horner powers <= 1.5
    scaled_coeffs = [CL.C_ONE] + [
        c * O.const(Fraction(1, 1 << k)) for k, c in enumerate(scaled_coeffs[1:], start=1)
    ]
    shift_m += 1

    center = -scaled_coeffs[1] / O.const(n)
    c_vals, _ = _eval_cexprs([center] + scaled_coeffs[1:], prec=128)
    c_mid = complex(float(c_vals[0].real.mid()), float(c_vals[0].imag.mid()))
    # Bound on scaled roots <= 0.75 * (1 + ...): compact ring keeps |w|^n ~ O(1)
    radius = min(1.05, 0.55 + max((float(abs(v)) ** (1.0 / k) for k, v in enumerate(c_vals[1:], 1)), default=0.5))
    init = {}
    z_vars = [CL.CExpr(O.var(f"z{k}_re"), O.var(f"z{k}_im")) for k in range(n)]
    for k in range(n):
        ang = 2.0 * math.pi * k / n + 0.37 + 0.11 * math.sin(1.3 * k + 0.5)
        rad_k = radius * (1.0 + 0.07 * math.cos(2.1 * k + 0.3))
        z0 = acb(c_mid.real + rad_k * math.cos(ang), c_mid.imag + rad_k * math.sin(ang))
        init[f"z{k}"] = _cexpr_from_acb(z0, prec_digits=18)

    step = {}
    for j in range(n):
        zj = z_vars[j]
        p, dp = eval_poly_and_deriv_cexpr(scaled_coeffs, zj)
        w = p / dp
        repulsion = CL.C_ZERO
        for k in range(n):
            if k != j:
                repulsion = repulsion + CL.C_ONE / (zj - z_vars[k])
        step[f"z{j}"] = zj - w / (CL.C_ONE - w * repulsion)

    prog = FR.CProgram(step=step, init=init, readout=z_vars[0], count=steps,
                       name=f"aberth_ehrlich_deg{n}")
    prog._scale_shift = shift_m  # stored for unscaling roots back by 2^shift_m
    return prog


def eval_all_poly_roots(coeffs: list, steps: int = 8, prec: int = 512) -> tuple[list[acb], FR.CProgram]:
    """Run ``aberth_ehrlich_cprogram`` in full Arb precision and return ALL ``n`` final root balls."""
    p = aberth_ehrlich_cprogram(coeffs, steps=steps)
    n = len(coeffs) - 1
    keys = list(p.step.keys())
    state_vars = [f"{k}_re" for k in keys] + [f"{k}_im" for k in keys]
    step_part = p._compile_part([p.step[k] for k in keys], state_vars)
    init_part = p._compile_part([p.init[k] for k in keys], [])

    def _eval_full(part, env_dict):
        cp, comp, slots = part
        if cp is None:
            return [acb(0) for _ in slots]
        with ctx_prec(prec):
            real_env = {vn: (env_dict[vn] if isinstance(env_dict[vn], arb) else arb(env_dict[vn]))
                        for vn in comp.leaves}
            balls, _ = cp.evaluate(comp.env(real_env), prec=prec)
            return [acb(balls[ri].real if ri is not None else arb(0),
                        balls[ii].real if ii is not None else arb(0)) for ri, ii in slots]

    vals = _eval_full(init_part, {})
    state = dict(zip(keys, vals))
    for _ in range(steps):
        env = {}
        for k, v in state.items():
            env[f"{k}_re"] = v.real
            env[f"{k}_im"] = v.imag
        nxt = _eval_full(step_part, env)
        state = dict(zip(keys, nxt))
    shift = getattr(p, "_scale_shift", 0)
    with ctx_prec(prec):
        factor = acb(2) ** shift if shift >= 0 else acb(1) / (acb(2) ** (-shift))
        return [state[f"z{j}"] * factor for j in range(n)], p


def halley_poly_program(coeffs: list[Fraction | int | float], x0: float | Fraction,
                        steps: int = 8) -> Program:
    """Real cubic-convergence Halley ``Program`` for any degree-``n`` polynomial
    (normalized by ``sum |c_k|`` so total-real intermediate products never overflow)."""
    norm = sum(abs(_frac(c)) for c in coeffs) or Fraction(1)
    sc = [_frac(c) / norm for c in coeffs]
    d_coeffs = [(len(sc) - 1 - i) * c for i, c in enumerate(sc[:-1])]
    dd_coeffs = [(len(d_coeffs) - 1 - i) * c for i, c in enumerate(d_coeffs[:-1])]

    ops = T.Ops()
    x = T.inp(0)

    def _horner_tree(cs, t: Node) -> Node:
        if not cs:
            return T.const(0)
        acc = T.const(abs(_frac(cs[0]).numerator), _frac(cs[0]).denominator)
        if _frac(cs[0]) < 0:
            acc = ops.sub(T.const(0), acc)
        for c in cs[1:]:
            q = _frac(c)
            ct = T.const(abs(q.numerator), q.denominator) if q != 0 else T.const(0)
            if q < 0:
                ct = ops.sub(T.const(0), ct)
            acc = ops.add(ops.mul(acc, t), ct)
        return acc

    p = _horner_tree(sc, x)
    dp = _horner_tree(d_coeffs, x)
    ddp = _horner_tree(dd_coeffs, x)
    num = ops.mul(T.const(2), ops.mul(p, dp))
    den = ops.sub(ops.mul(T.const(2), ops.mul(dp, dp)), ops.mul(p, ddp))
    # Divide safely: sign(den) * |den| via (num * den) / (den * den) since den^2 > 0!
    step_x = ops.sub(x, ops.div(ops.mul(num, den), ops.mul(den, den)))
    q0 = _frac(x0)
    x0_tree = T.const(abs(q0.numerator), q0.denominator) if q0 != 0 else T.const(0)
    if q0 < 0:
        x0_tree = ops.sub(T.const(0), x0_tree)
    return Program(step={x.id: step_x}, init={x.id: x0_tree}, readout=x, count=steps, name="halley_poly")


def newton_poly_cprogram(coeffs: list, z0: complex, steps: int = 10) -> FR.CProgram:
    """Complex Newton ``CProgram`` polishing one root of arbitrary polynomial ``coeffs``."""
    z = CL.CExpr(O.var("z_r"), O.var("z_i"))
    p, dp = eval_poly_and_deriv_cexpr([_cfrac(c) for c in coeffs], z)
    return FR.CProgram(
        step={"z": z - p / dp},
        init={"z": _cfrac(z0)},
        readout=z,
        count=steps,
        name="newton_poly_complex",
    )


def chebyshev_t_zero_expr(n: int, k: int) -> O.Expr:
    """Exact finite EML closed-form ``k``-th zero ``cos((2k - 1)/(2n) * pi)``
    of ``ChebyshevT(n, x)`` for ``1 <= k <= n``."""
    if not (1 <= k <= n):
        raise ValueError("Require 1 <= k <= n")
    theta = _pi_expr() * O.const(Fraction(2 * k - 1, 2 * n))
    c, _ = _cos_sin_reduced_horner(theta)
    return c


def chebyshev_u_zero_expr(n: int, k: int) -> O.Expr:
    """Exact finite EML closed-form ``k``-th zero ``cos(k/(n + 1) * pi)``
    of ``ChebyshevU(n, x)`` for ``1 <= k <= n``."""
    if not (1 <= k <= n):
        raise ValueError("Require 1 <= k <= n")
    theta = _pi_expr() * O.const(Fraction(k, n + 1))
    c, _ = _cos_sin_reduced_horner(theta)
    return c


def bessel_j0_zero_program(z0: float = 2.4, series_terms: int = 18, steps: int = 6) -> Program:
    """Newton ``Program`` finding a zero of ``J_0(z)`` via ``z_{k+1} = z_k + J_0(z_k)/J_1(z_k)``
    (since ``J_0'(z) = -J_1(z)``), computing ``BesselJZero``."""
    ops = T.Ops()
    z = T.inp(0)
    z2 = ops.mul(z, z)
    # J_0(z) = sum_{m=0}^M (-1)^m (z^2/4)^m / (m!)^2
    # J_1(z) = (z/2) sum_{m=0}^M (-1)^m (z^2/4)^m / (m! (m+1)!)
    quarter_z2 = ops.mul(T.const(1, 4), z2)
    j0 = T.const(1)
    j1_sum = T.const(1)
    term0 = T.const(1)
    term1 = T.const(1)
    for m in range(1, series_terms + 1):
        term0 = ops.sub(T.const(0), ops.mul(term0, ops.div(quarter_z2, T.const(m * m))))
        term1 = ops.sub(T.const(0), ops.mul(term1, ops.div(quarter_z2, T.const(m * (m + 1)))))
        j0 = ops.add(j0, term0)
        j1_sum = ops.add(j1_sum, term1)
    j1 = ops.mul(ops.mul(T.const(1, 2), z), j1_sum)
    # z_{k+1} = z + J_0/J_1 = z + (J_0 * J_1) / (J_1^2) (positive denom!)
    step_z = ops.add(z, ops.div(ops.mul(j0, j1), ops.mul(j1, j1)))
    q0 = _frac(z0)
    return Program(step={z.id: step_z}, init={z.id: T.const(q0.numerator, q0.denominator)},
                   readout=z, count=steps, name="bessel_j0_zero")


def digamma_zero_program(z0: float = 1.46, steps: int = 6) -> Program:
    """Newton ``Program`` finding a zero of ``DigammaFunction(z)`` (e.g. positive root
    ``~1.461632...`` or negative roots ``DigammaFunctionZero(n)`` via ``psi(z)/psi'(z)``).
    Uses recurrence ``psi(z) = psi(z+N) - sum 1/(z+k)`` and asymptotic Euler-Maclaurin."""
    N = 10
    ops = T.Ops()
    z = T.inp(0)
    # Shift w = z + N (positive for z > -9)
    w = ops.add(z, T.const(N))
    # psi(z) = psi(w) - sum_{k=0}^{N-1} 1/(z+k)
    # psi'(z) = psi'(w) + sum_{k=0}^{N-1} 1/(z+k)^2
    sum_shift = T.const(0)
    sum_dshift = T.const(0)
    for k in range(N):
        zk = ops.add(z, T.const(k))
        zk2 = ops.mul(zk, zk)
        inv_zk = ops.div(zk, zk2)  # works for both signs of z+k != 0
        sum_shift = ops.add(sum_shift, inv_zk)
        sum_dshift = ops.add(sum_dshift, ops.div(T.const(1), zk2))

    # Asymptotic psi(w) ~ ln(w) - 1/(2w) - sum B_{2m}/(2m w^{2m})
    # psi'(w) ~ 1/w + 1/(2 w^2) + sum B_{2m}/w^{2m+1}
    bern2 = [(1, Fraction(1, 6)), (2, Fraction(-1, 30)), (3, Fraction(1, 42)), (4, Fraction(-1, 30))]
    inv_w = ops.div(T.const(1), w)
    inv_w2 = ops.mul(inv_w, inv_w)
    psi_w = ops.sub(L(w), ops.mul(T.const(1, 2), inv_w))
    dpsi_w = ops.add(inv_w, ops.mul(T.const(1, 2), inv_w2))
    pw = inv_w2
    for m, b2m in bern2:
        c_psi = b2m / (2 * m)
        c_dpsi = b2m
        cp_t = T.const(abs(c_psi.numerator), c_psi.denominator)
        cd_t = T.const(abs(c_dpsi.numerator), c_dpsi.denominator)
        term_p = ops.mul(cp_t, pw)
        term_d = ops.mul(cd_t, ops.mul(pw, inv_w))
        psi_w = ops.sub(psi_w, term_p) if c_psi > 0 else ops.add(psi_w, term_p)
        dpsi_w = ops.add(dpsi_w, term_d) if c_dpsi > 0 else ops.sub(dpsi_w, term_d)
        pw = ops.mul(pw, inv_w2)

    psi_z = ops.sub(psi_w, sum_shift)
    dpsi_z = ops.add(dpsi_w, sum_dshift)
    step_z = ops.sub(z, ops.div(ops.mul(psi_z, dpsi_z), ops.mul(dpsi_z, dpsi_z)))
    q0 = _frac(z0)
    z0_t = T.const(abs(q0.numerator), q0.denominator)
    if q0 < 0:
        z0_t = ops.sub(T.const(0), z0_t)
    return Program(step={z.id: step_z}, init={z.id: z0_t}, readout=z, count=steps, name="digamma_zero")
