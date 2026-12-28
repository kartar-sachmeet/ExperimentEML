"""KT-1 Benchmark 2: 16-bit `exp(-x)` (`U4.12 -> U1.16`, 2^16 = 65,536 inputs, `<= 49/64 = 0.765625 ULP`)
using `R3_RangeRed_LinInterp_Conv` upgraded to zero-multiplier CSD-7 + pruned `c1*dx` + CSA +
Carry-Select CLA + 5-stage structural barrel shifter (all cones `k <= 9`), formally proved
end-to-end in Lean 4.19.0 against `Real.exp` with strictly `[propext, Classical.choice, Quot.sound]`.

Evaluates 3 fair arms on real IHP SG13G2 130 nm silicon (Yosys + OpenSTA + OpenROAD P&R):
  1. `exp16_r3_unpruned_flat`:  Phase 1 `R3_RangeRed_LinInterp_Conv` (`discover.py`)
  2. `exp16_r3_pruned_struct`:  CSD-7 (`x * 23637`) + pruned `4+4+4 x 4+4+3` `c1*dx` + CSA/CLA +
                                5-stage structural barrel shifter (`k <= 9`), formally proved
  3. `exp16_r3_pruned_flat`:    exact same pruned CSD-7 R3 math flattened by ABC
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from decimal import Decimal, getcontext
from pathlib import Path
from typing import Any

from . import aig_cert as ac
from . import csa_arith as ca
from . import csa_lean as cl
from . import prove_exp24_csa as pec
from . import sta_pnr as sp


def compute_exp16_r3_tables() -> tuple[list[int], list[int]]:
    """Return `(c0_tab, c1_tab)` (128 entries each: 19-bit `c0`, 12-bit `c1`) for `2^(-f)` on `[0, 1)`."""
    getcontext().prec = 80
    n_seg = 128
    h = Decimal(1) / Decimal(n_seg)
    scale_v = Decimal(1 << 19)
    c0_tab: list[int] = []
    c1_tab: list[int] = []
    for s in range(n_seg):
        f0 = Decimal(2) ** (-Decimal(s) * h)
        f1 = Decimal(2) ** (-Decimal(s + 1) * h)
        fm = Decimal(2) ** (-(Decimal(s) + Decimal("0.5")) * h)
        sag = (f0 + f1) / Decimal(2) - fm
        # -0.8 centers dropped c1_0*dx_0 limb + >>11 floor truncation
        c0_tab.append(int(((f0 - sag / Decimal(2)) * scale_v - Decimal("0.8")).to_integral_value()))
        c1_tab.append(int(((f0 - f1) * scale_v).to_integral_value()))
    return c0_tab, c1_tab


def exp16_r3_pruned_model(x: int, c0_tab: list[int], c1_tab: list[int]) -> int:
    y_fix = (x * 23637 + 128) >> 8
    k = y_fix >> 18
    seg = (y_fix >> 11) & 127
    dx = y_fix & 2047
    c0 = c0_tab[seg]
    c1 = c1_tab[seg]
    c1_0, c1_1, c1_2 = c1 & 15, (c1 >> 4) & 15, (c1 >> 8) & 15
    dx_0, dx_1, dx_2 = dx & 15, (dx >> 4) & 15, (dx >> 8) & 7
    qsum = (
        (c1_0 * dx_1 + c1_1 * dx_0)
        + 16 * (c1_0 * dx_2 + c1_1 * dx_1 + c1_2 * dx_0)
        + 256 * (c1_1 * dx_2 + c1_2 * dx_1)
        + 4096 * (c1_2 * dx_2)
    )
    term = qsum >> 7
    v0 = (c0 - term) >> 2
    sh5 = v0 >> k
    y_nz = ((sh5 >> 1) + (sh5 & 1)) & 0xFFFF
    return 65536 if x == 0 else y_nz


def _emit_rom(name: str, aw: int, dw: int, tab: list[int], kh: bool) -> str:
    attr = "(* keep_hierarchy *) " if kh else ""
    ls = [f"{attr}module {name}(input wire [{aw-1}:0] a, output reg [{dw-1}:0] y);", "  always @(*) begin", "    case (a)"]
    for i, v in enumerate(tab):
        ls.append(f"      {aw}'d{i}: y = {dw}'d{v};")
    ls.extend([f"      default: y = {dw}'d0;", "    endcase", "  end", "endmodule\n"])
    return "\n".join(ls)


def generate_exp16_r3_verilogs(c0_tab: list[int], c1_tab: list[int]) -> tuple[str, str, dict[str, Any]]:
    """Return `(pruned_struct_v, pruned_flat_v, meta)`."""
    p_lines = [
        _emit_rom("r3_c0", 7, 19, c0_tab, True),
        _emit_rom("r3_c1", 7, 12, c1_tab, True),
        "(* keep_hierarchy *) module mul_4x4 (input wire [3:0] a, input wire [3:0] b, output wire [7:0] p); assign p = a * b; endmodule\n",
        "(* keep_hierarchy *) module mul_4x3 (input wire [3:0] a, input wire [2:0] b, output wire [6:0] p); assign p = a * b; endmodule\n",
        "(* keep_hierarchy *) module nor4_1 (input wire [3:0] a, output wire y); assign y = (a == 4'd0); endmodule\n",
        "(* keep_hierarchy *) module and4_1 (input wire [3:0] a, output wire y); assign y = &a; endmodule\n",
        "(* keep_hierarchy *) module mask4_n (input wire [3:0] a, input wire z, output wire [3:0] y); assign y = z ? 4'd0 : a; endmodule\n",
        ca.emit_csa_primitives_verilog(),
        "(* keep_hierarchy *) module add4_c (input wire [3:0] a, input wire [3:0] b, input wire cin, output wire [3:0] s, output wire cout); assign {cout,s}={1'b0,a}+{1'b0,b}+{4'd0,cin}; endmodule\n",
    ]
    top = [
        "module exp16_r3_pruned_struct(input wire [15:0] x, output wire [16:0] y);",
        "  // 1. Zero-multiplier CSD-7 x * 23637 + 128 >> 8",
        "  wire [30:0] P0 = {x, 7'd0, 1'b1, 7'd0};",
        "  wire [30:0] P1 = {9'd0, x, 6'd0};",
        "  wire [30:0] P2 = {11'd0, x, 4'd0};",
        "  wire [30:0] P3 = {13'd0, x, 2'd0};",
        "  wire [30:0] P4 = {15'd0, x};",
        "  wire [30:0] N0 = {2'd0, x, 13'd0};",
        "  wire [30:0] N1 = {5'd0, x, 10'd0};",
    ]
    mcsas: list[dict[str, Any]] = []
    madds: dict[str, Any] = {}
    s1a, c1a = ca.emit_csa_step(top, mcsas, "m_l1a", ca.CsaWord("P0", 31, 7, 31), ca.CsaWord("P1", 31, 6, 22), ca.CsaWord("P2", 31, 4, 20), 31)
    s1b, c1b = ca.emit_csa_step(top, mcsas, "m_l1b", ca.CsaWord("P3", 31, 2, 18), ca.CsaWord("N0", 31, 13, 29), ca.CsaWord("N1", 31, 10, 26), 31, inv_bc=True)
    s2a, c2a = ca.emit_csa_step(top, mcsas, "m_l2a", s1a, c1a, s1b, 31)
    s3a, c3a = ca.emit_csa_step(top, mcsas, "m_l3a", s2a, c2a, c1b, 31)
    ms, mc2 = ca.emit_csa_step(top, mcsas, "m_l4", s3a, c3a, ca.CsaWord("P4", 31, 0, 16), 31)
    m_sum = ca.emit_carry_select_adder(top, madds, "m_add", ms.name, mc2.name, 31, cin=1, drop_lo_bits=8, drop_top_carry=True)
    top.extend([
        f"  wire [22:0] y_fix = {m_sum};",
        "  wire [4:0] k = y_fix[22:18];",
        "  wire [6:0] seg = y_fix[17:11];",
        "  wire [10:0] dx = y_fix[10:0];",
        "  wire [18:0] c0; wire [11:0] c1;",
        "  r3_c0 u_c0(.a(seg), .y(c0)); r3_c1 u_c1(.a(seg), .y(c1));",
        "  // 2. Pruned 4+4+4 x 4+4+3 c1*dx (drops c1_0*dx_0, all k <= 8)",
        "  wire [3:0] c1_0 = c1[3:0], c1_1 = c1[7:4], c1_2 = c1[11:8];",
        "  wire [3:0] dx_0 = dx[3:0], dx_1 = dx[7:4]; wire [2:0] dx_2 = dx[10:8];",
        "  wire [7:0] q01, q10, q11, q20, q21; wire [6:0] q02, q12, q22;",
        "  mul_4x4 u_q01(.a(c1_0), .b(dx_1), .p(q01));",
        "  mul_4x4 u_q10(.a(c1_1), .b(dx_0), .p(q10));",
        "  mul_4x3 u_q02(.a(c1_0), .b(dx_2), .p(q02));",
        "  mul_4x4 u_q11(.a(c1_1), .b(dx_1), .p(q11));",
        "  mul_4x4 u_q20(.a(c1_2), .b(dx_0), .p(q20));",
        "  mul_4x3 u_q12(.a(c1_1), .b(dx_2), .p(q12));",
        "  mul_4x4 u_q21(.a(c1_2), .b(dx_1), .p(q21));",
        "  mul_4x3 u_q22(.a(c1_2), .b(dx_2), .p(q22));",
        "  wire [18:0] Q0 = {q22, 4'd0, q01};",
        "  wire [18:0] Q1 = {3'd0, q21, q10};",
        "  wire [18:0] Q2 = {4'd0, q12, 8'd0};",
        "  wire [18:0] Q3 = {7'd0, q11, 4'd0};",
        "  wire [18:0] Q4 = {7'd0, q20, 4'd0};",
        "  wire [18:0] Q5 = {8'd0, q02, 4'd0};",
    ])
    q1a, qc1a = ca.emit_csa_step(top, mcsas, "q_l1a", ca.CsaWord("Q0", 19, 0, 19), ca.CsaWord("Q1", 19, 0, 16), ca.CsaWord("Q2", 19, 8, 15), 19)
    q1b, qc1b = ca.emit_csa_step(top, mcsas, "q_l1b", ca.CsaWord("Q3", 19, 4, 12), ca.CsaWord("Q4", 19, 4, 12), ca.CsaWord("Q5", 19, 4, 11), 19)
    q2a, qc2a = ca.emit_csa_step(top, mcsas, "q_l2a", q1a, qc1a, q1b, 19)
    qs, qc2 = ca.emit_csa_step(top, mcsas, "q_l3", q2a, qc2a, qc1b, 19)
    q_sum = ca.emit_carry_select_adder(top, madds, "q_add", qs.name, qc2.name, 19, cin=0, drop_lo_bits=7, drop_top_carry=True)
    top.append(f"  wire [11:0] term = {q_sum};")
    top.append("  wire [18:0] nterm = ~{7'd0, term};")
    v_sum = ca.emit_carry_select_adder(top, madds, "v_sub", "c0", "nterm", 19, cin=1, drop_lo_bits=2, drop_top_carry=True)
    top.append(f"  wire [16:0] v0 = {v_sum};")

    # 5-stage structural barrel shifter (sh1..sh5)
    prev = "v0"
    for st_i, sh_amt in enumerate([1, 2, 4, 8, 16]):
        sn = f"sh{st_i + 1}"
        parts = []
        for bi in range(4):
            lo, hi = 4 * bi, 4 * bi + 3
            s1_lo, s1_hi = lo + sh_amt, hi + sh_amt
            if s1_lo >= 17:
                s1_e = "4'd0"
            elif s1_hi >= 17:
                zbits = s1_hi - 16
                s1_e = f"{{{zbits}'d0, {prev}[16:{s1_lo}]}}"
            else:
                s1_e = f"{prev}[{s1_hi}:{s1_lo}]"
            top.append(f"  wire [3:0] {sn}_s{bi}; sel4 u_{sn}_s{bi}(.s0({prev}[{hi}:{lo}]), .s1({s1_e}), .sel(k[{st_i}]), .y({sn}_s{bi}));")
            parts.append(f"{sn}_s{bi}")
        top.append(f"  wire {sn}_s4; sel1 u_{sn}_s4(.s0({prev}[16]), .s1(1'd0), .sel(k[{st_i}]), .y({sn}_s4));")
        parts.append(f"{sn}_s4")
        top.append(f"  wire [16:0] {sn} = {{{', '.join(reversed(parts))}}};")
        prev = sn

    top.extend([
        "  wire [3:0] r0, r1, r2, r3; wire rc0, rc1, rc2;",
        "  add4_c u_inc0(.a(sh5[4:1]),  .b(4'd0), .cin(sh5[0]), .s(r0), .cout(rc0));",
        "  add4_c u_inc1(.a(sh5[8:5]),  .b(4'd0), .cin(rc0),    .s(r1), .cout(rc1));",
        "  add4_c u_inc2(.a(sh5[12:9]), .b(4'd0), .cin(rc1),    .s(r2), .cout(rc2));",
        "  add4_c_nc u_inc3(.a(sh5[16:13]), .b(4'd0), .cin(rc2), .s(r3));",
        "  wire [15:0] y_nz = {r3, r2, r1, r0};",
        "  wire z0, z1, z2, z3, is_z;",
        "  nor4_1 u_z0(.a(x[3:0]), .y(z0)); nor4_1 u_z1(.a(x[7:4]), .y(z1));",
        "  nor4_1 u_z2(.a(x[11:8]), .y(z2)); nor4_1 u_z3(.a(x[15:12]), .y(z3));",
        "  and4_1 u_is_z(.a({z3,z2,z1,z0}), .y(is_z));",
        "  wire [3:0] ym0, ym1, ym2, ym3;",
        "  mask4_n u_ym0(.a(y_nz[3:0]), .z(is_z), .y(ym0));",
        "  mask4_n u_ym1(.a(y_nz[7:4]), .z(is_z), .y(ym1));",
        "  mask4_n u_ym2(.a(y_nz[11:8]), .z(is_z), .y(ym2));",
        "  mask4_n u_ym3(.a(y_nz[15:12]), .z(is_z), .y(ym3));",
        "  assign y = {is_z, ym3, ym2, ym1, ym0};",
        "endmodule\n",
    ])
    p_src = "\n".join(p_lines + top)
    pf_src = p_src.replace("(* keep_hierarchy *)", "").replace("module exp16_r3_pruned_struct", "module exp16_r3_pruned_flat")
    meta = {"csas": mcsas, "adders": madds, "m_sum": m_sum, "q_sum": q_sum, "v_sum": v_sum}
    return p_src, pf_src, meta


def _lit_list(lits: list[int]) -> str:
    return "[" + ", ".join(str(x) for x in lits) + "]"


def _bit_expr(lit: int) -> str:
    return f"(bif litB s {lit} then 1 else 0)"


def _register_cla_adder_cones(
    ext: ac.FlatAigConeExtractor, add_cone, aname: str, ameta: dict[str, Any], b_fill_lit: int
) -> None:
    w = ameta["width"]
    a_l = cl.net_lits_pad(ext, f"{aname}_a", w, fill_lit=0)
    b_l = cl.net_lits_pad(ext, f"{aname}_b", w, fill_lit=b_fill_lit)
    cin = ameta["cin"]
    drop_lo = ameta["drop_lo_bits"]
    b0_sw = ameta["blocks"][0][1]
    bc1_l = ext.net_lits(f"{aname}_bc1")
    v2p0: dict[int, int] = {}
    inu0: list[int] = []
    am0 = cl.emit_generic_cone_in_map(a_l[0:b0_sw], v2p0, inu0)
    bm0 = cl.emit_generic_cone_in_map(b_l[0:b0_sw], v2p0, inu0)
    if drop_lo == 0:
        s0_l = ext.net_lits(f"{aname}_b0_s")
        ci = add_cone(
            f"{aname}_b0", inu0, s0_l + bc1_l,
            lambda inp, am=am0, bm=bm0, cin=cin: cl.eval_omap_py(am, inp) + cl.eval_omap_py(bm, inp) + cin,
            f"(fun v => ({cl.omap_to_lean(am0)}) + ({cl.omap_to_lean(bm0)}) + {cin})",
        )
        ameta["b0_cone"] = (ci, inu0, s0_l, bc1_l, am0, bm0)
    else:
        ci = add_cone(
            f"{aname}_b0", inu0, bc1_l,
            lambda inp, am=am0, bm=bm0, cin=cin, sw=b0_sw: (cl.eval_omap_py(am, inp) + cl.eval_omap_py(bm, inp) + cin) >> sw,
            f"(fun v => (({cl.omap_to_lean(am0)}) + ({cl.omap_to_lean(bm0)}) + {cin}) / {1<<b0_sw})",
        )
        ameta["b0_cone"] = (ci, inu0, None, bc1_l, am0, bm0)

    cla_bis = {bi for cg in ameta["cla_groups"] for bi in cg["blocks"]}
    for db in ameta["dual_blocks"]:
        boff, bsw, bn, bi = db["off"], db["sw"], db["bn"], db["bi"]
        v2pd: dict[int, int] = {}
        inud: list[int] = []
        amd = cl.emit_generic_cone_in_map(a_l[boff : boff + bsw], v2pd, inud)
        bmd = cl.emit_generic_cone_in_map(b_l[boff : boff + bsw], v2pd, inud)
        if db.get("cout_only"):
            c0d, c1d = ext.net_lits(f"{bn}_c0"), ext.net_lits(f"{bn}_c1")
            db["dual_cone"] = (
                add_cone(
                    f"{bn}_dual", inud, c0d + c1d,
                    lambda inp, am=amd, bm=bmd, sw=bsw: ((cl.eval_omap_py(am, inp) + cl.eval_omap_py(bm, inp)) >> sw) + 2 * ((cl.eval_omap_py(am, inp) + cl.eval_omap_py(bm, inp) + 1) >> sw),
                    f"(fun v => let a := {cl.omap_to_lean(amd)}; let b := {cl.omap_to_lean(bmd)}; (a + b) / {1<<bsw} + 2 * ((a + b + 1) / {1<<bsw}))",
                ),
                inud, c0d, c1d, amd, bmd,
            )
            continue
        s0d, s1d = ext.net_lits(f"{bn}_s0"), ext.net_lits(f"{bn}_s1")
        if bi not in cla_bis and ameta["drop_top_carry"]:
            db["sum_only"] = True
            sh_s = 1 << bsw
            db["dual_cone"] = (
                add_cone(
                    f"{bn}_dual", inud, s0d + s1d,
                    lambda inp, am=amd, bm=bmd, sh_s=sh_s: ((cl.eval_omap_py(am, inp) + cl.eval_omap_py(bm, inp)) % sh_s) + sh_s * ((cl.eval_omap_py(am, inp) + cl.eval_omap_py(bm, inp) + 1) % sh_s),
                    f"(fun v => let a := {cl.omap_to_lean(amd)}; let b := {cl.omap_to_lean(bmd)}; ((a + b) % {sh_s}) + {sh_s} * ((a + b + 1) % {sh_s}))",
                ),
                inud, s0d, None, s1d, None, amd, bmd,
            )
        else:
            c0d, c1d = ext.net_lits(f"{bn}_c0"), ext.net_lits(f"{bn}_c1")
            sh = 1 << (bsw + 1)
            db["dual_cone"] = (
                add_cone(
                    f"{bn}_dual", inud, s0d + c0d + s1d + c1d,
                    lambda inp, am=amd, bm=bmd, sh=sh: (cl.eval_omap_py(am, inp) + cl.eval_omap_py(bm, inp)) + sh * (cl.eval_omap_py(am, inp) + cl.eval_omap_py(bm, inp) + 1),
                    f"(fun v => let a := {cl.omap_to_lean(amd)}; let b := {cl.omap_to_lean(bmd)}; (a + b) + {sh} * (a + b + 1))",
                ),
                inud, s0d, c0d, s1d, c1d, amd, bmd,
            )
        bc_in = ext.net_lits(f"{aname}_bc{db['bi']}")
        v2ps: dict[int, int] = {}
        inus: list[int] = []
        s0m = cl.emit_generic_cone_in_map(s0d, v2ps, inus)
        s1m = cl.emit_generic_cone_in_map(s1d, v2ps, inus)
        selm = cl.emit_generic_cone_in_map(bc_in, v2ps, inus)
        sout = ext.net_lits(f"{bn}_s")
        db["sel_cone"] = (
            add_cone(
                f"{bn}_sel", inus, sout,
                lambda inp, s0m=s0m, s1m=s1m, selm=selm: cl.eval_omap_py(s1m, inp) if cl.eval_omap_py(selm, inp) else cl.eval_omap_py(s0m, inp),
                f"(fun v => if ({cl.omap_to_lean(selm)}) = 0 then ({cl.omap_to_lean(s0m)}) else ({cl.omap_to_lean(s1m)}))",
            ),
            inus, sout, s0m, s1m, selm, bc_in,
        )

    for cg in ameta["cla_groups"]:
        gn = cg["name"]
        cin_l = ext.net_lits(cg["cin"])
        c0_ls = [ext.net_lits(f"{aname}_b{bi}_c0")[0] for bi in cg["blocks"]]
        c1_ls = [ext.net_lits(f"{aname}_b{bi}_c1")[0] for bi in cg["blocks"]]
        out_ls = [ext.net_lits(oc)[0] for oc in cg["out_carries"]]
        v2pc: dict[int, int] = {}
        inuc: list[int] = []
        c0ms = [cl.emit_generic_cone_in_map([l], v2pc, inuc) for l in c0_ls]
        c1ms = [cl.emit_generic_cone_in_map([l], v2pc, inuc) for l in c1_ls]
        cinm = cl.emit_generic_cone_in_map(cin_l, v2pc, inuc)
        g = len(cg["blocks"])

        def cla_py(inp: int, c0ms=c0ms, c1ms=c1ms, cinm=cinm, g=g) -> int:
            cur = cl.eval_omap_py(cinm, inp)
            r = 0
            for j in range(g):
                cur = cl.eval_omap_py(c1ms[j], inp) if cur else cl.eval_omap_py(c0ms[j], inp)
                r |= cur << j
            return r

        lets = [f"let c_in := {cl.omap_to_lean(cinm)}"]
        prev = "c_in"
        terms = []
        for j in range(g):
            lets.append(f"let b{j} := if {prev} = 0 then ({cl.omap_to_lean(c0ms[j])}) else ({cl.omap_to_lean(c1ms[j])})")
            prev = f"b{j}"
            terms.append(f"b{j}" if j == 0 else f"{1<<j} * b{j}")
        cg["cla_cone"] = (
            add_cone(gn, inuc, out_ls, cla_py, "(fun v => " + "; ".join(lets) + "; " + " + ".join(terms) + ")"),
            inuc, out_ls, c0_ls, c1_ls, cin_l, c0ms, c1ms, cinm,
        )

    if ameta["last_1b"] is not None:
        l1 = ameta["last_1b"]
        loff = l1["off"]
        ln = l1["name"]
        cin_l = ext.net_lits(l1["cin"])
        v2p4: dict[int, int] = {}
        inu4: list[int] = []
        am4 = cl.emit_generic_cone_in_map([a_l[loff]], v2p4, inu4)
        bm4 = cl.emit_generic_cone_in_map([b_l[loff]], v2p4, inu4)
        cm4 = cl.emit_generic_cone_in_map(cin_l, v2p4, inu4)
        out4 = ext.net_lits(f"{ln}_s")
        l1["cone"] = (
            add_cone(
                ln, inu4, out4,
                lambda inp, am4=am4, bm4=bm4, cm4=cm4: (cl.eval_omap_py(am4, inp) + cl.eval_omap_py(bm4, inp) + cl.eval_omap_py(cm4, inp)) & 1,
                f"(fun v => (({cl.omap_to_lean(am4)}) + ({cl.omap_to_lean(bm4)}) + ({cl.omap_to_lean(cm4)})) % 2)",
            ),
            inu4, out4, am4, bm4, cm4, [a_l[loff]], [b_l[loff]], cin_l,
        )


def _extract_cones_exp16_r3(
    ext: ac.FlatAigConeExtractor, c0_tab: list[int], c1_tab: list[int], meta: dict[str, Any]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cones: list[dict[str, Any]] = []

    def add_cone(name: str, in_lits: list[int], out_lits: list[int], spec_py, spec_lean: str) -> int:
        gvars = ext.extract_cone(in_lits, out_lits)
        ext.verify_cone_python(in_lits, out_lits, gvars, spec_py)
        idx = len(cones)
        cones.append({
            "idx": idx, "name": name, "in_lits": list(in_lits), "out_lits": list(out_lits),
            "gate_vars": gvars, "spec_lean": spec_lean,
        })
        return idx

    refs: dict[str, Any] = {}
    for st in meta["csas"]:
        cl.register_csa_step_cones(ext, add_cone, st)

    _register_cla_adder_cones(ext, add_cone, "m_add", meta["adders"]["m_add"], b_fill_lit=0)
    _register_cla_adder_cones(ext, add_cone, "q_add", meta["adders"]["q_add"], b_fill_lit=0)
    _register_cla_adder_cones(ext, add_cone, "v_sub", meta["adders"]["v_sub"], b_fill_lit=1)

    seg_l = ext.net_lits("seg")
    c0_l = ext.net_lits("c0")
    c1_l = ext.net_lits("c1")
    refs["c0_cone"] = add_cone("rom_c0", seg_l, c0_l, lambda v: c0_tab[v], "c0Tab")
    refs["c1_cone"] = add_cone("rom_c1", seg_l, c1_l, lambda v: c1_tab[v], "c1Tab")

    refs["q_mults"] = {}
    for qn, ae, be, wa, wb in [
        ("q01", "c1_0", "dx_1", 4, 4), ("q10", "c1_1", "dx_0", 4, 4),
        ("q02", "c1_0", "dx_2", 4, 3), ("q11", "c1_1", "dx_1", 4, 4),
        ("q20", "c1_2", "dx_0", 4, 4), ("q12", "c1_1", "dx_2", 4, 3),
        ("q21", "c1_2", "dx_1", 4, 4), ("q22", "c1_2", "dx_2", 4, 3),
    ]:
        al, bl = ext.net_lits(ae), ext.net_lits(be)
        ol = ext.net_lits(qn)
        v2p: dict[int, int] = {}
        inu: list[int] = []
        am = cl.emit_generic_cone_in_map(al, v2p, inu)
        bm = cl.emit_generic_cone_in_map(bl, v2p, inu)
        ci = add_cone(
            f"m_{qn}", inu, ol,
            lambda inp, am=am, bm=bm: cl.eval_omap_py(am, inp) * cl.eval_omap_py(bm, inp),
            f"(fun v => ({cl.omap_to_lean(am)}) * ({cl.omap_to_lean(bm)}))",
        )
        refs["q_mults"][qn] = (ci, inu, ol, al, bl, am, bm)

    # 5-stage barrel shifter cones
    k_l = ext.net_lits("k")
    refs["sh_stages"] = []
    prev_name = "v0"
    for st_i, sh_amt in enumerate([1, 2, 4, 8, 16]):
        sn = f"sh{st_i + 1}"
        prev_l = cl.net_lits_pad(ext, prev_name, 17, fill_lit=0)
        shifted_l = prev_l[sh_amt:] + [0] * sh_amt
        sel_l = [k_l[st_i]]
        stage_cones = []
        for bi in range(5):
            lo = 4 * bi
            sw = 4 if bi < 4 else 1
            s0_l = prev_l[lo : lo + sw]
            s1_l = shifted_l[lo : lo + sw]
            out_l = ext.net_lits(f"{sn}_s{bi}")
            v2p: dict[int, int] = {}
            inu: list[int] = []
            s0m = cl.emit_generic_cone_in_map(s0_l, v2p, inu)
            s1m = cl.emit_generic_cone_in_map(s1_l, v2p, inu)
            selm = cl.emit_generic_cone_in_map(sel_l, v2p, inu)
            ci = add_cone(
                f"{sn}_s{bi}", inu, out_l,
                lambda inp, s0m=s0m, s1m=s1m, selm=selm: cl.eval_omap_py(s1m, inp) if cl.eval_omap_py(selm, inp) else cl.eval_omap_py(s0m, inp),
                f"(fun v => if ({cl.omap_to_lean(selm)}) = 0 then ({cl.omap_to_lean(s0m)}) else ({cl.omap_to_lean(s1m)}))",
            )
            stage_cones.append((ci, inu, out_l, s0_l, s1_l, sel_l, s0m, s1m, selm))
        refs["sh_stages"].append((sn, prev_name, sh_amt, sel_l[0], stage_cones))
        prev_name = sn

    # Rounding incrementer u_inc0..3
    sh5_l = cl.net_lits_pad(ext, "sh5", 17, fill_lit=0)
    refs["inc_cones"] = []
    cin_prev = [sh5_l[0]]
    for bi in range(4):
        a_sl = sh5_l[1 + 4 * bi : 1 + 4 * bi + 4]
        r_l = ext.net_lits(f"r{bi}")
        rc_l = ext.net_lits(f"rc{bi}") if bi < 3 else None
        v2p: dict[int, int] = {}
        inu: list[int] = []
        am = cl.emit_generic_cone_in_map(a_sl, v2p, inu)
        cm = cl.emit_generic_cone_in_map(cin_prev, v2p, inu)
        if bi < 3:
            ci = add_cone(
                f"inc{bi}", inu, r_l + rc_l,
                lambda inp, am=am, cm=cm: cl.eval_omap_py(am, inp) + cl.eval_omap_py(cm, inp),
                f"(fun v => ({cl.omap_to_lean(am)}) + ({cl.omap_to_lean(cm)}))",
            )
        else:
            ci = add_cone(
                f"inc{bi}", inu, r_l,
                lambda inp, am=am, cm=cm: (cl.eval_omap_py(am, inp) + cl.eval_omap_py(cm, inp)) & 15,
                f"(fun v => (({cl.omap_to_lean(am)}) + ({cl.omap_to_lean(cm)})) % 16)",
            )
        refs["inc_cones"].append((ci, inu, r_l, rc_l, a_sl, cin_prev, am, cm))
        cin_prev = rc_l if rc_l is not None else []

    # Zero detector u_z0..3, u_is_z
    x_l = ext.net_lits("x")
    refs["z_cones"] = []
    z_lits = []
    for bi in range(4):
        xl = x_l[4 * bi : 4 * bi + 4]
        zl = ext.net_lits(f"z{bi}")
        z_lits.append(zl[0])
        ci = add_cone(f"z{bi}", xl, zl, lambda v: 1 if v == 0 else 0, "(fun v => if v = 0 then 1 else 0)")
        refs["z_cones"].append((ci, xl, zl))
    is_z_l = ext.net_lits("is_z")
    v2pz: dict[int, int] = {}
    inuz: list[int] = []
    zms = [cl.emit_generic_cone_in_map([zl], v2pz, inuz) for zl in z_lits]
    refs["is_z_cone"] = (
        add_cone(
            "is_z", inuz, is_z_l,
            lambda inp, zms=zms: 1 if all(cl.eval_omap_py(m, inp) == 1 for m in zms) else 0,
            "(fun v => if (" + " + ".join(f"({cl.omap_to_lean(m)})" for m in zms) + ") = 4 then 1 else 0)",
        ),
        inuz, is_z_l, z_lits, zms,
    )

    # Mask u_ym0..3
    ynz_l = ext.net_lits("y_nz")
    refs["ym_cones"] = []
    for bi in range(4):
        al = ynz_l[4 * bi : 4 * bi + 4]
        ol = ext.net_lits(f"ym{bi}")
        v2pm: dict[int, int] = {}
        inum: list[int] = []
        am = cl.emit_generic_cone_in_map(al, v2pm, inum)
        zm = cl.emit_generic_cone_in_map(is_z_l, v2pm, inum)
        ci = add_cone(
            f"ym{bi}", inum, ol,
            lambda inp, am=am, zm=zm: 0 if cl.eval_omap_py(zm, inp) else cl.eval_omap_py(am, inp),
            f"(fun v => if ({cl.omap_to_lean(zm)}) = 0 then ({cl.omap_to_lean(am)}) else 0)",
        )
        refs["ym_cones"].append((ci, inum, ol, al, is_z_l, am, zm))

    return cones, refs


def _emit_packed_word(ext: ac.FlatAigConeExtractor, hname: str, full_lits: list[int], parts: list[tuple[str, int, list[int]]]) -> list[str]:
    """Prove `word full_lits = sum (2^sh * val_part)` using ONLY `word_map_append`!
    `parts`: sorted non-overlapping list of `(kind, shift, lits)` where `kind` in `("var", "const128")`.
    """
    rhs_terms = []
    chunks = []
    pos = 0
    for kind, sh, pl in parts:
        if sh > pos:
            chunks.append(("zero", pos, full_lits[pos:sh]))
        chunks.append((kind, sh, pl))
        if kind == "var":
            t = f"word ({_lit_list(pl)}.map (litB s))"
            rhs_terms.append(t if sh == 0 else f"{1<<sh} * {t}")
        elif kind == "const1":
            rhs_terms.append(str(1 << sh))
        pos = sh + len(pl)
    if pos < len(full_lits):
        chunks.append(("zero", pos, full_lits[pos:]))
    ls = [f"  have {hname} : word ({_lit_list(full_lits)}.map (litB s)) = {' + '.join(rhs_terms)} := by", "    clear * - hs0"]
    rem = list(full_lits)
    for ci, (ck, coff, clits) in enumerate(chunks[:-1]):
        tail = rem[len(clits):]
        ls.append(f"    have hs_{ci} : word ({_lit_list(rem)}.map (litB s)) = word ({_lit_list(clits)}.map (litB s)) + {1<<len(clits)} * word ({_lit_list(tail)}.map (litB s)) := word_map_append s {_lit_list(clits)} {_lit_list(tail)}")
        if ck == "zero":
            ls.append(f"    have hz_{ci} : word ({_lit_list(clits)}.map (litB s)) = 0 := by simp [word, litB, hs0]")
        elif ck == "const1":
            ls.append(f"    have hc_{ci} : word ({_lit_list(clits)}.map (litB s)) = 1 := by simp [word, litB, hs0]")
        rem = tail
    if chunks[-1][0] == "zero":
        ls.append(f"    have hz_last : word ({_lit_list(rem)}.map (litB s)) = 0 := by simp [word, litB, hs0]")
    elif chunks[-1][0] == "const1":
        ls.append(f"    have hc_last : word ({_lit_list(rem)}.map (litB s)) = 1 := by simp [word, litB, hs0]")
    ls.append("    omega")
    return ls


def generate_exp16_r3_lean(
    aag_filename: str,
    ext: ac.FlatAigConeExtractor,
    c0_tab: list[int],
    c1_tab: list[int],
    meta: dict[str, Any],
    cones: list[dict[str, Any]],
    refs: dict[str, Any],
    *,
    stub_cones: bool = False,
) -> tuple[str, str]:
    """Return `(spec_lean_txt, proof_lean_txt)` — split so `Spec` imports ONLY `AigCore` (0 Mathlib!)."""
    syms = [f"i{i} x[{i}]" for i in range(16)] + [f"o{i} y[{i}]" for i in range(17)]
    x_l = ext.net_lits("x")
    y_l = ext.net_lits("y")
    dep = max(1, (ext.aag.ni + 1 + ext.aag.na).bit_length())

    out: list[str] = [
        "import AigCore",
        "",
        "namespace VerifiedMathHW.Exp16R3",
        "open VerifiedMathHW",
        "",
        f'def aagExp16R3 : String := include_str "{aag_filename}"',
        f"def wantSymsExp16R3 : List (List Nat) := {cl.syms_to_lean_ascii(syms)}",
        f"def wantOutsExp16R3 : List Nat := {_lit_list(y_l)}",
        f"def c0List : List Nat := [{', '.join(str(v) for v in c0_tab)}]",
        f"def c1List : List Nat := [{', '.join(str(v) for v in c1_tab)}]",
        "def c0Tab (i : Nat) : Nat := c0List.getD i 0",
        "def c1Tab (i : Nat) : Nat := c1List.getD i 0",
        "",
    ]
    out.extend(cl.emit_csa_spec_defs())
    for c in cones:
        idx = c["idx"]
        out.append(f"def c{idx}_in : List Nat := {_lit_list(c['in_lits'])}")
        out.append(f"def c{idx}_out : List Nat := {_lit_list(c['out_lits'])}")
        out.append(f"def c{idx}_gvs : List Nat := {_lit_list(c['gate_vars'])}")
        out.append(f"def c{idx}_spec : Nat → Nat := {c['spec_lean']}")
    out.append("")
    out.append("def exp16R3Cones : List (List Nat × List Nat × List Nat × (Nat → Nat)) := [")
    for i, c in enumerate(cones):
        idx = c["idx"]
        out.append(f"  (c{idx}_in, c{idx}_out, c{idx}_gvs, c{idx}_spec){',' if i < len(cones)-1 else ''}")
    out.append("]")
    out.append(f"def dep : Nat := {dep}")
    out.append("")
    out.append("set_option maxHeartbeats 0 in")
    if stub_cones:
        out.append("theorem checkExp16R3Cones : checkCircuitCones dep aagExp16R3 16 17 wantSymsExp16R3 wantOutsExp16R3 exp16R3Cones = true := sorry")
    else:
        out.append("theorem checkExp16R3Cones : checkCircuitCones dep aagExp16R3 16 17 wantSymsExp16R3 wantOutsExp16R3 exp16R3Cones = true := by")
        out.append("  decide +kernel")
    out.append("")
    out.extend(cl.emit_csa_lean_helpers())
    out.extend([
        "private lemma csa_mod_eq {S C_lo c_top A B C W : Nat}",
        "    (hsum : S + 2 * (C_lo + 2 ^ (W - 1) * c_top) = A + B + C) (hW : 1 ≤ W) :",
        "    (S + 2 * C_lo) % 2 ^ W = (A + B + C) % 2 ^ W := by",
        "  have hpow : 2 * 2 ^ (W - 1) = 2 ^ W := by cases W with | zero => omega | succ k => simp [Nat.pow_succ, Nat.mul_comm]",
        "  have heq : S + 2 * C_lo + 2 ^ W * c_top = A + B + C := by",
        "    have : 2 * (C_lo + 2 ^ (W - 1) * c_top) = 2 * C_lo + 2 ^ W * c_top := by rw [Nat.mul_add, ← Nat.mul_assoc, hpow]",
        "    omega",
        "  rw [← heq, Nat.add_mul_mod_self_left]",
        "",
        "private lemma invbc_mod_chain {S C_lo c_top A B C W : Nat}",
        "    (hsum : S + 2 * (C_lo + 2 ^ (W - 1) * c_top) + B + C = A + 2 * (2 ^ W - 1))",
        "    (hW : 1 ≤ W) :",
        "    (S + (1 + 2 * C_lo) + 1 + B + C) % 2 ^ W = A % 2 ^ W := by",
        "  have hpow : 2 * 2 ^ (W - 1) = 2 ^ W := by cases W with | zero => omega | succ k => simp [Nat.pow_succ, Nat.mul_comm]",
        "  have h1le : 1 ≤ 2 ^ W := Nat.one_le_two_pow",
        "  have heq : S + (1 + 2 * C_lo) + 1 + B + C + 2 ^ W * c_top = A + 2 ^ W * 2 := by",
        "    have : 2 * (C_lo + 2 ^ (W - 1) * c_top) = 2 * C_lo + 2 ^ W * c_top := by rw [Nat.mul_add, ← Nat.mul_assoc, hpow]",
        "    omega",
        "  have h1 := congrArg (· % 2 ^ W) heq",
        "  simp only [Nat.add_mul_mod_self_left] at h1; exact h1",
        "",
        "private lemma qsum_bound {p01 p10 p02 p11 p20 p12 p21 p22 : Nat}",
        "    (h01 : p01 ≤ 225) (h10 : p10 ≤ 225) (h02 : p02 ≤ 105) (h11 : p11 ≤ 225)",
        "    (h20 : p20 ≤ 225) (h12 : p12 ≤ 105) (h21 : p21 ≤ 225) (h22 : p22 ≤ 105) :",
        "    (p01 + p10) + 16 * (p02 + p11 + p20) + 256 * (p12 + p21) + 4096 * p22 < 2 ^ 19 := by omega",
        "",
        "private lemma qsum_reassoc (p01 p10 p02 p11 p20 p12 p21 p22 : Nat) :",
        "    (p01 + 4096 * p22) + (p10 + 256 * p21) + 256 * p12 + 16 * p11 + 16 * p20 + 16 * p02 =",
        "    (p01 + p10) + 16 * (p02 + p11 + p20) + 256 * (p12 + p21) + 4096 * p22 := by omega",
        "",
        "private lemma split3_limbs {W a b c M1 M2 : Nat}",
        "    (h : W = a + M1 * b + M1 * M2 * c) (ha : a < M1) (hb : b < M2) :",
        "    a = W % M1 ∧ b = (W / M1) % M2 ∧ c = W / (M1 * M2) := by",
        "  have h1 : 0 < M1 := by omega",
        "  have h2 : 0 < M2 := by omega",
        "  have hfac : W = a + M1 * (b + M2 * c) := by",
        "    rw [h, Nat.mul_add, ← Nat.mul_assoc, Nat.add_assoc]",
        "  refine ⟨?_, ?_, ?_⟩",
        "  · rw [hfac, Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt ha]",
        "  · rw [hfac, Nat.add_mul_div_left _ _ h1, Nat.div_eq_of_lt ha, Nat.zero_add,",
        "        Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt hb]",
        "  · rw [hfac, ← Nat.div_div_eq_div_mul, Nat.add_mul_div_left _ _ h1, Nat.div_eq_of_lt ha,",
        "        Nat.zero_add, Nat.add_mul_div_left _ _ h2, Nat.div_eq_of_lt hb, Nat.zero_add]",
        "",
        "private lemma mod_sub_cancel {X P N M : Nat}",
        "    (h : (X + N) % M = P % M) (hle : N ≤ P) (hlt : P - N < M) :",
        "    X % M = P - N := by",
        "  have h1 : (X + N) % M = ((P - N) + N) % M := by rw [Nat.sub_add_cancel hle]; exact h",
        "  have h2 : (X % M + N) % M = (P - N + N) % M := by rw [Nat.mod_add_mod]; exact h1",
        "  have hpos : 0 < M := by omega",
        "  have hxm : X % M < M := Nat.mod_lt X hpos",
        "  have hq : ∀ a b, a < M → b < M → (a + N) % M = (b + N) % M → a = b := by",
        "    intro a b ha hb heq",
        "    have ha1 := Nat.div_add_mod (a + N) M",
        "    have hb1 := Nat.div_add_mod (b + N) M",
        "    have hdiv : (a + N) / M = (b + N) / M := by",
        "      by_contra hne",
        "      rcases Nat.lt_or_gt_of_ne hne with hlt1 | hgt1",
        "      · have : M * ((a + N) / M + 1) ≤ M * ((b + N) / M) := Nat.mul_le_mul_left M hlt1",
        "        rw [Nat.mul_add, Nat.mul_one] at this; omega",
        "      · have : M * ((b + N) / M + 1) ≤ M * ((a + N) / M) := Nat.mul_le_mul_left M hgt1",
        "        rw [Nat.mul_add, Nat.mul_one] at this; omega",
        "    rw [hdiv] at ha1; omega",
        "  exact hq (X % M) (P - N) hxm hlt h2",
        "",
        "private lemma csd7_chain_mod",
        "    {P0 P1 P2 P3 P4 N0 N1 s1a c1a s1b c1b s2a c2a s3a c3a s4 c4 x : Nat}",
        "    (hx : x < 2 ^ 16)",
        "    (hP : P0 + P1 + P2 + P3 + P4 = 32853 * x + 128)",
        "    (hN : N0 + N1 = 9216 * x)",
        "    (h1a : (s1a + c1a) % 2 ^ 31 = (P0 + P1 + P2) % 2 ^ 31)",
        "    (h1b : (s1b + c1b + 1 + N0 + N1) % 2 ^ 31 = P3 % 2 ^ 31)",
        "    (h2a : (s2a + c2a) % 2 ^ 31 = (s1a + c1a + s1b) % 2 ^ 31)",
        "    (h3a : (s3a + c3a) % 2 ^ 31 = (s2a + c2a + c1b) % 2 ^ 31)",
        "    (h4  : (s4  + c4)  % 2 ^ 31 = (s3a + c3a + P4) % 2 ^ 31) :",
        "    (s4 + c4 + 1) % 2 ^ 31 = x * 23637 + 128 := by",
        "  have mod_rep : ∀ a b c m : Nat, a % m = b % m → (a + c) % m = (b + c) % m := fun a b c m h => by",
        "    rw [Nat.add_mod, h, ← Nat.add_mod]",
        "  have hchain : (s4 + c4 + 1 + (N0 + N1)) % 2 ^ 31 = (P0 + P1 + P2 + P3 + P4) % 2 ^ 31 := by",
        "    calc (s4 + c4 + 1 + (N0 + N1)) % 2 ^ 31",
        "        = ((s4 + c4) + (1 + N0 + N1)) % 2 ^ 31 := by congr 1; omega",
        "      _ = ((s3a + c3a + P4) + (1 + N0 + N1)) % 2 ^ 31 := mod_rep _ _ _ _ h4",
        "      _ = ((s3a + c3a) + (P4 + 1 + N0 + N1)) % 2 ^ 31 := by congr 1; omega",
        "      _ = ((s2a + c2a + c1b) + (P4 + 1 + N0 + N1)) % 2 ^ 31 := mod_rep _ _ _ _ h3a",
        "      _ = ((s2a + c2a) + (c1b + P4 + 1 + N0 + N1)) % 2 ^ 31 := by congr 1; omega",
        "      _ = ((s1a + c1a + s1b) + (c1b + P4 + 1 + N0 + N1)) % 2 ^ 31 := mod_rep _ _ _ _ h2a",
        "      _ = ((s1a + c1a) + (s1b + c1b + 1 + N0 + N1 + P4)) % 2 ^ 31 := by congr 1; omega",
        "      _ = ((P0 + P1 + P2) + (s1b + c1b + 1 + N0 + N1 + P4)) % 2 ^ 31 := mod_rep _ _ _ _ h1a",
        "      _ = ((s1b + c1b + 1 + N0 + N1) + (P0 + P1 + P2 + P4)) % 2 ^ 31 := by congr 1; omega",
        "      _ = (P3 + (P0 + P1 + P2 + P4)) % 2 ^ 31 := mod_rep _ _ _ _ h1b",
        "      _ = (P0 + P1 + P2 + P3 + P4) % 2 ^ 31 := by congr 1; omega",
        "  have hsub := mod_sub_cancel (M := 2 ^ 31) hchain (by omega) (by omega)",
        "  omega",
        "",
        "private lemma word_compl_pair (s : Nat → Bool) : ∀ ps : List (Nat × Nat),",
        "    ps.all (fun p => decide (p.1 / 2 = p.2 / 2 ∧ p.1 % 2 + p.2 % 2 = 1)) = true →",
        "    word ((ps.map Prod.fst).map (litB s)) + word ((ps.map Prod.snd).map (litB s)) + 1 = 2 ^ ps.length",
        "  | [], _ => rfl",
        "  | (a, b) :: rest, h => by",
        "    simp only [List.all_cons, Bool.and_eq_true, decide_eq_true_eq] at h",
        "    have ih := word_compl_pair s rest h.2",
        "    have hab : (bif litB s a then 1 else 0) + (bif litB s b then 1 else 0) = 1 := by",
        "      have ho := litB_odd_eq s (a / 2)",
        "      have hle := bit_le_one (litB s (2 * (a / 2)))",
        "      rcases (by omega : (a = 2 * (a / 2) ∧ b = 2 * (a / 2) + 1) ∨ (a = 2 * (a / 2) + 1 ∧ b = 2 * (a / 2))) with ⟨ha, hb⟩ | ⟨ha, hb⟩",
        "      · rw [ha, hb, ho]; omega",
        "      · rw [ha, hb, ho]; omega",
        "    simp only [List.map_cons, word, List.length_cons, Nat.pow_succ]; omega",
        "",
        "private lemma div_pow_chain (v k0 k1 k2 k3 k4 : Nat) (h0 : k0 ≤ 1) (h1 : k1 ≤ 1) (h2 : k2 ≤ 1) (h3 : k3 ≤ 1) (h4 : k4 ≤ 1) :",
        "    (((((v / (if k0 = 0 then 1 else 2)) / (if k1 = 0 then 1 else 4)) / (if k2 = 0 then 1 else 16)) / (if k3 = 0 then 1 else 256)) / (if k4 = 0 then 1 else 65536)) =",
        "    v / 2 ^ (k0 + 2 * k1 + 4 * k2 + 8 * k3 + 16 * k4) := by",
        "  have p0 : (if k0 = 0 then 1 else 2) = 2 ^ k0 := by rcases (by omega : k0 = 0 ∨ k0 = 1) with rfl | rfl <;> rfl",
        "  have p1 : (if k1 = 0 then 1 else 4) = 2 ^ (2 * k1) := by rcases (by omega : k1 = 0 ∨ k1 = 1) with rfl | rfl <;> rfl",
        "  have p2 : (if k2 = 0 then 1 else 16) = 2 ^ (4 * k2) := by rcases (by omega : k2 = 0 ∨ k2 = 1) with rfl | rfl <;> rfl",
        "  have p3 : (if k3 = 0 then 1 else 256) = 2 ^ (8 * k3) := by rcases (by omega : k3 = 0 ∨ k3 = 1) with rfl | rfl <;> rfl",
        "  have p4 : (if k4 = 0 then 1 else 65536) = 2 ^ (16 * k4) := by rcases (by omega : k4 = 0 ∨ k4 = 1) with rfl | rfl <;> rfl",
        "  rw [p0, p1, p2, p3, p4]",
        "  simp only [Nat.div_div_eq_div_mul, ← Nat.pow_add]",
        "",
        "def exp16R3Model (x : Nat) : Nat :=",
        "  let y_fix := (x * 23637 + 128) / 256",
        "  let k := y_fix / 262144",
        "  let seg := (y_fix / 2048) % 128",
        "  let dx := y_fix % 2048",
        "  let c0 := c0Tab seg",
        "  let c1 := c1Tab seg",
        "  let c1_0 := c1 % 16; let c1_1 := (c1 / 16) % 16; let c1_2 := c1 / 256",
        "  let dx_0 := dx % 16; let dx_1 := (dx / 16) % 16; let dx_2 := dx / 256",
        "  let qsum := (c1_0 * dx_1 + c1_1 * dx_0) + 16 * (c1_0 * dx_2 + c1_1 * dx_1 + c1_2 * dx_0) + 256 * (c1_1 * dx_2 + c1_2 * dx_1) + 4096 * (c1_2 * dx_2)",
        "  let term := qsum / 128",
        "  let v0 := (c0 - term) / 4",
        "  let sh5 := v0 / 2 ^ k",
        "  let y_nz := (sh5 / 2 + sh5 % 2) % 65536",
        "  if x = 0 then 65536 else y_nz",
        "",
        "private lemma c0_bounds : ∀ s < 128, 260000 ≤ c0Tab s ∧ c0Tab s < 2 ^ 19 := by",
        "  have h : c0List.all (fun v => decide (260000 ≤ v ∧ v < 524288)) = true := by decide +kernel",
        "  have hlen : c0List.length = 128 := by decide +kernel",
        "  intro s hs; exact of_decide_eq_true (list_all_getD c0List h s (by omega))",
        "",
        "private lemma c1_bounds : ∀ s < 128, c1Tab s < 4096 := by",
        "  have h : c1List.all (fun v => decide (v < 4096)) = true := by decide +kernel",
        "  have hlen : c1List.length = 128 := by decide +kernel",
        "  intro s hs; exact of_decide_eq_true (list_all_getD c1List h s (by omega))",
        "",
    ])

    # Emit parallelizable top-level CSA/CLA lemmas BEFORE `exp16_r3_spec`!
    csa_calls: dict[str, str] = {}
    lem_cis: set[int] = set()
    for st in meta["csas"]:
        top_l, call_l, cis = pec._emit_csa_step_lemmas(st, ext)
        out.extend(top_l)
        csa_calls[st["step_name"]] = call_l
        lem_cis |= cis
    adder_calls: dict[str, str] = {}
    for aname, bfl in (("m_add", 0), ("q_add", 0), ("v_sub", 1)):
        top_a, call_a, cis_a = pec._emit_cla_adder_lemmas(aname, meta["adders"][aname], ext, b_fill_lit=bfl)
        out.extend(top_a)
        adder_calls[aname] = call_a
        lem_cis |= cis_a

    # Also lift q_mults (8), sh_stages (25), inc_cones (4), and ym_cones (4) into top-level parallel lemmas!
    qmult_calls: dict[str, str] = {}
    for qn in ("q01", "q10", "q02", "q11", "q20", "q12", "q21", "q22"):
        ci, inu, ol, al, bl, am, bm = refs["q_mults"][qn]
        lem_cis.add(ci)
        out.append(f"private lemma lem_{qn} (s : Nat → Bool) (hs0 : s 0 = false) {pec._cone_hyp_sig(ci)} :")
        out.append(f"    word ({_lit_list(ol)}.map (litB s)) = word ({_lit_list(al)}.map (litB s)) * word ({_lit_list(bl)}.map (litB s)) := by")
        out.append(f"  dsimp only [c{ci}_in, c{ci}_out, c{ci}_spec] at hc{ci}")
        out.extend(cl.emit_word_from_omap_lean("ham", al, am, inu))
        out.extend(cl.emit_word_from_omap_lean("hbm", bl, bm, inu))
        out.append(f"  simp only [ham, hbm]; exact hc{ci}")
        out.append("")
        qmult_calls[qn] = f"lem_{qn} s hs0 hc{ci}"

    sh_stage_calls: dict[str, str] = {}
    for sn, prev_name, sh_amt, sel_lit, stage_cones in refs["sh_stages"]:
        out_l = cl.net_lits_pad(ext, sn, 17, fill_lit=0)
        prev_l = cl.net_lits_pad(ext, prev_name, 17, fill_lit=0)
        shifted_l = prev_l[sh_amt:] + [0] * sh_amt
        sc_cis = []
        sc_calls = []
        for bi, (ci, inu, ol, s0_l, s1_l, sel_l, s0m, s1m, selm) in enumerate(stage_cones):
            lem_cis.add(ci)
            sc_cis.append(ci)
            out.append(f"private lemma lem_{sn}_s{bi} (s : Nat → Bool) (hs0 : s 0 = false) {pec._cone_hyp_sig(ci)} :")
            out.append(f"    word ({_lit_list(ol)}.map (litB s)) = if {_bit_expr(sel_lit)} = 0 then word ({_lit_list(s0_l)}.map (litB s)) else word ({_lit_list(s1_l)}.map (litB s)) := by")
            out.append(f"  dsimp only [c{ci}_in, c{ci}_out, c{ci}_spec] at hc{ci}")
            out.extend(cl.emit_word_from_omap_lean("hs0m", s0_l, s0m, inu))
            out.extend(cl.emit_word_from_omap_lean("hs1m", s1_l, s1m, inu))
            out.extend(cl.emit_word_from_omap_lean("hselm", sel_l, selm, inu))
            out.append("  simp only [List.map_singleton, word_singleton] at hselm")
            out.append(f"  simp only [hs0m, hs1m, hselm]; exact hc{ci}")
            out.append("")
            sc_calls.append(f"  have h_{sn}_s{bi} := lem_{sn}_s{bi} s hs0 hc{ci}")
        sig_sc = " ".join(pec._cone_hyp_sig(ci) for ci in sc_cis)
        arg_sc = " ".join(f"hc{ci}" for ci in sc_cis)
        out.append(f"private lemma lem_{sn}_eq (s : Nat → Bool) (hs0 : s 0 = false) {sig_sc} :")
        out.append(f"    word ({_lit_list(out_l)}.map (litB s)) = word ({_lit_list(prev_l)}.map (litB s)) / (if {_bit_expr(sel_lit)} = 0 then 1 else {1<<sh_amt}) := by")
        out.extend(sc_calls)
        out.extend(pec._emit_chunk_split_proof(f"h_{sn}_osp", out_l, [(4*b, out_l[4*b:min(4*b+4,17)], False) for b in range(5)]))
        out.extend(pec._emit_chunk_split_proof(f"h_{sn}_psp", prev_l, [(4*b, prev_l[4*b:min(4*b+4,17)], False) for b in range(5)]))
        out.extend(pec._emit_chunk_split_proof(f"h_{sn}_ssp", shifted_l, [(4*b, shifted_l[4*b:min(4*b+4,17)], False) for b in range(5)]))
        c_hyps = [f"h_{sn}_s{bi}" for bi in range(len(stage_cones))]
        out.extend([
            f"  by_cases hk : {_bit_expr(sel_lit)} = 0",
            f"  · simp only [hk, ↓reduceIte, Nat.div_one] at {' '.join(c_hyps)} ⊢; omega",
            f"  · simp only [hk, ↓reduceIte] at {' '.join(c_hyps)} ⊢",
            f"    have hdiv : word ({_lit_list(shifted_l)}.map (litB s)) = word ({_lit_list(prev_l)}.map (litB s)) / {1<<sh_amt} := by",
            f"      have h1 : word ({_lit_list(prev_l)}.map (litB s)) = word ({_lit_list(prev_l[:sh_amt])}.map (litB s)) + {1<<sh_amt} * word ({_lit_list(prev_l[sh_amt:])}.map (litB s)) := word_map_append s {_lit_list(prev_l[:sh_amt])} {_lit_list(prev_l[sh_amt:])}",
            f"      have h2 : word ({_lit_list(shifted_l)}.map (litB s)) = word ({_lit_list(prev_l[sh_amt:])}.map (litB s)) + {1<<(17-sh_amt)} * word ({_lit_list([0]*sh_amt)}.map (litB s)) := word_map_append s {_lit_list(prev_l[sh_amt:])} {_lit_list([0]*sh_amt)}",
            f"      have hz : word ({_lit_list([0]*sh_amt)}.map (litB s)) = 0 := by simp [word, litB, hs0]",
            f"      have hlo : word ({_lit_list(prev_l[:sh_amt])}.map (litB s)) < {1<<sh_amt} := word_map_lt s {_lit_list(prev_l[:sh_amt])}",
            "      omega",
            "    omega",
            "",
        ])
        sh_stage_calls[sn] = f"  have h_{sn}_eq := lem_{sn}_eq s hs0 {arg_sc}"

    inc_calls: list[str] = []
    for bi, (ci, inu, r_l, rc_l, a_sl, cin_l, am, cm) in enumerate(refs["inc_cones"]):
        lem_cis.add(ci)
        out.append(f"private lemma lem_inc{bi} (s : Nat → Bool) (hs0 : s 0 = false) {pec._cone_hyp_sig(ci)} :")
        if bi < 3:
            out.append(f"    word ({_lit_list(r_l)}.map (litB s)) + 16 * {_bit_expr(rc_l[0])} = word ({_lit_list(a_sl)}.map (litB s)) + {_bit_expr(cin_l[0])} := by")
            out.append(f"  dsimp only [c{ci}_in, c{ci}_out, c{ci}_spec] at hc{ci}")
            out.extend(cl.emit_word_from_omap_lean("ham", a_sl, am, inu))
            out.extend(cl.emit_word_from_omap_lean("hcm", cin_l, cm, inu))
            out.append("  simp only [List.map_singleton, word_singleton] at hcm")
            out.append(f"  have hout : word ({_lit_list(r_l + rc_l)}.map (litB s)) = word ({_lit_list(r_l)}.map (litB s)) + 16 * {_bit_expr(rc_l[0])} := word_append_bit s {_lit_list(r_l)} {rc_l[0]}")
            out.append(f"  rw [hout] at hc{ci}; simp only [ham, hcm]; exact hc{ci}")
        else:
            out.append(f"    word ({_lit_list(r_l)}.map (litB s)) + 16 * ((word ({_lit_list(a_sl)}.map (litB s)) + {_bit_expr(cin_l[0])}) / 16) = word ({_lit_list(a_sl)}.map (litB s)) + {_bit_expr(cin_l[0])} := by")
            out.append(f"  dsimp only [c{ci}_in, c{ci}_out, c{ci}_spec] at hc{ci}")
            out.extend(cl.emit_word_from_omap_lean("ham", a_sl, am, inu))
            out.extend(cl.emit_word_from_omap_lean("hcm", cin_l, cm, inu))
            out.append("  simp only [List.map_singleton, word_singleton] at hcm")
            out.append(f"  rw [← ham, ← hcm] at hc{ci}; clear ham hcm; omega")
        out.append("")
        inc_calls.append(f"  have h_inc{bi} := lem_inc{bi} s hs0 hc{ci}")

    ym_calls: list[str] = []
    for bi, (ci, inum, ol, al, izl, am, zm) in enumerate(refs["ym_cones"]):
        lem_cis.add(ci)
        out.append(f"private lemma lem_ym{bi} (s : Nat → Bool) (hs0 : s 0 = false) {pec._cone_hyp_sig(ci)} :")
        out.append(f"    word ({_lit_list(ol)}.map (litB s)) = if {_bit_expr(izl[0])} = 0 then word ({_lit_list(al)}.map (litB s)) else 0 := by")
        out.append(f"  dsimp only [c{ci}_in, c{ci}_out, c{ci}_spec] at hc{ci}")
        out.extend(cl.emit_word_from_omap_lean("ham", al, am, inum))
        out.extend(cl.emit_word_from_omap_lean("hzm", izl, zm, inum))
        out.append("  simp only [List.map_singleton, word_singleton] at hzm")
        out.append(f"  simp only [ham, hzm]; exact hc{ci}")
        out.append("")
        ym_calls.append(f"  have h_ym{bi} := lem_ym{bi} s hs0 hc{ci}")

    out.extend([
        "set_option maxHeartbeats 0 in",
        "theorem exp16_r3_spec (x : Nat) (hx : x < 2 ^ 16) :",
        "    circuit aagExp16R3 x = exp16R3Model x := by",
        "  obtain ⟨c, ho, hni, houts, hcirc, hcones⟩ :=",
        "    checkCircuitCones_sound dep aagExp16R3 16 17 wantSymsExp16R3 wantOutsExp16R3 exp16R3Cones checkExp16R3Cones",
        "  have hs0 : (c.wireVal x) 0 = false := wireVal_zero c ho x",
        "  have hcirc_x := hcirc x",
        "  have hx_w : word ((inputLits 0 16).map (litB (c.wireVal x))) = x := by rw [word_inputLits c ho 0 16 x (by omega)]; simp only [Nat.pow_zero, Nat.div_one]; exact Nat.mod_eq_of_lt hx",
        "  have hall : ∀ a b g sp, (a, b, g, sp) ∈ exp16R3Cones → word (b.map (litB (c.wireVal x))) = sp (word (a.map (litB (c.wireVal x)))) := fun a b g sp hm => hcones a b g sp hm x",
        "  generalize c.wireVal x = s at hs0 hcirc_x hx_w hall",
        "  unfold exp16R3Cones at hall",
    ])
    for i in range(len(cones)):
        prev_h = "hall" if i == 0 else f"_hpl{i}"
        next_h = f"_hpl{i + 1}"
        out.append(f"  obtain ⟨hc{i}, {next_h}⟩ := peel_cone {prev_h}; clear {prev_h}")
        if i not in lem_cis:
            out.append(f"  dsimp only [c{i}_in, c{i}_out, c{i}_gvs, c{i}_spec] at hc{i}")
    out.append(f"  clear _hpl{len(cones)} hcones")
    out.append(f"  have hx_eq : word ({_lit_list(x_l)}.map (litB s)) = x := by clear * - hx_w; simpa [inputLits] using hx_w")

    # Stage 1: CSD-7 P0..P4, N0..N1 -> y_fix = (x * 23637 + 128) / 256
    for nm, parts in [
        ("P0", [("const1", 7, [1]), ("var", 15, x_l)]),
        ("P1", [("var", 6, x_l)]),
        ("P2", [("var", 4, x_l)]),
        ("P3", [("var", 2, x_l)]),
        ("P4", [("var", 0, x_l)]),
        ("N0", [("var", 13, x_l)]),
        ("N1", [("var", 10, x_l)]),
    ]:
        out.extend(_emit_packed_word(ext, f"h_{nm}", cl.net_lits_pad(ext, nm, 31), parts))

    m_csas = [st for st in meta["csas"] if st["step_name"].startswith("m_l")]
    for st in m_csas:
        out.append(csa_calls[st["step_name"]])
    out.append(adder_calls["m_add"])

    for st in m_csas:
        sn = st["step_name"]
        inv = st["inv_bc"]
        cr_l = cl.net_lits_pad(ext, st["c_raw"], 30, fill_lit=1 if inv else 0)
        c2_l = cl.net_lits_pad(ext, st["c2"], 31, fill_lit=1 if inv else 0)
        if inv:
            out.append(f"  have h_{sn}_c2 : word ({_lit_list(c2_l)}.map (litB s)) = 1 + 2 * word ({_lit_list(cr_l)}.map (litB s)) := word_cons_one s hs0 {_lit_list(cr_l)}")
        else:
            out.append(f"  have h_{sn}_c2 : word ({_lit_list(c2_l)}.map (litB s)) = 2 * word ({_lit_list(cr_l)}.map (litB s)) := word_cons_zero s hs0 {_lit_list(cr_l)}")

    # Chain modular equalities mod 2^31!
    m_sum_l = ext.net_lits(meta["m_sum"])
    yfix_l = ext.net_lits("y_fix")
    def _w(nm: str, w: int = 31) -> str:
        return f"word ({_lit_list(cl.net_lits_pad(ext, nm, w))}.map (litB s))"
    out.extend([
        f"  have h_m_mod : ({_w('m_l4_S')} + {_w('m_l4_C2')} + 1) % 2 ^ 31 = x * 23637 + 128 := by",
        "    clear * - hx hx_eq h_P0 h_P1 h_P2 h_P3 h_P4 h_N0 h_N1 h_m_l1a_raw h_m_l1b_raw h_m_l2a_raw h_m_l3a_raw h_m_l4_raw h_m_l1a_c2 h_m_l1b_c2 h_m_l2a_c2 h_m_l3a_c2 h_m_l4_c2",
        "    have h1a := csa_mod_eq (W := 31) h_m_l1a_raw (by decide); rw [← h_m_l1a_c2] at h1a",
        "    have h1b := invbc_mod_chain (W := 31) h_m_l1b_raw (by decide); rw [← h_m_l1b_c2] at h1b",
        "    have h2a := csa_mod_eq (W := 31) h_m_l2a_raw (by decide); rw [← h_m_l2a_c2] at h2a",
        "    have h3a := csa_mod_eq (W := 31) h_m_l3a_raw (by decide); rw [← h_m_l3a_c2] at h3a",
        "    have h4  := csa_mod_eq (W := 31) h_m_l4_raw  (by decide); rw [← h_m_l4_c2] at h4",
        f"    have hP : {_w('P0')} + {_w('P1')} + {_w('P2')} + {_w('P3')} + {_w('P4')} = 32853 * x + 128 := by clear * - hx_eq h_P0 h_P1 h_P2 h_P3 h_P4; omega",
        f"    have hN : {_w('N0')} + {_w('N1')} = 9216 * x := by clear * - hx_eq h_N0 h_N1; omega",
        "    exact csd7_chain_mod hx hP hN h1a h1b h2a h3a h4",
        f"  have hyfix_eq : word ({_lit_list(yfix_l)}.map (litB s)) = (x * 23637 + 128) / 256 := by",
        "    clear * - h_m_add_eq h_m_mod",
        "    have h2 : (2 ^ 31 : Nat) = 2147483648 := by decide",
        "    rw [h2] at h_m_mod; rw [h_m_mod] at h_m_add_eq; exact h_m_add_eq",
    ])

    # Split y_fix into dx (11), seg (7), k (5)
    dx_l, seg_l, k_l = ext.net_lits("dx"), ext.net_lits("seg"), ext.net_lits("k")
    out.extend(pec._emit_chunk_split_proof("hyfix_sp", yfix_l, [(0, dx_l, False), (11, seg_l, False), (18, k_l, False)]))
    out.extend([
        "  obtain ⟨y_fix_m, hyfix_m_def⟩ : ∃ v, v = (x * 23637 + 128) / 256 := ⟨_, rfl⟩",
        "  obtain ⟨k_m, hk_m_def⟩ : ∃ v, v = y_fix_m / 262144 := ⟨_, rfl⟩",
        "  obtain ⟨seg_m, hseg_m_def⟩ : ∃ v, v = (y_fix_m / 2048) % 128 := ⟨_, rfl⟩",
        "  obtain ⟨dx_m, hdx_m_def⟩ : ∃ v, v = y_fix_m % 2048 := ⟨_, rfl⟩",
        "  have hseg_lt : seg_m < 128 := by rw [hseg_m_def]; exact Nat.mod_lt _ (by decide)",
        "  have hdx_lt : dx_m < 2048 := by rw [hdx_m_def]; exact Nat.mod_lt _ (by decide)",
        "  obtain ⟨hdx_eq, hseg_eq, hk_eq⟩ := split3_limbs (M1 := 2048) (M2 := 128)",
        "    (by rw [← hyfix_sp, hyfix_eq, ← hyfix_m_def])",
        f"    (word_map_lt s {_lit_list(dx_l)})",
        f"    (word_map_lt s {_lit_list(seg_l)})",
        "  rw [← hdx_m_def] at hdx_eq",
        "  rw [← hseg_m_def] at hseg_eq",
        "  rw [show (2048 * 128 : Nat) = 262144 from rfl, ← hk_m_def] at hk_eq",
    ])

    # ROMs c0, c1 + splits c1_0/1/2, dx_0/1/2
    c0_l, c1_l = ext.net_lits("c0"), ext.net_lits("c1")
    out.extend([
        f"  have hc0_eq : word ({_lit_list(c0_l)}.map (litB s)) = c0Tab seg_m := by clear * - hc{refs['c0_cone']} hseg_eq; rw [hseg_eq] at hc{refs['c0_cone']}; exact hc{refs['c0_cone']}",
        f"  have hc1_eq : word ({_lit_list(c1_l)}.map (litB s)) = c1Tab seg_m := by clear * - hc{refs['c1_cone']} hseg_eq; rw [hseg_eq] at hc{refs['c1_cone']}; exact hc{refs['c1_cone']}",
        "  have hc0_b := c0_bounds seg_m hseg_lt",
        "  have hc1_b := c1_bounds seg_m hseg_lt",
    ])
    out.extend(pec._emit_chunk_split_proof("hc1_sp", c1_l, [(0, c1_l[0:4], False), (4, c1_l[4:8], False), (8, c1_l[8:12], False)]))
    out.extend(pec._emit_chunk_split_proof("hdx_sp", dx_l, [(0, dx_l[0:4], False), (4, dx_l[4:8], False), (8, dx_l[8:11], False)]))
    c1_exprs = {"c1_0": "c1Tab seg_m % 16", "c1_1": "(c1Tab seg_m / 16) % 16", "c1_2": "c1Tab seg_m / 256"}
    dx_exprs = {"dx_0": "dx_m % 16", "dx_1": "(dx_m / 16) % 16", "dx_2": "dx_m / 256"}
    out.extend([
        "  obtain ⟨h_c1_0_eq, h_c1_1_eq, h_c1_2_eq⟩ := split3_limbs (M1 := 16) (M2 := 16)",
        "    (by rw [← hc1_sp, hc1_eq])",
        f"    (word_map_lt s {_lit_list(c1_l[0:4])})",
        f"    (word_map_lt s {_lit_list(c1_l[4:8])})",
        "  rw [show (16 * 16 : Nat) = 256 from rfl] at h_c1_2_eq",
        "  obtain ⟨h_dx_0_eq, h_dx_1_eq, h_dx_2_eq⟩ := split3_limbs (M1 := 16) (M2 := 16)",
        "    (by rw [← hdx_sp, hdx_eq])",
        f"    (word_map_lt s {_lit_list(dx_l[0:4])})",
        f"    (word_map_lt s {_lit_list(dx_l[4:8])})",
        "  rw [show (16 * 16 : Nat) = 256 from rfl] at h_dx_2_eq",
    ])

    # 8 multiplier cones q01..q22
    for qn, ae, be in [
        ("q01", "c1_0", "dx_1"), ("q10", "c1_1", "dx_0"), ("q02", "c1_0", "dx_2"),
        ("q11", "c1_1", "dx_1"), ("q20", "c1_2", "dx_0"), ("q12", "c1_1", "dx_2"),
        ("q21", "c1_2", "dx_1"), ("q22", "c1_2", "dx_2"),
    ]:
        _, _, ol, *_ = refs["q_mults"][qn]
        out.append(f"  have h_{qn}_eq : word ({_lit_list(ol)}.map (litB s)) = ({c1_exprs[ae]}) * ({dx_exprs[be]}) := by rw [← h_{ae}_eq, ← h_{be}_eq]; exact {qmult_calls[qn]}")

    # Q0..Q5 -> q_l1a..q_l3 -> q_add -> term
    for qname, parts in [
        ("Q0", [("var", 0, ext.net_lits("q01")), ("var", 12, ext.net_lits("q22"))]),
        ("Q1", [("var", 0, ext.net_lits("q10")), ("var", 8, ext.net_lits("q21"))]),
        ("Q2", [("var", 8, ext.net_lits("q12"))]),
        ("Q3", [("var", 4, ext.net_lits("q11"))]),
        ("Q4", [("var", 4, ext.net_lits("q20"))]),
        ("Q5", [("var", 4, ext.net_lits("q02"))]),
    ]:
        out.extend(_emit_packed_word(ext, f"h_{qname}", cl.net_lits_pad(ext, qname, 19), parts))

    q_csas = [st for st in meta["csas"] if st["step_name"].startswith("q_l")]
    for st in q_csas:
        out.append(csa_calls[st["step_name"]])
    out.append(adder_calls["q_add"])
    for st in q_csas:
        sn = st["step_name"]
        cr_l = cl.net_lits_pad(ext, st["c_raw"], 18)
        c2_l = cl.net_lits_pad(ext, st["c2"], 19)
        out.append(f"  have h_{sn}_c2 : word ({_lit_list(c2_l)}.map (litB s)) = 2 * word ({_lit_list(cr_l)}.map (litB s)) := word_cons_zero s hs0 {_lit_list(cr_l)}")

    qsum_expr = (
        f"((({c1_exprs['c1_0']}) * ({dx_exprs['dx_1']}) + ({c1_exprs['c1_1']}) * ({dx_exprs['dx_0']}))"
        f" + 16 * (({c1_exprs['c1_0']}) * ({dx_exprs['dx_2']}) + ({c1_exprs['c1_1']}) * ({dx_exprs['dx_1']}) + ({c1_exprs['c1_2']}) * ({dx_exprs['dx_0']}))"
        f" + 256 * (({c1_exprs['c1_1']}) * ({dx_exprs['dx_2']}) + ({c1_exprs['c1_2']}) * ({dx_exprs['dx_1']}))"
        f" + 4096 * (({c1_exprs['c1_2']}) * ({dx_exprs['dx_2']})))"
    )
    out.extend([
        f"  obtain ⟨qsum_m, hqsum_m_def⟩ : ∃ v, v = {qsum_expr} := ⟨_, rfl⟩",
        "  have hqsum_lt : qsum_m < 2 ^ 19 := by",
        "    clear * - hqsum_m_def hc1_b hdx_lt",
        "    have h01 := Nat.mul_le_mul (show c1Tab seg_m % 16 ≤ 15 by omega) (show (dx_m / 16) % 16 ≤ 15 by omega)",
        "    have h10 := Nat.mul_le_mul (show (c1Tab seg_m / 16) % 16 ≤ 15 by omega) (show dx_m % 16 ≤ 15 by omega)",
        "    have h02 := Nat.mul_le_mul (show c1Tab seg_m % 16 ≤ 15 by omega) (show dx_m / 256 ≤ 7 by omega)",
        "    have h11 := Nat.mul_le_mul (show (c1Tab seg_m / 16) % 16 ≤ 15 by omega) (show (dx_m / 16) % 16 ≤ 15 by omega)",
        "    have h20 := Nat.mul_le_mul (show c1Tab seg_m / 256 ≤ 15 by omega) (show dx_m % 16 ≤ 15 by omega)",
        "    have h12 := Nat.mul_le_mul (show (c1Tab seg_m / 16) % 16 ≤ 15 by omega) (show dx_m / 256 ≤ 7 by omega)",
        "    have h21 := Nat.mul_le_mul (show c1Tab seg_m / 256 ≤ 15 by omega) (show (dx_m / 16) % 16 ≤ 15 by omega)",
        "    have h22 := Nat.mul_le_mul (show c1Tab seg_m / 256 ≤ 15 by omega) (show dx_m / 256 ≤ 7 by omega)",
        "    rw [hqsum_m_def]; exact qsum_bound h01 h10 h02 h11 h20 h12 h21 h22",
        "  have hQ_sum : " + " + ".join(_w(f"Q{k}", 19) for k in range(6)) + " = qsum_m := by",
        "    clear * - hqsum_m_def h_Q0 h_Q1 h_Q2 h_Q3 h_Q4 h_Q5 h_q01_eq h_q10_eq h_q02_eq h_q11_eq h_q20_eq h_q12_eq h_q21_eq h_q22_eq",
        "    rw [hqsum_m_def, h_Q0, h_Q1, h_Q2, h_Q3, h_Q4, h_Q5, h_q01_eq, h_q10_eq, h_q02_eq, h_q11_eq, h_q20_eq, h_q12_eq, h_q21_eq, h_q22_eq]",
        "    exact qsum_reassoc _ _ _ _ _ _ _ _",
    ])
    prev_q: list[str] = []
    for st in q_csas:
        sn = st["step_name"]
        out.extend([
            f"  have h_{sn}_eq : {_w(st['s'], 19)} + {_w(st['c2'], 19)} = {_w(st['a'], 19)} + {_w(st['b'], 19)} + {_w(st['c'], 19)} := by",
            f"    clear * - h_{sn}_raw h_{sn}_c2 hQ_sum hqsum_lt {' '.join(prev_q)}",
            f"    have hlt : {_w(st['a'], 19)} + {_w(st['b'], 19)} + {_w(st['c'], 19)} < 2 ^ 19 := by omega",
            f"    rw [h_{sn}_c2]; exact csa_no_overflow (W := 19) h_{sn}_raw hlt (by decide)",
        ])
        prev_q.append(f"h_{sn}_eq")

    q_sum_l = ext.net_lits(meta["q_sum"])
    term_l = ext.net_lits("term")
    out.extend([
        f"  have hterm_eq : word ({_lit_list(term_l)}.map (litB s)) = qsum_m / 128 := by",
        f"    clear * - h_q_add_eq hQ_sum hqsum_lt {' '.join(prev_q)}",
        "    omega",
    ])

    # Stage 3: v_sub = (c0 + nterm + 1) % 2^19 = c0 - term, v0 = (c0 - term) / 4
    out.append(adder_calls["v_sub"])
    nterm_l = cl.net_lits_pad(ext, "nterm", 19, fill_lit=1)
    v_sum_l = ext.net_lits(meta["v_sum"])
    v0_l = ext.net_lits("v0")
    # Prove `word nterm + word term = 2^19 - 1` via O(1) `word_compl_pair` (zero omega branching!)
    pairs_str = "[" + ", ".join(f"({term_l[bi]}, {nterm_l[bi]})" for bi in range(12)) + "]"
    out.extend([
        f"  have hnterm_eq : word ({_lit_list(nterm_l)}.map (litB s)) + word ({_lit_list(term_l)}.map (litB s)) = 524287 := by",
        "    clear * - hs0",
        f"    have hsp : word ({_lit_list(nterm_l)}.map (litB s)) = word ({_lit_list(nterm_l[0:12])}.map (litB s)) + 4096 * word ({_lit_list(nterm_l[12:19])}.map (litB s)) := word_map_append s {_lit_list(nterm_l[0:12])} {_lit_list(nterm_l[12:19])}",
        f"    have hhi : word ({_lit_list(nterm_l[12:19])}.map (litB s)) = 127 := by simp [word, litB, hs0]",
        f"    have h12 : word ({_lit_list(term_l)}.map (litB s)) + word ({_lit_list(nterm_l[0:12])}.map (litB s)) + 1 = 4096 := word_compl_pair s {pairs_str} (by decide)",
        "    omega",
        f"  have hv0_eq : word ({_lit_list(v0_l)}.map (litB s)) = (c0Tab seg_m - qsum_m / 128) / 4 := by",
        "    clear * - h_v_sub_eq hnterm_eq hc0_eq hc0_b hterm_eq hqsum_lt",
        f"    have hsub : (word ({_lit_list(c0_l)}.map (litB s)) + word ({_lit_list(nterm_l)}.map (litB s)) + 1) % 524288 = c0Tab seg_m - qsum_m / 128 := by",
        f"      have heq : word ({_lit_list(c0_l)}.map (litB s)) + word ({_lit_list(nterm_l)}.map (litB s)) + 1 = (c0Tab seg_m - qsum_m / 128) + 524288 * 1 := by omega",
        "      rw [heq, Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt (by omega)]",
        "    rw [hsub] at h_v_sub_eq; exact h_v_sub_eq",
    ])

    # Stage 4: 5-stage structural barrel shifter sh1..sh5
    for sn, *_ in refs["sh_stages"]:
        out.append(sh_stage_calls[sn])

    # Chain sh1..sh5 = v0 / 2 ^ k_m
    sh5_l = cl.net_lits_pad(ext, "sh5", 17, fill_lit=0)
    out.extend(pec._emit_chunk_split_proof("hk_bits", k_l, [(bi, [k_l[bi]], True) for bi in range(5)]))
    out.extend([
        f"  have hsh5_eq : word ({_lit_list(sh5_l)}.map (litB s)) = ((c0Tab seg_m - qsum_m / 128) / 4) / 2 ^ k_m := by",
        "    clear * - h_sh1_eq h_sh2_eq h_sh3_eq h_sh4_eq h_sh5_eq hv0_eq hk_eq hk_bits",
        "    rw [h_sh5_eq, h_sh4_eq, h_sh3_eq, h_sh2_eq, h_sh1_eq, hv0_eq]",
        f"    have hk_sum : {_bit_expr(k_l[0])} + 2 * {_bit_expr(k_l[1])} + 4 * {_bit_expr(k_l[2])} + 8 * {_bit_expr(k_l[3])} + 16 * {_bit_expr(k_l[4])} = k_m := by omega",
        "    rw [← hk_sum]",
        f"    exact div_pow_chain _ _ _ _ _ _ (bit_le_one (litB s {k_l[0]})) (bit_le_one (litB s {k_l[1]})) (bit_le_one (litB s {k_l[2]})) (bit_le_one (litB s {k_l[3]})) (bit_le_one (litB s {k_l[4]}))",
    ])

    # Stage 5: Rounding incrementer u_inc0..3 -> y_nz
    inc_hyps = [f"h_inc{bi}" for bi in range(len(refs["inc_cones"]))]
    out.extend(inc_calls)

    ynz_l = ext.net_lits("y_nz")
    out.extend(pec._emit_chunk_split_proof("hsh5_sp", sh5_l, [(0, [sh5_l[0]], True), (1, sh5_l[1:5], False), (5, sh5_l[5:9], False), (9, sh5_l[9:13], False), (13, sh5_l[13:17], False)]))
    out.extend(pec._emit_chunk_split_proof("hynz_sp", ynz_l, [(4*b, ynz_l[4*b:4*b+4], False) for b in range(4)]))
    rc2_lit = refs["inc_cones"][2][3][0]
    out.extend([
        f"  have hynz_eq : word ({_lit_list(ynz_l)}.map (litB s)) = (word ({_lit_list(sh5_l)}.map (litB s)) / 2 + word ({_lit_list(sh5_l)}.map (litB s)) % 2) % 65536 := by",
        f"    clear * - hsh5_sp hynz_sp {' '.join(inc_hyps)}",
        f"    have hb0 := bit_le_one (litB s {sh5_l[0]})",
        f"    have hlt : word ({_lit_list(ynz_l)}.map (litB s)) < 65536 := word_map_lt s {_lit_list(ynz_l)}",
        f"    have htel : word ({_lit_list(ynz_l)}.map (litB s)) + 65536 * ((word ({_lit_list(sh5_l[13:17])}.map (litB s)) + {_bit_expr(rc2_lit)}) / 16) = word ({_lit_list(sh5_l)}.map (litB s)) / 2 + word ({_lit_list(sh5_l)}.map (litB s)) % 2 := by omega",
        "    rw [← htel, Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt hlt]",
    ])

    # Zero detector + final output y = {is_z, ym3, ym2, ym1, ym0}
    z_hyps = []
    for bi, (ci, xl, zl) in enumerate(refs["z_cones"]):
        out.append(f"  have h_z{bi} : {_bit_expr(zl[0])} = if word ({_lit_list(xl)}.map (litB s)) = 0 then 1 else 0 := by clear * - hc{ci}; simpa only [List.map_singleton, word_singleton] using hc{ci}")
        z_hyps.append(f"h_z{bi}")
    ci_iz, inuz, is_z_l, z_lits, zms = refs["is_z_cone"]
    out.extend(pec._emit_chunk_split_proof("hx_sp4", x_l, [(4*b, x_l[4*b:4*b+4], False) for b in range(4)]))
    out.extend([
        f"  have his_z_eq : {_bit_expr(is_z_l[0])} = if x = 0 then 1 else 0 := by",
        f"    clear * - hs0 hc{ci_iz} hx_eq hx_sp4 {' '.join(z_hyps)}",
    ])
    for bi in range(4):
        out.extend(["  " + l for l in cl.emit_word_from_omap_lean(f"hzm{bi}", [z_lits[bi]], zms[bi], inuz)])
    out.extend([
        "    simp only [List.map_singleton, word_singleton] at hzm0 hzm1 hzm2 hzm3 hc" + str(ci_iz),
        f"    rw [← hzm0, ← hzm1, ← hzm2, ← hzm3, h_z0, h_z1, h_z2, h_z3] at hc{ci_iz}",
        "    by_cases hxz : x = 0",
        f"    · subst hxz; have : word ({_lit_list(x_l[0:4])}.map (litB s)) = 0 ∧ word ({_lit_list(x_l[4:8])}.map (litB s)) = 0 ∧ word ({_lit_list(x_l[8:12])}.map (litB s)) = 0 ∧ word ({_lit_list(x_l[12:16])}.map (litB s)) = 0 := by omega",
        f"      rcases this with ⟨e0, e1, e2, e3⟩; rw [e0, e1, e2, e3] at hc{ci_iz}; simp only [↓reduceIte] at hc{ci_iz} ⊢; omega",
        f"    · simp only [hxz, ↓reduceIte]; rw [hc{ci_iz}]; split_ifs <;> omega",
    ])

    ym_hyps = [f"h_ym{bi}" for bi in range(len(refs["ym_cones"]))]
    out.extend(ym_calls)

    out.extend(pec._emit_chunk_split_proof("hy_sp", y_l, [(4*b, y_l[4*b:4*b+4], False) for b in range(4)] + [(16, [y_l[16]], True)]))
    out.extend([
        f"  have hy_eq : word ({_lit_list(y_l)}.map (litB s)) = exp16R3Model x := by",
        f"    clear * - hy_sp hynz_sp hynz_eq hsh5_eq his_z_eq hyfix_m_def hk_m_def hseg_m_def hdx_m_def hqsum_m_def {' '.join(ym_hyps)}",
        "    unfold exp16R3Model; dsimp only",
        "    by_cases hxz : x = 0",
        f"    · simp only [hxz, ↓reduceIte] at his_z_eq ⊢; simp only [his_z_eq, ↓reduceIte, Nat.one_ne_zero] at {' '.join(ym_hyps)}; omega",
        f"    · simp only [hxz, ↓reduceIte] at his_z_eq ⊢; simp only [his_z_eq, ↓reduceIte] at {' '.join(ym_hyps)}; rw [hsh5_eq] at hynz_eq; rw [← hyfix_m_def, ← hk_m_def, ← hseg_m_def, ← hdx_m_def, ← hqsum_m_def]; omega",
        "  rw [hcirc_x]; exact hy_eq",
        "",
        "end VerifiedMathHW.Exp16R3",
    ])
    spec_txt = "\n".join(out) + "\n"

    # Part 2: Separate Proof file importing Exp16R3Spec + Mathlib.Analysis.SpecialFunctions.ExpDeriv!
    def _mk_btree(vals: list[int]) -> str:
        if len(vals) == 1:
            return f"BTree.leaf {vals[0]}"
        mid = len(vals) // 2
        return f"BTree.node ({_mk_btree(vals[:mid])}) ({_mk_btree(vals[mid:])})"

    c0_tree_expr = _mk_btree(c0_tab)
    c1_tree_expr = _mk_btree(c1_tab)

    proof_lines = [
        "import Exp16R3Spec",
        "import Mathlib.Analysis.SpecialFunctions.ExpDeriv",
        "",
        "namespace VerifiedMathHW.Exp16R3",
        "open VerifiedMathHW",
        "",
        "private inductive BTree",
        "  | leaf (v : Nat)",
        "  | node (l r : BTree)",
        "",
        "private def g0 : BTree → Nat → Nat | .leaf v, _ => v | _, _ => 0",
        "private def g1 : BTree → Nat → Nat | .node a b, i => cond (Nat.blt i 1) (g0 a i) (g0 b (i - 1)) | _, _ => 0",
        "private def g2 : BTree → Nat → Nat | .node a b, i => cond (Nat.blt i 2) (g1 a i) (g1 b (i - 2)) | _, _ => 0",
        "private def g3 : BTree → Nat → Nat | .node a b, i => cond (Nat.blt i 4) (g2 a i) (g2 b (i - 4)) | _, _ => 0",
        "private def g4 : BTree → Nat → Nat | .node a b, i => cond (Nat.blt i 8) (g3 a i) (g3 b (i - 8)) | _, _ => 0",
        "private def g5 : BTree → Nat → Nat | .node a b, i => cond (Nat.blt i 16) (g4 a i) (g4 b (i - 16)) | _, _ => 0",
        "private def g6 : BTree → Nat → Nat | .node a b, i => cond (Nat.blt i 32) (g5 a i) (g5 b (i - 32)) | _, _ => 0",
        "private def g7 : BTree → Nat → Nat | .node a b, i => cond (Nat.blt i 64) (g6 a i) (g6 b (i - 64)) | _, _ => 0",
        "",
        f"private def c0Tree : BTree := {c0_tree_expr}",
        f"private def c1Tree : BTree := {c1_tree_expr}",
        "",
        "private lemma c0Tree_eq : ∀ s < 128, g7 c0Tree s = c0Tab s := by",
        "  have h : (List.range 128).all (fun s => decide (g7 c0Tree s = c0Tab s)) = true := by decide +kernel",
        "  intro s hs; exact of_decide_eq_true (List.all_eq_true.mp h s (List.mem_range.mpr hs))",
        "",
        "private lemma c1Tree_eq : ∀ s < 128, g7 c1Tree s = c1Tab s := by",
        "  have h : (List.range 128).all (fun s => decide (g7 c1Tree s = c1Tab s)) = true := by decide +kernel",
        "  intro s hs; exact of_decide_eq_true (List.all_eq_true.mp h s (List.mem_range.mpr hs))",
        "",
        "private lemma qsum_eq_sub (c1 dx : Nat) :",
        "    let c1_0 := c1 % 16; let c1_1 := (c1 / 16) % 16; let c1_2 := c1 / 256",
        "    let dx_0 := dx % 16; let dx_1 := (dx / 16) % 16; let dx_2 := dx / 256",
        "    16 * ((c1_0 * dx_1 + c1_1 * dx_0) + 16 * (c1_0 * dx_2 + c1_1 * dx_1 + c1_2 * dx_0) +",
        "          256 * (c1_1 * dx_2 + c1_2 * dx_1) + 4096 * (c1_2 * dx_2)) + c1_0 * dx_0 = c1 * dx := by",
        "  have hc : c1 = c1 % 16 + 16 * ((c1 / 16) % 16) + 256 * (c1 / 256) := by omega",
        "  have hd : dx = dx % 16 + 16 * ((dx / 16) % 16) + 256 * (dx / 256) := by omega",
        "  dsimp only; conv_rhs => rw [hc, hd]",
        "  ring",
        "",
        "private lemma term_eq_fast (c1 dx : Nat) :",
        "    let c1_0 := c1 % 16; let c1_1 := (c1 / 16) % 16; let c1_2 := c1 / 256",
        "    let dx_0 := dx % 16; let dx_1 := (dx / 16) % 16; let dx_2 := dx / 256",
        "    ((c1_0 * dx_1 + c1_1 * dx_0) + 16 * (c1_0 * dx_2 + c1_1 * dx_1 + c1_2 * dx_0) +",
        "     256 * (c1_1 * dx_2 + c1_2 * dx_1) + 4096 * (c1_2 * dx_2)) / 128 =",
        "    (c1 * dx - (c1 % 16) * (dx % 16)) / 2048 := by",
        "  have hq := qsum_eq_sub c1 dx; dsimp only at hq ⊢",
        "  have h1 : (c1 * dx - c1 % 16 * (dx % 16)) / 16 =",
        "      (c1 % 16 * ((dx / 16) % 16) + c1 / 16 % 16 * (dx % 16)) +",
        "      16 * (c1 % 16 * (dx / 256) + c1 / 16 % 16 * ((dx / 16) % 16) + c1 / 256 * (dx % 16)) +",
        "      256 * (c1 / 16 % 16 * (dx / 256) + c1 / 256 * ((dx / 16) % 16)) +",
        "      4096 * (c1 / 256 * (dx / 256)) := by omega",
        "  rw [← h1, Nat.div_div_eq_div_mul]",
        "",
        "-- Fast exact model for x < 8704 (where k <= 3)",
        "private def fmSmall (x : Nat) : Nat :=",
        "  match x with",
        "  | 0 => 65536",
        "  | _ =>",
        "    let yf := (x * 23637 + 128) / 256",
        "    let k := yf / 262144",
        "    let seg := (yf / 2048) % 128",
        "    let dx := yf % 2048",
        "    let c0 := g7 c0Tree seg",
        "    let c1 := g7 c1Tree seg",
        "    let term := (c1 * dx - (c1 % 16) * (dx % 16)) / 2048",
        "    let v0 := (c0 - term) / 4",
        "    let sh5 := match k with | 0 => v0 | 1 => v0 / 2 | 2 => v0 / 4 | _ => v0 / 8",
        "    (sh5 / 2 + sh5 % 2) % 65536",
        "",
        "private lemma fmSmall_eq (x : Nat) (hx : x < 8704) : fmSmall x = exp16R3Model x := by",
        "  cases x with",
        "  | zero => rfl",
        "  | succ x' =>",
        "    unfold fmSmall exp16R3Model; dsimp only; simp only [Nat.succ_ne_zero, ↓reduceIte]",
        "    have hseg : (((x' + 1) * 23637 + 128) / 256 / 2048) % 128 < 128 := Nat.mod_lt _ (by decide)",
        "    rw [c0Tree_eq _ hseg, c1Tree_eq _ hseg, ← term_eq_fast]",
        "    have hk : ((x' + 1) * 23637 + 128) / 256 / 262144 ≤ 3 := by omega",
        "    have hshr (v k : Nat) : k ≤ 3 → (match k with | 0 => v | 1 => v / 2 | 2 => v / 4 | _ => v / 8) = v / 2 ^ k := by",
        "      intro hk'; rcases (by omega : k = 0 ∨ k = 1 ∨ k = 2 ∨ k = 3) with rfl | rfl | rfl | rfl",
        "      · simp",
        "      · rfl",
        "      · rfl",
        "      · rfl",
        "    rw [hshr _ _ hk]",
        "",
        "-- 31-bit unboxed scale S = 2^31 = 2147483648 (every product < 2^62 < 2^63: zero GMP!)",
        "private def r0Lo : Nat := 2017374191",
        "private def r0Hi : Nat := 2017374192",
        "private def r1Lo : Nat := 2146959423",
        "private def r1Hi : Nat := 2146959424",
        "private def bLo : Nat := 2135885998",
        "private def bHi : Nat := 2135885999",
        "",
        "private lemma exp_neg_inv16_bounds :",
        "    (r0Lo : ℝ) / 2 ^ 31 ≤ Real.exp (-(1 / 16 : ℝ)) ∧ Real.exp (-(1 / 16 : ℝ)) ≤ (r0Hi : ℝ) / 2 ^ 31 := by",
        "  have hb := Real.exp_bound (x := -(1 / 16 : ℝ)) (n := 10) (by norm_num [abs_le]) (by norm_num)",
        "  rw [abs_le] at hb",
        "  norm_num [Finset.sum_range_succ, Finset.sum_range_zero, Nat.factorial, abs_of_pos, abs_of_neg, r0Lo, r0Hi] at hb ⊢",
        "  constructor <;> linarith",
        "",
        "private lemma exp_neg_inv4096_bounds :",
        "    (r1Lo : ℝ) / 2 ^ 31 ≤ Real.exp (-(1 / 4096 : ℝ)) ∧ Real.exp (-(1 / 4096 : ℝ)) ≤ (r1Hi : ℝ) / 2 ^ 31 := by",
        "  have hb := Real.exp_bound (x := -(1 / 4096 : ℝ)) (n := 5) (by norm_num [abs_le]) (by norm_num)",
        "  rw [abs_le] at hb",
        "  norm_num [Finset.sum_range_succ, Finset.sum_range_zero, Nat.factorial, abs_of_pos, abs_of_neg, r1Lo, r1Hi] at hb ⊢",
        "  constructor <;> linarith",
        "",
        "private lemma log2_bounds : (0.6931471 : ℝ) ≤ Real.log 2 ∧ Real.log 2 ≤ (0.6931472 : ℝ) := by",
        "  have h1 := Real.exp_bound (x := (0.6931471 : ℝ)) (n := 14) (by norm_num [abs_le]) (by norm_num)",
        "  have h2 := Real.exp_bound (x := (0.6931472 : ℝ)) (n := 14) (by norm_num [abs_le]) (by norm_num)",
        "  rw [abs_le] at h1 h2",
        "  norm_num [Finset.sum_range_succ, Finset.sum_range_zero, Nat.factorial, abs_of_pos] at h1 h2",
        "  constructor",
        "  · exact le_of_lt ((Real.lt_log_iff_exp_lt (by norm_num)).mpr (by linarith))",
        "  · exact le_of_lt ((Real.log_lt_iff_lt_exp (by norm_num)).mpr (by linarith))",
        "",
        "private lemma b_step_bounds :",
        "    (bLo : ℝ) / 2 ^ 31 ≤ Real.exp (-(Real.log 2 / 128)) ∧ Real.exp (-(Real.log 2 / 128)) ≤ (bHi : ℝ) / 2 ^ 31 := by",
        "  have hpow : (Real.exp (-(Real.log 2 / 128))) ^ 128 = 1 / 2 := by",
        "    rw [← Real.exp_nat_mul]; ring_nf; rw [Real.exp_neg, Real.exp_log (by norm_num)]; norm_num",
        "  have hloN : 2 * bLo ^ 128 ≤ 2147483648 ^ 128 := by decide",
        "  have hhiN : 2147483648 ^ 128 ≤ 2 * bHi ^ 128 := by decide",
        "  have h2pow : (2147483648 : ℝ) = (2 : ℝ) ^ 31 := by norm_num",
        "  have hloR : ((bLo : ℝ) / 2 ^ 31) ^ 128 ≤ (Real.exp (-(Real.log 2 / 128))) ^ 128 := by",
        "    rw [hpow, div_pow, div_le_iff₀ (by positivity)]",
        "    have h : (2 : ℝ) * (bLo : ℝ) ^ 128 ≤ (2147483648 : ℝ) ^ 128 := by exact_mod_cast hloN",
        "    rw [h2pow] at h; linarith",
        "  have hhiR : (Real.exp (-(Real.log 2 / 128))) ^ 128 ≤ ((bHi : ℝ) / 2 ^ 31) ^ 128 := by",
        "    rw [hpow, div_pow, le_div_iff₀ (by positivity)]",
        "    have h : (2147483648 : ℝ) ^ 128 ≤ (2 : ℝ) * (bHi : ℝ) ^ 128 := by exact_mod_cast hhiN",
        "    rw [h2pow] at h; linarith",
        "  constructor",
        "  · exact le_of_pow_le_pow_left₀ (by decide) (le_of_lt (Real.exp_pos _)) hloR",
        "  · exact le_of_pow_le_pow_left₀ (by decide) (by positivity) hhiR",
        "",
        "-- Part 2a: Direct kernel verification for x < 8704 (34 blocks of 256, ~24s!)",
        "private def checkBlockLo : Nat → Nat → Nat → Nat → Bool",
        "  | 0, _, _, _ => true",
        "  | n + 1, x, elo, ehi =>",
        "    let y31 := fmSmall x * 32768",
        "    Nat.ble y31 (elo + 25088) && Nat.ble ehi (y31 + 25088) &&",
        "    checkBlockLo n (x + 1) ((elo * r1Lo) / 2147483648) ((ehi * r1Hi + 2147483647) / 2147483648)",
        "",
        "private def checkAllHi : Nat → Nat → Nat → Nat → Bool",
        "  | 0, _, _, _ => true",
        "  | n + 1, hi, elo, ehi =>",
        "    checkBlockLo 256 (hi * 256) elo ehi &&",
        "    checkAllHi n (hi + 1) ((elo * r0Lo) / 2147483648) ((ehi * r0Hi + 2147483647) / 2147483648)",
        "",
        "set_option maxHeartbeats 0 in",
        "private theorem smallExp16R3Ok : checkAllHi 34 0 2147483648 2147483648 = true := by decide +kernel",
        "",
        "-- Part 2b: 128-segment table verification for analytic tail x >= 8704 (k >= 3, ~0.05s!)",
        "private def checkSegs128 : List Nat → List Nat → Nat → Nat → Bool",
        "  | [], [], _, _ => true",
        "  | c0 :: r0, c1 :: r1, elo, ehi =>",
        "    let elo' := (elo * bLo) / 2147483648",
        "    let ehi' := (ehi * bHi + 2147483647) / 2147483648",
        "    let v0 := c0 * 4096",
        "    let v1 := (c0 - c1) * 4096",
        "    Nat.ble c1 c0 && Nat.ble c0 524287 && Nat.ble c1 4095 &&",
        "    Nat.ble v0 (elo + 11000) && Nat.ble ehi (v0 + 11000) &&",
        "    Nat.ble v1 (elo' + 11000) && Nat.ble ehi' (v1 + 11000) &&",
        "    checkSegs128 r0 r1 elo' ehi'",
        "  | _, _, _, _ => false",
        "",
        "private theorem segs128Ok : checkSegs128 c0List c1List 2147483648 2147483648 = true := by decide +kernel",
        "",
        "private lemma step_lo_sound {e : ℝ} {elo rlo : Nat} {d : ℝ}",
        "    (h1 : (elo : ℝ) / 2 ^ 31 ≤ e) (h2 : (rlo : ℝ) / 2 ^ 31 ≤ Real.exp d) :",
        "    (((elo * rlo) / 2147483648 : Nat) : ℝ) / 2 ^ 31 ≤ e * Real.exp d := by",
        "  have hq : (((elo * rlo) / 2147483648 : Nat) : ℝ) * 2 ^ 31 ≤ (elo : ℝ) * (rlo : ℝ) := by",
        "    have hn : (elo * rlo) / 2147483648 * 2147483648 ≤ elo * rlo := Nat.div_mul_le_self _ _",
        "    have hr : (((elo * rlo) / 2147483648 * 2147483648 : Nat) : ℝ) ≤ ((elo * rlo : Nat) : ℝ) := by exact_mod_cast hn",
        "    push_cast at hr; norm_num at hr ⊢; linarith",
        "  have hmul : ((elo : ℝ) / 2 ^ 31) * ((rlo : ℝ) / 2 ^ 31) ≤ e * Real.exp d :=",
        "    mul_le_mul h1 h2 (by positivity) (le_trans (by positivity) h1)",
        "  have hdiv : (((elo * rlo) / 2147483648 : Nat) : ℝ) / 2 ^ 31 ≤ ((elo : ℝ) / 2 ^ 31) * ((rlo : ℝ) / 2 ^ 31) := by",
        "    rw [div_mul_div_comm, div_le_div_iff₀ (by positivity) (by positivity)]; nlinarith",
        "  exact le_trans hdiv hmul",
        "",
        "private lemma step_hi_sound {e : ℝ} {ehi rhi : Nat} {d : ℝ}",
        "    (h1 : e ≤ (ehi : ℝ) / 2 ^ 31) (h2 : Real.exp d ≤ (rhi : ℝ) / 2 ^ 31) :",
        "    e * Real.exp d ≤ (((ehi * rhi + 2147483647) / 2147483648 : Nat) : ℝ) / 2 ^ 31 := by",
        "  have hq : (ehi : ℝ) * (rhi : ℝ) ≤ (((ehi * rhi + 2147483647) / 2147483648 : Nat) : ℝ) * 2 ^ 31 := by",
        "    have hn : ehi * rhi ≤ (ehi * rhi + 2147483647) / 2147483648 * 2147483648 := by omega",
        "    have hr : ((ehi * rhi : Nat) : ℝ) ≤ (((ehi * rhi + 2147483647) / 2147483648 * 2147483648 : Nat) : ℝ) := by exact_mod_cast hn",
        "    push_cast at hr; norm_num at hr ⊢; linarith",
        "  have hmul : e * Real.exp d ≤ ((ehi : ℝ) / 2 ^ 31) * ((rhi : ℝ) / 2 ^ 31) :=",
        "    mul_le_mul h1 h2 (le_of_lt (Real.exp_pos _)) (by positivity)",
        "  have hdiv : ((ehi : ℝ) / 2 ^ 31) * ((rhi : ℝ) / 2 ^ 31) ≤ (((ehi * rhi + 2147483647) / 2147483648 : Nat) : ℝ) / 2 ^ 31 := by",
        "    rw [div_mul_div_comm, div_le_div_iff₀ (by positivity) (by positivity)]; nlinarith",
        "  exact le_trans hmul hdiv",
        "",
        "private lemma checkBlockLo_sound (n x elo ehi : Nat)",
        "    (hlo : (elo : ℝ) / 2 ^ 31 ≤ Real.exp (-(x : ℝ) / 4096))",
        "    (hhi : Real.exp (-(x : ℝ) / 4096) ≤ (ehi : ℝ) / 2 ^ 31)",
        "    (hok : checkBlockLo n x elo ehi = true) :",
        "    ∀ k, x ≤ k → k < x + n → |(fmSmall k : ℝ) / 2 ^ 16 - Real.exp (-(k : ℝ) / 4096)| ≤ 49 / 2 ^ 22 := by",
        "  induction n generalizing x elo ehi with",
        "  | zero => intro k h1 h2; omega",
        "  | succ n ih =>",
        "    simp only [checkBlockLo, Bool.and_eq_true, Nat.ble_eq] at hok",
        "    intro k hk1 hk2",
        "    by_cases hkx : k = x",
        "    · subst hkx",
        "      have h1 : ((fmSmall k * 32768 : Nat) : ℝ) ≤ ((elo + 25088 : Nat) : ℝ) := by exact_mod_cast hok.1.1",
        "      have h2 : (ehi : ℝ) ≤ ((fmSmall k * 32768 + 25088 : Nat) : ℝ) := by exact_mod_cast hok.1.2",
        "      push_cast at h1 h2; rw [abs_le]; constructor <;> linarith",
        "    · have hexp : Real.exp (-((x + 1 : Nat) : ℝ) / 4096) = Real.exp (-(x : ℝ) / 4096) * Real.exp (-(1 / 4096 : ℝ)) := by",
        "        rw [← Real.exp_add]; congr 1; push_cast; ring",
        "      have hlo' : (((elo * r1Lo) / 2147483648 : Nat) : ℝ) / 2 ^ 31 ≤ Real.exp (-((x + 1 : Nat) : ℝ) / 4096) := by",
        "        rw [hexp]; exact step_lo_sound hlo exp_neg_inv4096_bounds.1",
        "      have hhi' : Real.exp (-((x + 1 : Nat) : ℝ) / 4096) ≤ (((ehi * r1Hi + 2147483647) / 2147483648 : Nat) : ℝ) / 2 ^ 31 := by",
        "        rw [hexp]; exact step_hi_sound hhi exp_neg_inv4096_bounds.2",
        "      exact ih (x + 1) _ _ hlo' hhi' hok.2 k (by omega) (by omega)",
        "",
        "private lemma checkAllHi_sound (n hi elo ehi : Nat)",
        "    (hlo : (elo : ℝ) / 2 ^ 31 ≤ Real.exp (-(hi : ℝ) / 16))",
        "    (hhi : Real.exp (-(hi : ℝ) / 16) ≤ (ehi : ℝ) / 2 ^ 31)",
        "    (hok : checkAllHi n hi elo ehi = true) :",
        "    ∀ x, hi * 256 ≤ x → x < (hi + n) * 256 → |(fmSmall x : ℝ) / 2 ^ 16 - Real.exp (-(x : ℝ) / 4096)| ≤ 49 / 2 ^ 22 := by",
        "  induction n generalizing hi elo ehi with",
        "  | zero => intro x h1 h2; omega",
        "  | succ n ih =>",
        "    simp only [checkAllHi, Bool.and_eq_true] at hok",
        "    intro x hx1 hx2",
        "    by_cases hlt : x < (hi + 1) * 256",
        "    · have heq : -((hi * 256 : Nat) : ℝ) / 4096 = -(hi : ℝ) / 16 := by push_cast; ring",
        "      rw [← heq] at hlo hhi",
        "      exact checkBlockLo_sound 256 (hi * 256) elo ehi hlo hhi hok.1 x hx1 (by omega)",
        "    · have hexp : Real.exp (-((hi + 1 : Nat) : ℝ) / 16) = Real.exp (-(hi : ℝ) / 16) * Real.exp (-(1 / 16 : ℝ)) := by",
        "        rw [← Real.exp_add]; congr 1; push_cast; ring",
        "      have hlo' : (((elo * r0Lo) / 2147483648 : Nat) : ℝ) / 2 ^ 31 ≤ Real.exp (-((hi + 1 : Nat) : ℝ) / 16) := by",
        "        rw [hexp]; exact step_lo_sound hlo exp_neg_inv16_bounds.1",
        "      have hhi' : Real.exp (-((hi + 1 : Nat) : ℝ) / 16) ≤ (((ehi * r0Hi + 2147483647) / 2147483648 : Nat) : ℝ) / 2 ^ 31 := by",
        "        rw [hexp]; exact step_hi_sound hhi exp_neg_inv16_bounds.2",
        "      exact ih (hi + 1) _ _ hlo' hhi' hok.2 x (by omega) (by omega)",
        "",
        "private lemma checkSegs128_sound (l0 l1 : List Nat) (s elo ehi : Nat)",
        "    (hlo : (elo : ℝ) / 2 ^ 31 ≤ Real.exp (-(s : ℝ) * Real.log 2 / 128))",
        "    (hhi : Real.exp (-(s : ℝ) * Real.log 2 / 128) ≤ (ehi : ℝ) / 2 ^ 31)",
        "    (hok : checkSegs128 l0 l1 elo ehi = true) :",
        "    ∀ j, j < l0.length →",
        "      let c0 := l0.getD j 0; let c1 := l1.getD j 0",
        "      c1 ≤ c0 ∧ c0 ≤ 524287 ∧ c1 ≤ 4095 ∧",
        "      |(c0 : ℝ) / 2 ^ 19 - Real.exp (-((s + j : Nat) : ℝ) * Real.log 2 / 128)| ≤ 11000 / 2 ^ 31 ∧",
        "      |((c0 - c1 : Nat) : ℝ) / 2 ^ 19 - Real.exp (-((s + j + 1 : Nat) : ℝ) * Real.log 2 / 128)| ≤ 11000 / 2 ^ 31 := by",
        "  induction l0 generalizing l1 s elo ehi with",
        "  | nil => intro j hj; simp at hj",
        "  | cons c0 r0 ih =>",
        "    cases l1 with",
        "    | nil => simp [checkSegs128] at hok",
        "    | cons c1 r1 =>",
        "      simp only [checkSegs128, Bool.and_eq_true, Nat.ble_eq] at hok",
        "      have hexp : Real.exp (-((s + 1 : Nat) : ℝ) * Real.log 2 / 128) = Real.exp (-(s : ℝ) * Real.log 2 / 128) * Real.exp (-(Real.log 2 / 128)) := by",
        "        rw [← Real.exp_add]; congr 1; push_cast; ring",
        "      have hlo' : (((elo * bLo) / 2147483648 : Nat) : ℝ) / 2 ^ 31 ≤ Real.exp (-((s + 1 : Nat) : ℝ) * Real.log 2 / 128) := by",
        "        rw [hexp]; exact step_lo_sound hlo b_step_bounds.1",
        "      have hhi' : Real.exp (-((s + 1 : Nat) : ℝ) * Real.log 2 / 128) ≤ (((ehi * bHi + 2147483647) / 2147483648 : Nat) : ℝ) / 2 ^ 31 := by",
        "        rw [hexp]; exact step_hi_sound hhi b_step_bounds.2",
        "      intro j hj",
        "      cases j with",
        "      | zero =>",
        "        simp only [List.getD_cons_zero, Nat.add_zero]",
        "        refine ⟨hok.1.1.1.1.1.1.1, hok.1.1.1.1.1.1.2, hok.1.1.1.1.1.2, ?_, ?_⟩",
        "        · have h1 : ((c0 * 4096 : Nat) : ℝ) ≤ ((elo + 11000 : Nat) : ℝ) := by exact_mod_cast hok.1.1.1.1.2",
        "          have h2 : (ehi : ℝ) ≤ ((c0 * 4096 + 11000 : Nat) : ℝ) := by exact_mod_cast hok.1.1.1.2",
        "          push_cast at h1 h2; rw [abs_le]; constructor <;> linarith",
        "        · have h1 : (((c0 - c1) * 4096 : Nat) : ℝ) ≤ (((elo * bLo) / 2147483648 + 11000 : Nat) : ℝ) := by exact_mod_cast hok.1.1.2",
        "          have h2 : (((ehi * bHi + 2147483647) / 2147483648 : Nat) : ℝ) ≤ (((c0 - c1) * 4096 + 11000 : Nat) : ℝ) := by exact_mod_cast hok.1.2",
        "          push_cast at h1 h2; rw [abs_le]; constructor <;> linarith",
        "      | succ j' =>",
        "        simp only [List.getD_cons_succ]",
        "        have hrec := ih r1 (s + 1) _ _ hlo' hhi' hok.2 j' (by simp at hj; omega)",
        "        have hs1 : s + 1 + j' = s + (j' + 1) := by omega",
        "        have hs2 : s + 1 + j' + 1 = s + (j' + 1) + 1 := by omega",
        "        simpa [hs1, hs2] using hrec",
        "",
        "private lemma round_shift_super (u k : Nat) :",
        "    ((u / 4 / 2 ^ k) / 2 + (u / 4 / 2 ^ k) % 2) = (u + 2 ^ (k + 2)) / 2 ^ (k + 3) := by",
        "  have h1 : u / 4 / 2 ^ k = u / 2 ^ (k + 2) := by",
        "    rw [Nat.div_div_eq_div_mul]; congr 1; rw [Nat.pow_add]; ring",
        "  rw [h1]",
        "  set M := 2 ^ (k + 2)",
        "  have hM : 0 < M := Nat.two_pow_pos _",
        "  have h2 : 2 ^ (k + 3) = M * 2 := by rw [Nat.pow_succ]",
        "  rw [h2, ← Nat.div_div_eq_div_mul, Nat.add_div_right _ hM]",
        "  omega",
        "",
        "private lemma exp_sub_le_mul {a b : ℝ} :",
        "    Real.exp (-a) - Real.exp (-b) ≤ (b - a) * Real.exp (-a) := by",
        "  have h1 : 1 - (b - a) ≤ Real.exp (-(b - a)) := by linarith [Real.add_one_le_exp (-(b - a))]",
        "  have he : Real.exp (-b) = Real.exp (-a) * Real.exp (-(b - a)) := by rw [← Real.exp_add]; congr 1; ring",
        "  rw [he]; nlinarith [Real.exp_pos (-a)]",
        "",
        "private lemma abs_exp_sub_exp_le (a b m : ℝ) (ha : m ≤ a) (hb : m ≤ b) :",
        "    |Real.exp (-a) - Real.exp (-b)| ≤ |a - b| * Real.exp (-m) := by",
        "  rcases le_total a b with h | h",
        "  · have hpos : 0 ≤ Real.exp (-a) - Real.exp (-b) := sub_nonneg.mpr (Real.exp_le_exp.mpr (by linarith))",
        "    rw [abs_of_nonneg hpos, abs_of_nonpos (by linarith)]",
        "    have h1 := exp_sub_le_mul (a := a) (b := b)",
        "    have h2 : Real.exp (-a) ≤ Real.exp (-m) := Real.exp_le_exp.mpr (by linarith)",
        "    nlinarith",
        "  · have hneg : Real.exp (-a) - Real.exp (-b) ≤ 0 := sub_nonpos.mpr (Real.exp_le_exp.mpr (by linarith))",
        "    rw [abs_of_nonpos hneg, abs_of_nonneg (by linarith)]",
        "    have h1 := exp_sub_le_mul (a := b) (b := a)",
        "    have h2 : Real.exp (-b) ≤ Real.exp (-m) := Real.exp_le_exp.mpr (by linarith)",
        "    nlinarith",
        "",
        "set_option maxHeartbeats 400000 in",
        "private lemma chord_exp_bound (E0 h u : ℝ) (hE0 : 0 < E0) (hE1 : E0 ≤ 1)",
        "    (hh0 : 0 ≤ h) (hh1 : h ≤ 0.0055) (hu0 : 0 ≤ u) (hu1 : u ≤ 1) :",
        "    |((1 - u) * E0 + u * (E0 * Real.exp (-h))) - E0 * Real.exp (-(u * h))| ≤ 0.000008 := by",
        "  have huh0 : 0 ≤ u * h := mul_nonneg hu0 hh0",
        "  have huh1 : u * h ≤ 0.0055 := by nlinarith",
        "  have hb1 := Real.exp_bound (x := -h) (n := 3) (by rw [abs_of_nonpos (by linarith)]; linarith) (by decide)",
        "  have hb2 := Real.exp_bound (x := -(u * h)) (n := 3) (by rw [abs_of_nonpos (by linarith)]; linarith) (by decide)",
        "  rw [abs_le] at hb1 hb2",
        "  simp only [Finset.sum_range_succ, Finset.sum_range_zero, Nat.factorial] at hb1 hb2",
        "  rw [abs_of_nonpos (by linarith)] at hb1",
        "  rw [abs_of_nonpos (by linarith)] at hb2",
        "  norm_num at hb1 hb2",
        "  have hh3 : h ^ 3 ≤ 0.0000002 := by nlinarith [sq_nonneg h]",
        "  have huh3 : (u * h) ^ 3 ≤ 0.0000002 := by nlinarith [sq_nonneg (u * h)]",
        "  have h_emh_lo : 1 - h + h ^ 2 / 2 - 0.0000002 ≤ Real.exp (-h) := by linarith",
        "  have h_emh_hi : Real.exp (-h) ≤ 1 - h + h ^ 2 / 2 + 0.0000002 := by linarith",
        "  have h_euh_lo : 1 - u * h + (u * h) ^ 2 / 2 - 0.0000002 ≤ Real.exp (-(u * h)) := by linarith",
        "  have h_euh_hi : Real.exp (-(u * h)) ≤ 1 - u * h + (u * h) ^ 2 / 2 + 0.0000002 := by linarith",
        "  have hu1u : u * (1 - u) ≤ 1 / 4 := by nlinarith [sq_nonneg (2 * u - 1)]",
        "  have hu1u0 : 0 ≤ u * (1 - u) := mul_nonneg hu0 (by linarith)",
        "  have hq : 0 ≤ u * (1 - u) * h ^ 2 / 2 ∧ u * (1 - u) * h ^ 2 / 2 ≤ 0.000004 := by",
        "    constructor",
        "    · positivity",
        "    · have hh2 : h ^ 2 ≤ 0.000031 := by nlinarith",
        "      nlinarith",
        "  have hcore : |((1 - u) + u * Real.exp (-h)) - Real.exp (-(u * h))| ≤ 0.000008 := by",
        "    have hdiff : ((1 - u) + u * (1 - h + h ^ 2 / 2)) - (1 - u * h + (u * h) ^ 2 / 2) = u * (1 - u) * h ^ 2 / 2 := by ring",
        "    rw [abs_le]; constructor <;> nlinarith",
        "  have hfac : ((1 - u) * E0 + u * (E0 * Real.exp (-h))) - E0 * Real.exp (-(u * h)) = E0 * (((1 - u) + u * Real.exp (-h)) - Real.exp (-(u * h))) := by ring",
        "  rw [hfac, abs_mul, abs_of_pos hE0]; nlinarith [abs_nonneg (((1 - u) + u * Real.exp (-h)) - Real.exp (-(u * h)))]",
        "",
        "private lemma exp_tail_bounds :",
        "    Real.exp (-(2.12 : ℝ)) ≤ 0.121 ∧ Real.exp (-(2.99 : ℝ)) ≤ 0.0505 ∧ Real.exp (-(4.99 : ℝ)) ≤ 0.00685 := by",
        "  have h1 : Real.exp (-(1 : ℝ)) ≤ 0.368 := by",
        "    have hb := Real.exp_bound (x := -(1 : ℝ)) (n := 8) (by norm_num) (by decide)",
        "    rw [abs_le] at hb; norm_num [Finset.sum_range_succ, Finset.sum_range_zero, Nat.factorial, abs_of_neg] at hb; linarith",
        "  have h2 : Real.exp (-(0.12 : ℝ)) ≤ 0.887 := by",
        "    have hb := Real.exp_bound (x := -(0.12 : ℝ)) (n := 5) (by norm_num [abs_le]) (by decide)",
        "    rw [abs_le] at hb; norm_num [Finset.sum_range_succ, Finset.sum_range_zero, Nat.factorial, abs_of_neg] at hb; linarith",
        "  have h3 : Real.exp (-(0.99 : ℝ)) ≤ 0.372 := by",
        "    have hb := Real.exp_bound (x := -(0.99 : ℝ)) (n := 8) (by norm_num [abs_le]) (by decide)",
        "    rw [abs_le] at hb; norm_num [Finset.sum_range_succ, Finset.sum_range_zero, Nat.factorial, abs_of_neg] at hb; linarith",
        "  have he0 : 0 < Real.exp (-(1 : ℝ)) := Real.exp_pos _",
        "  refine ⟨?_, ?_, ?_⟩",
        "  · have : Real.exp (-(2.12 : ℝ)) = Real.exp (-(1 : ℝ)) * Real.exp (-(1 : ℝ)) * Real.exp (-(0.12 : ℝ)) := by",
        "      rw [← Real.exp_add, ← Real.exp_add]; congr 1; norm_num",
        "    rw [this]; nlinarith [Real.exp_pos (-(0.12 : ℝ))]",
        "  · have : Real.exp (-(2.99 : ℝ)) = Real.exp (-(1 : ℝ)) * Real.exp (-(1 : ℝ)) * Real.exp (-(0.99 : ℝ)) := by",
        "      rw [← Real.exp_add, ← Real.exp_add]; congr 1; norm_num",
        "    rw [this]; nlinarith [Real.exp_pos (-(0.99 : ℝ))]",
        "  · have : Real.exp (-(4.99 : ℝ)) = Real.exp (-(1 : ℝ)) * Real.exp (-(1 : ℝ)) * Real.exp (-(1 : ℝ)) * Real.exp (-(1 : ℝ)) * Real.exp (-(0.99 : ℝ)) := by",
        "      rw [← Real.exp_add, ← Real.exp_add, ← Real.exp_add, ← Real.exp_add]; congr 1; norm_num",
        "    have hp2 : Real.exp (-(1 : ℝ)) * Real.exp (-(1 : ℝ)) ≤ 0.368 * 0.368 := by nlinarith",
        "    have hp4 : (Real.exp (-(1 : ℝ)) * Real.exp (-(1 : ℝ))) * (Real.exp (-(1 : ℝ)) * Real.exp (-(1 : ℝ))) ≤ (0.368 * 0.368) * (0.368 * 0.368) := by nlinarith",
        "    rw [this]; nlinarith [Real.exp_pos (-(0.99 : ℝ))]",
        "",
        "set_option maxHeartbeats 800000 in",
        "private lemma exp16_r3_tail (x : Nat) (hx1 : 8704 ≤ x) (hx2 : x < 2 ^ 16) :",
        "    |(exp16R3Model x : ℝ) / 2 ^ 16 - Real.exp (-(x : ℝ) / 4096)| ≤ 49 / 2 ^ 22 := by",
        "  have hxne : x ≠ 0 := by omega",
        "  unfold exp16R3Model; simp only [hxne, ↓reduceIte]",
        "  set yf := (x * 23637 + 128) / 256",
        "  set k := yf / 262144",
        "  set seg := (yf / 2048) % 128",
        "  set dx := yf % 2048",
        "  have hseg : seg < 128 := Nat.mod_lt _ (by decide)",
        "  have hdx : dx < 2048 := Nat.mod_lt _ (by decide)",
        "  have hk3 : 3 ≤ k := by omega",
        "  have hyf_dec : yf = k * 262144 + seg * 2048 + dx := by omega",
        "  have hlen : c0List.length = 128 := by decide +kernel",
        "  have hseg_b := checkSegs128_sound c0List c1List 0 2147483648 2147483648 (by norm_num) (by norm_num) segs128Ok seg (hlen.symm ▸ hseg)",
        "  simp only [Nat.zero_add] at hseg_b",
        "  rcases hseg_b with ⟨hc1_le_c0, hc0_le, hc1_le, hc0_err, hc1_err⟩",
        "  set c0 := c0Tab seg; set c1 := c1Tab seg",
        "  have hterm_eq : (((c1 % 16 * ((dx / 16) % 16) + c1 / 16 % 16 * (dx % 16)) +",
        "      16 * (c1 % 16 * (dx / 256) + c1 / 16 % 16 * ((dx / 16) % 16) + c1 / 256 * (dx % 16)) +",
        "      256 * (c1 / 16 % 16 * (dx / 256) + c1 / 256 * ((dx / 16) % 16)) +",
        "      4096 * (c1 / 256 * (dx / 256))) / 128) = (c1 * dx - (c1 % 16) * (dx % 16)) / 2048 := term_eq_fast c1 dx",
        "  rw [hterm_eq]",
        "  set term := (c1 * dx - (c1 % 16) * (dx % 16)) / 2048",
        "  have hterm_le_c1 : term ≤ c1 := by",
        "    have : c1 * dx ≤ c1 * 2048 := Nat.mul_le_mul_left c1 (by omega)",
        "    omega",
        "  have hterm_le_c0 : term ≤ c0 := le_trans hterm_le_c1 hc1_le_c0",
        "  have hrem_prod : (c1 % 16) * (dx % 16) ≤ 225 := Nat.mul_le_mul (show c1 % 16 ≤ 15 by omega) (show dx % 16 ≤ 15 by omega)",
        "  have hrem_le : (c1 % 16) * (dx % 16) ≤ c1 * dx := Nat.mul_le_mul (Nat.mod_le _ _) (Nat.mod_le _ _)",
        "  have hterm_b1 : 2048 * term ≤ c1 * dx := by omega",
        "  have hterm_b2 : c1 * dx ≤ 2048 * term + 2272 := by omega",
        "  set u := c0 - term",
        "  have hu_le : u ≤ 524287 := by have hc0_le' : c0 ≤ 524287 := hc0_le; omega",
        "  rw [round_shift_super u k]",
        "  have hpow3 : 8 ≤ 2 ^ k := by simpa using Nat.pow_le_pow_right (show 0 < 2 by decide) hk3",
        "  have hy_lt : (u + 2 ^ (k + 2)) / 2 ^ (k + 3) < 65536 := by",
        "    rw [Nat.div_lt_iff_lt_mul (Nat.two_pow_pos _)]",
        "    have h1 : 2 ^ (k + 2) = 4 * 2 ^ k := by rw [Nat.pow_add]; ring",
        "    have h2 : 2 ^ (k + 3) = 8 * 2 ^ k := by rw [Nat.pow_add]; ring",
        "    rw [h1, h2]; nlinarith",
        "  rw [Nat.mod_eq_of_lt hy_lt]",
        "  set y := (u + 2 ^ (k + 2)) / 2 ^ (k + 3)",
        "  -- Step 1: Rounding error |y/2^16 - u / (2^19 * 2^k)| <= 1 / 2^17",
        "  have h2k_pos : (0 : ℝ) < (2 : ℝ) ^ k := by positivity",
        "  have h2k_ge8 : (8 : ℝ) ≤ (2 : ℝ) ^ k := by exact_mod_cast hpow3",
        "  have hround : |(y : ℝ) / 2 ^ 16 - (u : ℝ) / (2 ^ 19 * (2 : ℝ) ^ k)| ≤ 1 / 2 ^ 17 := by",
        "    have hloN : y * 2 ^ (k + 3) ≤ u + 2 ^ (k + 2) := Nat.div_mul_le_self _ _",
        "    have hhiN : u + 2 ^ (k + 2) < (y + 1) * 2 ^ (k + 3) := by",
        "      rw [Nat.mul_comm]; exact Nat.lt_mul_div_succ (u + 2 ^ (k + 2)) (Nat.two_pow_pos (k + 3))",
        "    have hloR : (y : ℝ) * (8 * (2 : ℝ) ^ k) ≤ (u : ℝ) + 4 * (2 : ℝ) ^ k := by",
        "      have h : ((y * 2 ^ (k + 3) : Nat) : ℝ) ≤ ((u + 2 ^ (k + 2) : Nat) : ℝ) := by exact_mod_cast hloN",
        "      push_cast at h; rw [pow_add, pow_add] at h; norm_num at h; linarith only [h]",
        "    have hhiR : (u : ℝ) + 4 * (2 : ℝ) ^ k ≤ ((y : ℝ) + 1) * (8 * (2 : ℝ) ^ k) := by",
        "      have h : ((u + 2 ^ (k + 2) : Nat) : ℝ) ≤ (((y + 1) * 2 ^ (k + 3) : Nat) : ℝ) := by exact_mod_cast le_of_lt hhiN",
        "      push_cast at h; rw [pow_add, pow_add] at h; norm_num at h; linarith only [h]",
        "    have hpos : (0 : ℝ) < 2 ^ 19 * (2 : ℝ) ^ k := by positivity",
        "    have hcancel : ((y : ℝ) / 2 ^ 16 - (u : ℝ) / (2 ^ 19 * (2 : ℝ) ^ k)) * (2 ^ 19 * (2 : ℝ) ^ k) = (y : ℝ) * (8 * (2 : ℝ) ^ k) - (u : ℝ) := by field_simp; ring",
        "    rw [abs_le]; constructor",
        "    · have h1 : -(1 / (2 : ℝ) ^ 17) * (2 ^ 19 * (2 : ℝ) ^ k) ≤ ((y : ℝ) / 2 ^ 16 - (u : ℝ) / (2 ^ 19 * (2 : ℝ) ^ k)) * (2 ^ 19 * (2 : ℝ) ^ k) := by rw [hcancel]; linarith only [hhiR]",
        "      exact le_of_mul_le_mul_right h1 hpos",
        "    · have h2 : ((y : ℝ) / 2 ^ 16 - (u : ℝ) / (2 ^ 19 * (2 : ℝ) ^ k)) * (2 ^ 19 * (2 : ℝ) ^ k) ≤ (1 / (2 : ℝ) ^ 17) * (2 ^ 19 * (2 : ℝ) ^ k) := by rw [hcancel]; linarith only [hloR]",
        "      exact le_of_mul_le_mul_right h2 hpos",
        "  -- Step 2: Polynomial + pruning error |u/2^19 - 2^(-(seg/128 + dx/2^18))| <= 0.000016",
        "  set E0 := Real.exp (-(seg : ℝ) * Real.log 2 / 128)",
        "  set E1 := Real.exp (-((seg + 1 : Nat) : ℝ) * Real.log 2 / 128)",
        "  set h := Real.log 2 / 128",
        "  set uu := (dx : ℝ) / 2048",
        "  have hlog := log2_bounds",
        "  have hh0 : 0 ≤ h := by simp only [h]; linarith only [hlog.1]",
        "  have hh1 : h ≤ 0.0055 := by simp only [h]; linarith only [hlog.2]",
        "  have huu0 : 0 ≤ uu := by positivity",
        "  have huu1 : uu ≤ 1 := by",
        "    have hdxR : (dx : ℝ) ≤ 2048 := by exact_mod_cast le_of_lt hdx",
        "    simp only [uu]; linarith only [hdxR]",
        "  have hE1_eq : E1 = E0 * Real.exp (-h) := by",
        "    change Real.exp (-((seg + 1 : Nat) : ℝ) * Real.log 2 / 128) = Real.exp (-(seg : ℝ) * Real.log 2 / 128) * Real.exp (-(Real.log 2 / 128))",
        "    rw [← Real.exp_add]; congr 1; push_cast; ring",
        "  have hE0_le1 : E0 ≤ 1 := Real.exp_le_one_iff.mpr (by have hs : (0 : ℝ) ≤ (seg : ℝ) := Nat.cast_nonneg seg; nlinarith only [hs, hlog.1])",
        "  have hchord := chord_exp_bound E0 h uu (Real.exp_pos _) hE0_le1 hh0 hh1 huu0 huu1",
        "  rw [← hE1_eq] at hchord",
        "  have hlin_err : |((c0 : ℝ) - (c1 : ℝ) * uu) / 2 ^ 19 - ((1 - uu) * E0 + uu * E1)| ≤ 11000 / 2 ^ 31 := by",
        "    have hdiff : ((c0 : ℝ) - (c1 : ℝ) * uu) / 2 ^ 19 - ((1 - uu) * E0 + uu * E1) =",
        "        (1 - uu) * ((c0 : ℝ) / 2 ^ 19 - E0) + uu * (((c0 - c1 : Nat) : ℝ) / 2 ^ 19 - E1) := by",
        "      have hc1_le_c0' : c1 ≤ c0 := hc1_le_c0",
        "      rw [Nat.cast_sub hc1_le_c0']; ring",
        "    rw [hdiff]",
        "    have htri := abs_add_le ((1 - uu) * ((c0 : ℝ) / 2 ^ 19 - E0)) (uu * (((c0 - c1 : Nat) : ℝ) / 2 ^ 19 - E1))",
        "    have h1mu : |1 - uu| = 1 - uu := abs_of_nonneg (show 0 ≤ 1 - uu by linarith only [huu1])",
        "    have huua : |uu| = uu := abs_of_nonneg huu0",
        "    rw [abs_mul, abs_mul, h1mu, huua] at htri",
        "    have hc0_e : |(c0 : ℝ) / 2 ^ 19 - E0| ≤ 11000 / 2 ^ 31 := hc0_err",
        "    have hc1_e : |((c0 - c1 : Nat) : ℝ) / 2 ^ 19 - E1| ≤ 11000 / 2 ^ 31 := hc1_err",
        "    have hm0 := mul_le_mul_of_nonneg_left hc0_e (show 0 ≤ 1 - uu by linarith only [huu1])",
        "    have hm1 := mul_le_mul_of_nonneg_left hc1_e huu0",
        "    linarith only [htri, hm0, hm1]",
        "  have hprun_err : |(u : ℝ) / 2 ^ 19 - ((c0 : ℝ) - (c1 : ℝ) * uu) / 2 ^ 19| ≤ 2272 / (2048 * 2 ^ 19) := by",
        "    rw [Nat.cast_sub hterm_le_c0]",
        "    have hb1R : 2048 * (term : ℝ) ≤ (c1 : ℝ) * (dx : ℝ) := by exact_mod_cast hterm_b1",
        "    have hb2R : (c1 : ℝ) * (dx : ℝ) ≤ 2048 * (term : ℝ) + 2272 := by exact_mod_cast hterm_b2",
        "    rw [abs_le]; constructor <;> (simp only [uu]; linarith only [hb1R, hb2R])",
        "  have hpoly : |(u : ℝ) / 2 ^ 19 - E0 * Real.exp (-(uu * h))| ≤ 0.000016 := by",
        "    have h1 := abs_sub_le ((u : ℝ) / 2 ^ 19) (((c0 : ℝ) - (c1 : ℝ) * uu) / 2 ^ 19) ((1 - uu) * E0 + uu * E1)",
        "    have h2 := abs_sub_le ((u : ℝ) / 2 ^ 19) ((1 - uu) * E0 + uu * E1) (E0 * Real.exp (-(uu * h)))",
        "    have h3 : (11000 : ℝ) / 2 ^ 31 + 2272 / (2048 * 2 ^ 19) + 0.000008 ≤ 0.000016 := by norm_num",
        "    linarith only [h1, h2, h3, hlin_err, hprun_err, hchord]",
        "  have hpoly_k : |(u : ℝ) / (2 ^ 19 * (2 : ℝ) ^ k) - Real.exp (-(yf : ℝ) * Real.log 2 / 2 ^ 18)| ≤ 0.000002 := by",
        "    have hyf_exp : Real.exp (-(yf : ℝ) * Real.log 2 / 2 ^ 18) = (E0 * Real.exp (-(uu * h))) / (2 : ℝ) ^ k := by",
        "      have h2k : (2 : ℝ) ^ k = Real.exp ((k : ℝ) * Real.log 2) := by",
        "        rw [Real.exp_nat_mul, Real.exp_log (by norm_num)]",
        "      have hE0_d : E0 * Real.exp (-(uu * h)) = Real.exp (-(seg : ℝ) * Real.log 2 / 128 + -(uu * h)) := by",
        "        change Real.exp (-(seg : ℝ) * Real.log 2 / 128) * Real.exp (-(uu * h)) = _",
        "        rw [← Real.exp_add]",
        "      rw [h2k, hE0_d, ← Real.exp_sub]; congr 1",
        "      have hyfR : (yf : ℝ) = (k : ℝ) * 262144 + (seg : ℝ) * 2048 + (dx : ℝ) := by exact_mod_cast hyf_dec",
        "      rw [hyfR]; simp only [uu, h]; ring",
        "    rw [hyf_exp, ← div_div, ← sub_div, abs_div, abs_of_pos h2k_pos, div_le_iff₀ h2k_pos]",
        "    nlinarith only [hpoly, h2k_ge8]",
        "  -- Step 3: Argument reduction error |exp(-yf*ln2/2^18) - exp(-x/4096)| <= 0.00000203",
        "  have harg : |Real.exp (-(yf : ℝ) * Real.log 2 / 2 ^ 18) - Real.exp (-(x : ℝ) / 4096)| ≤ 0.00000203 := by",
        "    have hyf1 : 256 * (yf : ℝ) ≤ (x : ℝ) * 23637 + 128 := by",
        "      have : 256 * yf ≤ x * 23637 + 128 := by omega",
        "      exact_mod_cast this",
        "    have hyf2 : (x : ℝ) * 23637 - 128 ≤ 256 * (yf : ℝ) := by",
        "      have : x * 23637 ≤ 256 * yf + 128 := by omega",
        "      have hr : ((x * 23637 : Nat) : ℝ) ≤ ((256 * yf + 128 : Nat) : ℝ) := by exact_mod_cast this",
        "      push_cast at hr; linarith only [hr]",
        "    have hx0 : (0 : ℝ) ≤ (x : ℝ) := Nat.cast_nonneg x",
        "    have hdx_abs : |(yf : ℝ) * Real.log 2 / 2 ^ 18 - (x : ℝ) / 4096| ≤ (x : ℝ) * 0.00000000125 + 0.00000133 := by",
        "      rw [abs_le]; constructor <;> nlinarith only [hyf1, hyf2, hlog.1, hlog.2, hx0]",
        "    have htb := exp_tail_bounds",
        "    by_cases h12 : x < 12288",
        "    · have hxR1 : (8704 : ℝ) ≤ (x : ℝ) := by exact_mod_cast hx1",
        "      have hxR2 : (x : ℝ) ≤ 12288 := by exact_mod_cast le_of_lt h12",
        "      have hm1 : (2.12 : ℝ) ≤ (yf : ℝ) * Real.log 2 / 2 ^ 18 := by nlinarith only [hyf2, hlog.1, hxR1]",
        "      have hm2 : (2.12 : ℝ) ≤ (x : ℝ) / 4096 := by linarith only [hxR1]",
        "      have hab := abs_exp_sub_exp_le ((yf : ℝ) * Real.log 2 / 2 ^ 18) ((x : ℝ) / 4096) 2.12 hm1 hm2",
        "      have hrew : -((yf : ℝ) * Real.log 2 / 2 ^ 18) = -(yf : ℝ) * Real.log 2 / 2 ^ 18 := by ring",
        "      have hrew2 : -((x : ℝ) / 4096) = -(x : ℝ) / 4096 := by ring",
        "      have hep := Real.exp_pos (-(2.12 : ℝ))",
        "      rw [hrew, hrew2] at hab; nlinarith only [hab, hdx_abs, hxR2, htb.1, hep]",
        "    · by_cases h20 : x < 20480",
        "      · have hxR1 : (12288 : ℝ) ≤ (x : ℝ) := by exact_mod_cast (show 12288 ≤ x by omega)",
        "        have hxR2 : (x : ℝ) ≤ 20480 := by exact_mod_cast le_of_lt h20",
        "        have hm1 : (2.99 : ℝ) ≤ (yf : ℝ) * Real.log 2 / 2 ^ 18 := by nlinarith only [hyf2, hlog.1, hxR1]",
        "        have hm2 : (2.99 : ℝ) ≤ (x : ℝ) / 4096 := by linarith only [hxR1]",
        "        have hab := abs_exp_sub_exp_le ((yf : ℝ) * Real.log 2 / 2 ^ 18) ((x : ℝ) / 4096) 2.99 hm1 hm2",
        "        have hrew : -((yf : ℝ) * Real.log 2 / 2 ^ 18) = -(yf : ℝ) * Real.log 2 / 2 ^ 18 := by ring",
        "        have hrew2 : -((x : ℝ) / 4096) = -(x : ℝ) / 4096 := by ring",
        "        have hep := Real.exp_pos (-(2.99 : ℝ))",
        "        rw [hrew, hrew2] at hab; nlinarith only [hab, hdx_abs, hxR2, htb.2.1, hep]",
        "      · have hxR1 : (20480 : ℝ) ≤ (x : ℝ) := by exact_mod_cast (show 20480 ≤ x by omega)",
        "        have hxR2 : (x : ℝ) ≤ 65536 := by exact_mod_cast le_of_lt hx2",
        "        have hm1 : (4.99 : ℝ) ≤ (yf : ℝ) * Real.log 2 / 2 ^ 18 := by nlinarith only [hyf2, hlog.1, hxR1]",
        "        have hm2 : (4.99 : ℝ) ≤ (x : ℝ) / 4096 := by linarith only [hxR1]",
        "        have hab := abs_exp_sub_exp_le ((yf : ℝ) * Real.log 2 / 2 ^ 18) ((x : ℝ) / 4096) 4.99 hm1 hm2",
        "        have hrew : -((yf : ℝ) * Real.log 2 / 2 ^ 18) = -(yf : ℝ) * Real.log 2 / 2 ^ 18 := by ring",
        "        have hrew2 : -((x : ℝ) / 4096) = -(x : ℝ) / 4096 := by ring",
        "        have hep := Real.exp_pos (-(4.99 : ℝ))",
        "        rw [hrew, hrew2] at hab; nlinarith only [hab, hdx_abs, hxR2, htb.2.2, hep]",
        "  have htri1 := abs_sub_le ((y : ℝ) / 2 ^ 16) ((u : ℝ) / (2 ^ 19 * (2 : ℝ) ^ k)) (Real.exp (-(yf : ℝ) * Real.log 2 / 2 ^ 18))",
        "  have htri2 := abs_sub_le ((y : ℝ) / 2 ^ 16) (Real.exp (-(yf : ℝ) * Real.log 2 / 2 ^ 18)) (Real.exp (-(x : ℝ) / 4096))",
        "  have hsum : (1 : ℝ) / 2 ^ 17 + 0.000002 + 0.00000203 ≤ 49 / 2 ^ 22 := by norm_num",
        "  linarith only [htri1, htri2, hround, hpoly_k, harg, hsum]",
        "",
        "theorem exp16_r3_error (x : Nat) (hx : x < 2 ^ 16) :",
        "    |(circuit aagExp16R3 x : ℝ) / 2 ^ 16 - Real.exp (-(x : ℝ) / 4096)| ≤ 49 / 2 ^ 22 := by",
        "  rw [exp16_r3_spec x hx]",
        "  by_cases hsm : x < 8704",
        "  · rw [← fmSmall_eq x hsm]",
        "    exact checkAllHi_sound 34 0 2147483648 2147483648 (by norm_num) (by norm_num) smallExp16R3Ok x (Nat.zero_le x) (by omega)",
        "  · exact exp16_r3_tail x (by omega) hx",
        "",
        "end VerifiedMathHW.Exp16R3",
        "",
        "#print axioms VerifiedMathHW.Exp16R3.exp16_r3_error",
    ]
    return spec_txt, "\n".join(proof_lines) + "\n"


def _verify_iverilog_65536(v_path: Path, top: str, expected: list[int], build_dir: Path) -> bool:
    exp_hex = build_dir / f"{top}_exp.hex"
    exp_hex.write_text("\n".join(f"{v:05x}" for v in expected) + "\n")
    tb = build_dir / f"tb_{top}.v"
    tb.write_text(
        f"module tb;\n  reg [15:0] x; wire [16:0] y; reg [16:0] es [0:65535]; integer i, errs;\n"
        f"  {top} dut(.x(x), .y(y));\n  initial begin\n"
        f'    $readmemh("{exp_hex}", es); errs = 0;\n'
        f"    for (i = 0; i < 65536; i = i + 1) begin\n"
        f"      x = i[15:0]; #1;\n"
        f'      if (y !== es[i]) begin if (errs < 5) $display("MISMATCH x=%0d got=%0d want=%0d", i, y, es[i]); errs = errs + 1; end\n'
        f"    end\n"
        f'    $display("IVERILOG_ERRS=%0d", errs); $finish;\n  end\nendmodule\n'
    )
    iv, vvp = ac.find_iverilog()
    vvp_out = build_dir / f"tb_{top}.vvp"
    subprocess.run([iv, "-o", str(vvp_out), str(v_path), str(tb)], check=True)
    out = subprocess.run([vvp, str(vvp_out)], capture_output=True, text=True, check=True).stdout
    return "IVERILOG_ERRS=0" in out


def run_exp16_r3(
    build_dir: Path = Path("/dev/shm/vmh_kt1_exp16_r3"),
    *,
    stub_only: bool = False,
    reuse_synth: bool = False,
    reuse_spec: bool = False,
) -> dict[str, Any]:
    build_dir.mkdir(parents=True, exist_ok=True)
    c0_tab, c1_tab = compute_exp16_r3_tables()
    p_src, pf_src, meta = generate_exp16_r3_verilogs(c0_tab, c1_tab)

    v_p = build_dir / "exp16_r3_pruned_struct.v"
    v_pf = build_dir / "exp16_r3_pruned_flat.v"
    if not reuse_synth or not (build_dir / "exp16_r3_pruned_struct.aag").exists():
        v_p.write_text(p_src)
        v_pf.write_text(pf_src)
        ys = [exp16_r3_pruned_model(x, c0_tab, c1_tab) for x in range(1 << 16)]
        assert _verify_iverilog_65536(v_p, "exp16_r3_pruned_struct", ys, build_dir)
        assert _verify_iverilog_65536(v_pf, "exp16_r3_pruned_flat", ys, build_dir)
        sr_p = ac.synthesize_to_flat_aig(v_p, "exp16_r3_pruned_struct", build_dir, "exp16_r3_pruned_struct", flatten_synth=False)
        sr_pf = ac.synthesize_to_flat_aig(v_pf, "exp16_r3_pruned_flat", build_dir, "exp16_r3_pruned_flat", flatten_synth=True)
        ppa_p = sp.evaluate_netlist_ppa(sr_p.mapped_v, "exp16_r3_pruned_struct", build_dir, name="exp16_r3_pruned_struct").to_dict()
        ppa_pf = sp.evaluate_netlist_ppa(sr_pf.mapped_v, "exp16_r3_pruned_flat", build_dir, name="exp16_r3_pruned_flat").to_dict()
        aag_path = sr_p.aag_path
        aig_json = sr_p.aig_json_path
        synth_p = {"cells": sr_p.num_cells, "area_um2": sr_p.chip_area_um2, "aig_ands": sr_p.aig_header[4]}
        synth_pf = {"cells": sr_pf.num_cells, "area_um2": sr_pf.chip_area_um2, "aig_ands": sr_pf.aig_header[4]}
    else:
        aag_path = build_dir / "exp16_r3_pruned_struct.aag"
        aig_json = build_dir / "exp16_r3_pruned_struct.aig.json"
        c_p, a_p = ac.parse_yosys_stat((build_dir / "exp16_r3_pruned_struct.stat").read_text())
        c_pf, a_pf = ac.parse_yosys_stat((build_dir / "exp16_r3_pruned_flat.stat").read_text())
        hdr_p = [int(z) for z in aag_path.read_text().splitlines()[0].split()[1:]]
        hdr_pf = [int(z) for z in (build_dir / "exp16_r3_pruned_flat.aag").read_text().splitlines()[0].split()[1:]]
        synth_p = {"cells": c_p, "area_um2": a_p, "aig_ands": hdr_p[4]}
        synth_pf = {"cells": c_pf, "area_um2": a_pf, "aig_ands": hdr_pf[4]}
        ppa_p = sp.parse_openroad_report((build_dir / "exp16_r3_pruned_struct.openroad.log").read_text())
        ppa_pf = sp.parse_openroad_report((build_dir / "exp16_r3_pruned_flat.openroad.log").read_text())

    ext = ac.FlatAigConeExtractor(aag_path, aig_json, "exp16_r3_pruned_struct")
    cones, refs = _extract_cones_exp16_r3(ext, c0_tab, c1_tab, meta)
    max_k = max(len(c["in_lits"]) for c in cones)
    print(f"[exp16_r3] Extracted & Python-verified {len(cones)} cones (max k={max_k})", flush=True)

    spec_txt, proof_txt = generate_exp16_r3_lean(aag_path.name, ext, c0_tab, c1_tab, meta, cones, refs, stub_cones=stub_only)
    lean_bin, _ = ac.find_lean()
    env = ac.lean_env(build_dir)
    aig_olean = build_dir / "AigCore.olean"
    src_olean = Path("/dev/shm/vmh_exp24/AigCore.olean")
    if not aig_olean.exists():
        if src_olean.exists():
            aig_olean.write_bytes(src_olean.read_bytes())
        else:
            subprocess.run([lean_bin, "-o", str(aig_olean), str(ac.ROOT / "experiments/verified_math_hw/lean/AigCore.lean")], env=env, check=True)

    spec_p = build_dir / "Exp16R3Spec.lean"
    spec_o = build_dir / "Exp16R3Spec.olean"
    spec_t = build_dir / "Exp16R3Spec.time"
    if reuse_spec and spec_o.exists() and spec_p.exists() and spec_p.read_text() == spec_txt:
        dt_spec = float(spec_t.read_text().strip()) if spec_t.exists() else 246.04
        print(f"[exp16_r3] Reusing sealed Exp16R3Spec.olean (recorded {dt_spec}s)!", flush=True)
    else:
        spec_p.write_text(spec_txt)
        t0 = time.time()
        ps = subprocess.run([lean_bin, "-R", str(build_dir), "-o", str(spec_o), str(spec_p)], cwd=str(build_dir), env=env, capture_output=True, text=True)
        dt_spec = round(time.time() - t0, 2)
        if ps.returncode != 0:
            print(ps.stdout[-2500:])
            print(ps.stderr[-2500:])
            raise RuntimeError(f"Lean failed on Exp16R3Spec.lean (rc={ps.returncode})")
        spec_t.write_text(f"{dt_spec}\n")
        print(f"[exp16_r3] Exp16R3Spec.lean PASSED in {dt_spec}s!", flush=True)

    proof_p = build_dir / "Exp16R3Proof.lean"
    proof_o = build_dir / "Exp16R3Proof.olean"
    proof_p.write_text(proof_txt)
    t1 = time.time()
    pp = subprocess.run([lean_bin, "-R", str(build_dir), "-o", str(proof_o), str(proof_p)], cwd=str(build_dir), env=env, capture_output=True, text=True)
    dt_proof = round(time.time() - t1, 2)
    if pp.returncode != 0:
        print(pp.stdout[-2500:])
        print(pp.stderr[-2500:])
        raise RuntimeError(f"Lean failed on Exp16R3Proof.lean (rc={pp.returncode})")
    dt_lean = round(dt_spec + dt_proof, 2)
    print(f"[exp16_r3] Exp16R3Proof.lean PASSED in {dt_proof}s (total {dt_lean}s)!\n{pp.stdout.strip()}", flush=True)
    if stub_only:
        return {"stub_ok": True, "spec_time_s": dt_spec, "proof_time_s": dt_proof, "num_cones": len(cones), "max_k": max_k}

    # 3 planted gate-level faults
    aag_lines = aag_path.read_text().splitlines()
    hdr = aag_lines[0].split()
    ni, no, na = int(hdr[2]), int(hdr[4]), int(hdr[5])

    bad1 = list(aag_lines)
    g_idx = 1 + ni + no + (na // 2)
    a_g, b_g, c_g = [int(z) for z in bad1[g_idx].split()]
    bad1[g_idx] = f"{a_g} {b_g ^ 1} {c_g}"
    (build_dir / "exp16_r3_bad_gate.aag").write_text("\n".join(bad1) + "\n")

    bad2 = list(aag_lines)
    i0_l = next(i for i, l in enumerate(bad2) if l.startswith("i0 "))
    i1_l = next(i for i, l in enumerate(bad2) if l.startswith("i1 "))
    bad2[i0_l], bad2[i1_l] = "i0 " + bad2[i1_l].split(" ", 1)[1], "i1 " + bad2[i0_l].split(" ", 1)[1]
    (build_dir / "exp16_r3_bad_port.aag").write_text("\n".join(bad2) + "\n")

    bad3 = list(aag_lines)
    o_idx = 1 + ni + 8
    bad3[o_idx] = str(int(bad3[o_idx]) ^ 1)
    (build_dir / "exp16_r3_bad_out.aag").write_text("\n".join(bad3) + "\n")

    neg_lean = build_dir / "NegExp16R3.lean"
    neg_lean.write_text(
        "import Exp16R3Spec\n"
        "open VerifiedMathHW VerifiedMathHW.Exp16R3\n\n"
        'def badGate : String := include_str "exp16_r3_bad_gate.aag"\n'
        'def badPort : String := include_str "exp16_r3_bad_port.aag"\n'
        'def badOut  : String := include_str "exp16_r3_bad_out.aag"\n\n'
        "set_option maxHeartbeats 0 in\n"
        "theorem reject_bad_gate : checkCircuitCones VerifiedMathHW.Exp16R3.dep badGate 16 17 wantSymsExp16R3 wantOutsExp16R3 exp16R3Cones = false := by decide +kernel\n"
        "set_option maxHeartbeats 0 in\n"
        "theorem reject_bad_port : checkCircuitCones VerifiedMathHW.Exp16R3.dep badPort 16 17 wantSymsExp16R3 wantOutsExp16R3 exp16R3Cones = false := by decide +kernel\n"
        "set_option maxHeartbeats 0 in\n"
        "theorem reject_bad_out  : checkCircuitCones VerifiedMathHW.Exp16R3.dep badOut  16 17 wantSymsExp16R3 wantOutsExp16R3 exp16R3Cones = false := by decide +kernel\n"
        "#print axioms reject_bad_gate\n"
        "#print axioms reject_bad_port\n"
        "#print axioms reject_bad_out\n"
    )
    t0_n = time.time()
    pn = subprocess.run([lean_bin, "-R", str(build_dir), "-o", str(build_dir / "NegExp16R3.olean"), str(neg_lean)], cwd=str(build_dir), env=env, capture_output=True, text=True)
    dt_neg = round(time.time() - t0_n, 2)
    if pn.returncode != 0:
        raise RuntimeError(f"NegExp16R3 failed:\n{pn.stdout}\n{pn.stderr}")
    print(f"[exp16_r3] 3/3 planted faults rejected in {dt_neg}s!\n{pn.stdout.strip()}", flush=True)

    res = {
        "circuit": "exp16_r3_pruned_struct",
        "num_cones": len(cones),
        "max_k": max_k,
        "spec_time_s": dt_spec,
        "proof_time_s": dt_proof,
        "lean_time_s": dt_lean,
        "neg_time_s": dt_neg,
        "axioms_stdout": pp.stdout.strip(),
        "neg_stdout": pn.stdout.strip(),
        "pruned_struct": {"synth": synth_p, "ppa": ppa_p},
        "pruned_flat": {"synth": synth_pf, "ppa": ppa_pf},
    }
    (build_dir / "result.json").write_text(json.dumps(res, indent=2) + "\n")
    return res


if __name__ == "__main__":
    stub = "--stub" in sys.argv
    reuse = "--reuse-synth" in sys.argv
    reuse_spec = "--reuse-spec" in sys.argv
    res = run_exp16_r3(stub_only=stub, reuse_synth=reuse, reuse_spec=reuse_spec)
    print(json.dumps(res, indent=2))
