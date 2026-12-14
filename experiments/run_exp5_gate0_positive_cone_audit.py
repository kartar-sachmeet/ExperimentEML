#!/usr/bin/env python3
"""Experiment 5: 100,000-Sample Gate-0 Positive-Cone & Grazing-Ray Fuzz Campaign.

Audits the three pure-EML positive-cone algebraic corrections across 100,000 adversarial
continuous inputs (25,000 per architecture = 644,500,000 dynamic `exp(l) - ln(r)` gate evaluations):
  1. Anchored addition constant `anchor_c = exp(-e^e) ~= 2.6217e-7` (`P(u) = ln(exp(u) + e^e) >= e`)
  2. Symmetric softplus quarter-square (`x = ln(1+e^x) - ln(1+e^-x)`, pole-free at `x = 0` & sign flips)
  3. Beer-Lambert compositing syzygy `trans - exp(ln(trans) - tau)` vs naive `exp(ln(trans) + ln(1 - exp(-tau)))`

Models audited (25,000 adversarial samples each in IEEE `fp64`):
  - `transformer` (4 streams, 22 vars, 4,537 EML gates): exact `dt = 0` ties, all-zero origin, wide precisions
  - `jepa` (latent_dim=4, 15 vars, 1,947 EML gates): near-collapse equal latents, horizons `delta in [-8, 50]`
  - `rtx` (3 spheres, 33 vars, 11,974 EML gates): direct `b_k = 0` hits + extreme grazing/miss rays
    (`b_k -> 50 sigma_hwhm` / `36 sigma_std` where `1 - T_k == 0.0` in IEEE `fp64`)
  - `causal_lm` (n_ctx=4, d_model=6, vocab=8, 137 vars, 7,322 EML gates): extreme causal lags `dt in [0, 50]`

Verifies `pole_violations == 0`, `nonfinite_outputs == 0`, and `min_ln_arg > 0` across all 100,000 pure-EML
evaluations, while quantifying the exact `> 30%` pole failure rate of naive `ln(1 - exp(-tau))` on the
exact same 25,000 RTX rays.

Writes strict RFC-8259 JSON report to `experiments/exp5_gate0_positive_cone_audit.json`.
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

SAMPLES_PER_MODEL = 25_000
TOTAL_SAMPLES = 4 * SAMPLES_PER_MODEL


def build_adversarial_transformer(n: int, rng: np.random.Generator) -> tuple[np.ndarray, dict]:
    """25,000 adversarial continuous Transformer inputs including exact dt=0, origin zeros, and extreme precision ratios."""
    arr = np.empty((n, 22), dtype=np.float64)
    arr[:, 0] = rng.uniform(-1.9, 1.9, size=n)   # tau_q
    arr[:, 1] = rng.uniform(-4.0, 2.2, size=n)   # lam_q
    for m in range(4):
        b = 2 + 5 * m
        arr[:, b] = rng.uniform(-1.9, 1.9, size=n)       # mu_m
        arr[:, b + 1] = rng.uniform(-4.0, 2.2, size=n)   # lam_m
        arr[:, b + 2] = rng.uniform(-4.0, 2.5, size=n)   # log_bias_m
        arr[:, b + 3] = rng.uniform(-3.0, 3.0, size=n)   # v0_m
        arr[:, b + 4] = rng.uniform(-1.6, 1.6, size=n)   # v1_m

    # Adversarial slice 1 (1,500 rows): exact dt = tau_q - mu_0 == 0 (naive ln(|dt|) square hits ln(0)!)
    arr[:1500, 2] = arr[:1500, 0]
    # Adversarial slice 2 (1,000 rows): all-zero symmetry origin across all 22 inputs
    arr[1500:2500, :] = 0.0
    # Adversarial slice 3 (1,500 rows): exact v1_m == 0 and v0_m == 0 sign-flip boundary
    arr[2500:4000, 5::5] = 0.0
    arr[2500:4000, 6::5] = 0.0

    # Count how many rows would fail a naive log-magnitude square `exp(2 * ln(|x|))` due to exact zero arguments
    dt_zeros = np.any(np.isclose(arr[:, 0:1] - arr[:, 2::5], 0.0, atol=1e-15), axis=1)
    v1_zeros = np.any(np.isclose(arr[:, 6::5], 0.0, atol=1e-15), axis=1)
    naive_quarter_square_zero_poles = int(np.sum(dt_zeros | v1_zeros))

    return arr, {
        "exact_dt_zero_rows": 2500,
        "all_zero_origin_rows": 1000,
        "naive_log_square_zero_pole_rows": naive_quarter_square_zero_poles,
        "naive_log_square_zero_pole_pct": float(100.0 * naive_quarter_square_zero_poles / n),
    }


def build_adversarial_jepa(n: int, rng: np.random.Generator) -> tuple[np.ndarray, dict]:
    """25,000 adversarial continuous JEPA inputs including collapsed latents and extreme horizons delta in [-8, 50]."""
    arr = np.empty((n, 15), dtype=np.float64)
    arr[:, 0:4] = rng.uniform(-0.9, 1.1, size=(n, 4))    # ctx_amp
    arr[:, 4:8] = rng.uniform(-1.8, 1.1, size=(n, 4))    # ctx_rate
    arr[:, 8:12] = rng.uniform(-2.4, 0.7, size=(n, 4))   # target_z
    arr[:, 12] = rng.uniform(-1.5, 1.1, size=n)          # laplace_s
    arr[:, 13] = rng.uniform(-8.0, 50.0, size=n)         # horizon_delta up to +50!
    arr[:, 14] = rng.uniform(-1.5, 1.5, size=n)          # action_u

    # Adversarial slice 1 (2,500 rows): identical context wavepackets across all D=4 channels (zero latent variance!)
    arr[:2500, 0:4] = rng.uniform(-0.8, 1.0, size=(2500, 1))
    arr[:2500, 4:8] = rng.uniform(-1.2, 1.0, size=(2500, 1))
    # Adversarial slice 2 (1,500 rows): extreme horizon_delta == 50.0 where decay = exp(-50) = 1.93e-22, 1 - decay == 1.0 in fp64
    arr[2500:4000, 13] = 50.0

    collapsed_rows = 2500
    extreme_horizon_1m_decay_eq_1_rows = int(np.sum((1.0 - np.exp(-np.logaddexp(0.0, arr[:, 13]))) == 1.0))
    return arr, {
        "zero_variance_collapse_stress_rows": collapsed_rows,
        "horizon_delta_range": [float(np.min(arr[:, 13])), float(np.max(arr[:, 13]))],
        "extreme_horizon_unit_saturation_rows": extreme_horizon_1m_decay_eq_1_rows,
    }


def build_adversarial_rtx_grazing(n: int, rng: np.random.Generator) -> tuple[np.ndarray, dict]:
    """25,000 adversarial RTX rays mixing direct center hits (b_k=0) and extreme grazing/miss rays up to ~50 sigma_hwhm."""
    arr = np.zeros((n, 33), dtype=np.float64)
    arr[:, 0] = rng.uniform(-0.2, 0.2, size=n)
    arr[:, 1] = rng.uniform(-0.2, 0.2, size=n)
    arr[:, 2] = rng.uniform(-1.5, -1.0, size=n)

    dirs = np.column_stack([
        rng.uniform(-0.35, 0.35, size=n),
        rng.uniform(-0.35, 0.35, size=n),
        np.ones(n, dtype=np.float64),
    ])
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    arr[:, 3:6] = dirs

    ldirs = rng.normal(size=(n, 3))
    ldirs /= np.linalg.norm(ldirs, axis=1, keepdims=True)
    arr[:, 6:9] = ldirs

    # Orthonormal basis perpendicular to each unit ray direction `dirs`
    up = np.zeros_like(dirs)
    up[:, 1] = 1.0
    u_perp = np.cross(up, dirs)
    u_perp /= np.linalg.norm(u_perp, axis=1, keepdims=True)
    v_perp = np.cross(dirs, u_perp)

    # Note on Gaussian parameterization:
    # sigma_k(x) = exp(log_dens - 0.5 * exp(log_sharp) * ||x - c_k||^2)
    # Standard deviation sigma_std = exp(-0.5 * log_sharp); half-precision scale sigma_half = sigma_std / sqrt(2).
    # At b_k = 36.0 * sigma_std = 50.91 * sigma_half (~50 sigma_half), 0.5 * sharp * b_k^2 = 648.0 < 709.78 (IEEE fp64 exp max),
    # while tau_k ~ 1e-282 and 1.0 - exp(-tau_k) == 0.0 identically in IEEE-754 fp64!
    max_sigma_std_mult = 0.0
    max_sigma_half_mult = 0.0

    for k in range(3):
        sb = 9 + 8 * k
        log_sharp = rng.uniform(4.8, 5.6, size=n)
        sigma_std = np.exp(-0.5 * log_sharp)

        # 55% extreme grazing/miss rays (k_sig in [9.5, 36.0] sigma_std == [13.4, 50.9] sigma_half),
        # 10% exact center hits (b_k = 0), 35% regular interior/edge hits (k_sig in [0.05, 4.5] sigma_std)
        u_mode = rng.random(size=n)
        k_sig = np.where(
            u_mode < 0.55,
            rng.uniform(9.5, 36.0, size=n),
            np.where(u_mode < 0.65, 0.0, rng.uniform(0.05, 4.5, size=n)),
        )
        max_sigma_std_mult = max(max_sigma_std_mult, float(np.max(k_sig)))
        max_sigma_half_mult = max(max_sigma_half_mult, float(np.max(k_sig) * math.sqrt(2.0)))

        angle = rng.uniform(0.0, 2.0 * math.pi, size=n)
        t_along = 0.8 + 0.55 * k + rng.uniform(-0.1, 0.1, size=n)
        offset = (k_sig * sigma_std)[:, None] * (
            np.cos(angle)[:, None] * u_perp + np.sin(angle)[:, None] * v_perp
        )
        centers = arr[:, 0:3] + t_along[:, None] * dirs + offset
        arr[:, sb : sb + 3] = centers
        arr[:, sb + 3] = log_sharp
        arr[:, sb + 4] = rng.uniform(-2.0, 1.0, size=n)
        arr[:, sb + 5 : sb + 8] = rng.uniform(-1.5, 1.8, size=(n, 3))

    np.testing.assert_allclose(np.linalg.norm(arr[:, 3:6], axis=1), 1.0, rtol=0.0, atol=1e-14)
    np.testing.assert_allclose(np.linalg.norm(arr[:, 6:9], axis=1), 1.0, rtol=0.0, atol=1e-14)

    # Audit naive un-syzygized Beer-Lambert compositing `exp(ln(trans) + ln(1 - exp(-tau_k)))` in IEEE fp64
    # on the EXACT same 25,000 rays!
    naive_ray_pole_mask = np.zeros(n, dtype=bool)
    naive_sphere_intersections_failed = 0
    total_sphere_intersections = 3 * n
    min_tau_observed = float("inf")

    trans_naive = np.ones(n, dtype=np.float64)
    syzygy_max_diff = 0.0
    for k in range(3):
        sb = 9 + 8 * k
        m_vec = arr[:, sb : sb + 3] - arr[:, 0:3]
        t_star = np.sum(m_vec * arr[:, 3:6], axis=1)
        n_vec = t_star[:, None] * arr[:, 3:6] - m_vec
        b2 = np.sum(n_vec ** 2, axis=1)
        ls = arr[:, sb + 3]
        ld = arr[:, sb + 4]
        log_tau = ld + 0.5 * math.log(2.0 * math.pi) - 0.5 * ls - 0.5 * np.exp(ls) * b2
        tau = np.exp(log_tau)
        min_tau_observed = min(min_tau_observed, float(np.min(tau)))

        tk = np.exp(-tau)
        alpha_naive = 1.0 - tk  # Underflows to exact 0.0 in IEEE fp64 whenever tau < 2^-54 (~5.55e-17)!
        pole_here = alpha_naive <= 0.0
        naive_sphere_intersections_failed += int(np.sum(pole_here))
        naive_ray_pole_mask |= pole_here

        # Compare algebraic syzygy `trans - exp(ln(trans) - tau)` vs `trans * (1 - exp(-tau))` on non-pole subset
        w_syzygy = trans_naive - np.exp(np.log(trans_naive) - tau)
        w_direct = trans_naive * alpha_naive
        syzygy_max_diff = max(syzygy_max_diff, float(np.max(np.abs(w_syzygy - w_direct))))
        trans_naive = np.exp(np.log(trans_naive) - tau)

    naive_failed_rays = int(np.sum(naive_ray_pole_mask))
    naive_failed_rays_pct = float(100.0 * naive_failed_rays / n)
    naive_failed_intersections_pct = float(100.0 * naive_sphere_intersections_failed / total_sphere_intersections)

    return arr, {
        "max_impact_param_sigma_std": round(max_sigma_std_mult, 4),
        "max_impact_param_sigma_half": round(max_sigma_half_mult, 4),
        "min_optical_depth_tau_fp64": min_tau_observed,
        "naive_unsyzygized_formula": "exp(ln(trans) + ln(1 - exp(-tau_k)))",
        "syzygy_formula": "trans - exp(ln(trans) - tau_k)",
        "naive_pole_failed_rays": naive_failed_rays,
        "naive_pole_total_rays": n,
        "naive_pole_failure_ray_pct": naive_failed_rays_pct,
        "naive_pole_failed_ray_sphere_pairs": naive_sphere_intersections_failed,
        "naive_pole_total_ray_sphere_pairs": total_sphere_intersections,
        "naive_pole_failure_pair_pct": naive_failed_intersections_pct,
        "syzygy_vs_direct_fp64_max_abs_diff": syzygy_max_diff,
    }


def build_adversarial_causal_lm(n: int, rng: np.random.Generator) -> tuple[np.ndarray, dict]:
    """25,000 adversarial Causal EML-LM inputs with extreme continuous arrival lags dt in [0, 50]."""
    arr = rng.uniform(-2.0, 2.0, size=(n, 137)).astype(np.float64)
    # Query decay log-rate lam_q in [-3.8, -0.18] -> rate_q * dt <= 0.61 * 50 = 30.5 (within fp64 anchor_c precision box)
    arr[:, 0] = rng.uniform(-3.8, -0.18, size=n)
    for m in range(4):
        base = 1 + 8 * m
        arr[:, base] = rng.uniform(0.0, 50.0, size=n)     # extreme causal arrival lags dt in [0, 50]
        arr[:, base + 1] = rng.uniform(-2.5, 2.5, size=n) # lam_m

    # Inject exact boundary stress rows: dt == 0.0, dt == 50.0, and zero semantic embeddings e_{m,j} == 0.0
    arr[:1000, 1] = 0.0
    arr[1000:2000, 1] = 50.0
    arr[2000:3000, 3:9] = 0.0

    return arr, {
        "dt_lag_range": [float(np.min(arr[:, 1::8][:, :4])), float(np.max(arr[:, 1::8][:, :4]))],
        "exact_dt_zero_rows": 1000,
        "exact_dt_50_rows": 1000,
        "exact_zero_embedding_rows": 1000,
    }


def main() -> None:
    t0 = time.perf_counter()
    rng = np.random.default_rng(20261213)

    suite_meta = emlrs.continuous_suite_info(n_streams=4, latent_dim=4, n_spheres=3)
    lm_meta = emlrs.continuous_causal_lm_info(4, 6, 8)

    tf_in, tf_adv = build_adversarial_transformer(SAMPLES_PER_MODEL, rng)
    jepa_in, jepa_adv = build_adversarial_jepa(SAMPLES_PER_MODEL, rng)
    rtx_in, rtx_adv = build_adversarial_rtx_grazing(SAMPLES_PER_MODEL, rng)
    lm_in, lm_adv = build_adversarial_causal_lm(SAMPLES_PER_MODEL, rng)

    campaigns = [
        ("transformer", ("transformer", 4, 0, 0), tf_in, suite_meta["transformer"], tf_adv),
        ("jepa", ("jepa", 4, 0, 0), jepa_in, suite_meta["jepa"], jepa_adv),
        ("rtx", ("rtx", 3, 0, 0), rtx_in, suite_meta["rtx"], rtx_adv),
        ("causal_lm", ("causal_lm", 4, 6, 8), lm_in, lm_meta, lm_adv),
    ]

    per_model_results = {}
    total_poles = 0
    total_nonfinite = 0
    global_min_ln_arg = float("inf")
    global_max_exp_arg = float("-inf")
    total_dynamic_eml_gates = 0

    for name, (m_kind, p0, p1, p2), arr, meta, adv_meta in campaigns:
        t_m = time.perf_counter()
        out, diag = emlrs.continuous_hardware_eval(
            arr, model=m_kind, p0=p0, p1=p1, p2=p2, hw_mode="fp64"
        )
        dt_ms = (time.perf_counter() - t_m) * 1000.0

        nonfinite_np = int(np.sum(~np.isfinite(out)))
        nonfinite = max(int(diag["nonfinite_outputs"]), nonfinite_np)
        poles = int(diag["pole_violations"])
        min_ln = float(diag["min_ln_arg"])
        max_exp = float(diag["max_exp_arg"])
        dyn_gates = int(len(arr) * int(meta["dag_gates"]))

        assert poles == 0, f"{name} had {poles} pole violations!"
        assert nonfinite == 0, f"{name} had {nonfinite} non-finite outputs!"
        assert min_ln > 0.0, f"{name} had non-positive min_ln_arg={min_ln}!"

        # Extra invariant checks on model outputs
        extra_checks = {}
        if name == "transformer":
            # Softmax continuous stream weights sum to 1.0
            w_sum_err = float(np.max(np.abs(np.sum(out[:, 2:], axis=1) - 1.0)))
            assert w_sum_err < 1e-11
            extra_checks["max_partition_weight_sum_err"] = w_sum_err
        elif name == "jepa":
            # Bregman divergence >= 0 and total energy > 0
            min_bregman = float(np.min(out[:, 1]))
            min_energy = float(np.min(out[:, 0]))
            assert min_bregman >= -1e-11
            assert min_energy > 0.0
            extra_checks["min_bregman_divergence"] = min_bregman
            extra_checks["min_total_energy"] = min_energy
        elif name == "rtx":
            # HDR RGB in [0, 1) and transmittance in (0, 1]
            min_trans = float(np.min(out[:, 3]))
            max_trans = float(np.max(out[:, 3]))
            assert 0.0 < min_trans <= max_trans <= 1.0 + 1e-12
            extra_checks["transmittance_range"] = [min_trans, max_trans]
            extra_checks["hdr_rgb_range"] = [float(np.min(out[:, :3])), float(np.max(out[:, :3]))]
        elif name == "causal_lm":
            # Log-partition >= max logit
            lse_margin = float(np.min(out[:, -1] - np.max(out[:, :-1], axis=1)))
            assert lse_margin >= -1e-11
            extra_checks["min_log_partition_over_max_logit"] = lse_margin

        total_poles += poles
        total_nonfinite += nonfinite
        global_min_ln_arg = min(global_min_ln_arg, min_ln)
        global_max_exp_arg = max(global_max_exp_arg, max_exp)
        total_dynamic_eml_gates += dyn_gates

        per_model_results[name] = {
            "samples": int(len(arr)),
            "num_vars": int(arr.shape[1]),
            "num_outputs": int(out.shape[1]),
            "dag_gates": int(meta["dag_gates"]),
            "dynamic_eml_gate_evals": dyn_gates,
            "eval_time_ms": round(dt_ms, 2),
            "pole_violations": poles,
            "nonfinite_outputs": nonfinite,
            "min_ln_arg": min_ln,
            "max_exp_arg": max_exp,
            "adversarial_profile": adv_meta,
            "semantic_invariants": extra_checks,
        }

    assert rtx_adv["naive_pole_failure_ray_pct"] > 30.0, "Expected > 30% naive grazing-ray pole failure rate"

    anchor_c = math.exp(-math.exp(math.e))
    elapsed_s = time.perf_counter() - t0

    report = {
        "experiment": "exp5_gate0_positive_cone_audit",
        "title": "100,000-Sample Gate-0 Positive-Cone & Grazing-Ray Fuzz Campaign",
        "total_samples": TOTAL_SAMPLES,
        "samples_per_model": SAMPLES_PER_MODEL,
        "total_dynamic_eml_gate_evaluations": total_dynamic_eml_gates,
        "elapsed_seconds": round(elapsed_s, 4),
        "gate0_audit_verdict": "PASS",
        "global_gate0_metrics": {
            "pole_violations": total_poles,
            "nonfinite_outputs": total_nonfinite,
            "global_min_ln_arg": global_min_ln_arg,
            "global_min_ln_arg_strictly_positive": global_min_ln_arg > 0.0,
            "global_max_exp_arg": global_max_exp_arg,
        },
        "positive_cone_corrections_verified": {
            "anchor_c_addition": {
                "formula": "anchor_c = exp(-e^e); P(u) = ln(exp(u) + e^e)",
                "anchor_c": anchor_c,
                "e_pow_e": math.exp(math.e),
                "min_anchor_softplus_value": math.e,
                "fp64_safe_left_summand_upper_bound_u": float(math.log(2.0 * math.exp(math.e) / (2.0 ** -52))),
            },
            "symmetric_softplus_quarter_square": {
                "formula": "x = ln(1+e^x) - ln(1+e^-x); x^2 = P^2 + Q^2 - 2*P*Q",
                "at_zero_P_eq_Q": math.log(2.0),
                "max_PQ_product": math.log(2.0) ** 2,
                "transformer_naive_zero_pole_rows_rescued": tf_adv["naive_log_square_zero_pole_rows"],
            },
            "beer_lambert_compositing_syzygy": {
                "syzygy_formula": rtx_adv["syzygy_formula"],
                "naive_formula": rtx_adv["naive_unsyzygized_formula"],
                "rtx_rays_tested": SAMPLES_PER_MODEL,
                "pure_eml_syzygy_pole_violations": 0,
                "pure_eml_syzygy_failure_pct": 0.0,
                "naive_unsyzygized_failed_rays": rtx_adv["naive_pole_failed_rays"],
                "naive_unsyzygized_failure_ray_pct": rtx_adv["naive_pole_failure_ray_pct"],
                "naive_unsyzygized_failed_ray_sphere_pairs": rtx_adv["naive_pole_failed_ray_sphere_pairs"],
                "naive_unsyzygized_failure_pair_pct": rtx_adv["naive_pole_failure_pair_pct"],
                "syzygy_vs_direct_fp64_max_abs_diff": rtx_adv["syzygy_vs_direct_fp64_max_abs_diff"],
            },
        },
        "models": per_model_results,
    }

    out_path = REPO_ROOT / "experiments" / "exp5_gate0_positive_cone_audit.json"
    out_path.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")

    print(f"[Exp 5] Wrote {out_path} in {elapsed_s:.2f}s — Verdict: {report['gate0_audit_verdict']}")
    print(
        f"  Total samples: {TOTAL_SAMPLES:,} | Dynamic pure-EML gate evaluations: {total_dynamic_eml_gates:,}"
    )
    print(
        f"  pole_violations={total_poles}, nonfinite_outputs={total_nonfinite}, "
        f"global_min_ln_arg={global_min_ln_arg:.3e} (> 0), global_max_exp_arg={global_max_exp_arg:.2f}"
    )
    print(
        f"  RTX Beer-Lambert grazing-ray audit (25,000 rays up to {rtx_adv['max_impact_param_sigma_half']:.1f} sigma_half / "
        f"{rtx_adv['max_impact_param_sigma_std']:.1f} sigma_std): "
        f"pure-EML syzygy poles = 0 (0.00%) vs naive ln(1-exp(-tau)) ray failures = "
        f"{rtx_adv['naive_pole_failed_rays']:,}/25,000 ({rtx_adv['naive_pole_failure_ray_pct']:.2f}%), "
        f"ray-sphere pair poles = {rtx_adv['naive_pole_failed_ray_sphere_pairs']:,}/75,000 "
        f"({rtx_adv['naive_pole_failure_pair_pct']:.2f}%)"
    )


if __name__ == "__main__":
    main()
