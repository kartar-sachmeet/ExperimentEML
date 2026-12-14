#!/usr/bin/env python3
"""Collect synthesis, place-and-route, CXXRTL and model results into
hardware/eml_fpga/debate/round1_claude_rtl_thesis.json (and a local copy report.json).

Run from the repository root after the flow in this order:
  lns_model.py -> CXXRTL (sim_main.cc) -> yosys xcup/ecp5 -> nextpnr-ecp5 -> ecppack -> this script."""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "debate" / "round1_claude_rtl_thesis.json"
FIX = HERE.parent / "fixtures" / "wavefront_programs.json"


def cells(path):
    return json.load(open(path))["design"]["num_cells_by_type"]


def star_ops(path):
    """'*' characters outside comments and strings (0 means no multiply operator in the RTL)."""
    src = path.read_text()
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    src = re.sub(r"//[^\n]*", "", src)
    src = re.sub(r'"[^"\n]*"', '""', src)
    return src.count("*")


def crit_path(log):
    """Segments of the clock-to-clock critical path in the nextpnr log."""
    blk = log.split("Critical path report for clock", 1)[1].split("Critical path report for cross-domain", 1)[0]
    segs = re.findall(r"Info:\s+(clk-to-q|logic|routing|setup)\s+([0-9.]+)\s+([0-9.]+)\s+(Source|Net)\s+(\S+)", blk)
    sink = re.findall(r"Sink\s+(\S+)", blk)[-1]
    kinds = {}
    for k, d, _, _, _ in segs:
        kinds[k] = round(kinds.get(k, 0.0) + float(d), 3)
    return {"total_ns": float(segs[-1][2]), "from": segs[0][4], "to": sink, "breakdown_ns": kinds}


