"""Unit tests for Milestone R3-0 Generalized ``Sheet | Flat`` Zero-Multiplier Architecture."""

from __future__ import annotations

import copy
import json
import math
from pathlib import Path

import numpy as np
import pytest

from experiments.r3_complex_log8.benchmarks import (
    run_benchmark_1_complex_ssm,
    run_benchmark_2_fno_spectral_conv,
    run_benchmark_3_phased_array_beamforming,
    run_benchmark_4_polar_rope,
    run_benchmark_5_log_hmm_forward,
)
from experiments.r3_complex_log8.formats import (
    TWO_PI,
    QuarterWaveExp2LUT,
    R3Tile,
    quantize_bf16_complex,
    quantize_fp8_e4m3_complex,
    quantize_int8_complex,
)
from experiments.r3_complex_log8.hardware_compare import (
    REPO_ROOT,
    compute_complex_pe_lut_vs_multiplier_breakdown,
    evaluate_r3_0_kill_test_gates,
    load_verified_anchors,
)

# Exact 8-entry Q14 coefficient ROM from hardware/r1_local/pe.sv lines 40-49
R1_PE_SV_COEFFS = [16384, 15024, 13777, 12634, 11585, 10624, 9742, 8933]


def _pe_sv_log8_oracle(x_byte: int, w_byte: int) -> int:
    """Bit-exact transcription of ``module log8`` in ``hardware/r1_local/pe.sv``."""
    xm, wm = x_byte & 0x7F, w_byte & 0x7F
    if xm == 0 or wm == 0:
        return 0
    k = xm + wm - 2
    coeff = R1_PE_SV_COEFFS[k & 0x07]
    shift = (k >> 3) & 0x1F
    mag = coeff >> shift
    neg = ((x_byte >> 7) & 1) ^ ((w_byte >> 7) & 1)
    return -mag if neg else mag


@pytest.mark.parametrize("lut_arch", ["joint_2d", "decomposed_logtrig"])
def test_mode0_real_log8_bit_exact_with_r1_pe_sv(lut_arch: str) -> None:
    """Mode 0 on R3Tile must match hardware/r1_local/pe.sv bit-for-bit across both LUT designs."""
    tile = R3Tile(acc_frac_bits=14, lut_arch=lut_arch)

    # Check exact 8-entry pe.sv coeff table at theta = 0
    k_vec = np.arange(8, dtype=np.int32)
    re_terms, im_terms = tile.lut.decode_polar_terms(
        k_vec, np.zeros(8, dtype=np.int32), np.ones(8, dtype=bool), subdiv=8
    )
    assert re_terms.tolist() == R1_PE_SV_COEFFS
    assert np.all(im_terms == 0)

    # Sample 512 byte pairs including zero sentinels (0x00, 0x80), max codes (0x7F, 0xFF), and random values
    rng = np.random.default_rng(12345)
    special = np.array([0x00, 0x01, 0x02, 0x08, 0x3F, 0x7F, 0x80, 0x81, 0x89, 0xBF, 0xFF], dtype=np.uint8)
    grid_x, grid_w = np.meshgrid(special, special, indexing="ij")
    rand_x = rng.integers(0, 256, size=391, dtype=np.uint8)
    rand_w = rng.integers(0, 256, size=391, dtype=np.uint8)
    xs = np.concatenate([grid_x.ravel(), rand_x])
    ws = np.concatenate([grid_w.ravel(), rand_w])

    # Single-element dots and full-vector dot
    expected_terms = np.array([_pe_sv_log8_oracle(int(x), int(w)) for x, w in zip(xs, ws)], dtype=np.int64)
    got_single = tile.mode0_pe_mac_int(xs[:, None], ws[:, None])
    assert np.array_equal(got_single, expected_terms)
    assert int(tile.mode0_pe_mac_int(xs, ws)) == int(np.sum(expected_terms))


