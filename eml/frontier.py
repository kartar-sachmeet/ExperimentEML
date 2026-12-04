"""Pushing the EML mathematical frontier: zero-safe complex ``CProgram`` and remaining
special functions / modular forms.

1. **``CProgram`` (Complex zero-safe ``@``-program evaluator):**
   Iterates a symbolic ``CExpr`` state (pairs of total-real ``O.Expr``s from
   ``eml.clifford``, exact through ``0``) compiled once into an Arb ``Circuit``:
   - ``zeta_complex_program(terms=32)``: Borwein's geometric-convergence ``zeta(s)``
     for arbitrary complex ``s != 1``, verified at the first Riemann zero
     ``s = 1/2 + 14.13472514... i``;
   - ``jacobi_theta_complex_program(kind, terms=10)``: full complex
     ``theta_1, theta_2, theta_3, theta_4(z, tau)`` for ``Im(tau) > 0``;
   - ``eisenstein_e_program(weight, terms=24)``: modular Eisenstein series
     ``E_4(tau)``, ``E_6(tau)``;
   - ``modular_lambda_value`` / ``modular_j_value``: modular ``lambda(tau)``
     and Klein ``j(tau)`` via ``CProgram`` circuits;
   - ``dedekind_eta_complex_program(terms=12)``: complex ``eta(tau)``.

2. **Remaining Carlson integrals & special functions (total-real ``Program``):**
   - ``carlson_rd_program(steps=8)``, ``carlson_rg_program(steps=8)``,
     ``carlson_rj_program(steps=8)`` (completing all five Carlson integrals);
   - ``const_catalan_program(terms=48)`` (Catalan's constant ``G``);
   - ``hurwitz_zeta_program(shift_steps=18, bernoulli_terms=8)``;
   - ``hypergeometric_2f1_program(terms=32)``;
   - ``bessel_i_program(order=0, terms=20)``.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import factorial

from flint import acb, arb, ctx

from eml import clifford as CL, compact as C, geom_step as GS, ladder as LD, operators as O, transformer as T
from eml.apply import Program
from eml.constants import log_template as L
from eml.tree import Leaf, Node

ONE = Leaf(0)
PARAM_X = T.inp(10)
PARAM_Y = T.inp(11)
PARAM_Z = T.inp(12)
PARAM_P = T.inp(13)


# ------------------------------------------------------------------ 1. CProgram (zero-safe complex @-programs)

def cexpr_cos_sin_real(theta: O.Expr, terms: int = 20) -> tuple[O.Expr, O.Expr]:
    """Real ``(cos(theta), sin(theta))`` as pure total-real ``O.Expr`` via binary-split
    Taylor series (exact at ``theta = 0``, zero branch cuts!).
    """
    t2 = theta * theta
    cos_t = GS.binary_split_series(O.ONE, lambda k: (-t2, O.const((2 * k - 1) * (2 * k))), terms)
    sin_t = GS.binary_split_series(theta, lambda k: (-t2, O.const((2 * k) * (2 * k + 1))), terms)
    return cos_t, sin_t


def _cexpr_cos_sin_reduced(theta: O.Expr, poly_terms: int = 16) -> tuple[O.Expr, O.Expr]:
    """``(cos(theta), sin(theta))`` for real ``|theta| <= 80`` using 6 angle halvings
    (``theta/64`` -> 16-term series -> 6 double-angle steps) to > 50 digits."""
    reduced = theta / O.const(64)
    c, s = cexpr_cos_sin_real(reduced, terms=poly_terms)
    for _ in range(6):
        c2 = c * c - s * s
        s2 = O.const(2) * s * c
        c, s = c2, s2
    return c, s


def cexpr_exp_complex(z: CL.CExpr, trig_terms: int = 16) -> CL.CExpr:
    """``exp(re + i*im)`` as zero-safe ``CExpr`` (for ``|im| <= 20``)."""
    er = O.exp(z.re)
    if z.im is O.ZERO:
        return CL.CExpr(er, O.ZERO)
    c, s = _cexpr_cos_sin_reduced(z.im, poly_terms=trig_terms)
    return CL.CExpr(er * c, er * s)


def cexpr_cos_complex(z: CL.CExpr, trig_terms: int = 16) -> CL.CExpr:
    """``cos(re + i*im) = cos(re)*cosh(im) - i*sin(re)*sinh(im)`` as zero-safe ``CExpr``."""
    c, s = _cexpr_cos_sin_reduced(z.re, poly_terms=trig_terms)
    if z.im is O.ZERO:
        return CL.CExpr(c, O.ZERO)
    return CL.CExpr(c * CL.cosh_expr(z.im), -(s * CL.sinh_expr(z.im)))


def cexpr_sin_complex(z: CL.CExpr, trig_terms: int = 16) -> CL.CExpr:
    """``sin(re + i*im) = sin(re)*cosh(im) + i*cos(re)*sinh(im)`` as zero-safe ``CExpr``."""
    c, s = _cexpr_cos_sin_reduced(z.re, poly_terms=trig_terms)
    if z.im is O.ZERO:
        return CL.CExpr(s, O.ZERO)
    return CL.CExpr(s * CL.cosh_expr(z.im), c * CL.sinh_expr(z.im))


@dataclass
class CProgram:
    """Complex zero-safe ``@``-program iterating ``CExpr`` state variables via Arb ``Circuit``s.

    Each state slot ``name`` holds a ``CExpr`` updated synchronously in total-real
    EML arithmetic (exact through ``0``).
    """
    step: dict[str, CL.CExpr]
    init: dict[str, CL.CExpr]
    readout: CL.CExpr
    count: int
    params: tuple[str, ...] = ()
    name: str = ""

    def _compile_part(self, cexprs: list[CL.CExpr], var_names: list[str]):
        comp = O.Compiler()
        for vn in var_names:
            comp.leaf(vn)
        roots = []
        slots = []
        for z in cexprs:
            ri = comp(z.re) if z.re is not O.ZERO else None
            ii = comp(z.im) if z.im is not O.ZERO else None
            r_idx = len(roots) if ri is not None else None
            if ri is not None:
                roots.append(ri)
            i_idx = len(roots) if ii is not None else None
            if ii is not None:
                roots.append(ii)
            slots.append((r_idx, i_idx))
        cp = T.Compiled(roots) if roots else None
        return cp, comp, slots

    def _eval_part(self, part, env: dict[str, complex], prec: int) -> list[acb]:
        import mpmath as mp
        cp, comp, slots = part
        if cp is None:
            return [acb(0) for _ in slots]
        nd = int(prec / 3.32) + 20
        real_env = {}
        with mp.workdps(nd):
            for vn in comp.leaves:
                val = env[vn]
                if isinstance(val, arb):
                    real_env[vn] = mp.mpf(val.mid().str(nd, radius=False))
                else:
                    real_env[vn] = val.real if hasattr(val, "real") else val
            balls, _ = cp.evaluate(comp.env(real_env), prec=prec)
        out = []
        for ri, ii in slots:
            re_part = balls[ri].real if ri is not None else arb(0)
            im_part = balls[ii].real if ii is not None else arb(0)
            out.append(acb(re_part, im_part))
        return out

    def description_gates(self) -> int:
        keys = list(self.step)
        all_exprs = [self.step[k] for k in keys] + [self.init[k] for k in keys] + [self.readout]
        all_vars = [f"{k}_re" for k in keys] + [f"{k}_im" for k in keys] + [f"{p}_re" for p in self.params] + [f"{p}_im" for p in self.params]
        cp, _, _ = self._compile_part(all_exprs, all_vars)
        return cp.gates if cp is not None else 0

    def run(self, param_vals: dict[str, complex], prec: int = 512) -> acb:
        keys = list(self.step)
        state_vars = [f"{k}_re" for k in keys] + [f"{k}_im" for k in keys]
        param_vars = [f"{p}_re" for p in self.params] + [f"{p}_im" for p in self.params]
        all_vars = param_vars + state_vars

        init_part = self._compile_part([self.init[k] for k in keys], param_vars)
        step_part = self._compile_part([self.step[k] for k in keys], all_vars)
        read_part = self._compile_part([self.readout], all_vars)

        p_env: dict[str, object] = {}
        for p in self.params:
            v = param_vals[p]
            p_env[f"{p}_re"] = v.real if hasattr(v, "real") else v
            p_env[f"{p}_im"] = v.imag if hasattr(v, "imag") else 0

        old, ctx.prec = ctx.prec, prec
        try:
            st_vals = self._eval_part(init_part, p_env, prec)
            env = dict(p_env)
            for _ in range(self.count):
                for k, v in zip(keys, st_vals):
                    env[f"{k}_re"] = v.real
                    env[f"{k}_im"] = v.imag
                st_vals = self._eval_part(step_part, env, prec)
            for k, v in zip(keys, st_vals):
                env[f"{k}_re"] = v.real
                env[f"{k}_im"] = v.imag
            return self._eval_part(read_part, env, prec)[0]
        finally:
            ctx.prec = old


def _cvar(name: str) -> CL.CExpr:
    return CL.CExpr(O.var(f"{name}_re"), O.var(f"{name}_im"))


def _pi_expr() -> O.Expr:
    return O.from_tree(C.pi_compact_tree())


def zeta_complex_program(terms: int = 36) -> CProgram:
    """Complex Borwein ``zeta(s)`` for any ``s != 1`` (including critical line ``1/2 + i*t``)."""
    n = terms
    t = Fraction(1)
    d_val = t
    for i in range(1, n + 1):
        t = t * Fraction(2 * (n + i - 1) * (n - i + 1), i * (2 * i - 1))
        d_val += t
    dn = int(d_val)

    s = _cvar("s")
    sum1 = _cvar("sum1")
    sumd = _cvar("sumd")
    # Real loop registers stored in .re (im = O.ZERO)
    k_reg = CL.CExpr(O.var("k_re"), O.ZERO)
    sgn_reg = CL.CExpr(O.var("sgn_re"), O.ZERO)
    d_reg = CL.CExpr(O.var("d_re"), O.ZERO)
    t_reg = CL.CExpr(O.var("t_re"), O.ZERO)

    k = k_reg.re
    k1 = k + O.ONE
    # (k+1)^{-s} = exp(-s * ln(k+1)); ln(k+1) is real!
    ln_k1 = O.log(k1)
    k_pow_neg_s = cexpr_exp_complex(CL.CExpr(-s.re * ln_k1, -s.im * ln_k1))
    term1 = CL.CExpr(sgn_reg.re * k_pow_neg_s.re, sgn_reg.re * k_pow_neg_s.im)
    termd = CL.CExpr(d_reg.re * term1.re, d_reg.re * term1.im)

    # Split ratio 2*(n+k)*(n-k)/((k+1)*(2k+1)) into two bounded factors so T.Ops().mul stays small
    r1 = (O.const(n) + k) / k1
    r2 = (O.const(n) - k) / (k + O.const(Fraction(1, 2)))
    t_next = t_reg.re * r1 * r2
    d_next = d_reg.re + t_next

    inv_dn = CL.CExpr(O.const(Fraction(1, dn)), O.ZERO)
    step = {
        "sum1": sum1 + term1,
        "sumd": sumd + termd,
        "k": CL.CExpr(k1, O.ZERO),
        "sgn": CL.CExpr(-sgn_reg.re, O.ZERO),
        "d": CL.CExpr(d_next, O.ZERO),
        "t": CL.CExpr(t_next, O.ZERO),
    }
    init = {
        "sum1": CL.C_ZERO,
        "sumd": CL.C_ZERO,
        "k": CL.C_ZERO,
        "sgn": CL.C_ONE,
        "d": inv_dn,
        "t": inv_dn,
    }
    ln2 = O.log(O.const(2))
    one_ms = CL.C_ONE - s
    two_1ms = cexpr_exp_complex(CL.CExpr(one_ms.re * ln2, one_ms.im * ln2))
    readout = (sum1 - sumd) / (CL.C_ONE - two_1ms)
    return CProgram(step, init, readout, n, params=("s",), name=f"complex zeta Borwein ({n} steps)")


def jacobi_theta_complex_program(kind: int = 3, terms: int = 12) -> CProgram:
    """Complex Jacobi theta ``theta_j(z, tau)`` for ``j in {1, 2, 3, 4}`` and ``Im(tau) > 0``.

    Nome ``q = exp(i * pi * tau)``.  Uses quadratic-exponent steps ``q^{n^2}``
    (or ``q^{n(n+1)}`` for ``j = 1, 2``) and Chebyshev/angle-addition trig steps.
    """
    if kind not in (1, 2, 3, 4):
        raise ValueError("kind must be 1, 2, 3, or 4")
    z = _cvar("z")
    tau = _cvar("tau")
    pi = _pi_expr()
    # q = exp(i * pi * tau) = exp(-pi*tau_im + i*pi*tau_re)
    q = cexpr_exp_complex(CL.CExpr(-pi * tau.im, pi * tau.re))
    q2 = q * q

    acc = _cvar("acc")
    u = _cvar("u")
    v = _cvar("v")
    cz = _cvar("cz")     # cos(2*n*z) or cos((2n+1)*z)
    cz_prev = _cvar("czp")

    two_z = CL.CExpr(O.const(2) * z.re, O.const(2) * z.im)
    c2z = cexpr_cos_complex(two_z)

    if kind in (3, 4):
        # theta_3/4: 1 + 2 * sum_{n=1}^terms (+-1)^n q^{n^2} cos(2*n*z)
        v_next = v * q2
        u_next = u * v_next
        if kind == 4:
            u_next = -u_next
        c_next = CL.CExpr(O.const(2), O.ZERO) * c2z * cz - cz_prev
        step = {"acc": acc + u_next * c_next, "u": u_next, "v": v_next, "cz": c_next, "czp": cz}
        u1 = -q if kind == 4 else q
        init = {"acc": u1 * c2z, "u": u1, "v": q, "cz": c2z, "czp": CL.C_ONE}
        readout = CL.C_ONE + CL.CExpr(O.const(2), O.ZERO) * acc
        return CProgram(step, init, readout, terms - 1, params=("z", "tau"),
                        name=f"Jacobi theta_{kind} ({terms} terms)")

    # theta_1/2: 2 * q^{1/4} * sum_{n=0}^{terms-1} (+-1)^n q^{n(n+1)} trig((2n+1)*z)
    # q^{(n+1)(n+2)} = q^{n(n+1)} * q^{2n+2}
    v_next = v * q2
    u_next = u * v_next
    if kind == 1:
        u_next = -u_next
    c_next = CL.CExpr(O.const(2), O.ZERO) * c2z * cz - cz_prev
    step = {"acc": acc + u_next * c_next, "u": u_next, "v": v_next, "cz": c_next, "czp": cz}
    t0 = cexpr_sin_complex(z) if kind == 1 else cexpr_cos_complex(z)
    t_neg = -t0 if kind == 1 else t0
    init = {"acc": t0, "u": CL.C_ONE, "v": CL.C_ONE, "cz": t0, "czp": t_neg}
    q_quarter = cexpr_exp_complex(CL.CExpr(-pi * tau.im / O.const(4), pi * tau.re / O.const(4)))
    readout = CL.CExpr(O.const(2), O.ZERO) * q_quarter * acc
    return CProgram(step, init, readout, terms - 1, params=("z", "tau"),
                    name=f"Jacobi theta_{kind} ({terms} terms)")


def _scale_pos_const_real(x: O.Expr, c: int) -> O.Expr:
    """Multiply any real ``x`` (incl. 0 and negative) by positive constant ``c``
    using ``c*x = exp(x + ln c) - exp(ln(e^x - x) + ln c)`` (only ``ln c``, never ``exp c``)."""
    ln_c = O.log(O.const(c))
    ex = O.exp(x)
    return O.exp(x + ln_c) - O.exp(O.log(ex - x) + ln_c)


def _scale_pos_const(z: CL.CExpr, c: int) -> CL.CExpr:
    return CL.CExpr(
        O.ZERO if z.re is O.ZERO else _scale_pos_const_real(z.re, c),
        O.ZERO if z.im is O.ZERO else _scale_pos_const_real(z.im, c),
    )


def eisenstein_e_program(weight: int = 4, terms: int = 16) -> CProgram:
    """Modular Eisenstein series ``E_4(tau)`` or ``E_6(tau)`` for ``Im(tau) > 0``.

    Scales loop index ``u = n / terms in [0, 1]`` so ``T.Ops().mul`` never sees
    large integers ``n^5`` inside the step, then rescales in one ``O(1)``-depth
    log-shift ``exp(x + ln c) - exp(ln(e^x - x) + ln c)`` at readout.
    """
    if weight not in (4, 6):
        raise ValueError("weight must be 4 or 6")
    tau = _cvar("tau")
    pi = _pi_expr()
    two_pi = O.const(2) * pi
    q = cexpr_exp_complex(CL.CExpr(-two_pi * tau.im, two_pi * tau.re))

    acc = _cvar("acc")
    qn = _cvar("qn")
    u_reg = CL.CExpr(O.var("u_re"), O.ZERO)  # n / terms in [0, 1]
    u1 = u_reg.re + O.const(Fraction(1, terms))
    qn_next = qn * q
    p = weight - 1  # 3 or 5
    upow = u1 * u1 * u1 if p == 3 else u1 * u1 * u1 * u1 * u1
    term = (qn_next / (CL.C_ONE - qn_next)) * upow
    step = {"acc": acc + term, "qn": qn_next, "u": CL.CExpr(u1, O.ZERO)}
    init = {"acc": CL.C_ZERO, "qn": CL.C_ONE, "u": CL.C_ZERO}
    coeff = 240 if weight == 4 else 504
    scaled = _scale_pos_const(acc, coeff * (terms ** p))
    if weight == 6:
        scaled = -scaled
    readout = CL.C_ONE + scaled
    return CProgram(step, init, readout, terms, params=("tau",),
                    name=f"Eisenstein E_{weight} ({terms} terms)")


def eval_modular_lambda_and_j(tau_val: complex, prec: int = 512) -> tuple[acb, acb]:
    """Evaluate modular ``lambda(tau) = theta_2(0,tau)^4 / theta_3(0,tau)^4`` and
    Klein ``j(tau) = 1728 E_4(tau)^3 / (E_4(tau)^3 - E_6(tau)^2)`` via ``CProgram``."""
    old, ctx.prec = ctx.prec, prec
    try:
        th2 = jacobi_theta_complex_program(2, 12).run({"z": 0, "tau": tau_val}, prec)
        th3 = jacobi_theta_complex_program(3, 12).run({"z": 0, "tau": tau_val}, prec)
        lam = (th2 / th3) ** 4
        e4 = eisenstein_e_program(4, 16).run({"tau": tau_val}, prec)
        e6 = eisenstein_e_program(6, 16).run({"tau": tau_val}, prec)
        e4_3 = e4 ** 3
        j_val = acb(1728) * e4_3 / (e4_3 - e6 ** 2)
        return lam, j_val
    finally:
        ctx.prec = old


def dedekind_eta_complex_program(terms: int = 12) -> CProgram:
    """Complex Dedekind ``eta(tau)`` via Euler's pentagonal theorem (``q = exp(2*pi*i*tau)``)."""
    tau = _cvar("tau")
    pi = _pi_expr()
    two_pi = O.const(2) * pi
    q = cexpr_exp_complex(CL.CExpr(-two_pi * tau.im, two_pi * tau.re))
    q3 = q * q * q
    q4 = q * q3

    acc = _cvar("acc")
    u_neg = _cvar("uneg")
    qk = _cvar("qk")
    step_q = _cvar("sq")
    sgn = CL.CExpr(O.var("sgn_re"), O.ZERO)

    u_plus = u_neg * qk
    term = (u_neg + u_plus) * sgn.re
    step = {
        "acc": acc + term,
        "uneg": u_neg * step_q,
        "qk": qk * q,
        "sq": step_q * q3,
        "sgn": CL.CExpr(-sgn.re, O.ZERO),
    }
    init = {"acc": CL.C_ONE, "uneg": q, "qk": q, "sq": q4, "sgn": CL.CExpr(O.const(-1), O.ZERO)}
    q_1_24 = cexpr_exp_complex(CL.CExpr(-two_pi * tau.im / O.const(24), two_pi * tau.re / O.const(24)))
    readout = q_1_24 * acc
    return CProgram(step, init, readout, terms, params=("tau",),
                    name=f"complex Dedekind eta ({terms} terms)")


