"""Exact Pauli <-> Cl(3,0)^+, Spin(3) Rotor, and Relativistic Cl(1,3) Dirac Verification.

Builds directly on ``eml.clifford``, ``eml.operators``, ``eml.algebra_layer``,
and ``eml.quat_tree`` to certify every spinor correspondence and physical
invariant in 256-bit Arb ball arithmetic (``CERTIFIED_ARB_256B``).

Basis & Sign Convention (transparently verified against ``eml.clifford``):
    In ``eml.clifford.Signature(3, 0, 0)``, basis vectors are 0-indexed
    ``(e0, e1, e2)`` corresponding to physics ``(e_1, e_2, e_3)`` with
    ``e_k^2 = +1``.

    For a Pauli spinor ``psi = (a + i*b, c + i*d)^T in C^2``, the exact
    even-subalgebra map to ``Cl(3,0)^+`` is:
        Psi = a + b * e_{12} + c * e_{13} + d * e_{23}
            = a + b * (e0*e1) + c * (e0*e2) + d * (e1*e2).

    Under this map (zero sign flips required!):
    - ``i * psi  <->  Psi * e_{12}`` (right multiplication by spin-plane bivector)
    - ``sigma_k * psi  <->  e_k * Psi * e_3`` for k in {1, 2, 3}
    - ``<psi|psi>  =  Psi * ~Psi  =  a^2 + b^2 + c^2 + d^2``
    - ``Psi * e_3 * ~Psi  =  <psi|sigma_x|psi> e_1 + <psi|sigma_y|psi> e_2 + <psi|sigma_z|psi> e_3``
      (exact zero pseudoscalar ``e_{123}`` component!)
    - Spatial rotation by angle ``theta`` around unit axis ``n = (nx, ny, nz)``:
      ``U(n, theta) = cos(theta/2) I - i sin(theta/2) (n . sigma)`` corresponds
      exactly to left multiplication by the ``Spin(3)`` rotor:
      ``R(n, theta) = cos(theta/2) - sin(theta/2) * (n . e) * I_3``
      ``            = cos(theta/2) - sin(theta/2) * (nx e_{23} - ny e_{13} + nz e_{12})``.
"""
from __future__ import annotations

import math
from typing import Any

import mpmath as mp
import numpy as np
from flint import acb, arb, ctx

from eml import algebra_layer as AL, clifford as CL, operators as O, quat_tree as QT

SIG_CL30 = CL.Signature(3, 0, 0)
SIG_CL13 = CL.Signature(1, 3, 0)


def cl30_basis() -> dict[str, CL.Multivector]:
    """Return canonical 1-indexed physics blades ``e1, e2, e3, e12, e13, e23, I3`` in ``Cl(3,0)``."""
    e1 = CL.Multivector.basis(SIG_CL30, 0)
    e2 = CL.Multivector.basis(SIG_CL30, 1)
    e3 = CL.Multivector.basis(SIG_CL30, 2)
    return {
        "e1": e1,
        "e2": e2,
        "e3": e3,
        "e12": e1 * e2,
        "e13": e1 * e3,
        "e23": e2 * e3,
        "I3": e1 * e2 * e3,
    }


def pauli_spinor_cmatrix(a: O.Expr, b: O.Expr, c: O.Expr, d: O.Expr) -> CL.CMatrix:
    """Build 2x1 symbolic Pauli spinor ``psi = (a + i*b, c + i*d)^T``."""
    return CL.CMatrix([[CL.CExpr(a, b)], [CL.CExpr(c, d)]])


def pauli_to_cl30_even(a: O.Expr, b: O.Expr, c: O.Expr, d: O.Expr) -> CL.Multivector:
    """Map Pauli spinor ``(a + i*b, c + i*d)^T`` to ``Cl(3,0)^+``: ``a + b e12 + c e13 + d e23``."""
    B = cl30_basis()
    return (
        CL.Multivector.scalar(SIG_CL30, a)
        + b * B["e12"]
        + c * B["e13"]
        + d * B["e23"]
    )


def pauli_cmatrix_to_cl30_even(psi: CL.CMatrix) -> CL.Multivector:
    """Convert any 2x1 symbolic ``CMatrix`` spinor into its ``Cl(3,0)^+`` multivector."""
    u = psi.rows[0][0]
    v = psi.rows[1][0]
    return pauli_to_cl30_even(u.re, u.im, v.re, v.im)


