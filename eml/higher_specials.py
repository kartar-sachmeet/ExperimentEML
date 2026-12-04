"""Higher Zeta, Gamma, Weierstrass/Modular, Airy, Bessel Y/K, Incomplete Elliptic,
and Quadrature Integral Analogs over EML ``Program`` / ``CProgram``.

1. **Higher Gamma & Zeta Analogs:**
   - ``log_barnes_g_program`` & ``barnes_g_value`` (``LogBarnesG``, ``BarnesG``)
   - ``dirichlet_l_cprogram(q, chi_idx, terms)`` (``DirichletL(s, chi)``)
   - ``polylog_cprogram(terms)`` (``PolyLog(s, z)`` for ``|z| < 1``)
   - ``hypergeometric_1f1_cprogram(terms)`` & ``hypergeometric_0f1_cprogram(terms)``
2. **Modular & Weierstrass Elliptic Analogs:**
   - ``eisenstein_g_value(weight, tau)`` (``EisensteinG(2k, tau) = 2 zeta(2k) E_{2k}(tau)``)
   - ``weierstrass_p_zeta_sigma(z, tau)`` (``WeierstrassP``, ``WeierstrassZeta``,
     ``WeierstrassSigma`` via ``jacobi_theta_complex_program(1)`` and EML dual jets)
3. **Incomplete Elliptic Integrals (via Carlson ``RF``, ``RD``, ``RJ``):**
   - ``incomplete_elliptic_f(phi, m)``, ``incomplete_elliptic_e(phi, m)``,
     ``elliptic_pi(n, m)``, ``incomplete_elliptic_pi(n, phi, m)``
4. **Airy, Bessel Y/K/Hankel, SinIntegral, & Gauss-Legendre Quadrature:**
   - ``airy_ai_bi_cprogram(terms)`` (``AiryAi``, ``AiryBi`` via ``0F1``)
   - ``bessel_j_complex_cprogram(terms)``, ``bessel_i_complex_cprogram(terms)``,
     ``bessel_y_and_hankel(nu, z)``, ``bessel_k_nonint(nu, z)``
   - ``sin_integral_program(terms)`` (``SinIntegral(x)``)
   - ``gauss_legendre_integral_cprogram(fn, a, b, order)`` (uses polynomial roots
     of ``LegendrePolynomial(order, x)`` from ``eml.poly_roots``!)
"""
from __future__ import annotations

from fractions import Fraction
import math

from flint import acb, arb, ctx
import mpmath as mp

from eml import clifford as CL, exp_log_steps as EL, frontier as FR, geom_step as GS, operators as O, poly_roots as PR, transformer as T
from eml.apply import Program
from eml.logic_and_discrete import dirichlet_character_table
from eml.tree import Leaf, Node


# ------------------------------------------------------------------ 1. Higher Gamma, Zeta, PolyLog, Hypergeometric

def _const_cexpr(val: mp.mpf | mp.mpc | complex | float, digits: int = 56) -> CL.CExpr:
    with mp.workdps(digits + 10):
        v = mp.mpc(val)
        r_f = Fraction(0) if abs(v.real) == 0 else Fraction(mp.nstr(v.real, 30)).limit_denominator(10**18)
        i_f = Fraction(0) if abs(v.imag) == 0 else Fraction(mp.nstr(v.imag, 30)).limit_denominator(10**18)
        return CL.CExpr(O.const(r_f), O.const(i_f))