# ------------------------------------------------------------------ 2. Remaining Carlson & special functions

def _carlson_poly_5(ops: T.Ops, E2: Node, E3: Node, E4: Node, E5: Node) -> Node:
    """``1 - 3/14 E2 + 1/6 E3 + 9/88 E2^2 - 3/22 E4 - 9/52 E2*E3 + 3/26 E5``."""
    E2_2 = ops.mul(E2, E2)
    E2_E3 = ops.mul(E2, E3)
    return ops.add(
        ops.sub(ONE, ops.mul(T.const(3, 14), E2)),
        ops.add(
            ops.div(E3, T.const(6)),
            ops.add(
                ops.mul(T.const(9, 88), E2_2),
                ops.sub(
                    ops.mul(T.const(3, 26), E5),
                    ops.add(ops.mul(T.const(3, 22), E4), ops.mul(T.const(9, 52), E2_E3)),
                ),
            ),
        ),
    )


def _rd_step_and_readout(ops: T.Ops, x: Node, y: Node, z: Node, s: Node, f: Node):
    """Shared Carlson duplication step and ``R_D`` readout used by ``R_D`` and ``R_G``."""
    four = T.const(4)
    rx, ry, rz = ops.sqrt(x), ops.sqrt(y), ops.sqrt(z)
    lam = ops.add(ops.add(ops.mul(rx, ry), ops.mul(ry, rz)), ops.mul(rz, rx))
    step = {
        x.id: ops.div(ops.add(x, lam), four),
        y.id: ops.div(ops.add(y, lam), four),
        z.id: ops.div(ops.add(z, lam), four),
        s.id: ops.add(s, ops.div(f, ops.mul(rz, ops.add(z, lam)))),
        f.id: ops.div(f, four),
    }
    init = {x.id: PARAM_X, y.id: PARAM_Y, z.id: PARAM_Z, s.id: T.const(0), f.id: ONE}

    Ad = ops.div(ops.add(ops.add(x, y), ops.mul(T.const(3), z)), T.const(5))
    Xd, Yd = ops.div(ops.sub(Ad, x), Ad), ops.div(ops.sub(Ad, y), Ad)
    Zd = ops.div(ops.sub(T.const(0), ops.add(Xd, Yd)), T.const(3))
    XYd, Zd2 = ops.mul(Xd, Yd), ops.mul(Zd, Zd)
    E2d = ops.sub(XYd, ops.mul(T.const(6), Zd2))
    E3d = ops.mul(ops.sub(ops.mul(T.const(3), XYd), ops.mul(T.const(8), Zd2)), Zd)
    E4d = ops.mul(T.const(3), ops.mul(ops.sub(XYd, Zd2), Zd2))
    E5d = ops.mul(XYd, ops.mul(Zd2, Zd))
    rd = ops.add(ops.mul(T.const(3), s), ops.div(ops.mul(f, _carlson_poly_5(ops, E2d, E3d, E4d, E5d)),
                                                  ops.mul(Ad, ops.sqrt(Ad))))
    return step, init, rd


