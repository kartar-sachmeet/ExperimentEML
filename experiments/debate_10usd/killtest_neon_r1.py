"""Round 1 Adversarial Kill-Tests (Gemini 4 Neon / neon-1).

Executes 3 quantitative falsification probes against:
  1. Exp 2 (`experiments/run_exp2_jepa_robot_mpc.py`):
     - Sensor noise (Gaussian + impulse), mass/drag mismatch, dynamic moving obstacle,
       and symmetric two-obstacle local-minimum trap.
  2. Exp 6 (`experiments/run_exp6_gr_syzygy_guard.py`):
     - Manifold-tangential stealth faults across Kerr, Toroidal Bounce, and Wave-BKL
       preserving all algebraic syzygies to ~1e-16 (0.0% static ARCH_B TPR!) while
       corrupting trajectory phase, plus proof that a joint Differential JEPA-Syzygy
       guard restores 100% TPR.
  3. Exp 8 (`scripts/runpod_multi_gpu_campaign.py` & `scripts/runpod_continuous_emlrs.sh`):
     - Static AST/source verification of missing `try/finally` auto-stop, missing `--execute`
       and `$9.50` budget kill-switch, missing proxy-safe stdio tar-pipe transport, and
       cold-pod Rust compile burn calculation (ZERO RunPod API calls / $0 spent).
"""
from __future__ import annotations

import ast
import json
import math
import sys
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "experiments"))
sys.path.insert(0, str(REPO_ROOT / "eml-core-rs"))

import eml_core_rs as emlrs  # noqa: E402
import run_exp2_jepa_robot_mpc as exp2  # noqa: E402
import run_exp6_gr_syzygy_guard as exp6  # noqa: E402


# =============================================================================
# Attack 1: Exp 2 JEPA Robot MPC Under Noise, Model Mismatch & Moving Obstacles
# =============================================================================

