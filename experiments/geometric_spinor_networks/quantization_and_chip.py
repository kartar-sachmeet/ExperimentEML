"""Quantization Stress-Tests & Strict Hardware Cost Accounting for Geometric Spinor Layers.

Evaluates finite-precision rotor/quaternion drift across the repository's exact
hardware formats:
- ``R1/R2`` Real ``Log8`` (Mode 0, bit-exact via ``experiments.r3_complex_log8.formats.R3Tile``)
- ``R2`` ``W4-Log4-Opt (g32)`` (exact 7-entry codebook from ``hardware/r2_tile/r2_4way_pnr/r2_4way_tiles.sv``)
- ``INT8`` symmetric per-row
- ``INT4 (g32)`` symmetric per-group-32
- ``FP8-E4M3`` finite OCP (max 448, matching ``pe_fp8_e4m3_core``)
- ``R3`` ``CLog8`` (``Q10`` & ``Q14``) via Cayley-Dickson pair-of-complex execution on ``R3Tile``

Hardware energy/area/bandwidth numbers are strictly grounded in verified repo JSONs
(``R2_4WAY_POST_ROUTE_SILICON.json``, ``R2_ACCUM_AND_ADDER_TREE_STUDY.json``,
``R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.json``, ``R3_COMPLEX_LM_KILLTEST.json``,
``R1_DIRECT32_LOG8_V2_B2.json``) with explicit epistemic provenance tags.
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np

from experiments.geometric_spinor_networks.rotor_layer import hamilton_left_matrix_np
from experiments.r3_complex_log8.formats import R3Tile

# Exact 7-entry Log4-Opt magnitude codebook from hardware/r2_tile/r2_4way_pnr/r2_4way_tiles.sv:L50-60
LOG4_OPT_MAG8 = np.array([0, 1, 5, 8, 11, 15, 20, 27], dtype=np.int32)
LOG4_OPT_LEVELS = np.where(
    LOG4_OPT_MAG8 == 0,
    0.0,
    2.0 ** ((1.0 - LOG4_OPT_MAG8.astype(np.float64)) / 8.0),
)


# ------------------------------------------------------------------ Exact Format Quantizers

def quantize_real_log8(x: np.ndarray, axis: int | None = -1) -> np.ndarray:
    """Bit-exact ``R1/R2`` Mode 0 Real Log8 quantize + dequantize."""
    tile = R3Tile(acc_frac_bits=14, use_max_shift=False)
    codes, scale = tile.mode0_encode_real(x, axis=axis)
    return tile.mode0_decode_real(codes, scale)


def quantize_real_w4_log4_opt_g32(x: np.ndarray, group_size: int = 32) -> np.ndarray:
    """Exact ``R2`` ``W4-Log4-Opt`` (``r2_4way_tiles.sv``) per-group-32 quantize + dequantize."""
    arr = np.asarray(x, dtype=np.float64)
    orig_shape = arr.shape
    flat = arr.reshape(-1)
    pad = (-flat.size) % group_size
    if pad:
        flat = np.pad(flat, (0, pad))
    groups = flat.reshape(-1, group_size)
    peaks = np.max(np.abs(groups), axis=1, keepdims=True)
    scales = np.where(peaks > 0.0, peaks, 1.0)
    norm = groups / scales
    sgn = np.where(norm < 0.0, -1.0, 1.0)
    mag = np.abs(norm)
    # Nearest codebook entry in LOG4_OPT_LEVELS
    idx = np.argmin(np.abs(mag[:, :, None] - LOG4_OPT_LEVELS[None, None, :]), axis=-1)
    q_mag = LOG4_OPT_LEVELS[idx]
    out = (sgn * q_mag * scales).reshape(-1)[: arr.size].reshape(orig_shape)
    return out


def quantize_real_int8(x: np.ndarray, axis: int | None = -1) -> np.ndarray:
    """Symmetric per-row INT8 ``[-127, 127]``."""
    arr = np.asarray(x, dtype=np.float64)
    if axis is None:
        peak = float(np.max(np.abs(arr)))
        scale = peak / 127.0 if peak > 0.0 else 1.0
    else:
        peak = np.max(np.abs(arr), axis=axis, keepdims=True)
        scale = np.where(peak > 0.0, peak / 127.0, 1.0)
    q = np.clip(np.rint(arr / scale), -127, 127)
    return q * scale


def quantize_real_int4_g32(x: np.ndarray, group_size: int = 32) -> np.ndarray:
    """Symmetric per-group-32 INT4 ``[-7, 7]``."""
    arr = np.asarray(x, dtype=np.float64)
    orig_shape = arr.shape
    flat = arr.reshape(-1)
    pad = (-flat.size) % group_size
    if pad:
        flat = np.pad(flat, (0, pad))
    groups = flat.reshape(-1, group_size)
    peaks = np.max(np.abs(groups), axis=1, keepdims=True)
    scales = np.where(peaks > 0.0, peaks / 7.0, 1.0)
    q = np.clip(np.rint(groups / scales), -7, 7)
    return (q * scales).reshape(-1)[: arr.size].reshape(orig_shape)


def _build_fp8_e4m3_grid() -> np.ndarray:
    """All finite positive OCP FP8-E4M3 magnitudes (max 448.0, bias 7)."""
    vals = [0.0]
    for e in range(16):
        for m in range(8):
            if e == 15 and m == 7:
                continue  # NaN excluded
            if e == 0:
                v = (2.0 ** -6) * (m / 8.0)
            else:
                v = (2.0 ** (e - 7)) * (1.0 + m / 8.0)
            if v > 0.0:
                vals.append(v)
    return np.array(sorted(set(vals)), dtype=np.float64)


_FP8_E4M3_POS = _build_fp8_e4m3_grid()
_FP8_E4M3_MAX = float(_FP8_E4M3_POS[-1])  # 448.0


def quantize_real_fp8_e4m3(x: np.ndarray, axis: int | None = -1) -> np.ndarray:
    """Finite OCP FP8-E4M3 with per-row max scaling to 448.0."""
    arr = np.asarray(x, dtype=np.float64)
    if axis is None:
        peak = float(np.max(np.abs(arr)))
        scale = peak / _FP8_E4M3_MAX if peak > 0.0 else 1.0
    else:
        peak = np.max(np.abs(arr), axis=axis, keepdims=True)
        scale = np.where(peak > 0.0, peak / _FP8_E4M3_MAX, 1.0)
    norm = arr / scale
    sgn = np.where(norm < 0.0, -1.0, 1.0)
    mag = np.abs(norm)
    idx = np.searchsorted(_FP8_E4M3_POS, mag)
    idx_hi = np.clip(idx, 0, len(_FP8_E4M3_POS) - 1)
    idx_lo = np.clip(idx - 1, 0, len(_FP8_E4M3_POS) - 1)
    v_hi = _FP8_E4M3_POS[idx_hi]
    v_lo = _FP8_E4M3_POS[idx_lo]
    chosen = np.where(np.abs(mag - v_lo) <= np.abs(mag - v_hi), v_lo, v_hi)
    return sgn * chosen * scale


# ------------------------------------------------------------------ Quaternion / Cayley-Dickson Execution Helpers

def quat_to_cayley_dickson(q: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Split quaternion ``q = (..., 4)`` into Cayley-Dickson complex pair ``(a, b) = (q0+i*q1, q2+i*q3)``."""
    return q[..., 0] + 1j * q[..., 1], q[..., 2] + 1j * q[..., 3]