def carlson_rd_program(steps: int = 8) -> Program:
    """Carlson elliptic integral ``R_D(x, y, z)`` for ``x, y >= 0, z > 0`` (duplication + 5th-order)."""
    ops = T.Ops()
    x, y, z, s, f = (T.inp(i) for i in range(5))
    step, init, rd = _rd_step_and_readout(ops, x, y, z, s, f)
    return Program(step, init, rd, steps, params=(PARAM_X.id, PARAM_Y.id, PARAM_Z.id),
                   name=f"Carlson R_D ({steps} dup steps)")


def carlson_rg_program(steps: int = 8) -> Program:
    """Carlson elliptic integral ``R_G(x, y, z)`` for ``x, y, z > 0`` via symmetric ``R_F, R_D``."""
    ops = T.Ops()
    x, y, z, s, f = (T.inp(i) for i in range(5))
    step, init, rd = _rd_step_and_readout(ops, x, y, z, s, f)

    Af = ops.div(ops.add(ops.add(x, y), z), T.const(3))
    dxf, dyf, dzf = ops.div(ops.sub(Af, x), Af), ops.div(ops.sub(Af, y), Af), ops.div(ops.sub(Af, z), Af)
    E2f = ops.sub(ops.mul(dxf, dyf), ops.mul(dzf, dzf))
    E3f = ops.mul(ops.mul(dxf, dyf), dzf)
    poly_f = ops.add(
        ops.sub(ONE, ops.div(E2f, T.const(10))),
        ops.add(ops.div(E3f, T.const(14)),
                ops.sub(ops.div(ops.mul(E2f, E2f), T.const(24)),
                        ops.div(ops.mul(T.const(3), ops.mul(E2f, E3f)), T.const(44)))),
    )
    rf = ops.div(poly_f, ops.sqrt(Af))

    term1 = ops.mul(PARAM_Z, rf)
    term2 = ops.div(ops.mul(ops.mul(ops.sub(PARAM_X, PARAM_Z), ops.sub(PARAM_Y, PARAM_Z)), rd), T.const(3))
    term3 = ops.sqrt(ops.div(ops.mul(PARAM_X, PARAM_Y), PARAM_Z))
    readout = ops.div(ops.add(ops.sub(term1, term2), term3), T.const(2))
    return Program(step, init, readout, steps, params=(PARAM_X.id, PARAM_Y.id, PARAM_Z.id),
                   name=f"Carlson R_G ({steps} dup steps)")


