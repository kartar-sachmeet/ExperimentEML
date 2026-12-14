"""Collect ARCH_CHAMPION_V2_TRAPFREE45 evidence into debate/round4a_claude_trapfree45.json."""
import hashlib, json, math, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "hardware/eml_fpga/debate/round4a_claude_trapfree45.json")
J = lambda p: json.load(open(os.path.join(HERE, p)))
model = J("model45_report.json")
top = J("cxxrtl_report.json")
cell = J("cell_cxxrtl_report.json")
r3 = json.load(open(os.path.join(ROOT, "hardware/eml_fpga/debate/round3_post_vivado_claude.json")))


def cells(path):
    d = json.load(open(os.path.join(HERE, path)))
    return d["design"]["num_cells_by_type"] if "design" in d else d["modules"][list(d["modules"])[0]]["num_cells_by_type"]


def xcup(n):
    c = cells(f"synth_xcup_n{n}.json")
    lut = sum(v for k, v in c.items() if re.fullmatch(r"LUT[1-6]", k))
    ff = sum(v for k, v in c.items() if k.startswith("FD"))
    return dict(LUT=lut, FDRE_all_FD=ff, FDRE=c.get("FDRE", 0), CARRY=sum(v for k, v in c.items() if k.startswith("CARRY")),
                MUXF=sum(v for k, v in c.items() if k.startswith("MUXF")),
                RAMB18E2=c.get("RAMB18E2", 0), RAMB36E2=c.get("RAMB36E2", 0), URAM288=c.get("URAM288", 0),
                DSP48E2=c.get("DSP48E2", 0), eq_RAMB18=c.get("RAMB18E2", 0) + 2 * c.get("RAMB36E2", 0),
                distributed_RAM=sum(v for k, v in c.items() if k.startswith("RAM") and not k.startswith("RAMB")),
                all_cell_types=c)


x1, x4 = xcup(1), xcup(4)
ec = cells("synth_ecp5_n1.json")
ecp5 = dict(MULT18X18D=ec.get("MULT18X18D", 0), ALU54B=ec.get("ALU54B", 0), DP16KD=ec.get("DP16KD", 0),
            LUT4=ec.get("LUT4", 0), CCU2C=ec.get("CCU2C", 0), TRELLIS_FF=ec.get("TRELLIS_FF", 0))
per = {k: (x4[k] - x1[k]) / 3 for k in ("LUT", "FDRE_all_FD", "eq_RAMB18", "URAM288", "CARRY")}
fix = {k: x1[k] - per[k] for k in per}
CAL = 2.27   # round-3 measured Yosys/Vivado LUT ratio for the binary32 champion

# ---- whole-die tiling: same budgets as round 3
LUT_SLR, E18_SLR, URAM_SLR = 1303680 // 3, 4032 // 3, 960 // 3
KEEP = [0.85, 0.85, 1.0]
FILL = dict(LUT=0.70, E18=0.90, URAM=0.90)
CLUSTER = 16
GPC = top["programs"]["rtx_spheres5"]["commits_per_lane"] / top["programs"]["rtx_spheres5"]["cycles"]


