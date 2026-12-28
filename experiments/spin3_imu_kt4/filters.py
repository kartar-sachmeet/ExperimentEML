"""Exact Spin(3) geodesic metrics and classical aerospace attitude filters for KT-4.

Implements:
  - Sign-invariant geodesic attitude error in degrees (Codex Round-2 KT-4 spec):
      err_deg = (180 / pi) * 2 * acos(clamp(abs(dot(unit_q, unit_q_true)), 0, 1))
    with strict zero-norm rejection (min_norm > 1e-6).
  - Smooth Kahan atan2 geodesic loss in radians (exact parity with 2*acos(|dot|),
    finite gradient at 0.0 deg).
  - DirectGyro: open-loop quaternion dead reckoning q_t = q_{t-1} (x) exp(0.5 * gyr_t * dt).
  - Madgwick (6-DoF IMU): gradient-descent attitude filter (beta tuned strictly on TRAIN_TRIALS).
  - AttitudeInEKF (6-State Right-Invariant / Error-State EKF): tracks (q, b_g) with 6x6
    covariance P, exact Rodrigues state transition, dynamic linear-accel & 0-g dropout gating,
    analytical 3x3 SPD inverse, and Joseph-form covariance update (tuned strictly on TRAIN_TRIALS).
"""
from __future__ import annotations

import dataclasses
import math
from typing import Any

import numpy as np
import torch

from experiments.spin3_imu_kt4.data import GRAVITY_MPS2, IMUBatch


# ---------------------------------------------------------------------------
# PyTorch Quaternion & SO(3) Operations ([w, x, y, z], Body -> ENU)
# ---------------------------------------------------------------------------
def quat_mul(p: torch.Tensor, q: torch.Tensor) -> torch.Tensor:
    pw, px, py, pz = p.unbind(-1)
    qw, qx, qy, qz = q.unbind(-1)
    return torch.stack(
        [
            pw * qw - px * qx - py * qy - pz * qz,
            pw * qx + px * qw + py * qz - pz * qy,
            pw * qy - px * qz + py * qw + pz * qx,
            pw * qz + px * qy - py * qx + pz * qw,
        ],
        dim=-1,
    )


def quat_conj(q: torch.Tensor) -> torch.Tensor:
    return torch.cat([q[..., :1], -q[..., 1:]], dim=-1)


def quat_normalize(q: torch.Tensor, eps: float = 1e-12) -> torch.Tensor:
    return q / torch.linalg.vector_norm(q, dim=-1, keepdim=True).clamp_min(eps)


def quat_exp_half(omega_dt: torch.Tensor) -> torch.Tensor:
    """Exact Spin(3) exponential exp(0.5 * omega_dt) -> unit quaternion [w, x, y, z]."""
    ang = torch.linalg.vector_norm(omega_dt, dim=-1, keepdim=True)
    half = 0.5 * ang
    scale = torch.where(ang > 1e-6, torch.sin(half) / ang.clamp_min(1e-6), 0.5 - (ang * ang) / 48.0)
    return torch.cat([torch.cos(half), omega_dt * scale], dim=-1)


def quat_log_rotvec(q: torch.Tensor) -> torch.Tensor:
    """Map unit quaternion q (choosing hemisphere w >= 0) to 3D rotation vector theta in R^3."""
    qn = quat_normalize(q)
    sign = torch.where(qn[..., :1] >= 0.0, 1.0, -1.0)
    qn = qn * sign
    w = qn[..., :1].clamp(-1.0, 1.0)
    v = qn[..., 1:]
    v_norm = torch.linalg.vector_norm(v, dim=-1, keepdim=True)
    half_ang = torch.atan2(v_norm, w)
    scale = torch.where(v_norm > 1e-6, (2.0 * half_ang) / v_norm.clamp_min(1e-6), 2.0)
    return v * scale


def quat_to_so3_6d(q: torch.Tensor) -> torch.Tensor:
    """Full 2-column Spin(3) -> SO(3) quadratic projection (sign-invariant under q -> -q)."""
    qn = quat_normalize(q)
    w, x, y, z = qn.unbind(-1)
    c1x = 1.0 - 2.0 * (y * y + z * z)
    c1y = 2.0 * (x * y + w * z)
    c1z = 2.0 * (x * z - w * y)
    c2x = 2.0 * (x * y - w * z)
    c2y = 1.0 - 2.0 * (x * x + z * z)
    c2z = 2.0 * (y * z + w * x)
    return torch.stack([c1x, c1y, c1z, c2x, c2y, c2z], dim=-1)