def carlson_rj_program(steps: int = 8, p_gt_max: bool = False) -> Program:
    """Carlson elliptic integral ``R_J(x, y, z, p)`` for ``x, y, z, p > 0``.

    Uses exact closed-form ``R_C(alpha, beta)`` inside the duplication step:
    ``beta > alpha`` when ``delta = (p-x)(p-y)(p-z) > 0`` (e.g. ``p > max(x,y,z)``
    with ``p_gt_max=True``), or ``alpha > beta`` when ``delta < 0`` (e.g. ``p_gt_max=False``).
    """
    ops = T.Ops()
    x, y, z, p, s, f = (T.inp(i) for i in range(6))
    four = T.const(4)
    rx, ry, rz, rp = ops.sqrt(x), ops.sqrt(y), ops.sqrt(z), ops.sqrt(p)
    lam = ops.add(ops.add(ops.mul(rx, ry), ops.mul(ry, rz)), ops.mul(rz, rx))
    tmp = ops.add(ops.mul(p, ops.add(ops.add(rx, ry), rz)), ops.mul(rx, ops.mul(ry, rz)))
    alpha = ops.mul(tmp, tmp)
    pl = ops.add(p, lam)
    beta = ops.mul(p, ops.mul(pl, pl))
    if p_gt_max:
        # beta > alpha -> R_C(alpha, beta) = arccos(sqrt(alpha / beta)) / sqrt(beta - alpha)
        diff = ops.sub(beta, alpha)
        rc = ops.div(LD.arccos(ops.sqrt(ops.div(alpha, beta))), ops.sqrt(diff))
    else:
        # alpha > beta -> R_C(alpha, beta) = arsinh(sqrt((alpha - beta) / beta)) / sqrt(alpha - beta)
        diff = ops.sub(alpha, beta)
        rc = ops.div(LD.arsinh(ops.sqrt(ops.div(diff, beta))), ops.sqrt(diff))
    step = {
        x.id: ops.div(ops.add(x, lam), four),
        y.id: ops.div(ops.add(y, lam), four),
        z.id: ops.div(ops.add(z, lam), four),
        p.id: ops.div(pl, four),
        s.id: ops.add(s, ops.mul(f, rc)),
        f.id: ops.div(f, four),
    }
    init = {x.id: PARAM_X, y.id: PARAM_Y, z.id: PARAM_Z, p.id: PARAM_P, s.id: T.const(0), f.id: ONE}

    A = ops.div(ops.add(ops.add(x, y), ops.add(z, ops.mul(T.const(2), p))), T.const(5))
    X, Y, Z = ops.div(ops.sub(A, x), A), ops.div(ops.sub(A, y), A), ops.div(ops.sub(A, z), A)
    P = ops.div(ops.sub(T.const(0), ops.add(ops.add(X, Y), Z)), T.const(2))
    P2 = ops.mul(P, P)
    P3 = ops.mul(P2, P)
    XYZ = ops.mul(X, ops.mul(Y, Z))
    E2 = ops.sub(ops.add(ops.add(ops.mul(X, Y), ops.mul(Y, Z)), ops.mul(Z, X)), ops.mul(T.const(3), P2))
    E3 = ops.add(XYZ, ops.add(ops.mul(T.const(2), ops.mul(E2, P)), ops.mul(T.const(4), P3)))
    E4 = ops.mul(ops.add(ops.mul(T.const(2), XYZ), ops.add(ops.mul(E2, P), ops.mul(T.const(3), P3))), P)
    E5 = ops.mul(XYZ, P2)
    poly = _carlson_poly_5(ops, E2, E3, E4, E5)
    readout = ops.add(ops.mul(T.const(3), s), ops.div(ops.mul(f, poly), ops.mul(A, ops.sqrt(A))))
    return Program(step, init, readout, steps, params=(PARAM_X.id, PARAM_Y.id, PARAM_Z.id, PARAM_P.id),
                   name=f"Carlson R_J ({steps} dup steps)")