def cl30_even_to_pauli(Psi: CL.Multivector) -> CL.CMatrix:
    """Inverse isomorphism from real-coeff ``Cl(3,0)^+`` even multivector to 2x1 ``CMatrix``."""
    # Blade masks in Signature(3,0,0): 0 -> 1, 3 -> e01 (e12), 5 -> e02 (e13), 6 -> e12 (e23)
    a = Psi[0].re
    b = Psi[3].re
    c = Psi[5].re
    d = Psi[6].re
    return pauli_spinor_cmatrix(a, b, c, d)


def pauli_expectations_symbolic(psi: CL.CMatrix) -> tuple[CL.CExpr, CL.CExpr, CL.CExpr]:
    """Compute ``(<psi|sigma_x|psi>, <psi|sigma_y|psi>, <psi|sigma_z|psi>)`` symbolically."""
    dag = psi.dagger()
    ex = (dag @ CL.PAULI_1 @ psi).rows[0][0]
    ey = (dag @ CL.PAULI_2 @ psi).rows[0][0]
    ez = (dag @ CL.PAULI_3 @ psi).rows[0][0]
    return ex, ey, ez


def cl30_sandwich_symbolic(Psi: CL.Multivector) -> CL.Multivector:
    """Compute spin vector observable ``v = Psi * e3 * ~Psi`` in ``Cl(3,0)``."""
    e3 = CL.Multivector.basis(SIG_CL30, 2)
    return Psi.sandwich(e3)


def verify_pauli_cl30_witness(prec: int = 256) -> dict[str, Any]:
    """Certify the Pauli <-> Cl(3,0)^+ correspondence and witness ``(2/3, 0, 1/3, 2/3) -> (4/9, 8/9, -1/9)``.

    Compiles:
    1. Clifford sandwich ``Psi e3 ~Psi`` (3 vector components + pseudoscalar check),
    2. Pauli matrix expectations ``(<psi|sigma_k|psi>)``,
    3. Combined 6-output EML circuit ``[v_1, v_2, v_3, <sigma_x>, <sigma_y>, <sigma_z>]``,
    4. Difference residual circuit ``[v_k - <sigma_k>]`` on both the rational witness
       and a generic 4-nonzero-component spinor ``(2/3, 1/5, 1/3, 2/3)``.
    """
    a, b, c, d = (O.var(k) for k in ("a", "b", "c", "d"))
    Psi = pauli_to_cl30_even(a, b, c, d)
    v = cl30_sandwich_symbolic(Psi)
    psi = pauli_spinor_cmatrix(a, b, c, d)
    ex, ey, ez = pauli_expectations_symbolic(psi)

    with mp.workdps(100):
        witness_vals = {
            "a": mp.mpf(2) / 3,
            "b": mp.mpf(0),
            "c": mp.mpf(1) / 3,
            "d": mp.mpf(2) / 3,
        }
        generic_vals = {
            "a": mp.mpf(2) / 3,
            "b": mp.mpf(1) / 5,
            "c": mp.mpf(1) / 3,
            "d": mp.mpf(2) / 3,
        }

    # 1. Separate circuits
    v3_balls, cp_v3, _ = CL.evaluate_cexprs([v[1], v[2], v[4]], witness_vals, prec=prec)
    v4_balls, cp_v4, _ = CL.evaluate_cexprs([v[1], v[2], v[4], v[7]], witness_vals, prec=prec)
    p_balls, cp_p, _ = CL.evaluate_cexprs([ex, ey, ez], witness_vals, prec=prec)

    # 2. Combined 6-output EML circuit (the 985-gate benchmark!)
    comb_exprs = [v[1], v[2], v[4], ex, ey, ez]
    comb_balls, cp_comb, _ = CL.evaluate_cexprs(comb_exprs, witness_vals, prec=prec)

    # 3. Symbolic residual check on generic spinor (b != 0) + norm_sq + grade-3 zero
    norm_diff = Psi.norm_sq() - (psi.dagger() @ psi).rows[0][0]
    diff_exprs = [v[1] - ex, v[2] - ey, v[4] - ez, v[7], norm_diff]
    diff_balls_w, cp_diff, _ = CL.evaluate_cexprs(diff_exprs, witness_vals, prec=prec)
    diff_balls_g, _, _ = CL.evaluate_cexprs(diff_exprs, generic_vals, prec=prec)

    # 4. Exact rational targets (4/9, 8/9, -1/9)
    old_prec, ctx.prec = ctx.prec, prec
    try:
        targets = [acb(arb(4) / arb(9)), acb(arb(8) / arb(9)), acb(-arb(1) / arb(9))]
        cl_target_err = max(CL.ub(b_val - t) for b_val, t in zip(v3_balls, targets))
        pauli_target_err = max(CL.ub(b_val - t) for b_val, t in zip(p_balls, targets))
    finally:
        ctx.prec = old_prec

    def _gate_count(cp) -> int:
        return sum(1 for i in cp.reach if cp.c.left[i] >= 0)

    def _depth(cp) -> int:
        return int(max(cp.c.depths())) if cp.c.left else 0

    return {
        "epistemic_grade": "CERTIFIED_ARB_256B",
        "witness_input": {"a": "2/3", "b": "0", "c": "1/3", "d": "2/3"},
        "expected_observable": ["4/9", "8/9", "-1/9"],
        "clifford_values_float": [float(x.real) for x in v3_balls],
        "pauli_values_float": [float(x.real) for x in p_balls],
        "pseudoscalar_e123_ub": CL.ub(v4_balls[3]),
        "max_err_vs_exact_target_clifford": cl_target_err,
        "max_err_vs_exact_target_pauli": pauli_target_err,
        "max_diff_witness_ub": max(CL.ub(x) for x in diff_balls_w),
        "max_diff_generic_ub": max(CL.ub(x) for x in diff_balls_g),
        "gates_clifford_sandwich_3comp": _gate_count(cp_v3),
        "gates_clifford_sandwich_all4": _gate_count(cp_v4),
        "gates_pauli_expectations": _gate_count(cp_p),
        "gates_combined_6out": _gate_count(cp_comb),
        "depth_combined_6out": _depth(cp_comb),
        "gates_diff_and_norm_cert": _gate_count(cp_diff),
        "matches_985_gate_benchmark": _gate_count(cp_comb) == 985,
        "basis_convention": "Psi = a + b*e12 + c*e13 + d*e23 (0-indexed e0,e1,e2 in eml.clifford); zero sign flips vs Pauli expectations",
    }


