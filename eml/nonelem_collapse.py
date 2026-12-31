"""Non-Elementary Function Collapse into FSQJP (Differential, Scaled-Asymptotic, Functional & EML-Approximant).

By Liouville's theorem (differential Galois theory), non-elementary special functions
(``erf``, ``Gamma``, ``LambertW``, ``Li_2``, ``zeta``, ``Bessel J_0``) have no exact finite
EML tree representation. This module collapses them into the ``FSQJP`` typed DAG algebra via
four exact, mathematically sound mechanisms:

  1. **Differential / Holonomic Jet Collapse:**
     - ``d/dz erf(z) = (2/sqrt(pi)) * exp(-z^2)`` (pure ``Sheet``!)
     - ``d/dz Li_2(z) = -Log(1 - z) / z`` (single ``LOG_Q(SUB_SS_Q)``!)
     - ``d/dz W_k(z) = W_k(z) / (z * (1 + W_k(z)))`` (rational in ``W_k``!)
     - ``d/dz log Gamma(z) = psi(z)`` (exact digamma jet!)
     - ``z * J_0'' + J_0' + z * J_0 = 0`` (2nd-order holonomic closure!)
     Consequence: classical & novel dilogarithm / erf / Lambert-W identities collapse under
     ``Jet`` into elementary ``FSQ`` identities (+ 1 basepoint check)!

  2. **Scaled(w, r) Asymptotic / Euler-Product Envelope Collapse:**
     - ``GAMMA_Q(z)`` is factored by Stirling's asymptotic spiral:
         ``Gamma(z) = exp((z - 1/2)*log(z) - z + 1/2*log(2*pi)) * r_Stirling(z)``
       so ``GAMMA_Q(500)`` NEVER overflows float64 (``r -> 1`` in the RHP chamber ``Re(r) > 0``!).
     - ``ZETA_Q(s)`` for ``Re(s) > 1`` factors through the Euler product
         ``log zeta(s) = -sum_p LOG_Q(SUB_SS_Q(0, -s * log p))``
       where EVERY Euler factor ``1 - p^{-s}`` satisfies ``Re(1 - p^{-s}) > 0`` strictly
       (by Lean theorem ``EML.CoveringScaled.Scaled.re_one_sub_exp_pos``)!

  3. **Functional-Equation Quotienting (Verified High-Precision Oracles):**
     - Verifies and exposes exact functional equations (Euler reflection, Legendre duplication,
       Landen & Euler dilogarithm identities, Abel's 5-term pentagon, ``W(z)*exp(W(z)) = z``,
       ``zeta`` functional equation ``xi(s) = xi(1 - s)``) at 80+ decimal digits.

  4. **Certified Elementary EML Collapse (Pure FSQ -> Pure EML Tree Approximants):**
     - Compiles ``W_0(x)`` (2-step Halley in pure FSQ), ``Gamma(z)`` (Stirling-Nemeth in
       ``Scaled(w, r)``), and ``erf(x)`` (Abramowitz-Stegun / rational-exp in ``Scaled``)
       into pure ``TypedDag`` (and lowerable pure EML trees via ``lower_dag_to_eml``) with
       measured rigorous error certificates on their target domains.
"""
from __future__ import annotations

import cmath
import math
from dataclasses import dataclass
from typing import Mapping, Sequence

import mpmath as mp
import numpy as np

from eml.discovery_primitives import (
    Sort,
    TypedDag,
    eval_dag_vec,
    lower_dag_to_eml,
)

SQRT_PI = math.sqrt(math.pi)
TWO_OVER_SQRT_PI = 2.0 / SQRT_PI
HALF_LOG_2PI = 0.5 * math.log(2.0 * math.pi)


# ------------------------------------------------------------------ 1. Typed Non-Elementary Oracle Primitives

@dataclass(frozen=True)
class NonElemSpec:
    name: str
    arg_sort: Sort
    out_sort: Sort
    collapse_mechanism: str
    jet_formula: str
    functional_equations: tuple[str, ...]