def so3_6d_to_matrix(sixd: torch.Tensor, eps: float = 1e-8) -> torch.Tensor:
    """Gram-Schmidt reconstruction of exact 3x3 SO(3) matrix from 6D [c1, c2] columns."""
    a1 = sixd[..., :3]
    a2 = sixd[..., 3:6]
    b1 = a1 / torch.linalg.vector_norm(a1, dim=-1, keepdim=True).clamp_min(eps)
    proj = (b1 * a2).sum(dim=-1, keepdim=True) * b1
    b2_raw = a2 - proj
    b2 = b2_raw / torch.linalg.vector_norm(b2_raw, dim=-1, keepdim=True).clamp_min(eps)
    b3 = torch.linalg.cross(b1, b2, dim=-1)
    return torch.stack([b1, b2, b3], dim=-1)  # columns are b1, b2, b3 -> [..., 3, 3]


def gravity_dir_body(q: torch.Tensor) -> torch.Tensor:
    """Unit ENU +Z axis expressed in body coordinates: R(q)^T [0, 0, 1]^T."""
    w, x, y, z = q.unbind(-1)
    return torch.stack(
        [
            2.0 * (x * z - w * y),
            2.0 * (y * z + w * x),
            1.0 - 2.0 * (x * x + y * y),
        ],
        dim=-1,
    )


def skew3(v: torch.Tensor) -> torch.Tensor:
    """Skew-symmetric cross-product matrix [v]_x for v of shape [..., 3]."""
    vx, vy, vz = v.unbind(-1)
    z = torch.zeros_like(vx)
    r0 = torch.stack([z, -vz, vy], dim=-1)
    r1 = torch.stack([vz, z, -vx], dim=-1)
    r2 = torch.stack([-vy, vx, z], dim=-1)
    return torch.stack([r0, r1, r2], dim=-2)


def rodrigues_rotmat(rotvec: torch.Tensor) -> torch.Tensor:
    """Exact SO(3) matrix exp([rotvec]_x) for rotvec [..., 3]."""
    ang = torch.linalg.vector_norm(rotvec, dim=-1, keepdim=True).unsqueeze(-1)  # [..., 1, 1]
    K = skew3(rotvec)
    ang2 = ang * ang
    c1 = torch.where(ang > 1e-5, torch.sin(ang) / ang.clamp_min(1e-5), 1.0 - ang2 / 6.0)
    c2 = torch.where(ang > 1e-5, (1.0 - torch.cos(ang)) / ang2.clamp_min(1e-10), 0.5 - ang2 / 24.0)
    eye = torch.eye(3, dtype=rotvec.dtype, device=rotvec.device)
    return eye + c1 * K + c2 * (K @ K)


def sym_inv3x3(S: torch.Tensor) -> torch.Tensor:
    """Exact closed-form inverse of batched 3x3 symmetric positive-definite matrix S [B, 3, 3]."""
    a = S[:, 0, 0]
    b = S[:, 0, 1]
    c = S[:, 0, 2]
    d = S[:, 1, 1]
    e = S[:, 1, 2]
    f = S[:, 2, 2]
    c00 = d * f - e * e
    c01 = c * e - b * f
    c02 = b * e - c * d
    c11 = a * f - c * c
    c12 = b * c - a * e
    c22 = a * d - b * b
    det = (a * c00 + b * c01 + c * c02).clamp_min(1e-12)
    inv_det = (1.0 / det).unsqueeze(-1).unsqueeze(-1)
    r0 = torch.stack([c00, c01, c02], dim=-1)
    r1 = torch.stack([c01, c11, c12], dim=-1)
    r2 = torch.stack([c02, c12, c22], dim=-1)
    return torch.stack([r0, r1, r2], dim=-2) * inv_det


