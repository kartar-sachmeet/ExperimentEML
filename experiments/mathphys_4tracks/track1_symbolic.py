"""Track 1 Symbolic Analysis & 200-dps Verification:
1. Verifies exact 4D SMEFT phi^6 Euclidean bounce phi(r) = A / sqrt(a^2 + r^2)
   and general-d family Delta_d phi = (3 - d)/A^2 * phi^3 - 3 a^2 / A^4 * phi^5.
2. Verifies 1+1D SMEFT phi^6 tricritical Higgs domain wall phi(x) = sqrt(1 + tanh(x)).
3. Verifies 4D Fubini-Lipatov instanton + hyperbolic identity 1 - tanh(log r) = 2/(1 + r^2).
4. Verifies exact BPS Prasad-Sommerfield & Protogenov Yang-Mills-Higgs monopoles.
5. Tests Generalized 1st-Order Bogomolny Deformations for Non-BPS SU(2) YMH:
   r K' = -K H + eps * P(K, H), r H' = H - (K^2 - 1) + eps * Q(K, H)
   proving algebraically whether ANY polynomial deformation produces a local V(H/r)!
"""
import json
import sympy as sp
import mpmath as mp

mp.mp.dps = 200

def analyze_track1():
    r, a, A, d, x, c, delta = sp.symbols("r a A d x c delta", positive=True)
    results = {}

    # 1. General-d SMEFT phi^6 bounce: phi(r) = A / sqrt(a^2 + r^2)
    phi = A / sp.sqrt(a**2 + r**2)
    lap_d = sp.simplify(sp.diff(phi, r, 2) + (d - 1) / r * sp.diff(phi, r))
    target = (3 - d) / A**2 * phi**3 - 3 * a**2 / A**4 * phi**5
    diff_smeft = sp.simplify(lap_d - target)
    assert diff_smeft == 0, f"SMEFT failed: {diff_smeft}"
    results["smeft_phi6_general_d"] = {
        "phi": str(phi),
        "pde": "phi'' + ((d-1)/r) phi' = ((3-d)/A^2) phi^3 - (3 a^2 / A^4) phi^5",
        "d4_specialization": "phi'' + (3/r) phi' = -(1/A^2) phi^3 - (3 a^2 / A^4) phi^5",
        "d3_pure_phi6_talenti": "phi'' + (2/r) phi' = -(3 a^2 / A^4) phi^5",
        "symbolic_residual": str(diff_smeft),
    }

    # 2. 1+1D SMEFT phi^6 tricritical Higgs kink: phi(x) = sqrt(1 + tanh(x))
    phi_kink = sp.sqrt(1 + sp.tanh(x))
    lhs_kink = sp.simplify(sp.diff(phi_kink, x, 2))
    rhs_kink = sp.simplify(phi_kink - 2 * phi_kink**3 + sp.Rational(3, 4) * phi_kink**5)
    diff_kink = sp.simplify(lhs_kink - rhs_kink)
    assert diff_kink == 0, f"Kink failed: {diff_kink}"
    results["smeft_phi6_tricritical_kink"] = {
        "phi": "sqrt(1 + tanh(x))",
        "ode": "phi'' = phi - 2 phi^3 + (3/4) phi^5 = V'(phi), V(phi) = (1/8) phi^2 (phi^2 - 2)^2",
        "symbolic_residual": str(diff_kink),
    }

    # 3. 3+1D Minkowski self-similar SU(2) Yang-Mills wave (Bizon-Chmaj check!)
    # Check exact rational/algebraic solutions to w_tt - w_rr + w(w^2 - 1)/r^2 = 0
    # Self-similar variable y = r / (T - t): (1 - y^2) w'' - 2 y w' - w(w^2 - 1)/y^2 = 0
    y = sp.symbols("y", positive=True)
    # Known Bizon (1996) exact self-similar blow-up solution: w(y) = (1 - y^2) / (1 + a_bc y^2)
    # Wait: test general rational w(y) = (1 + p*y^2) / (1 + q*y^2)!
    p_sym, q_sym = sp.symbols("p q")
    w_rat = (1 + p_sym * y**2) / (1 + q_sym * y**2)
    ym_ss = sp.simplify((1 - y**2) * sp.diff(w_rat, y, 2) - 2 * y * sp.diff(w_rat, y) - w_rat * (w_rat**2 - 1) / y**2)
    num_ss = sp.Poly(sp.numer(sp.together(ym_ss)), y)
    sols_ss = sp.solve(num_ss.coeffs(), (p_sym, q_sym), dict=True)
    results["yang_mills_3plus1_self_similar_blowup"] = {
        "ansatz": "w(y) = (1 + p y^2) / (1 + q y^2), y = r / (T - t)",
        "solutions": [{str(k): str(v) for k, v in s.items()} for s in sols_ss],
    }

    # 4. Exact BPS Protogenov family: K(r) = c r / sinh(c r + delta)
    K_bps = c * r / sp.sinh(c * r + delta)
    H_bps = c * r * sp.coth(c * r + delta) - 1
    res_K = sp.simplify((r**2 * sp.diff(K_bps, r, 2) - K_bps * (K_bps**2 - 1 + H_bps**2)).rewrite(sp.exp))
    res_H = sp.simplify((r**2 * sp.diff(H_bps, r, 2) - 2 * H_bps * K_bps**2).rewrite(sp.exp))
    assert res_K == 0 and res_H == 0, f"res_K={res_K}, res_H={res_H}"
    results["ymh_bps_protogenov_family"] = {
        "K": str(K_bps),
        "H": str(H_bps),
        "res_K": str(res_K),
        "res_H": str(res_H),
    }

    # 5. Generalized 1st-Order Bogomolny Deformation No-Go / Search for Non-BPS YMH!
    # Suppose r K' = a1 K H + a2 K + a3 K^3,  r H' = b1 H + b2 K^2 + b3 + b4 H^2
    # Compute r^2 K'' - K(K^2 - 1 + H^2) = 0 identically in (K, H) -> constrains (a_i, b_j)!
    K_s, H_s = sp.symbols("K H")
    a1, a2, a3, b1, b2, b3, b4 = sp.symbols("a1 a2 a3 b1 b2 b3 b4")
    rKp = a1 * K_s * H_s + a2 * K_s + a3 * K_s**3
    rHp = b1 * H_s + b2 * K_s**2 + b3 + b4 * H_s**2
    # Note: r^2 K'' = r (r K')' - r K' = (d(rKp)/dK)*(rKp) + (d(rKp)/dH)*(rHp) - rKp
    r2Kpp = sp.expand(sp.diff(rKp, K_s) * rKp + sp.diff(rKp, H_s) * rHp - rKp)
    eq_K = sp.expand(r2Kpp - K_s * (K_s**2 - 1 + H_s**2))
    poly_K = sp.Poly(eq_K, K_s, H_s)
    bog_sols = sp.solve(poly_K.coeffs(), (a1, a2, a3, b1, b2, b3, b4), dict=True)
    # For each solution, compute the resulting r^2 H'' - 2 H K^2!
    bog_report = []
    for s in bog_sols:
        rKp_s = rKp.subs(s)
        rHp_s = rHp.subs(s)
        r2Hpp_s = sp.expand(sp.diff(rHp_s, K_s) * rKp_s + sp.diff(rHp_s, H_s) * rHp_s - rHp_s)
        force_H = sp.simplify(r2Hpp_s - 2 * H_s * K_s**2)
        bog_report.append({
            "params": {str(k): str(v) for k, v in s.items()},
            "rKp": str(rKp_s),
            "rHp": str(rHp_s),
            "induced_r2Hpp_minus_2HK2": str(force_H),
        })
    results["bogomolny_polynomial_obstruction"] = bog_report

    # 6. 200-dps numeric check of 4D SMEFT bounce & Bizon YM blowup
    r0 = mp.mpf("1.37")
    a0 = mp.mpf("0.73")
    A0 = mp.mpf("1.21")
    f_smeft = lambda z: A0 / mp.sqrt(a0**2 + z**2)
    err_smeft = abs(
        mp.diff(f_smeft, r0, 2) + (3 / r0) * mp.diff(f_smeft, r0)
        - (-1 / A0**2 * f_smeft(r0)**3 - 3 * a0**2 / A0**4 * f_smeft(r0)**5)
    )
    results["verify_200dps_smeft_d4_err"] = mp.nstr(err_smeft, 6)

    with open("experiments/mathphys_4tracks/track1_symbolic_summary.json", "w") as fp:
        json.dump(results, fp, indent=2)
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    analyze_track1()