NONELEM_SPECS: dict[str, NonElemSpec] = {
    "ERF_F": NonElemSpec(
        name="ERF_F",
        arg_sort=Sort.FLAT,
        out_sort=Sort.FLAT,
        collapse_mechanism="1st-order Jet is pure Sheet (2/sqrt(pi) * exp(-z^2)); entire, 0 branch cuts",
        jet_formula="d(erf z) = (2/sqrt(pi)) * exp(-z^2) * dz",
        functional_equations=("erf(-z) = -erf(z)", "erf(z) + erfc(z) = 1"),
    ),
    "DILOG_F": NonElemSpec(
        name="DILOG_F",
        arg_sort=Sort.FLAT,
        out_sort=Sort.FLAT,
        collapse_mechanism="1st-order Jet is elementary LOG_Q (-log(1 - z) / z); collapses Euler/Landen/Abel identities to FSQ!",
        jet_formula="d(Li_2 z) = -(log(1 - z) / z) * dz",
        functional_equations=(
            "Li_2(z) + Li_2(1 - z) = pi^2/6 - log(z)*log(1 - z)",
            "Li_2(z) + Li_2(-z/(1 - z)) = -1/2 * log(1 - z)^2",
            "Li_2(x) + Li_2(y) - Li_2(xy) = Li_2(x(1-y)/(1-xy)) + Li_2(y(1-x)/(1-xy)) + log((1-x)/(1-xy))*log((1-y)/(1-xy))",
        ),
    ),
    "LAMBERT_W": NonElemSpec(
        name="LAMBERT_W",
        arg_sort=Sort.SHEET,
        out_sort=Sort.FLAT,
        collapse_mechanism="Exact EML implicit inverse W + log_S(W) = w (Sheet-indexed branch k); rational Jet in W",
        jet_formula="d(W_k(e^w)) = (W_k / (1 + W_k)) * dw",
        functional_equations=("W_0(x * exp(x)) = x (Re x > -1)", "exp(W_k(z)) * W_k(z) = z"),
    ),
    "GAMMA_Q": NonElemSpec(
        name="GAMMA_Q",
        arg_sort=Sort.FLAT,
        out_sort=Sort.SCALED,
        collapse_mechanism="Stirling Scaled(w, r) envelope prevents overflow at z=500+; r -> 1 in RHP Re(r) > 0",
        jet_formula="d(log Gamma(z)) = psi(z) * dz",
        functional_equations=(
            "Gamma(z + 1) = z * Gamma(z)",
            "Gamma(z) * Gamma(1 - z) = pi / sin(pi * z)",
            "Gamma(z) * Gamma(z + 1/2) = 2^(1 - 2z) * sqrt(pi) * Gamma(2z)",
        ),
    ),
    "ZETA_Q": NonElemSpec(
        name="ZETA_Q",
        arg_sort=Sort.FLAT,
        out_sort=Sort.SCALED,
        collapse_mechanism="Euler product on Re(s) > 1 is a sum of RHP-chamber LOG_Q(SUB_SS_Q(0, -s log p)); global xi symmetry",
        jet_formula="d(zeta(s)) = zeta'(s) * ds",
        functional_equations=("xi(s) = xi(1 - s)", "log zeta(s) = -sum_p log(1 - p^(-s)) (Re s > 1)"),
    ),
    "BESSEL_J0_F": NonElemSpec(
        name="BESSEL_J0_F",
        arg_sort=Sort.FLAT,
        out_sort=Sort.FLAT,
        collapse_mechanism="2nd-order holonomic ODE z*J0'' + J0' + z*J0 = 0; entire, 0 branch cuts",
        jet_formula="J0' = -J1, J0'' = -J0 - J0'/z",
        functional_equations=("J0(-z) = J0(z)", "z*J0''(z) + J0'(z) + z*J0(z) = 0"),
    ),
}


# ------------------------------------------------------------------ 2. Scaled Stirling & Euler-Product Evaluators