# ---------------------------------------------------------------------------
# Primary Geodesic Metric & Smooth Geodesic Training Loss
# ---------------------------------------------------------------------------
def geodesic_angle_deg(q_pred: torch.Tensor, q_true: torch.Tensor, eps: float = 1e-6) -> torch.Tensor:
    """Exact sign-invariant SO(3) geodesic error in degrees (Codex Round-2 KT-4 spec).

    Formula: (180 / pi) * 2 * acos(clamp(abs(dot(unit_q_pred, unit_q_true)), 0, 1))
    Strictly rejects any zero/near-zero norm quaternion prediction (min_norm <= eps).
    """
    qp = q_pred.double()
    qt = q_true.double()
    p_norm = torch.linalg.vector_norm(qp, dim=-1, keepdim=True)
    t_norm = torch.linalg.vector_norm(qt, dim=-1, keepdim=True)
    min_p = float(p_norm.min().item())
    if not math.isfinite(min_p) or min_p <= eps:
        raise ValueError(f"Rejected zero/invalid-norm quaternion prediction: min_norm={min_p:.3e} <= {eps:.1e}")
    min_t = float(t_norm.min().item())
    if not math.isfinite(min_t) or min_t <= eps:
        raise ValueError(f"Invalid target quaternion norm: min_norm={min_t:.3e}")

    up = qp / p_norm
    ut = qt / t_norm
    dot = torch.clamp(torch.abs((up * ut).sum(dim=-1)), 0.0, 1.0)
    return ((180.0 / math.pi) * 2.0 * torch.acos(dot)).to(q_pred.dtype)


def geodesic_loss_rad(q_pred: torch.Tensor, q_true: torch.Tensor, eps: float = 1e-7) -> torch.Tensor:
    """Smooth sign-invariant geodesic angle in radians via Kahan's atan2 formula.

    Identical to 2 * acos(|<u_pred, u_true>|) to machine precision everywhere on S^3 / {+/-1},
    with bounded, NaN-free derivatives at 0.0 rad.
    """
    up = quat_normalize(q_pred, eps=eps)
    ut = quat_normalize(q_true, eps=eps)
    dot = (up * ut).sum(dim=-1, keepdim=True)
    ut_aligned = torch.where(dot >= 0.0, ut, -ut)
    diff_norm = torch.linalg.vector_norm(up - ut_aligned, dim=-1)
    sum_norm = torch.linalg.vector_norm(up + ut_aligned, dim=-1).clamp_min(eps)
    # On S^3, ||u - v|| = 2 sin(theta/4) and ||u + v|| = 2 cos(theta/4), so theta = 4 * atan2(||u-v||, ||u+v||).
    diff_smooth = torch.sqrt((up - ut_aligned).square().sum(dim=-1) + eps * eps)
    return 4.0 * torch.atan2(diff_smooth, sum_norm) - 4.0 * math.atan2(eps, 2.0)


def summarize_geodesic_errors(q_pred: torch.Tensor, q_true: torch.Tensor) -> dict[str, float]:
    """Compute full trajectory and final-horizon (T) geodesic error statistics in degrees."""
    err = geodesic_angle_deg(q_pred, q_true).detach().cpu().double().numpy()  # [B, T]
    final_err = err[:, -1]  # [B]
    seq_means = err.mean(axis=1)  # [B] per-window mean for paired window stats
    return {
        "mean_deg": float(err.mean()),
        "median_deg": float(np.median(err)),
        "p95_deg": float(np.percentile(err, 95)),
        "final_mean_deg": float(final_err.mean()),
        "final_median_deg": float(np.median(final_err)),
        "final_p95_deg": float(np.percentile(final_err, 95)),
        "window_mean_std_deg": float(seq_means.std(ddof=1)) if len(seq_means) > 1 else 0.0,
    }


# ---------------------------------------------------------------------------
# Baseline 1: DirectGyro (Open-Loop Quaternion Integration)
# ---------------------------------------------------------------------------
@torch.no_grad()
def run_direct_gyro(batch: IMUBatch) -> torch.Tensor:
    """Pure open-loop gyro dead reckoning: q_t = q_{t-1} (x) exp(0.5 * gyr_t * dt)."""
    gyr = batch.gyr.double()
    q = quat_normalize(batch.q0.double())
    dt = float(batch.dt)
    dqs = quat_exp_half(gyr * dt)
    T = gyr.shape[1]
    outs = []
    for t in range(T):
        q = quat_normalize(quat_mul(q, dqs[:, t]))
        outs.append(q)
    return torch.stack(outs, dim=1).to(batch.q0.dtype)


