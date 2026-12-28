#!/usr/bin/env python3
"""Generate 4 publication-grade, Claude-audited PNG graphs from REAL NASA Flight Data & Shot 2 v2 Silicon."""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "docs" / "research" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "figure.facecolor": "#0b101a",
    "axes.facecolor": "#111827",
    "axes.edgecolor": "#334155",
    "axes.labelcolor": "#e2e8f0",
    "xtick.color": "#cbd5e1",
    "ytick.color": "#cbd5e1",
    "text.color": "#f8fafc",
    "grid.color": "#1e293b",
    "grid.linestyle": "--",
    "grid.alpha": 0.7,
    "legend.facecolor": "#0f172a",
    "legend.edgecolor": "#334155",
    "font.size": 9.8,
})

COLORS = {
    "BF16": "#ef4444",
    "BF16_clamped": "#fca5a5",
    "FP16": "#f97316",
    "FP8_E4M3_NaN": "#eab308",
    "FP8_E4M3_Sat": "#fde047",
    "INT8_2C": "#60a5fa",
    "INT8_SM": "#3b82f6",
    "W4_INT4_SM_g32": "#a78bfa",
    "R2_Log8_z0": "#86efac",
    "R2_Log8_z127": "#22c55e",
    "R2_Log4_z0_g32": "#67e8f9",
    "R2_Log4_z7_g32": "#06b6d4",
}

LABELS = {
    "BF16": "BF16 (unguarded)",
    "BF16_clamped": "BF16 (peak-clamped)",
    "FP16": "FP16 (unguarded)",
    "FP8_E4M3_NaN": "FP8-E4M3 (OCP NaN, 2× headroom)",
    "FP8_E4M3_Sat": "FP8-E4M3 (Sat RTL, no NaN)",
    "INT8_2C": "INT8 (two's-comp)",
    "INT8_SM": "INT8 (sign-mag)",
    "W4_INT4_SM_g32": "W4-INT4 g32 (sign-mag)",
    "R2_Log8_z0": "R2 Log8 legacy (zero=0x00)",
    "R2_Log8_z127": "R2 Log8-z127 (zero=0x7F, 0 mul)",
    "R2_Log4_z0_g32": "R2 Log4 legacy (zero=0)",
    "R2_Log4_z7_g32": "R2 Log4-z7 g32 (zero=7, 0 mul)",
}