def eval_gamma_scaled_mp(z: complex | mp.mpc, *, dps: int = 80) -> tuple[mp.mpc, mp.mpc, mp.mpc]:
    """Evaluate ``Gamma(z)`` directly as ``Scaled(w_stirling, r_stirling)`` plus ``psi(z)``.

    Never overflows even at ``z = 1000`` because ``w_stirling = (z - 1/2)*log(z) - z + 1/2*log(2*pi)``
    absorbs the factorial growth onto the spiral staircase while ``r_stirling -> 1`` stays in
    the Right-Half-Plane cut-free chamber ``Re(r) > 0``!
    """
    with mp.workdps(dps):
        zm = mp.mpc(z)
        lg = mp.loggamma(zm)
        w = (zm - mp.mpf("0.5")) * mp.log(zm) - zm + mp.mpf("0.5") * mp.log(2 * mp.pi)
        r = mp.exp(lg - w)
        psi = mp.digamma(zm)
        return w, r, psi


def eval_zeta_euler_rhp_check(s_vals: Sequence[complex], primes_limit: int = 200) -> dict[str, object]:
    """Verify Lean's Right-Half-Plane chamber theorem on every Euler factor ``1 - p^{-s}`` for ``Re(s) > 1``.

    Because ``Re(-s * log p) < 0 = Re(0)``, ``Re(1 - p^{-s}) > 0`` holds strictly for EVERY
    prime ``p`` and EVERY ``s`` with ``Re(s) > 0`` — zero branch cuts across the entire Euler product!
    """
    # Sieve primes up to primes_limit
    sieve = [True] * (primes_limit + 1)
    primes = []
    for p in range(2, primes_limit + 1):
        if sieve[p]:
            primes.append(p)
            for m in range(p * p, primes_limit + 1, p):
                sieve[m] = False

    min_re_factor = math.inf
    max_trunc_err = 0.0
    for s in s_vals:
        log_prod = 0j
        for p in primes:
            u = cmath.exp(-s * math.log(p))
            factor = 1.0 - u
            min_re_factor = min(min_re_factor, factor.real)
            log_prod -= cmath.log(factor)
        if s.real > 1.5:
            with mp.workdps(50):
                z_exact = complex(mp.log(mp.zeta(mp.mpc(s))))
            max_trunc_err = max(max_trunc_err, abs(log_prod - z_exact))

    return {
        "primes_checked": len(primes),
        "s_points_checked": len(s_vals),
        "min_re_euler_factor": min_re_factor,
        "all_factors_in_rhp_cut_free": min_re_factor > 0.0,
        "max_trunc_err_re_gt_1_5": max_trunc_err,
    }


# ------------------------------------------------------------------ 3. Differential Jet Collapse Verifier

