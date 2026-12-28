#!/usr/bin/env python3
"""Adversarial audit probes for the Track 3 tiles (docs/research/AUDIT_R2_TRACK3_CLAUDE.md).

  widths : re-synthesise INT8/R2 with lane + adder-tree widths trimmed to what each format needs,
           INT8/FP8 with -booth, and R2 with the accumulator actually protected by SEC-DED(39,32).
  vcd    : zero-delay gate-level VCD power on real encoded operands, instead of uniform 0.2 activity.
  seu    : multi-seed SEU with the bit-exact reference PEs, paired bootstrap on R2 vs FP8, x_s included.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

import ref_model as rm
import synth_pnr_ihp130 as sp

HERE = Path(__file__).resolve().parent
OUT = HERE / "build" / "audit"
CELLS_V = sp.LIB_IHP.parents[1] / "verilog" / "sg13g2_stdcell.v"
FORMATS = ("r2_log8_z127", "r2_log4_z7", "int8_sm", "fp8_sat")


# ---------------------------------------------------------------- variants
def _module(src: str, name: str) -> str:
    return re.search(rf"^module {name} \(.*?^endmodule", src, flags=re.M | re.S).group(0)


def _tight(src: str, tile: str, pe: str, w: int) -> str:
    """Tile + PE with a w-bit lane term and (w+4)-bit tree sum instead of 17/21."""
    p = _module(src, pe).replace(f"module {pe} ", f"module {pe}_w{w} ")
    p = p.replace("output wire signed [16:0] term", f"output wire signed [{w-1}:0] term")
    p = p.replace("{3'b000, mag}", "{1'b0, mag}")
    if w == 16:  # R2: |term| <= 2^14, so 15 magnitude bits are enough
        p = p.replace("{1'b0, mag}", "{1'b0, mag[14:0]}")
    t = _module(src, tile).replace(f"module {tile} ", f"module {tile}_tight ")
    t = t.replace("wire signed [16:0] terms", f"wire signed [{w-1}:0] terms").replace(pe + " u_pe", f"{pe}_w{w} u_pe")
    t = t.replace("adder_tree_16x17", f"adder_tree_16x{w}").replace("wire signed [20:0] tree_sum", f"wire signed [{w+3}:0] tree_sum")
    t = t.replace("{{11{tree_sum[20]}}, tree_sum}", f"{{{{{28-w}{{tree_sum[{w+3}]}}}}, tree_sum}}")
    a = _module(src, "adder_tree_16x17").replace("adder_tree_16x17", f"adder_tree_16x{w}")
    for old in (16, 17, 18, 19, 20):
        a = a.replace(f"signed [{old}:0]", f"signed [@{old - 17 + w}:0]")
    return "\n\n".join((a.replace("@", ""), p, t)) + "\n"


def _secded39() -> str:
    data_pos = [p for p in range(1, 39) if p & (p - 1)]
    enc = [f"    assign c[{p-1}] = d[{i}];" for i, p in enumerate(data_pos)]
    syn = []
    for k in range(6):
        cover = [p for p in range(1, 39) if p >> k & 1]
        enc.append(f"    assign c[{(1 << k) - 1}] = " + " ^ ".join(f"c[{p-1}]" for p in cover if p != 1 << k) + ";")
        syn.append(f"    assign s[{k}] = " + " ^ ".join(f"c[{p-1}]" for p in cover) + ";")
    dec = [f"    assign d[{i}] = c[{p-1}] ^ (odd & (s == 6'd{p}));" for i, p in enumerate(data_pos)]
    return (
        "module secded39_enc(input wire [31:0] d, output wire [38:0] c);\n" + "\n".join(enc)
        + "\n    assign c[38] = ^c[37:0];\nendmodule\n\n"
        "module secded39_dec(input wire [38:0] c, output wire [31:0] d);\n    wire [5:0] s; wire odd = ^c;\n"
        + "\n".join(syn + dec) + "\nendmodule\n"
    )


def _acc_ecc(src: str) -> str:
    t = _module(src, "tile_r2_log8_z127").replace("module tile_r2_log8_z127 ", "module tile_r2_log8_z127_accecc ")
    head = t[: t.index("    always @(posedge clk) begin\n        if (rst)         acc_reg")]
    head = head.replace("    reg signed [31:0] acc_reg;\n", "    reg [38:0] acc_cw;\n    wire signed [31:0] acc_ok;\n")
    return _secded39() + "\n" + head + """    wire signed [31:0] acc_next = rst ? 32'sd0 : en_s ? (cl_s ? tree_ext : (acc_ok + tree_ext))
                                              : cl_s ? 32'sd0 : acc_ok;
    wire [38:0] acc_cw_next;
    secded39_enc u_ae (.d(acc_next), .c(acc_cw_next));
    secded39_dec u_ad (.c(acc_cw), .d(acc_ok));
    always @(posedge clk) acc_cw <= acc_cw_next;
    assign acc_out = acc_ok;