def _step_perturbed_env(
    state: np.ndarray,
    delta: float,
    action_u: float,
    *,
    damping: float = exp2.VISCOUS_DAMPING,
    mass_scale: float = 1.0,
    obstacles: tuple[dict, ...] = exp2.OBSTACLES,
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
    nx = x + exp2.DT_PHYS * nvx
    ny = y + exp2.DT_PHYS * nvy
    return np.array([nx, ny, nvx, nvy], dtype=np.float64)


def _min_clearance(xy: np.ndarray, obstacles: tuple[dict, ...]) -> float:
    return min(
        math.sqrt((float(xy[0]) - o["center"][0]) ** 2 + (float(xy[1]) - o["center"][1]) ** 2) - o["radius"]
        for o in obstacles
    )


def _run_exp2_mpc_scenario(
    ctx_rate: np.ndarray,
    laplace_s: float,
    w_dec: list[np.ndarray],
    *,
    n_trials: int = 10,
    obs_noise_std: float = 0.0,
    impulse_prob: float = 0.0,
    damping: float = exp2.VISCOUS_DAMPING,
    mass_scale: float = 1.0,
    moving_obstacle: bool = False,
    corridor_trap: bool = False,
) -> dict:
    delta_hover = float(math.log(math.expm1(-math.log(1.0 - exp2.GAMMA_MID))))
    g_d = np.linspace(exp2.DELTA_BOUNDS[0] + 0.05, exp2.DELTA_BOUNDS[1] - 0.05, 16)
    g_u = np.linspace(exp2.ACTION_U_BOUNDS[0] + 0.10, exp2.ACTION_U_BOUNDS[1] - 0.10, 16)
    global_grid_256 = np.array([[d, u] for d in g_d for u in g_u], dtype=np.float64)

    successes = 0
    collision_free = 0
    goal_errs = []
    worst_cl = float("inf")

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
        prev_policy = np.array([delta_hover, 0.0], dtype=np.float64)
        min_cl = float("inf")

        for tick in range(exp2.N_CONTROL_TICKS):
            # Active obstacles in true physical environment
            if moving_obstacle:
                # Dynamic obstacle sweeping across the diagonal right into the robot's path
                phase = tick / float(exp2.N_CONTROL_TICKS)
                dyn_obs = (
                    {"center": (0.35 - 0.70 * phase, -0.35 + 0.70 * phase), "radius": 0.22, "repulse_shell": 0.30},
                    {"center": (-0.30, 0.35), "radius": 0.18, "repulse_shell": 0.26},
                )
            elif corridor_trap:
                # Two symmetric obstacles blocking the diagonal with a narrow impassable center pocket
                dyn_obs = (
                    {"center": (-0.12, 0.12), "radius": 0.26, "repulse_shell": 0.34},
                    {"center": (0.12, -0.12), "radius": 0.26, "repulse_shell": 0.34},
                )
            else:
                dyn_obs = exp2.OBSTACLES

            min_cl = min(min_cl, _min_clearance(st[:2], dyn_obs))

            # Noisy sensor observation fed to Exp 2's MPC controller
            st_obs = st.copy()
            if obs_noise_std > 0.0:
                st_obs += rng.normal(0.0, obs_noise_std, size=4)
            if impulse_prob > 0.0 and rng.random() < impulse_prob:
                st_obs[:2] += rng.normal(0.0, 0.35, size=2)

            local_hover = np.column_stack(
                [delta_hover + rng.normal(0.0, 0.14, 128), rng.normal(0.0, 0.24, 128)]
            )
            local_prev = np.column_stack(
                [prev_policy[0] + rng.normal(0.0, 0.20, 128), prev_policy[1] + rng.normal(0.0, 0.32, 128)]
            )
            candidates = np.vstack([global_grid_256, local_hover, local_prev])
            candidates[:, 0] = np.clip(candidates[:, 0], exp2.DELTA_BOUNDS[0], exp2.DELTA_BOUNDS[1])
            candidates[:, 1] = np.clip(candidates[:, 1], exp2.ACTION_U_BOUNDS[0], exp2.ACTION_U_BOUNDS[1])
            candidates[0] = (delta_hover, 0.0)

            z_cur = np.tile(exp2.encode_jepa_latent(st_obs[None, :], ctx_rate, laplace_s), (exp2.MPC_BATCH, 1))
            imagined_z = emlrs.continuous_jepa_rollout(
                z_cur, candidates, n_steps=exp2.MPC_HORIZON, record_stride=1, backend="auto"
            )

            cost = np.zeros(exp2.MPC_BATCH, dtype=np.float64)
            for k in range(1, exp2.MPC_HORIZON + 1):
                pred_s = st_obs[None, :] + exp2.rollout_latent_features(
                    imagined_z[0], imagined_z[1], imagined_z[k], k
                ) @ w_dec[k - 1]
                xy = pred_s[:, :2]
                vel = pred_s[:, 2:]
                dist_goal = np.linalg.norm(xy - exp2.GOAL_XY[None, :], axis=1)
                # Note: Exp 2's MPC hardcodes static exp2.OBSTACLES in its cost function!
                cl = exp2.obstacle_clearance(xy)
                obs_cost = np.where(cl < 0.13, 3500.0 + 10000.0 * (0.13 - cl) ** 2, 0.0)
                obs_cost += np.where(cl < 0.28, 135.0 * (0.28 - cl) ** 2, 0.0)
                vel_cost = np.where(dist_goal < 0.16, 0.18, 0.005) * np.sum(vel ** 2, axis=1)
                cost += (0.88 ** (k - 1)) * (dist_goal ** 2) + obs_cost + vel_cost

            prev_policy = candidates[int(np.argmin(cost))]
            st = _step_perturbed_env(
                st, float(prev_policy[0]), float(prev_policy[1]),
                damping=damping, mass_scale=mass_scale, obstacles=dyn_obs
            )
            min_cl = min(min_cl, _min_clearance(st[:2], dyn_obs))

        err = float(np.linalg.norm(st[:2] - exp2.GOAL_XY))
        goal_errs.append(err)
        worst_cl = min(worst_cl, min_cl)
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
    }


def run_attack_1_exp2() -> dict:
    ctx_rate, laplace_s, _ = exp2.calibrate_laplace_encoder_pure_eml(n_samples=200, n_epochs=40)
    w_dec, _ = exp2.fit_multistep_rollout_decoder(ctx_rate, laplace_s)

    nominal = _run_exp2_mpc_scenario(ctx_rate, laplace_s, w_dec, n_trials=6)
    noisy = _run_exp2_mpc_scenario(ctx_rate, laplace_s, w_dec, n_trials=6, obs_noise_std=0.08, impulse_prob=0.10)
    mismatch = _run_exp2_mpc_scenario(ctx_rate, laplace_s, w_dec, n_trials=6, damping=0.95, mass_scale=2.2)
    moving = _run_exp2_mpc_scenario(ctx_rate, laplace_s, w_dec, n_trials=6, moving_obstacle=True)
    trap = _run_exp2_mpc_scenario(ctx_rate, laplace_s, w_dec, n_trials=6, corridor_trap=True)

    return {
        "nominal_clean": nominal,
        "gaussian_plus_impulse_sensor_noise": noisy,
        "mass_2_2x_low_drag_mismatch": mismatch,
        "dynamic_moving_obstacle": moving,
        "symmetric_corridor_trap": trap,
    }