def verify_operator_and_involution_identities(prec: int = 256) -> dict[str, Any]:
    """Verify exact operator isomorphism and involution/grade identities in Arb 256-bit.

    Checks:
    - ``i * psi  <->  Psi * e12``
    - ``sigma_k * psi  <->  e_k * Psi * e3`` for k = 1, 2, 3
    - Reverse anti-homomorphism: ``~(Psi1 * Psi2) = ~Psi2 * ~Psi1``
    - Grade involution on even subalgebra: ``Psi^ = Psi`` (and ``v^ = -v`` on vectors)
    - Norm identity: ``Psi * ~Psi = a^2 + b^2 + c^2 + d^2 = <psi|psi>``
    - Also verifies typed ``eml.algebra_layer`` Bra-Ket + Quaternion + Clifford identities.
    """
    a, b, c, d = (O.var(k) for k in ("a", "b", "c", "d"))
    p, q, r, s = (O.var(k) for k in ("p", "q", "r", "s"))
    B = cl30_basis()
    Psi = pauli_to_cl30_even(a, b, c, d)
    Phi = pauli_to_cl30_even(p, q, r, s)
    psi = pauli_spinor_cmatrix(a, b, c, d)

    with mp.workdps(100):
        vals = {
            "a": mp.mpf("0.6"), "b": mp.mpf("-0.3"), "c": mp.mpf("0.5"), "d": mp.mpf("0.5477"),
            "p": mp.mpf("-0.4"), "q": mp.mpf("0.7"), "r": mp.mpf("-0.2"), "s": mp.mpf("0.5567"),
        }

    checks: dict[str, float] = {}

    def _mv_err(diff_mv: CL.Multivector) -> float:
        if diff_mv.is_zero:
            return 0.0
        balls, _ = diff_mv.evaluate(vals, prec=prec)
        return max(CL.ub(z) for z in balls.values())

    checks["i_action_Psi_e12"] = _mv_err(pauli_cmatrix_to_cl30_even(CL.C_I * psi) - (Psi * B["e12"]))
    for label, P_mat, ek in [("sigma_x", CL.PAULI_1, B["e1"]), ("sigma_y", CL.PAULI_2, B["e2"]), ("sigma_z", CL.PAULI_3, B["e3"])]:
        checks[f"{label}_action"] = _mv_err(pauli_cmatrix_to_cl30_even(P_mat @ psi) - (ek * Psi * B["e3"]))

    checks["reverse_antihom"] = _mv_err((Psi * Phi).reverse() - (Phi.reverse() * Psi.reverse()))
    checks["even_grade_involution"] = _mv_err(Psi.involute() - Psi)
    v = cl30_sandwich_symbolic(Psi)
    checks["vector_grade_involution"] = _mv_err(v.involute() + v)
    checks["clifford_conj_equals_rev_on_even"] = _mv_err(Psi.clifford_conj() - Psi.reverse())

    norm_expected = CL.CExpr(a * a + b * b + c * c + d * d, O.ZERO)
    n_balls, _, _ = CL.evaluate_cexprs([Psi.norm_sq() - norm_expected], vals, prec=prec)
    checks["norm_sq_identity"] = CL.ub(n_balls[0])

    # Verify typed algebra_layer discovery + Arb certification bridge
    mined = AL.mine_typed_algebra_identities()
    # Certify a representative subset across all 3 families (dirac_braket, quaternion, clifford_cl30)
    by_fam: dict[str, dict[str, Any]] = {}
    for rec in mined["discovered"]:
        by_fam.setdefault(rec["family"], rec)
    cert = AL.certify_typed_identities_in_arb(list(by_fam.values()), prec=prec)

    return {
        "epistemic_grade": "CERTIFIED_ARB_256B",
        "max_err": max(checks.values()),
        "checks": checks,
        "algebra_layer_mined_total": len(mined["discovered"]),
        "algebra_layer_representative_certified": f"{cert['arb_passed']}/{cert['total']}",
    }


