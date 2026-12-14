"""Round-2 multi-substrate EML scalability roofline (claude-1).

Run from the repo root:
    .venv/bin/python hardware/eml_fpga/scalability_model.py            # roofline only
    .venv/bin/python hardware/eml_fpga/scalability_model.py --emit     # + round-2 debate JSON

Every row carries one epistemic grade:
  MEASURED_SILICON             throughput timed on real hardware (CPU, Radeon, RunPod GPUs)
  MEASURED_EDA_PNR_AND_CXXRTL  routed nextpnr STA Fmax x CXXRTL cycle counts (no board run)
  ANALYTICAL_HARDWARE_MODEL    arithmetic on stated assumptions (VU47P, 7 nm ASIC, all watts
                               that were not metered)
Power is graded separately from throughput: a MEASURED_SILICON throughput row can carry
an ANALYTICAL wattage.

Apples-to-apples rule (from CA-1, formal/r2_witnesses.json): on rtx_spheres5 every format
below 33 explicit significand bits produces spurious nonpositive ln arguments, so fp32-class
rows (GPU fp32 SFU, every FPGA design here) are compared with each other, and fp64-class rows
(CPU, Radeon/4090/L40S fp64) with each other. Mixing them compares different accuracy.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

FPGA = Path(__file__).resolve().parent
ROOT = FPGA.parents[1]
GATES_PER_RAY = 18346
LEVELS = 801

ALLOWED_GRADES = ("MEASURED_SILICON", "MEASURED_EDA_PNR_AND_CXXRTL", "ANALYTICAL_HARDWARE_MODEL")


def _j(path: Path):
    return json.loads(path.read_text())


# ------------------------------------------------------------------ measured inputs
def measured_inputs() -> dict:
    run = _j(ROOT / "experiments" / "runpod_10usd_collated_report.json")["runpod_role_results"]
    exp3 = _j(ROOT / "experiments" / "exp3_continuous_rtx_tiled_summary.json")
    gpt = _j(FPGA / "debate" / "round1_gpt_rtl_thesis.json")
    neon = _j(FPGA / "debate" / "round1_neon_rtl_thesis.json")
    claude = _j(FPGA / "arch_claude_lns" / "report.json")
    host = gpt["performance"]["local_fp64_baselines"]
    rtx_tiled = run["rtx-1080p"]["exp3_continuous_rtx_tiled_summary.json"]
    champ = {}
    phys = FPGA / "ensemble_champion" / "refined" / "physical"
    sim = FPGA / "ensemble_champion" / "refined" / "simulation.json"
    if (phys / "p4.json").exists():
        champ["ecp5_4lane_fmax_MHz"] = max(v["achieved"] for v in _j(phys / "p4.json")["fmax"].values())
        champ["ecp5_4lane_DP16KD"] = _j(phys / "p4.json")["utilization"]["DP16KD"]["used"]
    if (phys / "p1.json").exists():
        champ["ecp5_1lane_fmax_MHz"] = max(v["achieved"] for v in _j(phys / "p1.json")["fmax"].values())
    if (phys / "m8.json").exists():
        c = _j(phys / "m8.json")["design"]["num_cells_by_type"]
        champ["xcup_m8_LUT"] = sum(v for k, v in c.items() if k.startswith("LUT"))
        champ["xcup_m8_RAMB18_eq"] = c.get("RAMB18E2", 0) + 2 * c.get("RAMB36E2", 0)
        champ["xcup_m8_URAM288"] = c.get("URAM288", 0)
    if sim.exists():
        s = _j(sim)["programs"]["rtx_spheres5"]
        champ["rtx_gates_per_cycle_4lane"] = s["effective_gates_per_cycle"]
        champ["rtx_gate0_traps_total"] = s["gate0_trap_count"]
        champ["rtx_vectors"] = _j(sim)["distinct_context_lane_RAW_checks"]
    return {
        "cpu_soa_fp64_GEML_s": host["cpu_soa"]["GEML_s"],
        "cpu_soa_fp64_batch_call_s": sum(host["cpu_soa"]["full_call_seconds"]) / len(host["cpu_soa"]["full_call_seconds"]),
        "radeon_vulkan_fp64_GEML_s_gpt_run": host["vulkan"]["GEML_s"],
        "radeon_vulkan_fp64_sensor_W": host["vulkan"]["average_gpu_sensor_W"],
        "radeon_vulkan_fp64_tiled_GEML_s": exp3["render_256x256_vulkan_fp64"]["throughput_mega_eml_gates_per_sec"] / 1e3,
        "radeon_fp32_sfu_tiled_GEML_s": exp3["render_256x256_fp32_sfu"]["throughput_mega_eml_gates_per_sec"] / 1e3,
        "rtx4090_fp32_1080p_GEML_s": rtx_tiled["render_1080p_gpu_fp32_sfu"]["throughput_mega_eml_gates_per_sec"] / 1e3,
        "rtx4090_fp64_tiled_GEML_s": rtx_tiled["render_256x256_vulkan_fp64"]["throughput_mega_eml_gates_per_sec"] / 1e3,
        "l40s_fp64_continuous_rtx_GEML_s": run["gr-syzygy-a100-fp64"]["continuous_emlrs_summary.json"]["models"]["continuous_eml_rtx"]["throughput_mega_eml_gates_per_sec"] / 1e3,
        "gpt_ecp5_1core_MHz": gpt["ecp5"]["single_core_routed_MHz"],
        "gpt_ecp5_pair_MHz": gpt["ecp5"]["packing"]["pair_routed_MHz"],
        "gpt_rtx_gates_per_cycle": gpt["cycle_simulation"]["programs"]["rtx_spheres5"]["gates_per_cycle"],
        "neon_ecp5_8lane_MHz": [r for r in neon["empirical_ecp5_85f_pnr_sweep"] if r["n_lanes"] == 8][0]["routed_fmax_mhz"],
        "neon_xcup_16lane_LUT_per_lane": [r for r in neon["empirical_xilinx_vu47p_xcup_sweep"] if r["n_lanes"] == 16][0]["luts_per_lane"],
        "neon_xcup_16lane_RAMB18_per_lane": [r for r in neon["empirical_xilinx_vu47p_xcup_sweep"] if r["n_lanes"] == 16][0]["equiv_ramb18_per_lane"],
        "claude_ecp5_MHz": claude["nextpnr_ecp5_85k_cabga381"]["routed_fmax_MHz"],
        "claude_rtx_cycles": claude["cxxrtl"]["programs"]["rtx_spheres5"]["run_cycles"],
        "claude_jepa_x8_gates_per_cycle": 15576 / claude["cxxrtl"]["programs"]["jepa_dim4_x8"]["run_cycles"],
        "claude_xcup_LUT": claude["scalability"]["per_core"]["xcup_LUT"],
        "claude_xcup_RAMB18": claude["scalability"]["per_core"]["xcup_RAMB18_equivalent"],
        "champion": champ,
    }


# ------------------------------------------------------------------ VU47P / F2 floorplan model
VU47P = {
    "SLRs": 3, "RAMB18_per_SLR": 1344, "URAM288_per_SLR": 320, "LUT6_per_SLR": 434_667, "DSP48E2_used": 0,
    "HBM2_GB_s": 460.0,
    "PCIe_gen4_x16_GB_s_per_direction": 16 * 16e9 * 128 / 130 / 8 / 1e9,   # 31.5 GB/s; the "64 GB/s" is both directions raw
}
F2 = {"shell_fraction_SLR0_SLR1": 0.15, "lut_routability_fill": 0.70, "bram_fill": 0.90,
      "card_W": (65.0, 75.0), "usd_hr_6xl": (1.65, 1.98), "ecp5_to_usplus_speed_ratio": 2.5,
      "retimed_target_MHz": 250.0, "usplus_cap_MHz": 300.0}


def slr_budgets() -> list[dict]:
    out = []
    for s in range(VU47P["SLRs"]):
        keep = 1.0 - (F2["shell_fraction_SLR0_SLR1"] if s < 2 else 0.0)
        out.append({"SLR": s, "LUT": VU47P["LUT6_per_SLR"] * keep * F2["lut_routability_fill"],
                    "RAMB18": VU47P["RAMB18_per_SLR"] * keep * F2["bram_fill"],
                    "URAM": VU47P["URAM288_per_SLR"] * keep * F2["bram_fill"]})
    return out


def lanes_on_vu47p(lut: float, ramb18: float, uram: float, per_slr_fixed_ramb18: float = 0.0,
                   per_slr_fixed_uram: float = 0.0) -> dict:
    """Lane count per SLR (each SLR has its own registered instruction-ROM replica: no SLR-crossing
    datapath; only the start/done handshake and host DMA cross SLL boundaries)."""
    per = []
    for b in slr_budgets():
        lim = {"LUT": math.floor(b["LUT"] / lut),
               "RAMB18": math.floor((b["RAMB18"] - per_slr_fixed_ramb18) / ramb18) if ramb18 else 10**9,
               "URAM": math.floor((b["URAM"] - per_slr_fixed_uram) / uram) if uram else 10**9}
        n = min(lim.values())
        per.append({"SLR": b["SLR"], "lanes": n, "binding": min(lim, key=lim.get), "limits": lim})
    return {"per_SLR": per, "total_lanes": sum(p["lanes"] for p in per),
            "binding_resources": sorted({p["binding"] for p in per})}


def f2_design_rows(m: dict) -> list[dict]:
    champ = m["champion"]
    designs = [
        # name, LUT/lane, RAMB18/lane, URAM/lane, per-SLR fixed RAMB18, URAM, ecp5 MHz, gates/cycle/lane (rtx), precision, traps/ray
        dict(name="GPT codex-1 8-context core (shared program ROM per SLR)", lut=1417, ramb18=49, uram=0, fix18=27, fixu=0,
             ecp5=m["gpt_ecp5_1core_MHz"], gpc=m["gpt_rtx_gates_per_cycle"], fmt="21-bit significand float", traps=12),
        dict(name="Neon neon-1 SIMD lane, single stream (level barriers)", lut=m["neon_xcup_16lane_LUT_per_lane"],
             ramb18=m["neon_xcup_16lane_RAMB18_per_lane"], uram=0, fix18=0, fixu=0, ecp5=m["neon_ecp5_8lane_MHz"],
             gpc=GATES_PER_RAY / (GATES_PER_RAY + 7 * LEVELS), fmt="FL32 / Q8.23, CSD-3 (256 ulp tables)", traps="18 (datapath model; RTL latches one flag)"),
        dict(name="Neon lane + C=8 barrel contexts (CA-4 fix: +8.5 RAMB18 slot file)", lut=m["neon_xcup_16lane_LUT_per_lane"],
             ramb18=m["neon_xcup_16lane_RAMB18_per_lane"] + 8.5, uram=0, fix18=0, fixu=0, ecp5=m["neon_ecp5_8lane_MHz"],
             gpc=1.0, fmt="FL32 / Q8.23", traps="18 (datapath model)"),
        dict(name="Neon lane + C=8 barrel contexts, slot file in 2 URAM288 per lane (1R1W each, duplicated writes)",
             lut=m["neon_xcup_16lane_LUT_per_lane"], ramb18=m["neon_xcup_16lane_RAMB18_per_lane"] - 2, uram=2, fix18=0, fixu=0,
             ecp5=m["neon_ecp5_8lane_MHz"], gpc=1.0, fmt="FL32 / Q8.23", traps="18 (datapath model)"),
        dict(name="Claude claude-1 LNS core, ROMs shared by core pairs, x8 interleave", lut=m["claude_xcup_LUT"],
             ramb18=m["claude_xcup_RAMB18"] / 2 + 10, uram=0, fix18=0, fixu=0, ecp5=m["claude_ecp5_MHz"],
             gpc=m["claude_jepa_x8_gates_per_cycle"], fmt="LNS Q8.20 (30-bit word)", traps=27),
    ]
    if "xcup_m8_LUT" in champ:
        designs.append(dict(name="Round-2 ensemble champion (16-context barrel, BRAM+URAM slot banks)",
                            lut=champ["xcup_m8_LUT"] / 8, ramb18=champ["xcup_m8_RAMB18_eq"] / 8,
                            uram=champ["xcup_m8_URAM288"] / 8, fix18=0, fixu=0,
                            ecp5=champ.get("ecp5_4lane_fmax_MHz", 60.0), gpc=champ.get("rtx_gates_per_cycle_4lane", 4.0) / 4,
                            fmt="binary32 + curvature-correction tables",
                            traps=champ["rtx_gate0_traps_total"] / champ["rtx_vectors"] if champ.get("rtx_vectors") else None))
    rows = []
    for d in designs:
        lanes = lanes_on_vu47p(d["lut"], d["ramb18"], d["uram"], d["fix18"], d["fixu"])
        n = lanes["total_lanes"]
        f_asis = min(d["ecp5"] * F2["ecp5_to_usplus_speed_ratio"], F2["usplus_cap_MHz"])
        f_ret = max(f_asis, F2["retimed_target_MHz"])
        rows_d = {}
        for tag, f in (("as_is_rtl", f_asis), ("retimed", f_ret)):
            g = n * f * 1e6 * d["gpc"] / 1e9
            rows_d[tag] = {
                "MHz": round(f, 1), "GEML_s": g, "latency_us_per_ray": GATES_PER_RAY / (f * 1e6 * d["gpc"]) * 1e6,
                "GEML_J": (g / F2["card_W"][1], g / F2["card_W"][0]),
                "GEML_s_per_usd_hr": (g / F2["usd_hr_6xl"][1], g / F2["usd_hr_6xl"][0]),
                "f2_48xl_8cards_GEML_s": 8 * g,
            }
        rows.append({"design": d["name"], "grade": "ANALYTICAL_HARDWARE_MODEL", "format": d["fmt"],
                     "rtx_spurious_traps_per_ray": d["traps"], "per_lane": {"LUT": d["lut"], "RAMB18": d["ramb18"], "URAM288": d["uram"]},
                     "ecp5_routed_MHz": d["ecp5"], "gates_per_cycle_per_lane_rtx": d["gpc"], "vu47p_lanes": lanes, **rows_d})
    return rows


def arithmetic_intensity(peak_geml_s: float) -> dict:
    cases = {"prompt_36B": 36, "origin_dir_6xfp32_in_4xfp32_out_40B": 40, "all_49_inputs_4_outputs_fp32_212B": 212}
    out = {}
    for k, b in cases.items():
        need = peak_geml_s * 1e9 / (GATES_PER_RAY / b) / 1e9
        out[k] = {"bytes_per_ray": b, "EML_gates_per_byte": GATES_PER_RAY / b, "GB_s_needed_at_peak": need,
                  "PCIe_gen4_x16_per_direction_headroom": VU47P["PCIe_gen4_x16_GB_s_per_direction"] / need,
                  "HBM2_headroom": VU47P["HBM2_GB_s"] / need}
    w = out["all_49_inputs_4_outputs_fp32_212B"]
    r = out["origin_dir_6xfp32_in_4xfp32_out_40B"]
    out["verdict"] = (f"Compute/BRAM-capacity bound at every projection. With the scene resident (36-40 B/ray) the peak F2 "
                      f"projection needs {r['GB_s_needed_at_peak']:.3f} GB/s: HBM2 headroom {r['HBM2_headroom']:.0f}x, PCIe "
                      f"Gen4 x16 per-direction headroom {r['PCIe_gen4_x16_per_direction_headroom']:.0f}x. Streaming all 49 "
                      f"inputs (212 B/ray) needs {w['GB_s_needed_at_peak']:.2f} GB/s: HBM2 {w['HBM2_headroom']:.0f}x, PCIe "
                      f"{w['PCIe_gen4_x16_per_direction_headroom']:.0f}x, so the brief's '>1000x' holds only for the resident-scene "
                      "case. Correction: Gen4 x16 is 31.5 GB/s per direction (64 GB/s counts both directions raw).")
    return out


# ------------------------------------------------------------------ 7 nm ASIC model
ASIC = {"lane_area_mm2": (0.012, 0.020, 0.035), "pJ_per_gate": (1.5, 3.0, 6.0), "GHz": (1.5, 1.0, 0.8),
        "lane_area_fraction": 0.60, "leakage_fraction": 0.20, "chiplet_mm2": 25.0, "reticle_mm2": 600.0,
        "fp64_class_energy_factor": 2.5, "fp64_class_area_factor": 3.0}


def asic_rows() -> list[dict]:
    rows = []
    for i, tag in enumerate(("optimistic", "central", "conservative")):
        a, e, f = ASIC["lane_area_mm2"][i], ASIC["pJ_per_gate"][i], ASIC["GHz"][i]
        for cls, ea, aa in (("fp32-class (traps on rtx)", 1.0, 1.0),
                            ("fp64-class (>=33-bit, trap-free on rtx)", ASIC["fp64_class_energy_factor"], ASIC["fp64_class_area_factor"])):
            lanes = math.floor(ASIC["chiplet_mm2"] * ASIC["lane_area_fraction"] / (a * aa))
            g = lanes * f  # G-EML/s
            w = g * 1e9 * e * ea * 1e-12 * (1 + ASIC["leakage_fraction"])
            chiplets = int(ASIC["reticle_mm2"] // ASIC["chiplet_mm2"])
            rows.append({"scenario": tag, "precision_class": cls, "grade": "ANALYTICAL_HARDWARE_MODEL",
                         "lanes_per_25mm2_chiplet": lanes, "chiplet_TEML_s": g / 1e3, "chiplet_W": w,
                         "pJ_per_EML_gate_incl_leakage": e * ea * (1 + ASIC["leakage_fraction"]),
                         "GEML_J": g / w, f"reticle_{chiplets}x_chiplets_TEML_s": g * chiplets / 1e3,
                         "reticle_W": w * chiplets, "latency_us_per_ray": GATES_PER_RAY / (f * 1e9) * 1e6})
    return rows


# ------------------------------------------------------------------ the roofline table
def roofline() -> dict:
    m = measured_inputs()
    champ = m["champion"]
    rows = []

    def row(tier, name, g, grade, power_w, power_grade, cls, usd_hr=None, capex=None, traps=None, src="", **kw):
        r = {"tier": tier, "name": name, "GEML_s": g, "grade": grade, "power_W": power_w, "power_grade": power_grade,
             "GEML_J": (g / power_w) if power_w else None, "precision_class": cls, "rtx_spurious_traps_per_ray": traps,
             "source": src}
        if usd_hr:
            r["usd_hr"] = usd_hr
            r["GEML_s_per_usd_hr"] = g / usd_hr
        if capex:
            r["capex_usd"] = capex
        r.update(kw)
        rows.append(r)

    row(1, "16-core x86 CPU SoA fp64 (2048-ray batch, under concurrent load)", m["cpu_soa_fp64_GEML_s"], "MEASURED_SILICON",
        90.0, "ANALYTICAL_HARDWARE_MODEL", "fp64", traps=0, src="arch_gpt_hybrid/host_reference.json",
        batch_call_ms=m["cpu_soa_fp64_batch_call_s"] * 1e3)
    row(2, "AMD Radeon Navi14 Vulkan fp64 (GPT run, PPT sensor)", m["radeon_vulkan_fp64_GEML_s_gpt_run"], "MEASURED_SILICON",
        m["radeon_vulkan_fp64_sensor_W"], "MEASURED_SILICON (GPU PPT only, no host)", "fp64", traps=0,
        src="arch_gpt_hybrid/host_reference.json")
    row(2, "AMD Radeon Navi14 Vulkan fp64 tiled 256x256", m["radeon_vulkan_fp64_tiled_GEML_s"], "MEASURED_SILICON",
        50.0, "ANALYTICAL_HARDWARE_MODEL", "fp64", traps=0, src="experiments/exp3_continuous_rtx_tiled_summary.json")
    row(2, "AMD Radeon Navi14 native fp32 SFU tiled", m["radeon_fp32_sfu_tiled_GEML_s"], "MEASURED_SILICON",
        50.0, "ANALYTICAL_HARDWARE_MODEL", "fp32", traps="fp32 class: 17 per ray in the ideal-fp32 model",
        src="experiments/exp3_continuous_rtx_tiled_summary.json")
    row(3, "RunPod RTX 4090 CUDA NVRTC fp32 SFU, 1080p", m["rtx4090_fp32_1080p_GEML_s"], "MEASURED_SILICON",
        400.0, "ANALYTICAL_HARDWARE_MODEL", "fp32", usd_hr=0.89, traps="fp32 class: 17 per ray in the ideal-fp32 model",
        src="experiments/runpod_10usd_collated_report.json")
    row(3, "RunPod RTX 4090 fp64 tiled 256x256", m["rtx4090_fp64_tiled_GEML_s"], "MEASURED_SILICON", 400.0,
        "ANALYTICAL_HARDWARE_MODEL", "fp64", usd_hr=0.89, traps=0, src="experiments/runpod_10usd_collated_report.json")
    row(3, "RunPod L40S fp64 continuous RTX", m["l40s_fp64_continuous_rtx_GEML_s"], "MEASURED_SILICON", 350.0,
        "ANALYTICAL_HARDWARE_MODEL", "fp64", usd_hr=1.09, traps=0, src="experiments/runpod_10usd_collated_report.json")

    ecp5_w = 2.0
    rtx_neon = GATES_PER_RAY / (GATES_PER_RAY + 7 * LEVELS)
    row(4, "ECP5-85F GPT 1 core @ routed Fmax (8 contexts)", m["gpt_ecp5_1core_MHz"] * m["gpt_rtx_gates_per_cycle"] / 1e3,
        "MEASURED_EDA_PNR_AND_CXXRTL", ecp5_w, "ANALYTICAL_HARDWARE_MODEL", "21-bit float", capex=300, traps=12,
        src="debate/round1_gpt_rtl_thesis.json", MHz=m["gpt_ecp5_1core_MHz"],
        latency_us_per_ray=GATES_PER_RAY / (m["gpt_ecp5_1core_MHz"] * 1e6) * 1e6)
    row(4, "ECP5-85F GPT 2 cores (pair routed)", 2 * m["gpt_ecp5_pair_MHz"] * m["gpt_rtx_gates_per_cycle"] / 1e3,
        "MEASURED_EDA_PNR_AND_CXXRTL", ecp5_w, "ANALYTICAL_HARDWARE_MODEL", "21-bit float", capex=300, traps=12,
        src="debate/round1_gpt_rtl_thesis.json", MHz=m["gpt_ecp5_pair_MHz"])
    row(4, "ECP5-85F Neon 8 lanes, peak", 8 * m["neon_ecp5_8lane_MHz"] / 1e3, "MEASURED_EDA_PNR_AND_CXXRTL", ecp5_w,
        "ANALYTICAL_HARDWARE_MODEL", "FL32 (CSD-3)", capex=300, traps="18 (datapath model)",
        src="debate/round1_neon_rtl_thesis.json", MHz=m["neon_ecp5_8lane_MHz"])
    row(4, "ECP5-85F Neon 8 lanes, sustained rtx (G+7L barriers)", 8 * m["neon_ecp5_8lane_MHz"] * rtx_neon / 1e3,
        "MEASURED_EDA_PNR_AND_CXXRTL", ecp5_w, "ANALYTICAL_HARDWARE_MODEL", "FL32 (CSD-3)", capex=300,
        traps="18 (datapath model)", src="debate/round1_neon_rtl_thesis.json", MHz=m["neon_ecp5_8lane_MHz"],
        latency_us_per_ray=(GATES_PER_RAY + 7 * LEVELS) / (m["neon_ecp5_8lane_MHz"] * 1e6) * 1e6)
    row(4, "ECP5-85F Claude LNS 1 core, rtx single stream", m["claude_ecp5_MHz"] * GATES_PER_RAY / m["claude_rtx_cycles"] / 1e3,
        "MEASURED_EDA_PNR_AND_CXXRTL", ecp5_w, "ANALYTICAL_HARDWARE_MODEL", "LNS Q8.20", capex=300, traps=27,
        src="arch_claude_lns/report.json", MHz=m["claude_ecp5_MHz"],
        latency_us_per_ray=m["claude_rtx_cycles"] / (m["claude_ecp5_MHz"] * 1e6) * 1e6)
    row(4, "ECP5-85F Claude LNS 1 core, jepa x8 interleaved", m["claude_ecp5_MHz"] * m["claude_jepa_x8_gates_per_cycle"] / 1e3,
        "MEASURED_EDA_PNR_AND_CXXRTL", ecp5_w, "ANALYTICAL_HARDWARE_MODEL", "LNS Q8.20", capex=300, traps=None,
        src="arch_claude_lns/report.json", MHz=m["claude_ecp5_MHz"])
    if "ecp5_4lane_fmax_MHz" in champ:
        row(4, "ECP5-85F Round-2 ensemble champion, 4 lanes x 16 contexts", champ["ecp5_4lane_fmax_MHz"]
            * champ["rtx_gates_per_cycle_4lane"] / 1e3, "MEASURED_EDA_PNR_AND_CXXRTL", ecp5_w, "ANALYTICAL_HARDWARE_MODEL",
            "binary32", capex=300, traps=champ["rtx_gate0_traps_total"] / champ["rtx_vectors"],
            src="ensemble_champion/refined/physical/p4.json + refined/simulation.json", MHz=champ["ecp5_4lane_fmax_MHz"],
            DP16KD=champ.get("ecp5_4lane_DP16KD"),
            note="prompt target was 100-130 MHz; routed STA is below it")

    f2 = f2_design_rows(m)
    best = max(r["retimed"]["GEML_s"] for r in f2)
    for r in f2:
        for tag in ("as_is_rtl", "retimed"):
            row(5, f"AWS f2.6xlarge VU47P: {r['design']} [{tag}, {r[tag]['MHz']} MHz]", r[tag]["GEML_s"],
                "ANALYTICAL_HARDWARE_MODEL", sum(F2["card_W"]) / 2, "ANALYTICAL_HARDWARE_MODEL", r["format"],
                usd_hr=sum(F2["usd_hr_6xl"]) / 2, traps=r["rtx_spurious_traps_per_ray"],
                src="scalability_model.f2_design_rows", lanes=r["vu47p_lanes"]["total_lanes"],
                binding=r["vu47p_lanes"]["binding_resources"], latency_us_per_ray=r[tag]["latency_us_per_ray"])
    for a in asic_rows():
        if a["scenario"] == "central":
            row(6, f"7 nm EML-CGRA-Guard ASIC 25 mm^2 chiplet, {a['precision_class']}", a["chiplet_TEML_s"] * 1e3,
                "ANALYTICAL_HARDWARE_MODEL", a["chiplet_W"], "ANALYTICAL_HARDWARE_MODEL", a["precision_class"],
                traps=0 if "fp64" in a["precision_class"] else "fp32 class", src="scalability_model.asic_rows",
                latency_us_per_ray=a["latency_us_per_ray"])
    for r in rows:
        assert r["grade"] in ALLOWED_GRADES, r
    fp32_best = max((r for r in rows if r["precision_class"] in ("fp32",) and r["grade"] == "MEASURED_SILICON"),
                    key=lambda r: r["GEML_s"])
    fp64_best = max((r for r in rows if r["precision_class"] == "fp64"), key=lambda r: r["GEML_s"])
    g4090 = next(r for r in rows if r["name"].startswith("RunPod RTX 4090 CUDA"))
    f2rows = [r for r in rows if r["tier"] == 5]
    j_ratio = [r["GEML_J"] / g4090["GEML_J"] for r in f2rows]
    usd = [r["GEML_s_per_usd_hr"] for r in f2rows]
    beat_usd = [r["name"] for r in f2rows if r["GEML_s_per_usd_hr"] > g4090["GEML_s_per_usd_hr"]]
    reading = (f"Per joule the F2 projections are {min(j_ratio):.1f}-{max(j_ratio):.1f}x the measured RTX 4090 fp32 run "
               f"({g4090['GEML_J']:.3f} G-EML/J at an assumed 400 W), but F2 watts are unmetered and no design is placed. "
               f"Per rental dollar the 4090 gives {g4090['GEML_s_per_usd_hr']:.1f} G-EML/s per $/hr; F2 projections span "
               f"{min(usd):.1f}-{max(usd):.1f}, and only {len(beat_usd)} of {len(f2rows)} projected rows beat it"
               + (", all of them 'retimed' (250 MHz assumed, not routed). " if all("retimed" in n for n in beat_usd) else ". ")
               + "Every FPGA design is fp32-class and traps on rtx_spheres5, as does "
               "4090 fp32; against the trap-free fp64 rows (4090 fp64 2.99, L40S 2.86 G-EML/s) an FPGA needs a >=33-bit "
               "lane or fp64 replay first.")
    reading_numbers = {"f2_over_4090_GEML_J_range": [min(j_ratio), max(j_ratio)],
                       "f2_GEML_s_per_usd_hr_range": [min(usd), max(usd)],
                       "rtx4090_GEML_s_per_usd_hr": g4090["GEML_s_per_usd_hr"], "f2_rows_beating_4090_per_usd": beat_usd}
    return {
        "rows": rows,
        "vu47p_device": VU47P, "f2_assumptions": F2, "slr_budgets": slr_budgets(), "f2_designs": f2,
        "arithmetic_intensity": arithmetic_intensity(best), "asic_model": {"assumptions": ASIC, "rows": asic_rows()},
        "measured_inputs": m,
        "headline": {
            "best_measured_fp32_class": {"name": fp32_best["name"], "GEML_s": fp32_best["GEML_s"]},
            "best_measured_fp64_class": {"name": fp64_best["name"], "GEML_s": fp64_best["GEML_s"]},
            "best_f2_projection_GEML_s": best,
            "reading": reading,
            "reading_numbers": reading_numbers,
        },
    }


def emit_debate(roof: dict) -> dict:
    wit = _j(FPGA / "formal" / "r2_witnesses.json")
    form = _j(FPGA / "formal" / "formal_summary.json")
    c1, c2, c3, c4 = (wit["CA-1_rtx_sign_flip"], wit["CA-2_fmax_bram_wall"], wit["CA-3_neon_csd_interpolation"],
                      wit["CA-4_neon_barrier_vs_barrel"])
    log2 = c3["log2_1p"]
    tr = c4["transformer_s3"]
    debate = {
        "round": 2,
        "auditor_agent": "claude-1",
        "agent_terminal": "t4j",
        "auditor_model_family": "claude",
        "targets": ["hardware/eml_fpga/arch_gpt_hybrid/top.v (codex-1, gpt)",
                    "hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v (neon-1, gemini-neon)"],
        "files": {
            "witnesses": "hardware/eml_fpga/formal/r2_witnesses.py -> formal/r2_witnesses.json",
            "formal": "hardware/eml_fpga/formal/eml_gate0_formal.v, eml_gate0.sby, run_formal.py -> formal/formal_summary.json",
            "exhaustive": "hardware/eml_fpga/formal/tree_ports.v, tree_exhaustive.cc",
            "roofline": "hardware/eml_fpga/scalability_model.py -> formal/scalability_roofline.json",
            "tests": "tests/test_eml_fpga_scalability.py",
        },
        "counterarguments": [
            {
                "id": "CA-1", "target_family": "gpt (and every <=24-bit design, including claude-1's own)",
                "claim_attacked": "A 20-bit-mantissa EML datapath evaluates rtx_spheres5 without spurious Gate-0 traps; "
                                  "the prompt's hypothesis that 27-32 bits suffices",
                "executable_witness": "formal/r2_witnesses.py::ca1_sign_flip (ideal correctly rounded p-bit float and f-bit "
                                      "LNS sweeps against a 60-digit mpmath reference)",
                "mechanism": (f"{c1['ln_arguments_below_1e-6_mp60']} of {c1['ln_arguments_total']} ln arguments are < 1e-6 and the "
                              f"producing subtractions cancel two O(1-50) operands; the worst producer has condition number "
                              f"{c1['max_producer_cancellation_kappa']:.3g}, i.e. {c1['bits_needed_at_worst_producer_alone']} bits "
                              "before any upstream error. GPT's witness gate 4532 (fp64 +3.70e-9) has kappa "
                              f"{[w for w in c1['gpt_witness_gates'] if w['zero_based_gate'] == 4532][0]['producer_cancellation_kappa']:.3g}: "
                              "an ulp of the operands is larger than the true result, so truncation drives it negative."),
                "measured_defect_before": {"gpt_rtl_traps_per_ray": 12, "ideal_20bit_rne": c1["spurious_traps_at"]["gpt_20bit_ideal_rne"],
                                           "ideal_20bit_trunc": c1["spurious_traps_at"]["gpt_20bit_ideal_trunc"],
                                           "ideal_23bit_neon": c1["spurious_traps_at"]["neon_23bit_ideal_rne"],
                                           "ideal_lns_20frac_claude": c1["spurious_traps_at"]["claude_lns_20frac_ideal"],
                                           "claude1_rtl_traps_per_ray": 27,
                                           "ideal_27bit": c1["spurious_traps_at"]["p27_rne"], "ideal_32bit": c1["spurious_traps_at"]["p32_rne"]},
                "measured_defect_after_fix": {"min_explicit_bits_zero_traps_rne": c1["min_bits_zero_spurious_traps"]["float_rne_p_explicit"],
                                              "min_explicit_bits_zero_traps_trunc": c1["min_bits_zero_spurious_traps"]["float_trunc_p_explicit"],
                                              "min_lns_frac_bits_zero_traps": c1["min_bits_zero_spurious_traps"]["lns_frac_bits"]},
                "verdict": "FALSIFIED_AND_QUANTIFIED (GPT) / SCOPE_NARROWED (all rivals and claude-1 itself)",
                "self_audit": "claude-1's own 30-bit LNS traps 27 times per ray, more than GPT's 12; the 20-bit mantissa is not "
                              "GPT's private defect. The 27-32-bit hypothesis in the brief is also falsified: an ideal 32-bit "
                              "float still flips 2 ln arguments. Fix = >=33/34-bit lane or Gate-0-triggered fp64 replay.",
            },
            {
                "id": "CA-2", "target_family": "gpt",
                "claim_attacked": "GPT's 8-context core is the efficient ECP5 design",
                "executable_witness": "formal/r2_witnesses.py::ca2_fmax_bram (nextpnr STA + CXXRTL cycles)",
                "measured_defect_before": {"gpt_1core_MHz": c2["per_design"]["gpt_1core"]["fmax"],
                                           "gpt_critical_path_ns": c2["gpt_critical_path"]["ns"],
                                           "gpt_M_EML_s_per_EBR": c2["per_design"]["gpt_1core"]["M_EML_per_s_per_EBR"]},
                "comparison": {"claude_routed_MHz_best_seed": c2["claude_routed_fmax_MHz"],
                               "claude_seed_median_MHz": c2["claude_seed_median_MHz"],
                               "fmax_ratio_claude_over_gpt": c2["fmax_ratio_claude_over_gpt_1core"],
                               "claude_rtx_M_EML_s_per_EBR": c2["per_design"]["claude_1core_rtx_single_stream"]["M_EML_per_s_per_EBR"],
                               "neon_8lane_rtx_M_EML_s_per_EBR": c2["per_design"]["neon_8lane_rtx"]["M_EML_per_s_per_EBR"]},
                "verdict": "FALSIFIED_ON_FMAX (unregistered BRAM->BRAM path, 2.9x below the retimed LNS core) and on "
                           "throughput per EBR (0.57 vs claude 0.77 single-stream rtx / 1.13 interleaved); SCOPE_NARROWED for "
                           "claude-1 itself: Neon's shared-ROM SIMD gets 3.98 M-EML/s per EBR, 5x claude's, so the LNS core's "
                           "88 ROM EBR per core is the next wall",
                "self_correction": c2["claude_self_correction"],
            },
            {
                "id": "CA-3", "target_family": "gemini-neon",
                "claim_attacked": "Neon's 3-term CSD shift-only linear interpolation is accurate to fp32 and explains its 3.734e-4 RTX error",
                "executable_witness": "formal/r2_witnesses.py::ca3_neon_csd (bit-exact model of the RTL interpolation over all 2^23 mantissas)",
                "measured_defect_before": {"log2_max_ulp23": log2["rtl_max_abs_err_ulp23"], "log2_worst_entry_rem": log2["rtl_worst_index_rem"],
                                           "log2_worst_slope_error": log2["rtl_worst_slope_error"],
                                           "exp2_max_ulp23": c3["exp2_m1"]["rtl_max_abs_err_ulp23"],
                                           "chord_sag_only_ulp23": log2["decomposition_ulp23"]["chord_sag_exact_slope_max"]},
                "measured_defect_after_fix": {k: v["max_abs_err_ulp23"] for k, v in log2["fixes"].items()},
                "rtx_attribution": c3["rtx_attribution"],
                "verdict": "FALSIFIED_AND_QUANTIFIED (256 ulp, from slope quantisation, not chord sag); RTX-error attribution "
                           "SCOPE_NARROWED: the model with the RTL tables reproduces 3.97e-4 vs the measured 3.734e-4, but "
                           "exact tables give a different trap set and a worse output, so the RTX number measures trap "
                           "repair, not table accuracy",
                "fix": "7-digit CSD slope (5 extra bits/digit, still 0 multipliers) or a bipartite/curvature-correction "
                       "table as in the Round-2 champion; 4 digits only reach 64 ulp, 5 digits 19 ulp",
            },
            {
                "id": "CA-4", "target_family": "gemini-neon",
                "claim_attacked": "Neon's level-barrier wavefront sequencer keeps II=1 pipelines busy",
                "executable_witness": "formal/r2_witnesses.py::ca4_barrier (cycles = G + 7L matches all three CXXRTL runs; "
                                      "exact barrel scoreboard simulation)",
                "measured_defect_before": {"transformer_s3_bubble_cycles": tr["barrier_bubbles_7L"],
                                           "transformer_s3_bubble_fraction": tr["bubble_fraction_measured"],
                                           "prompt_claimed_6L": tr["prompt_claim_6L"], "prompt_claimed_fraction": tr["prompt_claim_fraction"],
                                           "rtx_bubble_fraction": c4["rtx_spheres5"]["bubble_fraction_measured"]},
                "measured_defect_after_fix": {name: {b["C"]: b["bubbles"] for b in c4[name]["barrel"]}
                                              for name in ("jepa_dim4", "transformer_s3", "rtx_spheres5")},
                "verdict": "FALSIFIED_AND_FIXED (C=8 barrel: 0 bubbles on every fixture; the waste is 7L not 6L: 59.9% on transformer_s3)",
                "proof": c4["theorem"],
            },
        ],
        "formal_gate0": {
            "grade": "PROVED_SMT_K_INDUCTION (z3 via yowasp-sby) + BOUNDED_FINITE_CHECK exhaustive CXXRTL",
            "theorem_1": form["theorem_1"], "theorem_2": form["theorem_2"],
            "gate0_pipeline_prove": {k: form["gate0_pipeline_prove"][k] for k in ("status", "wall_seconds")},
            "reachability_cover": {k: form["reachability_cover"][k] for k in ("status", "wall_seconds")},
            "pass_log": form["gate0_pipeline_prove"]["log_excerpt"],
            "mutation_tests": {k: v["status"] for k, v in form["mutation_tests"].items()},
            "tree_exactness": form["tree_exhaustive_cxxrtl"],
            "tree_exactness_smt": form.get("tree_exact_prove_smt", {}).get("status"),
            "zero_multipliers": form["synthesis_cell_counts"]["zero_multipliers"],
            "cells": {k: form["synthesis_cell_counts"][k] for k in ("ecp5", "xcup")},
            "scope": "Gate-0 / range-guard front end and the two exponent trees; the Gaussian-log subtraction of the full "
                     "cell is not in the proof",
        },
        "scalability_roofline": {"headline": roof["headline"], "arithmetic_intensity": roof["arithmetic_intensity"],
                                 "rows": [{k: r[k] for k in ("tier", "name", "GEML_s", "grade", "power_W", "power_grade", "GEML_J",
                                                             "precision_class", "rtx_spurious_traps_per_ray") if k in r}
                                          | ({"GEML_s_per_usd_hr": r["GEML_s_per_usd_hr"]} if "GEML_s_per_usd_hr" in r else {})
                                          | ({"latency_us_per_ray": r["latency_us_per_ray"]} if "latency_us_per_ray" in r else {})
                                          for r in roof["rows"]],
                                 "full_model": "formal/scalability_roofline.json"},
        "position": ("Keep the Round-2 champion's barrel issue (CA-4) and table-corrected interpolation (CA-3), add this "
                     "proved Gate-0/range guard, and stop calling any <=32-bit lane an fp64 substitute: rtx_spheres5 needs "
                     ">=33 explicit bits (CA-1). The FPGA case is energy per gate, not dollars per gate."),
    }
    return debate


def main() -> None:
    roof = roofline()
    (FPGA / "formal" / "scalability_roofline.json").write_text(json.dumps(roof, indent=1) + "\n")
    for r in roof["rows"]:
        print(f"T{r['tier']} {r['GEML_s']:9.4f} G-EML/s  {r['grade'][:12]:12s} {r['precision_class'][:22]:22s} {r['name'][:95]}")
    if "--emit" in sys.argv:
        d = emit_debate(roof)
        (FPGA / "debate" / "round2_claude_audit_and_scalability.json").write_text(json.dumps(d, indent=1) + "\n")
        print("wrote debate/round2_claude_audit_and_scalability.json")


if __name__ == "__main__":
    main()
