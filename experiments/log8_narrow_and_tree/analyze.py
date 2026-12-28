#!/usr/bin/env python3
"""Aggregate post-route Nangate45 P&R + SDF glitch metrics for Items 13 & 14,
apply exact repo 45nm SRAM read energy models, evaluate the pre-registered Item 14
pass rule, and write docs/research/R2_ACCUM_AND_ADDER_TREE_STUDY.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SRAM_ANALYTIC_PJ_BIT = 5.0 / 32.0  # 0.15625 pJ/bit (hardware/r2_tile/system_energy.py)
SRAM_FAKERAM_PJ_BIT = 171.35279999999997 / 512.0  # 0.3346734375 pJ/bit (R2_SRAM_PHYSICAL_PNR.json)

TILES = [
    "tile16_r2_log8_acc32",
    "tile16_r2_log8_acc29",
    "tile16_int8_booth_acc32",
    "tile16_int8_booth_acc29",
    "tile16_fp8_e4m3_acc32",
    "tile16_fp8_e4m3_acc31",
    "tile16_fp8_e4m3_q14_acc29",
    "tile16_r2_log8_cap32",
    "tile16_r2_log8_cap29",
    "tile16_int8_booth_cap32",
    "tile16_int8_booth_cap29",
    "tile16_r2_log8_k2_acc32",
    "tile16_r2_log8_k2_acc29",
    "tile16_r2_log8_k4_acc32",
    "tile16_r2_log8_k4_acc29",
]


def pct_delta(new: float, old: float) -> float:
    return round(100.0 * (new / old - 1.0), 2)


def sram_read_breakdown(k: int) -> dict:
    """Exact weight + activation SRAM read bits/MAC and pJ/MAC for C=4 weight sharing."""
    # 16-MAC tile boundary: R = 4/K rows, C = 4 ctx -> 4 W bytes/clk, 4*K A bytes/clk
    w_bits_16 = (4 * 8) / 16.0  # 2.0 b/MAC (invariant with C=4)
    a_bits_16 = (4 * k * 8) / 16.0  # 2*K b/MAC
    # 256-MAC (64x4-equivalent) scaling: R = 64/K rows, C = 4 ctx -> 64 W bytes/clk, 4*K A bytes/clk
    w_bits_256 = (64 * 8) / 256.0  # 2.0 b/MAC (invariant)
    a_bits_256 = (4 * k * 8) / 256.0  # K/8 b/MAC
    return {
        "k_fanin": k,
        "rows_at_16mac": 4 // k,
        "accumulators_at_16mac": 16 // k,
        "rows_at_256mac": 64 // k,
        "accumulators_at_256mac": 256 // k,
        "tile16_w_bits_per_mac": w_bits_16,
        "tile16_a_bits_per_mac": a_bits_16,
        "tile16_total_bits_per_mac": w_bits_16 + a_bits_16,
        "tile16_sram_analytic_pj_per_mac": round((w_bits_16 + a_bits_16) * SRAM_ANALYTIC_PJ_BIT, 4),
        "tile16_sram_hybrid_pj_per_mac": round(
            w_bits_16 * SRAM_FAKERAM_PJ_BIT + a_bits_16 * SRAM_ANALYTIC_PJ_BIT, 4
        ),
        "tile16_sram_fakeram_pj_per_mac": round((w_bits_16 + a_bits_16) * SRAM_FAKERAM_PJ_BIT, 4),
        "tile256_w_bits_per_mac": w_bits_256,
        "tile256_a_bits_per_mac": a_bits_256,
        "tile256_total_bits_per_mac": w_bits_256 + a_bits_256,
        "tile256_sram_analytic_pj_per_mac": round((w_bits_256 + a_bits_256) * SRAM_ANALYTIC_PJ_BIT, 4),
        "tile256_sram_hybrid_pj_per_mac": round(
            w_bits_256 * SRAM_FAKERAM_PJ_BIT + a_bits_256 * SRAM_ANALYTIC_PJ_BIT, 4
        ),
        "tile256_sram_fakeram_pj_per_mac": round((w_bits_256 + a_bits_256) * SRAM_FAKERAM_PJ_BIT, 4),
    }


def eval_item14(cand: dict, base: dict, k: int) -> dict:
    sram_c = sram_read_breakdown(k)
    sram_b = sram_read_breakdown(1)

    c_sdf = cand["sdf"]["pj_per_mac"]
    b_sdf = base["sdf"]["pj_per_mac"]
    c_zd = cand["zd"]["pj_per_mac"]
    b_zd = base["zd"]["pj_per_mac"]

    tot16_an_c = round(c_sdf + sram_c["tile16_sram_analytic_pj_per_mac"], 4)
    tot16_an_b = round(b_sdf + sram_b["tile16_sram_analytic_pj_per_mac"], 4)
    tot16_hy_c = round(c_sdf + sram_c["tile16_sram_hybrid_pj_per_mac"], 4)
    tot16_hy_b = round(b_sdf + sram_b["tile16_sram_hybrid_pj_per_mac"], 4)
    tot16_fk_c = round(c_sdf + sram_c["tile16_sram_fakeram_pj_per_mac"], 4)
    tot16_fk_b = round(b_sdf + sram_b["tile16_sram_fakeram_pj_per_mac"], 4)

    tot256_an_c = round(c_sdf + sram_c["tile256_sram_analytic_pj_per_mac"], 4)
    tot256_an_b = round(b_sdf + sram_b["tile256_sram_analytic_pj_per_mac"], 4)
    tot256_hy_c = round(c_sdf + sram_c["tile256_sram_hybrid_pj_per_mac"], 4)
    tot256_hy_b = round(b_sdf + sram_b["tile256_sram_hybrid_pj_per_mac"], 4)
    tot256_fk_c = round(c_sdf + sram_c["tile256_sram_fakeram_pj_per_mac"], 4)
    tot256_fk_b = round(b_sdf + sram_b["tile256_sram_fakeram_pj_per_mac"], 4)

    gate1_integrity = (
        cand["drc"] == 0
        and cand["antenna_violations"] == 0
        and cand["zd"]["unannotated_pins"] == 0
        and cand["sdf"]["unannotated_pins"] == 0
        and cand["parity_model_rtl"] == "EXACT"
        and cand["parity_rtl_gl_zd"] == "EXACT"
        and cand["parity_rtl_gl_sdf"] == "EXACT"
    )
    gate2_fmax = cand["fmax_reg_mhz"] >= 200.0 and cand["fmax_ports_mhz"] >= 200.0
    gate3_primary_energy = tot16_an_c <= 0.95 * tot16_an_b
    gate4_area = cand["area_um2"] < base["area_um2"]
    verdict_primary = "PASS" if (gate1_integrity and gate2_fmax and gate3_primary_energy and gate4_area) else "REJECT"

    # Secondary 256-MAC sensitivity (clearly labeled, does NOT override primary verdict)
    sec256_an_pass = tot256_an_c <= 0.95 * tot256_an_b
    sec256_hy_pass = tot256_hy_c <= 0.95 * tot256_hy_b
    sec256_fk_pass = tot256_fk_c <= 0.95 * tot256_fk_b

    return {
        "candidate": cand["name"],
        "baseline": base["name"],
        "k_fanin": k,
        "sram": sram_c,
        "area_delta_pct": pct_delta(cand["area_um2"], base["area_um2"]),
        "fmax_ports_mhz": cand["fmax_ports_mhz"],
        "zd_tile_delta_pct": pct_delta(c_zd, b_zd),
        "sdf_tile_delta_pct": pct_delta(c_sdf, b_sdf),
        "tile16_total_sdf_plus_sram_analytic_pj_per_mac": tot16_an_c,
        "tile16_base_sdf_plus_sram_analytic_pj_per_mac": tot16_an_b,
        "tile16_analytic_delta_pct": pct_delta(tot16_an_c, tot16_an_b),
        "tile16_total_sdf_plus_sram_hybrid_pj_per_mac": tot16_hy_c,
        "tile16_hybrid_delta_pct": pct_delta(tot16_hy_c, tot16_hy_b),
        "tile16_total_sdf_plus_sram_fakeram_pj_per_mac": tot16_fk_c,
        "tile16_fakeram_delta_pct": pct_delta(tot16_fk_c, tot16_fk_b),
        "tile256_total_sdf_plus_sram_analytic_pj_per_mac": tot256_an_c,
        "tile256_base_sdf_plus_sram_analytic_pj_per_mac": tot256_an_b,
        "tile256_analytic_delta_pct": pct_delta(tot256_an_c, tot256_an_b),
        "tile256_total_sdf_plus_sram_hybrid_pj_per_mac": tot256_hy_c,
        "tile256_hybrid_delta_pct": pct_delta(tot256_hy_c, tot256_hy_b),
        "tile256_total_sdf_plus_sram_fakeram_pj_per_mac": tot256_fk_c,
        "tile256_fakeram_delta_pct": pct_delta(tot256_fk_c, tot256_fk_b),
        "gates": {
            "gate1_integrity": gate1_integrity,
            "gate2_fmax_ge_200mhz": gate2_fmax,
            "gate3_primary_16mac_ge_5pct_saving": gate3_primary_energy,
            "gate4_area_smaller": gate4_area,
        },
        "verdict_primary_16mac": verdict_primary,
        "secondary_256mac_sensitivity": {
            "analytic_ge_5pct_saving": sec256_an_pass,
            "hybrid_ge_5pct_saving": sec256_hy_pass,
            "fakeram_ge_5pct_saving": sec256_fk_pass,
            "passes_all_gates_at_256mac_analytic": bool(
                gate1_integrity and gate2_fmax and gate4_area and sec256_an_pass
            ),
        },
    }


def main(work_dir: Path) -> None:
    audit = json.loads((work_dir / "vec/bitwidth_audit.json").read_text())
    designs = {}
    for name in TILES:
        p = work_dir / f"metrics_{name}.json"
        if not p.exists():
            raise FileNotFoundError(f"Missing metrics for {name}: {p}")
        designs[name] = json.loads(p.read_text())

    # Item 13 comparisons
    def cmp_pair(new_k: str, old_k: str) -> dict:
        n, o = designs[new_k], designs[old_k]
        return {
            "narrow": new_k,
            "wide": old_k,
            "dff_saved": o["dff_routed"] - n["dff_routed"],
            "area_delta_pct": pct_delta(n["area_um2"], o["area_um2"]),
            "fmax_delta_pct": pct_delta(n["fmax_ports_mhz"], o["fmax_ports_mhz"]),
            "zd_pj_delta_pct": pct_delta(n["zd"]["pj_per_mac"], o["zd"]["pj_per_mac"]),
            "sdf_pj_delta_pct": pct_delta(n["sdf"]["pj_per_mac"], o["sdf"]["pj_per_mac"]),
        }

    item13_narrowing = {
        "log8_29_vs_32": cmp_pair("tile16_r2_log8_acc29", "tile16_r2_log8_acc32"),
        "int8_29_vs_32": cmp_pair("tile16_int8_booth_acc29", "tile16_int8_booth_acc32"),
        "fp8_31_exact_vs_32": cmp_pair("tile16_fp8_e4m3_acc31", "tile16_fp8_e4m3_acc32"),
        "fp8_q14_29_vs_32": cmp_pair("tile16_fp8_e4m3_q14_acc29", "tile16_fp8_e4m3_acc32"),
        "log8_cap29_vs_cap32": cmp_pair("tile16_r2_log8_cap29", "tile16_r2_log8_cap32"),
        "int8_cap29_vs_cap32": cmp_pair("tile16_int8_booth_cap29", "tile16_int8_booth_cap32"),
    }

    item13_cross_format = {
        "log8_32_vs_int8_32": cmp_pair("tile16_r2_log8_acc32", "tile16_int8_booth_acc32"),
        "log8_29_vs_int8_29": cmp_pair("tile16_r2_log8_acc29", "tile16_int8_booth_acc29"),
        "log8_cap29_vs_int8_cap29": cmp_pair("tile16_r2_log8_cap29", "tile16_int8_booth_cap29"),
        "log8_32_vs_fp8_32": cmp_pair("tile16_r2_log8_acc32", "tile16_fp8_e4m3_acc32"),
        "log8_29_vs_fp8_31_exact": cmp_pair("tile16_r2_log8_acc29", "tile16_fp8_e4m3_acc31"),
        "log8_29_vs_fp8_q14_29": cmp_pair("tile16_r2_log8_acc29", "tile16_fp8_e4m3_q14_acc29"),
    }

    # Static RTL audit of hardware/r2_tile/{tile,cluster,vector}.sv for 64x4 tile + drain
    r2_64x4_capture_and_drain_audit = {
        "source_files": [
            "hardware/r2_tile/tile.sv",
            "hardware/r2_tile/cluster.sv",
            "hardware/r2_tile/vector.sv",
            "hardware/r1_local/pe.sv",
        ],
        "depth_port_edge_case": (
            "r2_tile.depth_minus_one is 14 bits [13:0] (values 0..16383 -> depth 1..16384). "
            "At depth=16383 (depth_minus_one<=16382), Log8 max |sum| = 16383*16384 = 268,419,072 <= 2^28-1 (fits 29b). "
            "At depth=16384 (depth_minus_one=16383), all-max positive sum = +2^28 = 268,435,456 overflows 29b by +1 "
            "(either cap depth_minus_one <= 16382 or use 30b if depth=16384 must be supported without saturation)."
        ),
        "accumulators_64x4": {
            "count": 256,
            "bits_before": 32,
            "bits_after": 29,
            "ffs_saved": 768,
        },
        "capture_registers_64x4": {
            "rtl_symbol": "r2_row.saved[0:3] (64 rows x 4 contexts = 256 capture regs)",
            "count": 256,
            "bits_before": 32,
            "bits_after": 29,
            "ffs_saved": 768,
            "mux_narrowed": "64 x (4:1 mux) from 32b -> 29b; results bus 2048b -> 1856b (-192 wires); pair select 32:1 mux 64b -> 58b",
        },
        "drain_r2_scale_2_lanes": {
            "rtl_symbol": "r2_cluster_v2 -> 2 x r2_scale (4 radix-16 pipeline stages each)",
            "dot_in_bits": {"before": 32, "after": 29},
            "mag_bits": {"before": 32, "after": 28, "note": "|dot| <= 268,419,072 < 2^28 for D<=16,383"},
            "acc_bits": {"before": 48, "after": 44, "note": "28b mag * 16b exp_rom coeff"},
            "extended_shifter_bits": {"before": 100, "after": 96},
            "base_and_y_bits": {"before": 32, "after": 32, "note": "Q16 post-scaled linear output MUST stay 32b"},
            "ffs_saved_2_lanes": 64,
        },
        "total_64x4_ffs_saved": 768 + 768 + 64,
        "baseline_sram_pnr_total_ffs": 17184,
        "total_ff_reduction_pct": round(100.0 * (768 + 768 + 64) / 17184.0, 2),
    }

    # Item 14 evaluations
    item14_evals = {
        "k2_acc29_vs_k1_acc29": eval_item14(designs["tile16_r2_log8_k2_acc29"], designs["tile16_r2_log8_acc29"], 2),
        "k4_acc29_vs_k1_acc29": eval_item14(designs["tile16_r2_log8_k4_acc29"], designs["tile16_r2_log8_acc29"], 4),
        "k2_acc32_vs_k1_acc32": eval_item14(designs["tile16_r2_log8_k2_acc32"], designs["tile16_r2_log8_acc32"], 2),
        "k4_acc32_vs_k1_acc32": eval_item14(designs["tile16_r2_log8_k4_acc32"], designs["tile16_r2_log8_acc32"], 4),
    }

    # Check reproducibility against Shot 2 v2
    shot2 = json.loads((REPO / "docs/research/R2_4WAY_POST_ROUTE_SILICON.json").read_text())["designs"]
    repro = {}
    for ours, theirs in (
        ("tile16_r2_log8_acc32", "tile16_r2_log8"),
        ("tile16_int8_booth_acc32", "tile16_int8_booth"),
        ("tile16_fp8_e4m3_acc32", "tile16_fp8_e4m3"),
    ):
        repro[ours] = {
            "shot2_area_um2": shot2[theirs]["area_um2"],
            "our_area_um2": designs[ours]["area_um2"],
            "area_diff_pct": pct_delta(designs[ours]["area_um2"], shot2[theirs]["area_um2"]),
            "shot2_zd_pj": shot2[theirs]["energy_pj_per_mac"],
            "our_zd_pj": round(designs[ours]["zd"]["pj_per_mac"], 4),
            "shot2_sdf_pj": shot2[theirs]["sdf_energy_pj_per_mac"],
            "our_sdf_pj": round(designs[ours]["sdf"]["pj_per_mac"], 4),
        }

    out = {
        "study": "Items 13 & 14: Narrowed Accumulators, Capture/Drain Audit, and Small Adder Trees (4-Context Weight Sharing)",
        "date": "2026-12-25",
        "spend_usd": 0.0,
        "technology": "Nangate45 45nm OpenROAD post-route + OpenRCX SPEF + extracted-parasitic SDF glitch power (200 MHz, 16 MACs/clock)",
        "sram_models": {
            "analytic_45nm_pj_per_bit": SRAM_ANALYTIC_PJ_BIT,
            "analytic_source": "hardware/r2_tile/system_energy.py (5/32 = 0.15625 pJ/bit)",
            "fakeram45_post_route_pj_per_bit": round(SRAM_FAKERAM_PJ_BIT, 6),
            "fakeram45_source": "docs/research/R2_SRAM_PHYSICAL_PNR.json (171.3528 pJ / 512 b)",
        },
        "item13_bitwidth_audit": audit,
        "item13_r2_64x4_capture_and_drain_audit": r2_64x4_capture_and_drain_audit,
        "item13_narrowing_deltas": item13_narrowing,
        "item13_cross_format_comparisons": item13_cross_format,
        "item14_sram_bandwidth_table": {f"k{k}": sram_read_breakdown(k) for k in (1, 2, 4)},
        "item14_evaluations": item14_evals,
        "shot2_v2_reproducibility": repro,
        "designs": designs,
    }

    out_path = REPO / "docs/research/R2_ACCUM_AND_ADDER_TREE_STUDY.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n")
    print(f"Wrote {out_path}")

    print("\n=== ITEM 13: NARROWING DELTAS ===")
    for k, v in item13_narrowing.items():
        print(
            f"  {k:24s} | dFF={-v['dff_saved']:+4d} | area={v['area_delta_pct']:+6.2f}% | "
            f"ZD={v['zd_pj_delta_pct']:+6.2f}% | SDF={v['sdf_pj_delta_pct']:+6.2f}%"
        )

    print("\n=== ITEM 13: CROSS-FORMAT COMPARISONS ===")
    for k, v in item13_cross_format.items():
        print(
            f"  {k:26s} | area={v['area_delta_pct']:+6.2f}% | "
            f"ZD={v['zd_pj_delta_pct']:+6.2f}% | SDF={v['sdf_pj_delta_pct']:+6.2f}%"
        )

    print("\n=== ITEM 14: SMALL ADDER TREES (PRIMARY 16-MAC + SECONDARY 256-MAC) ===")
    for k, v in item14_evals.items():
        print(
            f"  {k:22s} | area={v['area_delta_pct']:+6.2f}% | fmax={v['fmax_ports_mhz']:6.1f} MHz | "
            f"tileSDF={v['sdf_tile_delta_pct']:+6.2f}% | "
            f"16MAC+SRAM(an)={v['tile16_total_sdf_plus_sram_analytic_pj_per_mac']:.4f} ({v['tile16_analytic_delta_pct']:+6.2f}%) -> {v['verdict_primary_16mac']} | "
            f"256MAC+SRAM(an)={v['tile256_total_sdf_plus_sram_analytic_pj_per_mac']:.4f} ({v['tile256_analytic_delta_pct']:+6.2f}%)"
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