# ------------------------------------------------------------------ Spin(3) Rotors, 2pi/4pi & Phase Interference

def spin3_rotor_from_half_trig(
    nx: float | O.Expr,
    ny: float | O.Expr,
    nz: float | O.Expr,
    c_half: float | O.Expr,
    s_half: float | O.Expr,
) -> CL.Multivector:
    """Construct ``Spin(3)`` rotor ``R(n, theta) = cos(theta/2) - sin(theta/2) * (nx e23 - ny e13 + nz e12)``.

    Matches Pauli ``U(n, theta) = cos(theta/2) I - i sin(theta/2) (n . sigma)`` identically under
    ``pauli_to_cl30_even``: ``U @ psi <-> R * Psi``.
    """
    B = cl30_basis()
    c_e = O.lift(c_half)
    s_e = O.lift(s_half)
    nx_e, ny_e, nz_e = O.lift(nx), O.lift(ny), O.lift(nz)
    # (n . e) * I3 = nx e23 - ny e13 + nz e12
    biv = nx_e * B["e23"] - ny_e * B["e13"] + nz_e * B["e12"]
    return CL.Multivector.scalar(SIG_CL30, c_e) - s_e * biv


def pauli_su2_from_half_trig(
    nx: O.Expr, ny: O.Expr, nz: O.Expr, c_half: O.Expr, s_half: O.Expr
) -> CL.CMatrix:
    """Construct ``SU(2)`` rotation matrix ``U = cos(theta/2) I - i sin(theta/2) (n . sigma)``."""
    n_dot_sigma = nx * CL.PAULI_1 + ny * CL.PAULI_2 + nz * CL.PAULI_3
    return CL.CExpr(c_half, O.ZERO) * CL.PAULI_0 - CL.CExpr(O.ZERO, s_half) * n_dot_sigma


def spin3_rotor_numeric(axis: tuple[float, float, float], angle_rad: float) -> np.ndarray:
    """Numeric ``Cl(3,0)^+`` rotor as 4-tuple ``(s, b12, b13, b23)`` for angle ``angle_rad`` around ``axis``."""
    n = np.asarray(axis, dtype=np.float64)
    norm = np.linalg.norm(n)
    if norm == 0.0:
        return np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float64)
    nx, ny, nz = n / norm
    ch = math.cos(0.5 * angle_rad)
    sh = math.sin(0.5 * angle_rad)
    # R = ch - sh * (nx e23 - ny e13 + nz e12)
    return np.array([ch, -sh * nz, +sh * ny, -sh * nx], dtype=np.float64)


def cl30_even_mul_numeric(p: np.ndarray, q: np.ndarray) -> np.ndarray:
    """Exact product in ``Cl(3,0)^+`` basis ``(1, e12, e13, e23)``.

    Multiplication table:
        e12^2 = e13^2 = e23^2 = -1
        e12 * e13 = -e23,   e13 * e12 = +e23
        e12 * e23 = +e13,   e23 * e12 = -e13
        e13 * e23 = -e12,   e23 * e13 = +e12
    Note: mapping ``(i, j, k) = (-e23, +e13, -e12)`` gives standard Hamilton
    quaternion algebra ``i*j = k, j*k = i, k*i = j``.
    """
    p0, p12, p13, p23 = p[..., 0], p[..., 1], p[..., 2], p[..., 3]
    q0, q12, q13, q23 = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    return np.stack([
        p0 * q0 - p12 * q12 - p13 * q13 - p23 * q23,
        p0 * q12 + p12 * q0 - p13 * q23 + p23 * q13,
        p0 * q13 + p12 * q23 + p13 * q0 - p23 * q12,
        p0 * q23 - p12 * q13 + p13 * q12 + p23 * q0,
    ], axis=-1)