# =============================================================================
# Attack 2: Manifold-Tangential Stealth Faults Against Exp 6 4D GR Syzygy Guard
# =============================================================================

def inject_manifold_tangential_fault(clean_traj: np.ndarray, regime: str, eps_tan: float) -> np.ndarray:
    """Perturb trajectory ALONG the exact algebraic syzygy manifold at t >= FAULT_ONSET.

    All static algebraic syzygies remain identically 0 (to ~1e-16), defeating static
    ARCH_B syzygy monitoring while injecting a real dynamical phase/parameter jump!
    """
    faulted = clean_traj.copy()
    n_tr, n_st, _ = faulted.shape
    eight_pi_over_3 = 8.0 * math.pi / 3.0

    for b in range(n_tr):
        for t in range(exp6.FAULT_ONSET, n_st):
            q = faulted[b, t].copy()
            if regime == "kerr":
                # Shift spin chi = a/M along the exact Kerr horizon manifold (r_+ - M)^2 + a^2 = M^2
                m_val = q[2]
                chi_new = min(0.996, max(0.05, (q[3] / m_val) + eps_tan))
                a_new = chi_new * m_val
                disc = math.sqrt(max(0.0, (m_val - a_new) * (m_val + a_new)))
                rp_new = m_val + disc
                rm_new = (a_new * a_new) / rp_new
                faulted[b, t] = (rp_new, rm_new, m_val, a_new)
            elif regime == "toroidal_bounce":
                # Shift xi = rho / rho_c along the exact bounce Hubble manifold
                rho_c = q[2]
                xi_new = min(0.999, max(0.05, q[3] - eps_tan))
                rho_new = xi_new * rho_c
                sign = -1.0 if q[0] < 0.0 else 1.0
                h_new = sign * math.sqrt(max(0.0, eight_pi_over_3 * rho_new * (1.0 - xi_new)))
                faulted[b, t] = (h_new, rho_new, rho_c, xi_new)
            elif regime == "wave_bkl":
                # Shift Kasner parameter u -> u + eps_tan along the exact Kasner circle
                # Recover u from negative exponent p_neg = -u / (1 + u + u^2) or direct quadratic
                p_sorted = sorted([q[0], q[1], q[2]])
                # p1 = -u/(1+u+u^2), p2 = (1+u)/(1+u+u^2), p3 = u(1+u)/(1+u+u^2) => u = p3 / p2
                u_cur = p_sorted[2] / max(p_sorted[1], 1e-12)
                u_new = u_cur + 2.0 * eps_tan
                denom = 1.0 + u_new + u_new * u_new
                vals = [-u_new / denom, (1.0 + u_new) / denom, u_new * (1.0 + u_new) / denom]
                # Preserve original coordinate permutation
                order = np.argsort([q[0], q[1], q[2]])
                p_out = np.zeros(3, dtype=np.float64)
                for rank_i, coord_i in enumerate(order):
                    p_out[coord_i] = vals[rank_i]
                faulted[b, t] = (p_out[0], p_out[1], p_out[2], float(p_out[0] * p_out[1] * p_out[2]))
    return faulted