endmodule
"""


def write_variants() -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    src = (HERE / "radhard_tiles.v").read_text()
    path = OUT / "audit_variants.v"
    path.write_text(
        "`timescale 1ns/1ps\n" + _tight(src, "tile_int8_sm_ecc", "pe_int8_sm", 15)
        + _tight(src, "tile_r2_log8_z127", "pe_r2_log8_z127", 16) + _acc_ecc(src)
    )
    return path


TILE_PORTS = (".clk(clk),.rst(rst),.w_we(we),.w_bank_sel(bs),.w_in(w),.scale_we(we),.scale_fp16_in(16'h3C00),"
              ".mac_bank_sel(mb),.clear(cl),.acc_en(en),.x_in(x)")


def check_variants(path: Path) -> str:
    """Random lockstep simulation: every variant must equal its parent tile; acc ECC must fix 39/39 flips."""
    iv, vvp = rm.find_iverilog()
    tb = OUT / "tb_variants.v"
    names = ["tile_int8_sm_ecc", "tile_int8_sm_ecc_tight", "tile_r2_log8_z127", "tile_r2_log8_z127_tight", "tile_r2_log8_z127_accecc"]
    inst = "\n".join(f"  wire [31:0] a{i}; {n} u{i}({TILE_PORTS},.acc_out(a{i}));" for i, n in enumerate(names))
    tb.write_text(f"""`timescale 1ns/1ps
module tb; reg clk=0,rst=1,we=0,bs=0,mb=0,cl=0,en=0; reg [127:0] w=0,x=0; integer i,bad=0,fixed=0;
{inst}
  always #5 clk=~clk;
  initial begin
    repeat(2) @(negedge clk); rst=0;
    for(i=0;i<20000;i=i+1) begin
      we=$random; bs=$random; mb=$random; cl=($random&7)==0; en=$random;
      w={{$random,$random,$random,$random}}; x={{$random,$random,$random,$random}};
      if((i&255)==0) begin w={{16{{8'hFF}}}}; x={{16{{8'h7F}}}}; end
      if((i&255)==9) begin w=0; x={{16{{8'h80}}}}; end
      @(negedge clk); if(a0!==a1||a2!==a3||a2!==a4) bad=bad+1;
    end
    for(i=0;i<39;i=i+1) begin u4.acc_cw=u4.acc_cw^(39'd1<<i); #0.01; if(a4===a2) fixed=fixed+1; u4.acc_cw=u4.acc_cw^(39'd1<<i); #0.01; end
    $display("VARIANTS bad=%0d fixed=%0d/39",bad,fixed); $finish; end
endmodule""")
    b = OUT / "sim_variants"
    subprocess.run([iv, "-g2005", "-o", str(b), str(HERE / "hamming22_16_secded.v"), str(HERE / "radhard_tiles.v"), str(path), str(tb)], check=True)
    out = subprocess.run([vvp, str(b)], check=True, capture_output=True, text=True).stdout.strip()
    assert "bad=0 fixed=39/39" in out, out
    return out


def probe_widths() -> dict:
    path = write_variants()
    sim = check_variants(path)
    yosys, _, orb = sp.find_tools()
    sp.BUILD = OUT / "pnr"
    sp.BUILD.mkdir(parents=True, exist_ok=True)

    def one(job):
        label, top, booth = job
        mapped = sp.BUILD / f"{label}.mapped.v"
        stat = sp.BUILD / f"{label}.stat"
        script = (f"read_verilog {HERE/'hamming22_16_secded.v'} {HERE/'radhard_tiles.v'} {path}; hierarchy -check -top {top}; "
                  f"proc; opt; synth -flatten {'-booth ' if booth else ''}-top {top}; dfflibmap -liberty {sp.LIB_IHP}; "
                  f"abc -D 15000 -liberty {sp.LIB_IHP}; opt_clean -purge; tee -q -o {stat} stat -liberty {sp.LIB_IHP}; "
                  f"rename {top} {label}; write_verilog -noattr {mapped}")
        subprocess.run([yosys, "-q", "-p", script], check=True, capture_output=True, text=True)
        r = {**sp.parse_yosys_stat(stat.read_text()), **sp.run_openroad(orb, mapped, label, threads=2)}
        return label, {"cells": r["yosys_cells"], "ffs": r["yosys_ff_cells"], "pre_area_um2": r["yosys_area_um2"],
                       "pnr_area_um2": r["pnr_area_um2"], "power_mw": r["pnr_power"]["total_mw"],
                       "crit_ns": r["pnr_overall"]["crit_period_ns"]}

    jobs = [("int8_base", "tile_int8_sm_ecc", 0), ("int8_tight", "tile_int8_sm_ecc_tight", 0),
            ("int8_booth", "tile_int8_sm_ecc", 1), ("int8_tight_booth", "tile_int8_sm_ecc_tight", 1),
            ("r2_base", "tile_r2_log8_z127", 0), ("r2_tight", "tile_r2_log8_z127_tight", 0),
            ("r2_accecc", "tile_r2_log8_z127_accecc", 0),
            ("fp8_base", "tile_fp8_sat_ecc", 0), ("fp8_booth", "tile_fp8_sat_ecc", 1)]
    with ThreadPoolExecutor(5) as ex:
        return {"variant_equivalence": sim, "tiles": dict(ex.map(one, jobs))}


# ---------------------------------------------------------------- VCD power
ENC = {"r2_log8_z127": rm.encode_r2_log8_z127, "r2_log4_z7": rm.encode_r2_log4_z7,
       "int8_sm": rm.encode_int8_sm, "fp8_sat": rm.encode_fp8_sat}
TILE = {"r2_log8_z127": "tile_r2_log8_z127", "r2_log4_z7": "tile_r2_log4_z7",
        "int8_sm": "tile_int8_sm_ecc", "fp8_sat": "tile_fp8_sat_ecc"}


def _hex(vals, bits):
    return f"{sum(int(v) << (i * bits) for i, v in enumerate(vals)):0{16 * bits // 4}x}"


def _sim_cells() -> Path:
    """Foundry combinational models + a plain FF (iverilog cannot drive the $setuphold delayed_* nets)."""
    src = CELLS_V.read_text()
    mods = [m for m in re.findall(r"^module .*?^endmodule", src, flags=re.M | re.S) if "delayed_" not in m]
    ff = ("module sg13g2_dfrbpq_1(output reg Q, input CLK, D, RESET_B);\n"
          "  always @(posedge CLK or negedge RESET_B) if (!RESET_B) Q <= 0; else Q <= D;\nendmodule\n")
    path = OUT / "cells_sim.v"
    udp = (CELLS_V.parent / "sg13g2_udp.v").read_text()
    path.write_text("`timescale 1ns/10ps\n" + udp + "\n" + "\n".join(mods) + "\n" + ff)
    return path