def cl30_even_reverse_numeric(p: np.ndarray) -> np.ndarray:
    return p * np.array([1.0, -1.0, -1.0, -1.0], dtype=np.float64)


def cl30_sandwich_e3_numeric(psi_even: np.ndarray) -> np.ndarray:
    """Compute ``Psi e3 ~Psi`` vector ``(vx, vy, vz)`` for ``Psi = (a, b, c, d)``."""
    a, b, c, d = psi_even[..., 0], psi_even[..., 1], psi_even[..., 2], psi_even[..., 3]
    return np.stack([
        2.0 * (a * c + b * d),
        2.0 * (a * d - b * c),
        a * a + b * b - c * c - d * d,
    ], axis=-1)


def cl30_rotor_to_so3_matrix(r: np.ndarray) -> np.ndarray:
    """Convert ``Cl(3,0)^+`` unit rotor ``r = (s, b12, b13, b23)`` to its 3x3 ``SO(3)`` action ``v -> R v ~R``."""
    # Map basis vectors e1, e2, e3 via R e_k ~R
    s, b12, b13, b23 = float(r[0]), float(r[1]), float(r[2]), float(r[3])
    # Compute via quaternion isomorphism q = (s, -b23, +b13, -b12)
    qw, qx, qy, qz = s, -b23, b13, -b12
    return np.array([
        [1 - 2 * (qy * qy + qz * qz), 2 * (qx * qy - qw * qz),     2 * (qx * qz + qw * qy)],
        [2 * (qx * qy + qw * qz),     1 - 2 * (qx * qx + qz * qz), 2 * (qy * qz - qw * qx)],
        [2 * (qx * qz - qw * qy),     2 * (qy * qz + qw * qx),     1 - 2 * (qx * qx + qy * qy)],
    ], dtype=np.float64)