# ---------------------------------------------------------------------------
# Baseline 2: Madgwick 6-DoF IMU Attitude Filter (Train-Tuned Beta)
# ---------------------------------------------------------------------------
@torch.no_grad()
def run_madgwick(batch: IMUBatch, beta: float = 0.03) -> torch.Tensor:
    """Batched 6-DoF Madgwick gradient-descent IMU attitude filter (Body -> ENU).

    Safely gates accelerometer gradient step when ||acc_t|| < 0.5 m/s^2 (0-g dropout).
    """
    gyr = batch.gyr.double()
    acc = batch.acc.double()
    q = quat_normalize(batch.q0.double())
    dt = float(batch.dt)
    T = gyr.shape[1]
    outs = []

    zero_col = torch.zeros_like(q[:, :1])
    for t in range(T):
        wt = gyr[:, t]
        at = acc[:, t]
        a_norm = torch.linalg.vector_norm(at, dim=-1, keepdim=True)
        valid_acc = (a_norm > 0.5).to(q.dtype)
        a_hat = torch.where(a_norm > 0.5, at / a_norm.clamp_min(0.5), torch.zeros_like(at))

        w, x, y, z = q.unbind(-1)
        # Residual f(q) = R(q)^T [0, 0, 1]^T - a_hat
        fx = 2.0 * (x * z - w * y) - a_hat[:, 0]
        fy = 2.0 * (y * z + w * x) - a_hat[:, 1]
        fz = 1.0 - 2.0 * (x * x + y * y) - a_hat[:, 2]

        # Exact Jacobian transpose J(q)^T f(q)
        gw = -2.0 * y * fx + 2.0 * x * fy
        gx = 2.0 * z * fx + 2.0 * w * fy - 4.0 * x * fz
        gy = -2.0 * w * fx + 2.0 * z * fy - 4.0 * y * fz
        gz = 2.0 * x * fx + 2.0 * y * fy
        grad = torch.stack([gw, gx, gy, gz], dim=-1)
        grad_norm = torch.linalg.vector_norm(grad, dim=-1, keepdim=True)
        grad_hat = torch.where(grad_norm > 1e-12, grad / grad_norm.clamp_min(1e-12), torch.zeros_like(grad))

        # Quaternion rate q_dot = 0.5 * q (x) (0, wt) - beta * grad_hat
        w_quat = torch.cat([zero_col, wt], dim=-1)
        q_dot = 0.5 * quat_mul(q, w_quat) - (beta * valid_acc) * grad_hat
        q = quat_normalize(q + q_dot * dt)
        outs.append(q)

    return torch.stack(outs, dim=1).to(batch.q0.dtype)


# ---------------------------------------------------------------------------
# Baseline 3: AttitudeInEKF (6-State Right-Invariant / Error-State EKF)
# ---------------------------------------------------------------------------
@dataclasses.dataclass(frozen=True)
class InEKFParams:
    sigma_g: float = 0.02      # rad/s/sqrt(Hz) gyro noise spectral density
    sigma_bg: float = 0.005    # rad/s^2/sqrt(Hz) gyro bias random walk
    sigma_a: float = 0.6       # m/s^2 base accelerometer noise std
    k_acc: float = 3.0         # dynamic norm-deviation covariance multiplier on (||a|| - g)^2
    p0_att: float = 1e-4       # initial attitude error variance (rad^2)
    p0_bg: float = 0.02 ** 2   # initial gyro bias error variance ((rad/s)^2)