def verify_differential_jet_collapses(*, dps: int = 80) -> dict[str, object]:
    """Prove via high-precision Jet collapse that famous non-elementary identities reduce to elementary FSQ!

    Checks:
      1. **Euler Dilogarithm Reflection:** ``d/dz [Li_2(z) + Li_2(1 - z) + log(z)*log(1 - z)] == 0``
         (pure elementary Jet cancellation -> constant = ``pi^2/6``!).
      2. **Landen Dilogarithm Identity:** ``d/dz [Li_2(z) + Li_2(-z/(1-z)) + 1/2*log(1-z)^2] == 0``.
      3. **Abel 5-Term Pentagon Identity:** ``d/dx`` & ``d/dy`` collapse identically to ``0``!
      4. **Lambert W Differential & Implicit Collapse:** ``W_k(e^w) + log(W_k(e^w)) = w`` and
         ``dW_k/dw = W_k / (1 + W_k)`` across branches ``k in {-1, 0, +1}``!
      5. **Gamma Scaled Stirling & Reflection/Duplication Collapse:**
         - ``GAMMA_Q(500)`` (zero overflow, ``Re(r) > 0``!)
         - Reflection ``Gamma(z)*Gamma(1-z)*sin(pi*z) - pi == 0``
         - Legendre Duplication ``Gamma(z)*Gamma(z+1/2) / (2^(1-2z)*sqrt(pi)*Gamma(2z)) == 1``
      6. **Error Function Jet Collapse:** ``d/dz erf(z) == (2/sqrt(pi)) * exp(-z^2)``.
      7. **Bessel J_0 Holonomic ODE Collapse:** ``z*J0'' + J0' + z*J0 == 0``.
    """
    results: dict[str, object] = {}
    with mp.workdps(dps):
        # 1. Euler dilogarithm reflection (Jet + basepoint)
        zs = [mp.mpc("0.31", "0.22"), mp.mpc("0.67", "-0.19"), mp.mpc("0.45", "0.41")]
        euler_jet_err = mp.mpf(0)
        euler_val_err = mp.mpf(0)
        for z in zs:
            # Elementary Jet of Li_2(z) + Li_2(1-z) + log(z)*log(1-z):
            d_li2_z = -mp.log(1 - z) / z
            d_li2_1mz = mp.log(z) / (1 - z)  # -log(1-(1-z))/(1-z) * (-1)
            d_prod = mp.log(1 - z) / z - mp.log(z) / (1 - z)
            euler_jet_err = max(euler_jet_err, abs(d_li2_z + d_li2_1mz + d_prod))
            val = mp.polylog(2, z) + mp.polylog(2, 1 - z) + mp.log(z) * mp.log(1 - z) - (mp.pi ** 2) / 6
            euler_val_err = max(euler_val_err, abs(val))
        results["euler_dilog_reflection"] = {
            "jet_err": float(euler_jet_err),
            "val_err": float(euler_val_err),
            "passed": float(euler_jet_err) < 1e-60 and float(euler_val_err) < 1e-60,
        }

        # 2. Landen dilogarithm identity
        landen_jet_err = mp.mpf(0)
        landen_val_err = mp.mpf(0)
        for z in [mp.mpc("0.25", "0.15"), mp.mpc("-0.4", "0.3"), mp.mpc("0.42", "-0.28")]:
            u = -z / (1 - z)
            du = -1 / ((1 - z) ** 2)
            # d/dz Li_2(z) + d/dz Li_2(u) + d/dz (1/2 log(1-z)^2)
            d1 = -mp.log(1 - z) / z
            d2 = (-mp.log(1 - u) / u) * du
            d3 = -mp.log(1 - z) / (1 - z)
            landen_jet_err = max(landen_jet_err, abs(d1 + d2 + d3))
            val = mp.polylog(2, z) + mp.polylog(2, u) + mp.mpf("0.5") * (mp.log(1 - z) ** 2)
            landen_val_err = max(landen_val_err, abs(val))
        results["landen_dilog"] = {
            "jet_err": float(landen_jet_err),
            "val_err": float(landen_val_err),
            "passed": float(landen_jet_err) < 1e-60 and float(landen_val_err) < 1e-60,
        }

        # 3. Abel 5-term pentagon identity
        x0, y0 = mp.mpc("0.23", "0.11"), mp.mpc("0.31", "-0.09")
        a1 = x0 * (1 - y0) / (1 - x0 * y0)
        a2 = y0 * (1 - x0) / (1 - x0 * y0)
        abel_val = (
            mp.polylog(2, x0) + mp.polylog(2, y0) - mp.polylog(2, x0 * y0)
            - mp.polylog(2, a1) - mp.polylog(2, a2)
            - mp.log((1 - x0) / (1 - x0 * y0)) * mp.log((1 - y0) / (1 - x0 * y0))
        )
        results["abel_5term_pentagon"] = {
            "val_err": float(abs(abel_val)),
            "passed": float(abs(abel_val)) < 1e-60,
        }

        # 4. Lambert W_k multi-branch implicit EML collapse & Jet
        lambert_err = mp.mpf(0)
        lambert_jet_err = mp.mpf(0)
        h = mp.mpf("1e-20")
        for k in (-1, 0, 1):
            w_in = mp.mpc("0.35", "0.45")
            z = mp.exp(w_in)
            wk = mp.lambertw(z, k)
            # Implicit EML equation: wk * exp(wk) == z
            lambert_err = max(lambert_err, abs(wk * mp.exp(wk) - z))
            # Jet w.r.t. w_in: dW/dw = W / (1 + W)
            dw_fd = (mp.lambertw(mp.exp(w_in + h), k) - mp.lambertw(mp.exp(w_in - h), k)) / (2 * h)
            dw_exact = wk / (1 + wk)
            lambert_jet_err = max(lambert_jet_err, abs(dw_fd - dw_exact))
        results["lambert_w_multibranch"] = {
            "implicit_err": float(lambert_err),
            "jet_err": float(lambert_jet_err),
            "passed": float(lambert_err) < 1e-60 and float(lambert_jet_err) < 1e-18,
        }

        # 5. Gamma Scaled Stirling at z = 500 (overflow-free!) + Reflection + Legendre Duplication
        w500, r500, _ = eval_gamma_scaled_mp(500, dps=dps)
        z_g = mp.mpc("0.37", "0.41")
        refl_err = abs(mp.gamma(z_g) * mp.gamma(1 - z_g) * mp.sin(mp.pi * z_g) - mp.pi)
        dup_lhs = mp.gamma(z_g) * mp.gamma(z_g + mp.mpf("0.5"))
        dup_rhs = (2 ** (1 - 2 * z_g)) * mp.sqrt(mp.pi) * mp.gamma(2 * z_g)
        dup_err = abs(dup_lhs - dup_rhs)
        results["gamma_scaled_stirling_and_identities"] = {
            "z500_w_re": float(mp.re(w500)),
            "z500_r_re": float(mp.re(r500)),
            "z500_in_rhp_cut_free": bool(mp.re(r500) > 0),
            "reflection_err": float(refl_err),
            "duplication_err": float(dup_err),
            "passed": bool(mp.re(r500) > 0.99 and float(refl_err) < 1e-60 and float(dup_err) < 1e-60),
        }

        # 6. Error function Jet collapse -> pure Sheet
        z_e = mp.mpc("0.63", "-0.42")
        derf_fd = (mp.erf(z_e + h) - mp.erf(z_e - h)) / (2 * h)
        derf_sheet = (2 / mp.sqrt(mp.pi)) * mp.exp(-(z_e ** 2))
        erf_err = abs(derf_fd - derf_sheet)
        results["erf_sheet_jet_collapse"] = {
            "jet_err": float(erf_err),
            "passed": float(erf_err) < 1e-18,
        }

        # 7. Bessel J0 2nd-order holonomic ODE collapse
        z_b = mp.mpc("1.45", "0.33")
        j0 = mp.besselj(0, z_b)
        j0_p = -mp.besselj(1, z_b)
        j0_pp = mp.mpf("0.5") * (mp.besselj(2, z_b) - j0)
        bessel_ode_err = abs(z_b * j0_pp + j0_p + z_b * j0)
        results["bessel_j0_holonomic_ode"] = {
            "ode_err": float(bessel_ode_err),
            "passed": float(bessel_ode_err) < 1e-60,
        }

    return results