def verify_spin3_physical_invariants(prec: int = 256) -> dict[str, Any]:
    """Certify noncommuting 3D rotations, 2pi sign flip, 4pi return, and relative phase interference."""
    a, b, c, d = (O.var(k) for k in ("a", "b", "c", "d"))
    cx, sx, cy, sy = (O.var(k) for k in ("cx", "sx", "cy", "sy"))
    Psi = pauli_to_cl30_even(a, b, c, d)
    psi = pauli_spinor_cmatrix(a, b, c, d)

    # 1. Exact SU(2) <-> Spin(3) left-action agreement for arbitrary axis & angle
    nx, ny, nz = O.var("nx"), O.var("ny"), O.var("nz")
    R_gen = spin3_rotor_from_half_trig(nx, ny, nz, cx, sx)
    U_gen = pauli_su2_from_half_trig(nx, ny, nz, cx, sx)
    rot_action_diff = pauli_cmatrix_to_cl30_even(U_gen @ psi) - (R_gen * Psi)

    # Observable equivariance: (R Psi) e3 ~(R Psi) == R (Psi e3 ~Psi) ~R
    e3 = CL.Multivector.basis(SIG_CL30, 2)
    obs_equiv_diff = (R_gen * Psi).sandwich(e3) - R_gen.sandwich(Psi.sandwich(e3))

    # 2. Noncommuting 3D rotations: R_x(pi/2) * R_y(pi/2) != R_y(pi/2) * R_x(pi/2)
    R_x = spin3_rotor_from_half_trig(1, 0, 0, cx, sx)
    R_y = spin3_rotor_from_half_trig(0, 1, 0, cy, sy)
    comm_xy = R_x * R_y - R_y * R_x

    with mp.workdps(100):
        ang = mp.pi / 2
        half = ang / 2
        vals = {
            "a": mp.mpf(2) / 3, "b": mp.mpf(1) / 5, "c": mp.mpf(1) / 3, "d": mp.mpf(2) / 3,
            "nx": mp.mpf(3) / 13, "ny": mp.mpf(4) / 13, "nz": mp.mpf(12) / 13,
            "cx": mp.cos(half), "sx": mp.sin(half),
            "cy": mp.cos(half), "sy": mp.sin(half),
        }

    b_act, _ = rot_action_diff.evaluate(vals, prec=prec)
    b_obs, _ = obs_equiv_diff.evaluate(vals, prec=prec)
    b_comm, _ = comm_xy.evaluate(vals, prec=prec)
    comm_norm = math.sqrt(sum(float(abs(z)) ** 2 for z in b_comm.values()))

    # 3. 2pi sign flip & 4pi return (exact rational trig: cos(pi)=-1, sin(pi)=0; cos(2pi)=1, sin(2pi)=0)
    R_2pi = spin3_rotor_from_half_trig(0, 0, 1, O.const(-1), O.ZERO)
    R_4pi = spin3_rotor_from_half_trig(0, 0, 1, O.ONE, O.ZERO)
    # Verify R_2pi * Psi == -Psi, R_4pi * Psi == +Psi, and observable is invariant at 2pi
    flip_diff = (R_2pi * Psi) + Psi
    ret_diff = (R_4pi * Psi) - Psi
    obs_2pi_diff = (R_2pi * Psi).sandwich(e3) - Psi.sandwich(e3)

    b_flip, _ = flip_diff.evaluate(vals, prec=prec) if not flip_diff.is_zero else ({}, None)
    b_ret, _ = ret_diff.evaluate(vals, prec=prec) if not ret_diff.is_zero else ({}, None)
    b_obs2pi, _ = obs_2pi_diff.evaluate(vals, prec=prec) if not obs_2pi_diff.is_zero else ({}, None)

    # 4. Global phase invariance vs Relative phase interference (2pi rotation flips constructive <-> destructive!)
    # Global phase: Psi' = Psi * exp(phi * e12) = Psi * (cos phi + sin phi e12) <-> e^{i phi} psi
    cphi, sphi = O.var("cphi"), O.var("sphi")
    B = cl30_basis()
    phase_elem = CL.Multivector.scalar(SIG_CL30, cphi) + sphi * B["e12"]
    Psi_phased = Psi * phase_elem
    global_phase_obs_diff = Psi_phased.sandwich(e3) - Psi.sandwich(e3)

    with mp.workdps(100):
        phi = mp.mpf("0.73")
        vals_phi = dict(vals, cphi=mp.cos(phi), sphi=mp.sin(phi))
    b_gphase, _ = global_phase_obs_diff.evaluate(vals_phi, prec=prec)

    # Coherent superposition: psi_sum = psi_1 + psi_2 vs psi_interfered = psi_1 + R(2pi) psi_2 = psi_1 - psi_2
    # Take identical branch states psi_1 = psi_2 = Psi (unit spinor):
    # ||Psi + Psi||^2 = 4 ||Psi||^2 (constructive), ||Psi + R(2pi) Psi||^2 = 0 (destructive)!
    Psi_unit = pauli_to_cl30_even(O.var("a"), O.ZERO, O.var("c"), O.var("d"))
    constructive_norm_sq = (Psi_unit + Psi_unit).norm_sq()
    destructive_norm_sq = (Psi_unit + R_2pi * Psi_unit).norm_sq()
    with mp.workdps(100):
        unit_vals = {"a": mp.mpf(2) / 3, "c": mp.mpf(1) / 3, "d": mp.mpf(2) / 3}
    interf_balls, _, _ = CL.evaluate_cexprs([constructive_norm_sq, destructive_norm_sq], unit_vals, prec=prec)

    # Check cyclic cover SO(2) commutativity vs Spin(3) non-commutativity
    R_z1 = spin3_rotor_numeric((0, 0, 1), 0.7)
    R_z2 = spin3_rotor_numeric((0, 0, 1), 1.1)
    so2_comm_err = float(np.linalg.norm(cl30_even_mul_numeric(R_z1, R_z2) - cl30_even_mul_numeric(R_z2, R_z1)))
    R_x_num = spin3_rotor_numeric((1, 0, 0), math.pi / 2)
    R_y_num = spin3_rotor_numeric((0, 1, 0), math.pi / 2)
    spin3_comm_norm = float(np.linalg.norm(cl30_even_mul_numeric(R_x_num, R_y_num) - cl30_even_mul_numeric(R_y_num, R_x_num)))

    return {
        "epistemic_grade": "CERTIFIED_ARB_256B",
        "su2_spin3_left_action_err": max([CL.ub(z) for z in b_act.values()], default=0.0),
        "observable_equivariance_err": max([CL.ub(z) for z in b_obs.values()], default=0.0),
        "noncommutativity_Rx_Ry_norm": comm_norm,
        "noncommutativity_Rx_Ry_numeric_norm": spin3_comm_norm,
        "so2_planar_commutator_norm": so2_comm_err,
        "spinor_2pi_sign_flip_err": max([CL.ub(z) for z in b_flip.values()], default=0.0),
        "spinor_4pi_return_err": max([CL.ub(z) for z in b_ret.values()], default=0.0),
        "observable_2pi_invariance_err": max([CL.ub(z) for z in b_obs2pi.values()], default=0.0),
        "global_phase_observable_invariance_err": max([CL.ub(z) for z in b_gphase.values()], default=0.0),
        "interference_constructive_norm_sq": float(interf_balls[0].real),
        "interference_destructive_2pi_norm_sq_ub": CL.ub(interf_balls[1]),
    }