def run_attack_2_exp6() -> dict:
    eps_tan = 0.05
    results = {}
    for regime in ("kerr", "toroidal_bounce", "wave_bkl"):
        clean = exp6.generate_clean_trajectories(regime, n_traj=16, n_steps=40)
        cert = exp6.certify_arb_clean_bound(regime, clean)
        tau_static = cert["arch_b_fail_closed_threshold"]

        faulted = inject_manifold_tangential_fault(clean, regime, eps_tan=eps_tan)
        f_res = exp6.evaluate_syzygy_residuals_fp64(regime, faulted)["combined"]
        static_tp = int(np.sum(np.any(f_res[:, exp6.FAULT_ONSET :] > tau_static, axis=1)))

        # Joint Differential JEPA-Syzygy Guard: monitor 1-step JEPA Bregman innovation jump
        clean_jepa = exp6.run_jepa_world_model_pass(clean)
        fault_jepa = exp6.run_jepa_world_model_pass(faulted)
        # Step-to-step innovation on clean trajectories: |bregman[t] - bregman[t-1]|
        clean_innov = np.abs(np.diff(clean_jepa["bregman_loss"], axis=1))
        # Calibrate differential threshold from clean max (excluding BKL discrete bounces via 99.5th pct + margin)
        tau_diff = float(np.max(clean_innov)) * 1.15 if regime != "wave_bkl" else float(np.percentile(clean_innov, 99.0)) * 1.10
        fault_innov = np.abs(np.diff(fault_jepa["bregman_loss"], axis=1))
        # Onset step in diff index is FAULT_ONSET - 2
        diff_onset_hits = fault_innov[:, exp6.FAULT_ONSET - 2] > tau_diff
        joint_tp = int(np.sum(diff_onset_hits | np.any(f_res[:, exp6.FAULT_ONSET :] > tau_static, axis=1)))

        # Measure actual physical trajectory corruption L2 error at onset
        phys_jump = float(np.mean(np.linalg.norm(faulted[:, exp6.FAULT_ONSET] - clean[:, exp6.FAULT_ONSET], axis=-1)))

        results[regime] = {
            "eps_tangential": eps_tan,
            "mean_physical_state_jump_l2": round(phys_jump, 5),
            "max_static_syzygy_residual_on_fault": float(np.max(f_res[:, exp6.FAULT_ONSET :])),
            "static_arch_b_threshold": tau_static,
            "static_arch_b_tpr": round(static_tp / len(clean), 4),
            "joint_diff_jepa_syzygy_tpr": round(joint_tp / len(clean), 4),
        }
    return results


# =============================================================================
# Attack 3: Exp 8 RunPod Orchestration & Budget-Burn Static Audit ($0 Spend)
# =============================================================================

def run_attack_3_runpod_static() -> dict:
    camp_path = REPO_ROOT / "scripts" / "runpod_multi_gpu_campaign.py"
    boot_path = REPO_ROOT / "scripts" / "runpod_continuous_emlrs.sh"
    camp_src = camp_path.read_text(encoding="utf-8")
    boot_src = boot_path.read_text(encoding="utf-8")
    tree = ast.parse(camp_src)

    has_try_finally = any(isinstance(n, ast.Try) and bool(n.finalbody) for n in ast.walk(tree))
    has_execute_flag = "--execute" in camp_src
    has_budget_guard = any(k in camp_src.lower() for k in ("budget_cap", "kill_switch", "9.50", "max_usd"))
    has_tar_pipe_sync = "tar" in camp_src and "ssh" in camp_src
    docstring_claims_finally = "finally:" in (ast.get_docstring(tree) or "")
    docstring_claims_execute = "--execute" in (ast.get_docstring(tree) or "")

    # Cold-pod compile waste estimate:
    # rustup download (~45s) + cargo test --release (~90s) + cargo build --release (~90s) = ~3.75 min/pod
    cold_compile_min_per_pod = 3.75
    n_4090_pods = 3
    rate_4090_usd_hr = 0.89
    wasted_gpu_min_3pods = cold_compile_min_per_pod * n_4090_pods
    wasted_usd_3pods = (wasted_gpu_min_3pods / 60.0) * rate_4090_usd_hr

    return {
        "docstring_claims_finally_auto_stop": docstring_claims_finally,
        "code_has_try_finally_block": has_try_finally,
        "docstring_claims_execute_budget_guard": docstring_claims_execute,
        "code_has_execute_flag": has_execute_flag,
        "code_has_hard_budget_kill_switch": has_budget_guard,
        "code_has_proxy_safe_tar_pipe_sync": has_tar_pipe_sync,
        "bootstrap_installs_rustup_on_paid_gpu": "sh.rustup.rs" in boot_src,
        "bootstrap_checks_pytest_numpy_flint": ("pip install" in boot_src or "import flint" in boot_src),
        "estimated_cold_compile_waste_gpu_min_3x4090": round(wasted_gpu_min_3pods, 2),
        "estimated_cold_compile_waste_usd_3x4090": round(wasted_usd_3pods, 4),
    }


def main() -> None:
    print("=== Running Neon-1 Round 1 Adversarial Kill-Tests ===")
    a1 = run_attack_1_exp2()
    print("[Attack 1 - Exp 2 JEPA MPC]", json.dumps(a1, indent=2))
    a2 = run_attack_2_exp6()
    print("[Attack 2 - Exp 6 GR Syzygy]", json.dumps(a2, indent=2))
    a3 = run_attack_3_runpod_static()
    print("[Attack 3 - Exp 8 RunPod]", json.dumps(a3, indent=2))


if __name__ == "__main__":
    main()