def _vcd_power(density: str, fmt: str, seed: int, cycles: int, cells: Path) -> float:
    iv, vvp = rm.find_iverilog()
    _, sta, _ = sp.find_tools()
    rng = np.random.default_rng(seed)
    wb = 4 if fmt == "r2_log4_z7" else 8
    xenc = ENC["r2_log8_z127"] if fmt == "r2_log4_z7" else ENC[fmt]
    rows, acc = [], 0
    for _ in range(cycles // 32):
        acc = 0
        w = rng.standard_normal(32)
        if density == "sparse_90":
            w[rng.permutation(32)[3:]] = 0.0
        we = ENC[fmt](w, np.abs(w).max())
        rows += [f"1 0 0 0 0 {_hex(we[:16], wb)} {'0'*32}", f"1 1 0 0 0 {_hex(we[16:], wb)} {'0'*32}"]
        for c in range(16):
            x = rng.standard_normal(32)
            xe = xenc(x, np.abs(x).max())
            acc += rm.tile_dot_ref(fmt, xe, we)
            for b in (0, 1):
                rows.append(f"0 0 {b} {int(c == 0 and b == 0)} 1 {'0'*(4*wb)} {_hex(xe[16*b:16*b+16], 8)}")
    tag = f"{density}_{fmt}_{seed}"
    stim, vcd, tb = OUT / f"{tag}.stim", OUT / f"{tag}.vcd", OUT / f"{tag}.tb.v"
    stim.write_text("\n".join(rows) + "\n")
    top = TILE[fmt]
    tb.write_text(f"""`timescale 1ns/1ps
module tb; reg clk=0,rst=1,we=0,bs=0,mb=0,cl=0,en=0; reg [{16*wb-1}:0] w=0; reg [127:0] x=0; integer fd; reg a,b,c,d,e; reg [{16*wb-1}:0] nw; reg [127:0] nx;
  {top} dut({TILE_PORTS}); always #10 clk=~clk;
  initial begin repeat(3) @(negedge clk); rst=0; fd=$fopen("{stim}","r"); $dumpfile("{vcd}"); $dumpvars(0,dut);
    while($fscanf(fd,"%b %b %b %b %b %h %h\\n",a,b,c,d,e,nw,nx)==7) begin we=a;bs=b;mb=c;cl=d;en=e;w=nw;x=nx; @(negedge clk); end
    en=0; repeat(2) @(negedge clk); $display("ACC %0d",$signed(dut.acc_out)); $finish; end
endmodule""")
    sim = OUT / f"{tag}.sim"
    net = HERE / "build" / "pnr" / f"{top}.mapped.v"
    subprocess.run([iv, "-g2012", "-gno-specify", "-o", str(sim), str(cells), str(net), str(tb)], check=True, capture_output=True)
    got = re.search(r"ACC (-?\d+)", subprocess.run([vvp, str(sim)], check=True, capture_output=True, text=True).stdout)
    assert int(got.group(1)) == acc, (tag, got.group(1), acc)  # netlist == reference model
    tcl = OUT / f"{tag}.tcl"
    tcl.write_text(f"""read_liberty {sp.LIB_IHP}
read_verilog {net}
link_design {top}
create_clock -name clk -period 20.0 [get_ports clk]
set_load 0.05 [all_outputs]
read_vcd -scope tb/dut {vcd}
report_activity_annotation
report_power -digits 6
exit
""")
    p = subprocess.run([sta, "-no_init", "-exit", str(tcl)], capture_output=True, text=True, check=True)
    (OUT / f"{tag}.sta.log").write_text(p.stdout + p.stderr)
    una = re.search(r"unannotated\s+(\d+)", p.stdout)
    vcd.unlink()
    assert una and int(una.group(1)) == 0, "every pin must carry VCD activity"
    return sp._parse_power(p.stdout)["total_mw"]


def probe_vcd(cycles: int = 1024, seeds=(7, 8, 9)) -> dict:
    """Weights reloaded every 32 MAC cycles; the same FP32 operands are encoded for every format.
    Post-synthesis netlist, zero-delay (no glitches), ideal clock."""
    OUT.mkdir(parents=True, exist_ok=True)
    cells = _sim_cells()
    jobs = [(d, f, s) for d in ("dense", "sparse_90") for f in FORMATS for s in seeds]
    with ThreadPoolExecutor(6) as ex:
        mw = dict(zip(jobs, ex.map(lambda j: _vcd_power(*j, cycles, cells), jobs)))
    res: dict = {"cycles_per_seed": cycles, "seeds": list(seeds)}
    for d in ("dense", "sparse_90"):
        res[d] = {f: {"mw_per_seed": [mw[d, f, s] for s in seeds],
                      "mean_mw": round(float(np.mean([mw[d, f, s] for s in seeds])), 4)} for f in FORMATS}
    return res


# ---------------------------------------------------------------- multi-seed SEU
def _lut(fmt):
    fn = {"r2_log8_z127": rm.pe_r2_log8_z127, "r2_log4_z7": rm.pe_r2_log4_z7, "int8_sm": rm.pe_int8_sm, "fp8_sat": rm.pe_fp8_sat}[fmt]
    nw = 16 if fmt == "r2_log4_z7" else 256
    return np.array([[fn(x, w) for w in range(nw)] for x in range(256)], dtype=np.int64)


def zero_flip_table() -> dict:
    """Largest |decoded weight| / peak reachable from the zero code by k bit flips."""
    val = {f: np.abs(_lut(f)[{"int8_sm": 0x7F, "fp8_sat": 0x7E}.get(f, 0)]) / rm.ACC_NORM_DIV[f] for f in FORMATS}
    zero = {"r2_log8_z127": 0x7F, "r2_log4_z7": 7, "int8_sm": 0, "fp8_sat": 0}
    return {f: {str(k): round(float(max(v[c] for c in range(len(v)) if bin(c ^ zero[f]).count("1") == k)), 5) for k in (1, 2, 3)}
            for f, v in val.items()}


def probe_seu(seeds: int = 20, trials: int = 2000, ber: float = 1e-2) -> dict:
    luts = {f: _lut(f) for f in FORMATS}
    out: dict = {"trials": seeds * trials, "ber": ber, "zero_code_k_flip_max_over_peak": zero_flip_table()}
    for density in ("sparse_90", "dense"):
        errs = {(f, s): [] for f in FORMATS for s in ("weights", "x_s", "acc")}
        clean = {f: [] for f in FORMATS}
        for seed in range(seeds):
            rng = np.random.default_rng(1000 + seed)
            for _ in range(trials):
                x, w = rng.standard_normal(32), rng.standard_normal(32)
                if density == "sparse_90":
                    w[rng.permutation(32)[3:]] = 0.0
                px, pw = np.abs(x).max(), float(np.float16(np.abs(w).max()))
                mw, mx = ((rng.random((2, 32, 8)) < ber) * (1 << np.arange(8))).sum(-1)
                macc = int(((rng.random(32) < ber) * (1 << np.arange(32, dtype=np.int64))).sum())
                for f in FORMATS:
                    xe = np.array((ENC["r2_log8_z127"] if f == "r2_log4_z7" else ENC[f])(x, px))
                    we = np.array(ENC[f](w, pw))
                    m = mw & 15 if f == "r2_log4_z7" else mw
                    k, L = pw * px / rm.ACC_NORM_DIV[f], luts[f]
                    s = int(L[xe, we].sum())
                    clean[f].append(s * k)
                    errs[f, "weights"].append((L[xe, we ^ m].sum() - s) * k)
                    errs[f, "x_s"].append((L[xe ^ mx, we].sum() - s) * k)
                    a = (s & 0xFFFFFFFF) ^ macc
                    errs[f, "acc"].append(((a - (1 << 32) if a >> 31 else a) - s) * k)
        rms = {f: float(np.sqrt(np.mean(np.square(clean[f])))) for f in FORMATS}
        nr = {f"{f}/{s}": round(float(np.sqrt(np.mean(np.square(e))) / rms[f]), 5) for (f, s), e in errs.items()}
        crash = {f: round(100 * float(np.mean(np.abs(errs[f, "acc"]) > 5 * rms[f])), 2) for f in FORMATS}
        boot = np.random.default_rng(1)
        ci = {}
        for rival in ("fp8_sat", "int8_sm"):
            a = np.square(np.array(errs["r2_log8_z127", "weights"]) / rms["r2_log8_z127"])
            b = np.square(np.array(errs[rival, "weights"]) / rms[rival])
            r = []
            for _ in range(2000):
                i = boot.integers(0, len(a), len(a))
                r.append(np.sqrt(b[i].mean() / a[i].mean()))
            ci[f"{rival}_over_r2_nrmse"] = [round(float(v), 4) for v in (np.sqrt(b.mean() / a.mean()), *np.percentile(r, [2.5, 97.5]))]
        med = {f: round(float(np.median(np.abs(errs[f, "weights"])) / rms[f]), 6) for f in FORMATS}
        out[density] = {"nrmse": nr, "acc_only_crash_pct": crash, "weights_median": med, "paired_ratio_and_ci95": ci}
    return out


if __name__ == "__main__":
    probes = {"widths": probe_widths, "vcd": probe_vcd, "seu": probe_seu}
    OUT.mkdir(parents=True, exist_ok=True)
    summary = OUT / "audit_probe_summary.json"
    data = json.loads(summary.read_text()) if summary.exists() else {}
    for name in sys.argv[1:] or probes:
        data[name] = probes[name]()
        summary.write_text(json.dumps(data, indent=2))
        print(json.dumps({name: data[name]}, indent=1))