# ------------------------------------------------------------------ Relativistic Dirac Cl(1,3) Verification

def verify_dirac_cl13_invariants(prec: int = 256) -> dict[str, Any]:
    """Verify relativistic 4-component Dirac spinor & ``Cl(1,3)`` invariants via ``eml.clifford``.

    Explicitly contrasts Euclidean 2-complex Pauli spinors (``Cl(3,0)^+``, ``Spin(3)``)
    against Lorentzian 4-complex Dirac spinors (``Cl(1,3)``, ``Spin^+(1,3)``):
    - Clifford anticommutation ``{gamma^mu, gamma^nu} = 2 eta^{mu nu} I_4``
    - Chirality ``(gamma^5)^2 = I_4``, ``{gamma^5, gamma^mu} = 0``, projectors ``P_L + P_R = I``, ``P_L P_R = 0``
    - Spin tensor ``sigma^{mu nu} = (i/2)[gamma^mu, gamma^nu]``
    - Lorentz boost rotor ``B(eta) = exp(-eta/2 * e0*e1) = cosh(eta/2) - sinh(eta/2) e01`` in ``Cl(1,3)``
      preserving Minkowski interval ``t'^2 - x'^2 = t^2 - x^2``
    - Parity ``gamma^0`` flips spatial vector sign while keeping scalar invariant, and exchanges ``P_L <-> P_R``
    - Dirac scalar bilinear ``bar{psi} psi = psi^dagger gamma^0 psi`` is invariant under Lorentz boost
      ``S(eta) = cosh(eta/2) I_4 - sinh(eta/2) gamma^0 gamma^1`` (while ``psi^dagger psi`` is NOT invariant!).
    """
    g0, g1, g2, g3 = CL.DIRAC_GAMMAS
    gammas = (g0, g1, g2, g3)
    I4 = CL.CMatrix.eye(4)

    # 1. Clifford anticommutation {gamma^mu, gamma^nu} = 2 eta^{mu nu} I4
    anticomm_max_err = 0.0
    for mu in range(4):
        for nu in range(4):
            lhs = gammas[mu] @ gammas[nu] + gammas[nu] @ gammas[mu]
            rhs = (2 * CL.MINKOWSKI_METRIC[mu] if mu == nu else 0) * I4
            diff = lhs - rhs
            if not diff.is_zero_structural():
                grid, _ = diff.evaluate({}, prec=prec)
                anticomm_max_err = max(anticomm_max_err, max(CL.ub(z) for row in grid for z in row))

    # 2. Chirality gamma^5, projectors P_L, P_R, parity exchange gamma^0 P_L gamma^0 = P_R
    g5 = CL.gamma5(gammas)
    P_L, P_R = CL.chiral_projectors(gammas)
    g5_sq_err = 0.0
    if not (g5 @ g5 - I4).is_zero_structural():
        grid, _ = (g5 @ g5 - I4).evaluate({}, prec=prec)
        g5_sq_err = max(CL.ub(z) for row in grid for z in row)

    g5_anticomm_err = 0.0
    for mu in range(4):
        d = g5 @ gammas[mu] + gammas[mu] @ g5
        if not d.is_zero_structural():
            grid, _ = d.evaluate({}, prec=prec)
            g5_anticomm_err = max(g5_anticomm_err, max(CL.ub(z) for row in grid for z in row))

    parity_chiral_swap = g0 @ P_L @ g0 - P_R
    parity_swap_err = 0.0
    if not parity_chiral_swap.is_zero_structural():
        grid, _ = parity_chiral_swap.evaluate({}, prec=prec)
        parity_swap_err = max(CL.ub(z) for row in grid for z in row)

    # 3. Cl(1,3) hyperbolic boost rotor B(eta) = cosh(eta/2) - sinh(eta/2) e01
    eta = O.var("eta")
    e0 = CL.Multivector.basis(SIG_CL13, 0)
    e1 = CL.Multivector.basis(SIG_CL13, 1)
    B01 = e0 * e1  # (e0 e1)^2 = -e0^2 e1^2 = -(+1)(-1) = +1 (timelike bivector!)
    R_boost = CL.boost_rotor(B01, eta)
    t_var, x_var = O.var("t"), O.var("x")
    x_vec = t_var * e0 + x_var * e1
    x_boosted = R_boost.sandwich(x_vec)
    # Minkowski norm_sq <x * ~x>_0 = t^2 - x^2 (since e0^2=+1, e1^2=-1)
    mink_inv_diff = x_boosted.norm_sq() - x_vec.norm_sq()

    # 4. Dirac 4-spinor boost S(eta) = cosh(eta/2) I4 + sinh(eta/2) (gamma^0 gamma^1)
    # Check: S^{-1} = gamma^0 S^dagger gamma^0 => bar{psi'} psi' = bar{psi} psi!
    half_eta = eta / O.const(2)
    ch = CL.CExpr(CL.cosh_expr(half_eta), O.ZERO)
    sh = CL.CExpr(CL.sinh_expr(half_eta), O.ZERO)
    # Note: sigma^{01} = (i/2)[g0, g1] = i g0 g1, so exp(-i/2 * eta * sigma^{01}) = cosh(eta/2) + sinh(eta/2) g0 g1
    S_boost = ch * I4 + sh * (g0 @ g1)
    # Generic 4-component Dirac spinor (4 complex = 8 real components)
    psi4 = CL.CMatrix([[CL.CExpr(O.var(f"pr{k}"), O.var(f"pi{k}"))] for k in range(4)])
    psi4_boosted = S_boost @ psi4
    # Lorentz scalar bilinear: bar{psi} psi = psi^dagger gamma^0 psi
    bar_psi_psi = (psi4.dagger() @ g0 @ psi4).rows[0][0]
    bar_psi_psi_b = (psi4_boosted.dagger() @ g0 @ psi4_boosted).rows[0][0]
    # Euclidean norm^2 psi^dagger psi (NOT Lorentz invariant under boosts — proves indefinite metric!)
    eucl_norm = (psi4.dagger() @ psi4).rows[0][0]
    eucl_norm_b = (psi4_boosted.dagger() @ psi4_boosted).rows[0][0]

    # Verify spin tensor sigma^{12} generates spatial z-rotation (linking back to Pauli!)
    sig12 = CL.sigma_tensor(1, 2, gammas)

    with mp.workdps(100):
        vals = {
            "eta": mp.mpf("0.65"),
            "t": mp.mpf("1.7"),
            "x": mp.mpf("0.8"),
            "pr0": mp.mpf("0.5"), "pi0": mp.mpf("0.2"),
            "pr1": mp.mpf("-0.3"), "pi1": mp.mpf("0.4"),
            "pr2": mp.mpf("0.6"), "pi2": mp.mpf("-0.1"),
            "pr3": mp.mpf("-0.2"), "pi3": mp.mpf("0.3"),
        }

    balls, cp_dirac, _ = CL.evaluate_cexprs(
        [mink_inv_diff, bar_psi_psi_b - bar_psi_psi, eucl_norm_b - eucl_norm],
        vals,
        prec=prec,
    )

    # Verify on-shell Dirac eigenspinor (slashed(p) - m) u(p) == 0 via eml.clifford
    p1, p2, p3, mass = (O.var(k) for k in ("p1", "p2", "p3", "m"))
    E_expr, u_spinor = CL.dirac_eigenspinor_u(p1, p2, p3, mass, spin=0, gammas=gammas)
    onshell_op = CL.feynman_slash((E_expr, p1, p2, p3), gammas=gammas) - CL.CExpr(mass, O.ZERO) * I4
    onshell_res = onshell_op @ u_spinor
    with mp.workdps(100):
        p_vals = {"p1": mp.mpf("0.3"), "p2": mp.mpf("-0.4"), "p3": mp.mpf("0.5"), "m": mp.mpf("1.2")}
    os_balls, cp_os, _ = CL.evaluate_cexprs(onshell_res, p_vals, prec=prec)

    return {
        "epistemic_grade": "CERTIFIED_ARB_256B",
        "clifford_anticomm_err": anticomm_max_err,
        "gamma5_sq_err": g5_sq_err,
        "gamma5_anticomm_err": g5_anticomm_err,
        "parity_chiral_swap_err": parity_swap_err,
        "cl13_boost_minkowski_invariance_err": CL.ub(balls[0]),
        "dirac_scalar_bilinear_boost_invariance_err": CL.ub(balls[1]),
        "euclidean_norm_boost_change_nonzero": float(abs(balls[2])),
        "dirac_onshell_eigenspinor_err": max(CL.ub(z) for z in os_balls),
        "dirac_boost_cert_eml_gates": sum(1 for i in cp_dirac.reach if cp_dirac.c.left[i] >= 0),
        "dirac_onshell_eml_gates": sum(1 for i in cp_os.reach if cp_os.c.left[i] >= 0),
        "sigma12_trace_is_zero": sig12.trace().is_zero,
    }
