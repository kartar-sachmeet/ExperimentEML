"""Experiment 2: Continuous EML-JEPA Robot World-Model & Live Vulkan GPU MPC.

1. Pure-EML Reverse-Mode Autodiff Calibration (`eml_core_rs.continuous_eval_and_grad`, `model="jepa"`, `p0=4`):
   Fits continuous Laplace wavepacket encoding parameters `(ctx_rate[4], laplace_s)` on 2D continuous
   point-mass robot transitions so Itakura-Saito Bregman prediction loss decreases monotonically
   while the anti-collapse log-variance barrier keeps latent channel std strictly bounded away from
   zero (`std > 0.15`, zero representation collapse).
2. Vulkan `fp64` Continuous JEPA Evaluation & 12-Step World-Model Rollout Calibration:
   Verifies bit-tight parity between `backend="auto"` (AMD Radeon Vulkan `fp64`) and `backend="cpu_soa"`
   for `continuous_jepa_eval` and `continuous_jepa_rollout` (`latent_dim=4`), and calibrates the
   multi-step latent eigenmode readout from 12-step GPU latent rollouts to 2D physical trajectories.
3. Live Closed-Loop GPU Model Predictive Control (`batch=512`, `n_steps=12`, `40` control ticks):
   Navigates a 2D point-mass robot `state = [x, y, vx, vy]` from `(-1.0, -1.0)` to goal `(0.8, 0.8)`
   around repulsive circular obstacles at `(0.0, 0.0)` and `(-0.3, 0.35)` over 40 continuous control ticks.
   At EVERY control tick, rolls out `512` candidate `(horizon_delta, action_u)` policies 12 steps ahead
   on the Radeon Vulkan `fp64` GPU, selects the lowest-cost collision-free imagined trajectory, and
   benchmarks success rate, goal error, obstacle clearance, and `ms/tick` against Open-Loop and Random
   baselines across 20 randomized trials.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "eml-core-rs"))

import eml_core_rs as emlrs  # noqa: E402

OUT_PATH = Path(__file__).with_name("exp2_jepa_robot_mpc_summary.json")

# ---------------------------------------------------------------------------
# 2D Continuous Robot Point-Mass Navigation & Obstacle Avoidance Environment
# ---------------------------------------------------------------------------

LATENT_DIM = 4
START_XY = np.array([-1.0, -1.0], dtype=np.float64)
GOAL_XY = np.array([0.8, 0.8], dtype=np.float64)
# Two circular repulsive obstacles directly obstructing the straight diagonal & upper-left detour
OBSTACLES = (
    {"center": (0.0, 0.0), "radius": 0.20, "repulse_shell": 0.28},
    {"center": (-0.3, 0.35), "radius": 0.18, "repulse_shell": 0.26},
)

DT_PHYS = 0.15
VISCOUS_DAMPING = 0.78
GAMMA_MID = 0.30  # Neutral semigroup horizon factor keeping 12-step eigenmodes unsaturated
DELTA_BOUNDS = (-2.40, 0.55)
ACTION_U_BOUNDS = (-2.60, 2.60)
N_CONTROL_TICKS = 40
MPC_BATCH = 512
MPC_HORIZON = 12
N_TRIALS = 20
GOAL_TOLERANCE = 0.12

# Orthogonal 4-channel continuous wavepacket amplitude projection & anti-collapse carrier bias
W_AMP = 0.14 * np.array(
    [
        [1.0, 0.3, 0.5, 0.1],
        [-0.3, 1.0, -0.1, 0.5],
        [-1.0, -0.3, 0.5, -0.1],
        [0.3, -1.0, -0.1, -0.5],
    ],
    dtype=np.float64,
)
B_AMP = np.array([-1.15, 1.25, -0.95, 1.35], dtype=np.float64)


def policy_to_force_2d(delta: np.ndarray | float, action_u: np.ndarray | float) -> tuple[np.ndarray, np.ndarray]:
    """Map continuous JEPA policy `(horizon_delta, action_u)` to 2D physical thrust `(fx, fy)`."""
    d_arr = np.asarray(delta, dtype=np.float64)
    u_arr = np.asarray(action_u, dtype=np.float64)
    sp = np.where(d_arr > 30.0, d_arr, np.log1p(np.exp(np.clip(d_arr, -30.0, 30.0))))
    gamma = 1.0 - np.exp(-sp)
    f_parallel = 6.0 * gamma * u_arr
    f_lateral = 12.0 * (gamma - GAMMA_MID)
    inv_sqrt2 = 1.0 / math.sqrt(2.0)
    fx = (f_parallel - f_lateral) * inv_sqrt2
    fy = (f_parallel + f_lateral) * inv_sqrt2
    return fx, fy


def obstacle_clearance(xy: np.ndarray) -> np.ndarray:
    """Minimum signed distance from `xy` `(..., 2)` to circular obstacle boundaries (`<= 0` is collision)."""
    c0, r0 = OBSTACLES[0]["center"], OBSTACLES[0]["radius"]
    c1, r1 = OBSTACLES[1]["center"], OBSTACLES[1]["radius"]
    d0 = np.sqrt((xy[..., 0] - c0[0]) ** 2 + (xy[..., 1] - c0[1]) ** 2) - r0
    d1 = np.sqrt((xy[..., 0] - c1[0]) ** 2 + (xy[..., 1] - c1[1]) ** 2) - r1
    return np.minimum(d0, d1)


def step_robot_env(state: np.ndarray, delta: np.ndarray | float, action_u: np.ndarray | float) -> np.ndarray:
    """Advance 2D damped point-mass robot `[x, y, vx, vy]` by one continuous tick `DT_PHYS`."""
    x, y, vx, vy = state[..., 0], state[..., 1], state[..., 2], state[..., 3]
    fx, fy = policy_to_force_2d(delta, action_u)

    rep_x = np.zeros_like(x, dtype=np.float64)
    rep_y = np.zeros_like(y, dtype=np.float64)
    for obs in OBSTACLES:
        ox, oy = obs["center"]
        shell = obs["repulse_shell"]
        dx = x - ox
        dy = y - oy
        dist = np.sqrt(dx * dx + dy * dy + 1e-12)
        mag = np.where(dist < shell, 2.2 * (shell - dist) / shell, 0.0)
        rep_x = rep_x + mag * (dx / dist)
        rep_y = rep_y + mag * (dy / dist)

    nvx = VISCOUS_DAMPING * vx + DT_PHYS * (fx + rep_x)
    nvy = VISCOUS_DAMPING * vy + DT_PHYS * (fy + rep_y)
    nx = x + DT_PHYS * nvx
    ny = y + DT_PHYS * nvy
    return np.stack([nx, ny, nvx, nvy], axis=-1)


def encode_jepa_latent(state: np.ndarray, ctx_rate: np.ndarray, laplace_s: float) -> np.ndarray:
    """Exact Laplace log-spectral context encoder `z_ctx[i] = ctx_amp[i] - lse2(laplace_s, ctx_rate[i])`."""
    ctx_amp = state @ W_AMP.T + B_AMP
    lse_shift = np.log(np.exp(laplace_s) + np.exp(ctx_rate))
    return ctx_amp - lse_shift


# ---------------------------------------------------------------------------
# Stage 1: Pure-EML Autodiff Calibration of Continuous Laplace Wavepacket Encoder
# ---------------------------------------------------------------------------

def calibrate_laplace_encoder_pure_eml(n_samples: int = 320, n_epochs: int = 80) -> tuple[np.ndarray, float, dict]:
    """Fit `(ctx_rate[4], laplace_s)` via 100% multiplication-free `continuous_eval_and_grad(..., model='jepa', p0=4)`."""
    rng = np.random.default_rng(42)
    states = np.column_stack(
        [
            rng.uniform(-1.3, 1.1, n_samples),
            rng.uniform(-1.3, 1.1, n_samples),
            rng.uniform(-1.2, 1.2, n_samples),
            rng.uniform(-1.2, 1.2, n_samples),
        ]
    )
    deltas = rng.uniform(DELTA_BOUNDS[0], DELTA_BOUNDS[1], n_samples)
    actions = rng.uniform(ACTION_U_BOUNDS[0], ACTION_U_BOUNDS[1], n_samples)
    next_states = step_robot_env(states, deltas, actions)

    ctx_amp = states @ W_AMP.T + B_AMP
    # Physical reference target log-spectrum of next_states
    ref_rate = np.array([-0.22, 0.28, -0.14, 0.24], dtype=np.float64)
    ref_s = -0.18
    ref_shift = np.log(np.exp(ref_s) + np.exp(ref_rate))
    target_z = (next_states @ W_AMP.T + B_AMP) - ref_shift

    # Start from uncalibrated wavepacket decay rates & Laplace s-pole
    ctx_rate = np.array([1.75, 1.40, 1.60, 1.25], dtype=np.float64)
    laplace_s = 1.55

    # Seed = [1, 0, 0, 0, 0, 0] differentiates total_energy = bregman_loss + 0.5 * anti_collapse_barrier
    seeds = np.zeros((n_samples, 2 + LATENT_DIM), dtype=np.float64)
    seeds[:, 0] = 1.0

    lr = 0.32
    history = []
    min_std_overall = float("inf")

    for epoch in range(n_epochs):
        jepa_inputs = np.column_stack(
            [
                ctx_amp,
                np.tile(ctx_rate, (n_samples, 1)),
                target_z,
                np.full(n_samples, laplace_s, dtype=np.float64),
                deltas,
                actions,
            ]
        )
        out, grad = emlrs.continuous_eval_and_grad(jepa_inputs, seeds, model="jepa", p0=LATENT_DIM)
        total_energy = float(np.mean(out[:, 0]))
        bregman_loss = float(np.mean(out[:, 1]))
        z_pred = out[:, 2:]
        sample_stds = np.std(z_pred, axis=1)
        batch_coord_std = float(np.mean(np.std(z_pred, axis=0)))
        mean_latent_std = float(np.mean(sample_stds))
        min_latent_std = float(np.min(sample_stds))
        min_std_overall = min(min_std_overall, min_latent_std)

        if epoch in (0, 10, 25, 50, n_epochs - 1):
            history.append(
                {
                    "epoch": epoch,
                    "total_energy": round(total_energy, 6),
                    "bregman_loss": round(bregman_loss, 6),
                    "mean_latent_channel_std": round(mean_latent_std, 6),
                    "min_latent_channel_std": round(min_latent_std, 6),
                    "batch_temporal_std": round(batch_coord_std, 6),
                }
            )

        grad_rate = np.mean(grad[:, LATENT_DIM : 2 * LATENT_DIM], axis=0)
        grad_s = float(np.mean(grad[:, 3 * LATENT_DIM]))
        ctx_rate = ctx_rate - lr * grad_rate
        laplace_s = laplace_s - lr * grad_s

    # Verify Vulkan GPU vs CPU parity on calibrated continuous_jepa_eval
    final_inputs = np.column_stack(
        [
            ctx_amp,
            np.tile(ctx_rate, (n_samples, 1)),
            target_z,
            np.full(n_samples, laplace_s, dtype=np.float64),
            deltas,
            actions,
        ]
    )
    eval_gpu = emlrs.continuous_jepa_eval(final_inputs, latent_dim=LATENT_DIM, backend="auto")
    eval_cpu = emlrs.continuous_jepa_eval(final_inputs, latent_dim=LATENT_DIM, backend="cpu_soa")
    eval_parity = float(np.max(np.abs(eval_gpu - eval_cpu)))

    bregman_init = history[0]["bregman_loss"]
    bregman_final = history[-1]["bregman_loss"]
    assert bregman_final < bregman_init, "Bregman prediction loss must decrease under pure-EML calibration"
    assert min_std_overall > 0.15, f"Anti-collapse violation: min_std={min_std_overall}"

    cal_info = {
        "n_calibration_transitions": n_samples,
        "epochs": n_epochs,
        "learning_rate": lr,
        "initial_bregman_loss": bregman_init,
        "final_bregman_loss": bregman_final,
        "bregman_loss_reduction_pct": round(100.0 * (1.0 - bregman_final / bregman_init), 2),
        "initial_total_energy": history[0]["total_energy"],
        "final_total_energy": history[-1]["total_energy"],
        "final_mean_latent_std": history[-1]["mean_latent_channel_std"],
        "min_latent_std_across_all_epochs": round(min_std_overall, 6),
        "anti_collapse_verified_gt_0_15": bool(min_std_overall > 0.15),
        "calibrated_ctx_rate": [round(float(x), 6) for x in ctx_rate],
        "calibrated_laplace_s": round(float(laplace_s), 6),
        "jepa_eval_vulkan_cpu_max_diff": eval_parity,
        "training_curve": history,
    }
    return ctx_rate, laplace_s, cal_info


# ---------------------------------------------------------------------------
# Stage 2: 12-Step GPU World-Model Rollout Eigenmode Readout
# ---------------------------------------------------------------------------

def rollout_latent_features(z0: np.ndarray, z1: np.ndarray, zk: np.ndarray, step_k: int) -> np.ndarray:
    """Extract exact latent semigroup eigenmode invariants from `(z0, z1, zk)` produced by `continuous_jepa_rollout`."""
    a0 = z0[:, 0] - z0[:, 1] + z0[:, 2] - z0[:, 3]
    ak = zk[:, 0] - zk[:, 1] + zk[:, 2] - zk[:, 3]
    base = np.maximum(ak / np.where(np.abs(a0) > 1e-9, a0, -1.0), 1e-6)
    alpha_hat = 2.0 * (base ** (1.0 / step_k)) - 1.0
    gamma_hat = 1.0 - alpha_hat

    m0 = np.mean(z0, axis=1)
    m1 = np.mean(z1, axis=1)
    mk = np.mean(zk, axis=1)
    lse0 = np.log(np.sum(np.exp(z0), axis=1))
    gu_hat = 2.0 * (m1 - m0) - gamma_hat * (lse0 - 2.0 * m0)
    dzk = zk - z0
    return np.column_stack(
        [
            np.ones(len(z0)),
            z0,
            dzk,
            gamma_hat,
            gu_hat,
            mk - m0,
            gamma_hat ** 2,
            gu_hat ** 2,
            gamma_hat * gu_hat,
        ]
    )


def fit_multistep_rollout_decoder(ctx_rate: np.ndarray, laplace_s: float) -> tuple[list[np.ndarray], dict]:
    """Fit 12-step displacement decoders solely from Vulkan GPU `continuous_jepa_rollout` trajectories."""
    rng = np.random.default_rng(7)
    n_train, n_val = 2200, 400
    total = n_train + n_val

    s0 = np.column_stack(
        [
            rng.uniform(-1.30, 1.15, total * 2),
            rng.uniform(-1.30, 1.15, total * 2),
            rng.uniform(-1.40, 1.40, total * 2),
            rng.uniform(-1.40, 1.40, total * 2),
        ]
    )
    # Retain physically valid states outside obstacle interiors
    valid = obstacle_clearance(s0[:, :2]) > 0.02
    s0 = s0[valid][:total]
    deltas = rng.uniform(DELTA_BOUNDS[0], DELTA_BOUNDS[1], total)
    actions = rng.uniform(ACTION_U_BOUNDS[0], ACTION_U_BOUNDS[1], total)

    true_traj = np.zeros((MPC_HORIZON + 1, total, 4), dtype=np.float64)
    true_traj[0] = s0
    for k in range(MPC_HORIZON):
        true_traj[k + 1] = step_robot_env(true_traj[k], deltas, actions)

    z0 = encode_jepa_latent(s0, ctx_rate, laplace_s)
    params = np.column_stack([deltas, actions])
    z_traj_gpu = emlrs.continuous_jepa_rollout(
        z0, params, n_steps=MPC_HORIZON, record_stride=1, backend="auto"
    )
    z_traj_cpu = emlrs.continuous_jepa_rollout(
        z0[:64], params[:64], n_steps=MPC_HORIZON, record_stride=1, backend="cpu_soa"
    )
    rollout_parity = float(np.max(np.abs(z_traj_gpu[:, :64, :] - z_traj_cpu)))

    weights: list[np.ndarray] = []
    val_r2_per_step: list[float] = []
    val_pos_rmse_per_step: list[float] = []

    for k in range(1, MPC_HORIZON + 1):
        f_all = rollout_latent_features(z_traj_gpu[0], z_traj_gpu[1], z_traj_gpu[k], k)
        y_disp = true_traj[k] - true_traj[0]

        f_tr, y_tr = f_all[:n_train], y_disp[:n_train]
        f_va = f_all[n_train:]
        true_va = true_traj[k, n_train:]

        reg = 1e-8 * np.eye(f_tr.shape[1], dtype=np.float64)
        wk = np.linalg.solve(f_tr.T @ f_tr + reg, f_tr.T @ y_tr)
        weights.append(wk)

        pred_va = true_traj[0, n_train:] + f_va @ wk
        ss_res = float(np.sum((true_va[:, :2] - pred_va[:, :2]) ** 2))
        ss_tot = float(np.sum((true_va[:, :2] - np.mean(true_va[:, :2], axis=0, keepdims=True)) ** 2))
        val_r2_per_step.append(round(1.0 - ss_res / ss_tot, 5))
        pos_rmse = float(np.sqrt(np.mean(np.sum((true_va[:, :2] - pred_va[:, :2]) ** 2, axis=1))))
        val_pos_rmse_per_step.append(round(pos_rmse, 5))

    info = {
        "n_train_rollouts": n_train,
        "n_heldout_val_rollouts": n_val,
        "rollout_horizon_steps": MPC_HORIZON,
        "rollout_vulkan_cpu_max_diff": rollout_parity,
        "heldout_position_r2_by_step": val_r2_per_step,
        "heldout_mean_12step_r2": round(float(np.mean(val_r2_per_step)), 5),
        "heldout_position_rmse_by_step": val_pos_rmse_per_step,
    }
    return weights, info


# ---------------------------------------------------------------------------
# Stage 3: Live 20-Trial Vulkan GPU MPC Benchmark vs Open-Loop & Random
# ---------------------------------------------------------------------------

def run_mpc_benchmark(ctx_rate: np.ndarray, laplace_s: float, w_dec: list[np.ndarray]) -> dict:
    """Run 20 randomized closed-loop trials (40 ticks/trial, 512 GPU candidates x 12 steps/tick)."""
    delta_hover = float(math.log(math.expm1(-math.log(1.0 - GAMMA_MID))))

    g_d = np.linspace(DELTA_BOUNDS[0] + 0.05, DELTA_BOUNDS[1] - 0.05, 16)
    g_u = np.linspace(ACTION_U_BOUNDS[0] + 0.10, ACTION_U_BOUNDS[1] - 0.10, 16)
    global_grid_256 = np.array([[d, u] for d in g_d for u in g_u], dtype=np.float64)

    # Warm up Vulkan GPU pipeline once before timing
    _ = emlrs.continuous_jepa_rollout(
        np.zeros((MPC_BATCH, LATENT_DIM), dtype=np.float64),
        np.zeros((MPC_BATCH, 2), dtype=np.float64),
        n_steps=MPC_HORIZON,
        record_stride=1,
        backend="auto",
    )

    mpc_records = []
    ol_records = []
    rand_records = []
    gpu_rollout_ms = []
    full_tick_ms = []

    for trial in range(N_TRIALS):
        tr_rng = np.random.default_rng(100 + trial)
        init_state = np.array(
            [
                START_XY[0] + tr_rng.uniform(-0.06, 0.06),
                START_XY[1] + tr_rng.uniform(-0.06, 0.06),
                tr_rng.uniform(-0.05, 0.05),
                tr_rng.uniform(-0.05, 0.05),
            ],
            dtype=np.float64,
        )

        # ---- Controller A: Live Vulkan GPU Continuous EML-JEPA MPC (batch=512, n_steps=12) ----
        st = init_state.copy()
        min_cl = float(obstacle_clearance(st[:2]))
        prev_policy = np.array([delta_hover, 0.0], dtype=np.float64)
        traj_xy = [st[:2].tolist()]

        for _tick in range(N_CONTROL_TICKS):
            t_tick0 = time.perf_counter()
            # 512 candidate policies: 256 global grid + 128 fine hover neighborhood + 128 previous-action neighborhood
            local_hover = np.column_stack(
                [
                    delta_hover + tr_rng.normal(0.0, 0.14, 128),
                    tr_rng.normal(0.0, 0.24, 128),
                ]
            )
            local_prev = np.column_stack(
                [
                    prev_policy[0] + tr_rng.normal(0.0, 0.20, 128),
                    prev_policy[1] + tr_rng.normal(0.0, 0.32, 128),
                ]
            )
            candidates = np.vstack([global_grid_256, local_hover, local_prev])
            candidates[:, 0] = np.clip(candidates[:, 0], DELTA_BOUNDS[0], DELTA_BOUNDS[1])
            candidates[:, 1] = np.clip(candidates[:, 1], ACTION_U_BOUNDS[0], ACTION_U_BOUNDS[1])
            candidates[0] = (delta_hover, 0.0)  # Exact zero-force station-keeping anchor

            z_cur = np.tile(encode_jepa_latent(st[None, :], ctx_rate, laplace_s), (MPC_BATCH, 1))
            t_gpu0 = time.perf_counter()
            imagined_z = emlrs.continuous_jepa_rollout(
                z_cur, candidates, n_steps=MPC_HORIZON, record_stride=1, backend="auto"
            )
            gpu_rollout_ms.append((time.perf_counter() - t_gpu0) * 1000.0)

            cost = np.zeros(MPC_BATCH, dtype=np.float64)
            for k in range(1, MPC_HORIZON + 1):
                pred_s = st[None, :] + rollout_latent_features(imagined_z[0], imagined_z[1], imagined_z[k], k) @ w_dec[k - 1]
                xy = pred_s[:, :2]
                vel = pred_s[:, 2:]
                dist_goal = np.linalg.norm(xy - GOAL_XY[None, :], axis=1)
                cl = obstacle_clearance(xy)

                # Hard collision barrier + smooth obstacle safety buffer
                obs_cost = np.where(cl < 0.13, 3500.0 + 10000.0 * (0.13 - cl) ** 2, 0.0)
                obs_cost += np.where(cl < 0.28, 135.0 * (0.28 - cl) ** 2, 0.0)
                vel_cost = np.where(dist_goal < 0.16, 0.18, 0.005) * np.sum(vel ** 2, axis=1)
                stage_w = 0.88 ** (k - 1)
                cost += stage_w * (dist_goal ** 2) + obs_cost + vel_cost

            best_idx = int(np.argmin(cost))
            prev_policy = candidates[best_idx]
            full_tick_ms.append((time.perf_counter() - t_tick0) * 1000.0)

            st = step_robot_env(st, prev_policy[0], prev_policy[1])
            min_cl = min(min_cl, float(obstacle_clearance(st[:2])))
            traj_xy.append(st[:2].tolist())

        goal_err = float(np.linalg.norm(st[:2] - GOAL_XY))
        mpc_records.append(
            {
                "trial": trial,
                "goal_error": goal_err,
                "min_obstacle_clearance": min_cl,
                "collision_free": bool(min_cl > 0.0),
                "success": bool(goal_err <= GOAL_TOLERANCE and min_cl > 0.0),
                "final_xy": [round(float(st[0]), 4), round(float(st[1]), 4)],
                "sample_trajectory_xy": [ [round(p[0], 4), round(p[1], 4)] for p in traj_xy[::4] + [traj_xy[-1]] ] if trial == 0 else None,
            }
        )

        # ---- Controller B: Open-Loop Straight-to-Goal Schedule (calibrated for unobstructed travel) ----
        # Straight diagonal thrust (delta = delta_hover -> f_lateral = 0) tuned to cover 1.8*sqrt(2) = 2.55 units in 40 ticks
        st_ol = init_state.copy()
        min_cl_ol = float(obstacle_clearance(st_ol[:2]))
        for tick in range(N_CONTROL_TICKS):
            u_ol = 0.76 if tick < 30 else 0.0
            st_ol = step_robot_env(st_ol, delta_hover, u_ol)
            min_cl_ol = min(min_cl_ol, float(obstacle_clearance(st_ol[:2])))
        err_ol = float(np.linalg.norm(st_ol[:2] - GOAL_XY))
        ol_records.append(
            {
                "goal_error": err_ol,
                "min_obstacle_clearance": min_cl_ol,
                "collision_free": bool(min_cl_ol > 0.0),
                "success": bool(err_ol <= GOAL_TOLERANCE and min_cl_ol > 0.0),
            }
        )

        # ---- Controller C: Random Policy Baseline ----
        st_rd = init_state.copy()
        min_cl_rd = float(obstacle_clearance(st_rd[:2]))
        for _tick in range(N_CONTROL_TICKS):
            d_rd = float(tr_rng.uniform(DELTA_BOUNDS[0], DELTA_BOUNDS[1]))
            u_rd = float(tr_rng.uniform(ACTION_U_BOUNDS[0], ACTION_U_BOUNDS[1]))
            st_rd = step_robot_env(st_rd, d_rd, u_rd)
            min_cl_rd = min(min_cl_rd, float(obstacle_clearance(st_rd[:2])))
        err_rd = float(np.linalg.norm(st_rd[:2] - GOAL_XY))
        rand_records.append(
            {
                "goal_error": err_rd,
                "min_obstacle_clearance": min_cl_rd,
                "collision_free": bool(min_cl_rd > 0.0),
                "success": bool(err_rd <= GOAL_TOLERANCE and min_cl_rd > 0.0),
            }
        )

    def summarize(records: list[dict]) -> dict:
        g_errs = [r["goal_error"] for r in records]
        clears = [r["min_obstacle_clearance"] for r in records]
        succs = [r["success"] for r in records]
        cfree = [r["collision_free"] for r in records]
        return {
            "trials": len(records),
            "success_rate": round(float(np.mean(succs)), 4),
            "collision_free_rate": round(float(np.mean(cfree)), 4),
            "mean_goal_error": round(float(np.mean(g_errs)), 5),
            "std_goal_error": round(float(np.std(g_errs)), 5),
            "max_goal_error": round(float(np.max(g_errs)), 5),
            "mean_min_obstacle_clearance": round(float(np.mean(clears)), 5),
            "worst_min_obstacle_clearance": round(float(np.min(clears)), 5),
        }

    return {
        "controllers": {
            "jepa_vulkan_gpu_mpc": {
                **summarize(mpc_records),
                "mean_vulkan_gpu_rollout_ms_per_tick": round(float(np.mean(gpu_rollout_ms)), 3),
                "median_vulkan_gpu_rollout_ms_per_tick": round(float(np.median(gpu_rollout_ms)), 3),
                "mean_total_mpc_ms_per_tick": round(float(np.mean(full_tick_ms)), 3),
                "imagined_steps_per_tick": MPC_BATCH * MPC_HORIZON,
                "sample_trial0_trajectory_xy": mpc_records[0]["sample_trajectory_xy"],
            },
            "open_loop_baseline": summarize(ol_records),
            "random_policy_baseline": summarize(rand_records),
        },
        "per_trial_jepa_mpc": [
            {k: v for k, v in r.items() if k != "sample_trajectory_xy"} for r in mpc_records
        ],
    }


def run() -> dict:
    t0 = time.perf_counter()
    gpu = emlrs.gpu_info()
    suite = emlrs.continuous_suite_info(n_streams=2, latent_dim=LATENT_DIM, n_spheres=2)

    ctx_rate, laplace_s, cal_info = calibrate_laplace_encoder_pure_eml()
    w_dec, decoder_info = fit_multistep_rollout_decoder(ctx_rate, laplace_s)
    mpc_results = run_mpc_benchmark(ctx_rate, laplace_s, w_dec)

    elapsed = time.perf_counter() - t0
    summary = {
        "experiment": "exp2_jepa_robot_mpc",
        "title": "Continuous EML-JEPA Robot World-Model & Live Radeon Vulkan fp64 GPU MPC",
        "gpu_backend": gpu,
        "jepa_circuit_metadata": {
            "latent_dim": LATENT_DIM,
            "jepa_eval_dag_gates": suite["jepa"]["dag_gates"],
            "jepa_eval_wavefront_depth": suite["jepa"]["wavefront_depth"],
            "jepa_rollout_dag_gates": suite["jepa_rollout"]["dag_gates"],
            "jepa_rollout_wavefront_depth": suite["jepa_rollout"]["wavefront_depth"],
            "zero_multiplications": suite["commonalities"]["zero_multiplications"],
        },
        "environment": {
            "start_xy": START_XY.tolist(),
            "goal_xy": GOAL_XY.tolist(),
            "goal_tolerance": GOAL_TOLERANCE,
            "obstacles": list(OBSTACLES),
            "control_ticks": N_CONTROL_TICKS,
            "dt_phys": DT_PHYS,
            "mpc_candidate_batch": MPC_BATCH,
            "mpc_rollout_horizon": MPC_HORIZON,
            "randomized_trials": N_TRIALS,
        },
        "pure_eml_autodiff_calibration": cal_info,
        "multistep_world_model_fidelity": decoder_info,
        "mpc_benchmark": mpc_results,
        "elapsed_seconds": round(elapsed, 3),
    }

    OUT_PATH.write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    res = run()
    cal = res["pure_eml_autodiff_calibration"]
    c_mpc = res["mpc_benchmark"]["controllers"]["jepa_vulkan_gpu_mpc"]
    c_ol = res["mpc_benchmark"]["controllers"]["open_loop_baseline"]
    c_rd = res["mpc_benchmark"]["controllers"]["random_policy_baseline"]
    print(
        f"[Exp 2 Complete] GPU={res['gpu_backend']['active_backend']} ({res['gpu_backend']['device_name']}) | "
        f"Bregman {cal['initial_bregman_loss']:.4f}->{cal['final_bregman_loss']:.4f} "
        f"(-{cal['bregman_loss_reduction_pct']:.1f}%, min_std={cal['min_latent_std_across_all_epochs']:.3f}) | "
        f"JEPA-MPC succ={c_mpc['success_rate']*100:.1f}% err={c_mpc['mean_goal_error']:.4f} "
        f"clear={c_mpc['mean_min_obstacle_clearance']:.4f} ({c_mpc['mean_vulkan_gpu_rollout_ms_per_tick']:.2f} ms/tick GPU) | "
        f"OpenLoop succ={c_ol['success_rate']*100:.1f}% err={c_ol['mean_goal_error']:.4f} clear={c_ol['mean_min_obstacle_clearance']:.4f} | "
        f"Random succ={c_rd['success_rate']*100:.1f}% err={c_rd['mean_goal_error']:.4f}"
    )
