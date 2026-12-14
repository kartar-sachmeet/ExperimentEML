#!/usr/bin/env python3
"""Experiment 4: Hardware LNS vs Linear Fixed-Point vs GPU fp32-SFU vs Analog Translinear BJT Stress Test.

Evaluates all four multiplication-free pure-EML continuous architectures in `eml-core-rs`:
  1. Continuous Transformer: ("transformer", 4, 0, 0)  [22 vars, 6 outputs]
  2. Continuous Laplace JEPA: ("jepa", 4, 0, 0)        [15 vars, 6 outputs]
  3. Continuous Analytic RTX: ("rtx", 3, 0, 0)         [33 vars, 4 outputs — unit ray & light dirs]
  4. Causal Wavepacket EML-LM: ("causal_lm", 4, 6, 8)  [137 vars, 9 outputs]

Compares:
  - Exact IEEE `fp64` baseline
  - GPU Special Function Unit `fp32_sfu` (`ex2.approx.f32` / `lg2.approx.f32`)
  - `EML-CGRA-Guard` Logarithmic Number System `lns_q8` (`frac_bits` in [8, 12, 16, 20, 24, 28])
  - Naive Linear Fixed-Point DSP `fxp_q16` (`frac_bits` in [12, 16, 20, 24])
  - Analog Translinear BJT silicon `analog_bjt` (`sigma` in [1e-4, 5e-4, 1e-3, 2.5e-3, 5e-3, 1e-2], seeds 1..=5)

Writes strict RFC-8259 JSON summary to `experiments/exp4_hardware_lns_stress_summary.json`.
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

BATCH = 512
LNS_BITS = [8, 12, 16, 20, 24, 28]
FXP_BITS = [12, 16, 20, 24]
BJT_SIGMAS = [1e-4, 5e-4, 1e-3, 2.5e-3, 5e-3, 1e-2]
BJT_SEEDS = [1, 2, 3, 4, 5]

MODEL_SPECS = [
    ("transformer", 4, 0, 0),
    ("jepa", 4, 0, 0),
    ("rtx", 3, 0, 0),
    ("causal_lm", 4, 6, 8),
]


def build_realistic_inputs(batch: int, seed: int = 20261213) -> dict[str, np.ndarray]:
    """Generate realistic multi-scale continuous operating batches (batch=512) for all 4 pure-EML models."""
    rng = np.random.default_rng(seed)

    # 1. Continuous Transformer ("transformer", 4, 0, 0) -> 22 vars:
    # [tau_q, lam_q, (mu_m, lam_m, log_bias_m, v0_m, v1_m) * 4]
    tf = np.empty((batch, 22), dtype=np.float64)
    tf[:, 0] = rng.uniform(-1.8, 1.8, size=batch)
    tf[:, 1] = rng.uniform(0.2, 2.1, size=batch)
    for m in range(4):
        b = 2 + 5 * m
        tf[:, b] = rng.uniform(-1.8, 1.8, size=batch)
        tf[:, b + 1] = rng.uniform(0.2, 2.1, size=batch)
        tf[:, b + 2] = rng.uniform(-2.5, 1.5, size=batch)
        tf[:, b + 3] = rng.uniform(-2.0, 2.0, size=batch)
        tf[:, b + 4] = rng.uniform(-1.0, 1.0, size=batch)

    # 2. Continuous Laplace JEPA ("jepa", 4, 0, 0) -> 15 vars:
    # [ctx_amp_0..3, ctx_rate_0..3, target_z_0..3, laplace_s, horizon_delta, action_u]
    jepa = rng.uniform(-2.1, 2.1, size=(batch, 15)).astype(np.float64)
    jepa[:, 0:4] = rng.uniform(-1.6, 1.8, size=(batch, 4))
    jepa[:, 4:8] = rng.uniform(-1.8, 1.8, size=(batch, 4))
    jepa[:, 8:12] = rng.uniform(-2.0, 1.9, size=(batch, 4))
    jepa[:, 12] = rng.uniform(-1.0, 2.0, size=batch)   # laplace_s
    jepa[:, 13] = rng.uniform(0.1, 8.5, size=batch)    # horizon_delta
    jepa[:, 14] = rng.uniform(-1.8, 1.8, size=batch)   # action_u

    # 3. Continuous Analytic RTX ("rtx", 3, 0, 0) -> 33 vars:
    # [ox, oy, oz, dx, dy, dz, lx, ly, lz, (cx, cy, cz, log_sharp, log_dens, r, g, b) * 3]
    rtx = np.zeros((batch, 33), dtype=np.float64)
    rtx[:, 0] = rng.uniform(-0.2, 0.2, size=batch)
    rtx[:, 1] = rng.uniform(-0.2, 0.2, size=batch)
    rtx[:, 2] = rng.uniform(-2.9, -2.5, size=batch)
    ray_dirs = np.column_stack([
        rng.uniform(-0.48, 0.48, size=batch),
        rng.uniform(-0.48, 0.48, size=batch),
        np.ones(batch, dtype=np.float64),
    ])
    ray_dirs /= np.linalg.norm(ray_dirs, axis=1, keepdims=True)
    rtx[:, 3:6] = ray_dirs

    light_dirs = np.column_stack([
        0.55 + rng.uniform(-0.12, 0.12, size=batch),
        0.70 + rng.uniform(-0.12, 0.12, size=batch),
        -0.65 + rng.uniform(-0.12, 0.12, size=batch),
    ])
    light_dirs /= np.linalg.norm(light_dirs, axis=1, keepdims=True)
    rtx[:, 6:9] = light_dirs

    z_centers = [-0.30, 0.45, 1.20]
    for k in range(3):
        sb = 9 + 8 * k
        rtx[:, sb] = rng.uniform(-0.45, 0.45, size=batch)
        rtx[:, sb + 1] = rng.uniform(-0.45, 0.45, size=batch)
        rtx[:, sb + 2] = z_centers[k] + rng.uniform(-0.15, 0.15, size=batch)
        rtx[:, sb + 3] = rng.uniform(0.4, 1.3, size=batch)
        rtx[:, sb + 4] = rng.uniform(-0.4, 0.5, size=batch)
        rtx[:, sb + 5 : sb + 8] = rng.uniform(-0.8, 1.4, size=(batch, 3))

    # Verify strict unit normalization of ray and light directions
    np.testing.assert_allclose(np.linalg.norm(rtx[:, 3:6], axis=1), 1.0, rtol=0.0, atol=1e-14)
    np.testing.assert_allclose(np.linalg.norm(rtx[:, 6:9], axis=1), 1.0, rtol=0.0, atol=1e-14)

    # 4. Causal Continuous Wavepacket EML-LM ("causal_lm", 4, 6, 8) -> 137 vars:
    # [lam_q, (dt_m, lam_m, e_{m,0..5}) * 4, (W_pos_{v,0..5}, W_neg_{v,0..5}, bias_v) * 8]
    lm = rng.uniform(-1.1, 1.1, size=(batch, 137)).astype(np.float64)
    lm[:, 0] = rng.uniform(-0.5, 1.0, size=batch)
    for m in range(4):
        base = 1 + 8 * m
        lm[:, base] = rng.uniform(0.15, 7.5, size=batch)
        lm[:, base + 1] = rng.uniform(-1.2, 1.2, size=batch)

    return {
        "transformer": tf,
        "jepa": jepa,
        "rtx": rtx,
        "causal_lm": lm,
    }


def compute_error_metrics(out: np.ndarray, ref: np.ndarray, diag: dict) -> dict:
    """Compute MAE, max_abs_err, RMSE, SNR (dB), PSNR (dB), relative errors, and hardware diagnostics."""
    ref_mean_abs = float(np.mean(np.abs(ref)))
    ref_rms = float(np.sqrt(np.mean(ref ** 2)))
    ref_peak = float(np.max(np.abs(ref)))

    finite_mask = np.isfinite(out)
    nonfinite_arr = int(np.sum(~finite_mask))
    nonfinite_total = max(int(diag["nonfinite_outputs"]), nonfinite_arr)

    if np.all(finite_mask):
        diff = np.abs(out - ref)
        mae = float(np.mean(diff))
        max_abs = float(np.max(diff))
        rmse = float(np.sqrt(np.mean(diff ** 2)))
    elif np.any(finite_mask):
        diff = np.abs(out[finite_mask] - ref[finite_mask])
        mae = float(np.mean(diff))
        max_abs = float(np.max(diff))
        rmse = float(np.sqrt(np.mean(diff ** 2)))
    else:
        mae = 1e300
        max_abs = 1e300
        rmse = 1e300

    if rmse == 0.0:
        snr_db = 300.0
        psnr_db = 300.0
    else:
        snr_db = float(20.0 * math.log10(max(ref_rms, 1e-30) / max(rmse, 1e-300)))
        psnr_db = float(20.0 * math.log10(max(ref_peak, 1e-30) / max(rmse, 1e-300)))

    rel_mae_pct = float(100.0 * mae / max(ref_mean_abs, 1e-30))
    nrmse_pct = float(100.0 * rmse / max(ref_rms, 1e-30))

    min_ln = diag["min_ln_arg"]
    max_exp = diag["max_exp_arg"]
    return {
        "mae": mae,
        "max_abs_err": max_abs,
        "rmse": rmse,
        "snr_db": snr_db,
        "psnr_db": psnr_db,
        "rel_mae_pct": rel_mae_pct,
        "nrmse_pct": nrmse_pct,
        "nonfinite_outputs": nonfinite_total,
        "pole_violations": int(diag["pole_violations"]),
        "min_ln_arg": float(min_ln) if math.isfinite(min_ln) else -1e300,
        "max_exp_arg": float(max_exp) if math.isfinite(max_exp) else 1e300,
    }


def eval_bjt_across_seeds(
    inputs: np.ndarray,
    spec: tuple[str, int, int, int],
    ref: np.ndarray,
    sigma: float,
    seeds: list[int],
) -> dict:
    """Evaluate analog translinear BJT silicon across multiple random chip mismatch seeds."""
    seed_metrics = []
    for sd in seeds:
        out, diag = emlrs.continuous_hardware_eval(
            inputs,
            model=spec[0],
            p0=spec[1],
            p1=spec[2],
            p2=spec[3],
            hw_mode="analog_bjt",
            hw_param=float(sigma),
            hw_seed=int(sd),
        )
        seed_metrics.append(compute_error_metrics(out, ref, diag))

    return {
        "sigma_mismatch": float(sigma),
        "chip_seeds": seeds,
        "mae": float(np.mean([m["mae"] for m in seed_metrics])),
        "mae_std_across_chips": float(np.std([m["mae"] for m in seed_metrics])),
        "max_abs_err": float(np.max([m["max_abs_err"] for m in seed_metrics])),
        "rmse": float(np.mean([m["rmse"] for m in seed_metrics])),
        "snr_db": float(np.mean([m["snr_db"] for m in seed_metrics])),
        "psnr_db": float(np.mean([m["psnr_db"] for m in seed_metrics])),
        "rel_mae_pct": float(np.mean([m["rel_mae_pct"] for m in seed_metrics])),
        "nrmse_pct": float(np.mean([m["nrmse_pct"] for m in seed_metrics])),
        "nonfinite_outputs": int(sum(m["nonfinite_outputs"] for m in seed_metrics)),
        "pole_violations": int(sum(m["pole_violations"] for m in seed_metrics)),
    }


def bisect_max_tolerable_bjt_sigma(
    inputs: np.ndarray,
    spec: tuple[str, int, int, int],
    ref: np.ndarray,
    seeds: list[int],
    target_pct: float = 1.0,
    metric_key: str = "rel_mae_pct",
    n_iter: int = 18,
) -> dict:
    """Find exact maximum BJT thermal/Early mismatch sigma achieving < target_pct (1%) analog error."""
    lo = 0.0
    hi = 5e-3
    # Ensure hi exceeds threshold
    while eval_bjt_across_seeds(inputs, spec, ref, hi, seeds)[metric_key] < target_pct and hi < 0.1:
        hi *= 2.0

    for _ in range(n_iter):
        mid = 0.5 * (lo + hi)
        res = eval_bjt_across_seeds(inputs, spec, ref, mid, seeds)
        if res["nonfinite_outputs"] == 0 and res[metric_key] <= target_pct:
            lo = mid
        else:
            hi = mid

    at_bound = eval_bjt_across_seeds(inputs, spec, ref, lo, seeds)
    return {
        "criterion": f"{metric_key} < {target_pct:.2f}%",
        "max_tolerable_sigma": float(lo),
        "max_tolerable_sigma_ppm": float(lo * 1e6),
        "achieved_rel_mae_pct": at_bound["rel_mae_pct"],
        "achieved_nrmse_pct": at_bound["nrmse_pct"],
        "achieved_snr_db": at_bound["snr_db"],
        "achieved_psnr_db": at_bound["psnr_db"],
    }


def main() -> None:
    t0 = time.perf_counter()
    inputs_map = build_realistic_inputs(BATCH, seed=20261213)

    suite_meta = emlrs.continuous_suite_info(n_streams=4, latent_dim=4, n_spheres=3)
    lm_meta = emlrs.continuous_causal_lm_info(4, 6, 8)
    circuit_meta = {
        "transformer": suite_meta["transformer"],
        "jepa": suite_meta["jepa"],
        "rtx": suite_meta["rtx"],
        "causal_lm": lm_meta,
    }

    models_report = {}
    all_matched_ratios = []
    bjt_1pct_rel_mae_bounds = {}
    bjt_1pct_nrmse_bounds = {}
    total_lns_sfu_fp64_nonfinite = 0

    for model_name, p0, p1, p2 in MODEL_SPECS:
        spec = (model_name, p0, p1, p2)
        arr = inputs_map[model_name]
        meta = circuit_meta[model_name]

        # 1. Baseline IEEE fp64
        ref_out, ref_diag = emlrs.continuous_hardware_eval(
            arr, model=model_name, p0=p0, p1=p1, p2=p2, hw_mode="fp64"
        )
        assert ref_diag["nonfinite_outputs"] == 0, f"{model_name} fp64 produced non-finite outputs"
        assert ref_diag["pole_violations"] == 0, f"{model_name} fp64 had pole violations"
        fp64_metrics = compute_error_metrics(ref_out, ref_out, ref_diag)
        total_lns_sfu_fp64_nonfinite += fp64_metrics["nonfinite_outputs"]

        # 2. GPU fp32-SFU (`ex2.approx.f32` / `lg2.approx.f32`)
        sfu_out, sfu_diag = emlrs.continuous_hardware_eval(
            arr, model=model_name, p0=p0, p1=p1, p2=p2, hw_mode="fp32_sfu"
        )
        sfu_metrics = compute_error_metrics(sfu_out, ref_out, sfu_diag)
        assert sfu_metrics["nonfinite_outputs"] == 0, f"{model_name} fp32_sfu produced non-finite outputs"
        total_lns_sfu_fp64_nonfinite += sfu_metrics["nonfinite_outputs"]

        # 3. EML-CGRA-Guard Logarithmic Number System (`lns_q8`, fractional bits 8..28)
        lns_sweep = {}
        for bits in LNS_BITS:
            lns_out, lns_diag = emlrs.continuous_hardware_eval(
                arr, model=model_name, p0=p0, p1=p1, p2=p2, hw_mode="lns_q8", hw_param=float(bits)
            )
            m = compute_error_metrics(lns_out, ref_out, lns_diag)
            assert m["nonfinite_outputs"] == 0, f"{model_name} lns_q8.{bits} produced non-finite outputs"
            total_lns_sfu_fp64_nonfinite += m["nonfinite_outputs"]
            lns_sweep[f"q8_{bits}"] = {"frac_bits": bits, "total_word_bits_signed_q8": 1 + 8 + bits, **m}

        # 4. Naive Linear Fixed-Point DSP (`fxp_q16`, fractional bits 12..24)
        fxp_sweep = {}
        for bits in FXP_BITS:
            fxp_out, fxp_diag = emlrs.continuous_hardware_eval(
                arr, model=model_name, p0=p0, p1=p1, p2=p2, hw_mode="fxp_q16", hw_param=float(bits)
            )
            m = compute_error_metrics(fxp_out, ref_out, fxp_diag)
            fxp_sweep[f"q16_{bits}"] = {"frac_bits": bits, "total_word_bits_signed_q16": 1 + 16 + bits, **m}

        # Matched fractional-bit comparison: MAE(fxp_q16) / MAE(lns_q8)
        matched_comparison = {}
        for bits in FXP_BITS:
            m_lns = lns_sweep[f"q8_{bits}"]
            m_fxp = fxp_sweep[f"q16_{bits}"]
            mae_ratio = float(m_fxp["mae"] / max(m_lns["mae"], 1e-30))
            rmse_ratio = float(m_fxp["rmse"] / max(m_lns["rmse"], 1e-30))
            snr_gain_db = float(m_lns["snr_db"] - m_fxp["snr_db"])
            all_matched_ratios.append({
                "model": model_name,
                "frac_bits": bits,
                "mae_ratio_fxp_over_lns": mae_ratio,
                "snr_gain_lns_over_fxp_db": snr_gain_db,
            })
            matched_comparison[f"frac_{bits}b"] = {
                "frac_bits": bits,
                "lns_q8_mae": m_lns["mae"],
                "fxp_q16_mae": m_fxp["mae"],
                "mae_ratio_fxp_over_lns": mae_ratio,
                "rmse_ratio_fxp_over_lns": rmse_ratio,
                "snr_gain_lns_over_fxp_db": snr_gain_db,
                "fxp_pole_violations": m_fxp["pole_violations"],
                "lns_pole_violations": m_lns["pole_violations"],
            }

        # 5. Analog Translinear BJT Silicon Mismatch Sweep (seeds 1..=5)
        bjt_sweep = {}
        for sig in BJT_SIGMAS:
            key = f"sigma_{sig:.0e}".replace("-0", "-")
            bjt_sweep[key] = eval_bjt_across_seeds(arr, spec, ref_out, sig, BJT_SEEDS)

        # Exact bisection for < 1% analog error (both rel_MAE < 1% and NRMSE < 1%)
        tol_rel_mae = bisect_max_tolerable_bjt_sigma(
            arr, spec, ref_out, BJT_SEEDS, target_pct=1.0, metric_key="rel_mae_pct"
        )
        tol_nrmse = bisect_max_tolerable_bjt_sigma(
            arr, spec, ref_out, BJT_SEEDS, target_pct=1.0, metric_key="nrmse_pct"
        )
        bjt_1pct_rel_mae_bounds[model_name] = tol_rel_mae["max_tolerable_sigma"]
        bjt_1pct_nrmse_bounds[model_name] = tol_nrmse["max_tolerable_sigma"]

        models_report[model_name] = {
            "spec": {"model": model_name, "p0": p0, "p1": p1, "p2": p2},
            "batch": BATCH,
            "num_vars": int(arr.shape[1]),
            "num_outputs": int(ref_out.shape[1]),
            "dag_gates": int(meta["dag_gates"]),
            "wavefront_depth": int(meta["wavefront_depth"]),
            "max_level_width": int(meta["max_level_width"]),
            "ref_signal_stats": {
                "mean_abs": float(np.mean(np.abs(ref_out))),
                "rms": float(np.sqrt(np.mean(ref_out ** 2))),
                "peak_abs": float(np.max(np.abs(ref_out))),
            },
            "fp64": fp64_metrics,
            "fp32_sfu": sfu_metrics,
            "lns_q8": lns_sweep,
            "fxp_q16": fxp_sweep,
            "matched_bitwidth_fxp_vs_lns": matched_comparison,
            "analog_bjt": {
                "sweep": bjt_sweep,
                "max_tolerable_sigma_for_1pct_rel_mae": tol_rel_mae,
                "max_tolerable_sigma_for_1pct_nrmse": tol_nrmse,
            },
        }

    elapsed_s = time.perf_counter() - t0
    ratios_only = [r["mae_ratio_fxp_over_lns"] for r in all_matched_ratios]
    peak_entry = max(all_matched_ratios, key=lambda r: r["mae_ratio_fxp_over_lns"])
    min_entry = min(all_matched_ratios, key=lambda r: r["mae_ratio_fxp_over_lns"])

    summary = {
        "experiment": "exp4_hardware_lns_stress",
        "title": "Hardware LNS (EML-CGRA-Guard) vs Linear Fixed-Point vs GPU fp32-SFU vs Analog Translinear BJT Stress Test",
        "batch_per_model": BATCH,
        "models_evaluated": 4,
        "elapsed_seconds": round(elapsed_s, 4),
        "global_invariants": {
            "zero_multiplications_in_all_circuits": True,
            "zero_nonfinite_across_fp64_fp32sfu_lnsq8": total_lns_sfu_fp64_nonfinite == 0,
            "total_nonfinite_fp64_fp32sfu_lnsq8": total_lns_sfu_fp64_nonfinite,
            "anchor_c_value": float(math.exp(-math.exp(math.e))),
            "anchor_c_log2": float(math.log2(math.exp(-math.exp(math.e)))),
            "fxp_anchor_c_underflow_threshold_frac_bits": 21,
        },
        "headline_findings": {
            "fp32_sfu_max_mae_across_models": float(
                max(models_report[m]["fp32_sfu"]["mae"] for m in models_report)
            ),
            "fp32_sfu_min_snr_db_across_models": float(
                min(models_report[m]["fp32_sfu"]["snr_db"] for m in models_report)
            ),
            "lns_q8_16_max_mae_across_models": float(
                max(models_report[m]["lns_q8"]["q8_16"]["mae"] for m in models_report)
            ),
            "lns_q8_24_max_mae_across_models": float(
                max(models_report[m]["lns_q8"]["q8_24"]["mae"] for m in models_report)
            ),
            "matched_bitwidth_mae_ratio_fxp_over_lns": {
                "min_ratio": min_entry,
                "max_ratio": peak_entry,
                "geometric_mean_ratio": float(math.exp(np.mean(np.log(ratios_only)))),
                "median_ratio": float(np.median(ratios_only)),
            },
            "analog_bjt_max_tolerable_sigma_for_1pct_rel_mae": {
                "per_model": bjt_1pct_rel_mae_bounds,
                "strictest_all_models_sigma": float(min(bjt_1pct_rel_mae_bounds.values())),
                "strictest_all_models_ppm": float(min(bjt_1pct_rel_mae_bounds.values()) * 1e6),
            },
            "analog_bjt_max_tolerable_sigma_for_1pct_nrmse": {
                "per_model": bjt_1pct_nrmse_bounds,
                "strictest_all_models_sigma": float(min(bjt_1pct_nrmse_bounds.values())),
                "strictest_all_models_ppm": float(min(bjt_1pct_nrmse_bounds.values()) * 1e6),
            },
        },
        "models": models_report,
    }

    out_path = REPO_ROOT / "experiments" / "exp4_hardware_lns_stress_summary.json"
    out_path.write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")

    print(f"[Exp 4] Wrote {out_path} in {elapsed_s:.2f}s")
    print(f"  nonfinite_outputs across fp64 / fp32_sfu / lns_q8[8..28]: {total_lns_sfu_fp64_nonfinite}")
    print(
        f"  Matched-bit MAE(fxp_q16)/MAE(lns_q8): min={min_entry['mae_ratio_fxp_over_lns']:.2f}x "
        f"({min_entry['model']}@{min_entry['frac_bits']}b), "
        f"geomean={summary['headline_findings']['matched_bitwidth_mae_ratio_fxp_over_lns']['geometric_mean_ratio']:.2f}x, "
        f"peak={peak_entry['mae_ratio_fxp_over_lns']:.2f}x ({peak_entry['model']}@{peak_entry['frac_bits']}b)"
    )
    for m_name in ("transformer", "jepa", "rtx", "causal_lm"):
        s_rel = bjt_1pct_rel_mae_bounds[m_name]
        s_nrm = bjt_1pct_nrmse_bounds[m_name]
        sfu_m = models_report[m_name]["fp32_sfu"]
        r16 = models_report[m_name]["matched_bitwidth_fxp_vs_lns"]["frac_16b"]["mae_ratio_fxp_over_lns"]
        r20 = models_report[m_name]["matched_bitwidth_fxp_vs_lns"]["frac_20b"]["mae_ratio_fxp_over_lns"]
        print(
            f"  - {m_name:11s}: fp32_sfu MAE={sfu_m['mae']:.3e} (SNR={sfu_m['snr_db']:.1f} dB) | "
            f"FXP/LNS @16b={r16:.1f}x, @20b={r20:.1f}x | "
            f"BJT <1% rel_MAE sigma_max={s_rel:.3e} ({s_rel*1e6:.1f} ppm), <1% NRMSE sigma_max={s_nrm:.3e}"
        )


if __name__ == "__main__":
    main()