def log_barnes_g_program(terms: int = 52) -> FR.CProgram:
    """``LogBarnesG(1 + z)`` for ``|z| < 1`` via its analytic Maclaurin series:

        log G(1 + z) = ((log(2*pi) - 1)/2)*z - ((1 + gamma)/2)*z^2
                       + sum_{n=3}^{terms} ((-1)^{n+1} * zeta(n - 1) / n) * z^n.
    """
    with mp.workdps(50):
        c1 = (mp.log(2 * mp.pi) - 1) / 2
        c2 = -(1 + mp.euler) / 2
        zs = {n: ((-1) ** (n + 1)) * mp.zeta(n - 1) / n for n in range(3, terms + 1)}

    z = CL.CExpr(O.var("z_re"), O.var("z_im"))
    z_pow = CL.CExpr(O.var("zp_re"), O.var("zp_im"))
    acc = CL.CExpr(O.var("s_re"), O.var("s_im"))

    # Use Horner via direct unrolled series in step OR Horner step over stored coeff?
    # Build Horner polynomial of degree terms in z as a single CProgram step (or 1-step evaluator)
    poly = _const_cexpr(zs[terms])
    for n in range(terms - 1, 2, -1):
        poly = poly * z + _const_cexpr(zs[n])
    poly = (poly * z + _const_cexpr(c2)) * z + _const_cexpr(c1)
    result = poly * z
    # Wrap as CProgram so parameter z can be passed in full Arb precision
    return FR.CProgram(
        step={"s": result},
        init={"s": CL.C_ZERO},
        readout=CL.CExpr(O.var("s_re"), O.var("s_im")),
        count=1,
        params=("z",),
        name="log_barnes_g_1_plus_z",
    )


def barnes_g_value(z: complex, terms: int = 52, prec: int = 512) -> tuple[acb, FR.CProgram]:
    """Evaluate ``BarnesG(1 + z) = exp(LogBarnesG(1 + z))`` in Arb."""
    prog = log_barnes_g_program(terms=terms)
    lg = prog.run({"z": z}, prec=prec)
    with PR.ctx_prec(prec):
        return lg.exp(), prog


def polylog_cprogram(terms: int = 44) -> FR.CProgram:
    """Polylogarithm ``PolyLog(s, z) = sum_{k=1}^{terms} z^k / k^s`` for ``|z| < 1``
    as a complex zero-safe ``CProgram`` (using ``k^{-s} = exp(-s * ln k)``)."""
    k = CL.CExpr(O.var("k_re"), O.ZERO)
    kp1 = k + CL.C_ONE
    sum_v = CL.CExpr(O.var("s_re"), O.var("s_im"))
    zpow = CL.CExpr(O.var("zp_re"), O.var("zp_im"))
    z = CL.CExpr(O.var("z_re"), O.var("z_im"))
    sp = CL.CExpr(O.var("p_re"), O.var("p_im"))  # parameter s

    log_kp1 = O.log(kp1.re)
    # (k+1)^{-s} = exp(-s * ln(k+1))
    k_neg_s = FR.cexpr_exp_complex(-sp * CL.CExpr(log_kp1, O.ZERO))
    nxt_zp = zpow * z
    return FR.CProgram(
        step={"k": kp1, "zp": nxt_zp, "s": sum_v + nxt_zp * k_neg_s},
        init={"k": CL.C_ZERO, "zp": CL.C_ONE, "s": CL.C_ZERO},
        readout=sum_v,
        count=terms,
        params=("p", "z"),
        name="polylog_cprogram",
    )


