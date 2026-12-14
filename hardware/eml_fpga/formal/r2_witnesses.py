"""Round-2 cross-model RTL falsification witnesses (claude-1 -> codex-1 GPT, neon-1 Gemini).

Run from the repo root:  .venv/bin/python hardware/eml_fpga/formal/r2_witnesses.py
Writes hardware/eml_fpga/formal/r2_witnesses.json.

CA-1  RTX sign-flip: evaluate rtx_spheres5 in an ideal p-bit float (every exp, ln and
      subtract correctly rounded or truncated) and in an ideal f-bit LNS, against a
      60-digit mpmath reference, and count spurious nonpositive ln arguments per p.
      An ideal format is a LOWER bound on what a real table-based datapath needs.
CA-2  Fmax and block-RAM wall: arithmetic on the measured nextpnr / yosys numbers.
CA-3  Neon CSD interpolator: bit-exact model of the RTL interpolation (gen_tables.py
      words + eml_neon_simd_cluster.v shifts) over all 2^23 mantissas, plus a
      datapath model of the RTX run to attribute the 3.734e-4 output error.
CA-4  Neon level barrier: measured cycles = G + 7L, and an exact barrel-issue
      scoreboard simulation for C = 1..8 contexts.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import mpmath
import numpy as np

HERE = Path(__file__).resolve().parent
FPGA = HERE.parent
FIX = json.loads((FPGA / "fixtures" / "wavefront_programs.json").read_text())


# ---------------------------------------------------------------- DAG evaluation
def run_dag(prog, exp_fn, ln_fn, sub_fn, inp_fn=lambda x: x):
    """Level-parallel evaluation over physical slots; returns (outputs, rhs per gate)."""
    v = np.zeros(512)
    v[0] = inp_fn(np.array([1.0]))[0]
    v[1 : 1 + prog["num_vars"]] = inp_fn(np.array(prog["sample_input"], dtype=float))
    rhs = []
    for lv in prog["levels"]:
        a = np.array(lv)
        r = v[a[:, 2]].copy()
        rhs.append(r)
        v[a[:, 0]] = sub_fn(exp_fn(v[a[:, 1]]), ln_fn(r))
    return v[prog["output_slots"]].copy(), np.concatenate(rhs)


def mp_reference(prog, dps=60):
    mpmath.mp.dps = dps
    v = [mpmath.mpf(0)] * 512
    v[0] = mpmath.mpf(1)
    for i, x in enumerate(prog["sample_input"]):
        v[1 + i] = mpmath.mpf(x)
    rhs = []
    for lv in prog["levels"]:
        reads = [(d, v[l], v[r]) for d, l, r in lv]
        for d, a, b in reads:
            rhs.append(b)
            v[d] = mpmath.exp(a) - mpmath.log(b)
    return [v[s] for s in prog["output_slots"]], rhs


def rnd_float(x, p, mode):
    """Round to a float with p explicit significand bits (p+1 with the hidden bit)."""
    m, e = np.frexp(x)
    s = 2.0 ** (p + 1)
    q = np.rint(m * s) if mode == "rne" else np.trunc(m * s)
    return np.ldexp(q / s, e)


def rnd_lns(x, f):
    out = np.zeros_like(x)
    nz = x != 0
    lg = np.log2(np.abs(x[nz]))
    out[nz] = np.sign(x[nz]) * np.exp2(np.rint(lg * 2.0**f) / 2.0**f)
    return out


def safe_ln(r):
    """Trap policy of the Claude LNS core: ln|r|, with ln 0 -> ln(2^-126)."""
    a = np.abs(r)
    return np.log(np.where(a == 0, 2.0**-126, a))


def ca1_sign_flip():
    prog = FIX["rtx_spheres5"]
    ref_out, ref_rhs = mp_reference(prog)
    ref_rhs_f = np.array([float(x) for x in ref_rhs])
    gold = np.array(prog["golden_fp64_output"])
    out64, rhs64 = run_dag(prog, np.exp, np.log, np.subtract)

    gpt_json = json.loads((FPGA / "debate" / "round1_gpt_rtl_thesis.json").read_text())
    gpt_rows = gpt_json["cycle_simulation"]["rtx_domain_witnesses"]
    gpt_wit = {w["zero_based_gate"]: w["rtl_rhs"] for w in gpt_rows}
    gpt_fp64 = {w["zero_based_gate"]: w["fp64_rhs"] for w in gpt_rows}

    # Cancellation condition number of every gate that produces a later ln argument.
    # kappa = max(|exp a|, |ln b|) / |exp a - ln b|: a correctly rounded subtract with
    # p explicit bits has error <= 2^-(p+1) * max operand, so the sign survives only if
    # 2^-(p+1) * kappa < 1 at that gate alone (upstream error comes on top).
    v = np.zeros(512); v[0] = 1; v[1:50] = prog["sample_input"]
    kappa_of_slot = {}
    kappas = []
    for lv in prog["levels"]:
        a = np.array(lv)
        ea, lb = np.exp(v[a[:, 1]]), np.log(v[a[:, 2]])
        kap = np.maximum(np.abs(ea), np.abs(lb)) / np.abs(ea - lb)
        for (d, _, r), k in zip(lv, kap):
            kappas.append(kappa_of_slot.get(r, 1.0))
        new = ea - lb
        for (d, _, _), k in zip(lv, kap):
            kappa_of_slot[d] = float(k)
        v[a[:, 0]] = new
    kappas = np.array(kappas)

    witness_rows = []
    for g, rtl in gpt_wit.items():
        witness_rows.append(dict(zero_based_gate=g, fp64_rhs=float(rhs64[g]), mp60_rhs=float(ref_rhs_f[g]),
                                 gpt_rtl_rhs=rtl, producer_cancellation_kappa=float(kappas[g]),
                                 bits_to_resolve_sign_at_producer_alone=math.ceil(math.log2(kappas[g]))))

    sweep = {}
    for mode in ("rne", "trunc"):
        rows = []
        for p in range(16, 53):
            R = lambda x, p=p: rnd_float(x, p, mode)
            out, rhs = run_dag(prog, lambda a: R(np.exp(a)), lambda b: R(safe_ln(b)),
                               lambda x, y: R(x - y), R)
            spur = int(np.sum((rhs <= 0) & (ref_rhs_f > 0)))
            rows.append(dict(p_explicit=p, spurious_traps=spur,
                             max_abs_err=float(np.max(np.abs(out - gold)))))
        sweep[mode] = rows
    lns_rows = []
    for f in range(16, 49):
        R = lambda x, f=f: rnd_lns(x, f)
        out, rhs = run_dag(prog, lambda a: R(np.exp(a)), lambda b: R(safe_ln(b)), lambda x, y: R(x - y), R)
        spur = int(np.sum((rhs <= 0) & (ref_rhs_f > 0)))
        lns_rows.append(dict(f_frac_bits=f, spurious_traps=spur, max_abs_err=float(np.max(np.abs(out - gold)))))

    def first_clean(rows, key):
        """Smallest width from which every wider width in the sweep has zero traps."""
        best = None
        for r in reversed(rows):
            if r["spurious_traps"] != 0:
                break
            best = r[key]
        return best

    at = lambda rows, key, val: next(r for r in rows if r[key] == val)
    tiny = np.sort(ref_rhs_f)[:5]
    return {
        "grade": "BOUNDED_FINITE_CHECK (one fixture ray; ideal formats are a lower bound on real datapaths)",
        "reference": "mpmath 60 digits, level-parallel physical-slot semantics, outputs match golden_fp64 to "
                     + f"{float(np.max(np.abs(np.array([float(x) for x in ref_out]) - gold))):.3e}",
        "fp64_reproduces_gpt_witness_fp64_rhs": bool(all(abs(rhs64[g] - w) <= 1e-15 * abs(w) for g, w in gpt_fp64.items())),
        "ln_arguments_total": int(rhs64.size),
        "ln_arguments_below_1e-6_mp60": int(np.sum(ref_rhs_f < 1e-6)),
        "smallest_true_ln_arguments_mp60": [float(x) for x in tiny],
        "smallest_fp64_ln_argument": float(rhs64.min()),
        "smallest_fp64_is_2_pow": math.log2(float(rhs64.min())),
        "max_producer_cancellation_kappa": float(kappas.max()),
        "bits_needed_at_worst_producer_alone": math.ceil(math.log2(kappas.max())),
        "gpt_witness_gates": witness_rows,
        "ideal_float_sweep": sweep,
        "ideal_lns_sweep": lns_rows,
        "spurious_traps_at": {
            "gpt_20bit_ideal_rne": at(sweep["rne"], "p_explicit", 20)["spurious_traps"],
            "gpt_20bit_ideal_trunc": at(sweep["trunc"], "p_explicit", 20)["spurious_traps"],
            "neon_23bit_ideal_rne": at(sweep["rne"], "p_explicit", 23)["spurious_traps"],
            "claude_lns_20frac_ideal": at(lns_rows, "f_frac_bits", 20)["spurious_traps"],
            "fp32_24bit_ideal_rne": at(sweep["rne"], "p_explicit", 24)["spurious_traps"],
            "p27_rne": at(sweep["rne"], "p_explicit", 27)["spurious_traps"],
            "p32_rne": at(sweep["rne"], "p_explicit", 32)["spurious_traps"],
        },
        "measured_rtl_traps_per_ray": {"gpt_codex1_20bit": 12, "claude1_lns_q8_20": 27,
                                         "ensemble_champion": 672 / 56, "neon1_fl32": "flag latched (count not reported)"},
        "min_bits_zero_spurious_traps": {
            "float_rne_p_explicit": first_clean(sweep["rne"], "p_explicit"),
            "float_trunc_p_explicit": first_clean(sweep["trunc"], "p_explicit"),
            "lns_frac_bits": first_clean(lns_rows, "f_frac_bits"),
        },
    }


# ---------------------------------------------------------------- CA-2 Fmax / BRAM wall
def ca2_fmax_bram():
    claude = json.loads((FPGA / "arch_claude_lns" / "report.json").read_text())
    f_claude = claude["nextpnr_ecp5_85k_cabga381"]["routed_fmax_MHz"]
    seeds = claude["nextpnr_ecp5_85k_cabga381"]["seed_sweep_MHz"]
    rtx = FIX["rtx_spheres5"]
    G, L = rtx["dag_gates"], rtx["wavefront_levels"]
    rows = {
        "gpt_1core": dict(fmax=44.23213195800781, ebr=77, gates_per_cycle=0.999938682491126, lanes=1),
        "gpt_2core_pair": dict(fmax=33.36001968383789, ebr=154, gates_per_cycle=2 * 0.999938682491126, lanes=2),
        "claude_1core_rtx_single_stream": dict(fmax=f_claude, ebr=90, gates_per_cycle=18346 / 33810, lanes=1),
        "claude_1core_jepa_x8_interleaved": dict(fmax=f_claude, ebr=90, gates_per_cycle=15576 / 19610, lanes=1),
        "neon_8lane_rtx": dict(fmax=33.78, ebr=52, gates_per_cycle=8 * G / (G + 7 * L), lanes=8),
    }
    for r in rows.values():
        r["M_EML_per_s"] = r["fmax"] * r["gates_per_cycle"]
        r["M_EML_per_s_per_EBR"] = r["M_EML_per_s"] / r["ebr"]
    return {
        "grade": "MEASURED_EDA_PNR_AND_CXXRTL (nextpnr STA + CXXRTL cycles); products are arithmetic",
        "gpt_critical_path": {"ns": 22.607999111355504, "from": "engine.leftbank.0.1.DOB4", "to": "engine.htab.0.1.ADA12",
                              "diagnosis": "slot-BRAM read data drives the bipartite-table BRAM address with no register: two DP16KD clock-to-out/setup windows in one cycle"},
        "claude_routed_fmax_MHz": f_claude,
        "claude_seed_sweep_MHz": seeds,
        "claude_seed_median_MHz": float(np.median(list(seeds.values()))),
        "claude_self_correction": "round1_claude_rtl_thesis.json still quotes 124.49 MHz (v7, seed 4) and 12 '*' operators; report.json (v8) is the current build: 128.42 MHz best seed, median 119.2, 0 '*' operators. The best seed is selected, so the honest single-seed expectation is ~119 MHz.",
        "fmax_ratio_claude_over_gpt_1core": f_claude / 44.23213195800781,
        "per_design": rows,
        "verdict": "GPT loses on Fmax (2.9x below the retimed LNS core). Neon wins block-RAM amortization: "
                   f"{rows['neon_8lane_rtx']['M_EML_per_s_per_EBR']:.2f} M-EML/s per EBR vs "
                   f"{rows['claude_1core_rtx_single_stream']['M_EML_per_s_per_EBR']:.2f} (Claude, rtx) and "
                   f"{rows['gpt_1core']['M_EML_per_s_per_EBR']:.2f} (GPT). The Claude core's 88 ROM EBR per core is its own wall.",
    }


# ---------------------------------------------------------------- CA-3 Neon CSD interpolation
def load_words(name):
    return np.array([int(l, 16) for l in (FPGA / "arch_neon_array" / name).read_text().split()], dtype=np.int64)


def decode(words):
    y0 = (words >> 13) & 0x7FFFFF
    s0 = (words >> 12) & 1
    sg1 = (words >> 10) & 3
    s1 = (words >> 7) & 7
    sg2 = (words >> 5) & 3
    s2 = (words >> 1) & 15
    return y0, s0, sg1, s1, sg2, s2


def interp_rtl(words, m23):
    """Bit-exact eml_neon_simd_cluster.v lines 104-120 / 160-174 (floor right-shifts)."""
    idx = m23 >> 13
    rem = m23 & 0x1FFF
    y0, s0, sg1, s1, sg2, s2 = (t[idx] for t in decode(words))
    t0 = np.where(s0 == 1, rem >> 1, rem)
    t1 = rem >> s1
    t2 = rem >> s2
    d1 = np.where(sg1 == 1, t1, np.where(sg1 == 2, -t1, 0))
    d2 = np.where(sg2 == 1, t2, np.where(sg2 == 2, -t2, 0))
    return y0 + t0 + d1 + d2


def csd_codebook(terms, max_shift=15):
    """All sums of <= `terms` signed powers of two 2^-s (s = 0..max_shift = 15, strictly increasing
    shifts, leading term positive) in [0.5, 1.6], with their digit lists."""
    book = {}
    frontier = [(2.0**-s, [(1, s)]) for s in range(0, 2)]
    for v, d in frontier:
        book[v] = d
    for _ in range(terms - 1):
        nxt = []
        for v, d in frontier:
            for s in range(d[-1][1] + 1, max_shift + 1):
                for sg in (-1, 1):
                    w = v + sg * 2.0**-s
                    if 0.4 < w < 1.7:
                        nxt.append((w, d + [(sg, s)]))
                        book.setdefault(w, d + [(sg, s)])
        frontier = nxt
    keys = np.array(sorted(book))
    return keys, [book[k] for k in keys]


def interp_csd(y0, slopes, m23, terms):
    """y0 + sum_k sg_k * floor(rem >> s_k): the RTL shift-only datapath with `terms` digits."""
    keys, digs = csd_codebook(terms)
    pos = np.clip(np.searchsorted(keys, slopes), 1, len(keys) - 1)
    pick = np.where(np.abs(keys[pos - 1] - slopes) <= np.abs(keys[pos] - slopes), pos - 1, pos)
    idx = m23 >> 13
    rem = m23 & 0x1FFF
    out = y0[idx].astype(np.int64)
    for k in range(terms):
        sg = np.array([digs[j][k][0] if k < len(digs[j]) else 0 for j in pick])[idx]
        sh = np.array([digs[j][k][1] if k < len(digs[j]) else 0 for j in pick])[idx]
        out = out + sg * (rem >> sh)
    return out, float(np.max(np.abs(keys[pick] - slopes)))


def ca3_neon_csd():
    m = np.arange(1 << 23, dtype=np.int64)
    exact_log = np.log2(1.0 + m / 2.0**23) * 2.0**23
    exact_exp = (np.exp2(m / 2.0**23) - 1.0) * 2.0**23
    lw, ew = load_words("log2_lut.hex"), load_words("exp2_lut.hex")
    res = {}
    i = np.arange(1024)
    for name, words, exact, fn in (("log2_1p", lw, exact_log, lambda x: np.log2(1 + x)),
                                   ("exp2_m1", ew, exact_exp, lambda x: np.exp2(x) - 1)):
        rtl = interp_rtl(words, m)
        err = rtl - exact
        worst = int(np.argmax(np.abs(err)))
        y0 = np.rint(fn(i / 1024) * 2**23).astype(np.int64)
        slopes = (fn((i + 1) / 1024) - fn(i / 1024)) * 1024
        _, ws0, wsg1, ws1, wsg2, ws2 = decode(words)
        sgn = lambda g: np.where(g == 1, 1.0, np.where(g == 2, -1.0, 0.0))
        slope_rtl = 2.0**-ws0 + sgn(wsg1) * 2.0**-ws1 + sgn(wsg2) * 2.0**-ws2
        chord_exact = y0[m >> 13] + slopes[m >> 13] * (m & 0x1FFF)  # ideal chord, exact slope, no floor
        e_chord = chord_exact - exact
        fixes = {}
        for K in (3, 4, 5, 6, 7):
            yk, slope_err = interp_csd(y0, slopes, m, K)
            fixes[f"csd{K}_free_shifts_0_15"] = dict(max_abs_err_ulp23=float(np.max(np.abs(yk - exact))),
                                                    max_slope_err=slope_err)
        # Minimax fix: 4-digit CSD slope + y0 raised by half the chord sag (one-sided chord error recentred)
        sag = np.zeros(1024)
        np.maximum.at(sag, m >> 13, np.abs(e_chord))
        y0c = y0 + np.rint(sag / 2).astype(np.int64) * (1 if name == "log2_1p" else -1)
        e7c = interp_csd(y0c, slopes, m, 7)[0] - exact
        res[name] = {
            "rtl_bit_exact_model": "eml_neon_simd_cluster.v floor shifts on gen_tables.py words",
            "rtl_max_abs_err_ulp23": float(np.max(np.abs(err))),
            "rtl_mean_err_ulp23": float(np.mean(err)),
            "rtl_worst_mantissa": worst,
            "rtl_worst_index_rem": [worst >> 13, worst & 0x1FFF],
            "decomposition_ulp23": {
                "chord_sag_exact_slope_max": float(np.max(np.abs(e_chord))),
                "csd3_slope_quantization_plus_floor_max": float(np.max(np.abs(err - e_chord))),
            },
            "rtl_worst_slope_error": float(np.max(np.abs(slope_rtl - slopes))),
            "fixes": fixes,
            "fix_csd7_plus_sag_recentre_max_abs_err_ulp23": float(np.max(np.abs(e7c))),
            "fix_csd7_plus_sag_recentre_mean_err_ulp23": float(np.mean(e7c)),
            "extra_rtl_cost_per_table": "one more 4-bit shift field + sign (6 bits/word) and one more adder input per added digit; still 0 multipliers",
        }

    # Attribution on the RTX ray: Neon-like datapath (Q8.23 fixed-point exp argument and ln
    # result, fp32 words, RNE fp32 subtract) with (a) the RTL CSD-3 tables, (b) exact tables.
    prog = FIX["rtx_spheres5"]
    gold = np.array(prog["golden_fp64_output"])
    LOG2E = 0x1715476 / 2.0**24
    LN2 = 0xB17218 / 2.0**24
    lw_t, ew_t = lw, ew

    def neon_exp(a, table):
        aq = np.trunc(a * 2**23)                     # FL32 -> Q8.23 magnitude floor, sign kept
        xq = np.floor(aq * LOG2E)                     # CSD constant shift-add, floor
        ip = np.floor(xq / 2**23)
        fr = (xq - ip * 2**23).astype(np.int64)
        mant = interp_rtl(ew_t, fr) if table == "rtl" else np.rint((np.exp2(fr / 2**23) - 1) * 2**23)
        return np.float32(np.ldexp(1.0 + mant / 2**23, ip.astype(np.int64))).astype(np.float64)

    def neon_ln(b, table):
        b32 = np.abs(b).astype(np.float32).astype(np.float64)
        b32 = np.where(b32 == 0, 2.0**-126, b32)
        mm, ee = np.frexp(b32)                       # b = (2mm) 2^(ee-1), 2mm in [1,2)
        M = np.rint((2 * mm - 1) * 2**23).astype(np.int64) & 0x7FFFFF
        lf = interp_rtl(lw_t, M) if table == "rtl" else np.rint(np.log2(1 + M / 2**23) * 2**23)
        l2 = (ee - 1) * 2**23 + lf
        return np.float32(np.floor(l2 * LN2) / 2**23).astype(np.float64)

    def f32(x):
        return np.asarray(x).astype(np.float32).astype(np.float64)

    # Per-gate local error on the fp64 operand stream (no propagation, no trap lottery).
    va = np.zeros(512); va[0] = 1; va[1:50] = prog["sample_input"]
    A, B = [], []
    for lv in prog["levels"]:
        q = np.array(lv)
        A.append(va[q[:, 1]].copy()); B.append(va[q[:, 2]].copy())
        va[q[:, 0]] = np.exp(va[q[:, 1]]) - np.log(va[q[:, 2]])
    A, B = np.concatenate(A), np.concatenate(B)
    true_e, true_l = np.exp(A), np.log(B)
    local = {}
    for table in ("rtl", "exact"):
        ee = np.abs(neon_exp(A, table) - true_e) / np.abs(true_e)
        el = np.abs(neon_ln(B, table) - true_l)
        local[table] = dict(exp_rel_err_max=float(np.max(ee)), exp_rel_err_median=float(np.median(ee)),
                            ln_abs_err_max=float(np.max(el)), ln_abs_err_median=float(np.median(el)))
    attrib = {}
    for table in ("rtl", "exact"):
        out, rhs = run_dag(prog, lambda a: neon_exp(a, table), lambda b: neon_ln(b, table),
                           lambda x, y: f32(np.float32(x) - np.float32(y)), f32)
        attrib[table] = dict(max_abs_err=float(np.max(np.abs(out - gold))), nonpositive_ln_args=int(np.sum(rhs <= 0)))
    out, _ = run_dag(prog, lambda a: f32(np.exp(a)), lambda b: f32(safe_ln(b)), lambda x, y: f32(x - y), f32)
    attrib["ideal_fp32_correctly_rounded"] = dict(max_abs_err=float(np.max(np.abs(out - gold))))
    res["rtx_attribution"] = {
        "neon_measured_cxxrtl_max_abs_err": 3.734e-4,
        "model_with_rtl_csd3_tables": attrib["rtl"],
        "model_with_exact_tables_same_fixed_point": attrib["exact"],
        "ideal_fp32": attrib["ideal_fp32_correctly_rounded"],
        "per_gate_local_error_on_fp64_operands": local,
        "interpretation": "Swapping only the tables moves the per-gate exp/ln error by the CSD term, but the propagated RTX output error is set by WHICH ln arguments flip sign (18-20 spurious traps in every <=24-bit variant): the exact-table run flips a different set late in the DAG and ends 0.49 off. The 3.734e-4 RTX number is a trap-repair lottery outcome, not an accuracy figure; the CSD defect is real but secondary to the precision floor of CA-1.",
        "note": "datapath model, not bit-exact to the Neon RTL subtract/normalise; it isolates the table term by swapping only the tables",
    }
    return res


# ---------------------------------------------------------------- CA-4 barrier vs barrel
def barrel_cycles(prog, C, lam):
    """Strict round-robin barrel over C independent copies of the program (in-order per context).
    Instruction k of context c may issue only when every source slot's producer issued >= lam
    cycles earlier; otherwise the whole barrel stalls one cycle (conservative)."""
    instr = [g for lv in prog["levels"] for g in lv]
    n = len(instr)
    # producer index per (instruction, operand): last writer of the slot before this instruction
    last_writer = {}
    deps = []
    for k, (d, l, r) in enumerate(instr):
        deps.append([last_writer[s] for s in (l, r) if s in last_writer])
        last_writer[d] = k
    # Because all contexts run the same program in lockstep phase, context c's instruction k
    # issues at T_k + c where T_k is the slot of round k. Round k starts at T_k; the producer
    # j < k of context c issued at T_j + c. Need T_k - T_j >= lam for all deps.
    T = np.zeros(n, dtype=np.int64)
    stalls = 0
    t = 0
    for k in range(n):
        need = max((T[j] + lam for j in deps[k]), default=0)
        if need > t:
            stalls += need - t
            t = need
        T[k] = t
        t += C
    cycles = t  # issue slots used
    return dict(C=C, lam=lam, issue_cycles=int(cycles), useful=int(n * C), bubbles=int(cycles - n * C),
                bubble_fraction=float((cycles - n * C) / cycles))


def ca4_barrier():
    out = {}
    measured = {"jepa_dim4": 4488, "transformer_s3": 9174, "rtx_spheres5": 23953}
    for name, prog in FIX.items():
        G, L = prog["dag_gates"], prog["wavefront_levels"]
        row = {
            "gates": G, "levels": L, "neon_cxxrtl_cycles": measured[name],
            "model_G_plus_7L": G + 7 * L, "model_matches_measured": G + 7 * L == measured[name],
            "barrier_bubbles_7L": 7 * L, "bubble_fraction_measured": 7 * L / measured[name],
            "prompt_claim_6L": 6 * L, "prompt_claim_fraction": 6 * L / measured[name],
            "min_dependent_distance_instructions": None,
            "barrel": [barrel_cycles(prog, C, 8) for C in (1, 2, 4, 6, 7, 8)],
            "barrel_lam7": [barrel_cycles(prog, C, 7) for C in (6, 7)],
        }
        out[name] = row
    out["theorem"] = ("Strict round-robin barrel over C contexts: consecutive instructions of one context are C cycles "
                      "apart, so any RAW dependency spans >= C cycles. With C >= lam (Neon spacing lam = 8 issue slots: "
                      "1 barrier issue + 7 flush, from cycles = G + 7L) no dependency can stall, for ANY DAG and any "
                      "level structure; the simulation confirms 0 bubbles at C = 8 on all three fixtures. Cost: C x the "
                      "slot file (rtx: 8 x 336 = 2688 slots = 6 x 512x36 EBR per read-port copy).")
    return out


def main():
    rep = {"CA-1_rtx_sign_flip": ca1_sign_flip(), "CA-2_fmax_bram_wall": ca2_fmax_bram(),
           "CA-3_neon_csd_interpolation": ca3_neon_csd(), "CA-4_neon_barrier_vs_barrel": ca4_barrier()}
    (HERE / "r2_witnesses.json").write_text(json.dumps(rep, indent=1) + "\n")
    c1 = rep["CA-1_rtx_sign_flip"]
    print("CA1 traps", c1["spurious_traps_at"], "min bits", c1["min_bits_zero_spurious_traps"])
    print("CA3", {k: (v.get("rtl_max_abs_err_ulp23"), v.get("fixes", {}).get("csd7_free_shifts_0_15", {}).get("max_abs_err_ulp23")) for k, v in rep["CA-3_neon_csd_interpolation"].items() if k != "rtx_attribution"})
    print("CA3 rtx", rep["CA-3_neon_csd_interpolation"]["rtx_attribution"])


if __name__ == "__main__":
    main()