def const_catalan_program(terms: int = 48) -> Program:
    """Catalan's constant ``G = pi/8 * ln(2 + sqrt(3)) + 3/8 * sum_{k>=0} 1/((2k+1)^2 C(2k,k))``.

    Each step multiplies by ``~1/4``, giving > 30 digits in 48 steps.
    """
    ops = T.Ops()
    acc, u, k = T.inp(0), T.inp(1), T.inp(2)
    two = T.const(2)
    kp1 = ops.add(k, ONE)
    two_kp1 = ops.add(ops.mul(two, k), ONE)
    two_kp3 = ops.add(ops.mul(two, k), T.const(3))
    num = C.mul_tree(kp1, two_kp1)
    den = C.mul_tree(two, C.mul_tree(two_kp3, two_kp3))
    # u, num, den are strictly positive; compact mul/div avoids exp(exp(2k+3))
    u_next = C.div_tree(C.mul_tree(u, num), den)
    step = {acc.id: ops.add(acc, u_next), u.id: u_next, k.id: kp1}
    init = {acc.id: ONE, u.id: ONE, k.id: T.const(0)}

    lead = ops.mul(ops.div(C.pi_compact_tree(), T.const(8)), L(ops.add(two, ops.sqrt(T.const(3)))))
    readout = ops.add(lead, ops.mul(T.const(3, 8), acc))
    return Program(step, init, readout, terms, params=(), name=f"Catalan G ({terms} terms)")


