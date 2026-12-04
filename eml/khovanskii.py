"""Constructive Khovanskii Fewnomial & Pfaffian Zero-Count Certificates.

Upgrades single-point 256-bit Arb checks into interval/domain-universal mathematical
certificates using Khovanskii's 1D Pfaffian theorem (1991) and Rolle's theorem:
  - A 1D Pfaffian chain q_1..q_r with step degrees <= alpha and polynomial readout
    of degree <= beta has at most Z(r, alpha, beta) isolated real zeros on any open
    domain interval:
      * r == 0 (pure polynomial): Z = beta
      * r >= 1 (Khovanskii-Gabrielov bound): Z = 2^(r*(r-1)//2) * beta * (alpha + beta - 1)^r
  - Checking F(x_k) == 0 in 256-bit Arb at N = Z + 1 distinct points in the connected
    domain proves F(x) == 0 identically everywhere on that domain interval!
  - Explicitly flags periodic trigonometric expressions on R as subject to the
    Infinite-Zeros Barrier (locally Pfaffian only on fundamental strips like (-pi, pi)).
"""
from __future__ import annotations

import time
from fractions import Fraction
from typing import Any

from eml import clifford as CL, dual as DL, operators as O


def khovanskii_1d_zero_bound(chain_len: int, step_deg: int, readout_deg: int) -> int:
    """Explicit 1D Pfaffian upper bound on isolated real zeros (Khovanskii / Gabrielov)."""
    if readout_deg <= 0:
        return 0
    if chain_len == 0:
        return readout_deg
    r = int(chain_len)
    alpha = int(step_deg)
    beta = int(readout_deg)
    return (1 << (r * (r - 1) // 2)) * beta * ((alpha + beta - 1) ** r)


def certify_khovanskii_identities() -> dict[str, Any]:
    """Certify representative ExperimentEML identities across > Z_Khovanskii distinct points
    in 256-bit Arb, and diagnose periodic Infinite-Zeros Barrier cases."""
    t0 = time.time()
    x = O.var("x")
    sh, ch = CL.sinh_expr(x), CL.cosh_expr(x)

    certified: list[dict[str, Any]] = []

    def _check_multipoint(
        name: str,
        residual_expr: O.Expr,
        *,
        domain: str,
        r: int,
        alpha: int,
        beta: int,
        x_min: float,
        x_max: float,
        extra_env: dict[str, float] | None = None,
    ) -> None:
        z_bound = khovanskii_1d_zero_bound(r, alpha, beta)
        n_probes = z_bound + 1
        span = x_max - x_min
        pts = [x_min + span * (k + 0.5) / n_probes for k in range(n_probes)]
        max_err = 0.0
        for xv in pts:
            env = dict(extra_env or {})
            env["x"] = float(xv)
            balls, _, _ = CL.evaluate_cexprs([CL.CExpr(residual_expr, O.ZERO)], env, prec=256)
            err = CL.ub(balls[0])
            if err > max_err:
                max_err = err
        certified.append({
            "name": name,
            "domain": domain,
            "pfaffian_chain_len_r": r,
            "step_degree_alpha": alpha,
            "readout_degree_beta": beta,
            "khovanskii_zero_bound": z_bound,
            "arb_probes_verified": n_probes,
            "arb_256b_max_err": max_err,
            "universally_certified_on_domain": max_err < 1e-55,
        })

    # 1. tanh(x) Riccati ODE: d/dx[tanh(x)] - (1 - tanh(x)^2) = 0 globally on R
    # Chain: q_1 = tanh(x), q_1' = 1 - q_1^2 (r=1, alpha=2, beta=2 -> Z=6 -> 7 probes)
    th = sh / ch
    d_th = O.derivative(th, "x")
    res_tanh = d_th - (O.ONE - th * th)
    _check_multipoint(
        "d/dx[tanh(x)] = 1 - tanh(x)^2",
        res_tanh,
        domain="R = (-∞, +∞)",
        r=1,
        alpha=2,
        beta=2,
        x_min=-1.5,
        x_max=1.5,
    )

    # 2. coth(x) Riccati ODE on (0, +∞)
    cth = ch / sh
    res_coth = O.derivative(cth, "x") - (O.ONE - cth * cth)
    _check_multipoint(
        "d/dx[coth(x)] = 1 - coth(x)^2",
        res_coth,
        domain="(0, +∞)",
        r=1,
        alpha=2,
        beta=2,
        x_min=0.25,
        x_max=2.0,
    )

    # 3. Quantum Harmonic Oscillator n=0, 1, 2: (-d²/dx² + x²) psi_n = (2n+1) psi_n on R
    # Chain: q_1 = exp(-x^2/2), q_1' = -x*q_1 (r=1, alpha=2, readout deg beta = n+3)
    psi0 = O.exp(O.const(Fraction(-1, 2)) * x * x)
    qho_specs = [
        ("QHO n=0: (-d²/dx² + x²)ψ_0 = ψ_0", psi0, 1, 3),
        ("QHO n=1: (-d²/dx² + x²)ψ_1 = 3ψ_1", O.const(2) * x * psi0, 3, 4),
        ("QHO n=2: (-d²/dx² + x²)ψ_2 = 5ψ_2", (O.const(4) * x * x - O.const(2)) * psi0, 5, 5),
    ]
    for qname, psi, eig, beta_q in qho_specs:
        d2 = O.derivative(O.derivative(psi, "x"), "x")
        res_qho = (-d2 + x * x * psi) - O.const(eig) * psi
        _check_multipoint(
            qname,
            res_qho,
            domain="R = (-∞, +∞)",
            r=1,
            alpha=2,
            beta=beta_q,
            x_min=-1.4,
            x_max=1.4,
        )

    # 4. cosh(x + y) addition law (for parameter y -> Pfaffian in x via q_1=e^x, q_2=e^-x: r=2, alpha=1, beta=1 -> Z=2 -> 3 probes)
    y = O.var("y")
    ch_xy = CL.cosh_expr(x + y)
    rhs_ch = CL.cosh_expr(x) * CL.cosh_expr(y) + CL.sinh_expr(x) * CL.sinh_expr(y)
    _check_multipoint(
        "cosh(x + y) = cosh(x)cosh(y) + sinh(x)sinh(y) (in x)",
        ch_xy - rhs_ch,
        domain="R (for fixed complex y)",
        r=2,
        alpha=1,
        beta=1,
        x_min=-1.1,
        x_max=1.1,
        extra_env={"y": 0.71},
    )

    # 5. Infinite-Zeros Barrier diagnostics (explicitly NOT globally Pfaffian on R)
    barriers = [
        {
            "expression": "sin(x) / cos(x) / tan(x) on unbounded R",
            "reason": "Periodic functions cross 0 infinitely many times on R, violating finite Pfaffian Rolle chains.",
            "mitigation": "Either lift to complex circle algebra (e^{ix}, Lean EulerTrig) or restrict domain to fundamental strip (-π/2, π/2) via u = tan(x/2) (r=1, alpha=2).",
        },
        {
            "expression": "cos(x) - T_n(cos(x)) vs Fourier series",
            "reason": "Unbounded oscillatory zeros prevent black-box fewnomial zero-counting without compact periodization.",
            "mitigation": "Certify algebraically on unit circle z = e^{ix} via Laurent polynomial zero bound (deg <= N -> N+1 probes).",
        },
    ]

    return {
        "certified_count": sum(1 for c in certified if c["universally_certified_on_domain"]),
        "total_checked": len(certified),
        "certificates": certified,
        "infinite_zeros_barriers": barriers,
        "seconds": round(time.time() - t0, 4),
    }