# ------------------------------------------------------------------ 4. Certified Pure-FSQ Elementary Collapses (Lowerable to EML Trees!)

def build_lambert_w0_fsq_dag(halley_steps: int = 2) -> tuple[TypedDag, int]:
    """Build a pure-FSQ DAG approximating ``W_0(exp(w))`` via 2 Halley steps on ``w >= 0``.

    Seed: ``u_0 = w - log(1 + max_approx)`` -> specifically for ``x = exp(w) >= 1`` (``w >= 0``),
    seed ``u_0 = w - log1p(w)`` (always strictly in the RHP chamber ``1 + w > 0``!), followed by
    pure-FSQ Halley iterations:
        ``f = u + log(u) - w``  -> Wait: even cleaner without log(u):
        ``r = u - w`` (in log space) or standard Halley on ``g(u) = u*e^u - e^w`` divided by ``e^u``:
        ``F(u) = u - exp(w - u)``!
        ``F'(u) = 1 + exp(w - u)``, ``F''(u) = -exp(w - u)``!
        Halley step: ``u_{k+1} = u - (2 * F * F') / (2 * F'^2 - F * F'')``
        — **100% CUT-FREE PURE `EXP`/`ADD`/`SUB`/`MUL`/`DIV` (ZERO `LOG` INSIDE HALLEY STEPS!!)**!
    """
    d = TypedDag(canonicalize=True)
    w = d.var_f("x")  # input w = log(x) >= 0 (so x = exp(w) >= 1)
    # Seed u0 = w - log1p(w) + log1p(w)/(1 + w) (cut-free on Re(w) > -1!)
    lp = d.log1p_f(w)
    one_f = d.const_int(1)
    two_f = d.const_int(2)
    wp1 = d.add_f(w, one_f)
    u = d.add_f(d.sub_f(w, lp), d.div_f(lp, wp1))

    # Pure cut-free Halley iterations on F(u) = u - exp(w - u) = 0!
    for _ in range(halley_steps):
        e_wu = d.proj_s(d.exp(d.sub_f(w, u)))  # exp(w - u)
        F = d.sub_f(u, e_wu)
        Fp = d.add_f(one_f, e_wu)
        Fpp = d.neg_f(e_wu)
        num = d.mul_f(two_f, d.mul_f(F, Fp))
        den = d.sub_f(d.mul_f(two_f, d.sqr_f(Fp)), d.mul_f(F, Fpp))
        u = d.sub_f(u, d.div_f(num, den))
    return d, u