def hurwitz_zeta_program(shift_steps: int = 20, bernoulli_terms: int = 8) -> Program:
    """Hurwitz zeta ``zeta(s, a)`` for real ``s > 1, a > 0`` via Euler-Maclaurin shift."""
    ops = T.Ops()
    acc, z = T.inp(0), T.inp(1)
    s_par, a_par = PARAM_X, PARAM_Y

    term = ops.exp(ops.sub(T.const(0), ops.mul(s_par, L(z))))
    step = {acc.id: ops.add(acc, term), z.id: ops.add(z, ONE)}
    init = {acc.id: T.const(0), z.id: a_par}

    inv_z = ops.div(ONE, z)
    z_pow_neg_s = ops.exp(ops.sub(T.const(0), ops.mul(s_par, L(z))))
    z_pow_1ms = ops.mul(z, z_pow_neg_s)
    tail = ops.add(ops.div(z_pow_1ms, ops.sub(s_par, ONE)), ops.div(z_pow_neg_s, T.const(2)))

    b_even = GS._bernoulli_even(bernoulli_terms)
    # Accumulate t_k = s(s+1)...(s+2k-2) / z^{2k-1} incrementally so factors stay < 1
    t_k = ops.mul(s_par, inv_z)
    em_sum = T.const(0)
    for k in range(1, bernoulli_terms + 1):
        coeff = GS._const_frac(ops, b_even[k - 1] / factorial(2 * k))
        em_sum = ops.add(em_sum, ops.mul(coeff, t_k))
        if k < bernoulli_terms:
            r1 = ops.mul(ops.add(s_par, T.const(2 * k - 1)), inv_z)
            r2 = ops.mul(ops.add(s_par, T.const(2 * k)), inv_z)
            t_k = ops.mul(t_k, ops.mul(r1, r2))

    readout = ops.add(acc, ops.add(tail, ops.mul(z_pow_neg_s, em_sum)))
    return Program(step, init, readout, shift_steps, params=(s_par.id, a_par.id),
                   name=f"Hurwitz zeta ({shift_steps}+{bernoulli_terms})")