@pytest.mark.parametrize("acc_bits", [10, 14])
@pytest.mark.parametrize("lut_arch", ["joint_2d", "decomposed_logtrig"])
def test_quarter_wave_and_octant_lut_symmetries(acc_bits: int, lut_arch: str) -> None:
    """Verify exact 4-quadrant & 8-octant symmetries across all 16 x 256 (frac, theta) states."""
    lut = QuarterWaveExp2LUT(acc_frac_bits=acc_bits, lut_arch=lut_arch)
    q_one = 1 << acc_bits

    thetas = np.arange(256, dtype=np.int32)
    nz = np.ones(256, dtype=bool)

    for f in range(16):
        k = np.full(256, f, dtype=np.int32)
        re, im = lut.decode_polar_terms(k, thetas, nz, subdiv=16)

        # 1. Exact cardinal axes (0, pi/2, pi, 3*pi/2)
        c0 = re[0]
        assert c0 > 0 and im[0] == 0
        assert re[64] == 0 and im[64] == c0
        assert re[128] == -c0 and im[128] == 0
        assert re[192] == 0 and im[192] == -c0
        if f == 0:
            assert c0 == q_one

        # 2. Exact half-turn symmetry: exp(i*(theta + pi)) == -exp(i*theta)
        re_pi, im_pi = lut.decode_polar_terms(k, (thetas + 128) & 0xFF, nz, subdiv=16)
        assert np.array_equal(re_pi, -re)
        assert np.array_equal(im_pi, -im)

        # 3. Exact conjugation symmetry: exp(-i*theta) == conj(exp(i*theta))
        re_conj, im_conj = lut.decode_polar_terms(k, (-thetas) & 0xFF, nz, subdiv=16)
        assert np.array_equal(re_conj, re)
        assert np.array_equal(im_conj, -im)

        # 4. Exact octant reflection symmetry: exp(i*(pi/2 - theta)) swaps Re and Im
        re_sw, im_sw = lut.decode_polar_terms(k, (64 - thetas) & 0xFF, nz, subdiv=16)
        assert np.array_equal(re_sw, im)
        assert np.array_equal(im_sw, re)

    # Verify decomposed_logtrig closely matches joint_2d across all 16 x 256 states (< 0.4% RMS)
    if lut_arch == "decomposed_logtrig":
        lut_2d = QuarterWaveExp2LUT(acc_frac_bits=acc_bits, lut_arch="joint_2d")
        f_grid, th_grid = np.meshgrid(np.arange(16), np.arange(256), indexing="ij")
        nz_grid = np.ones_like(f_grid, dtype=bool)
        r1, i1 = lut.decode_polar_terms(f_grid, th_grid, nz_grid, subdiv=16)
        r2, i2 = lut_2d.decode_polar_terms(f_grid, th_grid, nz_grid, subdiv=16)
        z1 = (r1 + 1j * i1).astype(np.complex128)
        z2 = (r2 + 1j * i2).astype(np.complex128)
        rel_diff = np.linalg.norm(z1 - z2) / np.linalg.norm(z2)
        assert rel_diff < 0.004


def test_sheet_mul_floor_tracking_and_common_factor_lse_branch_cut_fix() -> None:
    """Verify zero-multiplier Sheet algebra, floor carries, deep non-underflow, and sheet preservation."""
    tile = R3Tile(acc_frac_bits=14, default_subdiv=16, use_max_shift=True)

    # 1. Multi-sheet floor carry tracking: angle 1.75*pi (floor +1) * angle 1.75*pi (floor +1) -> 3.5*pi
    ang_a = np.array([1.75 * math.pi, 4.5 * math.pi])
    ang_b = np.array([1.75 * math.pi, 2.25 * math.pi])
    za = np.array([0.75, 0.5]) * np.exp(1j * ang_a)
    zb = np.array([0.5, 0.25]) * np.exp(1j * ang_b)

    sa = tile.encode_clog8(za, unwrapped_theta=ang_a)
    sb = tile.encode_clog8(zb, unwrapped_theta=ang_b)
    k_steps, th8, nz, sc, fl_sum = tile.sheet_mul(sa, sb, track_floor=True)
    assert fl_sum is not None
    total_phase = (TWO_PI / 256.0) * th8.astype(np.float64) + TWO_PI * fl_sum.astype(np.float64)
    assert np.allclose(total_phase, ang_a + ang_b, atol=TWO_PI / 128.0)

    # 2. Deep attenuation non-underflow with max-shift LSE: k = 400 -> 2^{-25} (~3e-8), far below Q14 (2^{-14})
    deep_k = np.array([[400, 416]], dtype=np.int32)  # 2^-25 and 2^-26
    deep_th = np.array([[0, 0]], dtype=np.int32)
    deep_nz = np.ones_like(deep_k, dtype=bool)

    # Without max-shift, Q14 shifts right by 25 bits -> underflows to 0!
    acc_no_shift, _, _, _, _ = tile.sheet_sum_to_flat(deep_k, deep_th, deep_nz, subdiv=16, use_max_shift=False)
    assert int(acc_no_shift[0]) == 0

    # With R3 common-factor max-shift, dominant term lands at Q14 full scale (16384 + 8192 = 24576)!
    acc_shifted, _, k_min, _, _ = tile.sheet_sum_to_flat(deep_k, deep_th, deep_nz, subdiv=16, use_max_shift=True)
    assert int(k_min[0]) == 400
    assert int(acc_shifted[0]) == 16384 + 8192
    z_rec = tile.reconstruct_flat_complex(acc_shifted, np.zeros_like(acc_shifted), k_min, np.zeros_like(k_min), subdiv=16)
    expected_deep = 2.0**-25 + 2.0**-26
    assert math.isclose(float(z_rec[0].real), expected_deep, rel_tol=1e-6)

    # 3. Common-factor branch-cut fix (law_63 / law_114 family: exp(w0) - exp(w0 - 1 octave) on floor K = +2)
    # Common phase = 2*pi*2 + 0.75*pi = 4.75*pi (floor +2). Subtracting 0.5*exp(w0) has phase +pi relative to w0.
    k_pair = np.array([0, 16], dtype=np.int32)  # 1.0 and 0.5
    th_base = 96  # 0.75 * pi
    th_pair = np.array([th_base, (th_base + 128) & 0xFF], dtype=np.int32)
    fl_pair = np.array([2, 2], dtype=np.int32)  # floor K = +2
    log2_mag, unwrapped_ph = tile.flat_to_sheet_lse(
        k_pair, th_pair, np.ones(2, dtype=bool), subdiv=16, axis=0, floor_k=fl_pair
    )
    # 1.0 - 0.5 = 0.5 -> log2_mag = -1.0, and unwrapped phase stays at 4.75*pi on floor +2 (NOT wrapped to 0.75*pi!)
    assert math.isclose(float(log2_mag), -1.0, abs_tol=1e-4)
    assert math.isclose(float(unwrapped_ph), 2 * TWO_PI + 0.75 * math.pi, abs_tol=1e-4)