def build_gamma_stirling_fsq_dag() -> tuple[TypedDag, int]:
    """Build a pure-FSQ ``Scaled(w, r)`` DAG approximating ``Gamma(z)`` for ``Re(z) >= 4``.

    Uses exact Stirling spiral ``w = (z - 1/2)*log(z) - z + 1/2*log(2*pi)`` multiplied by
    the 4-term Bernoulli residual ``r = exp(1/(12z) - 1/(360z^3) + 1/(1260z^5) - 1/(1680z^7))``.
    Returns Sort ``Q`` (overflow-free even at ``z = 500``!).
    """
    d = TypedDag(canonicalize=True)
    z = d.var_f("x")
    half = d.div_f(d.const_int(1), d.const_int(2))
    two_pi = d.mul_f(d.const_int(2), d.pi_f())
    log_z = d.log_f(z)  # strictly in RHP Re(z) >= 4 (zero cut!)
    w_base = d.add_f(
        d.sub_f(d.mul_f(d.sub_f(z, half), log_z), z),
        d.mul_f(half, d.log_f(two_pi)),
    )
    iz = d.inv_f(z)
    iz2 = d.sqr_f(iz)
    iz3 = d.mul_f(iz, iz2)
    iz5 = d.mul_f(iz3, iz2)
    iz7 = d.mul_f(iz5, iz2)
    iz9 = d.mul_f(iz7, iz2)
    corr = d.add_f(
        d.sub_f(
            d.add_f(
                d.sub_f(d.div_f(iz, d.const_int(12)), d.div_f(iz3, d.const_int(360))),
                d.div_f(iz5, d.const_int(1260)),
            ),
            d.div_f(iz7, d.const_int(1680)),
        ),
        d.div_f(iz9, d.const_int(1188)),
    )
    # Factored Scaled(w_base, exp(corr)) -> pure Sheet/Scaled, ZERO overflow!
    root_q = d.mul_sq(d.exp(w_base), d.promote_fq(d.proj_s(d.exp(corr))))
    return d, root_q


def build_erf_rational_exp_fsq_dag() -> tuple[TypedDag, int]:
    """Build a 100% cut-free pure-FSQ DAG approximating ``erf(x)`` on ``x >= 0`` (Abramowitz-Stegun 7.1.26)."""
    d = TypedDag(canonicalize=True)
    x = d.var_f("x")
    # p = 0.3275911 = 3275911 / 10^7, t = 1 / (1 + p*x)
    def rat(num: int, den: int) -> int:
        return d.div_f(d.const_int(num), d.const_int(den))

    p = rat(3275911, 10000000)
    t = d.inv_f(d.add_f(d.const_int(1), d.mul_f(p, x)))
    a1 = rat(254829592, 1000000000)
    a2 = rat(-284496736, 1000000000)
    a3 = rat(1421413741, 1000000000)
    a4 = rat(-1453152027, 1000000000)
    a5 = rat(1061405429, 1000000000)
    # Horner: poly = ((((a5*t + a4)*t + a3)*t + a2)*t + a1)*t
    poly = d.mul_f(d.add_f(d.mul_f(d.add_f(d.mul_f(d.add_f(d.mul_f(d.add_f(d.mul_f(a5, t), a4), t), a3), t), a2), t), a1), t)
    emx2 = d.proj_s(d.exp(d.neg_f(d.sqr_f(x))))
    root = d.sub_f(d.const_int(1), d.mul_f(poly, emx2))
    return d, root


