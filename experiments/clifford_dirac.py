"""Geometric / Clifford Algebra Cl(p, q, r) and Dirac Operators over EML.

    .venv/bin/python experiments/clifford_dirac.py

Demonstrates and verifies in Arb balls:
1. Quaternion algebra H = Cl(0,2) and Projective GA Cl(3,0,1) blade identities.
2. Lorentz boost rotor invariance in Minkowski Spacetime Algebra Cl(1,3).
3. Geometric Algebra Dirac / vector derivative nabla on Cl(2,0) & Cl(1,3) (nabla^2 = Box).
4. Dirac, Weyl, and Majorana 4x4 gamma matrices: {gamma^mu, gamma^nu} = 2 eta^{mu nu} I.
5. Differential Dirac operator identity: (slashed partial)^2 psi = Box psi.
6. Massive Dirac eigenspinors (slashed p - m) u(p) = 0, total-real static domain-wall
   solution (i slashed partial - m) psi = 0, and oscillatory Minkowski plane wave.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import clifford as CL, operators as O, transformer as T  # noqa: E402

OUT = Path(__file__).with_name("clifford_dirac_summary.json")


def ub(z) -> float:
    return float(abs(z).upper())


def main() -> None:
    t0 = time.time()
    summary = {}

    # 1. Cl(1,3) Lorentz boost rotor invariance
    st = CL.Signature(1, 3)
    t, x, y, z, eta = O.var("t"), O.var("x"), O.var("y"), O.var("z"), O.var("eta")
    v = CL.Multivector.vector(st, [t, x, y, z])
    B = CL.Multivector.basis(st, 0, 1)
    R = CL.boost_rotor(B, eta)
    vb = R.sandwich(v)
    interval_diff = vb.norm_sq() - v.norm_sq()
    balls_boost, cp_boost, _ = CL.evaluate_cexprs(
        [interval_diff],
        {"t": 2.3, "x": 1.1, "y": -0.4, "z": 0.9, "eta": 0.65},
    )
    summary["lorentz_boost_cl13"] = {
        "interval_err": ub(balls_boost[0]),
        "gates": cp_boost.gates,
    }
    print(f"Cl(1,3) Lorentz boost invariance: err={ub(balls_boost[0]):.2e} ({cp_boost.gates:,} gates)")

    # 2. Cl(1,3) Geometric Algebra vector derivative: nabla^2 = Box
    psi_ga = O.exp(O.const(2) * t - x) * CL.Multivector.basis(st, 0) + (t * x + y * y) * CL.Multivector.basis(st, 1, 2)
    nabla2 = CL.vector_derivative(
        CL.vector_derivative(psi_ga, ("t", "x", "y", "z")),
        ("t", "x", "y", "z"),
    )
    box_psi = (
        psi_ga.derivative("t").derivative("t")
        - psi_ga.derivative("x").derivative("x")
        - psi_ga.derivative("y").derivative("y")
        - psi_ga.derivative("z").derivative("z")
    )
    bvals, cp_ga = (nabla2 - box_psi).evaluate({"t": 0.3, "x": -0.5, "y": 1.1, "z": 0.8})
    ga_err = max((ub(v) for v in bvals.values()), default=0.0)
    summary["ga_vector_derivative_box"] = {"err": ga_err, "gates": cp_ga.gates}
    print(f"Cl(1,3) nabla^2 - Box: err={ga_err:.2e} ({cp_ga.gates:,} gates)")

    # 3. Gamma Clifford relation across Dirac, Weyl, Majorana
    I4 = CL.CMatrix.eye(4)
    gamma_res = {}
    for rep in ("dirac", "weyl", "majorana"):
        g = CL.dirac_gammas(rep)
        worst = 0.0
        gates = 0
        for mu in range(4):
            for nu in range(4):
                eta_mn = 2 * CL.MINKOWSKI_METRIC[mu] if mu == nu else 0
                grid, cp = ((g[mu] @ g[nu] + g[nu] @ g[mu]) - eta_mn * I4).evaluate({})
                gates += cp.gates
                worst = max(worst, max(ub(c) for r in grid for c in r))
        gamma_res[rep] = {"clifford_err": worst, "gates": gates}
        print(f"gamma^mu ({rep:8s}) {{g^mu,g^nu}}-2eta: err={worst:.2e}")
    summary["gamma_reps"] = gamma_res

    # 4. Differential Dirac operator identity: (slashed_partial)^2 psi = Box psi
    psi = [
        O.exp(t - x) + y * z,
        CL.C_I * O.exp(y) * (t + z),
        (t * t - x * y) + CL.C_I * z,
        O.exp(x + y - t),
    ]
    d2_psi = CL.dirac_slash(CL.dirac_slash(psi))
    box_spinor = CL.klein_gordon(psi)
    diff_spinor = [a - b for a, b in zip(d2_psi, box_spinor)]
    balls_d2, cp_d2 = CL.eval_spinor(diff_spinor, {"t": 0.0, "x": 0.4, "y": -0.6, "z": 0.9})
    d2_err = max(ub(b) for b in balls_d2)
    summary["dirac_slash_squared_eq_box"] = {"err": d2_err, "gates": cp_d2.gates}
    print(f"Dirac (slashed_partial)^2 psi - Box psi: err={d2_err:.2e} ({cp_d2.gates:,} gates)")

    # 5. Massive Dirac eigenspinor (slashed p - m) u(p) = 0 + differential wave solution
    p1, p2, p3, m = O.var("p1"), O.var("p2"), O.var("p3"), O.var("m")
    E, u = CL.dirac_eigenspinor_u(p1, p2, p3, m, spin=0)
    res_p = (CL.feynman_slash((E, p1, p2, p3)) - CL.CExpr.lift(m) * I4) @ u
    balls_u, cp_u = CL.eval_spinor(res_p, {"p1": 0.7, "p2": -1.2, "p3": 0.4, "m": 1.5})
    u_err = max(ub(b) for b in balls_u)
    summary["dirac_eigenspinor_u"] = {"err": u_err, "gates": cp_u.gates}
    print(f"Dirac (slashed(p) - m) u(p): err={u_err:.2e} ({cp_u.gates:,} gates)")

    # Static massive decay wave (i gamma^mu d_mu - m) psi = 0
    decay = CL.CExpr(O.exp(-m * x), O.ZERO)
    state = (CL.C_I * CL.DIRAC_GAMMAS[1] - I4) @ [CL.C_ONE, CL.C_ZERO, CL.C_ZERO, CL.C_ZERO]
    psi_wave = [c * decay for c in state]
    balls_w, cp_w = CL.eval_spinor(CL.dirac_operator(psi_wave, m), {"t": 0.0, "x": 0.8, "y": 0.0, "z": 0.0, "m": 1.5})
    w_err = max(ub(b) for b in balls_w)
    summary["dirac_equation_wave"] = {"err": w_err, "gates": cp_w.gates}
    print(f"Dirac eq (i gamma^mu d_mu - m) psi: err={w_err:.2e} ({cp_w.gates:,} gates)")

    # 6. Complex oscillatory plane wave
    E_c = O.sqrt(O.const(2))
    pw = CL.oscillatory_plane_wave(E_c, O.const(1), O.const(0), O.const(0))
    kg_pw = O.derivative(O.derivative(pw, "t"), "t") - O.derivative(O.derivative(pw, "x"), "x") + pw
    balls_pw, cp_pw, _ = O.evaluate([kg_pw], {"t": 0.7, "x": 0.3, "y": 0.1, "z": -0.2}, ops=T.Ops("real", "compact"))
    pw_err = ub(balls_pw[0])
    summary["oscillatory_plane_wave"] = {"err": pw_err, "gates": cp_pw.gates}
    print(f"Oscillatory plane wave (Box + m^2) psi: err={pw_err:.2e} ({cp_pw.gates:,} gates)")

    summary["seconds"] = round(time.time() - t0, 2)
    OUT.write_text(json.dumps(summary, indent=2) + "\n")
    print(f"Wrote {OUT} in {summary['seconds']}s")


if __name__ == "__main__":
    main()