def test_mode2_polar_rope_and_riemann_sheet_transcendentals() -> None:
    """Verify exact 0-drift Polar RoPE rotation and Riemann-sheet-aware Mode 2 unary ops."""
    tile = R3Tile(acc_frac_bits=14, default_subdiv=16)
    rng = np.random.default_rng(77)
    z = (rng.normal(size=(4, 16)) + 1j * rng.normal(size=(4, 16))) * 3.0
    s0 = tile.encode_clog8(z, axis=-1)
    mag0 = np.abs(s0.decode_complex())

    # Rotate by 17 arbitrary angles sequentially: u must remain bit-identical!
    s_cur = s0
    for step in range(17):
        angles = rng.uniform(0.0, TWO_PI, size=(4, 16))
        s_cur = tile.mode2_polar_rope(s_cur, angles)
    assert np.array_equal(s_cur.u, s0.u)
    assert np.allclose(np.abs(s_cur.decode_complex()), mag0, rtol=1e-14, atol=1e-14)

    # Mode 2 Riemann-sheet-aware sqrt:
    # +1 on floor 0 (u=0, th=0, K=0) -> sqrt = +1 (th=0, K=0)
    # +1 on floor 1 (u=0, th=0, K=1, i.e. e^{2*pi*i}) -> sqrt = -1 (th=128, K=0, i.e. e^{pi*i})!
    u_in = np.array([0, 0, -32], dtype=np.int64)  # 1.0, 1.0, 2^{-2} (in 1/16 oct)
    th_in = np.array([0, 0, 64], dtype=np.int64)  # 0, 0, pi/2
    fl_in = np.array([0, 1, 0], dtype=np.int64)   # floor 0, floor 1, floor 0

    u_sq, th_sq, fl_sq = tile.mode2_sheet_unary(u_in, th_in, "sqrt", floor_k=fl_in)
    assert u_sq.tolist() == [0, 0, -16]  # sqrt(2^-2) = 2^-1
    assert th_sq.tolist() == [0, 128, 32]  # 0 -> 0 (+1), 2*pi -> pi (-1), pi/2 -> pi/4
    assert fl_sq.tolist() == [0, 0, 0]

    # Mode 2 rsqrt and inv
    u_rsq, th_rsq, fl_rsq = tile.mode2_sheet_unary(np.array([32]), np.array([64]), "rsqrt")
    assert int(u_rsq[0]) == -16 and int(th_rsq[0]) == 224 and int(fl_rsq[0]) == -1


def test_mode2_log_hmm_non_underflow() -> None:
    """Verify Mode 2 HMM forward & Viterbi survive where unscaled FP16/FP32 underflow to 0."""
    res = run_benchmark_5_log_hmm_forward(t_steps=512, n_states=16, n_obs=32, seed=99)
    fmts = res["formats"]
    assert fmts["r3_mode2_log8_fine"]["survived_all_2048_steps"] is True
    assert fmts["r3_mode2_log8_fine"]["rel_ll_error"] < 0.005
    assert fmts["linear_fp16_unscaled"]["survived_all_2048_steps"] is False
    assert fmts["linear_fp32_unscaled"]["survived_all_2048_steps"] is False
    assert res["viterbi_zero_mul_check"]["path_exact_state_agreement"] > 0.98