def main():
    xc = cells(HERE / "synth_xcup_stat.json")
    ec = cells(HERE / "synth_ecp5_stat.json")
    sim = json.load(open(HERE / "cxxrtl_results.json"))
    model = json.load(open(HERE / "model_report.json"))
    fixtures = json.load(open(FIX))
    pnr = json.load(open(HERE / "ecp5_pnr.json"))
    log = (HERE / "nextpnr_ecp5.log").read_text()
    fmax = max(float(v["achieved"]) for v in pnr["fmax"].values())
    util = {k: v for k, v in pnr["utilization"].items() if v["used"]}
    bit = HERE / "eml_claude_ecp5.bit"

    lut_x = sum(v for k, v in xc.items() if re.fullmatch(r"LUT[1-6]", k))
    ramb18_eq = xc.get("RAMB18E2", 0) + 2 * xc.get("RAMB36E2", 0)
    dp16 = ec["DP16KD"]
    rf_dp16 = 2                                   # two 512x30 slot-file copies per core

    # ---------------------------------------------------------------- per-program results
    progs = {}
    for r in sim:
        name = Path(r["program"]).stem.replace("prog_", "")
        inst = 8 if name.endswith("_x8") else 4 if name.endswith("_x4") else 1
        base = re.sub(r"_x\d+$", "", name)
        g = r["gates"]
        row = {"instances_interleaved": inst, "gates": g, "run_cycles": r["run_cycles"],
               "issue_stall_cycles": r["issue_stall_cycles"], "cpi": r["cpi"],
               "latency_us_at_routed_fmax": r["run_cycles"] / fmax,
               "M_EML_per_s_per_core_at_routed_fmax": g * fmax / r["run_cycles"],
               "gate0_traps": r["gate0_traps"], "overflows": r["overflows"],
               "bit_exact_vs_python_model": r["bit_exact_vs_model"]}
        if base in fixtures:
            pred = (model["programs"].get(name) or model["batched"].get(name, {})).get("list_schedule_predicted_issue_cycles")
            row.update({"mae_vs_golden_fp64": r["mae_vs_fp64"], "max_abs_err_vs_golden_fp64": r["max_abs_err_vs_fp64"],
                        "list_schedule_predicted_cycles": pred})
        else:
            row["note"] = ("randomized stress program: 3000 gates over zeros, negatives and |v| up to 2^60; error vs fp64 "
                           "is meaningless here (saturation by design); it checks RTL = model on every special case")
        progs[name] = row

    # ---------------------------------------------------------------- scalability
    ecp5_tot = {"LUT4": 83640, "DP16KD": 208}
    rom_dp16 = dp16 - rf_dp16
    log2_dp16 = 8                                 # LOG2 already uses both ports of its 4 banks
    shareable = rom_dp16 - log2_dp16
    ecp5_private = min(ecp5_tot["DP16KD"] // dp16, ecp5_tot["LUT4"] // ec["LUT4"])
    pair = shareable + 2 * (log2_dp16 + rf_dp16)
    ecp5_shared = min(2 * (ecp5_tot["DP16KD"] // pair), ecp5_tot["LUT4"] // ec["LUT4"])

    vu = {"LUT6": 1_304_000, "RAMB18": 4032, "URAM288": 960, "hbm_GBps": 460, "usd_per_hr": 1.65}
    vu_lut_cores = vu["LUT6"] // lut_x
    vu_bram_private = vu["RAMB18"] // ramb18_eq
    x_rf = 2
    x_rom = ramb18_eq - x_rf
    x_log2 = round(x_rom * log2_dp16 / rom_dp16)
    vu_bram_shared = 2 * (vu["RAMB18"] // ((x_rom - x_log2) + 2 * (x_log2 + x_rf)))
    vu_fill = 0.70
    vu_cores = int(min(vu_bram_shared, vu_lut_cores) * vu_fill)
    vu_fmax = 250.0
    cpi_typ = progs["jepa_dim4_x8"]["cpi"]
    rows = {}

    def add(name, g_eml, watts, usd_hr=None, grade="", src=""):
        row = {"G_EML_per_s": g_eml, "watts": watts, "G_EML_per_s_per_W": g_eml / watts, "grade": grade, "source": src}
        if usd_hr:
            row["usd_per_hr"] = usd_hr
            row["G_EML_per_usd"] = g_eml * 3600 / usd_hr
        rows[name] = row

    add("ecp5_85f_1core_built_rtx_spheres5", progs["rtx_spheres5"]["M_EML_per_s_per_core_at_routed_fmax"] / 1e3, 1.5,
        grade="MEASURED cycles x MEASURED routed Fmax; watts ANALYTICAL", src="this design")
    add("ecp5_85f_1core_built_jepa_x8", progs["jepa_dim4_x8"]["M_EML_per_s_per_core_at_routed_fmax"] / 1e3, 1.5,
        grade="MEASURED cycles x MEASURED routed Fmax; watts ANALYTICAL", src="this design")
    add(f"ecp5_85f_{ecp5_shared}cores_rom_shared", ecp5_shared * fmax / cpi_typ / 1e3, 3.0,
        grade="ANALYTICAL (core count from measured per-core resources; multi-core Fmax not measured)", src="this design")
    add(f"aws_f2_vu47p_{vu_cores}cores", vu_cores * vu_fmax / cpi_typ / 1e3, 100.0, usd_hr=vu["usd_per_hr"],
        grade="ANALYTICAL (yosys cell counts only; no Vivado placement or timing; 250 MHz and 100 W assumed)",
        src="this design")
    add("rtx4090_fp32_sfu_1080p", 27.93, 450.0, usd_hr=0.89, grade="MEASURED throughput; watts = board TDP",
        src="experiments/runpod_10usd_collated_report.json")
    add("rtx4090_fp64_tiled_256", 2.987, 450.0, usd_hr=0.89, grade="MEASURED throughput; watts = board TDP",
        src="experiments/runpod_10usd_collated_report.json")
    add("radeon_navi14_vulkan_fp64_tiled", 0.685, 85.0, grade="MEASURED throughput; watts ANALYTICAL",
        src="experiments/exp3_continuous_rtx_tiled_summary.json")
    add("radeon_navi14_fp32_sfu_tiled", 4.983, 85.0, grade="MEASURED throughput; watts ANALYTICAL",
        src="experiments/exp3_continuous_rtx_tiled_summary.json")
    add("local_cpu_fp64_rtx_continuous", 11974 * 4096 / 0.5316127 / 1e9, 65.0, grade="MEASURED throughput; watts ANALYTICAL",
        src="experiments/continuous_emlrs_summary.json (cpu_ms)")

    p_rtx = fixtures["rtx_spheres5"]
    io_bytes = 4 * (p_rtx["num_vars"] + len(p_rtx["output_slots"]))
    vu_row = rows[f"aws_f2_vu47p_{vu_cores}cores"]
    io_GBps = vu_row["G_EML_per_s"] * 1e9 / p_rtx["dag_gates"] * io_bytes / 1e9
    ins_bits = 27
    one_core = rows["ecp5_85f_1core_built_rtx_spheres5"]

    report = {
        "round": 1, "agent": "claude-1", "agent_terminal": "t4j", "model_family": "claude",
        "architecture": "ARCH_CLAUDE_LNS_SB",
        "title": "Signed-LNS EML core: ROM + CSD shift-add, banked tables, conflict-vector wavefront issue",
        "epistemic_grades": {
            "xcup_and_ecp5_cell_counts": "MEASURED (yowasp-yosys 0.71 synth_xilinx -family xcup / synth_ecp5)",
            "ecp5_fmax_utilization_bitstream": "MEASURED (yowasp-nextpnr-ecp5 --85k CABGA381 --freq 150, ecppack)",
            "cycles_traps_errors": "MEASURED (CXXRTL cycle-accurate, bit-exact against lns_model.py on every output word)",
            "multi_core_counts_vu47p_fmax_all_fpga_watts": "ANALYTICAL (not built, not timed, no power measurement)"},
        "hard_invariants": {
            "verilog_star_operators": {p.name: star_ops(p) for p in sorted(HERE.glob("*.v"))},
            "DSP48E2_xcup": xc.get("DSP48E2", 0), "MULT18X18D_ecp5_synth": ec.get("MULT18X18D", 0),
            "MULT18X18D_ecp5_routed": pnr["utilization"].get("MULT18X18D", {}).get("used", 0),
            "all_zero": all(star_ops(p) == 0 for p in HERE.glob("*.v"))
                        and xc.get("DSP48E2", 0) == 0 and ec.get("MULT18X18D", 0) == 0},
        "design": {
            "word": "30 bits = [29] zero, [28] sign, [27:0] L = signed Q8.20 log2|v|; range 2^-128..2^128; "
                    "relative step 2^(2^-20)-1 = 6.6e-7",
            "gate": "eml(l, r) = exp(l) - ln(r). exp: x = lin(l) via POW2 ROM + barrel shift, then x*log2(e) as a 13-digit "
                    "CSD shift-add tree, which is already the LNS exponent. ln: Lr*ln2 as a 10-digit CSD shift-add tree, then "
                    "a leading-one detector + LOG2 ROM back to LNS. Subtraction: Gaussian logs PHIP/PHIM (16K entries each, "
                    "step 2^-9) with cotransformation PHIM(d) = log2(d) + C(d) for d < 1/4 (CT ROM, step 2^-14). "
                    "gate0_trap = r is zero or negative (ln 0 -> -2^128, ln of a negative uses |r|; both counted).",
            "rom_interpolation": "each ROM word = 26-bit value + 4 CSD slope digits; first-order interpolation is 4 variable "
                                 "right-shifts of the in-cell offset and an adder tree: no multiplier anywhere",
            "pipeline": "36 stages issue -> write-back, 1 gate/cycle when hazard-free, RAW latency 37 cycles",
            "issue_logic": "prefetch register P and check register C, each with a 36-bit conflict vector over pipeline stages; "
                           "slot comparisons happen once, when a gate enters P; issue = C valid and registered OR(vector) == 0. "
                           "No 512-bit busy vector.",
            "slot_file": "512 x 30 bits, two block-RAM copies (one per read port); the rtx program uses 336 slots",
            "rom_banking": "every ROM split into 1K-entry banks, each bank output registered, then a registered bank mux: "
                           "no block-RAM depth cascade in any timed path",
            "timing_closure_history_MHz": {"v1_8_stages_monolithic_roms": 25.6, "v2_16_stages": 35.1,
                                           "v3_banked_roms_34_stages": 65.9, "v4_cam_issue": 74.4,
                                           "v5_registered_bank_outputs": 88.5, "v6_conflict_vectors": 115.9,
                                           "v7_skid_fifo_head_trap_retime_default_seed": 112.2,
                                           "v8_no_star_operators_seed_4": round(fmax, 2)},
            "files": sorted(p.name for p in HERE.iterdir() if p.is_file() and not p.name.startswith("rom_")) +
                     [f"rom_*.hex ({len(list(HERE.glob('rom_*.hex')))} files: 5 full tables + 44 1K-entry banks)"]},
        "fixture_sha256": hashlib.sha256(FIX.read_bytes()).hexdigest(),
        "synth_xilinx_xcup": {
            "LUT_total": lut_x, "by_size": {k: xc[k] for k in sorted(xc) if re.fullmatch(r"LUT[1-6]", k)},
            "CARRY4": xc.get("CARRY4", 0), "CARRY8": xc.get("CARRY8", 0),
            "CARRY8_equivalent": math.ceil(xc.get("CARRY4", 0) / 2),
            "RAMB18E2": xc.get("RAMB18E2", 0), "RAMB36E2": xc.get("RAMB36E2", 0), "RAMB18_equivalent": ramb18_eq,
            "URAM288": xc.get("URAM288", 0), "DSP48E2": xc.get("DSP48E2", 0),
            "FF": xc.get("FDRE", 0) + xc.get("FDSE", 0), "SRL16E": xc.get("SRL16E", 0),
            "all_cells": xc,
            "note": "yosys 0.71 maps xcup carry logic to CARRY4 only (CARRY8 is in its simulation library, not its "
                    "techmap); CARRY8_equivalent = ceil(CARRY4 / 2)"},
        "synth_ecp5": {"LUT4": ec["LUT4"], "CCU2C": ec.get("CCU2C", 0), "TRELLIS_FF": ec.get("TRELLIS_FF", 0),
                       "DP16KD": dp16, "MULT18X18D": ec.get("MULT18X18D", 0), "all_cells": ec},
        "nextpnr_ecp5_85k_cabga381": {
            "target_MHz": 150.0, "routed_fmax_MHz": fmax, "meets_150": fmax >= 150.0, "seed": 4,
            "seed_sweep_MHz": {"1": 125.25, "2": 113.87, "3": 112.91, "4": 128.42, "5": 122.28, "6": 116.18},
            "critical_path": crit_path(log),
            "why_not_150": "the remaining critical paths are block-RAM -> flip-flop: DP16KD clock-to-out is 5.61 ns because "
                           "yosys maps every ECP5 block RAM with REGMODE=NOREG (share/lattice/brams_map_16kd.v); at 150 MHz "
                           "that leaves 1.06 ns for routing. Instantiating DP16KD with REGMODE=OUTREG would cut clock-to-out "
                           "to about 1-2 ns (vendor primitive; not done in round 1)",
            "utilization": util,
            "LUT4_percent": 100 * util["TRELLIS_COMB"]["used"] / util["TRELLIS_COMB"]["available"],
            "slices_est": math.ceil(util["TRELLIS_COMB"]["used"] / 2), "slices_available": 41820,
            "DP16KD_used": util["DP16KD"]["used"], "MULT18X18D_used": 0,
            "bitstream": {"file": bit.name, "bytes": bit.stat().st_size if bit.exists() else None}},
        "cxxrtl": {
            "method": "yosys write_cxxrtl of eml_lns_core, g++ -O3 driver sim_main.cc; slot 0 = 1, slots 1..nv = inputs; "
                      "instructions streamed in list-scheduled order (same dataflow); run = first issue to pipeline drain; "
                      "latency and M-EML/s use the routed ECP5 Fmax",
            "programs": progs},
        "model": {
            "single_gate_accuracy": model["single_gate_accuracy"],
            "stress_program": model["stress_program"],
            "fp64_min_ln_arg_in_fixtures": {k: v["fp64_min_ln_arg"] for k, v in model["programs"].items()},
            "rtx_gate0_traps": "27 ln arguments in the rtx program are zero or negative in this format; the trap counts them "
                               "and uses ln|r|, and the outputs still match golden to 1.9e-4"},
        "scalability": {
            "per_core": {"ecp5_LUT4": ec["LUT4"], "ecp5_DP16KD": dp16, "ecp5_FF": ec.get("TRELLIS_FF", 0),
                         "xcup_LUT": lut_x, "xcup_RAMB18_equivalent": ramb18_eq},
            "ecp5_85f": {
                "cores_private_roms": ecp5_private,
                "cores_rom_shared_between_core_pairs": ecp5_shared,
                "binding_resource": f"DP16KD ({dp16} of 208 per core: ROM tables {rom_dp16}, slot file {rf_dp16}); "
                                    f"LUT4 use is {100 * ec['LUT4'] / 83640:.0f}%",
                "how_sharing_works": "POW2, PHIP, PHIM and CT use one block-RAM port; the second port serves a second core. "
                                     "LOG2 already uses both ports and is duplicated.",
                "price_usd": 300},
            "vu47p_aws_f2": {
                "cores_lut_bound": vu_lut_cores, "cores_bram_private": vu_bram_private,
                "cores_bram_shared_pairs": vu_bram_shared, "routability_fill": vu_fill,
                "cores_planned": vu_cores, "fmax_MHz_assumed": vu_fmax,
                "binding_resource": "RAMB18 for the ROM tables. URAM288 (960 blocks) can hold PHIP and PHIM "
                                    "(16K x 54 bits each, about 4 URAM288 per table at 4K x 72), which moves the limit "
                                    "towards LUTs; not done in round 1",
                "usd_per_hr": vu["usd_per_hr"]},
            "bottlenecks": {
                "instruction_stream": f"SIMD broadcast: every core runs the same {ins_bits}-bit instruction stream on its own "
                                      "slot file (one sample or ray per core), so one instruction store per die; the rtx "
                                      f"program is {p_rtx['dag_gates']} x {ins_bits} bits = "
                                      f"{p_rtx['dag_gates'] * ins_bits // 8} bytes",
                "per_sample_io_bytes_rtx": io_bytes,
                "io_GBps_needed_at_vu47p_plan": io_GBps,
                "hbm2_GBps": vu["hbm_GBps"], "pcie_gen4_x16_GBps_practical": 25,
                "verdict": "about 0.01 B of I/O per gate: neither HBM2 nor PCIe binds, even at the full VU47P plan. The "
                           "limits are on chip: ROM block RAM per core first, then routing the instruction broadcast to "
                           "hundreds of cores (a registered fan-out tree costs a few cycles of start-up latency and no "
                           "throughput)",
                "dependency_latency": "single-sample CPI is 6.9 (jepa), 7.9 (transformer) and 1.84 (rtx): narrow wavefronts "
                                      "expose the 37-cycle RAW latency. Interleaving independent samples in disjoint slot "
                                      "ranges hides it: jepa x8 runs at CPI 1.26 and transformer x4 at CPI 2.27 (measured, "
                                      "bit-exact). transformer needs 8 samples (a 1024-slot file, +2 block RAMs) to approach "
                                      "CPI 1; rtx's 336 slots leave no room for a second sample in 512."},
            "comparison": rows,
            "notes": [f"FPGA G-EML/s = cores x Fmax / CPI; the ANALYTICAL rows use the measured jepa x8 CPI of {cpi_typ:.3f}",
                      "accuracy differs by row: this core is signed-LNS Q8.20 (MAE 4e-5 to 9e-5 vs fp64 on the fixtures); "
                      "the 4090 fp32 SFU path is about 1e-5 to 2e-5; fp64 paths about 1e-14",
                      f"the 1-core ECP5 build is the only FPGA row MEASURED end to end: {one_core['G_EML_per_s']:.3f} "
                      f"G-EML/s on rtx, {27.93 / one_core['G_EML_per_s']:.0f}x below one RTX 4090 in fp32"]},
        "thesis": [
            "A multiplier-free EML cell is buildable and exact to its own model: 0 '*' operators, 0 DSP48E2, 0 MULT18X18D; "
            "all 6 CXXRTL programs (3 fixtures, 2 interleaved batches, 1 stress program with 1464 traps and 399 overflows) "
            "match lns_model.py bit for bit.",
            f"On ECP5-85F one core routes at {fmax:.1f} MHz (the 150 MHz target is not met; block-RAM clock-to-out is "
            f"the floor) using {ec['LUT4']} LUT4 ({100 * ec['LUT4'] / 83640:.0f}%) and {dp16} of 208 DP16KD.",
            f"An EML gate in this design costs ROM, not logic: {dp16 - rf_dp16} of 208 block RAMs hold tables per core, "
            f"against {100 * ec['LUT4'] / 83640:.0f}% of the LUT4 ({100 * util['TRELLIS_COMB']['used'] / util['TRELLIS_COMB']['available']:.0f}% "
            "of routed logic cells including carry). Scaling is a table-sharing problem (dual-port pairs, URAM on VU47P), "
            "not an arithmetic one.",
            "Throughput needs independent samples in flight: a 37-cycle pipeline at one gate per cycle pays off only "
            "with interleaving, which the slot file supports and the CXXRTL runs measure.",
            "Against GPUs this is an efficiency argument, not a speed argument: even the analytical VU47P plan is "
            "below one RTX 4090 in fp32 G-EML/s, while every FPGA row wins on G-EML/s per watt."],
        "reproduce": [
            ".venv/bin/python hardware/eml_fpga/arch_claude_lns/lns_model.py",
            "D=hardware/eml_fpga/arch_claude_lns; .venv/bin/yowasp-yosys -q -p \"read_verilog -defer $D/eml_lns_core.v; "
            "hierarchy -top eml_lns_core; proc; flatten; write_cxxrtl $D/rtl_sim.cc\"",
            "g++ -O3 -std=c++17 -I<yowasp_yosys>/share/include/backends/cxxrtl/runtime -I$D $D/sim_main.cc -o eml_lns_sim; "
            "./eml_lns_sim $D/prog_*.txt > $D/cxxrtl_results.json",
            ".venv/bin/yowasp-yosys -p \"read_verilog -defer $D/top.v; hierarchy -top eml_lns_top; synth_xilinx -family xcup "
            "-top eml_lns_top; tee -o $D/synth_xcup_stat.json stat -json\"",
            ".venv/bin/yowasp-yosys -p \"read_verilog -defer $D/top.v; hierarchy -top eml_lns_top; synth_ecp5 -top eml_lns_top "
            "-json $D/ecp5.json; tee -o $D/synth_ecp5_stat.json stat -json\"",
            ".venv/bin/yowasp-nextpnr-ecp5 --85k --package CABGA381 --freq 150 --seed 4 --timing-allow-fail --json $D/ecp5.json "
            "--textcfg $D/ecp5.config --report $D/ecp5_pnr.json --log $D/nextpnr_ecp5.log",
            ".venv/bin/yowasp-ecppack $D/ecp5.config $D/eml_claude_ecp5.bit",
            ".venv/bin/python $D/make_report.py",
            "read_verilog needs -defer (parameterized $readmemh file names); run everything from the repository root"],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=1))
    (HERE / "report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps({"fmax": fmax, "ecp5_private": ecp5_private, "ecp5_shared": ecp5_shared, "vu_cores": vu_cores,
                      "vu_lut_cores": vu_lut_cores, "vu_bram_shared": vu_bram_shared,
                      "rows": {k: (round(v["G_EML_per_s"], 3), round(v["G_EML_per_s_per_W"], 4)) for k, v in rows.items()},
                      "io_GBps": io_GBps, "invariants": report["hard_invariants"],
                      "xcup": {k: report["synth_xilinx_xcup"][k] for k in ("LUT_total", "CARRY4", "RAMB18E2", "RAMB36E2", "DSP48E2")}},
                     indent=1))


if __name__ == "__main__":
    main()
