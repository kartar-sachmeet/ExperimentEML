"""Track 2: Non-Commutative 2x2 Spinor-Matrix EML in 4D Minkowski Spacetime.

Represents 4D spacetime points X = t*I + x*sigma_1 + y*sigma_2 + z*sigma_3 (2x2 Hermitian
matrices, det(X) = t^2 - x^2 - y^2 - z^2 = proper-time squared, Lorentz group = SL(2, C)).
Evaluates eml(A, B) = exp(A) - log(B) on future-timelike (positive-definite Hermitian) matrices
with [A, B] != 0, auditing ALL 1,591 scalar EML rules (n=6 + n=7), law_10_z, fracClearMaster,
diffOfSquaresExpX, and bilinearFactorPureMinus to find EXACTLY which laws survive 4D
non-commutativity vs which shatter via Baker-Campbell-Hausdorff / Thomas precession!
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
import numpy as np

from experiments.wilkie_frontier import run_wilkie_frontier as wf

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = Path(__file__).resolve().parent / "track2_matrix_spinor_eml.json"

I2 = np.eye(2, dtype=np.complex128)
SX = np.array([[0, 1], [1, 0]], dtype=np.complex128)
SY = np.array([[0, -1j], [1j, 0]], dtype=np.complex128)
SZ = np.array([[1, 0], [0, -1]], dtype=np.complex128)


def spacetime_mat(t: float, x: float, y: float, z: float) -> np.ndarray:
    """2x2 Hermitian Weyl-spinor matrix for 4D Minkowski vector (t, x, y, z)."""
    return t * I2 + x * SX + y * SY + z * SZ


def mat_exp_herm(A: np.ndarray) -> np.ndarray:
    """Exact matrix exponential for Hermitian 2x2 matrix A via eigendecomposition."""
    vals, vecs = np.linalg.eigh(A)
    if np.max(np.abs(vals)) > 20.0:
        raise OverflowError("exp overflow")
    return (vecs * np.exp(vals)) @ vecs.conj().T


def mat_log_pos_herm(B: np.ndarray) -> np.ndarray:
    """Exact principal matrix logarithm for positive-definite Hermitian 2x2 matrix B."""
    vals, vecs = np.linalg.eigh(B)
    if np.min(vals) <= 1e-10:
        raise ValueError("not future-timelike / hit lightcone det<=0")
    return (vecs * np.log(vals)) @ vecs.conj().T


def mat_eml(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    return mat_exp_herm(A) - mat_log_pos_herm(B)


def eval_mat_tree(node, env: dict[str, np.ndarray]) -> np.ndarray:
    if node == "1":
        return I2
    if isinstance(node, str):
        return env[node]
    return mat_eml(eval_mat_tree(node[1], env), eval_mat_tree(node[2], env))


def main() -> None:
    r6 = json.loads((ROOT / "laws/rules_n6_xy.json").read_text())
    r7 = json.loads((ROOT / "laws/rules_n7_xy.json").read_text())
    ta = json.loads((ROOT / "experiments/wilkie_frontier/track_a_n8_audit.json").read_text())
    tb = json.loads((ROOT / "experiments/wilkie_frontier/track_b_size8_23.json").read_text())

    # 4 non-commuting pairs/triples of future-timelike 4D spacetime matrices (small eigenvalues in (0.15, 0.9))
    # X and Y have non-parallel spatial vectors -> [X, Y] != 0!
    mat_probes = [
        {
            "x": spacetime_mat(0.55, 0.12, 0.08, 0.05),
            "y": spacetime_mat(0.62, -0.07, 0.11, -0.09),
            "z": spacetime_mat(0.48, 0.06, -0.09, 0.10),
        },
        {
            "x": spacetime_mat(0.42, 0.09, -0.04, 0.07),
            "y": spacetime_mat(0.71, 0.05, 0.13, -0.06),
            "z": spacetime_mat(0.51, -0.08, 0.04, 0.09),
        },
        {
            "x": spacetime_mat(0.35, -0.05, 0.06, 0.04),
            "y": spacetime_mat(0.58, 0.11, -0.03, 0.08),
            "z": spacetime_mat(0.64, 0.04, 0.09, -0.07),
        },
    ]
    # Confirm non-commutativity:
    comm_norm = float(np.linalg.norm(mat_probes[0]["x"] @ mat_probes[0]["y"] - mat_probes[0]["y"] @ mat_probes[0]["x"]))
    assert comm_norm > 1e-2, f"Expected non-commuting matrices, got {comm_norm}"

    def check_rule_mat(lhs_s: str, rhs_s: str) -> tuple[str, float]:
        lt, rt = wf.parse_term(lhs_s), wf.parse_term(rhs_s)
        diffs = []
        for env in mat_probes:
            try:
                lv = eval_mat_tree(lt, env)
                rv = eval_mat_tree(rt, env)
                norm_s = max(1.0, float(np.linalg.norm(lv)), float(np.linalg.norm(rv)))
                diffs.append(float(np.linalg.norm(lv - rv)) / norm_s)
            except Exception:
                pass
        if not diffs:
            return "UNDEF_ON_PROBES", float("nan")
        mx = max(diffs)
        if mx < 1e-9:
            return "HOLDS_NONCOMM", mx
        return "SHATTERS_NONCOMM", mx

    # Audit n=6 (116 rules)
    n6_status = Counter()
    n6_by_abbij = Counter()
    n6_shatter = []
    n6_holds = []
    for r in r6:
        st, err = check_rule_mat(r["lhs"], r["rhs"])
        in_ab = wf.is_abbij_identity(r["lhs"], r["rhs"])
        n6_status[st] += 1
        n6_by_abbij[(in_ab, st)] += 1
        if st == "SHATTERS_NONCOMM":
            n6_shatter.append((r["name"], r["size"], in_ab, err))
        elif st == "HOLDS_NONCOMM":
            n6_holds.append(r["name"])

    # Audit n=7 (1,475 rules)
    n7_status = Counter()
    n7_by_abbij = Counter()
    n7_shatter_abbij = []
    n7_holds_dist = []
    for r in r7:
        st, err = check_rule_mat(r["lhs"], r["rhs"])
        in_ab = wf.is_abbij_identity(r["lhs"], r["rhs"])
        n7_status[st] += 1
        n7_by_abbij[(in_ab, st)] += 1
        if in_ab and st == "SHATTERS_NONCOMM":
            n7_shatter_abbij.append((r["name"], err))
        if (not in_ab) and st == "HOLDS_NONCOMM":
            n7_holds_dist.append((r["name"], err))

    # Audit special landmark laws: law_0..law_16, law_10_z, law_63, 114, 115, fracClear_n8_xy, diffOfSquaresExpX, bilinearFactorPureMinus
    r6_map = {r["name"]: r for r in r6}
    landmarks = {}
    for i in range(17):
        nm = f"law_{i}"
        landmarks[nm] = check_rule_mat(r6_map[nm]["lhs"], r6_map[nm]["rhs"])
    landmarks["law_10_z"] = check_rule_mat(wf.LAW10Z_LHS, wf.LAW10Z_RHS)
    for nm in ("law_63", "law_114", "law_115"):
        landmarks[nm] = check_rule_mat(r6_map[nm]["lhs"], r6_map[nm]["rhs"])
    landmarks["fracClear_n8_1var"] = check_rule_mat(ta["n8"]["samples"][3]["lhs"], ta["n8"]["samples"][3]["rhs"])
    landmarks["fracClear_n8_xy"] = check_rule_mat(ta["n8"]["samples"][4]["lhs"], ta["n8"]["samples"][4]["rhs"])
    for item in tb["identities"][:3]:
        landmarks[item["name"]] = check_rule_mat(item["lhs"], item["rhs"])

    # Verify exact 4D Lorentz covariance of matrix EML under U in SU(2) (3D spatial rotations)!
    # Under X -> U X U^dagger (U unitary), exp(U A U^dagger) = U exp(A) U^dagger and log(U B U^dagger) = U log(B) U^dagger,
    # so eml(U A U^dagger, U B U^dagger) = U eml(A, B) U^dagger!
    # What about 4D LORENTZ BOOSTS X -> B X B^dagger (B Hermitian, det B = 1, NOT unitary!)?
    # Check whether eml is covariant under boosts vs ONLY rotations!
    theta = 0.7
    U_rot = np.cos(theta / 2) * I2 - 1j * np.sin(theta / 2) * (0.6 * SX + 0.8 * SZ)
    eta = 0.4
    B_boost = np.cosh(eta / 2) * I2 + np.sinh(eta / 2) * SZ
    X0, Y0 = mat_probes[0]["x"], mat_probes[0]["y"]
    rot_cov_err = float(np.linalg.norm(
        mat_eml(U_rot @ X0 @ U_rot.conj().T, U_rot @ Y0 @ U_rot.conj().T)
        - U_rot @ mat_eml(X0, Y0) @ U_rot.conj().T
    ))
    boost_cov_err = float(np.linalg.norm(
        mat_eml(B_boost @ X0 @ B_boost.conj().T, B_boost @ Y0 @ B_boost.conj().T)
        - B_boost @ mat_eml(X0, Y0) @ B_boost.conj().T
    ))
    # Trace-determinant proper-time identity: tr(eml(A, B)) = tr(exp(A)) - log(det(B))!
    # Here det(B) = t^2 - x^2 - y^2 - z^2 = s^2 (exact 4D Minkowski proper time squared!)
    tr_det_err = float(abs(
        np.trace(mat_eml(X0, Y0)) - (np.trace(mat_exp_herm(X0)) - np.log(np.linalg.det(Y0).real))
    ))

    out = {
        "commutator_norm_probe0": comm_norm,
        "n6_status": dict(n6_status),
        "n6_by_in_V_AbBij": {f"{k[0]}_{k[1]}": v for k, v in n6_by_abbij.items()},
        "n6_shattered_rules": [{"name": a, "size": b, "in_V_AbBij": c, "rel_err": d} for a, b, c, d in n6_shatter],
        "n7_status": dict(n7_status),
        "n7_by_in_V_AbBij": {f"{k[0]}_{k[1]}": v for k, v in n7_by_abbij.items()},
        "n7_V_AbBij_shattered_count": len(n7_shatter_abbij),
        "n7_V_AbBij_shattered_sample": n7_shatter_abbij[:15],
        "n7_distributive_holding_noncomm": n7_holds_dist,
        "landmarks": {k: {"status": v[0], "rel_err": None if np.isnan(v[1]) else v[1]} for k, v in landmarks.items()},
        "symmetry_checks": {
            "SU2_rotation_covariance_err": rot_cov_err,
            "SL2C_boost_covariance_err": boost_cov_err,
            "trace_proper_time_det_identity_err": tr_det_err,
        },
    }
    OUT_JSON.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({k: out[k] for k in ("n6_status", "n6_by_in_V_AbBij", "n7_status", "n7_by_in_V_AbBij",
                                          "n6_shattered_rules", "n7_distributive_holding_noncomm",
                                          "landmarks", "symmetry_checks")}, indent=2))


if __name__ == "__main__":
    main()
