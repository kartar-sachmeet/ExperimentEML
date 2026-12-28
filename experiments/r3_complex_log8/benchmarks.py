"""Reproducible 5-workload numerical kill-test suite for Milestone R3-0.

Compares zero-multiplier ``R3Tile`` formats (``CLog8 (u8, theta8)`` 16-bit, ``CLog8-12b (u7, theta5)``
12-bit, and Mode 2 ``Sheet`` operations) against Cartesian ``INT8x2`` (16-bit, 4 real muls),
``FP8-E4M3x2`` (16-bit, 4 real muls), ``BF16x2`` (32-bit, 4 real muls), and ``FP32x2`` (64-bit)
relative to an ``FP64`` (``complex128`` / ``float64``) oracle across 5 workloads:

  1. Long-range Complex SSM / LRU Recurrence (T = 16,384)
  2. 2D FFT / Fourier Neural Operator (FNO) Spectral Convolution (4.5+ decades power-law spectrum)
  3. Phased-Array RF / Radar / Ultrasound Beamforming & Complex GEMM (-62 dB weak target in clutter)
  4. Polar RoPE Rotation Fidelity (1,024 to 16,384 positions: streaming drift + heavy-tailed QK scores)
  5. Log-Domain Bayesian / HMM Forward & Viterbi Inference (T = 2,048 underflow & likelihood accuracy)

Every metric is tagged ``SIMULATED_BITEXACT`` per ``TRUST_BOUNDARY.md``. If any Cartesian baseline
ties or beats ``CLog8`` on any sub-metric, the benchmark records it verbatim and feeds it directly
into the R3-0 kill-test gate.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np

from .formats import (
    TWO_PI,
    R3Tile,
    bf16_complex_gemm,
    decode_int8_complex,
    fp8_complex_gemm,
    int8_complex_gemm,
    quantize_bf16_complex,
    quantize_bf16_real,
    quantize_fp8_e4m3_complex,
    quantize_fp8_e4m3_real,
    quantize_int8_complex,
    quantize_int8_real,
)


def _rel_l2(est: np.ndarray, ref: np.ndarray) -> float:
    with np.errstate(over="ignore", invalid="ignore"):
        denom = float(np.linalg.norm(ref))
        if denom == 0.0:
            return 0.0
        diff = est - ref
        if not np.all(np.isfinite(diff)):
            return float("inf")
        num = float(np.linalg.norm(diff))
        return num / denom if math.isfinite(num) else float("inf")


def _snr_db(est: np.ndarray, ref: np.ndarray) -> float:
    err = float(np.linalg.norm(est - ref))
    sig = float(np.linalg.norm(ref))
    if err == 0.0:
        return 300.0
    if sig == 0.0:
        return 0.0
    return float(20.0 * math.log10(sig / err))


# ======================================================================
# Workload 1: Long-Range Complex SSM / LRU Recurrence (T = 16,384)
# ======================================================================


def run_benchmark_1_complex_ssm(
    *,
    t_horizon: int = 16384,
    n_modes: int = 32,
    seed: int = 20261224,
) -> dict[str, Any]:
    """Evaluate T = 16,384 Complex LRU eigenvalue powering and multi-frequency impulse convolution."""
    rng = np.random.default_rng(seed)
    tile = R3Tile(acc_frac_bits=14, default_subdiv=16, use_max_shift=True)

    # Multi-timescale LRU eigenvalues: lambda_m = exp(-nu_m + i*omega_m)
    # Decay constants span half-lives from ~150 steps to ~16,384 steps
    nu = np.geomspace(4.5e-5, 4.5e-3, n_modes)
    omega = rng.uniform(0.015, 1.35, size=n_modes)
    lam_fp64 = np.exp(-nu + 1j * omega)  # |lambda| in [0.99551, 0.999955]

    steps = np.arange(1, t_horizon + 1, dtype=np.float64)[:, None]  # (T, 1)
    # Exact FP64 oracle trajectory: lam_fp64^t, shape (T, M)
    traj_oracle = np.exp((-nu[None, :] + 1j * omega[None, :]) * steps)
    final_oracle = traj_oracle[-1]

    # --- 1A. Iterated Eigenvalue Powering lambda^t (t = 1..16,384) ---
    powering_results: dict[str, dict[str, Any]] = {}

    # (i) R3 Sheet-LRU 16-bit (du8, dtheta8): native log-eigenvalue increment on Sheet!
    # Stores (-nu, omega) quantized to (8-bit unsigned decay rate, 8-bit frequency) + integer t*du, t*dtheta
    # To avoid float muls inside the hardware recurrence, du is quantized onto a fixed binary shift grid
    # (1 / 2^15 octaves per LSB -> 0..255 covers nu up to 0.0054 nats/step) and dtheta onto 1 / 2^10 of 2*pi
    # via an 8-bit mantissa + shared 2-bit shift exponent!
    nu_log2 = nu / math.log(2.0)  # decay in octaves/step, max ~ 0.0065 oct/step
    du_lsb_oct = 1.0 / (1 << 15)  # 2^-15 octaves = 1/2048 of a 1/16-octave unit!
    du8 = np.clip(np.rint(nu_log2 / du_lsb_oct), 1, 255).astype(np.int64)  # 8-bit integer

    # Frequency omega in [0, pi/2): shared octave shift 2^-8 of 256-step circle (1/65536 circle LSB)
    # Wait: max omega = 1.35 rad = 0.215 * 2*pi -> with 8-bit code, LSB = (0.25 * 2*pi) / 255 -> 1/1024 circle!
    dth_lsb_steps256 = 1.0 / 4.0  # 1/1024 of 2*pi (64/256 circle max = pi/2)
    dth8 = np.clip(np.rint((omega / TWO_PI) * 256.0 / dth_lsb_steps256), 0, 255).astype(np.int64)

    t_int = np.arange(1, t_horizon + 1, dtype=np.int64)[:, None]
    # Pure integer accumulation in Sheet state register: u_acc = t * du8, th_acc = t * dth8
    u_acc_16 = (t_int * du8[None, :] + (1 << 10)) >> 11  # rounds 2^-15 oct -> 2^-4 (1/16-octave) k_steps!
    th_acc_16 = ((t_int * dth8[None, :] + 2) >> 2) & 0xFF  # rounds 1/1024 circle -> 1/256 theta8!
    nz_all = np.ones_like(u_acc_16, dtype=bool)
    # Decode via R3Tile zero-multiplier LUT + barrel shift (using full octave shift beyond Q14 via Sheet exponent)
    int_oct_16 = u_acc_16 >> 4
    frac4_16 = u_acc_16 & 0x0F
    re_q14, im_q14 = tile.lut.decode_polar_terms(frac4_16, th_acc_16, nz_all, subdiv=16)
    traj_r3_16b = ((re_q14.astype(np.float64) + 1j * im_q14.astype(np.float64)) / tile.q_one) * (
        2.0 ** (-int_oct_16.astype(np.float64))
    )

    # (ib) R3 Sheet-NCO 24-bit (du8, dtheta16): 8-bit log-decay + 16-bit DDS phase NCO (still <32b BF16x2, 0 muls!)
    dth16_lsb_steps256 = 1.0 / 1024.0  # 1/262144 of 2*pi (64/256 circle max = pi/2)
    dth16 = np.clip(np.rint((omega / TWO_PI) * 256.0 / dth16_lsb_steps256), 0, 65535).astype(np.int64)
    th_acc_24 = ((t_int * dth16[None, :] + 512) >> 10) & 0xFF
    re_q14_24, im_q14_24 = tile.lut.decode_polar_terms(frac4_16, th_acc_24, nz_all, subdiv=16)
    traj_r3_24b = ((re_q14_24.astype(np.float64) + 1j * im_q14_24.astype(np.float64)) / tile.q_one) * (
        2.0 ** (-int_oct_16.astype(np.float64))
    )

    # (ii) R3 Sheet-LRU 12-bit (du7, dtheta5)
    du7 = np.clip(np.rint(nu_log2 / (2.0 * du_lsb_oct)), 1, 127).astype(np.int64)
    dth5 = np.clip(np.rint((omega / TWO_PI) * 256.0 / (8.0 * dth_lsb_steps256)), 0, 31).astype(np.int64)
    u_acc_12 = (t_int * du7[None, :] + (1 << 10)) >> 11  # 1/8-octave steps
    th_acc_12 = (((t_int * dth5[None, :] + 2) >> 2) << 3) & 0xFF  # 5-bit angle -> theta8
    int_oct_12 = u_acc_12 >> 3
    frac3_12 = u_acc_12 & 0x07
    re_q14_12, im_q14_12 = tile.lut.decode_polar_terms(frac3_12, th_acc_12, nz_all, subdiv=8)
    traj_r3_12b = ((re_q14_12.astype(np.float64) + 1j * im_q14_12.astype(np.float64)) / tile.q_one) * (
        2.0 ** (-int_oct_12.astype(np.float64))
    )

    # (iii) Naive raw-magnitude CLog8 (u8, theta8) directly on lambda (honest disclosure!)
    lam_naive_clog8 = tile.encode_clog8(lam_fp64, axis=None, subdiv=16, u_bits=8, theta_bits=8)
    k_naive = t_int * (lam_naive_clog8.u.astype(np.int64)[None, :] - 1)
    th_naive = (t_int * lam_naive_clog8.theta.astype(np.int64)[None, :]) & 0xFF
    re_n, im_n = tile.lut.decode_polar_terms(k_naive & 0x0F, th_naive, nz_all, subdiv=16)
    traj_naive_clog8 = (
        ((re_n.astype(np.float64) + 1j * im_n.astype(np.float64)) / tile.q_one)
        * (2.0 ** (-(k_naive >> 4).astype(np.float64)))
        * (float(lam_naive_clog8.scale) ** steps)
    )

    # (iv) Cartesian INT8x2 iterated quantized recurrence z_t = quant_int8(lambda_int8 * z_{t-1})
    # We test BOTH: (a) quantized eigenvalue iterated in float64/int32 accumulator (best possible INT8x2 eigenvalue!)
    # and (b) quantized state per step. Even in the most generous case (exact accumulation of quantized lambda_int8^t),
    # let's measure both!
    qr_l, qi_l, sc_l = quantize_int8_complex(lam_fp64, axis=None)
    lam_int8 = decode_int8_complex(qr_l, qi_l, sc_l)
    with np.errstate(over="ignore", invalid="ignore"):
        traj_int8_eig = lam_int8[None, :] ** steps

    # Step-by-step INT8x2 state quantization (fixed Q7 unit-disk scale 1/127)
    traj_int8_state = np.empty((t_horizon, n_modes), dtype=np.complex128)
    z_cur_r = np.full(n_modes, 127, dtype=np.int32)
    z_cur_i = np.zeros(n_modes, dtype=np.int32)
    lr32, li32 = qr_l.astype(np.int32), qi_l.astype(np.int32)
    # Note: sc_l = max(|Re|,|Im|)/127; for unit-circle values max(|Re|,|Im|) <= 1 so eff divisor is round(1/sc_l)
    inv_sc = 1.0 / float(sc_l)
    for t in range(t_horizon):
        nr = (z_cur_r * lr32 - z_cur_i * li32) / inv_sc
        ni = (z_cur_r * li32 + z_cur_i * lr32) / inv_sc
        z_cur_r = np.clip(np.rint(nr), -127, 127).astype(np.int32)
        z_cur_i = np.clip(np.rint(ni), -127, 127).astype(np.int32)
        traj_int8_state[t] = (z_cur_r.astype(np.float64) + 1j * z_cur_i.astype(np.float64)) / 127.0

    # (v) Cartesian FP8-E4M3x2 (both eigenvalue-quantized and step-by-step FP8 state)
    lam_fp8 = quantize_fp8_e4m3_complex(lam_fp64, axis=None)
    with np.errstate(over="ignore", invalid="ignore"):
        traj_fp8_eig = lam_fp8[None, :] ** steps

    # (vi) Cartesian BF16x2 (32-bit) and FP32x2 (64-bit) iterated step-by-step complex multiply
    lam_bf16 = quantize_bf16_complex(lam_fp64)
    traj_bf16 = np.empty((t_horizon, n_modes), dtype=np.complex128)
    zb = np.ones(n_modes, dtype=np.complex128)
    for t in range(t_horizon):
        zb = quantize_bf16_complex(zb * lam_bf16)
        traj_bf16[t] = zb

    lam_fp32 = lam_fp64.astype(np.complex64)
    traj_fp32 = np.empty((t_horizon, n_modes), dtype=np.complex128)
    zf = np.ones(n_modes, dtype=np.complex64)
    for t in range(t_horizon):
        zf = np.complex64(zf * lam_fp32)
        traj_fp32[t] = zf.astype(np.complex128)

    def _summarize_traj(name: str, bits: int, muls_per_step: int, traj: np.ndarray) -> dict[str, Any]:
        finite = np.all(np.isfinite(traj))
        clipped = np.where(np.isfinite(traj), np.clip(traj.real, -1e6, 1e6) + 1j * np.clip(traj.imag, -1e6, 1e6), 1e6)
        rel_err = _rel_l2(clipped, traj_oracle)
        end_est = traj[-1]
        exploded = int(np.sum((~np.isfinite(end_est)) | (np.abs(end_est) > 2.0)))
        collapsed = int(np.sum(np.abs(end_est) == 0.0))
        valid_end = np.isfinite(end_est) & (np.abs(end_est) > 0.0) & (np.abs(end_est) <= 2.0)
        if np.any(valid_end):
            amp_db_err = float(
                np.mean(
                    np.abs(
                        20.0 * np.log10(np.abs(end_est[valid_end]))
                        - 20.0 * np.log10(np.abs(final_oracle[valid_end]))
                    )
                )
            )
            ph_diff = np.angle(end_est[valid_end] * np.conj(final_oracle[valid_end]))
            phase_err_rad = float(np.sqrt(np.mean(ph_diff**2)))
        else:
            amp_db_err = float("inf")
            phase_err_rad = math.pi
        return {
            "format": name,
            "bits_per_complex": bits,
            "real_muls_per_step": muls_per_step,
            "finite": bool(finite),
            "trajectory_rel_l2": rel_err,
            "terminal_amp_drift_db": amp_db_err,
            "terminal_phase_rms_rad": phase_err_rad,
            "modes_exploded_of_32": exploded,
            "modes_zero_collapsed_of_32": collapsed,
        }

    for key, label, bits, muls, tr in [
        ("r3_sheet_nco_24b", "R3 Sheet-NCO (du8, dtheta16)", 24, 0, traj_r3_24b),
        ("r3_sheet_lru_16b", "R3 Sheet-LRU (du8, dtheta8)", 16, 0, traj_r3_16b),
        ("r3_sheet_lru_12b", "R3 Sheet-LRU-12b (du7, dtheta5)", 12, 0, traj_r3_12b),
        ("clog8_naive_raw_lambda", "CLog8 Naive Raw-Lambda (u8, theta8)", 16, 0, traj_naive_clog8),
        ("int8x2_iter_state", "Cartesian INT8x2 (step-quantized)", 16, 4, traj_int8_state),
        ("int8x2_eig_only", "Cartesian INT8x2 (eigenvalue-only)", 16, 4, traj_int8_eig),
        ("fp8_e4m3x2_eig_only", "Cartesian FP8-E4M3x2 (eigenvalue-only)", 16, 4, traj_fp8_eig),
        ("bf16x2_iter_state", "Cartesian BF16x2 (step-quantized)", 32, 4, traj_bf16),
        ("fp32x2_iter_state", "Cartesian FP32x2 (step-quantized)", 64, 4, traj_fp32),
    ]:
        powering_results[key] = _summarize_traj(label, bits, muls, tr)

    # --- 1B. Multi-Frequency Complex SSM Impulse Kernel Convolution (T = 16,384, 4+ decade tail) ---
    # Kernel K[t] = sum_{m=0}^{31} c_m * lambda_m^t * b_m with multi-timescale weights spanning 4+ decades
    t0 = np.arange(t_horizon, dtype=np.float64)[:, None]
    # Include fast, medium, and ultra-long modes so |K[t]| spans ~4.5 decades from t=0 to t=16,383
    nu_k = np.geomspace(1.2e-4, 2.5e-2, n_modes)
    om_k = rng.uniform(0.02, 1.8, size=n_modes)
    weights_cb = (nu_k / np.sum(nu_k)) * np.exp(1j * rng.uniform(0.0, TWO_PI, size=n_modes))
    kernel_oracle = np.sum(weights_cb[None, :] * np.exp((-nu_k[None, :] + 1j * om_k[None, :]) * t0), axis=1)

    # Sparse multi-burst input signal u[t] across T=16,384 to test long-range memory retrieval via R3Tile dot product
    n_queries = 64
    # Evaluate 64 causal readout windows of length T=16,384: y[q] = sum_{tau=0}^{T-1} K[tau] * x[q, tau]
    # with sparse impulses + low-level background so late-horizon tail (tau >= 4096) carries real signal!
    x_inputs = np.zeros((n_queries, t_horizon), dtype=np.complex128)
    lag_cutoff = min(2048, t_horizon // 2)
    n_imp = min(24, max(1, t_horizon - lag_cutoff))
    for q in range(n_queries):
        # Place impulses only in the long-range memory window tau in [lag_cutoff, T-1] for half the queries,
        # and across all horizons [0, T-1] for the other half!
        if q < n_queries // 2:
            locs = rng.choice(np.arange(0, t_horizon), size=n_imp, replace=False)
        else:
            locs = rng.choice(np.arange(lag_cutoff, t_horizon), size=n_imp, replace=False)
        amps = (10.0 ** rng.uniform(-1.5, 0.0, size=n_imp)) * np.exp(1j * rng.uniform(0.0, TWO_PI, size=n_imp))
        x_inputs[q, locs] = amps

    y_oracle = x_inputs @ kernel_oracle  # (64,)
    y_long_oracle = y_oracle[n_queries // 2 :]  # pure long-horizon memory queries (lag >= 2048)

    kernel_mat = kernel_oracle[:, None]  # (T, 1) — single shared tensor scale across full T=16,384 kernel!

    # Quantize entire T=16,384 kernel under ONE shared scale (realistic resident SSM kernel table)
    y_clog8 = tile.clog8_gemm(x_inputs, kernel_mat, u_bits=8, theta_bits=8, subdiv=16)[:, 0]
    y_clog8_12b = tile.clog8_gemm(x_inputs, kernel_mat, u_bits=7, theta_bits=5, subdiv=8)[:, 0]
    y_int8 = int8_complex_gemm(x_inputs, kernel_mat)[:, 0]
    y_fp8 = fp8_complex_gemm(x_inputs, kernel_mat)[:, 0]
    y_bf16 = bf16_complex_gemm(x_inputs, kernel_mat)[:, 0]
    y_fp32 = (x_inputs.astype(np.complex64) @ kernel_mat.astype(np.complex64)).astype(np.complex128)[:, 0]

    impulse_results = {}
    for key, label, bits, muls, y_hat in [
        ("clog8_16b", "CLog8 (u8, theta8)", 16, 0, y_clog8),
        ("clog8_12b", "CLog8-12b (u7, theta5)", 12, 0, y_clog8_12b),
        ("int8x2", "Cartesian INT8x2", 16, 4, y_int8),
        ("fp8_e4m3x2", "Cartesian FP8-E4M3x2", 16, 4, y_fp8),
        ("bf16x2", "Cartesian BF16x2", 32, 4, y_bf16),
        ("fp32x2", "Cartesian FP32x2", 64, 4, y_fp32),
    ]:
        impulse_results[key] = {
            "format": label,
            "bits_per_complex": bits,
            "real_muls_per_mac": muls,
            "full_horizon_rel_l2": _rel_l2(y_hat, y_oracle),
            "long_horizon_lag_ge_2048_rel_l2": _rel_l2(y_hat[n_queries // 2 :], y_long_oracle),
            "long_horizon_snr_db": _snr_db(y_hat[n_queries // 2 :], y_long_oracle),
        }

    k_abs = np.abs(kernel_oracle)
    decades = float(math.log10(float(np.max(k_abs)) / max(float(np.min(k_abs[k_abs > 0])), 1e-30)))

    return {
        "workload": "1_complex_ssm_lru_recurrence",
        "epistemic_tag": "SIMULATED_BITEXACT",
        "parameters": {"t_horizon": t_horizon, "n_modes": n_modes, "kernel_dynamic_range_decades": decades},
        "eigenvalue_powering": powering_results,
        "impulse_convolution": impulse_results,
    }


# ======================================================================
# Workload 2: 2D FFT / FNO Spectral Convolution (4+ decades power-law)
# ======================================================================


def run_benchmark_2_fno_spectral_conv(
    *,
    grid_n: int = 64,
    k_modes: int = 20,
    c_in: int = 8,
    c_out: int = 8,
    power_law_alpha: float = 3.4,
    seed: int = 20261225,
) -> dict[str, Any]:
    """2D Fourier Neural Operator spectral convolution across a 4.5-decade turbulence spectrum."""
    rng = np.random.default_rng(seed)
    tile = R3Tile(acc_frac_bits=14, default_subdiv=16, use_max_shift=True)

    # Construct multi-channel 2D physical field whose Fourier spectrum decays as (1 + |k|^2)^{-alpha/2}
    kx = np.fft.fftfreq(grid_n, d=1.0 / grid_n)
    ky = np.fft.fftfreq(grid_n, d=1.0 / grid_n)
    kx_g, ky_g = np.meshgrid(kx, ky, indexing="ij")
    k_mag = np.sqrt(kx_g**2 + ky_g**2)

    # Envelope spans from |k|=0 (1.0) to |k|=sqrt(2)*20 ~ 28.3 -> (1 + 800)^(-1.7) ~ 1.15e-5 (~4.9 decades!)
    envelope = (1.0 + k_mag**2) ** (-0.5 * power_law_alpha)
    phases = rng.uniform(0.0, TWO_PI, size=(c_in, grid_n, grid_n))
    amp_jitter = rng.lognormal(mean=0.0, sigma=0.25, size=(c_in, grid_n, grid_n))
    u_hat_oracle = envelope[None, :, :] * amp_jitter * np.exp(1j * phases)

    # Spectral weight tensor R[kx, ky, c_out, c_in] on retained low-to-mid modes (k_modes x k_modes)
    w_spec = (
        rng.normal(0.0, 1.0 / math.sqrt(c_in), size=(k_modes, k_modes, c_out, c_in))
        + 1j * rng.normal(0.0, 1.0 / math.sqrt(c_in), size=(k_modes, k_modes, c_out, c_in))
    )

    # Extract active modes: shape (M_modes, C_in) where M_modes = k_modes * k_modes = 400
    u_modes = u_hat_oracle[:, :k_modes, :k_modes].reshape(c_in, k_modes * k_modes).T  # (400, C_in)
    k_modes_mag = k_mag[:k_modes, :k_modes].reshape(k_modes * k_modes)

    active_mags = np.abs(u_modes)
    dyn_decades = float(math.log10(float(np.max(active_mags)) / float(np.min(active_mags[active_mags > 0]))))

    # FP64 Oracle spectral GEMM per mode m: out_modes[m, c_out] = sum_{c_in} w_spec[m, c_out, c_in] * u_modes[m, c_in]
    w_flat = w_spec.reshape(k_modes * k_modes, c_out, c_in)
    out_modes_oracle = np.einsum("moi,mi->mo", w_flat, u_modes)  # (400, C_out)

    def _reconstruct_spatial(modes_mo: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        spec = np.zeros((c_out, grid_n, grid_n), dtype=np.complex128)
        spec[:, :k_modes, :k_modes] = modes_mo.T.reshape(c_out, k_modes, k_modes)
        spatial = np.fft.ifft2(spec, axes=(-2, -1)) * (grid_n * grid_n)
        # Fine-scale vorticity / gradient field: multiply spectrum by i*|k| (highlights high-k PDE physics!)
        grad_spec = spec * k_mag[None, :, :]
        grad_spatial = np.fft.ifft2(grad_spec, axes=(-2, -1)) * (grid_n * grid_n)
        return spatial, grad_spatial

    spatial_oracle, grad_oracle = _reconstruct_spatial(out_modes_oracle)
    high_k_mask = k_modes_mag >= 8.0  # fine turbulence modes (10^-3 .. 10^-5 amplitude)

    # Realistic FNO layer quantization: ONE per-tensor scale across the 2D spectral activation tensor u_modes
    # (axis=None, hardware GEMM compatible) and ONE scale per (mode, c_out) weight row (axis=-1).
    def _eval_fno_clog8(u_bits: int, theta_bits: int, subdiv: int) -> np.ndarray:
        su = tile.encode_clog8(u_modes, axis=None, subdiv=subdiv, u_bits=u_bits, theta_bits=theta_bits)  # (M, Ci), scalar scale
        sw = tile.encode_clog8(w_flat, axis=-1, subdiv=subdiv, u_bits=u_bits, theta_bits=theta_bits)  # (M, Co, Ci), scale (M, Co, 1)
        su_b = type(su)(
            u=su.u[:, None, :],
            theta=su.theta[:, None, :],
            scale=float(su.scale),
            subdiv=subdiv,
            u_bits=u_bits,
            theta_bits=theta_bits,
        )
        k_st, th8, nz, sc, _ = tile.sheet_mul(sw, su_b)
        acc_re, acc_im, k_min, th_ref, _ = tile.sheet_sum_to_flat(k_st, th8, nz, subdiv=subdiv, axis=-1)
        return tile.reconstruct_flat_complex(acc_re, acc_im, k_min, th_ref, scale=np.squeeze(sc, axis=-1), subdiv=subdiv)

    def _eval_fno_int8() -> np.ndarray:
        ur, ui, su = quantize_int8_complex(u_modes, axis=None)  # (M, Ci), scalar scale
        wr, wi, sw = quantize_int8_complex(w_flat, axis=-1)  # (M, Co, Ci), scale (M, Co, 1)
        ur32, ui32 = ur.astype(np.int32), ui.astype(np.int32)
        wr32, wi32 = wr.astype(np.int32), wi.astype(np.int32)
        re_acc = np.einsum("moi,mi->mo", wr32, ur32) - np.einsum("moi,mi->mo", wi32, ui32)
        im_acc = np.einsum("moi,mi->mo", wr32, ui32) + np.einsum("moi,mi->mo", wi32, ur32)
        return (re_acc.astype(np.float64) + 1j * im_acc.astype(np.float64)) * (float(su) * np.squeeze(sw, axis=-1))

    def _eval_fno_fp8() -> np.ndarray:
        u_dq = quantize_fp8_e4m3_complex(u_modes, axis=None).astype(np.complex64)
        w_dq = quantize_fp8_e4m3_complex(w_flat, axis=-1).astype(np.complex64)
        return np.einsum("moi,mi->mo", w_dq, u_dq).astype(np.complex128)

    def _eval_fno_bf16() -> np.ndarray:
        u_dq = quantize_bf16_complex(u_modes).astype(np.complex64)
        w_dq = quantize_bf16_complex(w_flat).astype(np.complex64)
        return np.einsum("moi,mi->mo", w_dq, u_dq).astype(np.complex128)

    out_clog8 = _eval_fno_clog8(8, 8, 16)
    out_clog8_wide = _eval_fno_clog8(8, 8, 8)
    out_clog8_12b = _eval_fno_clog8(7, 5, 8)
    out_int8 = _eval_fno_int8()
    out_fp8 = _eval_fno_fp8()
    out_bf16 = _eval_fno_bf16()
    out_fp32 = np.einsum("moi,mi->mo", w_flat.astype(np.complex64), u_modes.astype(np.complex64)).astype(np.complex128)

    results = {}
    for key, label, bits, muls, modes_est in [
        ("clog8_16b_fine", "CLog8 (u8, theta8, 1/16-oct)", 16, 0, out_clog8),
        ("clog8_16b_wide", "CLog8-Wide (u8, theta8, 1/8-oct)", 16, 0, out_clog8_wide),
        ("clog8_12b", "CLog8-12b (u7, theta5)", 12, 0, out_clog8_12b),
        ("int8x2", "Cartesian INT8x2", 16, 4, out_int8),
        ("fp8_e4m3x2", "Cartesian FP8-E4M3x2", 16, 4, out_fp8),
        ("bf16x2", "Cartesian BF16x2", 32, 4, out_bf16),
        ("fp32x2", "Cartesian FP32x2", 64, 4, out_fp32),
    ]:
        sp_est, gr_est = _reconstruct_spatial(modes_est)
        results[key] = {
            "format": label,
            "bits_per_complex": bits,
            "real_muls_per_mac": muls,
            "spatial_rel_l2": _rel_l2(sp_est, spatial_oracle),
            "spatial_snr_db": _snr_db(sp_est, spatial_oracle),
            "gradient_vorticity_rel_l2": _rel_l2(gr_est, grad_oracle),
            "high_k_ge_8_rel_l2": _rel_l2(modes_est[high_k_mask], out_modes_oracle[high_k_mask]),
            "high_k_nonzero_fraction": float(np.mean(np.abs(modes_est[high_k_mask]) > 0.0)),
        }

    return {
        "workload": "2_2d_fft_fno_spectral_convolution",
        "epistemic_tag": "SIMULATED_BITEXACT",
        "parameters": {
            "grid_n": grid_n,
            "retained_modes_2d": f"{k_modes}x{k_modes}",
            "channels": f"{c_in}->{c_out}",
            "power_law_alpha": power_law_alpha,
            "spectrum_dynamic_range_decades": dyn_decades,
        },
        "formats": results,
    }


# ======================================================================
# Workload 3: Phased-Array RF / Radar / Ultrasound Beamforming & GEMM
# ======================================================================


def run_benchmark_3_phased_array_beamforming(
    *,
    n_antennas: int = 64,
    n_beams: int = 64,
    n_range_bins: int = 128,
    seed: int = 20261226,
) -> dict[str, Any]:
    """64-antenna phased-array beamforming + matched filtering with weak -62 dB target near 0 dB clutter."""
    rng = np.random.default_rng(seed)
    tile = R3Tile(acc_frac_bits=14, default_subdiv=16, use_max_shift=True)

    ant_idx = np.arange(n_antennas, dtype=np.float64)
    beam_angles_deg = np.linspace(-60.0, 60.0, n_beams)
    beam_angles_rad = np.deg2rad(beam_angles_deg)

    # Steering matrix W[b, n] = (1/sqrt(N)) * exp(i * pi * n * sin(theta_b))
    # Beamforming computes Y = X @ W^H where X[r, n] is received CPI snapshot at range bin r
    w_steer = (1.0 / math.sqrt(n_antennas)) * np.exp(
        1j * math.pi * np.sin(beam_angles_rad)[:, None] * ant_idx[None, :]
    )  # (N_beams, N_ant)

    # Place 3 physical emitters at exact steering beams so mainlobe/sidelobe & dynamic range are unambiguous:
    #   - Strong clutter reflection at range bins 10..25, beam 18 (-25.7 deg), amplitude 1.0 (0 dB)
    #   - Medium target at range bin 58, beam 38 (+12.4 deg), amplitude 10^(-34/20) = 0.0200 (-34 dB)
    #   - Weak stealth/micro-vessel target at range bin 96, beam 51 (+35.2 deg), amplitude 10^(-62/20) = 7.94e-4 (-62 dB)
    b_clutter = (18 * n_beams) // 64
    b_med = (38 * n_beams) // 64
    b_weak = (51 * n_beams) // 64
    r_cl_lo = (10 * n_range_bins) // 128
    r_cl_hi = max(r_cl_lo + 1, (26 * n_range_bins) // 128)
    r_med = (58 * n_range_bins) // 128
    r_weak = (96 * n_range_bins) // 128

    x_rx = np.zeros((n_range_bins, n_antennas), dtype=np.complex128)
    # Clutter across range bins r_cl_lo..r_cl_hi-1
    n_cl = r_cl_hi - r_cl_lo
    clutter_profile = np.exp(1j * rng.uniform(0.0, TWO_PI, size=n_cl)) * rng.uniform(0.6, 1.0, size=n_cl)
    a_clutter = np.exp(1j * math.pi * math.sin(beam_angles_rad[b_clutter]) * ant_idx)
    x_rx[r_cl_lo:r_cl_hi, :] += clutter_profile[:, None] * a_clutter[None, :]

    # Medium target (-34 dB) at range bin 58
    amp_med = 10.0 ** (-34.0 / 20.0)
    a_med = np.exp(1j * (math.pi * math.sin(beam_angles_rad[b_med]) * ant_idx + 0.73))
    x_rx[r_med, :] += amp_med * a_med

    # Weak target (-62 dB) at range bin 96 (well separated in range from clutter, sharing single ADC CPI frame scale!)
    amp_weak = 10.0 ** (-62.0 / 20.0)
    a_weak = np.exp(1j * (math.pi * math.sin(beam_angles_rad[b_weak]) * ant_idx - 1.19))
    x_rx[r_weak, :] += amp_weak * a_weak

    # Receiver thermal noise floor at -82 dB per antenna
    noise_sigma = 10.0 ** (-82.0 / 20.0) / math.sqrt(2.0)
    x_rx += noise_sigma * (rng.normal(size=x_rx.shape) + 1j * rng.normal(size=x_rx.shape))

    # Apply Hamming spatial taper to steering matrix so physical sidelobes are <-42 dB (preventing clutter leakage if range overlaps)
    hamming = np.hamming(n_antennas)
    hamming = hamming / np.linalg.norm(hamming)
    w_tapered = hamming[None, :] * np.exp(
        1j * math.pi * np.sin(beam_angles_rad)[:, None] * ant_idx[None, :]
    )

    # Oracle beamformed range-angle map: Y[r, b] = (X @ W^H)[r, b]
    y_oracle = x_rx @ np.conj(w_tapered).T  # (128, 64)

    # Note: A real phased-array ADC / CPI buffer uses ONE frame scale across the N_range x N_ant CPI matrix!
    def _beamform_clog8(u_bits: int, theta_bits: int, subdiv: int) -> np.ndarray:
        sx = tile.encode_clog8(x_rx, axis=None, subdiv=subdiv, u_bits=u_bits, theta_bits=theta_bits)
        sw = tile.encode_clog8(w_tapered, axis=None, subdiv=subdiv, u_bits=u_bits, theta_bits=theta_bits)
        return tile.clog8_gemm(sx, sw, conjugate_b=True)

    def _beamform_int8() -> np.ndarray:
        xr, xi, sx = quantize_int8_complex(x_rx, axis=None)
        wr, wi, sw = quantize_int8_complex(np.conj(w_tapered), axis=None)
        re_acc = xr.astype(np.int32) @ wr.astype(np.int32).T - xi.astype(np.int32) @ wi.astype(np.int32).T
        im_acc = xr.astype(np.int32) @ wi.astype(np.int32).T + xi.astype(np.int32) @ wr.astype(np.int32).T
        return (re_acc.astype(np.float64) + 1j * im_acc.astype(np.float64)) * (float(sx) * float(sw))

    def _beamform_fp8() -> np.ndarray:
        qx = quantize_fp8_e4m3_complex(x_rx, axis=None).astype(np.complex64)
        qw = quantize_fp8_e4m3_complex(np.conj(w_tapered), axis=None).astype(np.complex64).T
        return (qx @ qw).astype(np.complex128)

    def _beamform_bf16() -> np.ndarray:
        qx = quantize_bf16_complex(x_rx).astype(np.complex64)
        qw = quantize_bf16_complex(np.conj(w_tapered)).astype(np.complex64).T
        return (qx @ qw).astype(np.complex128)

    y_clog8 = _beamform_clog8(8, 8, 16)
    y_clog8_wide = _beamform_clog8(8, 8, 8)
    y_clog8_12b = _beamform_clog8(7, 5, 8)
    y_int8 = _beamform_int8()
    y_fp8 = _beamform_fp8()
    y_bf16 = _beamform_bf16()
    y_fp32 = (x_rx.astype(np.complex64) @ np.conj(w_tapered).T.astype(np.complex64)).astype(np.complex128)

    results = {}
    weak_slice_oracle = y_oracle[r_weak]
    med_slice_oracle = y_oracle[r_med]
    r_cl_mid = (15 * n_range_bins) // 128
    clutter_slice_oracle = y_oracle[r_cl_mid]

    for key, label, bits, muls, yh in [
        ("clog8_16b_fine", "CLog8 (u8, theta8, 1/16-oct)", 16, 0, y_clog8),
        ("clog8_16b_wide", "CLog8-Wide (u8, theta8, 1/8-oct)", 16, 0, y_clog8_wide),
        ("clog8_12b", "CLog8-12b (u7, theta5)", 12, 0, y_clog8_12b),
        ("int8x2", "Cartesian INT8x2", 16, 4, y_int8),
        ("fp8_e4m3x2", "Cartesian FP8-E4M3x2", 16, 4, y_fp8),
        ("bf16x2", "Cartesian BF16x2", 32, 4, y_bf16),
        ("fp32x2", "Cartesian FP32x2", 64, 4, y_fp32),
    ]:
        weak_row = yh[r_weak]
        detected_beam = int(np.argmax(np.abs(weak_row)))
        weak_peak = float(np.abs(weak_row[b_weak]))
        noise_bins = np.delete(np.abs(weak_row), [max(0, b_weak - 2), max(0, b_weak - 1), b_weak, min(n_beams - 1, b_weak + 1), min(n_beams - 1, b_weak + 2)])
        weak_sinr_db = (
            float(20.0 * math.log10(weak_peak / max(float(np.sqrt(np.mean(noise_bins**2))), 1e-30)))
            if weak_peak > 0.0
            else -100.0
        )
        # Peak sidelobe ratio on clutter bin r_cl_mid (excluding mainlobe b_clutter +/- 3)
        cl_mags = np.abs(yh[r_cl_mid])
        sl_mask = np.ones(n_beams, dtype=bool)
        sl_mask[max(0, b_clutter - 3) : min(n_beams, b_clutter + 4)] = False
        pslr_db = float(20.0 * math.log10(max(float(np.max(cl_mags[sl_mask])), 1e-30) / max(float(cl_mags[b_clutter]), 1e-30)))

        results[key] = {
            "format": label,
            "bits_per_complex": bits,
            "real_muls_per_mac": muls,
            "full_map_rel_l2": _rel_l2(yh, y_oracle),
            "medium_target_m34db_rel_l2": _rel_l2(yh[r_med], med_slice_oracle),
            "weak_target_m62db_rel_l2": _rel_l2(weak_row, weak_slice_oracle),
            "weak_target_detected_correctly": bool((detected_beam == b_weak) and (weak_peak > 0.0)),
            "weak_target_post_beam_sinr_db": weak_sinr_db,
            "clutter_peak_sidelobe_level_db": pslr_db,
        }

    return {
        "workload": "3_phased_array_rf_beamforming_gemm",
        "epistemic_tag": "SIMULATED_BITEXACT",
        "parameters": {
            "n_antennas": n_antennas,
            "n_beams": n_beams,
            "n_range_bins": n_range_bins,
            "targets_db": {"clutter": 0.0, "medium_target": -34.0, "weak_target": -62.0, "thermal_noise": -82.0},
        },
        "formats": results,
    }


# ======================================================================
# Workload 4: Polar RoPE Rotation Fidelity (1,024 to 16,384 positions)
# ======================================================================


def run_benchmark_4_polar_rope(
    *,
    head_dim: int = 128,
    positions: tuple[int, ...] = (1024, 4096, 16384),
    n_heads: int = 16,
    n_keys: int = 64,
    seed: int = 20261227,
) -> dict[str, Any]:
    """Compare Mode 2 zero-multiplier Polar RoPE vs Cartesian quantized RoPE (1,024..16,384)."""
    rng = np.random.default_rng(seed)
    tile = R3Tile(acc_frac_bits=14, default_subdiv=16, use_max_shift=True)
    n_pairs = head_dim // 2  # 64 complex pairs

    pair_idx = np.arange(n_pairs, dtype=np.float64)
    inv_freq = 10000.0 ** (-2.0 * pair_idx / float(head_dim))  # (64,)

    # Realistic heavy-tailed Transformer Q/K vectors (Qwen2.5 / Llama-3 style massive channel outliers:
    # 3 rotary pairs have 25x larger standard deviation than the remaining 61 pairs!)
    outlier_scale = np.ones(n_pairs, dtype=np.float64)
    outlier_scale[[0, 3, 11]] = 25.0

    q_real = rng.normal(0.0, 1.0, size=(n_heads, n_pairs, 2)) * outlier_scale[None, :, None]
    k_real = rng.normal(0.0, 1.0, size=(n_keys, n_pairs, 2)) * outlier_scale[None, :, None]
    q_cplx = q_real[..., 0] + 1j * q_real[..., 1]  # (H, 64)
    k_cplx = k_real[..., 0] + 1j * k_real[..., 1]  # (K, 64)

    # --- 4A. Streaming / Incremental RoPE Cache Rollout Drift up to p = 16,384 ---
    max_pos = max(positions)
    step_rot = np.exp(1j * inv_freq)  # single-step rotation e^{i * omega_m}

    # Pre-encode initial vector v0 = q_cplx
    v0_oracle = q_cplx.copy()
    v0_norm = np.abs(v0_oracle)

    # Polar RoPE on Sheet: u stays bit-identical for 16,384 steps! Phase accumulates in 16-bit phase accumulator
    # and projects to 8-bit theta8 (or accumulates directly in 8-bit theta8; we measure BOTH!)
    q_sheet_8 = tile.encode_clog8(v0_oracle, axis=-1, subdiv=16, u_bits=8, theta_bits=8)
    q_sheet_12b = tile.encode_clog8_12b(v0_oracle, axis=-1)

    # Cartesian incremental step rotation: v_t = quant(v_{t-1} * quant_trig(e^{i omega}))
    # (1) INT8x2 incremental rotation (per-head fixed scale)
    vr_i8, vi_i8, sc_i8 = quantize_int8_complex(v0_oracle, axis=-1)
    v_i8 = decode_int8_complex(vr_i8, vi_i8, sc_i8)
    cr_i8, ci_i8, sc_trig_i8 = quantize_int8_complex(step_rot, axis=None)
    rot_i8 = decode_int8_complex(cr_i8, ci_i8, sc_trig_i8)

    # (2) FP8-E4M3x2 incremental rotation
    v_fp8 = quantize_fp8_e4m3_complex(v0_oracle, axis=-1)
    rot_fp8 = quantize_fp8_e4m3_complex(step_rot, axis=None)

    # (3) BF16x2 incremental rotation
    v_bf16 = quantize_bf16_complex(v0_oracle)
    rot_bf16 = quantize_bf16_complex(step_rot)

    streaming_snapshots: dict[int, dict[str, Any]] = {}
    pos_set = set(positions)

    # Step phase increment in 32-bit NCO counter (1 integer counter per head pair -> 8-bit theta8 tap, 0 muls)
    # and 16-bit step register (showing 16-bit vs 32-bit phase accumulator over 16,384 steps)
    dtheta32 = np.rint(inv_freq * ((1 << 32) / TWO_PI)).astype(np.int64)
    theta32_init = q_sheet_8.theta.astype(np.int64) << 24
    dtheta16 = np.rint(inv_freq * (65536.0 / TWO_PI)).astype(np.int64)
    theta16_init = q_sheet_8.theta.astype(np.int64) << 8

    for p in range(1, max_pos + 1):
        with np.errstate(over="ignore", invalid="ignore"):
            # INT8 step
            prod_i8 = v_i8 * rot_i8[None, :]
            qri = np.rint(prod_i8.real / sc_i8).clip(-127, 127)
            qii = np.rint(prod_i8.imag / sc_i8).clip(-127, 127)
            v_i8 = (qri + 1j * qii) * sc_i8

            # FP8 step
            v_fp8 = quantize_fp8_e4m3_complex(v_fp8 * rot_fp8[None, :], axis=-1)

            # BF16 step
            v_bf16 = quantize_bf16_complex(v_bf16 * rot_bf16[None, :])

        if p in pos_set:
            v_ref = v0_oracle * np.exp(1j * (p * inv_freq)[None, :])
            # Polar RoPE with 32-bit NCO counter -> 8-bit CLog8 (0 muls, 1 integer phase add)
            th_p32 = (((theta32_init + p * dtheta32[None, :] + (1 << 23)) >> 24) & 0xFF).astype(np.uint8)
            polar_p32 = type(q_sheet_8)(
                u=q_sheet_8.u,
                theta=np.where(q_sheet_8.u > 0, th_p32, 0).astype(np.uint8),
                scale=q_sheet_8.scale,
                subdiv=16,
                u_bits=8,
                theta_bits=8,
            ).decode_complex()
            # Polar RoPE with 16-bit step register -> 8-bit CLog8
            th_p16 = (((theta16_init + p * dtheta16[None, :] + 128) >> 8) & 0xFF).astype(np.uint8)
            polar_p16 = type(q_sheet_8)(
                u=q_sheet_8.u,
                theta=np.where(q_sheet_8.u > 0, th_p16, 0).astype(np.uint8),
                scale=q_sheet_8.scale,
                subdiv=16,
                u_bits=8,
                theta_bits=8,
            ).decode_complex()
            v0_polar_norm = np.abs(q_sheet_8.decode_complex())

            def _norm_drift(v_est: np.ndarray, base_norm: np.ndarray) -> float:
                with np.errstate(over="ignore", invalid="ignore"):
                    av = np.abs(v_est)
                    if not np.all(np.isfinite(av)):
                        return float("inf")
                    return float(np.mean(np.abs(av - base_norm) / np.maximum(base_norm, 1e-12)))

            streaming_snapshots[p] = {
                "polar_clog8_16b": {
                    "rel_l2": _rel_l2(polar_p32, v_ref),
                    "norm_drift_rel": _norm_drift(polar_p32, v0_polar_norm),
                    "rope_muls": 0,
                },
                "polar_clog8_16b_narrow_16b_nco": {
                    "rel_l2": _rel_l2(polar_p16, v_ref),
                    "norm_drift_rel": _norm_drift(polar_p16, v0_polar_norm),
                    "rope_muls": 0,
                },
                "cartesian_int8x2": {
                    "rel_l2": _rel_l2(v_i8, v_ref),
                    "norm_drift_rel": _norm_drift(v_i8, v0_norm),
                    "rope_muls": 4,
                },
                "cartesian_fp8_e4m3x2": {
                    "rel_l2": _rel_l2(v_fp8, v_ref),
                    "norm_drift_rel": _norm_drift(v_fp8, v0_norm),
                    "rope_muls": 4,
                },
                "cartesian_bf16x2": {
                    "rel_l2": _rel_l2(v_bf16, v_ref),
                    "norm_drift_rel": _norm_drift(v_bf16, v0_norm),
                    "rope_muls": 4,
                },
            }

    # --- 4B. Direct Long-Context Attention QK^T Score & Softmax Fidelity at p_q = 16,384 ---
    p_q = max_pos
    p_k = np.linspace(0, p_q, n_keys, dtype=np.float64)  # keys spread across [0, 16384]
    ang_q = p_q * inv_freq  # (64,)
    ang_k = p_k[:, None] * inv_freq[None, :]  # (K, 64)

    q_rot_ref = q_cplx * np.exp(1j * ang_q)[None, :]  # (H, 64)
    k_rot_ref = k_cplx * np.exp(1j * ang_k)  # (K, 64)
    scores_oracle = np.real(q_rot_ref @ np.conj(k_rot_ref).T) / math.sqrt(head_dim)  # (H, K)

    def _softmax(s: np.ndarray) -> np.ndarray:
        sm = s - np.max(s, axis=-1, keepdims=True)
        e = np.exp(sm)
        return e / np.sum(e, axis=-1, keepdims=True)

    probs_oracle = _softmax(scores_oracle)

    def _kl_div(p_ref: np.ndarray, p_est: np.ndarray) -> float:
        eps = 1e-15
        return float(np.mean(np.sum(p_ref * (np.log(p_ref + eps) - np.log(p_est + eps)), axis=-1)))

    # (i) R3 Mode 2 Polar RoPE + CLog8 (0 RoPE muls + 0 QK muls!)
    k_sheet_8 = tile.encode_clog8(k_cplx, axis=-1, subdiv=16, u_bits=8, theta_bits=8)
    q_rot_polar = tile.mode2_polar_rope(q_sheet_8, ang_q[None, :])
    k_rot_polar = tile.mode2_polar_rope(k_sheet_8, ang_k)
    scores_polar_16b = np.real(tile.clog8_gemm(q_rot_polar, k_rot_polar, conjugate_b=True)) / math.sqrt(head_dim)

    # (ii) R3 Polar RoPE + CLog8-12b (u7, theta5)
    k_sheet_12b = tile.encode_clog8_12b(k_cplx, axis=-1)
    q_rot_12b = tile.mode2_polar_rope(q_sheet_12b, ang_q[None, :])
    k_rot_12b = tile.mode2_polar_rope(k_sheet_12b, ang_k)
    scores_polar_12b = np.real(tile.clog8_gemm(q_rot_12b, k_rot_12b, conjugate_b=True)) / math.sqrt(head_dim)

    # (iii) Cartesian INT8 RoPE + INT8 KV-cache QK^T (4 RoPE muls + real INT8 QK dot)
    q_rf_flat = np.stack([q_rot_ref.real, q_rot_ref.imag], axis=-1).reshape(n_heads, head_dim)
    k_rf_flat = np.stack([k_rot_ref.real, k_rot_ref.imag], axis=-1).reshape(n_keys, head_dim)
    qi8, sq8 = quantize_int8_real(q_rf_flat, axis=-1)
    ki8, sk8 = quantize_int8_real(k_rf_flat, axis=-1)
    scores_int8 = ((qi8.astype(np.int32) @ ki8.astype(np.int32).T).astype(np.float64) * (sq8 * sk8.T)) / math.sqrt(head_dim)

    # (iv) Cartesian FP8-E4M3 RoPE + FP8 KV-cache QK^T
    qfp8, sqf = quantize_fp8_e4m3_real(q_rf_flat, axis=-1)
    kfp8, skf = quantize_fp8_e4m3_real(k_rf_flat, axis=-1)
    scores_fp8 = (((qfp8 @ kfp8.T).astype(np.float64)) * (sqf * skf.T)) / math.sqrt(head_dim)

    # (v) Cartesian BF16 RoPE + BF16 KV-cache QK^T
    qbf = quantize_bf16_real(q_rf_flat)
    kbf = quantize_bf16_real(k_rf_flat)
    scores_bf16 = (qbf @ kbf.T).astype(np.float64) / math.sqrt(head_dim)

    direct_qk = {}
    for key, label, bits_pair, rope_muls, qk_muls, sc in [
        ("polar_clog8_16b", "R3 Polar RoPE + CLog8 (u8, theta8)", 16, 0, 0, scores_polar_16b),
        ("polar_clog8_12b", "R3 Polar RoPE + CLog8-12b (u7, theta5)", 12, 0, 0, scores_polar_12b),
        ("cartesian_int8x2", "Cartesian RoPE + INT8x2 KV", 16, 4, 2, scores_int8),
        ("cartesian_fp8_e4m3x2", "Cartesian RoPE + FP8-E4M3x2 KV", 16, 4, 2, scores_fp8),
        ("cartesian_bf16x2", "Cartesian RoPE + BF16x2 KV", 32, 4, 2, scores_bf16),
    ]:
        pr = _softmax(sc)
        top1_acc = float(np.mean(np.argmax(sc, axis=-1) == np.argmax(scores_oracle, axis=-1)))
        direct_qk[key] = {
            "format": label,
            "bits_per_rotary_pair": bits_pair,
            "rope_muls_per_pair": rope_muls,
            "qk_muls_per_pair": qk_muls,
            "score_rel_l2": _rel_l2(sc, scores_oracle),
            "softmax_kl_div": _kl_div(probs_oracle, pr),
            "top1_key_agreement": top1_acc,
        }

    return {
        "workload": "4_polar_rope_rotation_fidelity",
        "epistemic_tag": "SIMULATED_BITEXACT",
        "parameters": {"head_dim": head_dim, "positions": list(positions), "outlier_channel_ratio": 25.0},
        "streaming_rollout": {str(k): v for k, v in streaming_snapshots.items()},
        "direct_attention_qk_p16384": direct_qk,
    }


# ======================================================================
# Workload 5: Log-Domain Bayesian / HMM Forward Algorithm (T = 2,048)
# ======================================================================


def run_benchmark_5_log_hmm_forward(
    *,
    t_steps: int = 2048,
    n_states: int = 32,
    n_obs: int = 64,
    seed: int = 20261228,
) -> dict[str, Any]:
    """T = 2,048 Hidden Markov Model / Bayesian Forward & Viterbi benchmark."""
    rng = np.random.default_rng(seed)
    tile = R3Tile(acc_frac_bits=14, default_subdiv=16, use_max_shift=True)

    # Structured transition matrix with sticky self-loop (~0.55), local transitions (~0.15),
    # and heavy-tailed rare regime-switch transitions (~2e-4 .. 3e-3) spanning ~3.5 decades
    raw_trans = rng.lognormal(mean=-3.5, sigma=1.4, size=(n_states, n_states))
    for s in range(n_states):
        raw_trans[s, s] += 18.0
        raw_trans[s, (s + 1) % n_states] += 4.5
        raw_trans[s, (s - 1) % n_states] += 2.0
    trans = raw_trans / np.sum(raw_trans, axis=1, keepdims=True)

    # Heavy-tailed emission distribution spanning ~4 decades (dominant peaks + rare tail symbols)
    raw_emit = rng.lognormal(mean=-4.2, sigma=1.8, size=(n_states, n_obs))
    for s in range(n_states):
        raw_emit[s, (2 * s) % n_obs] += 25.0
        raw_emit[s, (2 * s + 1) % n_obs] += 12.0
    emit = raw_emit / np.sum(raw_emit, axis=1, keepdims=True)

    pi0 = np.full(n_states, 1.0 / n_states, dtype=np.float64)

    # Sample ground-truth hidden trajectory & observations over T = 2,048 steps
    true_states = np.zeros(t_steps, dtype=np.int32)
    obs_seq = np.zeros(t_steps, dtype=np.int32)
    true_states[0] = int(rng.choice(n_states, p=pi0))
    obs_seq[0] = int(rng.choice(n_obs, p=emit[true_states[0]]))
    for t in range(1, t_steps):
        true_states[t] = int(rng.choice(n_states, p=trans[true_states[t - 1]]))
        obs_seq[t] = int(rng.choice(n_obs, p=emit[true_states[t]]))
    # Inject rare regime-jump / tail-observation events to test rare-tail survival
    for t_rare in (128, 384, 640, 896, 1152, 1408, 1664, 1920):
        if t_rare < t_steps:
            rare_sym = int(np.argmin(emit[true_states[t_rare]]))
            obs_seq[t_rare] = rare_sym

    # 1. FP64 Log-Domain LSE Oracle
    ln_pi = np.log(pi0)
    ln_trans = np.log(trans)
    ln_emit = np.log(emit)
    alpha_oracle = np.empty((t_steps, n_states), dtype=np.float64)
    alpha_oracle[0] = ln_pi + ln_emit[:, obs_seq[0]]
    for t in range(1, t_steps):
        cands = alpha_oracle[t - 1][:, None] + ln_trans  # (S_prev, S_next)
        m = np.max(cands, axis=0)
        alpha_oracle[t] = m + np.log(np.sum(np.exp(cands - m[None, :]), axis=0)) + ln_emit[:, obs_seq[t]]
    m_end = float(np.max(alpha_oracle[-1]))
    ll_oracle = m_end + float(math.log(float(np.sum(np.exp(alpha_oracle[-1] - m_end)))))
    map_states_oracle = np.argmax(alpha_oracle, axis=1)

    # 2. Unscaled Linear-Domain Float Baselines (FP16, BF16, FP32, FP64) -> measure exact underflow step!
    def _run_unscaled_linear(mode_name: str) -> tuple[float, int | None]:
        def _cast(arr: np.ndarray) -> np.ndarray:
            if mode_name == "fp16":
                return np.asarray(arr, dtype=np.float16)
            if mode_name == "bf16":
                return quantize_bf16_real(arr)
            if mode_name == "fp32":
                return np.asarray(arr, dtype=np.float32)
            return np.asarray(arr, dtype=np.float64)

        acc_dtype = np.float64 if mode_name == "fp64" else np.float32
        a = _cast(pi0 * emit[:, obs_seq[0]])
        tr_d = _cast(trans)
        em_d = _cast(emit)
        underflow_step: int | None = None
        if float(np.sum(a, dtype=np.float64)) == 0.0:
            underflow_step = 0
        for t in range(1, t_steps):
            with np.errstate(under="ignore", over="ignore", invalid="ignore"):
                a = _cast(a.astype(acc_dtype) @ tr_d.astype(acc_dtype))
                a = _cast(a * em_d[:, obs_seq[t]])
            s = float(np.sum(a, dtype=np.float64))
            if s == 0.0 and underflow_step is None:
                underflow_step = t
                break
        final_s = float(np.sum(a, dtype=np.float64))
        return (math.log(final_s) if final_s > 0.0 and underflow_step is None else -float("inf")), underflow_step

    ll_lin_fp16, uf_fp16 = _run_unscaled_linear("fp16")
    ll_lin_bf16, uf_bf16 = _run_unscaled_linear("bf16")
    ll_lin_fp32, uf_fp32 = _run_unscaled_linear("fp32")
    ll_lin_fp64, uf_fp64 = _run_unscaled_linear("fp64")

    # 3. Per-step Rescaled Linear Baselines (giving INT8, FP8-E4M3, BF16 per-step division rescaling!)
    def _run_rescaled_linear(quant_prob_fn) -> tuple[float, int | None, float]:
        tr_q = quant_prob_fn(trans)
        em_q = quant_prob_fn(emit)
        pi_q = quant_prob_fn(pi0)
        a = pi_q * em_q[:, obs_seq[0]]
        z0 = float(np.sum(a))
        if z0 <= 0.0:
            return -float("inf"), 0, 0.0
        a = a / z0
        ll_acc = math.log(z0)
        states_est = np.zeros(t_steps, dtype=np.int32)
        states_est[0] = int(np.argmax(a))
        for t in range(1, t_steps):
            a_quant = quant_prob_fn(a)
            a_next = (a_quant @ tr_q) * em_q[:, obs_seq[t]]
            zt = float(np.sum(a_next))
            if zt <= 0.0 or not math.isfinite(zt):
                return -float("inf"), t, float(np.mean(states_est[:t] == map_states_oracle[:t]))
            a = a_next / zt
            ll_acc += math.log(zt)
            states_est[t] = int(np.argmax(a))
        agree = float(np.mean(states_est == map_states_oracle))
        return ll_acc, None, agree

    def _q_int8_prob(x: np.ndarray) -> np.ndarray:
        q, sc = quantize_int8_real(x, axis=-1 if x.ndim == 2 else None)
        return np.maximum(0.0, q.astype(np.float64) * sc)

    def _q_fp8_prob(x: np.ndarray) -> np.ndarray:
        q, sc = quantize_fp8_e4m3_real(x, axis=-1 if x.ndim == 2 else None)
        return np.maximum(0.0, q.astype(np.float64) * sc)

    ll_resc_int8, uf_resc_int8, ag_resc_int8 = _run_rescaled_linear(_q_int8_prob)
    ll_resc_fp8, uf_resc_fp8, ag_resc_fp8 = _run_rescaled_linear(_q_fp8_prob)
    ll_resc_bf16, uf_resc_bf16, ag_resc_bf16 = _run_rescaled_linear(lambda x: quantize_bf16_real(x).astype(np.float64))

    # 4. R3Tile Mode 2 Zero-Multiplier Log-Domain Forward & Viterbi
    log2_pi = np.log2(pi0)
    log2_trans = np.log2(trans)
    log2_emit = np.log2(emit)

    ll_r3_16, hist_r3_16 = tile.mode2_log_hmm_forward(log2_pi, log2_trans, log2_emit, obs_seq, subdiv=16)
    ag_r3_16 = float(np.mean(np.argmax(hist_r3_16, axis=1) == map_states_oracle))

    ll_r3_8, hist_r3_8 = tile.mode2_log_hmm_forward(log2_pi, log2_trans, log2_emit, obs_seq, subdiv=8)
    ag_r3_8 = float(np.mean(np.argmax(hist_r3_8, axis=1) == map_states_oracle))

    vit_r3_path, vit_r3_ll = tile.mode2_log_viterbi(log2_pi, log2_trans, log2_emit, obs_seq, subdiv=16)
    # Exact FP64 Viterbi oracle
    v_orc = ln_pi + ln_emit[:, obs_seq[0]]
    bp_orc = np.zeros((t_steps, n_states), dtype=np.int32)
    for t in range(1, t_steps):
        sc = v_orc[:, None] + ln_trans
        bp_orc[t] = np.argmax(sc, axis=0)
        v_orc = np.max(sc, axis=0) + ln_emit[:, obs_seq[t]]
    path_orc = np.zeros(t_steps, dtype=np.int32)
    path_orc[-1] = int(np.argmax(v_orc))
    for t in range(t_steps - 1, 0, -1):
        path_orc[t - 1] = bp_orc[t, path_orc[t]]
    viterbi_agreement = float(np.mean(vit_r3_path == path_orc))

    def _entry(
        label: str,
        bits: int,
        muls: int,
        divs: int,
        ll_val: float,
        uf_step: int | None,
        state_agree: float | None,
    ) -> dict[str, Any]:
        survived = uf_step is None and math.isfinite(ll_val)
        abs_err = abs(ll_val - ll_oracle) if survived else float("inf")
        rel_err = abs_err / abs(ll_oracle) if survived else float("inf")
        return {
            "format": label,
            "param_bits": bits,
            "muls_per_transition": muls,
            "rescaling_divs_per_step": divs,
            "survived_all_2048_steps": survived,
            "underflow_step": uf_step,
            "log_likelihood_nats": ll_val if survived else None,
            "abs_ll_error_nats": abs_err if survived else None,
            "rel_ll_error": rel_err if survived else None,
            "filtering_map_state_agreement": state_agree,
        }

    return {
        "workload": "5_log_domain_bayesian_hmm_forward",
        "epistemic_tag": "SIMULATED_BITEXACT",
        "parameters": {
            "t_steps": t_steps,
            "n_states": n_states,
            "n_obs": n_obs,
            "oracle_log_likelihood_nats": ll_oracle,
            "oracle_equivalent_base10_exponent": ll_oracle / math.log(10.0),
        },
        "viterbi_zero_mul_check": {
            "r3_viterbi_best_path_ll_nats": vit_r3_ll,
            "oracle_viterbi_best_path_ll_nats": float(np.max(v_orc)),
            "path_exact_state_agreement": viterbi_agreement,
        },
        "formats": {
            "r3_mode2_log8_fine": _entry("R3 Mode 2 Log8 (1/16-oct, 0 muls)", 8, 0, 0, ll_r3_16, None, ag_r3_16),
            "r3_mode2_log8_wide": _entry("R3 Mode 2 Log8-Wide (1/8-oct, 0 muls)", 8, 0, 0, ll_r3_8, None, ag_r3_8),
            "linear_fp16_unscaled": _entry("Linear FP16 (unscaled)", 16, 1, 0, ll_lin_fp16, uf_fp16, None),
            "linear_bf16_unscaled": _entry("Linear BF16 (unscaled)", 16, 1, 0, ll_lin_bf16, uf_bf16, None),
            "linear_fp32_unscaled": _entry("Linear FP32 (unscaled)", 32, 1, 0, ll_lin_fp32, uf_fp32, None),
            "linear_fp64_unscaled": _entry("Linear FP64 (unscaled)", 64, 1, 0, ll_lin_fp64, uf_fp64, None),
            "linear_int8_rescaled": _entry("Linear INT8 (per-step div rescaled)", 8, 1, 1, ll_resc_int8, uf_resc_int8, ag_resc_int8),
            "linear_fp8_e4m3_rescaled": _entry("Linear FP8-E4M3 (per-step div rescaled)", 8, 1, 1, ll_resc_fp8, uf_resc_fp8, ag_resc_fp8),
            "linear_bf16_rescaled": _entry("Linear BF16 (per-step div rescaled)", 16, 1, 1, ll_resc_bf16, uf_resc_bf16, ag_resc_bf16),
        },
    }


def run_all_benchmarks() -> dict[str, Any]:
    """Execute all 5 R3-0 numerical kill-test workloads deterministically."""
    return {
        "suite": "R3-0 Generalized Sheet | Flat Numerical Kill-Test Suite",
        "epistemic_tag": "SIMULATED_BITEXACT",
        "benchmarks": {
            "w1_complex_ssm": run_benchmark_1_complex_ssm(),
            "w2_fno_spectral": run_benchmark_2_fno_spectral_conv(),
            "w3_phased_array": run_benchmark_3_phased_array_beamforming(),
            "w4_polar_rope": run_benchmark_4_polar_rope(),
            "w5_log_hmm": run_benchmark_5_log_hmm_forward(),
        },
    }


if __name__ == "__main__":
    out = run_all_benchmarks()
    print(json.dumps(out, indent=2))