def die(lut_lane, e18_lane, uram_lane, lut_fix, e18_fix, uram_fix):
    rows, tot = [], 0
    for s, keep in enumerate(KEEP):
        L, E, U = LUT_SLR * keep * FILL["LUT"], E18_SLR * keep * FILL["E18"], URAM_SLR * keep * FILL["URAM"]
        n = 0
        while True:
            m = n + 1
            c = math.ceil(m / CLUSTER)
            if m * lut_lane + c * lut_fix > L or m * e18_lane + c * e18_fix > E or m * uram_lane + c * uram_fix > U:
                break
            n = m
        lim = dict(LUT=int(L // (lut_lane + lut_fix / CLUSTER)), eq_RAMB18=int(E // (e18_lane + e18_fix / CLUSTER)) if e18_lane else None,
                   URAM288=int(U // (uram_lane + uram_fix / CLUSTER)))
        rows.append(dict(SLR=s, lanes=n, binding=min((v, k) for k, v in lim.items() if v is not None)[1], limits=lim))
        tot += n
    return rows, tot


cases = {}
for label, lut_lane, lut_fix in (("raw_yosys_LUT", per["LUT"], fix["LUT"]), ("vivado_calibrated_LUT_div_2.27", per["LUT"] / CAL, fix["LUT"] / CAL)):
    rows, tot = die(lut_lane, per["eq_RAMB18"], per["URAM288"], lut_fix, fix["eq_RAMB18"], fix["URAM288"])
    out = dict(LUT_per_lane=round(lut_lane, 1), eq_RAMB18_per_lane=per["eq_RAMB18"], URAM288_per_lane=per["URAM288"],
               per_cluster_fixed=dict(LUT=round(lut_fix, 1), eq_RAMB18=fix["eq_RAMB18"], URAM288=fix["URAM288"]),
               per_SLR=rows, lanes=tot)
    for mhz in (250.0, 237.982):
        g = tot * mhz * 1e6 * GPC / 1e9
        out[f"GEML_s_rtx_at_{mhz:g}MHz"] = round(g, 2)
        out[f"vs_rtx4090_fp64_2.987_at_{mhz:g}MHz"] = round(g / 2.987, 2)
        out[f"vs_rtx4090_fp32_27.93_at_{mhz:g}MHz"] = round(g / 27.93, 2)
    cases[label] = out

rtx = top["programs"]["rtx_spheres5"]
res = {
    "round": "4A", "agent": "claude-opus", "agent_terminal": "t4k", "model_family": "claude",
    "design": "ARCH_CHAMPION_V2_TRAPFREE45",
    "epistemic_grades": {
        "MEASURED_CXXRTL_BIT_EXACT": "Yosys write_cxxrtl of the RTL, g++ -O1, compared word-for-word with model45.py",
        "MEASURED_MPMATH_SWEEP": "model45.py vs mpmath 60 digits",
        "MEASURED_YOSYS_NETLIST": "Yosys 0.71 synth_xilinx -family xcup -uram / synth_ecp5 cell counts (unplaced, untimed)",
        "ANALYTICAL_HARDWARE_MODEL": "whole-die lane count, 250 MHz clock, Vivado LUT calibration",
    },
    "files": sorted(f for f in os.listdir(HERE) if f.endswith((".v", ".py", ".cc", ".sh", ".hex", ".json"))
                    and not f.endswith("_cxxrtl.cc")),
    "format": {
        "word": "45 bits: [44] sign, [43:36] excess-127 exponent (0 = zero, subnormals flush), [35:0] fraction; 37-bit significand",
        "storage": "slotbank45: (* ram_style = \"ultra\" *) 4032 x 45 per parity bank (336 slots x 24 contexts / 2), NO_CHANGE port A, read-only port B, a0/a1 output register; 45 <= 72 bits so 1 URAM288 per bank, 2 per lane",
        "program": "(* ram_style = \"ultra\", cascade_height = 1 *) prog[0:18345] x 27 bits, host-loaded",
    },
    "datapath": {
        "operators": "no '*' operator in trapfree45_cell.v or trapfree45_top.v; every product is an explicit sum of shifted partial products (at most 13 per stage)",
        "exp": [
            "|a| to Q.48 fixed point (barrel shift), |a| >= 128 -> overflow / zero",
            "n = round(|a|_Q.6 x 1477 / 2^10) with 1477 = 2^10 + 2^9 - 2^6 + 2^2 + 1 (5-term CSD of log2 e)",
            "r = a - n ln2 from a 256 x 56 ROM (Q.48), |r| < 0.39",
            "exp(r) = T1[i1] (1 + W): T1 = 1024 x 47 (2^-10 grid), T2 = 1024 x 47 (2^-20 grid), W = tau + sigma + sigma^2/2 + tau sigma (10x10 and 21x20 shift-add products)",
            "T1 x W as a 37 x 37 shift-add product split 13/12/12 across one stage, summed with T1 in the next",
        ],
        "ln": [
            "b = 2^E' y, y in [0.75, 1.5); step 1: C1 = round(1024/y0) (11 bits) from a 193-entry ROM with -ln C1 (Q.56), y0 = round(256 y)/256; the y0 = 1 bucket has C1 = 1024 exactly",
            "R1 = y C1 - 1 exact (38 x 11 shift-add), |r1| < 2^-8.2",
            "step 2: C2 = 2^20 - D2 from a 512-entry ROM with -ln C2 (Q.64), r2 = r1 - d2 - r1 d2 exact (41 x 14 signed shift-add), |r2| < 2^-16.9",
            "ln(1 + r2) = r2 - r2^2/2 + r2^3/3 in Q.80 (27 x 27 signed square, 15-bit cube, /3 as x 0x5555 = x5 x17 x257 shift-adds)",
            "ln b = E' ln2 (same 256 x 56 ROM, second port) + ln y, kept as two Q.80 terms",
        ],
        "subtract_and_round": "E, E' ln2 and ln y placed on one 90-bit grid (LSB 2^-80, or 2^(eE-87) when E >= 128 or ln b = 0), 3:2 carry-save, carry-propagate, magnitude, leading-one detect, normalise, round to nearest even, saturate on overflow, flush on underflow",
        "flags": "per commit {gate0 (b <= 0; ln|b| used, ln 0 -> ln 2^-126), overflow, underflow}, sticky OR across a run",
        "pipeline": "19 cell stages; read-to-writeback distance D = 23 (bank read 1, output register 1, parity mux 1, cell 19, writeback 1), odd and < NCTX = 24",
    },
    "accuracy_vs_mpmath60": model["accuracy_vs_mpmath60"],
    "accuracy_reading": "exp(a) carries >= 43.9 bits and ln(b) >= 43.0 bits relative accuracy before the subtraction (7 guard bits over the 36-bit fraction, 10 over the 33-bit CA-1 threshold). Without cancellation (|result| >= half the larger term) the final word is within 0.506 ULP_36 (881,092 of 881,583 within 0.5). With cancellation the error stays below 1.004 ULP_36 of the larger term, the bound a correctly rounded exp, ln and subtract would give.",
    "cxxrtl_top_N_LANES_2": top,
    "cxxrtl_cell_random_pairs": cell,
    "model_fixture_reference": model["fixtures_model"],
    "landmark_checks": {
        "rtx_spheres5_gate0_trap_count": rtx["gate0_trap_count"],
        "rtx_spheres5_max_abs_err_vs_fp64": rtx["max_abs_err_vs_fp64"],
        "rtx_spheres5_steady_state_CPI": rtx["steady_state_CPI"],
        "rtx_spheres5_vectors": rtx["vectors"],
        "rtx_spurious_traps_vs_mp60_signs": model["fixtures_model"]["rtx_spheres5"]["spurious_traps"],
        "rtx_genuine_nonpositive_ln_args": model["fixtures_model"]["rtx_spheres5"]["genuine_nonpositive_ln_args_mp60"],
        "all_three_programs_bit_exact_vs_model45": all(top["programs"][p]["bit_mismatches_vs_model45"] == 0 and top["programs"][p]["flag_mismatches_vs_model45"] == 0 for p in top["programs"]),
        "all_pass": top["all_pass"] and cell["result_mismatches"] == 0 and cell["flag_mismatches"] == 0,
    },
    "netlist": {
        "commands": {
            "xcup": "yowasp-yosys: read_verilog -noautowire trapfree45_cell.v trapfree45_top.v; chparam -set N_LANES <n> ARCH_CHAMPION_V2_TRAPFREE45; synth_xilinx -family xcup -uram -top ARCH_CHAMPION_V2_TRAPFREE45; stat -json",
            "ecp5": "yowasp-yosys: ...; chparam -set N_LANES 1 ...; synth_ecp5 -top ARCH_CHAMPION_V2_TRAPFREE45; stat -json",
        },
        "xcup_N1": {k: v for k, v in x1.items() if k != "all_cell_types"},
        "xcup_N4": {k: v for k, v in x4.items() if k != "all_cell_types"},
        "xcup_N1_cell_types": x1["all_cell_types"],
        "xcup_per_lane_marginal": {k: round(v, 2) for k, v in per.items()},
        "xcup_fixed_sequencer_program": {k: round(v, 2) for k, v in fix.items()},
        "ecp5_N1": ecp5,
        "zero_multiplier_check": dict(verilog_star_operators=0, DSP48E2_N1=x1["DSP48E2"], DSP48E2_N4=x4["DSP48E2"], ECP5_MULT18X18D=ecp5["MULT18X18D"], ECP5_ALU54B=ecp5["ALU54B"]),
        "vs_binary32_champion": "round-3 Vivado: 1,674 LUT and 30 eq-RAMB18 per lane (14 with URAM slots); Yosys counted the binary32 champion at 3,844 LUT/lane, so compare Yosys with Yosys",
    },
    "vu47p_whole_die_trap_free": {
        "grade": "ANALYTICAL_HARDWARE_MODEL from MEASURED_YOSYS_NETLIST per-lane counts",
        "assumptions": dict(LUT_per_SLR=LUT_SLR, eq_RAMB18_per_SLR=E18_SLR, URAM288_per_SLR=URAM_SLR, shell_keep=KEEP, fill=FILL,
                            cluster_lanes=CLUSTER, per_cluster_fixed="one sequencer + program copy per 16-lane cluster (Yosys N=1 minus marginal lane)",
                            rtx_gates_per_cycle_per_lane=round(GPC, 6), clock="250 MHz is a target: nothing here is placed or timed",
                            lut_calibration="round-3 measured binary32 champion: Yosys 3,844 / Vivado 1,692.9 LUT/lane = 2.27; applying it to a different datapath is an assumption"),
        "cases": cases,
        "rtx4090_reference": dict(fp64_GEML_s=2.987, fp32_GEML_s=27.93, grade="MEASURED_SILICON; fp32 traps on rtx (CA-1)"),
    },
    "round3_corrections": [
        "round-3 bracket 3,500-6,000 LUT/lane for the trap-free lane is replaced by the netlist numbers above",
        "round-3 said the champion's 384 rtx traps over 64 vectors were 'consistent with every vector trapping'. Rereading ensemble_champion/refined/bench.cc: the measured run loads the same input vector into all 64 contexts, so it is 6 traps on 1 vector, repeated 64 times. Perturbed vectors are used only for the permutation readback check, where flags are not counted",
    ],
    "limits": [
        "no place-and-route and no timing: the per-stage logic depth (widest: 84-bit 4-input add in S10, 92-bit carry-propagate in S15, 90-bit leading-one + shift in S17/S18) has not been checked against 250 MHz on VU47P",
        "URAM288 inference is Yosys's; Vivado must be re-run to confirm the NO_CHANGE slot banks and cascade_height on the program memory map as intended",
        "the zero-trap result covers 48 vectors per program, each a perturbation of one fixture input; another scene can need more than 33 bits (kappa is scene-dependent)",
        "the AXI wrapper, Gate-0 replay FIFO (E7) and PCIS DMA path are not part of this core",
        "power is not estimated",
    ],
}
src = ["trapfree45_cell.v", "trapfree45_top.v", "model45.py", "bench45.cc", "cellbench45.cc", "run45.sh", "expected.txt",
       "nl.hex", "t1.hex", "t2.hex", "rom1.hex", "rom2.hex", "cxxrtl_report.json", "cell_cxxrtl_report.json", "model45_report.json",
       "synth_xcup_n1.json", "synth_xcup_n4.json", "synth_ecp5_n1.json"]
res["sha256"] = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest() for f in src}
json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps(dict(xcup_N1={k: v for k, v in x1.items() if k != "all_cell_types"}, xcup_N4={k: v for k, v in x4.items() if k != "all_cell_types"},
                      per_lane=per, fixed=fix, ecp5=ecp5, cases={k: {kk: vv for kk, vv in v.items() if kk != "per_SLR"} | {"binding": [r["binding"] for r in v["per_SLR"]]} for k, v in cases.items()}), indent=1))