def test_benchmarks_determinism_and_kill_test_gate_logic() -> None:
    """Verify deterministic benchmark execution, real Nangate45 JSON anchors, and honest gate verdicts."""
    b1_a = run_benchmark_1_complex_ssm(t_horizon=1024, n_modes=8, seed=11)
    b1_b = run_benchmark_1_complex_ssm(t_horizon=1024, n_modes=8, seed=11)
    assert b1_a == b1_b

    b2 = run_benchmark_2_fno_spectral_conv(grid_n=32, k_modes=12, c_in=4, c_out=4, seed=22)
    b3 = run_benchmark_3_phased_array_beamforming(n_antennas=32, n_beams=32, n_range_bins=64, seed=33)
    b4 = run_benchmark_4_polar_rope(head_dim=64, positions=(256, 1024), n_heads=4, n_keys=16, seed=44)
    b5 = run_benchmark_5_log_hmm_forward(t_steps=256, n_states=16, n_obs=32, seed=55)

    # Verify Nangate45 physical anchor loading and LUT vs 4-multiplier breakdown
    anchors = load_verified_anchors()
    assert anchors["r2_post_route_tile"]["fmax_MHz"] == pytest.approx(159.19)
    assert anchors["r2_post_route_tile"]["inferred_mul_macc"] == 0
    assert anchors["r2_post_route_tile"]["drc_violations"] == 0

    pe_bk = compute_complex_pe_lut_vs_multiplier_breakdown(anchors)
    cmp_pe = pe_bk["single_complex_pe_comparison_nangate45"]
    # Naive 2D LUT must be caught as < 2.0x savings, while Factored Log-Trig Q10 exceeds 2.0x
    assert cmp_pe["r3_naive_2d_lut_q14_32b_rejected"]["area_advantage_vs_int8x2_32b"] < 1.5
    assert cmp_pe["r3_unified_factored_q10_24b"]["area_advantage_vs_int8x2_24b"] >= 2.0

    # Verify saved artifact docs/research/R3_GENERALIZED_ARCHITECTURE.json if present
    artifact_path = REPO_ROOT / "docs/research/R3_GENERALIZED_ARCHITECTURE.json"
    if artifact_path.exists():
        saved = json.loads(artifact_path.read_text(encoding="utf-8"))
        verdicts = saved["r3_0_kill_test_gate"]["workload_verdicts"]
        assert verdicts["w1_complex_ssm_lru"]["verdict"] == "PASS"
        assert verdicts["w2_2d_fft_fno_spectral"]["verdict"] == "PASS"
        assert verdicts["w3_phased_array_beamforming"]["verdict"] == "PASS"
        # Workload 4 must honestly report CONDITIONAL because INT8x2 wins static outlier QK^T L2
        assert verdicts["w4_polar_rope_attention"]["verdict"] == "CONDITIONAL"
        assert verdicts["w4_polar_rope_attention"]["direct_qk_loss_vs_int8x2_on_outliers"] > 1.0
        assert verdicts["w5_log_domain_bayesian_hmm"]["verdict"] == "PASS"

    # Falsification test on gate logic: if CLog8 fails to beat INT8x2 on FNO, gate must flip to STOP!
    synthetic_bench = {
        "benchmarks": {
            "w1_complex_ssm": b1_a,
            "w2_fno_spectral": b2,
            "w3_phased_array": b3,
            "w4_polar_rope": b4,
            "w5_log_hmm": b5,
        }
    }
    degraded = copy.deepcopy(synthetic_bench)
    degraded["benchmarks"]["w2_fno_spectral"]["formats"]["clog8_16b_fine"]["gradient_vorticity_rel_l2"] = 0.50
    degraded_eval = evaluate_r3_0_kill_test_gates(degraded, pe_bk)
    assert degraded_eval["workload_verdicts"]["w2_2d_fft_fno_spectral"]["verdict"] == "STOP"
    assert degraded_eval["overall_r3_0_gate_verdict"] == "STOP_DO_NOT_PROCEED_TO_RTL"

    # Also test baseline quantizer round-trips
    z_probe = np.array([1.0 + 0.5j, -0.25 - 0.125j, 0.0 + 0.0j])
    assert quantize_fp8_e4m3_complex(z_probe).shape == (3,)
    assert quantize_bf16_complex(z_probe).shape == (3,)
    qr, qi, _ = quantize_int8_complex(z_probe)
    assert qr.shape == (3,) and qi.shape == (3,)