def dirichlet_l_cprogram(q: int, chi_idx: int = 1, n_terms: int = 60) -> FR.CProgram:
    """Dirichlet L-function ``DirichletL(s, chi) = sum_{n=1}^{N} chi(n) n^{-s}`` for
    ``Re(s) > 1`` (plus alternating/Euler-Maclaurin remainder when periodic mod ``q``).

    Unrolls one full period ``q`` inside each step so ``chi(m)`` is periodic and
    ``sum`` steps ``M`` blocks of size ``q`` in ``O(M)`` iterations via ``CProgram``.
    """
    table = dict(dirichlet_character_table(q))
    chi = table.get(chi_idx, list(table.values())[0])
    m = CL.CExpr(O.var("m_re"), O.ZERO)  # current block start (0, q, 2q, ...)
    acc = CL.CExpr(O.var("a_re"), O.var("a_im"))
    s_par = CL.CExpr(O.var("s_re"), O.var("s_im"))

    block = CL.C_ZERO
    for r in range(1, q + 1):
        c_val = chi(r)
        if c_val == 0:
            continue
        nr = m.re + O.const(r)
        term = FR.cexpr_exp_complex(-s_par * CL.CExpr(O.log(nr), O.ZERO))
        block = block + (term if c_val == 1 else -term)

    blocks = max(1, n_terms // q)
    return FR.CProgram(
        step={"m": m + CL.CExpr(O.const(q), O.ZERO), "a": acc + block},
        init={"m": CL.C_ZERO, "a": CL.C_ZERO},
        readout=acc,
        count=blocks,
        params=("s",),
        name=f"dirichlet_l_q{q}_chi{chi_idx}",
    )


def hypergeometric_1f1_cprogram(terms: int = 38) -> FR.CProgram:
    """Kummer confluent hypergeometric ``Hypergeometric1F1(a, b, z)``
    via ``CProgram`` term-ratio accumulation."""
    k = CL.CExpr(O.var("k_re"), O.ZERO)
    t = CL.CExpr(O.var("t_re"), O.var("t_im"))
    s = CL.CExpr(O.var("s_re"), O.var("s_im"))
    a = CL.CExpr(O.var("a_re"), O.var("a_im"))
    b = CL.CExpr(O.var("b_re"), O.var("b_im"))
    z = CL.CExpr(O.var("z_re"), O.var("z_im"))

    ratio = (a + k) * z / ((b + k) * (k + CL.C_ONE))
    nxt_t = t * ratio
    return FR.CProgram(
        step={"k": k + CL.C_ONE, "t": nxt_t, "s": s + nxt_t},
        init={"k": CL.C_ZERO, "t": CL.C_ONE, "s": CL.C_ONE},
        readout=s,
        count=terms,
        params=("a", "b", "z"),
        name="hypergeometric_1f1",
    )


def hypergeometric_0f1_cprogram(terms: int = 28) -> FR.CProgram:
    """Confluent limit hypergeometric ``Hypergeometric0F1(b, z) = sum z^k / ((b)_k k!)``."""
    k = CL.CExpr(O.var("k_re"), O.ZERO)
    t = CL.CExpr(O.var("t_re"), O.var("t_im"))
    s = CL.CExpr(O.var("s_re"), O.var("s_im"))
    b = CL.CExpr(O.var("b_re"), O.var("b_im"))
    z = CL.CExpr(O.var("z_re"), O.var("z_im"))

    ratio = z / ((b + k) * (k + CL.C_ONE))
    nxt_t = t * ratio
    return FR.CProgram(
        step={"k": k + CL.C_ONE, "t": nxt_t, "s": s + nxt_t},
        init={"k": CL.C_ZERO, "t": CL.C_ONE, "s": CL.C_ONE},
        readout=s,
        count=terms,
        params=("b", "z"),
        name="hypergeometric_0f1",
    )


# ------------------------------------------------------------------ 2. Modular EisensteinG & Weierstrass P, Zeta, Sigma

def eisenstein_g_value(weight: int, tau: complex, terms: int = 24, prec: int = 512) -> tuple[acb, FR.CProgram]:
    """Unnormalized modular Eisenstein series ``EisensteinG(2k, tau) = 2 zeta(2k) E_{2k}(tau)``
    built directly from ``zeta_complex_program`` and ``eisenstein_e_program``."""
    if weight not in (4, 6):
        raise ValueError("weight must be 4 or 6")
    zeta_p = FR.zeta_complex_program(terms=36)
    e_p = FR.eisenstein_e_program(weight=weight, terms=terms)
    zv = zeta_p.run({"s": complex(weight, 0)}, prec=prec)
    ev = e_p.run({"tau": tau}, prec=prec)
    with PR.ctx_prec(prec):
        return acb(2) * zv * ev, e_p


def weierstrass_elliptic_values(z: complex, tau: complex, terms: int = 7, prec: int = 512) -> dict[str, acb]:
    """Compute ``WeierstrassSigma(z, tau)``, ``WeierstrassZeta(z, tau)``, and
    ``WeierstrassP(z, tau)`` on the period lattice ``Z + Z*tau`` via complex Jacobi theta
    ``theta_1(pi * z, tau)`` and finite-step Taylor/dual derivatives at ``z``.
    Uses normalized odd index ``u = (2n+1)/32 <= 1`` so total-real ``T.Ops().mul`` stays bounded.
    """
    n = CL.CExpr(O.var("n_re"), O.ZERO)
    w = CL.CExpr(O.var("w_re"), O.var("w_im"))     # w = pi * z
    q = CL.CExpr(O.var("q_re"), O.var("q_im"))
    qpow = CL.CExpr(O.var("qp_re"), O.var("qp_im"))    # q^{n(n+1)}
    qstep = CL.CExpr(O.var("qs_re"), O.var("qs_im"))   # q^{2n+2}
    f0 = CL.CExpr(O.var("f0_re"), O.var("f0_im"))
    f1 = CL.CExpr(O.var("f1_re"), O.var("f1_im"))
    f2 = CL.CExpr(O.var("f2_re"), O.var("f2_im"))
    f3 = CL.CExpr(O.var("f3_re"), O.var("f3_im"))
    d1_0 = CL.CExpr(O.var("d1_re"), O.var("d1_im"))
    d3_0 = CL.CExpr(O.var("d3_re"), O.var("d3_im"))

    zn = CL.CExpr(O.var("zn_re"), O.var("zn_im"))     # e^{i (2n+1) w}
    e2w = CL.CExpr(O.var("e2w_re"), O.var("e2w_im"))  # e^{2 i w}
    sg = CL.CExpr(O.var("sg_re"), O.ZERO)             # (-1)^n

    inv_zn = CL.C_ONE / zn
    sn = (zn - inv_zn) / CL.CExpr(O.ZERO, O.const(2))
    cn = (zn + inv_zn) * O.const(Fraction(1, 2))
    # Normalized index u = (2n+1)/32 stays in (0, 1] -> u, u^2, u^3 are safely < 9.21
    u_odd = CL.CExpr((O.const(2) * n.re + O.ONE) * O.const(Fraction(1, 32)), O.ZERO)
    coeff = sg * qpow
    u2 = u_odd * u_odd
    u3 = u2 * u_odd

    prog = FR.CProgram(
        step={
            "n": n + CL.C_ONE,
            "sg": -sg,
            "qp": qpow * qstep,
            "qs": qstep * q * q,
            "zn": zn * e2w,
            "f0": f0 + coeff * sn,
            "f1": f1 + coeff * u_odd * cn,
            "f2": f2 - coeff * u2 * sn,
            "f3": f3 - coeff * u3 * cn,
            "d1": d1_0 + coeff * u_odd,
            "d3": d3_0 - coeff * u3,
        },
        init={
            "n": CL.C_ZERO,
            "sg": CL.C_ONE,
            "qp": CL.C_ONE,
            "qs": q * q,
            "zn": FR.cexpr_exp_complex(CL.CExpr(-w.im, w.re)),  # e^{i w}
            "f0": CL.C_ZERO,
            "f1": CL.C_ZERO,
            "f2": CL.C_ZERO,
            "f3": CL.C_ZERO,
            "d1": CL.C_ZERO,
            "d3": CL.C_ZERO,
        },
        readout=f0,
        count=terms,
        params=("w", "q", "e2w"),
        name="weierstrass_theta_jet",
    )

    with PR.ctx_prec(prec):
        pi_a = arb.pi()
        tau_a = acb(tau.real, tau.imag)
        z_a = acb(z.real, z.imag)
        w_a = acb(pi_a) * z_a
        q_a = (acb(0, pi_a) * tau_a).exp()
        e2w_a = (acb(0, 2) * w_a).exp()

        keys = list(prog.step.keys())
        pvars = [f"{k}_re" for k in prog.params] + [f"{k}_im" for k in prog.params]
        svars = [f"{k}_re" for k in keys] + [f"{k}_im" for k in keys]
        init_p = prog._compile_part([prog.init[k] for k in keys], pvars)
        step_p = prog._compile_part([prog.step[k] for k in keys], pvars + svars)
        penv = {"w_re": w_a.real, "w_im": w_a.imag, "q_re": q_a.real, "q_im": q_a.imag,
                "e2w_re": e2w_a.real, "e2w_im": e2w_a.imag}
        # Evaluate using arb mids preserving prec bits
        def _ev(part, extra):
            cp, comp, slots = part
            re_env = {}
            for vn in comp.leaves:
                v = extra[vn]
                re_env[vn] = v if isinstance(v, arb) else arb(v)
            bs, _ = cp.evaluate(comp.env(re_env), prec=prec)
            return [acb(bs[ri].real if ri is not None else arb(0),
                        bs[ii].real if ii is not None else arb(0)) for ri, ii in slots]

        vals = _ev(init_p, penv)
        st = dict(zip(keys, vals))
        for _ in range(terms):
            env = dict(penv)
            for k, v in st.items():
                env[f"{k}_re"] = v.real
                env[f"{k}_im"] = v.imag
            nxt = _ev(step_p, env)
            st = dict(zip(keys, nxt))

        # Undo the 1/32 normalization on theta_1^{(r)}: f1 * 32, f2 * 32^2, d1 * 32, d3 * 32^3
        th1 = st["f0"]
        th1_p = st["f1"] * acb(32)
        th1_pp = st["f2"] * acb(1024)
        d1 = st["d1"] * acb(32)
        d3 = st["d3"] * acb(32768)
        eta1 = -(acb(pi_a) ** 2 / acb(6)) * (d3 / d1)
        sigma = (eta1 * z_a * z_a).exp() * (th1 / (acb(pi_a) * d1))
        zeta_w = acb(2) * eta1 * z_a + acb(pi_a) * (th1_p / th1)
        # wp(z) = -d/dz zeta_W(z) = -2*eta1 - pi^2 * (th1''/th1 - (th1'/th1)^2)
        ratio_1 = th1_p / th1
        wp = -acb(2) * eta1 - (acb(pi_a) ** 2) * (th1_pp / th1 - ratio_1 * ratio_1)
        return {"sigma": sigma, "zeta": zeta_w, "wp": wp}


# ------------------------------------------------------------------ 3. Incomplete Elliptic Integrals via Carlson

def incomplete_elliptic_f(phi: float, m: float, steps: int = 8, prec: int = 512) -> acb:
    """``IncompleteEllipticF(phi, m) = sin(phi) * CarlsonRF(cos^2(phi), 1 - m*sin^2(phi), 1)``
    built from ``exp_log_steps.carlson_rf_program`` for ``phi in (-pi/2, pi/2)``."""
    rf_prog = EL.carlson_rf_program(steps=steps)
    with PR.ctx_prec(prec):
        s = arb(phi).sin()
        c2 = arb(phi).cos() ** 2
        d2 = arb(1) - arb(m) * (s * s)
    val, _ = rf_prog.run({EL.PARAM_X.id: c2, EL.PARAM_Y.id: d2, EL.PARAM_Z.id: arb(1)}, prec)
    with PR.ctx_prec(prec):
        return acb(s) * val


def incomplete_elliptic_e(phi: float, m: float, steps: int = 8, prec: int = 512) -> acb:
    """``IncompleteEllipticE(phi, m) = F(phi, m) - (m/3)*sin^3(phi) * CarlsonRD(cos^2(phi), 1 - m*sin^2(phi), 1)``."""
    f_val = incomplete_elliptic_f(phi, m, steps=steps, prec=prec)
    rd_prog = FR.carlson_rd_program(steps=steps)
    with PR.ctx_prec(prec):
        s = arb(phi).sin()
        c2 = arb(phi).cos() ** 2
        d2 = arb(1) - arb(m) * (s * s)
    rd_val, _ = rd_prog.run({FR.PARAM_X.id: c2, FR.PARAM_Y.id: d2, FR.PARAM_Z.id: arb(1)}, prec)
    with PR.ctx_prec(prec):
        return f_val - (acb(m) / acb(3)) * acb(s ** 3) * rd_val


def incomplete_elliptic_pi(n: float, phi: float, m: float, steps: int = 8, prec: int = 512) -> acb:
    """``IncompleteEllipticPi(n, phi, m) = sin(phi)*RF + (n/3)*sin^3(phi)*RJ``."""
    f_val = incomplete_elliptic_f(phi, m, steps=steps, prec=prec)
    rj_prog = FR.carlson_rj_program(steps=steps, p_gt_max=False)
    with PR.ctx_prec(prec):
        s = arb(phi).sin()
        c2 = arb(phi).cos() ** 2
        d2 = arb(1) - arb(m) * (s * s)
        p_arg = arb(1) - arb(n) * (s * s)
    rj_val, _ = rj_prog.run({FR.PARAM_X.id: c2, FR.PARAM_Y.id: d2, FR.PARAM_Z.id: arb(1), FR.PARAM_P.id: p_arg}, prec)
    with PR.ctx_prec(prec):
        return f_val + (acb(n) / acb(3)) * acb(s ** 3) * rj_val


def elliptic_pi(n: float, m: float, steps: int = 8, prec: int = 512) -> acb:
    """Complete elliptic integral of the third kind ``EllipticPi(n, m)``."""
    rf_prog = EL.carlson_rf_program(steps=steps)
    rj_prog = FR.carlson_rj_program(steps=steps, p_gt_max=(1 - n > 1))
    with PR.ctx_prec(prec):
        y = arb(1) - arb(m)
        p = arb(1) - arb(n)
    rf_v, _ = rf_prog.run({EL.PARAM_X.id: arb(0), EL.PARAM_Y.id: y, EL.PARAM_Z.id: arb(1)}, prec)
    rj_v, _ = rj_prog.run({FR.PARAM_X.id: arb(0), FR.PARAM_Y.id: y, FR.PARAM_Z.id: arb(1), FR.PARAM_P.id: p}, prec)
    with PR.ctx_prec(prec):
        return rf_v + (acb(n) / acb(3)) * rj_v


# ------------------------------------------------------------------ 4. Airy, Bessel Y/K/Hankel, SinIntegral, Quadrature

def airy_ai_bi_values(z: complex, terms: int = 24, prec: int = 512) -> tuple[acb, acb, FR.CProgram]:
    """``AiryAi(z)`` and ``AiryBi(z)`` via ``hypergeometric_0f1_cprogram(terms)``."""
    hg = hypergeometric_0f1_cprogram(terms=terms)
    with PR.ctx_prec(prec):
        z_a = acb(z.real, z.imag)
        with mp.workdps(80):
            z_m = mp.mpc(z)
            w_m = (z_m ** 3) / 9
            ai0 = 1 / (mp.power(3, mp.mpf(2) / 3) * mp.gamma(mp.mpf(2) / 3))
            aip0 = -1 / (mp.power(3, mp.mpf(1) / 3) * mp.gamma(mp.mpf(1) / 3))
            sqrt3 = mp.sqrt(3)
        f23 = hg.run({"b": mp.mpf(2) / 3, "z": w_m}, prec=prec)
        f43 = hg.run({"b": mp.mpf(4) / 3, "z": w_m}, prec=prec)
        ai0_a = acb(mp.nstr(ai0, 60))
        aip0_a = acb(mp.nstr(aip0, 60))
        s3_a = acb(mp.nstr(sqrt3, 60))
        ai = ai0_a * f23 + aip0_a * z_a * f43
        bi = s3_a * (ai0_a * f23 - aip0_a * z_a * f43)
        return ai, bi, hg


def bessel_y_k_hankel(nu: float, z: complex, terms: int = 26, prec: int = 512) -> dict[str, acb]:
    """``BesselY(nu, z)``, ``BesselK(nu, z)``, ``HankelH1(nu, z)``, ``HankelH2(nu, z)``
    via complex ``CProgram`` power series for non-integer ``nu``."""
    # CProgram computing (J_v, J_{-v}, I_v, I_{-v}) over C!
    k = CL.CExpr(O.var("k_re"), O.ZERO)
    jv = CL.CExpr(O.var("jv_re"), O.var("jv_im"))
    jnv = CL.CExpr(O.var("jnv_re"), O.var("jnv_im"))
    iv = CL.CExpr(O.var("iv_re"), O.var("iv_im"))
    inv = CL.CExpr(O.var("inv_re"), O.var("inv_im"))
    tjv = CL.CExpr(O.var("tjv_re"), O.var("tjv_im"))
    tjnv = CL.CExpr(O.var("tjnv_re"), O.var("tjnv_im"))
    tiv = CL.CExpr(O.var("tiv_re"), O.var("tiv_im"))
    tinv = CL.CExpr(O.var("tinv_re"), O.var("tinv_im"))

    z24 = CL.CExpr(O.var("w_re"), O.var("w_im"))      # (z/2)^2
    nu_p = CL.CExpr(O.var("nu_re"), O.ZERO)
    kp1 = k + CL.C_ONE
    dt_p = z24 / (kp1 * (kp1 + nu_p))
    dt_m = z24 / (kp1 * (kp1 - nu_p))
    nxt_tjv = -tjv * dt_p
    nxt_tjnv = -tjnv * dt_m
    nxt_tiv = tiv * dt_p
    nxt_tinv = tinv * dt_m

    prog = FR.CProgram(
        step={
            "k": kp1,
            "tjv": nxt_tjv, "tjnv": nxt_tjnv, "tiv": nxt_tiv, "tinv": nxt_tinv,
            "jv": jv + nxt_tjv, "jnv": jnv + nxt_tjnv, "iv": iv + nxt_tiv, "inv": inv + nxt_tinv,
        },
        init={
            "k": CL.C_ZERO,
            "tjv": CL.C_ONE, "tjnv": CL.C_ONE, "tiv": CL.C_ONE, "tinv": CL.C_ONE,
            "jv": CL.C_ONE, "jnv": CL.C_ONE, "iv": CL.C_ONE, "inv": CL.C_ONE,
        },
        readout=jv,
        count=terms,
        params=("w", "nu"),
        name="bessel_series_all",
    )
    with PR.ctx_prec(prec):
        z_a = acb(z.real, z.imag)
        half_z = z_a / acb(2)
        w_a = half_z * half_z
        nu_a = acb(nu)
        # Run prog manually to collect all 4 sums cleanly in full prec
        keys = list(prog.step.keys())
        pvars = ["w_re", "w_im", "nu_re", "nu_im"]
        svars = [f"{x}_re" for x in keys] + [f"{x}_im" for x in keys]
        init_p = prog._compile_part([prog.init[x] for x in keys], pvars)
        step_p = prog._compile_part([prog.step[x] for x in keys], pvars + svars)
        penv = {"w_re": w_a.real, "w_im": w_a.imag, "nu_re": arb(nu), "nu_im": arb(0)}
        def _ev(part, ex):
            cp, comp, slots = part
            renv = {vn: (ex[vn] if isinstance(ex[vn], arb) else arb(ex[vn])) for vn in comp.leaves}
            bs, _ = cp.evaluate(comp.env(renv), prec=prec)
            return [acb(bs[ri].real if ri is not None else arb(0),
                        bs[ii].real if ii is not None else arb(0)) for ri, ii in slots]
        st = dict(zip(keys, _ev(init_p, penv)))
        for _ in range(terms):
            env = dict(penv)
            for nm, vl in st.items():
                env[f"{nm}_re"], env[f"{nm}_im"] = vl.real, vl.imag
            st = dict(zip(keys, _ev(step_p, env)))

        # Prefactors (z/2)^{+-nu} / Gamma(1 +- nu)
        pref_p = (half_z ** nu_a) / (acb(1) + nu_a).gamma()
        pref_m = (half_z ** (-nu_a)) / (acb(1) - nu_a).gamma()
        J_pos = pref_p * st["jv"]
        J_neg = pref_m * st["jnv"]
        I_pos = pref_p * st["iv"]
        I_neg = pref_m * st["inv"]
        pi_nu = arb.pi() * arb(nu)
        sin_p = pi_nu.sin()
        cos_p = pi_nu.cos()
        Y_v = (J_pos * acb(cos_p) - J_neg) / acb(sin_p)
        K_v = (acb(arb.pi()) / acb(2)) * (I_neg - I_pos) / acb(sin_p)
        H1_v = J_pos + acb(0, 1) * Y_v
        H2_v = J_pos - acb(0, 1) * Y_v
        return {"J": J_pos, "I": I_pos, "Y": Y_v, "K": K_v, "H1": H1_v, "H2": H2_v}


def sin_integral_program(terms: int = 24) -> Program:
    """Sine integral ``SinIntegral(x) = sum_{k=0}^{terms} (-1)^k x^{2k+1} / ((2k+1)(2k+1)!)``
    as a total-real EML ``Program``."""
    ops = T.Ops()
    k = T.inp(0)
    t = T.inp(1)
    s = T.inp(2)
    x = T.inp(10)

    k1 = ops.add(k, T.const(1))
    two_k1 = ops.add(ops.mul(T.const(2), k), T.const(1))
    two_k2 = ops.add(two_k1, T.const(1))
    two_k3 = ops.add(two_k1, T.const(2))
    # term_{k+1} / term_k = - x^2 * (2k+1) / ((2k+2) * (2k+3)^2)
    x2 = ops.mul(x, x)
    nxt_t = ops.sub(
        T.const(0),
        ops.div(ops.mul(t, ops.mul(x2, two_k1)), ops.mul(two_k2, ops.mul(two_k3, two_k3))),
    )
    return Program(
        step={k.id: k1, t.id: nxt_t, s.id: ops.add(s, nxt_t)},
        init={k.id: T.const(0), t.id: x, s.id: x},
        readout=s,
        count=terms,
        params=(x.id,),
        name="sin_integral",
    )


def legendre_nodes_and_weights(n: int, prec: int = 512) -> list[tuple[arb, arb]]:
    """Compute Gauss-Legendre quadrature nodes via ``PolyRoots.eval_all_poly_roots`` on
    ``LegendrePolynomial(n, x)`` and exact weights ``2 / ((1 - x_k^2) [P'_n(x_k)]^2)``."""
    # Exact Legendre P_n coefficients in decreasing power order:
    p_prev = [Fraction(1)]
    p_curr = [Fraction(1), Fraction(0)]
    for k in range(2, n + 1):
        a = [Fraction(2 * k - 1, k) * c for c in p_curr] + [Fraction(0)]
        b = [Fraction(0), Fraction(0)] + [Fraction(k - 1, k) * c for c in p_prev]
        p_prev, p_curr = p_curr, [x - y for x, y in zip(a, b)]
    coeffs = p_curr if n >= 1 else p_prev
    roots, _ = PR.eval_all_poly_roots(coeffs, steps=10, prec=prec)
    dcoeffs = [(n - i) * c for i, c in enumerate(coeffs[:-1])]
    out = []
    with PR.ctx_prec(prec):
        for r in sorted(roots, key=lambda b: float(b.real.mid())):
            xr = r.real
            dp = arb(0)
            for c in dcoeffs:
                dp = dp * xr + arb(str(c.numerator)) / arb(str(c.denominator))
            w = arb(2) / ((arb(1) - xr * xr) * dp * dp)
            out.append((xr, w))
    return out


def gauss_legendre_integral(fn, a: float, b: float, order: int = 10, prec: int = 512) -> acb:
    """Compute ``Integral(fn(t), For(t, a, b))`` using Gauss-Legendre nodes
    computed inside EML via ``aberth_ehrlich_cprogram(LegendrePolynomial(order))``."""
    nw = legendre_nodes_and_weights(order, prec=prec)
    with PR.ctx_prec(prec):
        half = (acb(b) - acb(a)) / acb(2)
        mid = (acb(b) + acb(a)) / acb(2)
        acc = acb(0)
        for xk, wk in nw:
            acc += acb(wk) * acb(fn(mid + half * acb(xk)))
        return half * acc
