"""Regression tests for R2 Chip Next Shots (Shot 1 Log4, Shot 2 8-Run PnR, Shot 3 F2 B=4 Prep, Shot 4 TT Bring-Up & IHP SRAM)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_shot1_w4_log4_killtest_pass() -> None:
    p = ROOT / "docs" / "research" / "R2_LOG4_KILLTEST.json"
    assert p.exists()
    d = json.loads(p.read_text())
    assert d["spend_usd"] == 0.0
    assert d["verdict"] == "PURSUE_R2_LOG4_SILICON_AND_7B_EVAL"
    assert d["gate"]["pass"] is True
    ptq = d["suite_b_summary_ptq"]
    # Zero-multiplier Log4-Opt and wire-shift Log4-step4 both beat INT4-g32 and FP4-E2M1-g32
    assert ptq["W4_Log4_opt_g32_A8_Log8"]["mean_delta_vs_bf16"] < ptq["W4_INT4_g32_A8_INT8"]["mean_delta_vs_bf16"]
    assert ptq["W4_Log4_opt_g32_A8_Log8"]["mean_delta_vs_bf16"] < ptq["W4_FP4E2M1_g32_A8_FP8"]["mean_delta_vs_bf16"]
    assert ptq["W4_Log4_step4_g32_A8_Log8"]["mean_delta_vs_bf16"] < ptq["W4_INT4_g32_A8_INT8"]["mean_delta_vs_bf16"]
    assert ptq["W4_Log4_opt_g64_A8_Log8"]["mean_delta_vs_bf16"] < 0.0015


def test_shot2_r2_8run_post_route_silicon() -> None:
    p = ROOT / "docs" / "research" / "R2_4WAY_POST_ROUTE_SILICON.json"
    assert p.exists()
    d = json.loads(p.read_text())
    assert d["spend_usd"] == 0.0
    designs = d["designs"]
    assert len(designs) == 8
    for name, m in designs.items():
        assert m["drc"] == 0, f"{name} had DRC violations"
        assert m["gl_parity"] == "EXACT", f"{name} failed post-route gate parity"
        assert m["unannotated_pins"] == 0, f"{name} had unannotated VCD pins"
    # R2 Log8 (0 multipliers) beats steelmanned INT8 Booth on area, Fmax, and energy
    l8 = designs["tile16_r2_log8"]
    i8 = designs["tile16_int8_booth"]
    f8 = designs["tile16_fp8_e4m3"]
    l4 = designs["tile16_r2_log4_step4"]
    assert l8["multipliers"] == 0 and l4["multipliers"] == 0
    assert l8["area_um2"] < i8["area_um2"]
    assert l8["energy_pj_per_mac"] < i8["energy_pj_per_mac"]
    assert l8["fmax_mhz"] > f8["fmax_mhz"]
    # Audited v2: FP8 without -booth beats zero-delay R2 Log8, while Claude glitch-aware flips R2 Log8 ahead
    gl = d["claude_approx_glitch_pj_per_mac"]
    assert gl["tile16_r2_log8"] < gl["tile16_int8_booth"] * 0.72
    assert gl["tile16_r2_log8"] < gl["tile16_fp8_e4m3"]
    # Dual tile area <= pure Log8 (synthesis heuristic variance, 5-10% Fmax drop disclosed)
    assert designs["tile16_r2_dual_m4"]["area_um2"] <= l8["area_um2"]


def test_shot4_tt_ihp27a_bringup_protocol() -> None:
    host_dir = str(ROOT / "hardware" / "tt_r1_log8_reuse" / "host")
    if host_dir not in sys.path:
        sys.path.insert(0, host_dir)
    import rp2040_ihp27a_bringup as bringup

    w = (0x01, 0x09, 0x81, 0x11, 0x01, 0x05, 0x89, 0x02)
    a = (0x01, 0x05, 0x83, 0x09)
    seq = bringup.build_selftest_sequence(w, a)
    # Exact RTL opcodes: 1 reset + 8 load (0x03) + 1 swap (0x09) + 1 clear (0x01) + 4 act (0x02) + 2 flush/latch + 8 read
    assert len(seq) == 25
    assert seq[0] == (0, 0, 0)
    assert all(uio == 0x03 for _, uio, _ in seq[1:9])
    assert seq[9] == (0, 0x09, 1)
    assert seq[10] == (0, 0x01, 1)
    assert all(uio == 0x02 for _, uio, _ in seq[11:15])
    assert seq[15] == (0, 0x00, 1)
    assert seq[16] == (0, 0x08, 1)
    assert [uio for _, uio, _ in seq[17:]] == [0x04, 0x05, 0x06, 0x07, 0x14, 0x15, 0x16, 0x17]
    # Exact Q14 golden math
    exp0 = sum(bringup._pe_term(x, y) for x, y in zip(a, w[:4]))
    exp1 = sum(bringup._pe_term(x, y) for x, y in zip(a, w[4:]))
    assert (exp0, exp1) == (38001, 38976)
    # Fixed repeating 5-cycle active MAC power window (1x start 0x01 + 4x issue 0x02)
    win = bringup.build_active_power_window(a)
    assert len(win) == 5 and win[0] == (0, 0x01, 1) and all(u == 0x02 for _, u, _ in win[1:])


def test_shot3_f2_b4_files_present() -> None:
    quad = (ROOT / "hardware" / "r1_system" / "quad.sv").read_text()
    assert "KV_CAP=32768" in quad
    assert "KV_CAP > 37449" in quad
    assert (ROOT / "hardware" / "r1_f2" / "log8" / "verify_b4_prep.sh").exists()
    ov = (ROOT / "hardware" / "r1_f2" / "overlay.py").read_text()
    assert "if batch not in (1, 2, 4):" in ov
    atg = (ROOT / "hardware" / "r1_f2" / "atg.sv").read_text()
    assert "32'h4c384434" in atg


def test_real_nasa_hirise_and_smap_msl_seu_benchmarks() -> None:
    p = ROOT / "docs" / "research" / "R2_NASA_REAL_SEU_BENCH.json"
    assert p.exists()
    d = json.loads(p.read_text())
    assert d["spend_usd"] == 0.0
    assert d["claude_audit_checklist_compliant"] is True
    mat = d["seu_matrix_suite"]
    ecc = mat["ecc_protected_scales"]
    # Zero crashes with ECC-protected scales across all BERs for R2 z127 & z7
    for fmt in ("R2_Log8_z127", "R2_Log4_z7_g32"):
        assert all(r["catastrophic_fail_pct"] == 0.0 for r in ecc[fmt])
    # R2_Log4_z7 achieves lowest p99 at BER=1e-2 of all 14 formats (beats even INT4_SM & INT8_SM!)
    l4_z7_1e2 = [r for r in ecc["R2_Log4_z7_g32"] if r["ber"] == 0.01][0]["p99_rel_l2"]
    i4_sm_1e2 = [r for r in ecc["W4_INT4_SM_g32"] if r["ber"] == 0.01][0]["p99_rel_l2"]
    i8_sm_1e2 = [r for r in ecc["INT8_SM"] if r["ber"] == 0.01][0]["p99_rel_l2"]
    assert l4_z7_1e2 < i4_sm_1e2 < i8_sm_1e2
    # Sparse/pruned breakthrough: R2_Log8_z127 beats INT8_SM by >1.5x at 90% sparsity & fixes legacy z0 by >3.5x
    sp90 = mat["pruned_weights_ber_1e2"]["90pct"]
    assert sp90["R2_Log8_z127"]["median_rel_l2"] < sp90["INT8_SM"]["median_rel_l2"] * 0.65
    assert sp90["R2_Log8_z127"]["median_rel_l2"] < sp90["R2_Log8_z0"]["median_rel_l2"] * 0.30
    # Real NASA Mars HiRISE passed +20 pt clean accuracy gate over baselines
    hir = d["nasa_mars_hirise_vision"]
    assert hir["fp32_clean_acc_pct"] > hir["baselines"]["majority_class_acc_pct"] + 20.0
    assert hir["n_models"] == 5 and hir["n_test_swaths"] > 20
    assert [r for r in hir["formats"]["R2_Log8_z127"] if r["ber"] == 0.0][0]["acc_pct"] > 75.0
    # Real NASA SMAP/MSL telemetry beats trivial diff-Z baseline by >3x Event-F1
    tel = d["nasa_smap_msl_telemetry"]
    assert tel["n_channels"] == 20 and tel["n_models"] == 5
    assert tel["fp32_clean_event_f1_pct"] > tel["trivial_diff_z_baseline"]["event_f1_pct"] * 3.0
    # All 4 high-DPI PNG figures exist
    fig_dir = ROOT / "docs" / "research" / "figures"
    for name in (
        "fig1_seu_radiation_resilience.png",
        "fig2_vision_telemetry_under_seu.png",
        "fig3_r2_silicon_pareto.png",
        "fig4_spacex_swap_profile.png",
    ):
        assert (fig_dir / name).exists() and (fig_dir / name).stat().st_size > 10_000


def test_shot4_ihp_foundry_sram_tile() -> None:
    p = ROOT / "docs" / "research" / "R2_IHP_FOUNDRY_SRAM_TILE.json"
    assert p.exists()
    d = json.loads(p.read_text())
    assert d["spend_usd"] == 0.0
    assert d["multipliers"] == 0
    assert d["sram_macro_count"] == 2
    assert d["gl_parity"] == "EXACT"
    assert d["rtl_hash"] == d["gl_hash"] == "fffffe5dffffddc4"
    assert d["vcd_unannotated_pins"] == 0
    assert d["vcd_annotated_pins"] == 35773
    # Real foundry SRAM leakage is sub-microwatt per 4 KiB macro (0.396 uW)
    typ = d["typical_1p20v_25c"]
    assert typ["macro_leakage_uw_per_4kib"] < 0.5
    assert typ["total_leakage_w"] < 5e-6
    assert d["pnr_propagated_typ_1p20v_25c"]["setup_slack_ns"] > 1.5
    # Honest slow-corner 125C & 6 macro-edge DRC disclosures recorded
    assert d["drc_violations"] == 6
    assert d["slow_1p08v_125c"]["fmax_mhz"] > 50.0