def hypergeometric_2f1_program(terms: int = 32) -> Program:
    """Gauss hypergeometric ``2F1(a, b; c; z)`` for ``|z| < 1``, ``c not in -N_0``."""
    ops = T.Ops()
    acc, u, k = T.inp(0), T.inp(1), T.inp(2)
    a, b, c, z = PARAM_X, PARAM_Y, PARAM_Z, PARAM_P
    num = ops.mul(ops.mul(ops.add(a, k), ops.add(b, k)), z)
    den = ops.mul(ops.add(c, k), ops.add(k, ONE))
    u_next = ops.div(ops.mul(u, num), den)
    step = {acc.id: ops.add(acc, u_next), u.id: u_next, k.id: ops.add(k, ONE)}
    init = {acc.id: ONE, u.id: ONE, k.id: T.const(0)}
    return Program(step, init, acc, terms, params=(a.id, b.id, c.id, z.id),
                   name=f"2F1 ({terms} terms)")


def bessel_i_program(order: int = 0, terms: int = 20) -> Program:
    """Modified Bessel ``I_order(x)`` via its hypergeometric power series."""
    ops = T.Ops()
    s, u, k = T.inp(0), T.inp(1), T.inp(2)
    x = PARAM_X
    half_x = ops.div(x, T.const(2))
    hx2 = ops.mul(half_x, half_x)
    kp1 = ops.add(k, ONE)
    den = ops.mul(kp1, ops.add(kp1, T.const(order)) if order else kp1)
    u_next = ops.div(ops.mul(u, hx2), den)
    step = {s.id: ops.add(s, u_next), u.id: u_next, k.id: kp1}
    u0 = ONE
    fact = 1
    for j in range(1, order + 1):
        u0 = ops.mul(u0, half_x)
        fact *= j
    if fact > 1:
        u0 = ops.div(u0, T.const(fact))
    init = {s.id: u0, u.id: u0, k.id: T.const(0)}
    return Program(step, init, s, terms, params=(x.id,), name=f"Bessel I_{order} ({terms} terms)")