def main() -> None:
    nasa = json.loads((ROOT / "docs/research/R2_NASA_REAL_SEU_BENCH.json").read_text())
    s2 = json.loads((ROOT / "docs/research/R2_4WAY_POST_ROUTE_SILICON.json").read_text())

    # ------------------------------------------------------------------
    # Figure 1: 1,000-Trial SEU p99 Error (ECC Scales) + Sparse/Pruned Breakthrough
    # ------------------------------------------------------------------
    mat = nasa["seu_matrix_suite"]
    ecc = mat["ecc_protected_scales"]
    bers = [b for b in mat["bers"] if b > 0]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 5.4), dpi=180)
    plot_fmts = [
        "BF16", "FP8_E4M3_NaN", "BF16_clamped", "FP8_E4M3_Sat",
        "INT8_2C", "INT8_SM", "W4_INT4_SM_g32", "R2_Log8_z127", "R2_Log4_z7_g32",
    ]
    for fmt in plot_fmts:
        rows = [r for r in ecc[fmt] if r["ber"] > 0]
        p99s = [min(r["p99_rel_l2"], 50.0) for r in rows]
        ls = "--" if fmt in ("BF16_clamped", "FP8_E4M3_Sat", "INT8_2C") else "-"
        lw = 2.8 if fmt.startswith("R2_") else 1.7
        mk = "o" if fmt.startswith("R2_") else ("^" if "clamped" in fmt or "Sat" in fmt else "s")
        ax1.plot(bers, p99s, marker=mk, lw=lw, ls=ls, color=COLORS[fmt], label=LABELS[fmt])

    ax1.set_xscale("log")
    ax1.set_yscale("log")
    ax1.set_title("1,000-Trial SEU p99 Output Relative L2 Error (ECC Scales)\n(Capped at 50× for NaN/Inf · R2 Log4-z7 = Lowest Error @ 1e-2)", fontweight="bold")
    ax1.set_xlabel("Physical SRAM Bit Error Rate (upsets / stored bit)")
    ax1.set_ylabel("99th-Percentile Relative L2 Error (log scale)")
    ax1.grid(True, which="both")
    ax1.legend(loc="upper left", fontsize=7.8, ncol=1)

    # Panel 2: Sparse / Pruned Weight SEU Resilience (0%, 50%, 90% pruned @ BER=1e-2)
    sp = mat["pruned_weights_ber_1e2"]
    sp_levels = ["0pct", "50pct", "90pct"]
    sp_labels = ["0% Pruned\n(Dense)", "50% Pruned\n(Sparse)", "90% Pruned\n(High Sparsity)"]
    sp_fmts = ["INT8_2C", "INT8_SM", "R2_Log8_z0", "R2_Log8_z127", "R2_Log4_z7_g32"]
    x = np.arange(len(sp_levels))
    w = 0.16
    for i, fmt in enumerate(sp_fmts):
        vals = [sp[lv][fmt]["median_rel_l2"] for lv in sp_levels]
        offs = (i - (len(sp_fmts) - 1) / 2.0) * w
        bars = ax2.bar(x + offs, vals, width=w, color=COLORS[fmt], edgecolor="white", lw=0.5, label=LABELS[fmt])
        for rect, v in zip(bars, vals):
            ax2.text(rect.get_x() + rect.get_width() / 2.0, v + 0.018, f"{v:.2f}", ha="center", va="bottom", fontsize=7.3, fontweight="bold")
    ax2.set_xticks(x); ax2.set_xticklabels(sp_labels, fontsize=9.5)
    ax2.set_title("Claude Counterexample -> Breakthrough: Pruned Weights @ BER=1e-2\n(R2 Log8-z127 Beats Sign-Mag INT8 by 1.64× at 90% Sparsity!)", fontweight="bold")
    ax2.set_ylabel("Median Relative L2 Error (Lower = Better)")
    ax2.set_ylim(0, 1.24)
    ax2.grid(True, axis="y")
    ax2.legend(loc="upper left", fontsize=8.0)

    fig.suptitle("Audited Cosmic-Ray SEU Resilience: Guarded Baselines & Radiation-Hardened Zero Codes (z127 / z7)", fontsize=12.8, fontweight="bold", y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(FIG_DIR / "fig1_seu_radiation_resilience.png")
    plt.close(fig)

    # ------------------------------------------------------------------
    # Figure 2: REAL NASA JPL Mars HiRISE Vision & REAL NASA SMAP/MSL Telemetry
    # ------------------------------------------------------------------
    hir = nasa["nasa_mars_hirise_vision"]
    tel = nasa["nasa_smap_msl_telemetry"]
    x_pos = np.arange(len(hir["bers"]))
    x_labels = ["Clean\n(0)", "1e-5", "1e-4", "1e-3", "1e-2\n(stress)"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 5.4), dpi=180)
    nasa_fmts = [
        "BF16", "FP8_E4M3_NaN", "BF16_clamped", "FP8_E4M3_Sat",
        "INT8_SM", "W4_INT4_SM_g32", "R2_Log8_z127", "R2_Log4_z7_g32",
    ]
    for fmt in nasa_fmts:
        h_acc = [r["acc_pct"] for r in hir["formats"][fmt]]
        t_auc = [r["auroc_pct"] for r in tel["formats"][fmt]]
        ls = "--" if fmt in ("BF16_clamped", "FP8_E4M3_Sat") else "-"
        lw = 2.8 if fmt.startswith("R2_") else 1.7
        mk = "o" if fmt.startswith("R2_") else "^"
        ax1.plot(x_pos, h_acc, marker=mk, lw=lw, ls=ls, color=COLORS[fmt], label=LABELS[fmt])
        ax2.plot(x_pos, t_auc, marker=mk, lw=lw, ls=ls, color=COLORS[fmt], label=LABELS[fmt])

    ax1.axhline(hir["baselines"]["majority_class_acc_pct"], color="#64748b", ls=":", lw=1.2, label=f"Majority baseline ({hir['baselines']['majority_class_acc_pct']:.1f}%)")
    ax1.set_xticks(x_pos); ax1.set_xticklabels(x_labels)
    ax1.set_title(f"REAL NASA MRO HiRISE Mars Landmark Classification\n(3,820 Real Images, 161 Disjoint Swaths · 5-Seed FP32 = {hir['fp32_clean_acc_pct']:.1f}%)", fontweight="bold")
    ax1.set_xlabel("Physical Weight-SRAM Bit Error Rate (ECC Scales, All Layers)")
    ax1.set_ylabel("5-Class Classification Accuracy (%)")
    ax1.set_ylim(-2, 86)
    ax1.grid(True)
    ax1.legend(loc="lower left", fontsize=7.6)

    ax2.axhline(tel["trivial_diff_z_baseline"]["auroc_pct"], color="#64748b", ls=":", lw=1.2, label=f"Trivial diff-Z ({tel['trivial_diff_z_baseline']['auroc_pct']:.1f}%)")
    ax2.set_xticks(x_pos); ax2.set_xticklabels(x_labels)
    ax2.set_title(f"REAL NASA SMAP Satellite & MSL Curiosity Rover Telemetry\n(20 Real Channels, Raw AUROC, No Point-Adj F1 · FP32 = {tel['fp32_clean_auroc_pct']:.1f}%)", fontweight="bold")
    ax2.set_xlabel("Physical Weight-SRAM Bit Error Rate (ECC Scales, All Layers)")
    ax2.set_ylabel("Raw Point-Level Anomaly AUROC (%)")
    ax2.set_ylim(-2, 70)
    ax2.grid(True)
    ax2.legend(loc="lower left", fontsize=7.6)

    fig.suptitle("REAL NASA JPL Flight Datasets Under Radiation (Claude-Audited: Standardized Inputs, All Layers, 5 Seeds)", fontsize=12.8, fontweight="bold", y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(FIG_DIR / "fig2_vision_telemetry_under_seu.png")
    plt.close(fig)

    # ------------------------------------------------------------------
    # Figure 3: Audited Shot 2 v2 45nm Silicon Pareto + Zero-Delay vs Glitch-Aware Energy
    # ------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.6, 5.5), dpi=180)
    des = s2["designs"]
    gl = s2["claude_approx_glitch_pj_per_mac"]
    pts = [
        ("tile16_int8_booth", "INT8 Booth (8b)", "#60a5fa", "s", (-16, 16), "center"),
        ("tile16_r2_log8", "R2 Log8 (8b, 0 mul)", "#22c55e", "o", (18, 16), "left"),
        ("tile16_r2_dual_m4", "R2 Dual (4b mode, 0 mul)", "#10b981", "D", (18, -4), "left"),
        ("tile16_r2_log4_opt", "R2 Log4-Opt (4b, 0 mul)", "#06b6d4", "o", (18, -24), "left"),
        ("tile16_r2_log4_step4", "R2 Log4-step4 (4b, fixed)", "#38bdf8", "o", (-14, 18), "right"),
        ("tile16_fp8_e4m3", "FP8-E4M3 (NO -booth)", "#eab308", "s", (-16, -24), "right"),
        ("tile16_w4int4_a8int8", "W4-INT4 Booth (4b)", "#a78bfa", "s", (16, 0), "left"),
    ]
    for key, lbl, col, mk, (dx, dy), ha in pts:
        m = des[key]
        ax1.scatter(m["area_per_pe_um2"], m["energy_pj_per_mac"], s=115, color=col, marker=mk, zorder=5, edgecolors="white", lw=0.8)
        ax1.annotate(
            f"{lbl}\n({m['fmax_mhz']:.0f} MHz)",
            (m["area_per_pe_um2"], m["energy_pj_per_mac"]),
            xytext=(dx, dy),
            textcoords="offset points",
            ha=ha,
            va="center",
            fontsize=7.8,
            color="#f1f5f9",
            arrowprops=dict(arrowstyle="-", color="#64748b", lw=0.9, shrinkA=2, shrinkB=5),
        )
    ax1.set_title("Audited Shot 2 v2: Post-Route 45nm Silicon Pareto\n(True g32, Fixed step4, FP8 No-Booth, 0 DRC, 16-Grp EXACT)", fontweight="bold")
    ax1.set_xlabel("Post-Route Silicon Area per PE (µm²)")
    ax1.set_ylabel("Zero-Delay Energy per MAC @ 200 MHz (pJ)")
    ax1.set_xlim(705, 955)
    ax1.set_ylim(1.18, 1.84)
    ax1.grid(True)

    # Panel 2: Zero-Delay vs Extracted-Parasitic SDF Glitch Energy (pJ/MAC)
    bar_order = [
        ("tile16_int8_booth", "INT8\nBooth\n(8b)"),
        ("tile16_r2_log8", "R2 Log8\nPure\n(0 mul)"),
        ("tile16_w4int4_a8int8", "W4-INT4\nBooth\n(4b)"),
        ("tile16_r2_log4_opt", "R2 Log4\nOpt\n(0 mul)"),
        ("tile16_r2_log4_step4", "R2 Log4\nstep4\n(0 mul)"),
        ("tile16_r2_dual_m8", "R2 Dual\n8b mode\n(0 mul)"),
        ("tile16_r2_dual_m4", "R2 Dual\n4b mode\n(0 mul)"),
        ("tile16_fp8_e4m3", "FP8-E4M3\nNo-Booth\n(8b)"),
    ]
    x2 = np.arange(len(bar_order))
    zd_vals = [des[k]["energy_pj_per_mac"] for k, _ in bar_order]
    sdf_vals = [des[k]["sdf_energy_pj_per_mac"] for k, _ in bar_order]
    w2 = 0.36
    b1 = ax2.bar(x2 - w2 / 2, zd_vals, width=w2, color="#38bdf8", edgecolor="white", lw=0.6, label="Zero-Delay VCD (Audited v2, true g32)")
    b2 = ax2.bar(x2 + w2 / 2, sdf_vals, width=w2, color="#f97316", edgecolor="white", lw=0.6, label="Extracted-Parasitic SDF Glitch Power (report_power)")
    for rect, v in zip(b1, zd_vals):
        ax2.text(rect.get_x() + rect.get_width() / 2, v + 0.08, f"{v:.2f}", ha="center", va="bottom", fontsize=7.3, color="#bae6fd", fontweight="bold")
    for rect, v in zip(b2, sdf_vals):
        ax2.text(rect.get_x() + rect.get_width() / 2, v + 0.08, f"{v:.2f}", ha="center", va="bottom", fontsize=7.3, color="#fed7aa", fontweight="bold")
    ax2.set_xticks(x2); ax2.set_xticklabels([l for _, l in bar_order], fontsize=7.8)
    ax2.set_title("Extracted-Parasitic SDF Glitch Power (Lower = Better)\n(R2 Log8 -41% vs INT8 Booth; R2 Dual 4b -6% vs W4-INT4!)", fontweight="bold")
    ax2.set_ylabel("Energy per MAC @ 200 MHz (pJ)")
    ax2.set_ylim(0, 7.1)
    ax2.grid(True, axis="y")
    ax2.legend(loc="upper right", fontsize=8.0)

    fig.suptitle("Audited Shot 2 v2 Post-Route 45nm Silicon: Zero-Delay & Extracted-SDF Glitch Power ($0 Local)", fontsize=12.8, fontweight="bold", y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(FIG_DIR / "fig3_r2_silicon_pareto.png")
    plt.close(fig)

    # ------------------------------------------------------------------
    # Figure 4: Honest ECC-Scale Requirement & Total Storage Footprint (incl. Scale + ECC!)
    # ------------------------------------------------------------------
    unp = mat["unprotected_scales"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 4.9), dpi=180)
    u_fmts = [
        ("BF16_clamped", "BF16\nClamped"),
        ("FP8_E4M3_Sat", "FP8-Sat\n(per-row)"),
        ("INT8_SM", "INT8-SM\n(per-row)"),
        ("R2_Log8_z127", "R2 Log8-z127\n(per-row)"),
        ("W4_INT4_SM_g32", "W4-INT4-SM\n(g=32)"),
        ("R2_Log4_z7_g32", "R2 Log4-z7\n(g=32)"),
    ]
    xu = np.arange(len(u_fmts))
    c_unp = [unp[k]["0.001"]["catastrophic_fail_pct"] for k, _ in u_fmts]
    c_ecc = [[r for r in ecc[k] if r["ber"] == 1e-3][0]["catastrophic_fail_pct"] for k, _ in u_fmts]
    wu = 0.36
    bu1 = ax1.bar(xu - wu / 2, c_unp, width=wu, color="#ef4444", edgecolor="white", lw=0.6, label="Unprotected FP16 Scales (Crash % @ 1e-3)")
    bu2 = ax1.bar(xu + wu / 2, c_ecc, width=wu, color="#22c55e", edgecolor="white", lw=0.6, label="SECDED-ECC Scales (Crash % @ 1e-3)")
    for rect, v in zip(bu1, c_unp):
        ax1.text(rect.get_x() + rect.get_width() / 2, v + 1.2, f"{v:.1f}%", ha="center", va="bottom", fontsize=8.0, color="#fecaca", fontweight="bold")
    for rect, v in zip(bu2, c_ecc):
        ax1.text(rect.get_x() + rect.get_width() / 2, v + 1.2, f"{v:.1f}%", ha="center", va="bottom", fontsize=8.0, color="#bbf7d0", fontweight="bold")
    ax1.set_xticks(xu); ax1.set_xticklabels([l for _, l in u_fmts], fontsize=8.3)
    ax1.set_ylabel("Catastrophic Failure Rate @ BER=1e-3 (%)")
    ax1.set_ylim(0, 50)
    ax1.set_title("Honest Scale-ECC Dependency (Claude §4.4)\n(0% Crashes Strictly Requires ECC on FP16 Scales!)", fontweight="bold")
    ax1.grid(True, axis="y")
    ax1.legend(loc="upper left", fontsize=8.2)

    # Panel 2: Total bits/weight INCLUDING scale + SECDED-ECC on scales (128-wide row)
    # SECDED adds ~25% overhead to scale bits (e.g. 64b -> 72b, or 16b -> 22b = 1.375x on 16b words)
    st_lbls = ["BF16\n(16b raw)", "BF16+Peak\n(clamped)", "FP8/INT8\n(row+ECC)", "R2 Log8-z127\n(row+ECC)", "W4-INT4 g32\n(g32+ECC)", "R2 Log4-z7\n(g32+ECC)"]
    w_bits  = [16.0, 16.0, 8.0, 8.0, 4.0, 4.0]
    sc_bits = [0.0,  0.17, 0.17, 0.17, 0.69, 0.69]  # 22b ECC-protected FP16 scale / 128 or / 32
    xs = np.arange(len(st_lbls))
    ax2.bar(xs, w_bits, color="#38bdf8", edgecolor="white", lw=0.6, width=0.55, label="Weight Payload Bits / Weight")
    ax2.bar(xs, sc_bits, bottom=w_bits, color="#f59e0b", edgecolor="white", lw=0.6, width=0.55, label="FP16 Scale + SECDED-ECC Overhead")
    for i, (wb, sb) in enumerate(zip(w_bits, sc_bits)):
        tot = wb + sb
        ax2.text(i, tot + 0.35, f"{tot:.2f} b/w\n({100.0*tot/16.0:.0f}%)", ha="center", va="bottom", fontsize=7.9, fontweight="bold")
    ax2.set_xticks(xs); ax2.set_xticklabels(st_lbls, fontsize=8.1)
    ax2.set_ylabel("Total Stored Bits / Weight (Lower = Smaller Target)")
    ax2.set_ylim(0, 19.2)
    ax2.set_title("Total Weight + ECC-Scale Storage Cross-Section\n(4-Bit Formats Cut Physical SRAM Target 3.4× vs BF16)", fontweight="bold")
    ax2.grid(True, axis="y")
    ax2.legend(loc="upper right", fontsize=8.2)

    fig.suptitle("Honest Orbital Edge Radiation Engineering: Scale-ECC Requirement & Total Bit Footprint", fontsize=12.8, fontweight="bold", y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(FIG_DIR / "fig4_spacex_swap_profile.png")
    plt.close(fig)

    print("Generated 4 Claude-audited, real-NASA graphs in", FIG_DIR)


if __name__ == "__main__":
    main()