def cayley_dickson_to_quat(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return np.stack([a.real, a.imag, b.real, b.imag], axis=-1)


def quat_mul_np(p: np.ndarray, q: np.ndarray) -> np.ndarray:
    p0, p1, p2, p3 = p[..., 0], p[..., 1], p[..., 2], p[..., 3]
    q0, q1, q2, q3 = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    return np.stack([
        p0 * q0 - p1 * q1 - p2 * q2 - p3 * q3,
        p0 * q1 + p1 * q0 + p2 * q3 - p3 * q2,
        p0 * q2 - p1 * q3 + p2 * q0 + p3 * q1,
        p0 * q3 + p1 * q2 - p2 * q1 + p3 * q0,
    ], axis=-1)


def quat_to_rotmat_np(q: np.ndarray) -> np.ndarray:
    """Induced 3x3 matrix ``M(q)`` for ``v -> q * v * conj(q)`` (NO re-normalization, so norm drift shows!)."""
    w, x, y, z = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    n2 = w * w + x * x + y * y + z * z
    # Exact sandwich q * (0, v) * conj(q) without dividing by ||q||^2:
    # diagonal is (w^2 + x^2 - y^2 - z^2) = n2 - 2*(y^2 + z^2)
    r00 = n2 - 2.0 * (y * y + z * z)
    r01 = 2.0 * (x * y - w * z)
    r02 = 2.0 * (x * z + w * y)
    r10 = 2.0 * (x * y + w * z)
    r11 = n2 - 2.0 * (x * x + z * z)
    r12 = 2.0 * (y * z - w * x)
    r20 = 2.0 * (x * z - w * y)
    r21 = 2.0 * (y * z + w * x)
    r22 = n2 - 2.0 * (x * x + y * y)
    row0 = np.stack([r00, r01, r02], axis=-1)
    row1 = np.stack([r10, r11, r12], axis=-1)
    row2 = np.stack([r20, r21, r22], axis=-1)
    return np.stack([row0, row1, row2], axis=-2)


def quat_linear_r3_clog8(
    Q_blocks: np.ndarray,
    X_batch: np.ndarray,
    *,
    acc_frac_bits: int = 14,
) -> np.ndarray:
    """Execute ``y_i = sum_j Q_{ij} * x_j`` on ``R3Tile`` ``CLog8`` via Cayley-Dickson pairs.

    For ``Q_{ij} = (A_{ij}, B_{ij}) in C^2`` and ``x_j = (u_j, v_j) in C^2``:
        ``(Q * x)_a = sum_j (A_{ij} u_j - B_{ij} conj(v_j))``
        ``(Q * x)_b = sum_j (A_{ij} v_j + B_{ij} conj(u_j))``
    Each output quaternion performs 2 complex dot products of length ``2 * B_in``
    using ``R3Tile.clog8_gemm`` (0 multipliers, exact ``Q10``/``Q14`` accumulation).
    """
    tile = R3Tile(acc_frac_bits=acc_frac_bits, use_max_shift=False)
    b_out, b_in, _ = Q_blocks.shape
    N = X_batch.shape[0]
    A, B = quat_to_cayley_dickson(Q_blocks)  # (b_out, b_in) complex
    U, V = quat_to_cayley_dickson(X_batch.reshape(N, b_in, 4))  # (N, b_in) complex

    # Form stacked complex matrices so each output component is ONE R3Tile complex GEMM:
    # Row_a: [A, -B] @ [U; conj(V)]^T -> shape (N, b_out)
    # Row_b: [A, +B] @ [V; conj(U)]^T -> shape (N, b_out)
    W_a = np.concatenate([A, -B], axis=1)      # (b_out, 2*b_in)
    W_b = np.concatenate([A,  B], axis=1)      # (b_out, 2*b_in)
    X_a = np.concatenate([U, np.conj(V)], axis=1)  # (N, 2*b_in)
    X_b = np.concatenate([V, np.conj(U)], axis=1)  # (N, 2*b_in)

    out_a = tile.clog8_gemm(X_a, W_a.T)  # (N, b_out)
    out_b = tile.clog8_gemm(X_b, W_b.T)  # (N, b_out)
    return cayley_dickson_to_quat(out_a, out_b).reshape(N, 4 * b_out)


# ------------------------------------------------------------------ Quantization Stress-Test Suite

def run_quantization_benchmark(seed: int = 2026) -> dict[str, Any]:
    """Measure unit-rotor norm drift, SO(3) orthogonality error, chained L-step drift,
    and 64x64 (16x16 quaternion-block) layer L2 error across all repo quantization formats.
    """
    rng = np.random.default_rng(seed)

    # 1. Sample 256 random unit Spin(3) rotors uniformly on S^3
    raw_q = rng.normal(size=(256, 4))
    unit_q = raw_q / np.linalg.norm(raw_q, axis=-1, keepdims=True)
    # Also pack into 16x16x4 for realistic group-32 quantizers
    unit_q_mat = unit_q.reshape(16, 16, 4)

    r3_q14 = R3Tile(acc_frac_bits=14, use_max_shift=False)
    r3_q10 = R3Tile(acc_frac_bits=10, use_max_shift=False)

    def _quant_rotor_clog8(q_arr: np.ndarray) -> np.ndarray:
        a, b = quat_to_cayley_dickson(q_arr)
        z = np.stack([a, b], axis=-1)
        st = r3_q14.encode_clog8(z, axis=-1, u_bits=8, theta_bits=8, subdiv=16)
        dec = st.decode_complex()
        return cayley_dickson_to_quat(dec[..., 0], dec[..., 1])

    rotor_quantizers = {
        "R2_Log8": lambda q: quantize_real_log8(q, axis=-1),
        "R2_W4_Log4_Opt_g32": lambda q: quantize_real_w4_log4_opt_g32(q, group_size=32),
        "INT8_row": lambda q: quantize_real_int8(q, axis=-1),
        "INT4_g32": lambda q: quantize_real_int4_g32(q, group_size=32),
        "FP8_E4M3": lambda q: quantize_real_fp8_e4m3(q, axis=-1),
        "R3_CLog8_16b": _quant_rotor_clog8,
    }

    rotor_metrics: dict[str, Any] = {}
    eye3 = np.eye(3, dtype=np.float64)
    v_probes = rng.normal(size=(256, 3))
    v_probes /= np.linalg.norm(v_probes, axis=-1, keepdims=True)
    M_ref = quat_to_rotmat_np(unit_q)
    v_ref = np.einsum("nij,nj->ni", M_ref, v_probes)

    for fname, qfn in rotor_quantizers.items():
        q_hat = qfn(unit_q_mat).reshape(256, 4)
        norms = np.linalg.norm(q_hat, axis=-1)
        norm_drift = np.abs(norms - 1.0)
        M_hat = quat_to_rotmat_np(q_hat)
        ortho_err = np.linalg.norm(np.einsum("nji,njk->nik", M_hat, M_hat) - eye3[None, :, :], axis=(-2, -1))
        v_hat = np.einsum("nij,nj->ni", M_hat, v_probes)
        vec_rel_err = np.linalg.norm(v_hat - v_ref, axis=-1) / np.linalg.norm(v_ref, axis=-1)

        # Renormalized rotor (only 1 rsqrt + 4 muls per rotor -> exact SO(3) orthogonality!)
        q_renorm = q_hat / np.maximum(norms[:, None], 1e-12)
        M_ren = quat_to_rotmat_np(q_renorm)
        v_ren = np.einsum("nij,nj->ni", M_ren, v_probes)
        vec_ren_err = np.linalg.norm(v_ren - v_ref, axis=-1) / np.linalg.norm(v_ref, axis=-1)

        rotor_metrics[fname] = {
            "norm_drift_mean": float(np.mean(norm_drift)),
            "norm_drift_p99": float(np.percentile(norm_drift, 99)),
            "so3_ortho_err_mean": float(np.mean(ortho_err)),
            "so3_ortho_err_p99": float(np.percentile(ortho_err, 99)),
            "single_step_vec_rel_l2_unnorm": float(np.mean(vec_rel_err)),
            "single_step_vec_rel_l2_renorm": float(np.mean(vec_ren_err)),
        }

    # 2. Chained L-step rotation drift (L = 1, 8, 32, 128): unfused vs renormalized vs fused-rotor
    chain_len = 128
    chain_q = rng.normal(size=(chain_len, 4))
    chain_q /= np.linalg.norm(chain_q, axis=-1, keepdims=True)
    v0 = np.array([0.6, -0.5, 0.6244998], dtype=np.float64)
    v0 /= np.linalg.norm(v0)

    # Exact FP64 trajectory
    r_exact_traj = [chain_q[0]]
    for t in range(1, chain_len):
        r_exact_traj.append(quat_mul_np(chain_q[t], r_exact_traj[-1]))
    v_exact_at = {L: quat_to_rotmat_np(r_exact_traj[L - 1]) @ v0 for L in (1, 8, 32, 128)}

    chain_drift: dict[str, Any] = {}
    for fname in ("R2_Log8", "R2_W4_Log4_Opt_g32", "INT8_row", "INT4_g32", "FP8_E4M3", "R3_CLog8_16b"):
        qfn = rotor_quantizers[fname]
        q_steps_q = qfn(chain_q)
        # Unfused step-by-step (no renorm)
        v_cur_unnorm = v0.copy()
        v_cur_renorm = v0.copy()
        unnorm_errs, renorm_errs, fused_errs = {}, {}, {}
        for t in range(chain_len):
            qt = q_steps_q[t]
            v_cur_unnorm = quat_to_rotmat_np(qt) @ v_cur_unnorm
            qt_ren = qt / max(float(np.linalg.norm(qt)), 1e-12)
            v_cur_renorm = quat_to_rotmat_np(qt_ren) @ v_cur_renorm
            L = t + 1
            if L in (1, 8, 32, 128):
                # Fused: pre-compose R_fused = R_L ... R_1 in FP64, quantize ONCE!
                rf_q = qfn(r_exact_traj[t][None, :])[0]
                v_fused = quat_to_rotmat_np(rf_q) @ v0
                unnorm_errs[f"L={L}"] = float(np.linalg.norm(v_cur_unnorm - v_exact_at[L]))
                renorm_errs[f"L={L}"] = float(np.linalg.norm(v_cur_renorm - v_exact_at[L]))
                fused_errs[f"L={L}"] = float(np.linalg.norm(v_fused - v_exact_at[L]))
        chain_drift[fname] = {
            "unfused_unnorm_l2": unnorm_errs,
            "unfused_renorm_l2": renorm_errs,
            "fused_single_rotor_l2": fused_errs,
        }

    # 3. Full 64x64 (16x16 quaternion blocks) QuaternionLinear layer output relative L2 error
    B_out, B_in, N_batch = 16, 16, 32
    Q_layer = rng.normal(0.0, 1.0 / math.sqrt(4 * B_in), size=(B_out, B_in, 4))
    X_layer = rng.normal(0.0, 1.0, size=(N_batch, 4 * B_in))
    W_ref = hamilton_left_matrix_np(Q_layer).transpose(0, 2, 1, 3).reshape(4 * B_out, 4 * B_in)
    Y_ref = X_layer @ W_ref.T
    y_ref_norm = float(np.linalg.norm(Y_ref))

    layer_metrics: dict[str, Any] = {}
    # Mode 0 R2 Log8 bit-exact integer GEMM (expanded Hamilton matrix on unchanged R1/R2!)
    Y_r2_log8_bitexact = r3_q14.mode0_gemm(X_layer, W_ref.T)
    layer_metrics["R2_Log8_W8A8_bitexact_gemm"] = {
        "rel_l2_err": float(np.linalg.norm(Y_r2_log8_bitexact - Y_ref) / y_ref_norm),
        "weight_format": "Log8 (8b)",
        "act_format": "Log8 (8b)",
    }

    # W4-Log4-Opt (g32 weights on packed quaternion blocks, Log8 activations)
    Q_log4 = quantize_real_w4_log4_opt_g32(Q_layer, group_size=32)
    W_log4 = hamilton_left_matrix_np(Q_log4).transpose(0, 2, 1, 3).reshape(4 * B_out, 4 * B_in)
    X_log8 = quantize_real_log8(X_layer, axis=-1)
    Y_log4 = X_log8 @ W_log4.T
    layer_metrics["R2_W4_Log4_Opt_g32_A8Log8"] = {
        "rel_l2_err": float(np.linalg.norm(Y_log4 - Y_ref) / y_ref_norm),
        "weight_format": "Log4-Opt g32 (4b)",
        "act_format": "Log8 (8b)",
    }

    # INT8 W8A8
    Q_int8 = quantize_real_int8(Q_layer.reshape(B_out, -1), axis=-1).reshape(B_out, B_in, 4)
    W_int8 = hamilton_left_matrix_np(Q_int8).transpose(0, 2, 1, 3).reshape(4 * B_out, 4 * B_in)
    X_int8 = quantize_real_int8(X_layer, axis=-1)
    layer_metrics["INT8_W8A8"] = {
        "rel_l2_err": float(np.linalg.norm(X_int8 @ W_int8.T - Y_ref) / y_ref_norm),
        "weight_format": "INT8 row (8b)",
        "act_format": "INT8 row (8b)",
    }

    # INT4-g32 W4A8
    Q_int4 = quantize_real_int4_g32(Q_layer, group_size=32)
    W_int4 = hamilton_left_matrix_np(Q_int4).transpose(0, 2, 1, 3).reshape(4 * B_out, 4 * B_in)
    layer_metrics["INT4_g32_W4A8"] = {
        "rel_l2_err": float(np.linalg.norm(X_int8 @ W_int4.T - Y_ref) / y_ref_norm),
        "weight_format": "INT4 g32 (4b)",
        "act_format": "INT8 row (8b)",
    }

    # FP8-E4M3 W8A8
    Q_fp8 = quantize_real_fp8_e4m3(Q_layer.reshape(B_out, -1), axis=-1).reshape(B_out, B_in, 4)
    W_fp8 = hamilton_left_matrix_np(Q_fp8).transpose(0, 2, 1, 3).reshape(4 * B_out, 4 * B_in)
    X_fp8 = quantize_real_fp8_e4m3(X_layer, axis=-1)
    layer_metrics["FP8_E4M3_W8A8"] = {
        "rel_l2_err": float(np.linalg.norm(X_fp8 @ W_fp8.T - Y_ref) / y_ref_norm),
        "weight_format": "FP8-E4M3 (8b)",
        "act_format": "FP8-E4M3 (8b)",
    }

    # R3 CLog8 Q14 & Q10 via Cayley-Dickson execution on R3Tile
    Y_r3_q14 = quat_linear_r3_clog8(Q_layer, X_layer, acc_frac_bits=14)
    Y_r3_q10 = quat_linear_r3_clog8(Q_layer, X_layer, acc_frac_bits=10)
    layer_metrics["R3_CLog8_Q14_CayleyDickson"] = {
        "rel_l2_err": float(np.linalg.norm(Y_r3_q14 - Y_ref) / y_ref_norm),
        "weight_format": "CLog8 16b/complex (8b/real scalar)",
        "act_format": "CLog8 16b/complex (Q14 acc)",
    }
    layer_metrics["R3_CLog8_Q10_CayleyDickson"] = {
        "rel_l2_err": float(np.linalg.norm(Y_r3_q10 - Y_ref) / y_ref_norm),
        "weight_format": "CLog8 16b/complex (8b/real scalar)",
        "act_format": "CLog8 16b/complex (Q10 acc)",
    }

    return {
        "epistemic_grade": "SIMULATED_BITEXACT_AND_QUANTIZED_FLOAT",
        "single_rotor_metrics": rotor_metrics,
        "chained_rotation_drift": chain_drift,
        "layer_64x64_rel_l2": layer_metrics,
    }


# ------------------------------------------------------------------ Strict Chip Cost Accounting

def compute_chip_cost_accounting(d_in: int = 256, d_out: int = 256) -> dict[str, Any]:
    """Full hardware cost accounting for a concrete ``d_out x d_in`` layer (default ``256 x 256``,
    i.e., ``64 x 64`` quaternion blocks = ``4,096`` blocks).

    Explicitly separates:
    - Measured post-route 45 nm Nangate45 cell energies (``MEASURED_POST_ROUTE_45NM``)
    - Measured physical AWS F2 VU47P stats (``MEASURED_PHYS_F2``)
    - Analytic layer-level scaling & proposed sign/permute overhead (``ANALYTIC_MODEL``)

    NEVER claims a compute speedup from weight tying!
    """
    assert d_in % 4 == 0 and d_out % 4 == 0
    b_in, b_out = d_in // 4, d_out // 4
    n_blocks = b_out * b_in              # 4,096 quaternion blocks
    dense_macs = d_out * d_in            # 65,536 scalar MACs
    quat_params = n_blocks * 4           # 16,384 independent scalars (0.25x dense)

    # Verified post-route 45 nm Nangate45 tile energies (pJ/MAC or pJ/CMAC)
    # Sources: R2_4WAY_POST_ROUTE_SILICON.json, R2_ACCUM_AND_ADDER_TREE_STUDY.json,
    #          R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.json
    e_r2_log8_29b_zd = 1.4618            # R2_ACCUM_AND_ADDER_TREE_STUDY.md (tile16_r2_log8_acc29)
    e_r2_log8_29b_sdf = 3.4916
    e_r2_log8_32b_sdf = 3.6243           # Shot 2 v2
    e_r2_dual_m4_sdf = 3.2590            # Shot 2 v2 (tile16_r2_dual_m4)
    e_int8_29b_sdf = 6.0755              # R2_ACCUM_AND_ADDER_TREE_STUDY.md
    e_fp8_31b_sdf = 2.9633
    e_w4_int4_sdf = 3.4665               # Shot 2 v2
    e_r3_q10_24b_zd = 3.6519             # R3-1b (per complex MAC, zero-delay VCD)
    e_r3_q14_32b_zd = 4.6775             # R3-1b (per complex MAC, zero-delay VCD)
    e_r3_reenc_zd = 3.3079               # R3-1b flat_to_sheet_reenc (per complex output conversion)
    e_sram_an_per_bit = 0.15625          # Analytic 45 nm SRAM read energy (pJ/bit, R2_ACCUM study §4.1)

    # Scale metadata bytes: FP16 (2 B) per output row for 8b, or per group-32 for 4b
    scales_row_bytes = d_out * 2
    scales_g32_dense_bytes = (dense_macs // 32) * 2
    scales_g32_quat_bytes = (quat_params // 32) * 2
    scales_r3_row_bytes = (d_out // 2) * 2  # per complex output row (b_out * 2 complex rows)

    # Activation bytes for B=1
    act_8b_bytes = d_in * 1
    act_r3_bytes = (d_in // 2) * 2  # 16b per complex activation

    # Analytic 4-way sign/permute fetch overhead (4x 8b muxes + 4 XOR sign inverters per 4-lane fetch):
    # ~0.04-0.08 pJ per MAC amortized across 16 MACs/block (explicitly labeled ANALYTIC_MODEL).
    sign_permute_overhead_pj_per_mac = 0.06

    def _entry(
        name: str,
        rtl_status: str,
        evidence_grade: str,
        train_params: int,
        deployed_weight_bytes: int,
        scale_meta_bytes: int,
        scalar_muls: int,
        scalar_adds: int,
        sign_perm_ops: int,
        sheet_flat_convs: int,
        accum_bits: str,
        cycles_16pe: int,
        compute_energy_nj: float,
        compute_energy_basis: str,
        sram_weight_read_nj: float,
        reenc_energy_nj: float,
        notes: str,
    ) -> dict[str, Any]:
        total_bytes = deployed_weight_bytes + scale_meta_bytes
        return {
            "mapping": name,
            "rtl_status": rtl_status,
            "evidence_grade": evidence_grade,
            "independent_train_params": train_params,
            "deployed_weight_bytes": deployed_weight_bytes,
            "scale_metadata_bytes": scale_meta_bytes,
            "total_deployed_bytes": total_bytes,
            "byte_ratio_vs_dense_log8": total_bytes / (dense_macs + scales_row_bytes),
            "hbm_sram_bytes_read_b1": total_bytes + act_8b_bytes if sheet_flat_convs == 0 else total_bytes + act_r3_bytes,
            "scalar_muls_or_log_adds": scalar_muls,
            "scalar_adds": scalar_adds,
            "sign_or_permute_ops": sign_perm_ops,
            "sheet_flat_reenc_conversions": sheet_flat_convs,
            "accumulator_bits": accum_bits,
            "cycles_on_16pe_tile": cycles_16pe,
            "compute_energy_nj": round(compute_energy_nj, 3),
            "compute_energy_basis": compute_energy_basis,
            "sram_weight_read_energy_nj_analytic": round(sram_weight_read_nj, 3),
            "reenc_energy_nj": round(reenc_energy_nj, 3),
            "total_modeled_energy_nj": round(compute_energy_nj + sram_weight_read_nj + reenc_energy_nj, 3),
            "notes": notes,
        }

    # Cycles on a 16-PE tile (16 real MACs/clk for R2; 8 CMACs/clk for R3 row8)
    cyc_r2 = dense_macs // 16              # 4,096 cycles
    r3_cmacs = n_blocks * 4                # 4 complex MACs per 4x4 quaternion block = 16,384 CMACs
    cyc_r3_row8 = r3_cmacs // 8            # 2,048 cycles (8 complex PEs/clk = 32 real-equiv ops/clk)

    mappings = [
        _entry(
            name="Dense Real on R2 Log8 (29b acc) [Baseline]",
            rtl_status="UNCHANGED (R1/R2 verified)",
            evidence_grade="MEASURED_POST_ROUTE_45NM (compute) + ANALYTIC_MODEL (SRAM)",
            train_params=dense_macs,
            deployed_weight_bytes=dense_macs,
            scale_meta_bytes=scales_row_bytes,
            scalar_muls=dense_macs,
            scalar_adds=dense_macs,
            sign_perm_ops=0,
            sheet_flat_convs=0,
            accum_bits="29b signed exact (D<=16,383)",
            cycles_16pe=cyc_r2,
            compute_energy_nj=(dense_macs * e_r2_log8_29b_sdf) / 1000.0,
            compute_energy_basis="45nm extracted-SDF 3.4916 pJ/MAC (0 $mul)",
            sram_weight_read_nj=(dense_macs * 8 * e_sram_an_per_bit) / 1000.0,
            reenc_energy_nj=0.0,
            notes="Verified R2 Mode 0 baseline; 0 multipliers, 0 R1 DSPs.",
        ),
        _entry(
            name="Dense Real W4-Log4-g32 on R2 Dual (4b mode) [Eq-Byte Control]",
            rtl_status="UNCHANGED (R2 Shot 2 v2 verified)",
            evidence_grade="MEASURED_POST_ROUTE_45NM (compute) + ANALYTIC_MODEL (SRAM)",
            train_params=dense_macs,
            deployed_weight_bytes=dense_macs // 2,
            scale_meta_bytes=scales_g32_dense_bytes,
            scalar_muls=dense_macs,
            scalar_adds=dense_macs,
            sign_perm_ops=0,
            sheet_flat_convs=0,
            accum_bits="32b signed (29b exact applicable)",
            cycles_16pe=cyc_r2,
            compute_energy_nj=(dense_macs * e_r2_dual_m4_sdf) / 1000.0,
            compute_energy_basis="45nm extracted-SDF 3.2590 pJ/MAC (0 $mul)",
            sram_weight_read_nj=((dense_macs // 2) * 8 * e_sram_an_per_bit) / 1000.0,
            reenc_energy_nj=0.0,
            notes="Full dense capacity at 0.56x bytes; beats W4-INT4 Booth under real SDF (-6.0%).",
        ),
        _entry(
            name="Dense Real W4-INT4-g32 Booth [Eq-Byte Incumbent]",
            rtl_status="UNCHANGED (R2 Shot 2 v2 verified)",
            evidence_grade="MEASURED_POST_ROUTE_45NM (compute) + ANALYTIC_MODEL (SRAM)",
            train_params=dense_macs,
            deployed_weight_bytes=dense_macs // 2,
            scale_meta_bytes=scales_g32_dense_bytes,
            scalar_muls=dense_macs,
            scalar_adds=dense_macs,
            sign_perm_ops=0,
            sheet_flat_convs=0,
            accum_bits="32b signed",
            cycles_16pe=cyc_r2,
            compute_energy_nj=(dense_macs * e_w4_int4_sdf) / 1000.0,
            compute_energy_basis="45nm extracted-SDF 3.4665 pJ/MAC (16x 4x8 Booth muls)",
            sram_weight_read_nj=((dense_macs // 2) * 8 * e_sram_an_per_bit) / 1000.0,
            reenc_energy_nj=0.0,
            notes="The equal-byte bar that defeated R3-2 Complex-Linear by 0.117 nats.",
        ),
        _entry(
            name="Quat-Expanded (Host-Expanded 4x4) on UNCHANGED R1/R2 Log8",
            rtl_status="UNCHANGED (0 RTL changes, runs on physical F2 & R2 today)",
            evidence_grade="MEASURED_POST_ROUTE_45NM (compute) + ANALYTIC_MODEL (SRAM)",
            train_params=quat_params,
            deployed_weight_bytes=dense_macs,  # 4x duplication in HBM/SRAM!
            scale_meta_bytes=scales_row_bytes,
            scalar_muls=dense_macs,
            scalar_adds=dense_macs,
            sign_perm_ops=0,
            sheet_flat_convs=0,
            accum_bits="29b signed exact (D<=16,383)",
            cycles_16pe=cyc_r2,
            compute_energy_nj=(dense_macs * e_r2_log8_29b_sdf) / 1000.0,
            compute_energy_basis="45nm extracted-SDF 3.4916 pJ/MAC (identical to Dense R2)",
            sram_weight_read_nj=(dense_macs * 8 * e_sram_an_per_bit) / 1000.0,
            reenc_energy_nj=0.0,
            notes="WARNING: Expanding 4 scalars -> 16 entries destroys the 4x byte win! 1.0x deployed bytes, 1.0x BW, 1.0x MACs.",
        ),
        _entry(
            name="Quat-Packed (8b Log8) on R2 + Proposed Sign/Permute Fetch Unit",
            rtl_status="NEW_RTL_NEEDED (4-way lane mux + 1-bit sign XOR per weight fetch)",
            evidence_grade="ANALYTIC_MODEL (anchored to MEASURED_POST_ROUTE_45NM R2 29b PE)",
            train_params=quat_params,
            deployed_weight_bytes=quat_params,  # 0.25x dense!
            scale_meta_bytes=scales_row_bytes,
            scalar_muls=dense_macs,             # STILL 1.0x compute MACs!
            scalar_adds=dense_macs,
            sign_perm_ops=dense_macs,           # 4-way mux + sign XOR per expanded entry
            sheet_flat_convs=0,
            accum_bits="29b signed exact (D<=16,383)",
            cycles_16pe=cyc_r2,                 # SAME cycles — NO compute speedup!
            compute_energy_nj=(dense_macs * (e_r2_log8_29b_sdf + sign_permute_overhead_pj_per_mac)) / 1000.0,
            compute_energy_basis="3.4916 pJ/MAC (45nm SDF) + 0.06 pJ/MAC analytic mux/XOR",
            sram_weight_read_nj=(quat_params * 8 * e_sram_an_per_bit) / 1000.0,  # 4x lower weight reads!
            reenc_energy_nj=0.0,
            notes="Saves 4x weight SRAM/HBM bytes & read energy ONLY via new fetch permute/sign RTL; 1.0x MACs (no compute speedup!).",
        ),
        _entry(
            name="Quat-Packed (4b Log4-g32) on R2 Dual + Proposed Sign/Permute Fetch",
            rtl_status="NEW_RTL_NEEDED (4-way lane mux + sign XOR on 4b nibbles)",
            evidence_grade="ANALYTIC_MODEL (anchored to MEASURED_POST_ROUTE_45NM R2 Dual 4b PE)",
            train_params=quat_params,
            deployed_weight_bytes=quat_params // 2,  # 0.125x dense!
            scale_meta_bytes=scales_g32_quat_bytes,
            scalar_muls=dense_macs,
            scalar_adds=dense_macs,
            sign_perm_ops=dense_macs,
            sheet_flat_convs=0,
            accum_bits="32b signed",
            cycles_16pe=cyc_r2,
            compute_energy_nj=(dense_macs * (e_r2_dual_m4_sdf + sign_permute_overhead_pj_per_mac)) / 1000.0,
            compute_energy_basis="3.2590 pJ/MAC (45nm SDF) + 0.06 pJ/MAC analytic mux/XOR",
            sram_weight_read_nj=((quat_params // 2) * 8 * e_sram_an_per_bit) / 1000.0,
            reenc_energy_nj=0.0,
            notes="Extreme 0.14x deployed bytes (8x weight compression), but high quantization risk on unit rotors unless renormalized.",
        ),
        _entry(
            name="Quat-8mult (8 mul + 28 add) on R2 [Anti-Pattern for Zero-Mul Log8]",
            rtl_status="NEW_RTL_NEEDED (deep pre-adder + post-adder + div2 network)",
            evidence_grade="ANALYTIC_MODEL (warned by MEASURED_POST_ROUTE_45NM Item 14 SDF)",
            train_params=quat_params,
            deployed_weight_bytes=quat_params,
            scale_meta_bytes=scales_row_bytes,
            scalar_muls=n_blocks * 8,           # 32,768 (0.5x muls)
            scalar_adds=n_blocks * 28,          # 114,688 (2.33x adds vs naive 12/block; 1.75x vs dense!)
            sign_perm_ops=n_blocks * 4,         # 4 div2 right-shifts per block
            sheet_flat_convs=0,
            accum_bits=">=31b signed (pre-add bit growth + div2)",
            cycles_16pe=cyc_r2 // 2,            # Half product count ONLY if pre/post adders don't stall
            compute_energy_nj=((n_blocks * 8) * e_r2_log8_29b_sdf * 1.45) / 1000.0,
            compute_energy_basis="ANALYTIC warning: pre/post adders break pure Log8 Sheet (requires Flat adds + re-encode or multiplier!)",
            sram_weight_read_nj=(quat_params * 8 * e_sram_an_per_bit) / 1000.0,
            reenc_energy_nj=0.0,
            notes="CRITICAL: quat_8mult adds inputs BEFORE multiplying -> breaks Log8 encoding (you cannot add Log8 codes without decoding to Flat & re-encoding!). Wins in ZK/R1CS/FHE/32b DSP, NOT Log8 silicon!",
        ),
        _entry(
            name="Quat-CayleyDickson on R3 CLog8 Q14/32b (with flat_to_sheet_reenc)",
            rtl_status="SCHEDULE_CHANGE (uses existing R3 conj_en; needs Cayley-Dickson sequencer + reenc)",
            evidence_grade="MEASURED_POST_ROUTE_45NM_ZD (R3-1b zero-delay, NO SDF yet) + ANALYTIC_MODEL (SRAM)",
            train_params=quat_params,
            deployed_weight_bytes=quat_params * 1,  # 16,384 real scalars = 8,192 complex CLog8 * 2B = 16,384 B
            scale_meta_bytes=scales_r3_row_bytes,
            scalar_muls=r3_cmacs,               # 16,384 CMACs (65,536 real-equiv ops)
            scalar_adds=r3_cmacs * 2,
            sign_perm_ops=r3_cmacs // 2,        # conj_en on half the Cayley-Dickson terms (free 1-bit pin!)
            sheet_flat_convs=d_out // 2,        # 128 complex outputs re-encoded to Sheet for next layer
            accum_bits="32b signed (Q14, 4.2-dec)",
            cycles_16pe=cyc_r3_row8,
            compute_energy_nj=(r3_cmacs * e_r3_q14_32b_zd) / 1000.0,
            compute_energy_basis="45nm ZERO-DELAY 4.6775 pJ/CMAC (R3-1b; SDF not yet run — do NOT compare raw against R2 SDF!)",
            sram_weight_read_nj=(quat_params * 8 * e_sram_an_per_bit) / 1000.0,
            reenc_energy_nj=((d_out // 2) * e_r3_reenc_zd) / 1000.0,
            notes="R3-1b ZD energy: 76.64 nJ compute + 0.42 nJ reenc (amortized at K=128) + +0.0022..0.0032 nats RTL reenc drift. Compare apples-to-apples ZD vs R2 Log8 29b ZD (95.80 nJ).",
        ),
    ]

    # Explicit apples-to-apples ZD comparison note (R2 29b ZD vs R3 Q14 ZD)
    r2_zd_compute_nj = (dense_macs * e_r2_log8_29b_zd) / 1000.0
    r3_q14_zd_compute_nj = (r3_cmacs * e_r3_q14_32b_zd) / 1000.0
    r3_q10_zd_compute_nj = (r3_cmacs * e_r3_q10_24b_zd) / 1000.0
    r3_reenc_total_nj = ((d_out // 2) * e_r3_reenc_zd) / 1000.0

    # Unsupported hardware operations summary
    unsupported_matrix = {
        "R1_F2_VU47P_unchanged": [
            "Native packed 4-scalar -> 4x4 Hamilton expansion (requires host-side 4x expansion)",
            "Native arbitrary Cl(p,q,r) multivector geometric product",
            "On-chip Spin(3) bivector exp/sin/cos rotor synthesis or unit-norm rsqrt per block",
            "Polar Sheet addition without Flat decode",
        ],
        "R2_45nm_Real_Log8_unchanged": [
            "Packed quaternion weight fetch without 4-way sign/permute mux",
            "Pre-multiply additions required by quat_8mult (cannot add in log-domain without Flat decode + re-encode)",
            "Relativistic Cl(1,3) indefinite metric signature handling without explicit sign masks",
        ],
        "R3_45nm_CLog8_unchanged": [
            "Full 4-component non-abelian Spin(3) state multiplication in one PE without Cayley-Dickson 2-pass scheduling",
            "Un-converted Sheet addition (every sum forces Sheet->Flat, and next layer forces Flat->Sheet at 3.308 pJ/conv + 0.0022-0.0032 nats)",
            "Short-dot (K=1..2) per-rotor sandwiches: 3.308 pJ/conv re-encode adds +35-45% energy penalty!",
            "Relativistic Cl(1,3) hyperbolic boosts (cosh/sinh indefinite metric) without Mode 0/real split",
        ],
    }

    return {
        "layer_shape": {"d_in": d_in, "d_out": d_out, "quat_blocks": f"{b_out}x{b_in}"},
        "apples_to_apples_zd_check_nj": {
            "r2_log8_29b_zd_compute_nj": round(r2_zd_compute_nj, 3),
            "r3_q14_32b_zd_compute_plus_reenc_nj": round(r3_q14_zd_compute_nj + r3_reenc_total_nj, 3),
            "r3_q10_24b_zd_compute_plus_reenc_nj": round(r3_q10_zd_compute_nj + r3_reenc_total_nj, 3),
            "caveat": "R3-1b power is zero-delay VCD only; R2 Shot 2 v2 / Item 13 also has extracted-SDF (2.39x glitch mult on R2 29b). Never compare R3 ZD directly against R2 SDF!",
        },
        "mappings": mappings,
        "unsupported_by_target": unsupported_matrix,
    }
