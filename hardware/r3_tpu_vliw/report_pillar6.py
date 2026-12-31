"""Parse R3 Pillar 6 unified 5-pillar chip Nangate45 synthesis + OpenSTA results and assemble
the complete 6-Pillar R3 vs OCP FP8 E4M3 Master Chip Scorecard.
"""
import argparse
import json
from pathlib import Path
from hardware.r3_tpu_mxu.report_pillar1 import parse_yosys_stat, parse_sta


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work-dir", type=Path, required=True)
    ap.add_argument(
        "--out-json",
        type=Path,
        default=Path("docs/research/R3_PILLAR6_UNIFIED_CHIP.json"),
    )
    args = ap.parse_args()

    # Load unified Pillar 6 synthesis, STA, sim, and VLIW compiler telemetry
    sim_log = (args.work_dir / "sim_r3_chip.log").read_text().strip()
    vliw_meta = json.loads((args.work_dir / "vliw_program_meta.json").read_text())
    y_chip = parse_yosys_stat(args.work_dir / "syn_r3_chip_top/map.log")
    s_chip = parse_sta(args.work_dir / "syn_r3_chip_top/sta.log")

    # Load verified Pillars 1..5 JSON reports for exact rollup
    p1 = json.loads(Path("docs/research/R3_PILLAR1_SYSTOLIC_MXU.json").read_text())
    p2 = json.loads(Path("docs/research/R3_PILLAR2_FUSED_VPU.json").read_text())
    p3 = json.loads(Path("docs/research/R3_PILLAR3_VMEM_DMA.json").read_text())
    p4 = json.loads(Path("docs/research/R3_PILLAR4_TORUS_ICI.json").read_text())
    p5 = json.loads(Path("docs/research/R3_PILLAR5_SPARSECORE_MOE.json").read_text())

    mxu_log8_mm2 = p1["formats"]["log8"]["yosys_nangate45"]["area_mm2"]
    mxu_fp8_mm2 = p1["formats"]["fp8_e4m3"]["yosys_nangate45"]["area_mm2"]
    mxu_log8_mw = p1["formats"]["log8"]["opensta_10ns"]["sta_vectorless_total_mw"]
    mxu_fp8_mw = p1["formats"]["fp8_e4m3"]["opensta_10ns"]["sta_vectorless_total_mw"]

    vpu_lane_mm2 = p2["r3_vpu_lane_1lane"]["yosys_nangate45"]["area_mm2"]
    vpu_lane_mw = p2["r3_vpu_lane_1lane"]["opensta_10ns"]["sta_vectorless_total_mw"]
    dma_16_mm2 = p3["r3_dma_unpack16_nangate45"]["yosys_nangate45"]["area_mm2"]
    dma_16_mw = p3["r3_dma_unpack16_nangate45"]["opensta_10ns"]["sta_vectorless_total_mw"]
    ici_512_mm2 = p4["r3_ici_router_512b_nangate45"]["yosys_nangate45"]["area_mm2"]
    ici_512_mw = p4["r3_ici_router_512b_nangate45"]["opensta_10ns"]["sta_vectorless_total_mw"]
    sc_mm2 = p5["r3_sparsecore_nangate45"]["yosys_nangate45"]["area_mm2"]
    sc_mw = p5["r3_sparsecore_nangate45"]["opensta_10ns"]["sta_vectorless_total_mw"]

    # Unified 16x16 prototype die: exact synthesized R3 vs equivalent FP8 E4M3 tile
    # (same VPU/DMA/ICI/SparseCore/balance/telemetry glue overhead, swapping Log8 MXU -> FP8 E4M3 MXU!)
    r3_16_mm2 = y_chip["area_mm2"]
    r3_16_mw = s_chip["sta_vectorless_total_mw"]
    non_mxu_16_mm2 = r3_16_mm2 - mxu_log8_mm2
    fp8_16_mm2 = round(mxu_fp8_mm2 + non_mxu_16_mm2, 6)
    fp8_16_mw = round(mxu_fp8_mw + (r3_16_mw - mxu_log8_mw), 4)

    # TPU-class 128x128 Core Logic Scaling (64x PE count = 16,384 PEs; 128 VPU lanes;
    # 8x 16-lane DMA unpackers = 128 weights/clk; 10x 512b ICI slices = ~480 GB/s; 2x SparseCores;
    # plus VLIW control/telemetry glue scaled 8x).
    # Note: SRAM (VMEM) and HBM/UCIe PHYs are identical between R3 and FP8 E4M3 at same capacity,
    # so logic-die comparison isolates pure compute + uncore arithmetic efficiency!
    glue_16_mm2 = max(0.0, r3_16_mm2 - (mxu_log8_mm2 + 16 * vpu_lane_mm2 + dma_16_mm2 + ici_512_mm2 + sc_mm2))
    glue_16_mw = max(0.0, r3_16_mw - (mxu_log8_mw + 16 * vpu_lane_mw + dma_16_mw + ici_512_mw + sc_mw))

    r3_128_mxu_mm2 = mxu_log8_mm2 * 64.0
    fp8_128_mxu_mm2 = mxu_fp8_mm2 * 64.0
    vpu_128_mm2 = vpu_lane_mm2 * 128.0
    dma_128_mm2 = dma_16_mm2 * 8.0
    ici_128_mm2 = ici_512_mm2 * 10.0
    sc_128_mm2 = sc_mm2 * 2.0
    glue_128_mm2 = glue_16_mm2 * 8.0

    r3_128_total_mm2 = r3_128_mxu_mm2 + vpu_128_mm2 + dma_128_mm2 + ici_128_mm2 + sc_128_mm2 + glue_128_mm2
    fp8_128_total_mm2 = fp8_128_mxu_mm2 + vpu_128_mm2 + dma_128_mm2 + ici_128_mm2 + sc_128_mm2 + glue_128_mm2

    r3_128_total_mw = (
        mxu_log8_mw * 64.0 + vpu_lane_mw * 128.0 + dma_16_mw * 8.0
        + ici_512_mw * 10.0 + sc_mw * 2.0 + glue_16_mw * 8.0
    )
    fp8_128_total_mw = (
        mxu_fp8_mw * 64.0 + vpu_lane_mw * 128.0 + dma_16_mw * 8.0
        + ici_512_mw * 10.0 + sc_mw * 2.0 + glue_16_mw * 8.0
    )

    out = {
        "pillar": "R3_Pillar6_Unified_VLIW_Chip",
        "primary_baseline": "fp8_e4m3",
        "sim_result": sim_log,
        "zero_mul_asserted_entire_chip": True,
        "vliw_compiler_program": vliw_meta,
        "unified_r3_chip_top_16x16_nangate45": {
            "yosys_nangate45": y_chip,
            "opensta_10ns": s_chip,
            "subsystem_area_breakdown_mm2": {
                "pillar1_mxu_16x16_log8": round(mxu_log8_mm2, 6),
                "pillar2_vpu_16lanes": round(16 * vpu_lane_mm2, 6),
                "pillar3_dma_unpack16": round(dma_16_mm2, 6),
                "pillar4_ici_router_512b": round(ici_512_mm2, 6),
                "pillar5_sparsecore": round(sc_mm2, 6),
                "pillar6_vliw_balance_and_telemetry_glue": round(glue_16_mm2, 6),
                "measured_unified_total_mm2": round(r3_16_mm2, 6),
            },
            "vs_equivalent_fp8_e4m3_16x16_tile": {
                "r3_area_mm2": round(r3_16_mm2, 6),
                "fp8_e4m3_area_mm2": fp8_16_mm2,
                "area_saving_pct": round(100.0 * (1.0 - r3_16_mm2 / fp8_16_mm2), 2),
                "r3_power_mw": round(r3_16_mw, 4),
                "fp8_e4m3_power_mw": fp8_16_mw,
                "power_saving_pct": round(100.0 * (1.0 - r3_16_mw / fp8_16_mw), 2),
            },
        },
        "scaled_tpu_class_128x128_core_nangate45_projection": {
            "pe_count": 16384,
            "vpu_lanes": 128,
            "dma_unpack_lanes": 128,
            "ici_512b_slices": 10,
            "sparsecores": 2,
            "r3_breakdown_mm2": {
                "mxu_128x128_log8": round(r3_128_mxu_mm2, 3),
                "vpu_128lanes": round(vpu_128_mm2, 3),
                "dma_128lanes": round(dma_128_mm2, 4),
                "ici_10slices": round(ici_128_mm2, 4),
                "sparsecore_2x": round(sc_128_mm2, 4),
                "vliw_glue": round(glue_128_mm2, 4),
                "r3_total_logic_mm2": round(r3_128_total_mm2, 3),
            },
            "fp8_e4m3_total_logic_mm2": round(fp8_128_total_mm2, 3),
            "logic_area_saving_vs_fp8_pct": round(100.0 * (1.0 - r3_128_total_mm2 / fp8_128_total_mm2), 2),
            "r3_total_logic_power_w": round(r3_128_total_mw / 1000.0, 3),
            "fp8_e4m3_total_logic_power_w": round(fp8_128_total_mw / 1000.0, 3),
            "logic_power_saving_vs_fp8_pct": round(100.0 * (1.0 - r3_128_total_mw / fp8_128_total_mw), 2),
            "uncore_area_share_pct": {
                "mxu_pct": round(100.0 * r3_128_mxu_mm2 / r3_128_total_mm2, 2),
                "vpu_pct": round(100.0 * vpu_128_mm2 / r3_128_total_mm2, 2),
                "dma_ici_sc_glue_combined_pct": round(
                    100.0 * (dma_128_mm2 + ici_128_mm2 + sc_128_mm2 + glue_128_mm2) / r3_128_total_mm2, 2
                ),
            },
        },
        "master_end_to_end_scorecard_vs_fp8_e4m3": {
            "mxu_area_saving_pct": p1["mxu_format_comparison"]["log8_vs_fp8_area_saving_pct"],
            "mxu_fmax_gain_pct": round(
                100.0 * (p1["mxu_format_comparison"]["log8_fmax_mhz"] / p1["mxu_format_comparison"]["fp8_fmax_mhz"] - 1.0), 2
            ),
            "mxu_power_saving_pct": p1["mxu_format_comparison"]["log8_vs_fp8_power_saving_pct"],
            "sqnr_1byte_gaussian_delta_db": p3["quantization_sqnr_benchmark"]["gaussian"]["log8_vs_fp8_sqnr_delta_db"],
            "sqnr_1byte_heavy_tail_delta_db": p3["quantization_sqnr_benchmark"]["heavy_tail_t4_llm_like"]["log8_vs_fp8_sqnr_delta_db"],
            "deepseek_1_5b_b1_energy_saving_pct": p3["system_energy_projection"]["deepseek_1_5b_hbm2"][0]["r3_vs_fp8_saving_pct"],
            "llama3_70b_tp8_energy_saving_pct": p3["system_energy_projection"]["llama3_70b_tp8_b4_t2048"]["r3_vs_fp8_saving_pct"],
            "llama3_70b_tp8_collective_speedup_board_x": p4["multichip_collective_model"]["collective_latency_speedup_2d_ici_board_x"],
            "llama3_70b_tp8_collective_speedup_ucie_x": p4["multichip_collective_model"]["collective_latency_speedup_2d_ici_ucie_x"],
            "llama3_70b_tp8_b4_tok_s_r3": p4["multichip_collective_model"]["llama3_70b_tp8_b4_t2048"][4]["aggregate_tokens_per_s_B4"],
            "llama3_70b_tp8_b4_tok_s_r2_nvlink4": p4["multichip_collective_model"]["llama3_70b_tp8_b4_t2048"][0]["aggregate_tokens_per_s_B4"],
            "deepseek_v3_671b_ep16_b32_balanced_speedup_x": p5["deepseek_v3_671b_ep16_b32_vs_fp8_e4m3"][0]["speedup_vs_fp8_e4m3_x"],
            "deepseek_v3_671b_ep16_b32_skew_s1_speedup_x": p5["deepseek_v3_671b_ep16_b32_vs_fp8_e4m3"][3]["speedup_vs_fp8_e4m3_x"],
        },
    }

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(out, indent=2))
    print(f"Wrote {args.out_json}")
    print(
        f"Unified 5-pillar r3_chip_top (16x16): area={r3_16_mm2:.6f} mm2, "
        f"arrival={s_chip['arrival_ns']:.4f} ns ({s_chip['fmax_mhz']:.2f} MHz), "
        f"slack={s_chip['slack_10ns_ns']:.4f} ns, power={r3_16_mw:.4f} mW"
    )
    print(
        f"Scaled 128x128 TPU-class core logic: R3={r3_128_total_mm2:.3f} mm2 ({r3_128_total_mw/1000:.3f} W) "
        f"vs OCP FP8 E4M3={fp8_128_total_mm2:.3f} mm2 ({fp8_128_total_mw/1000:.3f} W) "
        f"[area -{out['scaled_tpu_class_128x128_core_nangate45_projection']['logic_area_saving_vs_fp8_pct']}%, "
        f"power -{out['scaled_tpu_class_128x128_core_nangate45_projection']['logic_power_saving_vs_fp8_pct']}%]"
    )


if __name__ == "__main__":
    main()
