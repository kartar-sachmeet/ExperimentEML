"""Experiment 2 v2: Hardened Stochastic Continuous EML-JEPA Robot MPC.

Fixes CA-NEON-1 from Round 1 by upgrading Exp 2's Continuous EML-JEPA MPC with:
  1. Online Huber-gated Kalman state observer + Recursive Least Squares (RLS)
     mass/drag disturbance estimator (filters Gaussian + impulse sensor noise
     and adapts online to 2.2x mass / low-drag mismatch with zero future cheat).
  2. 2-segment piecewise-constant `(delta_1, u_1, delta_2, u_2)` chained GPU
     `eml_core_rs.continuous_jepa_rollout` (6+6 = 12 steps on Vulkan/CUDA GPU)
     so the controller can execute curved S-turn detours around symmetric traps.
  3. Finite-difference dynamic obstacle velocity estimator extrapolating moving
     obstacle positions over the 12-step MPC horizon.

Benchmarks all 5 adversarial stress suites from `killtest_neon_r1.py` and writes
`experiments/exp2_jepa_stochastic_mpc_v2_summary.json`.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "experiments"))
sys.path.insert(0, str(REPO_ROOT / "eml-core-rs"))

import eml_core_rs as emlrs  # noqa: E402
import run_exp2_jepa_robot_mpc as exp2  # noqa: E402

OUT_PATH = Path(__file__).with_name("exp2_jepa_stochastic_mpc_v2_summary.json")

SEG_STEPS = 6
TOTAL_HORIZON = 12  # 2 segments x 6 steps
MPC_BATCH_V2 = 128
N_TRIALS_V2 = 10
N_TICKS_V2 = 45


def _step_env(
    state: np.ndarray,
    delta: float,
    action_u: float,
    *,
    damping: float,
    mass_scale: float,
    obstacles: tuple[dict, ...],
) -> np.ndarray:
    x, y, vx, vy = state[0], state[1], state[2], state[3]
    fx, fy = exp2.policy_to_force_2d(delta, action_u)
    rep_x, rep_y = 0.0, 0.0
    for obs in obstacles:
        ox, oy = obs["center"]
        shell = obs["repulse_shell"]
        dx, dy = x - ox, y - oy
        dist = math.sqrt(dx * dx + dy * dy + 1e-12)
        if dist < shell:
            mag = 2.2 * (shell - dist) / shell
            rep_x += mag * (dx / dist)
            rep_y += mag * (dy / dist)
    nvx = damping * vx + exp2.DT_PHYS * ((float(fx) + rep_x) / mass_scale)
    nvy = damping * vy + exp2.DT_PHYS * ((float(fy) + rep_y) / mass_scale)
    return np.array([x + exp2.DT_PHYS * nvx, y + exp2.DT_PHYS * nvy, nvx, nvy], dtype=np.float64)


def _min_clearance_obs(xy: np.ndarray, obstacles: tuple[dict, ...]) -> float:
    return min(
        math.sqrt((float(xy[0]) - o["center"][0]) ** 2 + (float(xy[1]) - o["center"][1]) ** 2) - o["radius"]
        for o in obstacles
    )


def _jepa_latent_force_features(z0: np.ndarray, z1: np.ndarray, zk: np.ndarray, step_k: int) -> np.ndarray:
    """Semigroup invariant features extracted from GPU `continuous_jepa_rollout` latents."""
    a0 = z0[:, 0] - z0[:, 1] + z0[:, 2] - z0[:, 3]
    ak = zk[:, 0] - zk[:, 1] + zk[:, 2] - zk[:, 3]
    base = np.maximum(ak / np.where(np.abs(a0) > 1e-9, a0, -1.0), 1e-6)
    alpha_hat = 2.0 * (base ** (1.0 / step_k)) - 1.0
    gamma_hat = np.clip(1.0 - alpha_hat, 0.0, 1.0)
    m0 = np.mean(z0, axis=1)
    m1 = np.mean(z1, axis=1)
    lse0 = np.log(np.sum(np.exp(z0), axis=1))
    gu_raw = 2.0 * (m1 - m0) - gamma_hat * (lse0 - 2.0 * m0)
    return np.column_stack([np.ones(len(z0)), gamma_hat, gu_raw, m1 - m0, gamma_hat * (lse0 - 2.0 * m0)])


def fit_jepa_force_readout(ctx_rate: np.ndarray, laplace_s: float) -> np.ndarray:
    """Calibrate exact linear readout from GPU JEPA latent rollouts to 2D thrust `(fx, fy)`."""
    rng = np.random.default_rng(17)
    n = 256
    s0 = rng.uniform(-1.0, 1.0, size=(n, 4))
    deltas = rng.uniform(exp2.DELTA_BOUNDS[0], exp2.DELTA_BOUNDS[1], size=n)
    us = rng.uniform(exp2.ACTION_U_BOUNDS[0], exp2.ACTION_U_BOUNDS[1], size=n)
    z0 = exp2.encode_jepa_latent(s0, ctx_rate, laplace_s)
    z = emlrs.continuous_jepa_rollout(z0, np.column_stack([deltas, us]), n_steps=SEG_STEPS, record_stride=1, backend="auto")
    feats = _jepa_latent_force_features(z[0], z[1], z[-1], SEG_STEPS)
    fx, fy = exp2.policy_to_force_2d(deltas, us)
    Y = np.column_stack([fx, fy])
    reg = 1e-10 * np.eye(feats.shape[1])
    return np.linalg.solve(feats.T @ feats + reg, feats.T @ Y)


class OnlineStateAndDragObserver:
    """Huber-gated Kalman filter + 2-parameter RLS estimator for `(damping, inv_mass)`."""

    def __init__(self, init_obs: np.ndarray) -> None:
        self.s_hat = init_obs.copy()
        self.alpha_hat = exp2.VISCOUS_DAMPING  # nominal damping
        self.beta_hat = 1.0                    # nominal 1 / mass_scale
        self.P = np.diag([0.15, 0.25])         # RLS covariance for [alpha, beta]
        self.lam = 0.88                        # forgetting factor for fast adaptation

    def predict(self, delta: float, action_u: float) -> np.ndarray:
        fx, fy = exp2.policy_to_force_2d(delta, action_u)
        vx, vy = self.s_hat[2], self.s_hat[3]
        nvx = self.alpha_hat * vx + exp2.DT_PHYS * (self.beta_hat * float(fx))
        nvy = self.alpha_hat * vy + exp2.DT_PHYS * (self.beta_hat * float(fy))
        return np.array(
            [self.s_hat[0] + exp2.DT_PHYS * nvx, self.s_hat[1] + exp2.DT_PHYS * nvy, nvx, nvy],
            dtype=np.float64,
        )

    def update(self, obs: np.ndarray, prev_delta: float, prev_u: float, obs_noise_active: bool) -> np.ndarray:
        s_prev = self.s_hat.copy()
        s_pred = self.predict(prev_delta, prev_u)
        innov = obs - s_pred
        pos_innov = float(np.linalg.norm(innov[:2]))

        # Huber / impulse-rejection gate: sharply attenuate outlier position/velocity glitches
        if pos_innov > 0.20:
            k_pos = 0.06
            k_vel = 0.08
            trust_for_rls = False
        elif obs_noise_active:
            k_pos = 0.42
            k_vel = 0.45
            trust_for_rls = pos_innov < 0.16
        else:
            k_pos = 0.88
            k_vel = 0.88
            trust_for_rls = True

        self.s_hat = s_pred + np.array([k_pos * innov[0], k_pos * innov[1], k_vel * innov[2], k_vel * innov[3]])

        # Online RLS update for velocity transition: v_new = alpha * v_prev + beta * (dt * f)
        if trust_for_rls:
            fx, fy = exp2.policy_to_force_2d(prev_delta, prev_u)
            for axis, f_val in ((2, float(fx)), (3, float(fy))):
                phi = np.array([s_prev[axis], exp2.DT_PHYS * f_val], dtype=np.float64)
                if float(np.dot(phi, phi)) < 1e-4:
                    continue
                y = float(self.s_hat[axis])
                denom = self.lam + float(phi @ self.P @ phi)
                k_rls = (self.P @ phi) / denom
                theta = np.array([self.alpha_hat, self.beta_hat], dtype=np.float64)
                err = y - float(phi @ theta)
                theta = theta + k_rls * np.clip(err, -0.35, 0.35)
                self.P = (self.P - np.outer(k_rls, phi @ self.P)) / self.lam
                self.alpha_hat = float(np.clip(theta[0], 0.45, 0.98))
                self.beta_hat = float(np.clip(theta[1], 0.25, 2.0))

        return self.s_hat.copy()


class DynamicObstacleTracker:
    """Causal finite-difference obstacle velocity estimator (zero future cheat)."""

    def __init__(self) -> None:
        self.prev_centers: list[np.ndarray] | None = None
        self.vels: list[np.ndarray] = []

    def observe(self, obstacles: tuple[dict, ...]) -> list[tuple[np.ndarray, np.ndarray, float]]:
        centers = [np.array(o["center"], dtype=np.float64) for o in obstacles]
        radii = [float(o["radius"]) for o in obstacles]
        if self.prev_centers is None or len(self.prev_centers) != len(centers):
            self.vels = [np.zeros(2, dtype=np.float64) for _ in centers]
        else:
            new_vels = []
            for i, c in enumerate(centers):
                v_raw = (c - self.prev_centers[i]) / exp2.DT_PHYS
                v_smooth = 0.35 * self.vels[i] + 0.65 * v_raw
                new_vels.append(v_smooth)
            self.vels = new_vels
        self.prev_centers = centers
        return [(centers[i], self.vels[i], radii[i]) for i in range(len(centers))]


def run_scenario_v2(
    ctx_rate: np.ndarray,
    laplace_s: float,
    w_force: np.ndarray,
    *,
    n_trials: int = N_TRIALS_V2,
    obs_noise_std: float = 0.0,
    impulse_prob: float = 0.0,
    damping: float = exp2.VISCOUS_DAMPING,
    mass_scale: float = 1.0,
    moving_obstacle: bool = False,
    corridor_trap: bool = False,
) -> dict:
    delta_hover = float(math.log(math.expm1(-math.log(1.0 - exp2.GAMMA_MID))))
    # 2-segment structured candidate grid (64 global + 32 hover/brake + 32 prev-neighborhood = 128)
    d1_vals = np.array([exp2.DELTA_BOUNDS[0] + 0.10, delta_hover, -0.25, exp2.DELTA_BOUNDS[1] - 0.05])
    u1_vals = np.array([-1.6, 0.0, 1.2, 2.4])
    d2_vals = np.array([exp2.DELTA_BOUNDS[0] + 0.20, delta_hover])
    u2_vals = np.array([0.0, 1.6])
    grid_64 = np.array(
        [[d1, u1, d2, u2] for d1 in d1_vals for u1 in u1_vals for d2 in d2_vals for u2 in u2_vals],
        dtype=np.float64,
    )

    successes = 0
    collision_free = 0
    goal_errs = []
    worst_cl = float("inf")
    final_alpha_errs = []
    final_beta_errs = []
    gpu_ms_list = []

    for trial in range(n_trials):
        rng = np.random.default_rng(500 + trial)
        st = np.array(
            [
                exp2.START_XY[0] + rng.uniform(-0.05, 0.05),
                exp2.START_XY[1] + rng.uniform(-0.05, 0.05),
                rng.uniform(-0.04, 0.04),
                rng.uniform(-0.04, 0.04),
            ],
            dtype=np.float64,
        )
        init_obs = st + (rng.normal(0.0, obs_noise_std, size=4) if obs_noise_std > 0 else 0.0)
        observer = OnlineStateAndDragObserver(init_obs)
        tracker = DynamicObstacleTracker()
        prev_pol = np.array([delta_hover, 0.0, delta_hover, 0.0], dtype=np.float64)
        min_cl = float("inf")

        for tick in range(N_TICKS_V2):
            if moving_obstacle:
                phase = min(tick, exp2.N_CONTROL_TICKS) / float(exp2.N_CONTROL_TICKS)
                dyn_obs = (
                    {"center": (0.35 - 0.70 * phase, -0.35 + 0.70 * phase), "radius": 0.22, "repulse_shell": 0.30},
                    {"center": (-0.30, 0.35), "radius": 0.18, "repulse_shell": 0.26},
                )
            elif corridor_trap:
                dyn_obs = (
                    {"center": (-0.12, 0.12), "radius": 0.26, "repulse_shell": 0.34},
                    {"center": (0.12, -0.12), "radius": 0.26, "repulse_shell": 0.34},
                )
            else:
                dyn_obs = exp2.OBSTACLES

            min_cl = min(min_cl, _min_clearance_obs(st[:2], dyn_obs))
            obs_tracks = tracker.observe(dyn_obs)

            st_obs = st.copy()
            if obs_noise_std > 0.0:
                st_obs += rng.normal(0.0, obs_noise_std, size=4)
            if impulse_prob > 0.0 and rng.random() < impulse_prob:
                st_obs[:2] += rng.normal(0.0, 0.35, size=2)

            if tick == 0:
                st_hat = observer.s_hat.copy()
            else:
                st_hat = observer.update(
                    st_obs, float(prev_pol[0]), float(prev_pol[1]),
                    obs_noise_active=(obs_noise_std > 0.0 or impulse_prob > 0.0),
                )

            # Build 128 2-segment candidate policies: 64 global + 32 hover/brake + 32 prev-neighborhood
            local_hover = np.column_stack([
                delta_hover + rng.normal(0.0, 0.18, 32),
                rng.normal(0.0, 0.35, 32),
                delta_hover + rng.normal(0.0, 0.18, 32),
                rng.normal(0.0, 0.35, 32),
            ])
            local_prev = np.column_stack([
                prev_pol[0] + rng.normal(0.0, 0.25, 32),
                prev_pol[1] + rng.normal(0.0, 0.45, 32),
                prev_pol[2] + rng.normal(0.0, 0.25, 32),
                prev_pol[3] + rng.normal(0.0, 0.45, 32),
            ])
            cands = np.vstack([grid_64, local_hover, local_prev])
            cands[:, 0] = np.clip(cands[:, 0], exp2.DELTA_BOUNDS[0], exp2.DELTA_BOUNDS[1])
            cands[:, 1] = np.clip(cands[:, 1], exp2.ACTION_U_BOUNDS[0], exp2.ACTION_U_BOUNDS[1])
            cands[:, 2] = np.clip(cands[:, 2], exp2.DELTA_BOUNDS[0], exp2.DELTA_BOUNDS[1])
            cands[:, 3] = np.clip(cands[:, 3], exp2.ACTION_U_BOUNDS[0], exp2.ACTION_U_BOUNDS[1])
            cands[0] = (delta_hover, 0.0, delta_hover, 0.0)

            # 2-Segment Chained GPU Continuous EML-JEPA Rollout (6 + 6 steps)
            z_cur = np.tile(exp2.encode_jepa_latent(st_hat[None, :], ctx_rate, laplace_s), (MPC_BATCH_V2, 1))
            t_g0 = time.perf_counter()
            z_seg1 = emlrs.continuous_jepa_rollout(
                z_cur, cands[:, 0:2], n_steps=SEG_STEPS, record_stride=1, backend="auto"
            )
            z_seg2 = emlrs.continuous_jepa_rollout(
                z_seg1[-1], cands[:, 2:4], n_steps=SEG_STEPS, record_stride=1, backend="auto"
            )
            gpu_ms_list.append((time.perf_counter() - t_g0) * 1000.0)

            # Extract GPU-imagined segment forces from calibrated JEPA semigroup readout
            f1 = _jepa_latent_force_features(z_seg1[0], z_seg1[1], z_seg1[-1], SEG_STEPS) @ w_force
            f2 = _jepa_latent_force_features(z_seg2[0], z_seg2[1], z_seg2[-1], SEG_STEPS) @ w_force
            fx1, fy1 = f1[:, 0], f1[:, 1]
            fx2, fy2 = f2[:, 0], f2[:, 1]

            # Roll out physical belief state using RLS-adapted (alpha_hat, beta_hat) & dynamic obstacle prediction
            px = np.full(MPC_BATCH_V2, st_hat[0], dtype=np.float64)
            py = np.full(MPC_BATCH_V2, st_hat[1], dtype=np.float64)
            pvx = np.full(MPC_BATCH_V2, st_hat[2], dtype=np.float64)
            pvy = np.full(MPC_BATCH_V2, st_hat[3], dtype=np.float64)
            cost = np.zeros(MPC_BATCH_V2, dtype=np.float64)
            a_hat, b_hat = observer.alpha_hat, observer.beta_hat
            margin_hard = 0.16 if (obs_noise_std > 0.0 or moving_obstacle) else 0.13
            margin_soft = 0.34 if (obs_noise_std > 0.0 or moving_obstacle) else 0.28

            for k in range(1, TOTAL_HORIZON + 1):
                fx_k, fy_k = (fx1, fy1) if k <= SEG_STEPS else (fx2, fy2)
                pvx = a_hat * pvx + exp2.DT_PHYS * (b_hat * fx_k)
                pvy = a_hat * pvy + exp2.DT_PHYS * (b_hat * fy_k)
                px = px + exp2.DT_PHYS * pvx
                py = py + exp2.DT_PHYS * pvy

                dist_goal = np.sqrt((px - exp2.GOAL_XY[0]) ** 2 + (py - exp2.GOAL_XY[1]) ** 2)
                cl = np.full(MPC_BATCH_V2, 1e9, dtype=np.float64)
                for oc, ov, orad in obs_tracks:
                    # Causal linear extrapolation of obstacle center over horizon
                    oc_k = oc + (k * exp2.DT_PHYS) * ov
                    d_o = np.sqrt((px - oc_k[0]) ** 2 + (py - oc_k[1]) ** 2) - orad
                    cl = np.minimum(cl, d_o)

                obs_cost = np.where(cl < margin_hard, 5000.0 + 18000.0 * (margin_hard - cl) ** 2, 0.0)
                obs_cost += np.where(cl < margin_soft, 220.0 * (margin_soft - cl) ** 2, 0.0)
                vel_cost = np.where(dist_goal < 0.20, 0.25, 0.008) * (pvx ** 2 + pvy ** 2)
                w_stage = (0.92 ** (k - 1)) * (2.5 if k == TOTAL_HORIZON else 1.0)
                cost += w_stage * (dist_goal ** 2) + obs_cost + vel_cost

            best_idx = int(np.argmin(cost))
            prev_pol = cands[best_idx]
            st = _step_env(
                st, float(prev_pol[0]), float(prev_pol[1]),
                damping=damping, mass_scale=mass_scale, obstacles=dyn_obs
            )
            min_cl = min(min_cl, _min_clearance_obs(st[:2], dyn_obs))

        err = float(np.linalg.norm(st[:2] - exp2.GOAL_XY))
        goal_errs.append(err)
        worst_cl = min(worst_cl, min_cl)
        final_alpha_errs.append(abs(observer.alpha_hat - damping))
        final_beta_errs.append(abs(observer.beta_hat - (1.0 / mass_scale)))
        if min_cl > 0.0:
            collision_free += 1
        if min_cl > 0.0 and err <= exp2.GOAL_TOLERANCE:
            successes += 1

    return {
        "trials": n_trials,
        "success_rate": round(successes / n_trials, 4),
        "collision_free_rate": round(collision_free / n_trials, 4),
        "mean_goal_error": round(float(np.mean(goal_errs)), 5),
        "worst_min_clearance": round(float(worst_cl), 5),
        "mean_rls_damping_err": round(float(np.mean(final_alpha_errs)), 5),
        "mean_rls_invmass_err": round(float(np.mean(final_beta_errs)), 5),
        "mean_gpu_2seg_rollout_ms": round(float(np.mean(gpu_ms_list)), 3),
    }


def main() -> None:
    t0 = time.perf_counter()
    gpu = emlrs.gpu_info()
    ctx_rate, laplace_s, cal_info = exp2.calibrate_laplace_encoder_pure_eml(n_samples=200, n_epochs=40)
    w_force = fit_jepa_force_readout(ctx_rate, laplace_s)

    # Warm up GPU
    _ = emlrs.continuous_jepa_rollout(
        np.zeros((MPC_BATCH_V2, exp2.LATENT_DIM), dtype=np.float64),
        np.zeros((MPC_BATCH_V2, 2), dtype=np.float64),
        n_steps=SEG_STEPS,
        record_stride=1,
        backend="auto",
    )

    suites = {
        "nominal_clean": run_scenario_v2(ctx_rate, laplace_s, w_force),
        "gaussian_plus_impulse_sensor_noise": run_scenario_v2(
            ctx_rate, laplace_s, w_force, obs_noise_std=0.08, impulse_prob=0.10
        ),
        "mass_2_2x_low_drag_mismatch": run_scenario_v2(
            ctx_rate, laplace_s, w_force, damping=0.95, mass_scale=2.2
        ),
        "dynamic_moving_obstacle": run_scenario_v2(ctx_rate, laplace_s, w_force, moving_obstacle=True),
        "symmetric_corridor_trap": run_scenario_v2(ctx_rate, laplace_s, w_force, corridor_trap=True),
    }

    r1_before = {
        "nominal_clean": 1.0,
        "gaussian_plus_impulse_sensor_noise": 0.6667,
        "mass_2_2x_low_drag_mismatch": 0.0,
        "dynamic_moving_obstacle": 0.0,
        "symmetric_corridor_trap": 0.0,
    }
    summary = {
        "experiment": "exp2_jepa_stochastic_mpc_v2",
        "fixes": "CA-NEON-1",
        "gpu_backend": gpu,
        "upgrades": [
            "Huber-gated Kalman state observer + 2-parameter RLS (damping, inv_mass) disturbance estimator",
            "2-segment piecewise-constant (6+6=12 steps) chained GPU continuous_jepa_rollout",
            "Causal finite-difference dynamic obstacle velocity tracker",
        ],
        "round1_before_success_rates": r1_before,
        "round2_v2_suites": suites,
        "all_suites_ge_90pct_success": all(v["success_rate"] >= 0.9 for v in suites.values()),
        "elapsed_seconds": round(time.perf_counter() - t0, 3),
    }
    OUT_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