def run_attitude_inekf(
    batch: IMUBatch,
    params: InEKFParams,
    delta_gyr: torch.Tensor | None = None,
    delta_acc: torch.Tensor | None = None,
    log_r_scale: torch.Tensor | None = None,
    b0: torch.Tensor | None = None,
    use_double: bool = True,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Differentiable batched 6-state Attitude + Gyro-Bias Right-Invariant / Error-State EKF.

    State: (q in Spin(3), b_g in R^3) with local body-frame tangent error [d_theta, d_bg] in R^6:
      q_true = q (x) exp(0.5 * d_theta),   b_true = b_g + d_bg.

    Supports optional learned per-step residuals (delta_gyr, delta_acc, log_r_scale) for
    the Tier-2 Hybrid `InEKF + Residual MLP` competitor (`AI-IMU` / `AirIMU` / `TLIO` style).
    Returns (q_traj [B, T, 4], bg_traj [B, T, 3]).
    """
    dtype = torch.float64 if use_double else batch.gyr.dtype
    device = batch.gyr.device

    gyr = batch.gyr.to(dtype)
    acc = batch.acc.to(dtype)
    if delta_gyr is not None:
        gyr = gyr + delta_gyr.to(dtype)
    if delta_acc is not None:
        acc = acc + delta_acc.to(dtype)

    B, T, _ = gyr.shape
    dt = float(batch.dt)

    q = quat_normalize(batch.q0.to(dtype))
    bg = torch.zeros((B, 3), dtype=dtype, device=device) if b0 is None else b0.to(dtype).clone()

    eye3 = torch.eye(3, dtype=dtype, device=device)
    eye6 = torch.eye(6, dtype=dtype, device=device)

    P = torch.zeros((B, 6, 6), dtype=dtype, device=device)
    P[:, :3, :3] = params.p0_att * eye3
    P[:, 3:, 3:] = params.p0_bg * eye3

    Q = torch.zeros((6, 6), dtype=dtype, device=device)
    Q[:3, :3] = (params.sigma_g ** 2) * dt * eye3
    Q[3:, 3:] = (params.sigma_bg ** 2) * dt * eye3

    base_r_var = params.sigma_a ** 2
    q_outs = []
    bg_outs = []

    for t in range(T):
        wt = gyr[:, t] - bg
        w_dt = wt * dt
        q_pred = quat_normalize(quat_mul(q, quat_exp_half(w_dt)))

        # State transition F = [[R_step^T, -I_3 * dt], [0, I_3]] via fast 3x3 block ops (no in-place clone)
        R_step_T = rodrigues_rotmat(-w_dt)
        R_step = R_step_T.transpose(-1, -2)
        P00 = P[:, :3, :3]
        P01 = P[:, :3, 3:]
        P11 = P[:, 3:, 3:]
        RP01 = R_step_T @ P01
        P00_pred = (
            R_step_T @ P00 @ R_step
            - dt * (RP01 + RP01.transpose(-1, -2))
            + (dt * dt) * P11
            + Q[:3, :3]
        )
        P01_pred = RP01 - dt * P11
        P11_pred = P11 + Q[3:, 3:]
        P_pred = torch.cat(
            [
                torch.cat([P00_pred, P01_pred], dim=-1),
                torch.cat([P01_pred.transpose(-1, -2), P11_pred], dim=-1),
            ],
            dim=-2,
        )

        # Accelerometer gravity observation: h(q_true) = R(q_true)^T [0, 0, g]^T
        # Linearized around q_pred: h(q_pred (x) exp(0.5 * d_theta)) ~= g_body + [g_body]_x d_theta
        g_body = GRAVITY_MPS2 * gravity_dir_body(q_pred)  # [B, 3]
        at = acc[:, t]
        innov = at - g_body  # [B, 3]

        H_theta = skew3(g_body)  # [B, 3, 3]

        # Dynamic acceleration gating + 0-g sensor dropout protection + optional learned covariance
        a_norm = torch.linalg.vector_norm(at, dim=-1)  # [B]
        norm_dev_sq = (a_norm - GRAVITY_MPS2).square()
        r_var_scalar = base_r_var + params.k_acc * norm_dev_sq  # [B]
        # Inflate measurement variance massively during complete 0-g dropout (||a|| < 1.0 m/s^2)
        r_var_scalar = torch.where(a_norm < 1.0, r_var_scalar + 1e6, r_var_scalar)

        if log_r_scale is not None:
            # Per-axis adaptive noise scale exp(log_r_scale[:, t])
            r_diag = r_var_scalar.unsqueeze(-1) * torch.exp(log_r_scale[:, t].to(dtype).clamp(-3.0, 6.0))
            R_meas = torch.diag_embed(r_diag)
        else:
            R_meas = r_var_scalar.view(B, 1, 1) * eye3

        # Exploit block sparsity H = [H_theta, 0]:
        # H P_pred H^T = H_theta P_00 H_theta^T, and P_pred H^T = [P_00; P_10] H_theta^T
        P_00 = P_pred[:, :3, :3]
        PHt = P_pred[:, :, :3] @ H_theta.transpose(-1, -2)  # [B, 6, 3]
        S = H_theta @ P_00 @ H_theta.transpose(-1, -2) + R_meas  # [B, 3, 3]
        S_inv = sym_inv3x3(S)
        K = PHt @ S_inv  # [B, 6, 3]

        dx = (K @ innov.unsqueeze(-1)).squeeze(-1)  # [B, 6]
        d_theta = dx[:, :3].clamp(-0.5, 0.5)
        d_bg = dx[:, 3:].clamp(-0.2, 0.2)

        q = quat_normalize(quat_mul(q_pred, quat_exp_half(d_theta)))
        bg = bg + d_bg

        # Joseph-form covariance update: I - K H = [[I - K_0 H_theta, 0], [-K_1 H_theta, I]]
        KH_left = K @ H_theta  # [B, 6, 3]
        KH = torch.cat([KH_left, torch.zeros_like(KH_left)], dim=-1)
        I_KH = eye6 - KH
        P = I_KH @ P_pred @ I_KH.transpose(-1, -2) + K @ R_meas @ K.transpose(-1, -2)
        P = 0.5 * (P + P.transpose(-1, -2))

        q_outs.append(q)
        bg_outs.append(bg)

    return (
        torch.stack(q_outs, dim=1).to(batch.q0.dtype),
        torch.stack(bg_outs, dim=1).to(batch.q0.dtype),
    )


# ---------------------------------------------------------------------------
# Strict Train-Only Hyperparameter Tuning for Classical Filters
# ---------------------------------------------------------------------------
@torch.no_grad()
def tune_madgwick_on_train(
    train_nominal: IMUBatch,
    train_biased: IMUBatch,
    betas: tuple[float, ...] = (0.002, 0.005, 0.01, 0.018, 0.03, 0.05, 0.08, 0.12, 0.20, 0.35),
) -> dict[str, Any]:
    """Grid-search Madgwick beta strictly on TRAIN_TRIALS (nominal + synthetic train bias shift)."""
    best_beta = betas[0]
    best_score = float("inf")
    grid_log = []
    for b in betas:
        q_nom = run_madgwick(train_nominal, beta=b)
        q_bia = run_madgwick(train_biased, beta=b)
        e_nom = float(geodesic_angle_deg(q_nom, train_nominal.q_true).mean().item())
        e_bia = float(geodesic_angle_deg(q_bia, train_biased.q_true).mean().item())
        score = 0.5 * (e_nom + e_bia)
        grid_log.append({"beta": b, "train_nom_deg": round(e_nom, 4), "train_bias_deg": round(e_bia, 4), "mean_deg": round(score, 4)})
        if score < best_score:
            best_score = score
            best_beta = b
    return {"best_beta": best_beta, "best_train_score_deg": round(best_score, 4), "grid": grid_log}


def _eval_single_inekf_candidate(args: tuple[InEKFParams, IMUBatch, IMUBatch]) -> dict[str, Any]:
    torch.set_num_threads(1)
    p, train_nominal, train_biased = args
    with torch.no_grad():
        q_nom, _ = run_attitude_inekf(train_nominal, p, use_double=True)
        q_bia, _ = run_attitude_inekf(train_biased, p, use_double=True)
        e_nom = float(geodesic_angle_deg(q_nom, train_nominal.q_true).mean().item())
        e_bia = float(geodesic_angle_deg(q_bia, train_biased.q_true).mean().item())
    score = 0.5 * (e_nom + e_bia)
    return {
        "params": p,
        "params_dict": dataclasses.asdict(p),
        "train_nom_deg": round(e_nom, 4),
        "train_bias_deg": round(e_bia, 4),
        "mean_deg": round(score, 4),
        "raw_score": score,
    }


@torch.no_grad()
def tune_inekf_on_train(
    train_nominal: IMUBatch,
    train_biased: IMUBatch,
    max_workers: int = 12,
) -> dict[str, Any]:
    """Grid-search AttitudeInEKF parameters strictly on TRAIN_TRIALS (never touching test trials).

    Spans sigma_a in [1.0 .. 20.0] m/s^2 and k_acc in [4.0 .. 40.0] so high-g dynamic translations
    on TRAIN_TRIALS find an interior minimum without boundary clipping.
    """
    import concurrent.futures

    candidates = [
        InEKFParams(sigma_g=sg, sigma_bg=sbg, sigma_a=sa, k_acc=ka, p0_bg=0.008 ** 2)
        for sg in (0.015, 0.04)
        for sbg in (0.001, 0.003)
        for sa in (1.0, 4.0, 10.0, 20.0)
        for ka in (4.0, 10.0, 40.0)
    ]
    work = [(p, train_nominal, train_biased) for p in candidates]
    if max_workers > 1:
        with concurrent.futures.ProcessPoolExecutor(max_workers=min(max_workers, len(work))) as ex:
            scored = list(ex.map(_eval_single_inekf_candidate, work))
    else:
        scored = [_eval_single_inekf_candidate(w) for w in work]

    scored.sort(key=lambda r: r["raw_score"])
    best = scored[0]
    top_log = [
        {
            "params": r["params_dict"],
            "train_nom_deg": r["train_nom_deg"],
            "train_bias_deg": r["train_bias_deg"],
            "mean_deg": r["mean_deg"],
        }
        for r in scored[:5]
    ]
    return {
        "best_params": best["params"],
        "best_params_dict": best["params_dict"],
        "best_train_score_deg": best["mean_deg"],
        "top5_grid": top_log,
    }
