"""Unit tests for the R3 Wave-Optics & Physically-Based Graphics Rendering Kill-Test Suite."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pytest

from experiments.r3_complex_log8.formats import TWO_PI, R3Tile
from experiments.r3_complex_log8.graphics_wave_optics import (
    REPO_ROOT,
    aces_filmic_tonemap,
    cie1931_wavelengths_to_srgb_matrix,
    evaluate_graphics_wave_optics_gates,
    pu21_like_perceptual_encode,
    run_all_graphics_wave_optics_benchmarks,
    run_benchmark_1_thin_film_interference,
    run_benchmark_2_cgh_fresnel_diffraction,
    run_benchmark_3_hdr_pbr_shading,
    run_benchmark_4_volumetric_beer_lambert,
    run_benchmark_5_negative_control_raster_zbuffer,
)


def test_thin_film_constructive_destructive_physics_and_5000lambda_coherence() -> None:
    """Verify exact Airy constructive/destructive thin-film physics, R<=1 energy bound, and 5,000-lambda phase coherence."""
    # 1. Exact textbook quarter-wave anti-reflection (AR) coating: n_film = sqrt(n_sub), normal incidence
    #    At lambda_0 = 550 nm, d = lambda_0 / (4 * n_film) -> destructive interference gives exact R(550 nm) == 0!
    #    At half-wave lambda = 275 nm (OPD = 1.0 * lambda), film is invisible -> R == ((1 - n_sub)/(1 + n_sub))^2!
    n_sub = 1.52
    n_film = math.sqrt(n_sub)
    d_nm = 550.0 / (4.0 * n_film)
    r01 = (1.0 - n_film) / (1.0 + n_film)
    r12 = (n_film - n_sub) / (n_film + n_sub)  # Note: r01 == r12 identically when n_film = sqrt(n_sub)!
    assert math.isclose(r01, r12, rel_tol=1e-12)

    for lam_nm, expected_r in [
        (550.0, 0.0),  # Quarter-wave destructive null
        (275.0, ((1.0 - n_sub) / (1.0 + n_sub)) ** 2),  # Half-wave constructive return to bare substrate
    ]:
        opd_cyc = (2.0 * n_film * d_nm) / lam_nm
        # Sum 32 Airy bounces and compare to closed-form Airy formula |(r01 + r12*e^{i*delta}) / (1 + r01*r12*e^{i*delta})|^2
        k = np.arange(32, dtype=np.float64)
        amps = np.empty(32, dtype=np.float64)
        amps[0] = r01
        amps[1:] = (1.0 - r01**2) * r12 * ((-r01 * r12) ** (k[1:] - 1.0))
        e_sum = np.sum(amps * np.exp(1j * TWO_PI * opd_cyc * k))
        delta = TWO_PI * opd_cyc
        e_airy = (r01 + r12 * np.exp(1j * delta)) / (1.0 + r01 * r12 * np.exp(1j * delta))
        assert math.isclose(abs(e_sum) ** 2, abs(e_airy) ** 2, abs_tol=1e-12)
        assert math.isclose(abs(e_sum) ** 2, expected_r, abs_tol=1e-12)

    # 2. Full Benchmark 1 energy conservation, 5,000-lambda coherence, and 16-bit comparisons
    b1 = run_benchmark_1_thin_film_interference()
    assert b1["config"]["energy_conserved_R_le_1"] is True
    assert b1["config"]["max_oracle_reflectance"] <= 1.0

    p1a = b1["part_1a_unwrapped_5000_lambda_phase"]
    assert p1a["r3_sheet_q16_8"]["real_muls_per_bounce"] == 0
    assert p1a["r3_sheet_q16_8"]["deep_opd_phase_coherence"] > 0.9999
    assert p1a["r3_sheet_q16_8"]["deep_opd_reflectance_rel_l2"] < 0.015
    # FP8, BF16, and FP16 all decohere severely across 250..5,000 wavelengths without FP32 phase wrapping
    assert p1a["fp8_e4m3"]["deep_opd_phase_coherence"] < 0.05
    assert p1a["bf16"]["deep_opd_phase_coherence"] < 0.10
    assert p1a["fp16"]["deep_opd_phase_coherence"] < 0.50

    p1b = b1["part_1b_prewrapped_phasor_superposition"]
    assert p1b["clog8_16b"]["spectral_reflectance_rel_l2"] < p1b["int8x2"]["spectral_reflectance_rel_l2"]
    assert p1b["clog8_16b"]["spectral_reflectance_rel_l2"] < p1b["fp8_e4m3x2"]["spectral_reflectance_rel_l2"]
    assert p1b["clog8_16b"]["multi_bounce_tail_k2plus_rel_l2"] < 0.6 * p1b["int8x2"]["multi_bounce_tail_k2plus_rel_l2"]

    # CIE 1931 D65 white-point calibration sanity check: flat R(lambda) = 1 -> sRGB (1, 1, 1)
    lams = np.linspace(380.0, 780.0, 41)
    M_srgb = cie1931_wavelengths_to_srgb_matrix(lams)
    white_rgb = np.ones(41) @ M_srgb
    assert np.allclose(white_rgb, np.ones(3), atol=1e-3)


def test_cgh_fresnel_diffraction_parseval_conservation_and_zero_mul_propagator() -> None:
    """Verify exact Parseval energy conservation in Angular-Spectrum Fresnel diffraction on R3."""
    b2 = run_benchmark_2_cgh_fresnel_diffraction()
    assert math.isclose(b2["config"]["oracle_parseval_conservation_ratio"], 1.0, rel_tol=1e-12)
    assert b2["config"]["spectrum_dynamic_range_full_decades"] >= 4.5

    p2a = b2["part_2a_fourier_plane_propagation"]
    r3 = p2a["clog8_16b_fine"]
    i8 = p2a["int8x2"]
    fp8 = p2a["fp8_e4m3x2"]

    # R3 propagator uses 0 multipliers, preserves Parseval energy bit-identically (< 1e-12% float IFFT rounding),
    # and beats both INT8x2 and FP8-E4M3x2 by > 9.5 dB PSNR in Fourier hologram propagation!
    assert r3["propagator_muls_per_pixel"] == 0
    assert r3["cascade_16plane_parseval_drift_pct"] < 1e-12
    assert i8["cascade_16plane_parseval_drift_pct"] > 3.0
    assert fp8["cascade_16plane_parseval_drift_pct"] > 50.0
    assert r3["single_step_intensity_psnr_db"] > i8["single_step_intensity_psnr_db"] + 12.0
    assert r3["single_step_intensity_psnr_db"] > fp8["single_step_intensity_psnr_db"] + 9.0
    assert r3["single_step_ssim"] > 0.999

    # End-to-end 0-multiplier DFT + Propagator + IDFT beats FP8x2 decisively and matches/beats INT8x2 on field & SSIM
    p2b = b2["part_2b_end_to_end_dft_prop_idft"]
    assert p2b["clog8_16b"]["total_hardware_multipliers_invoked"] == 0
    assert p2b["clog8_16b"]["field_rel_l2"] < p2b["int8x2"]["field_rel_l2"]
    assert p2b["clog8_16b"]["edge_grad_rel_l2"] < p2b["int8x2"]["edge_grad_rel_l2"]
    assert p2b["clog8_16b"]["intensity_rel_l2"] < 0.4 * p2b["fp8_e4m3x2"]["intensity_rel_l2"]


def test_hdr_pbr_logtrig_shading_and_perceptual_tonemapped_metrics() -> None:
    """Verify half-angle Schlick identity, 6-decade HDR shadow survival, and honest Q6 specular findings."""
    # Monotonicity of perceptual PU and ACES tone-mapping curves
    lum_grid = np.geomspace(1e-4, 1e5, 64)
    pu_vals = pu21_like_perceptual_encode(lum_grid)
    aces_vals = aces_filmic_tonemap(np.stack([lum_grid, lum_grid, lum_grid], axis=-1))[:, 0]
    assert np.all(np.diff(pu_vals) > 0.0)
    assert np.all(np.diff(aces_vals) >= 0.0)

    b3 = run_benchmark_3_hdr_pbr_shading()
    assert b3["config"]["oracle_dynamic_range_decades"] > 6.0
    # IEEE FP16 genuinely overflows 65,504 on intense sun specular glints!
    assert b3["config"]["fp16_specular_overflow_channels_clamped"] > 0

    fmts = b3["formats"]
    r3_w = fmts["r3_log8_wide"]
    r3_f = fmts["r3_log8_fine"]
    r3_10 = fmts["r3_hdr10_logtrig_q12"]
    i8 = fmts["int8_linear"]
    fp8 = fmts["fp8_e4m3"]
    bf16 = fmts["bf16"]
    fp16 = fmts["fp16"]

    # 8-bit R3 Log8-Wide preserves 100% of deep shadows and crushes 8-bit INT8 & FP8-E4M3 on perceptual HDR
    assert r3_w["muls_per_light_rgb"] == 0 and r3_w["sfu_pow_per_light"] == 0
    assert r3_w["shadow_nonzero_survival"] == 1.0
    assert i8["shadow_nonzero_survival"] == 0.0
    assert r3_w["pu_perceptual_jnd_rmse"] < 0.15 * fp8["pu_perceptual_jnd_rmse"]
    assert r3_w["pu_perceptual_jnd_rmse"] < 0.05 * i8["pu_perceptual_jnd_rmse"]
    assert r3_w["aces_multi_ev_psnr_db"] > fp8["aces_multi_ev_psnr_db"] + 20.0

    # Honest disclosures verified by test:
    # (a) 1/16-octave u8 clips below 4.78 decades on 6+ decade global HDR
    assert r3_f["shadow_nonzero_survival"] < 0.30
    # (b) 16-bit FP16/BF16 beat 8-bit R3 Log8-Wide, while 10-bit R3 + Q12 LogTrig257 (0 muls) beats 16-bit BF16!
    assert fp16["aces_multi_ev_psnr_db"] > r3_w["aces_multi_ev_psnr_db"]
    assert r3_10["aces_multi_ev_psnr_db"] > bf16["aces_multi_ev_psnr_db"]
    assert r3_10["pu_perceptual_jnd_rmse"] < bf16["pu_perceptual_jnd_rmse"]


def test_volumetric_beer_lambert_transmittance_1024_steps() -> None:
    """Verify 8-bit R3 Sheet-Log8 beats linear multiplicative INT8, FP8, BF16, and FP16 chains at 1,024 steps."""
    b4 = run_benchmark_4_volumetric_beer_lambert()
    s1024 = b4["suites"]["steps_1024"]["formats"]

    r3 = s1024["r3_sheet_log8"]
    i8 = s1024["int8_linear_mul"]
    fp8 = s1024["fp8_e4m3_linear_mul"]
    bf16 = s1024["bf16_linear_mul"]
    fp16 = s1024["fp16_linear_mul"]

    assert r3["muls_per_step"] == 0 and r3["sfu_exp_per_step"] == 0
    assert r3["mist_vanished_fraction"] == 0.0
    # FP8-E4M3 linear alpha-compositing loses 100% of thin mist rays; INT8 and BF16 lose > 50%!
    assert fp8["mist_vanished_fraction"] == 1.0
    assert i8["mist_vanished_fraction"] > 0.50
    assert bf16["mist_vanished_fraction"] > 0.50

    # 8-bit R3 beats ALL linear multiplicative alpha-compositing pipelines up to 16-bit (including IEEE FP16!)
    assert r3["radiance_rel_l2"] < fp16["radiance_rel_l2"]
    assert r3["radiance_rel_l2"] < 0.1 * bf16["radiance_rel_l2"]
    assert r3["radiance_rel_l2"] < 0.1 * i8["radiance_rel_l2"]
    assert r3["radiance_rel_l2"] < 0.02 * fp8["radiance_rel_l2"]
    assert r3["optical_depth_tau_rmse"] < 0.05


def test_negative_control_log8_genuinely_fails_triangle_rasterization_and_zbuffer() -> None:
    """Mandatory Negative Control: assert R3 Log8/CLog8 FAILS 1920x1080 edge equations and Z-buffering."""
    b5 = run_benchmark_5_negative_control_raster_zbuffer()
    p5a = b5["part_5a_triangle_edge_rasterization"]
    p5b = b5["part_5b_perspective_z_buffer"]

    # FP32 passes watertight 1920x1080 triangle rasterization with 0 cracks and 0 overlaps
    assert p5a["fp32_screen"]["watertight_seam_violations"] == 0
    assert p5a["fp32_screen"]["watertight_pass"] is True

    # R3 Real Log8 (both screen-space and charitable local-offset) and 16-bit CLog8 MUST FAIL watertightness!
    assert p5a["r3_log8_screen"]["watertight_pass"] is False
    assert p5a["r3_log8_screen"]["cracked_hole_pixels"] > 50000
    assert p5a["r3_log8_local_offset"]["watertight_pass"] is False
    assert p5a["r3_log8_local_offset"]["cracked_hole_pixels"] > 500
    assert p5a["r3_log8_local_offset"]["double_covered_overlap_pixels"] > 200
    assert p5a["r3_clog8_16b_local_offset"]["watertight_pass"] is False
    assert p5a["r3_clog8_16b_local_offset"]["watertight_seam_violations"] > 500

    # FP32 Reverse-Z passes perspective depth sorting (0.0% Z-fighting), while R3 Log8/u8 fails (>85% Z-fighting)!
    assert p5b["fp32_reverse_z"]["total_depth_sort_failure_pct"] == 0.0
    assert p5b["fp32_reverse_z"]["depth_buffer_pass"] is True
    assert p5b["r3_log8_ndc"]["depth_buffer_pass"] is False
    assert p5b["r3_log8_ndc"]["total_depth_sort_failure_pct"] > 95.0
    assert p5b["r3_log8_eye_z"]["depth_buffer_pass"] is False
    assert p5b["r3_log8_eye_z"]["total_depth_sort_failure_pct"] > 90.0
    assert p5b["r3_u8_16oct_eye_z"]["depth_buffer_pass"] is False
    assert p5b["r3_u8_16oct_eye_z"]["total_depth_sort_failure_pct"] > 85.0


def test_determinism_and_persisted_killtest_json_verdicts() -> None:
    """Verify end-to-end determinism and exact agreement with docs/research/R3_GRAPHICS_WAVE_OPTICS_KILLTEST.json."""
    run1 = run_all_graphics_wave_optics_benchmarks()
    run2 = run_all_graphics_wave_optics_benchmarks()
    assert json.dumps(run1, sort_keys=True) == json.dumps(run2, sort_keys=True)

    gates = run1["gates"]
    assert gates["kernel_1_thin_film_interference"]["verdict"] == "PASS"
    assert gates["kernel_2_cgh_fresnel_diffraction"]["verdict"] == "CONDITIONAL"
    assert gates["kernel_3_hdr_pbr_shading"]["verdict"] == "CONDITIONAL"
    assert gates["kernel_4_volumetric_beer_lambert"]["verdict"] == "PASS"
    assert gates["kernel_5_negative_control_raster_zbuffer"]["verdict"] == "STOP_CONFIRMED_NEGATIVE_CONTROL"

    saved_path = REPO_ROOT / "docs/research/R3_GRAPHICS_WAVE_OPTICS_KILLTEST.json"
    assert saved_path.exists(), f"Missing persisted JSON artifact at {saved_path}"
    saved = json.loads(saved_path.read_text(encoding="utf-8"))
    assert saved == run1