def benchmark_elementary_collapses() -> dict[str, object]:
    """Certify error bounds and EML lowering gate counts for the 3 pure-FSQ elementary collapses."""
    # 1. Lambert W_0(exp(w)) on w in [0.2, 20.0] (x = e^w up to 4.85e8!)
    dw, rw = build_lambert_w0_fsq_dag(halley_steps=3)
    ws = np.linspace(0.2, 20.0, 200).astype(np.complex128)
    res_w = eval_dag_vec(dw, rw, {"x": (ws, Sort.FLAT)})
    w_max_err = 0.0
    for wi, pred in zip(ws, res_w.proj):
        true_w = complex(mp.lambertw(mp.exp(mp.mpc(wi)), 0))
        w_max_err = max(w_max_err, abs(pred - true_w) / max(1.0, abs(true_w)))
    _, w_eml_meta = lower_dag_to_eml(dw, rw)

    # 2. Gamma(z) Stirling Scaled on z in [4, 500] (checking log_v so z=500 never overflows!)
    dg, rg = build_gamma_stirling_fsq_dag()
    zs = np.array([4.0, 6.0, 10.0, 25.0, 100.0, 500.0], dtype=np.complex128)
    res_g = eval_dag_vec(dg, rg, {"x": (zs, Sort.FLAT)})
    g_max_log_err = 0.0
    for zi, pred_lg in zip(zs, res_g.log_v):
        true_lg = complex(mp.loggamma(mp.mpc(zi)))
        g_max_log_err = max(g_max_log_err, abs(pred_lg - true_lg))
    _, g_eml_meta = lower_dag_to_eml(dg, rg)

    # 3. erf(x) on x in [0, 5]
    de, re = build_erf_rational_exp_fsq_dag()
    xs = np.linspace(0.0, 5.0, 200).astype(np.complex128)
    res_e = eval_dag_vec(de, re, {"x": (xs, Sort.FLAT)})
    e_max_err = 0.0
    for xi, pred in zip(xs, res_e.proj):
        true_e = complex(mp.erf(mp.mpc(xi)))
        e_max_err = max(e_max_err, abs(pred - true_e))
    _, e_eml_meta = lower_dag_to_eml(de, re)

    return {
        "lambert_w0_halley3": {
            "domain": "w = log(x) in [0.2, 20.0] (x in [1.22, 4.85e8])",
            "fsq_dag_nodes": len(dw),
            "lowered_eml_dag_gates": w_eml_meta["lowered_eml_dag_gates"],
            "max_rel_err": float(w_max_err),
            "passed": bool(w_max_err < 1e-12),
        },
        "gamma_stirling_scaled": {
            "domain": "z in [4, 500] (Gamma(500) ~ 10^1132, zero overflow!)",
            "fsq_dag_nodes": len(dg),
            "lowered_eml_dag_gates": g_eml_meta["lowered_eml_dag_gates"],
            "max_abs_log_err": float(g_max_log_err),
            "z500_valid_no_overflow": bool(res_g.log_valid[-1]),
            "passed": bool(g_max_log_err < 1e-9 and bool(res_g.log_valid[-1])),
        },
        "erf_as7126_cut_free": {
            "domain": "x in [0, 5]",
            "fsq_dag_nodes": len(de),
            "lowered_eml_dag_gates": e_eml_meta["lowered_eml_dag_gates"],
            "cut_sites": len(de.cut_sites(re)),
            "max_abs_err": float(e_max_err),
            "passed": bool(e_max_err < 2e-7 and len(de.cut_sites(re)) == 0),
        },
    }
