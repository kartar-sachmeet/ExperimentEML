"""KT-1 Benchmark 1: 24-bit `exp(-x)` (`U4.20 -> U1.24`, 2^24 = 16,777,216 inputs) with
CSA Wallace Tree + Carry-Select Prefix-Lookahead Final Adders (all cones k <= 10).

Upgrades Phase 1's `exp24_struct` (which beat unpruned flat area by -8.2% post-P&R but lost
+18.5% on post-P&R critical-path delay due to ripple-carry adders) to an O(log N) Carry-Save
Adder tree + O(log W) Carry-Select CLA final adder, beating `exp24_unpruned_flat` on BOTH
post-OpenROAD area AND post-OpenROAD delay while proving the exact same zero-axiom theorem:

    ∀ x < 2^24, |(circuit aagExp24Csa x : ℝ) / 2^24 - Real.exp (-(x : ℝ) / 2^20)| ≤ 1 / 2^23

using ONLY `[propext, Classical.choice, Quot.sound]` + 3/3 planted gate-level faults rejected.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from . import aig_cert as ac
from . import csa_arith as ca
from . import csa_lean as cl
from . import prove_exp24 as pe
from . import sta_pnr as sp


def generate_exp24_csa_verilog(t0_tab: list[int], d1_tab: list[int]) -> tuple[str, dict[str, Any]]:
    """Emit structural CSA+CLA Verilog for `exp24_csa` and return `(verilog_src, meta)`."""
    lines: list[str] = [
        "// 24-bit exp(-x) (U4.20 -> U1.24) with CSA Wallace Tree + Carry-Select CLA (k <= 10)",
        "",
    ]
    lines.extend(pe._emit_rom_module("exp24_t0_rom", 29, t0_tab))
    lines.extend(pe._emit_rom_module("exp24_d1_rom", 21, d1_tab))
    lines.extend([
        "(* keep_hierarchy *) module mul_5x5 (input wire [4:0] a, input wire [4:0] b, output wire [9:0] p); assign p = a * b; endmodule",
        "(* keep_hierarchy *) module mul_5x5_hi5 (input wire [4:0] a, input wire [4:0] b, output wire [4:0] p); wire [9:0] f = a * b; assign p = f[9:5]; endmodule",
        "(* keep_hierarchy *) module mul_4x5 (input wire [3:0] a, input wire [4:0] b, output wire [8:0] p); assign p = a * b; endmodule",
        "(* keep_hierarchy *) module mul_5x4 (input wire [4:0] a, input wire [3:0] b, output wire [8:0] p); assign p = a * b; endmodule",
        "(* keep_hierarchy *) module mul_5x4_hi6 (input wire [4:0] a, input wire [3:0] b, output wire [2:0] p); wire [8:0] f = a * b; assign p = f[8:6]; endmodule",
        "(* keep_hierarchy *) module mul_5x4_hi2 (input wire [4:0] a, input wire [3:0] b, output wire [6:0] p); wire [8:0] f = a * b; assign p = f[8:2]; endmodule",
        "(* keep_hierarchy *) module mul_5x4_hi1 (input wire [4:0] a, input wire [3:0] b, output wire [7:0] p); wire [8:0] f = a * b; assign p = f[8:1]; endmodule",
        "(* keep_hierarchy *) module mask_4 (input wire [3:0] x, input wire en, output wire [3:0] y); assign y = en ? x : 4'd0; endmodule",
        "",
    ])
    lines.append(ca.emit_csa_primitives_verilog())

    top: list[str] = [
        "module exp24_csa (input wire [23:0] x, output wire [24:0] y);",
        "  wire [7:0] a = x[23:16];",
        "  wire [7:0] b = x[15:8];",
        "  wire [7:0] c = x[7:0];",
        "  wire [28:0] t0;",
        "  wire [20:0] d1;",
        "  exp24_t0_rom u_t0 (.a(a), .y(t0));",
        "  exp24_d1_rom u_d1 (.a(b), .y(d1));",
        "  wire [23:0] u = t0[28:5];",
        "  wire [4:0] u0 = u[4:0];",
        "  wire [4:0] u1 = u[9:5];",
        "  wire [4:0] u2 = u[14:10];",
        "  wire [4:0] u3 = u[19:15];",
        "  wire [3:0] u4 = u[23:20];",
        "  wire [4:0] v0 = d1[4:0];",
        "  wire [4:0] v1 = d1[9:5];",
        "  wire [4:0] v2 = d1[14:10];",
        "  wire [4:0] v3 = d1[19:15];",
        "  wire v4 = d1[20];",
        "  wire [23:0] uv4;",
    ]
    for k in range(6):
        top.append(f"  wire [3:0] uv4_s{k};")
        top.append(f"  mask_4 u_uv4_{k} (.x(u[{4*k+3}:{4*k}]), .en(v4), .y(uv4_s{k}));")
    top.append("  assign uv4 = {uv4_s5, uv4_s4, uv4_s3, uv4_s2, uv4_s1, uv4_s0};")
    top.append("")

    mult_specs = [
        ("pp03", "mul_5x5_hi5", "u0", "v3", 5, 5, 5, 5),
        ("pp12", "mul_5x5_hi5", "u1", "v2", 5, 5, 5, 5),
        ("pp21", "mul_5x5_hi5", "u2", "v1", 5, 5, 5, 5),
        ("pp30", "mul_5x5_hi5", "u3", "v0", 5, 5, 5, 5),
        ("pp13", "mul_5x5",     "u1", "v3", 10, 5, 5, 0),
        ("pp22", "mul_5x5",     "u2", "v2", 10, 5, 5, 0),
        ("pp31", "mul_5x5",     "u3", "v1", 10, 5, 5, 0),
        ("pp40", "mul_4x5",     "u4", "v0", 9, 4, 5, 0),
        ("pp23", "mul_5x5",     "u2", "v3", 10, 5, 5, 0),
        ("pp32", "mul_5x5",     "u3", "v2", 10, 5, 5, 0),
        ("pp41", "mul_4x5",     "u4", "v1", 9, 4, 5, 0),
        ("pp33", "mul_5x5",     "u3", "v3", 10, 5, 5, 0),
        ("pp42", "mul_4x5",     "u4", "v2", 9, 4, 5, 0),
        ("pp43", "mul_4x5",     "u4", "v3", 9, 4, 5, 0),
    ]
    for mn, mod, ae, be, ow, *_ in mult_specs:
        top.append(f"  wire [{ow-1}:0] {mn};")
        top.append(f"  {mod} u_{mn} (.a({ae}), .b({be}), .p({mn}));")

    top.extend([
        "  wire [23:0] W0 = {pp43, pp23, pp03};",
        "  wire [23:0] W1 = {4'd0, pp33, pp13};",
        "  wire [23:0] W2 = {5'd0, pp42, pp22};",
        "  wire [23:0] W3 = {9'd0, pp32, pp12};",
        "  wire [23:0] W4 = {10'd0, pp41, pp21};",
        "  wire [23:0] W5 = {14'd0, pp31};",
        "  wire [23:0] W6 = {15'd0, pp40};",
        "  wire [23:0] W7 = {19'd0, pp30};",
        "  wire [23:0] W8 = uv4;",
    ])

    meta_csas: list[dict[str, Any]] = []
    meta_adders: dict[str, Any] = {}

    w0 = ca.CsaWord("W0", 24, 0, 24)
    w1 = ca.CsaWord("W1", 24, 0, 20)
    w2 = ca.CsaWord("W2", 24, 0, 19)
    w3 = ca.CsaWord("W3", 24, 0, 15)
    w4 = ca.CsaWord("W4", 24, 0, 14)
    w5 = ca.CsaWord("W5", 24, 0, 10)
    w6 = ca.CsaWord("W6", 24, 0, 9)
    w7 = ca.CsaWord("W7", 24, 0, 5)
    w8 = ca.CsaWord("W8", 24, 0, 24)

    s1a, c1a = ca.emit_csa_step(top, meta_csas, "p_l1a", w0, w1, w2, 24)
    s1b, c1b = ca.emit_csa_step(top, meta_csas, "p_l1b", w3, w4, w5, 24)
    s1c, c1c = ca.emit_csa_step(top, meta_csas, "p_l1c", w6, w7, w8, 24)
    s2a, c2a = ca.emit_csa_step(top, meta_csas, "p_l2a", s1a, c1a, s1b, 24)
    s2b, c2b = ca.emit_csa_step(top, meta_csas, "p_l2b", c1b, s1c, c1c, 24)
    s3a, c3a = ca.emit_csa_step(top, meta_csas, "p_l3a", s2a, c2a, s2b, 24)
    ps, pc2 = ca.emit_csa_step(top, meta_csas, "p_l4", s3a, c3a, c2b, 24)

    top.append(f"  wire [28:0] ps29 = {{5'd0, {ps.name}}};")
    top.append(f"  wire [28:0] pc29 = {{5'd0, {pc2.name}}};")
    t0_w = ca.CsaWord("t0", 29, 0, 29)
    ps_w = ca.CsaWord("ps29", 29, 0, 24)
    pc_w = ca.CsaWord("pc29", 29, 0, 24)
    p1_s, p1_c2 = ca.emit_csa_step(top, meta_csas, "p1_sub", t0_w, ps_w, pc_w, 29, inv_bc=True)
    p1_sum = ca.emit_carry_select_adder(
        top, meta_adders, "p1_add", p1_s.name, p1_c2.name, 29, cin=1, drop_lo_bits=0, drop_top_carry=True
    )

    top.extend([
        f"  wire [14:0] q = {p1_sum}[28:14];",
        "  wire [4:0] q0 = q[4:0];",
        "  wire [4:0] q1 = q[9:5];",
        "  wire [4:0] q2 = q[14:10];",
        "  wire [3:0] c0 = c[3:0];",
        "  wire [3:0] c1 = c[7:4];",
    ])
    tail_specs = [
        ("tl00", "mul_5x4_hi6", "q0", "c0", 3, 5, 4, 6),
        ("tl01", "mul_5x4_hi2", "q0", "c1", 7, 5, 4, 2),
        ("tl10", "mul_5x4_hi1", "q1", "c0", 8, 5, 4, 1),
        ("tl11", "mul_5x4",     "q1", "c1", 9, 5, 4, 0),
        ("tl20", "mul_5x4",     "q2", "c0", 9, 5, 4, 0),
        ("tl21", "mul_5x4",     "q2", "c1", 9, 5, 4, 0),
    ]
    for mn, mod, ae, be, ow, *_ in tail_specs:
        top.append(f"  wire [{ow-1}:0] {mn};")
        top.append(f"  {mod} u_{mn} (.a({ae}), .b({be}), .p({mn}));")

    top.extend([
        "  wire [16:0] T0 = {tl21, tl10};",
        "  wire [16:0] T1 = {5'd0, tl11, tl00};",
        "  wire [16:0] T2 = {4'd0, tl20, 4'd0};",
        "  wire [16:0] T3 = {10'd0, tl01};",
    ])
    tw0 = ca.CsaWord("T0", 17, 0, 17)
    tw1 = ca.CsaWord("T1", 17, 0, 12)
    tw2 = ca.CsaWord("T2", 17, 4, 13)
    tw3 = ca.CsaWord("T3", 17, 0, 7)
    ts1, tc1 = ca.emit_csa_step(top, meta_csas, "t_l1", tw0, tw1, tw2, 17)
    ts2, tc2 = ca.emit_csa_step(top, meta_csas, "t_l2", ts1, tc1, tw3, 17)

    top.append(f"  wire [28:0] ts29 = {{12'd0, {ts2.name}}};")
    top.append(f"  wire [28:0] tc29 = {{12'd0, {tc2.name}}};")
    p1_w = ca.CsaWord(p1_sum, 29, 0, 29)
    ts_w = ca.CsaWord("ts29", 29, 0, 17)
    tc_w = ca.CsaWord("tc29", 29, 0, 17)
    y_s, y_c2 = ca.emit_csa_step(top, meta_csas, "y_sub", p1_w, ts_w, tc_w, 29, inv_bc=True)
    y_sum = ca.emit_carry_select_adder(
        top, meta_adders, "y_add", y_s.name, y_c2.name, 29, cin=1, drop_lo_bits=4, drop_top_carry=True
    )
    top.append(f"  assign y = {y_sum};")
    top.append("endmodule\n")

    meta = {
        "mults": mult_specs,
        "tail_mults": tail_specs,
        "csas": meta_csas,
        "adders": meta_adders,
        "p1_sum": p1_sum,
        "y_sum": y_sum,
    }
    return "\n".join(lines + top), meta


def _lit_list(lits: list[int]) -> str:
    return "[" + ", ".join(str(x) for x in lits) + "]"


def _bit_expr(lit: int) -> str:
    return f"(bif litB s {lit} then 1 else 0)"


def _extract_and_build_cones(
    ext: ac.FlatAigConeExtractor,
    t0_tab: list[int],
    d1_tab: list[int],
    meta: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cones: list[dict[str, Any]] = []

    def add_cone(name: str, in_lits: list[int], out_lits: list[int], spec_py, spec_lean: str) -> int:
        gvars = ext.extract_cone(in_lits, out_lits)
        ext.verify_cone_python(in_lits, out_lits, gvars, spec_py)
        idx = len(cones)
        cones.append({
            "idx": idx,
            "name": name,
            "in_lits": list(in_lits),
            "out_lits": list(out_lits),
            "gate_vars": gvars,
            "spec_lean": spec_lean,
        })
        return idx

    x_lits = ext.net_lits("x")
    a_lits = x_lits[16:24]
    b_lits = x_lits[8:16]
    t0_lits = ext.net_lits("t0")
    d1_lits = ext.net_lits("d1")

    refs: dict[str, Any] = {}
    refs["t0_cone"] = add_cone("rom_t0", a_lits, t0_lits, lambda v: t0_tab[v], "t0Tab")
    refs["d1_cone"] = add_cone("rom_d1", b_lits, d1_lits, lambda v: d1_tab[v], "d1Tab")

    u_lits = t0_lits[5:29]
    v4_lit = d1_lits[20]
    refs["uv4_cones"] = []
    for k in range(6):
        in_l = u_lits[4 * k : 4 * k + 4] + [v4_lit]
        out_l = ext.net_lits(f"uv4_s{k}")
        ci = add_cone(
            f"uv4_{k}", in_l, out_l,
            lambda inp: (inp & 15) if ((inp >> 4) & 1) else 0,
            "(fun v => if v / 16 = 0 then 0 else v % 16)",
        )
        refs["uv4_cones"].append((ci, in_l, out_l))

    refs["mult_cones"] = {}
    for mn, mod, ae, be, ow, wa, wb, rsh in meta["mults"] + meta["tail_mults"]:
        in_l = ext.net_lits(ae) + ext.net_lits(be)
        out_l = ext.net_lits(mn)
        ma = (1 << wa) - 1
        div = 1 << rsh
        ci = add_cone(
            f"m_{mn}", in_l, out_l,
            lambda inp, ma=ma, wa=wa, div=div: ((inp & ma) * (inp >> wa)) // div,
            f"(fun v => ((v % {1<<wa}) * (v / {1<<wa})) / {div})" if rsh > 0 else f"(fun v => (v % {1<<wa}) * (v / {1<<wa}))",
        )
        refs["mult_cones"][mn] = (ci, in_l, out_l, wa, wb, rsh)

    for step in meta["csas"]:
        cl.register_csa_step_cones(ext, add_cone, step)

    for aname, ameta in meta["adders"].items():
        w = ameta["width"]
        a_l = cl.net_lits_pad(ext, f"{aname}_a", w, fill_lit=0)
        b_l = cl.net_lits_pad(ext, f"{aname}_b", w, fill_lit=1)
        cin = ameta["cin"]
        drop_lo = ameta["drop_lo_bits"]
        b0_off, b0_sw = ameta["blocks"][0]
        bc1_l = ext.net_lits(f"{aname}_bc1")
        v2p0: dict[int, int] = {}
        inu0: list[int] = []
        am0 = cl.emit_generic_cone_in_map(a_l[0:b0_sw], v2p0, inu0)
        bm0 = cl.emit_generic_cone_in_map(b_l[0:b0_sw], v2p0, inu0)
        if drop_lo == 0:
            s0_l = ext.net_lits(f"{aname}_b0_s")
            out_l = s0_l + bc1_l
            ci = add_cone(
                f"{aname}_b0", inu0, out_l,
                lambda inp, am=am0, bm=bm0, cin=cin: cl.eval_omap_py(am, inp) + cl.eval_omap_py(bm, inp) + cin,
                f"(fun v => ({cl.omap_to_lean(am0)}) + ({cl.omap_to_lean(bm0)}) + {cin})",
            )
            ameta["b0_cone"] = (ci, inu0, s0_l, bc1_l, am0, bm0)
        else:
            out_l = bc1_l
            ci = add_cone(
                f"{aname}_b0", inu0, out_l,
                lambda inp, am=am0, bm=bm0, cin=cin, sw=b0_sw: (cl.eval_omap_py(am, inp) + cl.eval_omap_py(bm, inp) + cin) >> sw,
                f"(fun v => (({cl.omap_to_lean(am0)}) + ({cl.omap_to_lean(bm0)}) + {cin}) / {1<<b0_sw})",
            )
            ameta["b0_cone"] = (ci, inu0, None, bc1_l, am0, bm0)

        for db in ameta["dual_blocks"]:
            boff, bsw, bn = db["off"], db["sw"], db["bn"]
            v2p: dict[int, int] = {}
            inu: list[int] = []
            am = cl.emit_generic_cone_in_map(a_l[boff : boff + bsw], v2p, inu)
            bm = cl.emit_generic_cone_in_map(b_l[boff : boff + bsw], v2p, inu)
            s0_l = ext.net_lits(f"{bn}_s0")
            c0_l = ext.net_lits(f"{bn}_c0")
            s1_l = ext.net_lits(f"{bn}_s1")
            c1_l = ext.net_lits(f"{bn}_c1")
            out_l = s0_l + c0_l + s1_l + c1_l
            sh = 1 << (bsw + 1)
            ci = add_cone(
                f"{bn}_dual", inu, out_l,
                lambda inp, am=am, bm=bm, sh=sh: (cl.eval_omap_py(am, inp) + cl.eval_omap_py(bm, inp)) + sh * (cl.eval_omap_py(am, inp) + cl.eval_omap_py(bm, inp) + 1),
                f"(fun v => let a := {cl.omap_to_lean(am)}; let b := {cl.omap_to_lean(bm)}; (a + b) + {sh} * (a + b + 1))",
            )
            db["dual_cone"] = (ci, inu, s0_l, c0_l, s1_l, c1_l, am, bm)

            bc_in_l = ext.net_lits(f"{aname}_bc{db['bi']}")
            v2p2: dict[int, int] = {}
            inu2: list[int] = []
            s0m = cl.emit_generic_cone_in_map(s0_l, v2p2, inu2)
            s1m = cl.emit_generic_cone_in_map(s1_l, v2p2, inu2)
            selm = cl.emit_generic_cone_in_map(bc_in_l, v2p2, inu2)
            s_out_l = ext.net_lits(f"{bn}_s")
            ci_sel = add_cone(
                f"{bn}_sel", inu2, s_out_l,
                lambda inp, s0m=s0m, s1m=s1m, selm=selm: cl.eval_omap_py(s1m, inp) if cl.eval_omap_py(selm, inp) else cl.eval_omap_py(s0m, inp),
                f"(fun v => if ({cl.omap_to_lean(selm)}) = 0 then ({cl.omap_to_lean(s0m)}) else ({cl.omap_to_lean(s1m)}))",
            )
            db["sel_cone"] = (ci_sel, inu2, s_out_l, s0m, s1m, selm, bc_in_l)

        for cg in ameta["cla_groups"]:
            gn = cg["name"]
            cin_l = ext.net_lits(cg["cin"])
            c0_ls = [ext.net_lits(f"{aname}_b{bi}_c0")[0] for bi in cg["blocks"]]
            c1_ls = [ext.net_lits(f"{aname}_b{bi}_c1")[0] for bi in cg["blocks"]]
            out_ls = [ext.net_lits(oc)[0] for oc in cg["out_carries"]]
            v2p3: dict[int, int] = {}
            inu3: list[int] = []
            c0ms = [cl.emit_generic_cone_in_map([l], v2p3, inu3) for l in c0_ls]
            c1ms = [cl.emit_generic_cone_in_map([l], v2p3, inu3) for l in c1_ls]
            cinm = cl.emit_generic_cone_in_map(cin_l, v2p3, inu3)
            g = len(cg["blocks"])

            def cla_py(inp: int, c0ms=c0ms, c1ms=c1ms, cinm=cinm, g=g) -> int:
                cur = cl.eval_omap_py(cinm, inp)
                res = 0
                for j in range(g):
                    cur = cl.eval_omap_py(c1ms[j], inp) if cur else cl.eval_omap_py(c0ms[j], inp)
                    res |= cur << j
                return res

            lets = [f"let c_in := {cl.omap_to_lean(cinm)}"]
            prev = "c_in"
            terms = []
            for j in range(g):
                lets.append(f"let b{j} := if {prev} = 0 then ({cl.omap_to_lean(c0ms[j])}) else ({cl.omap_to_lean(c1ms[j])})")
                prev = f"b{j}"
                terms.append(f"b{j}" if j == 0 else f"{1<<j} * b{j}")
            lean_s = "(fun v => " + "; ".join(lets) + "; " + " + ".join(terms) + ")"
            ci_cla = add_cone(gn, inu3, out_ls, cla_py, lean_s)
            cg["cla_cone"] = (ci_cla, inu3, out_ls, c0_ls, c1_ls, cin_l, c0ms, c1ms, cinm)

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
            ci4 = add_cone(
                ln, inu4, out4,
                lambda inp, am4=am4, bm4=bm4, cm4=cm4: (cl.eval_omap_py(am4, inp) + cl.eval_omap_py(bm4, inp) + cl.eval_omap_py(cm4, inp)) & 1,
                f"(fun v => (({cl.omap_to_lean(am4)}) + ({cl.omap_to_lean(bm4)}) + ({cl.omap_to_lean(cm4)})) % 2)",
            )
            l1["cone"] = (ci4, inu4, out4, am4, bm4, cm4, [a_l[loff]], [b_l[loff]], cin_l)

    return cones, refs


def _emit_chunk_split_proof(hname: str, full_lits: list[int], chunks: list[tuple[int, list[int], bool]]) -> list[str]:
    """Prove `word (full_lits.map (litB s)) = sum (2^off * chunk_val)` in O(chunks) using ONLY
    `word_map_append` — NEVER expanding `word` to single bits inside `omega`!
    `chunks`: list of `(off, chunk_lits, is_single_bit)`.
    """
    terms = []
    for off, clits, is_1b in chunks:
        t = _bit_expr(clits[0]) if is_1b else f"word ({_lit_list(clits)}.map (litB s))"
        terms.append(t if off == 0 else f"{1<<off} * {t}")
    lines = [f"  have {hname} : word ({_lit_list(full_lits)}.map (litB s)) = {' + '.join(terms)} := by"]
    lines.append("    clear * -")
    # Build progressive `word_map_append` peel from the front!
    rem = list(full_lits)
    step_hyps = []
    for idx, (off, clits, is_1b) in enumerate(chunks[:-1]):
        tail = rem[len(clits):]
        sh = f"hsp_{idx}"
        if is_1b:
            lines.append(f"    have {sh} : word ({_lit_list(rem)}.map (litB s)) = {_bit_expr(clits[0])} + 2 * word ({_lit_list(tail)}.map (litB s)) := by rfl")
        else:
            lines.append(f"    have {sh} : word ({_lit_list(rem)}.map (litB s)) = word ({_lit_list(clits)}.map (litB s)) + {1<<len(clits)} * word ({_lit_list(tail)}.map (litB s)) := word_map_append s {_lit_list(clits)} {_lit_list(tail)}")
        step_hyps.append(sh)
        rem = tail
    # Last chunk if single bit
    last_off, last_clits, last_1b = chunks[-1]
    if last_1b:
        lines.append(f"    have hsp_last : word ({_lit_list(rem)}.map (litB s)) = {_bit_expr(last_clits[0])} := by simp [word]")
    lines.append("    omega")
    return lines


def _emit_csa_step_proof_lean(step: dict[str, Any], ext: ac.FlatAigConeExtractor) -> list[str]:
    sn = step["step_name"]
    w = step["width"]
    inv_bc = step["inv_bc"]
    a_lits = cl.net_lits_pad(ext, step["a"], w)
    b_lits = cl.net_lits_pad(ext, step["b"], w)
    c_lits = cl.net_lits_pad(ext, step["c"], w)
    s_lits = cl.net_lits_pad(ext, step["s"], w, fill_lit=0)
    craw_lits = cl.net_lits_pad(ext, step["c_raw"], w - 1, fill_lit=1 if inv_bc else 0)

    lines: list[str] = [f"  -- CSA step {sn} (width={w}, inv_bc={inv_bc})"]
    sl_hyps: list[str] = []

    for si, sl in enumerate(step["slices"]):
        kind = sl["kind"]
        off, sw = sl["off"], sl["sw"]
        s_sl = s_lits[off : off + sw]
        c_sl = craw_lits[off : off + sw]
        a_sl = a_lits[off : off + sw]
        b_sl = b_lits[off : off + sw]
        c_in_sl = c_lits[off : off + sw]
        hname = f"h_{sn}_sl{si}"

        if kind in ("zero", "pass1"):
            lines.append(
                f"  have {hname} : word ({_lit_list(s_sl)}.map (litB s)) + 2 * word ({_lit_list(c_sl)}.map (litB s)) = "
                f"word ({_lit_list(a_sl)}.map (litB s)) + word ({_lit_list(b_sl)}.map (litB s)) + word ({_lit_list(c_in_sl)}.map (litB s)) := by"
            )
            lines.append("    clear * - hs0; simp [word, litB, hs0]")
        elif kind == "invbc_const_all1":
            mask = (1 << sw) - 1
            lines.append(
                f"  have {hname} : word ({_lit_list(s_sl)}.map (litB s)) + 2 * word ({_lit_list(c_sl)}.map (litB s)) + word ({_lit_list(b_sl)}.map (litB s)) + word ({_lit_list(c_in_sl)}.map (litB s)) = "
                f"word ({_lit_list(a_sl)}.map (litB s)) + {2 * mask} := by"
            )
            lines.append("    clear * - hs0; simp [word, litB, hs0]; try omega")
        elif kind == "ha":
            ci = sl["cone_idx"]
            in_u = sl["in_lits"]
            omaps = sl["operand_maps"]
            l0, l1 = sl["which"]
            wmap = {"a": a_sl, "b": b_sl, "c": c_in_sl}
            w0_l, w1_l = wmap[l0], wmap[l1]
            zero_lbl = [k for k in ("a", "b", "c") if k not in (l0, l1)][0]
            wz_l = wmap[zero_lbl]
            lines.append(
                f"  have {hname} : word ({_lit_list(s_sl)}.map (litB s)) + 2 * word ({_lit_list(c_sl)}.map (litB s)) = "
                f"word ({_lit_list(a_sl)}.map (litB s)) + word ({_lit_list(b_sl)}.map (litB s)) + word ({_lit_list(c_in_sl)}.map (litB s)) := by"
            )
            lines.append(f"    clear * - hs0 hc{ci}")
            lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("h_w0m", w0_l, omaps[l0], in_u)])
            lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("h_w1m", w1_l, omaps[l1], in_u)])
            lines.append(f"    have hout : word ({_lit_list(s_sl + c_sl)}.map (litB s)) = word ({_lit_list(s_sl)}.map (litB s)) + {1<<sw} * word ({_lit_list(c_sl)}.map (litB s)) := word_map_append s {_lit_list(s_sl)} {_lit_list(c_sl)}")
            lines.append(f"    have h0 : word ({_lit_list(w0_l)}.map (litB s)) < {1<<sw} := word_map_lt s {_lit_list(w0_l)}")
            lines.append(f"    have h1 : word ({_lit_list(w1_l)}.map (litB s)) < {1<<sw} := word_map_lt s {_lit_list(w1_l)}")
            lines.append(f"    have hs_lt : word ({_lit_list(s_sl)}.map (litB s)) < {1<<sw} := word_map_lt s {_lit_list(s_sl)}")
            lines.append(f"    have hz : word ({_lit_list(wz_l)}.map (litB s)) = 0 := by simp [word, litB, hs0]")
            lines.append(f"    rw [hout] at hc{ci}")
            lines.append(
                f"    have hc_eq : word ({_lit_list(s_sl)}.map (litB s)) + {1<<sw} * word ({_lit_list(c_sl)}.map (litB s)) = "
                f"haSpec{sw} (word ({_lit_list(w0_l)}.map (litB s))) (word ({_lit_list(w1_l)}.map (litB s))) := by simp only [h_w0m, h_w1m]; exact hc{ci}"
            )
            lines.append(f"    have hres := haSpec{sw}_unpack hs_lt h0 h1 hc_eq")
            lines.append("    clear * - hres hz; omega")
        else:
            ci = sl["cone_idx"]
            in_u = sl["in_lits"]
            omaps = sl["operand_maps"]
            mask = (1 << sw) - 1
            if inv_bc:
                lines.append(
                    f"  have {hname} : word ({_lit_list(s_sl)}.map (litB s)) + 2 * word ({_lit_list(c_sl)}.map (litB s)) + word ({_lit_list(b_sl)}.map (litB s)) + word ({_lit_list(c_in_sl)}.map (litB s)) = "
                    f"word ({_lit_list(a_sl)}.map (litB s)) + {2 * mask} := by"
                )
            else:
                lines.append(
                    f"  have {hname} : word ({_lit_list(s_sl)}.map (litB s)) + 2 * word ({_lit_list(c_sl)}.map (litB s)) = "
                    f"word ({_lit_list(a_sl)}.map (litB s)) + word ({_lit_list(b_sl)}.map (litB s)) + word ({_lit_list(c_in_sl)}.map (litB s)) := by"
                )
            lines.append(f"    clear * - hs0 hc{ci}")
            for oname, olits in (("a", a_sl), ("b", b_sl), ("c", c_in_sl)):
                if oname in omaps:
                    lines.extend(["  " + l for l in cl.emit_word_from_omap_lean(f"h_{oname}m", olits, omaps[oname], in_u)])
                else:
                    lines.append(f"    have h_{oname}m : word ({_lit_list(olits)}.map (litB s)) = 0 := by simp [word, litB, hs0]")
            lines.append(f"    have hout : word ({_lit_list(s_sl + c_sl)}.map (litB s)) = word ({_lit_list(s_sl)}.map (litB s)) + {1<<sw} * word ({_lit_list(c_sl)}.map (litB s)) := word_map_append s {_lit_list(s_sl)} {_lit_list(c_sl)}")
            lines.append(f"    rw [hout] at hc{ci}")
            lines.append(f"    have hlt_a : word ({_lit_list(a_sl)}.map (litB s)) < {1<<sw} := word_map_lt s {_lit_list(a_sl)}")
            lines.append(f"    have hlt_b : word ({_lit_list(b_sl)}.map (litB s)) < {1<<sw} := word_map_lt s {_lit_list(b_sl)}")
            lines.append(f"    have hlt_c : word ({_lit_list(c_in_sl)}.map (litB s)) < {1<<sw} := word_map_lt s {_lit_list(c_in_sl)}")
            lines.append(f"    have hs_lt : word ({_lit_list(s_sl)}.map (litB s)) < {1<<sw} := word_map_lt s {_lit_list(s_sl)}")
            if inv_bc:
                lines.append(
                    f"    have hc_eq : word ({_lit_list(s_sl)}.map (litB s)) + {1<<sw} * word ({_lit_list(c_sl)}.map (litB s)) = "
                    f"csaSpec{sw} (word ({_lit_list(a_sl)}.map (litB s))) ({mask} - word ({_lit_list(b_sl)}.map (litB s))) ({mask} - word ({_lit_list(c_in_sl)}.map (litB s))) := by simp only [h_am, h_bm, h_cm]; exact hc{ci}"
                )
                lines.append(f"    exact csaSpec{sw}_invbc_unpack hs_lt hlt_a hlt_b hlt_c hc_eq")
            else:
                lines.append(
                    f"    have hc_eq : word ({_lit_list(s_sl)}.map (litB s)) + {1<<sw} * word ({_lit_list(c_sl)}.map (litB s)) = "
                    f"csaSpec{sw} (word ({_lit_list(a_sl)}.map (litB s))) (word ({_lit_list(b_sl)}.map (litB s))) (word ({_lit_list(c_in_sl)}.map (litB s))) := by simp only [h_am, h_bm, h_cm]; exact hc{ci}"
                )
                lines.append(f"    exact csaSpec{sw}_unpack hs_lt hlt_a hlt_b hlt_c hc_eq")
        sl_hyps.append(hname)

    msb = step["msb"]
    mkind = msb["kind"]
    moff = msb["off"]
    sm_l, am_l, bm_l, cm_l = s_lits[moff], a_lits[moff], b_lits[moff], c_lits[moff]
    if inv_bc:
        m_rhs = f"{_bit_expr(am_l)} + (1 - {_bit_expr(bm_l)}) + (1 - {_bit_expr(cm_l)})"
    else:
        m_rhs = f"{_bit_expr(am_l)} + {_bit_expr(bm_l)} + {_bit_expr(cm_l)}"
    m_hname = f"h_{sn}_msb"
    if inv_bc:
        lines.append(f"  have {m_hname} : {_bit_expr(sm_l)} + 2 * (({m_rhs}) / 2) + {_bit_expr(bm_l)} + {_bit_expr(cm_l)} = {_bit_expr(am_l)} + 2 := by")
    else:
        lines.append(f"  have {m_hname} : {_bit_expr(sm_l)} + 2 * (({m_rhs}) / 2) = {m_rhs} := by")
    if mkind == "zero":
        lines.append("    clear * - hs0; simp [litB, hs0]")
    elif mkind == "pass1":
        lines.append(f"    clear * - hs0; have h0 : litB s 0 = false := (by simp [litB, hs0]); have h1 : litB s 1 = true := (by simp [litB, hs0]); have := bit_le_one (litB s {sm_l}); simp only [h0, h1, cond_false, cond_true]; omega")
    else:
        ci = msb["cone_idx"]
        in_u = msb["in_lits"]
        omaps = msb["operand_maps"]
        lines.append(f"    clear * - hs0 hc{ci}")
        for oname, olit in (("a", am_l), ("b", bm_l), ("c", cm_l)):
            if oname in omaps:
                lines.extend(["  " + l for l in cl.emit_word_from_omap_lean(f"h_{oname}m", [olit], omaps[oname], in_u)])
                lines.append(f"    simp only [List.map_singleton, word_singleton] at h_{oname}m")
            else:
                lines.append(f"    have h_{oname}m : {_bit_expr(olit)} = 0 := by simp [litB, hs0]")
        lines.append(f"    simp only [List.map_singleton, word_singleton] at hc{ci}")
        which = msb["which"] if mkind == "xor2" else ("a", "b", "c")
        lmap_m = {"a": am_l, "b": bm_l, "c": cm_l}
        sum_w = " + ".join(_bit_expr(lmap_m[lbl]) for lbl in which)
        seen_ml: set[int] = set()
        rw_ml: list[str] = []
        for lbl in which:
            if lmap_m[lbl] not in seen_ml:
                seen_ml.add(lmap_m[lbl])
                rw_ml.append(f"h_{lbl}m")
        lines.append(
            f"    have hc_eq : {_bit_expr(sm_l)} = ({sum_w}) % 2 := by rw [{', '.join(rw_ml)}]; exact hc{ci}"
        )
        lines.append(f"    have ha1 := bit_le_one (litB s {am_l}); have hb1 := bit_le_one (litB s {bm_l}); have hc1 := bit_le_one (litB s {cm_l})")
        lines.append("    clear * - hc_eq h_am h_bm h_cm ha1 hb1 hc1; omega")
    sl_hyps.append(m_hname)

    def emit_split_word(wname: str, full_lits: list[int], include_msb: bool = True) -> list[str]:
        chunks = [(sl["off"], full_lits[sl["off"] : sl["off"] + sl["sw"]], False) for sl in step["slices"]]
        if include_msb:
            chunks.append((moff, [full_lits[moff]], True))
        return _emit_chunk_split_proof(wname, full_lits, chunks)

    lines.extend(emit_split_word(f"h_{sn}_Ssplit", s_lits, include_msb=True))
    lines.extend(emit_split_word(f"h_{sn}_Csplit", craw_lits, include_msb=False))
    lines.extend(emit_split_word(f"h_{sn}_Asplit", a_lits, include_msb=True))
    lines.extend(emit_split_word(f"h_{sn}_Bsplit", b_lits, include_msb=True))
    lines.extend(emit_split_word(f"h_{sn}_Cinsplit", c_lits, include_msb=True))

    all_deps = sl_hyps + [f"h_{sn}_Ssplit", f"h_{sn}_Csplit", f"h_{sn}_Asplit", f"h_{sn}_Bsplit", f"h_{sn}_Cinsplit"]
    ctop_expr = f"(({m_rhs}) / 2)"
    if inv_bc:
        lines.append(
            f"  have h_{sn}_raw : word ({_lit_list(s_lits)}.map (litB s)) + 2 * (word ({_lit_list(craw_lits)}.map (litB s)) + {1<<moff} * {ctop_expr}) + word ({_lit_list(b_lits)}.map (litB s)) + word ({_lit_list(c_lits)}.map (litB s)) = "
            f"word ({_lit_list(a_lits)}.map (litB s)) + 2 * ({(1<<w)-1}) := by"
        )
    else:
        lines.append(
            f"  have h_{sn}_raw : word ({_lit_list(s_lits)}.map (litB s)) + 2 * (word ({_lit_list(craw_lits)}.map (litB s)) + {1<<moff} * {ctop_expr}) = "
            f"word ({_lit_list(a_lits)}.map (litB s)) + word ({_lit_list(b_lits)}.map (litB s)) + word ({_lit_list(c_lits)}.map (litB s)) := by"
        )
    lines.append(f"    clear * - {' '.join(all_deps)}")
    lines.append("    omega")
    return lines


def _cone_hyp_sig(ci: int) -> str:
    return f"(hc{ci} : word (c{ci}_out.map (litB s)) = c{ci}_spec (word (c{ci}_in.map (litB s))))"


def _emit_csa_step_lemmas(step: dict[str, Any], ext: ac.FlatAigConeExtractor) -> tuple[list[str], str, set[int]]:
    """Emit parallelizable top-level `private lemma`s for a CSA step + 1-line call for the main theorem."""
    sn = step["step_name"]
    w = step["width"]
    inv_bc = step["inv_bc"]
    a_lits = cl.net_lits_pad(ext, step["a"], w)
    b_lits = cl.net_lits_pad(ext, step["b"], w)
    c_lits = cl.net_lits_pad(ext, step["c"], w)
    s_lits = cl.net_lits_pad(ext, step["s"], w, fill_lit=0)
    craw_lits = cl.net_lits_pad(ext, step["c_raw"], w - 1, fill_lit=1 if inv_bc else 0)

    # Reuse `_emit_csa_step_proof_lean` and split its `  have h_{sn}_...` blocks into top-level lemmas!
    raw_lines = _emit_csa_step_proof_lean(step, ext)
    blocks: list[tuple[str, list[str]]] = []
    cur_name: str | None = None
    cur_blk: list[str] = []
    for ln in raw_lines:
        if ln.startswith(f"  have h_{sn}_"):
            if cur_name is not None:
                blocks.append((cur_name, cur_blk))
            cur_name = ln.split()[1]
            cur_blk = [ln]
        elif cur_name is not None:
            cur_blk.append(ln)
    if cur_name is not None:
        blocks.append((cur_name, cur_blk))

    # Map slice/msb name -> cone index (if any)
    name_to_ci: dict[str, int] = {}
    all_cis: list[int] = []
    for si, sl in enumerate(step["slices"]):
        if "cone_idx" in sl:
            ci = sl["cone_idx"]
            name_to_ci[f"h_{sn}_sl{si}"] = ci
            all_cis.append(ci)
    if "cone_idx" in step["msb"]:
        ci = step["msb"]["cone_idx"]
        name_to_ci[f"h_{sn}_msb"] = ci
        all_cis.append(ci)

    top: list[str] = []
    raw_stmt = ""
    raw_calls: list[str] = []
    for bname, blines in blocks:
        hdr = blines[0]
        # Strip `  have {bname} : ` and trailing ` := by`
        stmt = hdr.split(" : ", 1)[1]
        assert stmt.endswith(" := by"), f"Unexpected block header: {hdr}"
        stmt = stmt[:-6]
        body = blines[1:]
        if bname == f"h_{sn}_raw":
            raw_stmt = stmt
            continue
        ci = name_to_ci.get(bname)
        lem_name = f"lem_{bname[2:]}"
        if ci is not None:
            top.append(f"private lemma {lem_name} (s : Nat → Bool) (hs0 : s 0 = false) {_cone_hyp_sig(ci)} :")
            top.append(f"    {stmt} := by")
            top.append(f"  dsimp only [c{ci}_in, c{ci}_out, c{ci}_spec] at hc{ci}")
            raw_calls.append(f"  have {bname} := {lem_name} s hs0 hc{ci}")
        else:
            top.append(f"private lemma {lem_name} (s : Nat → Bool) (hs0 : s 0 = false) :")
            top.append(f"    {stmt} := by")
            raw_calls.append(f"  have {bname} := {lem_name} s hs0")
        for bl in body:
            if bl.startswith("    clear * -"):
                bs = bl.strip()
                if ";" in bs:
                    top.append("  " + bs.split(";", 1)[1].strip())
                continue
            top.append(bl[2:] if bl.startswith("  ") else bl)
        top.append("")

    # Top-level combining lemma `lem_{sn}_raw`
    sig_cis = " ".join(_cone_hyp_sig(ci) for ci in all_cis)
    arg_cis = " ".join(f"hc{ci}" for ci in all_cis)
    top.append(f"private lemma lem_{sn}_raw (s : Nat → Bool) (hs0 : s 0 = false) {sig_cis} :")
    top.append(f"    {raw_stmt} := by")
    top.extend(raw_calls)
    top.append("  omega")
    top.append("")
    call_line = f"  have h_{sn}_raw := lem_{sn}_raw s hs0 {arg_cis}".rstrip()
    return top, call_line, set(all_cis)


def _emit_cla_adder_lemmas(
    aname: str, ameta: dict[str, Any], ext: ac.FlatAigConeExtractor, *, b_fill_lit: int = 1
) -> tuple[list[str], str, set[int]]:
    """Emit parallelizable top-level `private lemma`s for a Carry-Select CLA adder + 1-line call."""
    raw_lines = _emit_cla_adder_proof_lean(aname, ameta, ext, b_fill_lit=b_fill_lit)
    blocks: list[tuple[str, list[str]]] = []
    cur_name: str | None = None
    cur_blk: list[str] = []
    for ln in raw_lines:
        if ln.startswith("  have h_"):
            if cur_name is not None:
                blocks.append((cur_name, cur_blk))
            cur_name = ln.split()[1]
            cur_blk = [ln]
        elif cur_name is not None:
            cur_blk.append(ln)
    if cur_name is not None:
        blocks.append((cur_name, cur_blk))

    # Map block name -> required cone indices + optional cla_carry hyp
    b_cis: dict[str, list[int]] = {}
    b_cla_dep: dict[str, tuple[str, str]] = {}  # bname -> (cla_hname, cla_stmt_from_group)
    all_cis: list[int] = []

    ci0 = ameta["b0_cone"][0]
    b_cis[f"h_{aname}_b0_eq"] = [ci0]
    all_cis.append(ci0)

    cla_carry_owner: dict[int, tuple[str, str]] = {}  # bi -> (cg_hname, proj)
    for cg in ameta["cla_groups"]:
        ci_c = cg["cla_cone"][0]
        gname = f"h_{cg['name']}_all"
        b_cis[gname] = [ci_c]
        all_cis.append(ci_c)
        g = len(cg["blocks"])
        for j, bi in enumerate(cg["blocks"]):
            proj = ".1" if (j == 0 and g > 1) else ("" if g == 1 else (".2" * j + (".1" if j < g - 1 else "")))
            cla_carry_owner[bi] = (gname, proj)

    for db in ameta["dual_blocks"]:
        bi, bn = db["bi"], db["bn"]
        cis_here = [db["dual_cone"][0]]
        all_cis.append(db["dual_cone"][0])
        if not db.get("cout_only"):
            cis_here.append(db["sel_cone"][0])
            all_cis.append(db["sel_cone"][0])
        b_cis[f"h_{bn}_eq"] = cis_here
        if bi in cla_carry_owner and not db.get("sum_only"):
            b_cla_dep[f"h_{bn}_eq"] = (f"h_{aname}_cla_b{bi}", cla_carry_owner[bi][0])

    if ameta["last_1b"] is not None:
        l1 = ameta["last_1b"]
        ci4 = l1["cone"][0]
        b_cis[f"h_{l1['name']}_eq"] = [ci4]
        all_cis.append(ci4)

    # Extract each CLA carry conjunct statement so `lem_{bn}_eq` can take it as a clean hypothesis!
    cla_group_stmts: dict[str, str] = {}
    top: list[str] = []
    comb_calls: list[str] = []
    final_stmt = ""
    final_body: list[str] = []

    for bname, blines in blocks:
        hdr = blines[0]
        if " := by" not in hdr:
            # Projection line: `  have h_{aname}_cla_b{bi} := h_{gn}_all.1`
            comb_calls.append(hdr)
            continue
        stmt = hdr.split(" : ", 1)[1][:-6]
        body = blines[1:]
        if bname == f"h_{aname}_eq":
            final_stmt = stmt
            final_body = body
            continue
        if bname.endswith("_all"):
            cla_group_stmts[bname] = stmt
        cis = b_cis.get(bname, [])
        lem_name = f"lem_{bname[2:]}"
        sig_parts = ["(s : Nat → Bool)", "(hs0 : s 0 = false)"] + [_cone_hyp_sig(ci) for ci in cis]
        call_args = ["s", "hs0"] + [f"hc{ci}" for ci in cis]
        if bname in b_cla_dep:
            h_cla_name, cg_hname = b_cla_dep[bname]
            # Find the exact conjunct for this `bi` from `cg_hname`
            bi_num = int(h_cla_name.rsplit("_b", 1)[1])
            cg_obj = next(cg for cg in ameta["cla_groups"] if f"h_{cg['name']}_all" == cg_hname)
            j_idx = cg_obj["blocks"].index(bi_num)
            _, _, out_ls, c0_ls, c1_ls, cin_l, *_ = cg_obj["cla_cone"]
            cla_ty = f"{_bit_expr(out_ls[j_idx])} = if {_bit_expr(cin_l[0] if j_idx == 0 else out_ls[j_idx-1])} = 0 then {_bit_expr(c0_ls[j_idx])} else {_bit_expr(c1_ls[j_idx])}"
            sig_parts.append(f"({h_cla_name} : {cla_ty})")
            call_args.append(h_cla_name)
        top.append(f"private lemma {lem_name} {' '.join(sig_parts)} :")
        top.append(f"    {stmt} := by")
        for ci in cis:
            top.append(f"  dsimp only [c{ci}_in, c{ci}_out, c{ci}_spec] at hc{ci}")
        for bl in body:
            if bl.startswith("    clear * -"):
                bs = bl.strip()
                if ";" in bs:
                    top.append("  " + bs.split(";", 1)[1].strip())
                continue
            top.append(bl[2:] if bl.startswith("  ") else bl)
        top.append("")
        comb_calls.append(f"  have {bname} := {lem_name} {' '.join(call_args)}")

    sig_all = " ".join(_cone_hyp_sig(ci) for ci in all_cis)
    arg_all = " ".join(f"hc{ci}" for ci in all_cis)
    top.append(f"private lemma lem_{aname}_eq (s : Nat → Bool) (hs0 : s 0 = false) {sig_all} :")
    top.append(f"    {final_stmt} := by")
    top.extend(comb_calls)
    for bl in final_body:
        if bl.startswith("    clear * -"):
            bs = bl.strip()
            if ";" in bs:
                top.append("  " + bs.split(";", 1)[1].strip())
            continue
        top.append(bl[2:] if bl.startswith("  ") else bl)
    top.append("")
    call_line = f"  have h_{aname}_eq := lem_{aname}_eq s hs0 {arg_all}".rstrip()
    return top, call_line, set(all_cis)


def _emit_cla_adder_proof_lean(
    aname: str, ameta: dict[str, Any], ext: ac.FlatAigConeExtractor, *, b_fill_lit: int = 1
) -> list[str]:
    w = ameta["width"]
    cin = ameta["cin"]
    drop_lo = ameta["drop_lo_bits"]
    a_l = cl.net_lits_pad(ext, f"{aname}_a", w, fill_lit=0)
    b_l = cl.net_lits_pad(ext, f"{aname}_b", w, fill_lit=b_fill_lit)
    out_l = ext.net_lits(ameta["out"])

    lines: list[str] = [f"  -- Carry-Select CLA adder {aname} (width={w}, cin={cin}, drop_lo={drop_lo})"]
    b0_off, b0_sw = ameta["blocks"][0]
    ci0, inu0, s0_l, bc1_l, am0, bm0 = ameta["b0_cone"]
    lines.append(f"  have h_{aname}_b0_eq : " + (
        f"word ({_lit_list(s0_l)}.map (litB s)) + {1<<b0_sw} * {_bit_expr(bc1_l[0])} = word ({_lit_list(a_l[0:b0_sw])}.map (litB s)) + word ({_lit_list(b_l[0:b0_sw])}.map (litB s)) + {cin}"
        if drop_lo == 0 else
        f"((word ({_lit_list(a_l[0:b0_sw])}.map (litB s)) + word ({_lit_list(b_l[0:b0_sw])}.map (litB s)) + {cin}) % {1<<b0_sw}) + {1<<b0_sw} * {_bit_expr(bc1_l[0])} = word ({_lit_list(a_l[0:b0_sw])}.map (litB s)) + word ({_lit_list(b_l[0:b0_sw])}.map (litB s)) + {cin}"
    ) + " := by")
    lines.append(f"    clear * - hs0 hc{ci0}")
    lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("ham", a_l[0:b0_sw], am0, inu0)])
    lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("hbm", b_l[0:b0_sw], bm0, inu0)])
    if drop_lo == 0:
        lines.append(f"    have hout : word ({_lit_list(s0_l + bc1_l)}.map (litB s)) = word ({_lit_list(s0_l)}.map (litB s)) + {1<<b0_sw} * {_bit_expr(bc1_l[0])} := word_append_bit s {_lit_list(s0_l)} {bc1_l[0]}")
        lines.append(f"    rw [hout, ← ham, ← hbm] at hc{ci0}; exact hc{ci0}")
    else:
        lines.append(f"    simp only [List.map_singleton, word_singleton] at hc{ci0}")
        lines.append(f"    rw [← ham, ← hbm] at hc{ci0}; clear ham hbm; omega")

    cla_carries: dict[int, str] = {}
    for cg in ameta["cla_groups"]:
        ci_c, inu3, out_ls, c0_ls, c1_ls, cin_l, c0ms, c1ms, cinm = cg["cla_cone"]
        g = len(cg["blocks"])
        lines.append(f"  have h_{cg['name']}_all : " + " ∧ ".join(
            f"({_bit_expr(out_ls[j])} = if {_bit_expr(cin_l[0] if j == 0 else out_ls[j-1])} = 0 then {_bit_expr(c0_ls[j])} else {_bit_expr(c1_ls[j])})"
            for j in range(g)
        ) + " := by")
        lines.append(f"    clear * - hs0 hc{ci_c}")
        lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("hcinm", cin_l, cinm, inu3)])
        for j in range(g):
            lines.extend(["  " + l for l in cl.emit_word_from_omap_lean(f"hc0m{j}", [c0_ls[j]], c0ms[j], inu3)])
            lines.extend(["  " + l for l in cl.emit_word_from_omap_lean(f"hc1m{j}", [c1_ls[j]], c1ms[j], inu3)])
        lines.append(f"    simp only [List.map_singleton, word_singleton] at hcinm " + " ".join(f"hc0m{j} hc1m{j}" for j in range(g)))
        lines.append("    rw [← hcinm, " + ", ".join(f"← hc0m{j}, ← hc1m{j}" for j in range(g)) + f"] at hc{ci_c}")
        lines.append(f"    simp only [List.map_cons, List.map_nil, word] at hc{ci_c}")
        if g == 1:
            lines.append(f"    simpa using hc{ci_c}")
        else:
            for j in range(g):
                lines.append(f"    have hbc_le{j} := bit_le_one (litB s {out_ls[j]})")
                lines.append(f"    have hc0_le{j} := bit_le_one (litB s {c0_ls[j]})")
                lines.append(f"    have hc1_le{j} := bit_le_one (litB s {c1_ls[j]})")
            args = (
                " ".join(f"hbc_le{j}" for j in range(g))
                + " "
                + " ".join(f"(ite_bit_le_one hc0_le{j} hc1_le{j})" for j in range(g))
            )
            lines.append(f"    have hsplit := bits{g}_eq {args} hc{ci_c}")
            names = [f"he{j}" for j in range(g)]
            lines.append(f"    obtain ⟨{', '.join(names)}⟩ := hsplit")
            for j in range(g - 1):
                rest = " ".join(names[j + 1 :])
                lines.append(f"    rw [← {names[j]}] at {rest}")
            lines.append(f"    exact ⟨{', '.join(names)}⟩")
        for j, bi in enumerate(cg["blocks"]):
            proj = ".1" if (j == 0 and g > 1) else ("" if g == 1 else (".2" * j + (".1" if j < g - 1 else "")))
            cname = f"h_{aname}_cla_b{bi}"
            lines.append(f"  have {cname} := h_{cg['name']}_all{proj}")
            cla_carries[bi] = cname

    block_hyps: list[str] = [f"h_{aname}_b0_eq"]
    for db in ameta["dual_blocks"]:
        bi, boff, bsw, bn = db["bi"], db["off"], db["sw"], db["bn"]
        a_sl = a_l[boff : boff + bsw]
        b_sl = b_l[boff : boff + bsw]
        if db.get("cout_only"):
            ci_d, inu_d, c0_l, c1_l, am_d, bm_d = db["dual_cone"]
            bc_in_l = ext.net_lits(f"{aname}_bc{bi}")
            bc_next_l = ext.net_lits(f"{aname}_bc{bi+1}")[0]
            h_cla = cla_carries[bi]
            rem1_e = f"((word ({_lit_list(a_sl)}.map (litB s)) + word ({_lit_list(b_sl)}.map (litB s)) + {_bit_expr(bc_in_l[0])}) % {1<<bsw})"
            lines.append(
                f"  have h_{bn}_eq : {rem1_e} + {1<<bsw} * {_bit_expr(bc_next_l)} = "
                f"word ({_lit_list(a_sl)}.map (litB s)) + word ({_lit_list(b_sl)}.map (litB s)) + {_bit_expr(bc_in_l[0])} := by"
            )
            lines.append(f"    clear * - hs0 hc{ci_d} {h_cla}")
            lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("ham", a_sl, am_d, inu_d)])
            lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("hbm", b_sl, bm_d, inu_d)])
            lines.append(f"    have hout_d : word ({_lit_list(c0_l + c1_l)}.map (litB s)) = {_bit_expr(c0_l[0])} + 2 * ({_bit_expr(c1_l[0])} + 2 * 0) := rfl")
            lines.append(f"    rw [hout_d] at hc{ci_d}")
            lines.append(
                f"    have hc_eq : {_bit_expr(c0_l[0])} + 2 * ({_bit_expr(c1_l[0])} + 2 * 0) = "
                f"(word ({_lit_list(a_sl)}.map (litB s)) + word ({_lit_list(b_sl)}.map (litB s))) / {1<<bsw} + "
                f"2 * ((word ({_lit_list(a_sl)}.map (litB s)) + word ({_lit_list(b_sl)}.map (litB s)) + 1) / {1<<bsw}) := by simp only [ham, hbm]; exact hc{ci_d}"
            )
            lines.append(f"    have ha_lt : word ({_lit_list(a_sl)}.map (litB s)) < {1<<bsw} := word_map_lt s {_lit_list(a_sl)}")
            lines.append(f"    have hb_lt : word ({_lit_list(b_sl)}.map (litB s)) < {1<<bsw} := word_map_lt s {_lit_list(b_sl)}")
            lines.append(f"    have hc0_le := bit_le_one (litB s {c0_l[0]})")
            lines.append(f"    have hc1_le := bit_le_one (litB s {c1_l[0]})")
            lines.append(f"    have hbc_le := bit_le_one (litB s {bc_in_l[0]})")
            lines.append(f"    obtain ⟨h0, h1⟩ := dual_cout_unpack hc0_le ha_lt hb_lt (by decide : 0 < {1<<bsw}) hc_eq")
            lines.append(f"    clear ham hbm hout_d hc{ci_d} hc_eq")
            lines.append(f"    rw [{h_cla}, h0, h1]; rcases (by omega : {_bit_expr(bc_in_l[0])} = 0 ∨ {_bit_expr(bc_in_l[0])} = 1) with hb | hb <;> simp only [hb, ↓reduceIte, Nat.one_ne_zero] <;> omega")
            block_hyps.append(f"h_{bn}_eq")
            continue
        ci_d, inu_d, s0_l, c0_l, s1_l, c1_l, am_d, bm_d = db["dual_cone"]
        ci_s, inu_s, s_out_l, s0m, s1m, selm, bc_in_l = db["sel_cone"]
        if db.get("sum_only"):
            lines.append(
                f"  have h_{bn}_eq : word ({_lit_list(s_out_l)}.map (litB s)) + {1<<bsw} * ((word ({_lit_list(a_sl)}.map (litB s)) + word ({_lit_list(b_sl)}.map (litB s)) + {_bit_expr(bc_in_l[0])}) / {1<<bsw}) = "
                f"word ({_lit_list(a_sl)}.map (litB s)) + word ({_lit_list(b_sl)}.map (litB s)) + {_bit_expr(bc_in_l[0])} := by"
            )
            lines.append(f"    clear * - hs0 hc{ci_d} hc{ci_s}")
            lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("ham", a_sl, am_d, inu_d)])
            lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("hbm", b_sl, bm_d, inu_d)])
            lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("hs0m", s0_l, s0m, inu_s)])
            lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("hs1m", s1_l, s1m, inu_s)])
            lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("hselm", bc_in_l, selm, inu_s)])
            lines.append("    simp only [List.map_singleton, word_singleton] at hselm")
            lines.append(f"    rw [← hs0m, ← hs1m, ← hselm] at hc{ci_s}")
            lines.append(f"    have hout_d : word ({_lit_list(s0_l + s1_l)}.map (litB s)) = word ({_lit_list(s0_l)}.map (litB s)) + {1<<bsw} * word ({_lit_list(s1_l)}.map (litB s)) := word_map_append s {_lit_list(s0_l)} {_lit_list(s1_l)}")
            lines.append(f"    rw [hout_d, ← ham, ← hbm] at hc{ci_d}")
            lines.append(f"    have hs0_lt : word ({_lit_list(s0_l)}.map (litB s)) < {1<<bsw} := word_map_lt s {_lit_list(s0_l)}")
            lines.append(f"    have hm0_lt : (word ({_lit_list(a_sl)}.map (litB s)) + word ({_lit_list(b_sl)}.map (litB s))) % {1<<bsw} < {1<<bsw} := Nat.mod_lt _ (by decide)")
            lines.append(f"    obtain ⟨hs0_eq, hs1_eq⟩ := unpack_pair hs0_lt hm0_lt hc{ci_d}")
            lines.append(f"    have hbc_le := bit_le_one (litB s {bc_in_l[0]})")
            lines.append(f"    clear ham hbm hs0m hs1m hselm hout_d hc{ci_d}")
            lines.append(f"    rw [hc{ci_s}, hs0_eq, hs1_eq]; rcases (by omega : {_bit_expr(bc_in_l[0])} = 0 ∨ {_bit_expr(bc_in_l[0])} = 1) with hb | hb <;> simp only [hb, ↓reduceIte, Nat.one_ne_zero] <;> omega")
            block_hyps.append(f"h_{bn}_eq")
            continue
        if bi in cla_carries:
            bc_next_l = ext.net_lits(f"{aname}_bc{bi+1}")[0]
            h_cla = cla_carries[bi]
            lines.append(
                f"  have h_{bn}_eq : word ({_lit_list(s_out_l)}.map (litB s)) + {1<<bsw} * {_bit_expr(bc_next_l)} = "
                f"word ({_lit_list(a_sl)}.map (litB s)) + word ({_lit_list(b_sl)}.map (litB s)) + {_bit_expr(bc_in_l[0])} := by"
            )
            lines.append(f"    clear * - hs0 hc{ci_d} hc{ci_s} {h_cla}")
        else:
            lines.append(
                f"  have h_{bn}_eq : word ({_lit_list(s_out_l)}.map (litB s)) + {1<<bsw} * (if {_bit_expr(bc_in_l[0])} = 0 then {_bit_expr(c0_l[0])} else {_bit_expr(c1_l[0])}) = "
                f"word ({_lit_list(a_sl)}.map (litB s)) + word ({_lit_list(b_sl)}.map (litB s)) + {_bit_expr(bc_in_l[0])} := by"
            )
            lines.append(f"    clear * - hs0 hc{ci_d} hc{ci_s}")

        lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("ham", a_sl, am_d, inu_d)])
        lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("hbm", b_sl, bm_d, inu_d)])
        lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("hs0m", s0_l, s0m, inu_s)])
        lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("hs1m", s1_l, s1m, inu_s)])
        lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("hselm", bc_in_l, selm, inu_s)])
        lines.append("    simp only [List.map_singleton, word_singleton] at hselm")
        lines.append(f"    rw [← hs0m, ← hs1m, ← hselm] at hc{ci_s}")
        sh = 1 << (bsw + 1)
        lines.append(f"    have hout_d : word ({_lit_list(s0_l + c0_l + s1_l + c1_l)}.map (litB s)) = "
                     f"(word ({_lit_list(s0_l)}.map (litB s)) + {1<<bsw} * {_bit_expr(c0_l[0])}) + "
                     f"{sh} * (word ({_lit_list(s1_l)}.map (litB s)) + {1<<bsw} * {_bit_expr(c1_l[0])}) := dual_out_split s {_lit_list(s0_l)} {_lit_list(s1_l)} {c0_l[0]} {c1_l[0]}")
        lines.append(f"    rw [hout_d, ← ham, ← hbm] at hc{ci_d}")
        lines.append(f"    have ha_lt : word ({_lit_list(a_sl)}.map (litB s)) < {1<<bsw} := word_map_lt s {_lit_list(a_sl)}")
        lines.append(f"    have hb_lt : word ({_lit_list(b_sl)}.map (litB s)) < {1<<bsw} := word_map_lt s {_lit_list(b_sl)}")
        lines.append(f"    have hs0_lt : word ({_lit_list(s0_l)}.map (litB s)) < {1<<bsw} := word_map_lt s {_lit_list(s0_l)}")
        lines.append(f"    have hs1_lt : word ({_lit_list(s1_l)}.map (litB s)) < {1<<bsw} := word_map_lt s {_lit_list(s1_l)}")
        lines.append(f"    have hc0_le := bit_le_one (litB s {c0_l[0]})")
        lines.append(f"    have hc1_le := bit_le_one (litB s {c1_l[0]})")
        lines.append(f"    have hbc_le := bit_le_one (litB s {bc_in_l[0]})")
        lines.append(f"    obtain ⟨h0, h1⟩ := dual_unpack (M := {1<<bsw}) hs0_lt hc0_le ha_lt hb_lt hc{ci_d}")
        if bi in cla_carries:
            lines.append(f"    exact dual_sel_step h0 h1 hc{ci_s} {h_cla} hbc_le")
        else:
            lines.append(f"    exact dual_sel_step h0 h1 hc{ci_s} rfl hbc_le")
        block_hyps.append(f"h_{bn}_eq")

    if ameta["last_1b"] is not None:
        l1 = ameta["last_1b"]
        ci4, inu4, out4, am4, bm4, cm4, al4, bl4, cin4 = l1["cone"]
        ln = l1["name"]
        lines.append(
            f"  have h_{ln}_eq : {_bit_expr(out4[0])} + 2 * (({_bit_expr(al4[0])} + {_bit_expr(bl4[0])} + {_bit_expr(cin4[0])}) / 2) = "
            f"{_bit_expr(al4[0])} + {_bit_expr(bl4[0])} + {_bit_expr(cin4[0])} := by"
        )
        lines.append(f"    clear * - hs0 hc{ci4}")
        lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("ham", al4, am4, inu4)])
        lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("hbm", bl4, bm4, inu4)])
        lines.extend(["  " + l for l in cl.emit_word_from_omap_lean("hcm", cin4, cm4, inu4)])
        lines.append(f"    simp only [List.map_singleton, word_singleton] at ham hbm hcm hc{ci4}")
        bwd_rws = [f"← {h}" for h, lt in (("ham", al4), ("hbm", bl4), ("hcm", cin4)) if lt[0] not in (0, 1)]
        fwd_rws = [h for h, lt in (("ham", al4), ("hbm", bl4), ("hcm", cin4)) if lt[0] in (0, 1)]
        if bwd_rws:
            lines.append(f"    rw [{', '.join(bwd_rws)}] at hc{ci4}")
        if fwd_rws:
            lines.append(f"    simp only [{', '.join(fwd_rws)}]")
        lines.append("    clear ham hbm hcm; omega")
        block_hyps.append(f"h_{ln}_eq")
        top_carry_expr = f"(({_bit_expr(al4[0])} + {_bit_expr(bl4[0])} + {_bit_expr(cin4[0])}) / 2)"
    else:
        last_db = ameta["dual_blocks"][-1]
        _, _, _, c0_l, _, c1_l, _, _ = last_db["dual_cone"]
        _, _, _, _, _, _, bc_in_l = last_db["sel_cone"]
        if last_db.get("sum_only"):
            boff, bsw = last_db["off"], last_db["sw"]
            top_carry_expr = f"((word ({_lit_list(a_l[boff:boff+bsw])}.map (litB s)) + word ({_lit_list(b_l[boff:boff+bsw])}.map (litB s)) + {_bit_expr(bc_in_l[0])}) / {1<<bsw})"
        else:
            top_carry_expr = f"(if {_bit_expr(bc_in_l[0])} = 0 then {_bit_expr(c0_l[0])} else {_bit_expr(c1_l[0])})"

    def emit_blk_split(hname: str, full_l: list[int], skip_dropped: bool = False) -> None:
        chunks = []
        base = drop_lo if skip_dropped else 0
        for bi, (boff, bsw) in enumerate(ameta["blocks"]):
            if skip_dropped and boff < drop_lo:
                continue
            part = full_l[boff - base : boff - base + bsw]
            chunks.append((boff - base, part, bsw == 1))
        lines.extend(_emit_chunk_split_proof(hname, full_l, chunks))

    emit_blk_split(f"h_{aname}_Asplit", a_l, skip_dropped=False)
    emit_blk_split(f"h_{aname}_Bsplit", b_l, skip_dropped=False)
    emit_blk_split(f"h_{aname}_Osplit", out_l, skip_dropped=(drop_lo > 0))

    deps = block_hyps + [f"h_{aname}_Asplit", f"h_{aname}_Bsplit", f"h_{aname}_Osplit"]
    if drop_lo == 0:
        lines.append(
            f"  have h_{aname}_eq : word ({_lit_list(out_l)}.map (litB s)) = "
            f"(word ({_lit_list(a_l)}.map (litB s)) + word ({_lit_list(b_l)}.map (litB s)) + {cin}) % {1<<w} := by"
        )
        lines.append(f"    clear * - {' '.join(deps)}")
        lines.append(f"    have hlt : word ({_lit_list(out_l)}.map (litB s)) < {1<<w} := word_map_lt s {_lit_list(out_l)}")
        lines.append(f"    have htel : word ({_lit_list(out_l)}.map (litB s)) + {1<<w} * {top_carry_expr} = word ({_lit_list(a_l)}.map (litB s)) + word ({_lit_list(b_l)}.map (litB s)) + {cin} := by omega")
        lines.append(f"    exact mod_eq_sum_of_carry (W := {w}) htel hlt")
    else:
        dpow = 1 << drop_lo
        if drop_lo in (2, 4):
            rem_expr = f"((word ({_lit_list(a_l[0:drop_lo])}.map (litB s)) + word ({_lit_list(b_l[0:drop_lo])}.map (litB s)) + {cin}) % {dpow})"
            rem_lt_proof = f"Nat.mod_lt _ (by decide)"
        else:
            b1_sw = drop_lo - 4
            bc1_l = ext.net_lits(f"{aname}_bc1")
            r0 = f"((word ({_lit_list(a_l[0:4])}.map (litB s)) + word ({_lit_list(b_l[0:4])}.map (litB s)) + {cin}) % 16)"
            r1 = f"((word ({_lit_list(a_l[4:drop_lo])}.map (litB s)) + word ({_lit_list(b_l[4:drop_lo])}.map (litB s)) + {_bit_expr(bc1_l[0])}) % {1<<b1_sw})"
            rem_expr = f"({r0} + 16 * {r1})"
            rem_lt_proof = f"by have h0 := Nat.mod_lt (word ({_lit_list(a_l[0:4])}.map (litB s)) + word ({_lit_list(b_l[0:4])}.map (litB s)) + {cin}) (by decide : 0 < 16); have h1 := Nat.mod_lt (word ({_lit_list(a_l[4:drop_lo])}.map (litB s)) + word ({_lit_list(b_l[4:drop_lo])}.map (litB s)) + {_bit_expr(bc1_l[0])}) (by decide : 0 < {1<<b1_sw}); omega"
        lines.append(
            f"  have h_{aname}_eq : word ({_lit_list(out_l)}.map (litB s)) = "
            f"((word ({_lit_list(a_l)}.map (litB s)) + word ({_lit_list(b_l)}.map (litB s)) + {cin}) % {1<<w}) / {dpow} := by"
        )
        lines.append(f"    clear * - {' '.join(deps)}")
        lines.append(f"    have hlt : word ({_lit_list(out_l)}.map (litB s)) < {1<<(w-drop_lo)} := word_map_lt s {_lit_list(out_l)}")
        lines.append(f"    have hrem : {rem_expr} < {dpow} := {rem_lt_proof}")
        lines.append(f"    have htel : {rem_expr} + {dpow} * word ({_lit_list(out_l)}.map (litB s)) + {1<<w} * {top_carry_expr} = word ({_lit_list(a_l)}.map (litB s)) + word ({_lit_list(b_l)}.map (litB s)) + {cin} := by omega")
        lines.append(f"    exact mod_sub_div_pow (W := {w}) (D := {drop_lo}) htel hrem (by decide) hlt")
    return lines


def _extract_real_analysis_part2() -> str:
    """Reuse the exact kernel-verified Real.exp error proof from `Exp24Proof.lean` (lines from `private def r0Lo` to end)."""
    p = Path("/dev/shm/vmh_exp24/Exp24Proof.lean")
    txt = p.read_text()
    marker = "def r0Lo"
    idx = txt.find(marker)
    if idx < 0:
        idx = txt.find("private def r0Lo")
    if idx < 0:
        idx = txt.find("-- Part 2")
    if idx < 0:
        idx = txt.find("def checkT0All")
    assert idx > 0, "Could not locate real-analysis section in Exp24Proof.lean"
    # Back up to start of the real-analysis section (`exp_neg_inv16` or `r0Lo`)
    m0 = txt.find("private lemma exp_neg_inv16_bounds")
    if m0 < 0:
        m0 = txt.find("lemma exp_neg_inv16_bounds")
    if m0 > 0:
        idx = min(idx, m0)
    # Actually let's find the line right after `theorem exp24_spec` ends!
    m_after = txt.find("-- ============================================================================\n-- Real Analysis")
    if m_after > 0:
        idx = m_after
    block = txt[idx:]
    block = block.replace("end VerifiedMathHW.Exp24", "end VerifiedMathHW.Exp24Csa")
    block = block.replace("VerifiedMathHW.Exp24.exp24_error", "VerifiedMathHW.Exp24Csa.exp24_csa_error")
    block = block.replace("theorem exp24_error", "theorem exp24_csa_error")
    block = block.replace("aagExp24", "aagExp24Csa")
    block = block.replace("exp24_spec", "exp24_csa_spec")
    return block


def generate_exp24_csa_lean(
    aag_filename: str,
    ext: ac.FlatAigConeExtractor,
    t0_tab: list[int],
    d1_tab: list[int],
    meta: dict[str, Any],
    cones: list[dict[str, Any]],
    refs: dict[str, Any],
    *,
    stub_cones: bool = False,
) -> str:
    syms = [f"i{i} x[{i}]" for i in range(24)] + [f"o{i} y[{i}]" for i in range(25)]
    y_lits = ext.net_lits("y")
    t0_lits = ext.net_lits("t0")
    d1_lits = ext.net_lits("d1")
    u_lits = t0_lits[5:29]
    p1_lits = ext.net_lits(meta["p1_sum"])
    q_lits = p1_lits[14:29]

    out: list[str] = [
        "import AigCore",
        "import Mathlib.Analysis.SpecialFunctions.ExpDeriv",
        "",
        "namespace VerifiedMathHW.Exp24Csa",
        "open VerifiedMathHW",
        "",
        f'def aagExp24Csa : String := include_str "{aag_filename}"',
        "",
        f"def wantSymsExp24Csa : List (List Nat) := {cl.syms_to_lean_ascii(syms)}",
        "",
        f"def wantOutsExp24Csa : List Nat := {_lit_list(y_lits)}",
        "",
        f"def t0List : List Nat := [{', '.join(str(v) for v in t0_tab)}]",
        f"def d1List : List Nat := [{', '.join(str(v) for v in d1_tab)}]",
        "def t0Tab (i : Nat) : Nat := t0List.getD i 0",
        "def d1Tab (i : Nat) : Nat := d1List.getD i 0",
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
    out.append("def exp24CsaCones : List (List Nat × List Nat × List Nat × (Nat → Nat)) := [")
    for i, c in enumerate(cones):
        idx = c["idx"]
        comma = "," if i < len(cones) - 1 else ""
        out.append(f"  (c{idx}_in, c{idx}_out, c{idx}_gvs, c{idx}_spec){comma}")
    out.append("]")
    out.append("")

    # Radix tree depth bound: 2^dep >= ni + 1 + na
    dep = max(1, (ext.aag.ni + 1 + ext.aag.na).bit_length())
    out.append(f"def dep : Nat := {dep}")
    out.append("")
    out.append("set_option maxHeartbeats 0 in")
    if stub_cones:
        out.append("theorem checkExp24CsaCones : checkCircuitCones dep aagExp24Csa 24 25 wantSymsExp24Csa wantOutsExp24Csa exp24CsaCones = true := sorry")
    else:
        out.append("theorem checkExp24CsaCones : checkCircuitCones dep aagExp24Csa 24 25 wantSymsExp24Csa wantOutsExp24Csa exp24CsaCones = true := by")
        out.append("  decide +kernel")
    out.append("")

    out.extend(cl.emit_csa_lean_helpers())

    # Fast O(256) table bounds (0.02 seconds!)
    out.extend([
        "private lemma t0_le : ∀ a < 256, t0Tab a ≤ 2 ^ 28 := by",
        "  have h : t0List.all (fun v => decide (v ≤ 268435456)) = true := by decide +kernel",
        "  have hlen : t0List.length = 256 := by decide +kernel",
        "  intro a ha; exact of_decide_eq_true (list_all_getD t0List h a (by omega))",
        "",
        "private lemma d1_le : ∀ b < 256, d1Tab b ≤ 2025264 := by",
        "  have h : d1List.all (fun v => decide (v ≤ 2025264)) = true := by decide +kernel",
        "  have hlen : d1List.length = 256 := by decide +kernel",
        "  intro b hb; exact of_decide_eq_true (list_all_getD d1List h b (by omega))",
        "",
        "private lemma t0_pos : ∀ a < 256, 30 ≤ t0Tab a := by",
        "  have h : t0List.all (fun v => decide (30 ≤ v)) = true := by decide +kernel",
        "  have hlen : t0List.length = 256 := by decide +kernel",
        "  intro a ha; exact of_decide_eq_true (list_all_getD t0List h a (by omega))",
        "",
        "def exp24Model (x : Nat) : Nat :=",
        "  let a := x / 65536",
        "  let b := (x / 256) % 256",
        "  let c := x % 256",
        "  let t0 := t0Tab a",
        "  let u := t0 / 32",
        "  let v := d1Tab b",
        "  let u0 := u % 32; let u1 := (u / 32) % 32; let u2 := (u / 1024) % 32; let u3 := (u / 32768) % 32; let u4 := u / 1048576",
        "  let v0 := v % 32; let v1 := (v / 32) % 32; let v2 := (v / 1024) % 32; let v3 := (v / 32768) % 32; let v4 := v / 1048576",
        "  let d3 := (u0 * v3) / 32 + (u1 * v2) / 32 + (u2 * v1) / 32 + (u3 * v0) / 32",
        "  let d4 := u1 * v3 + u2 * v2 + u3 * v1 + u4 * v0",
        "  let d5 := u2 * v3 + u3 * v2 + u4 * v1",
        "  let d6 := u3 * v3 + u4 * v2",
        "  let d7 := u4 * v3",
        "  let uv4 := if v4 = 0 then 0 else u",
        "  let p_d1 := d3 + d4 + 32 * d5 + 1024 * d6 + 32768 * d7 + uv4",
        "  let p1 := t0 - p_d1",
        "  let q := p1 / 16384",
        "  let q0 := q % 32; let q1 := (q / 32) % 32; let q2 := q / 1024",
        "  let c0 := c % 16; let c1 := c / 16",
        "  let tail := (q0 * c0) / 64 + (q0 * c1) / 4 + (q1 * c0) / 2",
        "            + 8 * (q1 * c1) + 16 * (q2 * c0) + 256 * (q2 * c1)",
        "  (p1 - tail) / 16",
        "",
        "-- Pure algebraic O(1) proof of `p_d1 < 2^24`, `p_d1 ≤ t0`, `tail < 2^17`, `tail ≤ p1` (0.02s!)",
        "private lemma pd1_and_tail_bounds (t0 v c : Nat) (ht0 : t0 ≤ 2 ^ 28) (hv : v ≤ 2025264) (hc : c < 256) :",
        "    let u := t0 / 32",
        "    let u0 := u % 32; let u1 := (u / 32) % 32; let u2 := (u / 1024) % 32; let u3 := (u / 32768) % 32; let u4 := u / 1048576",
        "    let v0 := v % 32; let v1 := (v / 32) % 32; let v2 := (v / 1024) % 32; let v3 := (v / 32768) % 32; let v4 := v / 1048576",
        "    let d3 := (u0 * v3) / 32 + (u1 * v2) / 32 + (u2 * v1) / 32 + (u3 * v0) / 32",
        "    let d4 := u1 * v3 + u2 * v2 + u3 * v1 + u4 * v0",
        "    let d5 := u2 * v3 + u3 * v2 + u4 * v1",
        "    let d6 := u3 * v3 + u4 * v2",
        "    let d7 := u4 * v3",
        "    let uv4 := if v4 = 0 then 0 else u",
        "    let p_d1 := d3 + d4 + 32 * d5 + 1024 * d6 + 32768 * d7 + uv4",
        "    let p1 := t0 - p_d1",
        "    let q := p1 / 16384",
        "    let q0 := q % 32; let q1 := (q / 32) % 32; let q2 := q / 1024",
        "    let c0 := c % 16; let c1 := c / 16",
        "    let tail := (q0 * c0) / 64 + (q0 * c1) / 4 + (q1 * c0) / 2 + 8 * (q1 * c1) + 16 * (q2 * c0) + 256 * (q2 * c1)",
        "    p_d1 < 16777216 ∧ p_d1 ≤ t0 ∧ tail < 131072 ∧ tail ≤ p1 := by",
        "  dsimp only",
        "  set u := t0 / 32",
        "  have hu_le : u ≤ 8388608 := by omega",
        "  have hu_eq : u = u % 32 + 32 * (u / 32 % 32) + 1024 * (u / 1024 % 32) + 32768 * (u / 32768 % 32) + 1048576 * (u / 1048576) := by omega",
        "  have hv_eq : v = v % 32 + 32 * (v / 32 % 32) + 1024 * (v / 1024 % 32) + 32768 * (v / 32768 % 32) + 1048576 * (v / 1048576) := by omega",
        "  have hv4_le : v / 1048576 ≤ 1 := by omega",
        "  have huv_mul : 1048576 * (((u % 32 * (v / 32768 % 32)) / 32 + (u / 32 % 32 * (v / 1024 % 32)) / 32 + (u / 1024 % 32 * (v / 32 % 32)) / 32 + (u / 32768 % 32 * (v % 32)) / 32)",
        "      + (u / 32 % 32 * (v / 32768 % 32) + u / 1024 % 32 * (v / 1024 % 32) + u / 32768 % 32 * (v / 32 % 32) + u / 1048576 * (v % 32))",
        "      + 32 * (u / 1024 % 32 * (v / 32768 % 32) + u / 32768 % 32 * (v / 1024 % 32) + u / 1048576 * (v / 32 % 32))",
        "      + 1024 * (u / 32768 % 32 * (v / 32768 % 32) + u / 1048576 * (v / 1024 % 32))",
        "      + 32768 * (u / 1048576 * (v / 32768 % 32))",
        "      + (if v / 1048576 = 0 then 0 else u)) ≤ u * v := by",
        "    set U0 := u % 32; set U1 := u / 32 % 32; set U2 := u / 1024 % 32; set U3 := u / 32768 % 32; set U4 := u / 1048576",
        "    set V0 := v % 32; set V1 := v / 32 % 32; set V2 := v / 1024 % 32; set V3 := v / 32768 % 32; set V4 := v / 1048576",
        "    have hd0 : 32 * ((U0 * V3) / 32) ≤ U0 * V3 := Nat.mul_div_le _ _",
        "    have hd1 : 32 * ((U1 * V2) / 32) ≤ U1 * V2 := Nat.mul_div_le _ _",
        "    have hd2 : 32 * ((U2 * V1) / 32) ≤ U2 * V1 := Nat.mul_div_le _ _",
        "    have hd3 : 32 * ((U3 * V0) / 32) ≤ U3 * V0 := Nat.mul_div_le _ _",
        "    have huv4 : 1048576 * (if V4 = 0 then 0 else u) = u * (1048576 * V4) := by",
        "      by_cases h0 : V4 = 0",
        "      · simp [h0]",
        "      · have h1 : V4 = 1 := by omega",
        "        simp [h1]; ring",
        "    have hexp : u * v = (U0 * V0 + 32 * (U0 * V1 + U1 * V0) + 1024 * (U0 * V2 + U1 * V1 + U2 * V0))",
        "        + 32768 * (U0 * V3 + U1 * V2 + U2 * V1 + U3 * V0)",
        "        + 1048576 * ((U1 * V3 + U2 * V2 + U3 * V1 + U4 * V0) + 32 * (U2 * V3 + U3 * V2 + U4 * V1) + 1024 * (U3 * V3 + U4 * V2) + 32768 * (U4 * V3))",
        "        + u * (1048576 * V4) := by",
        "      conv_lhs => rw [hv_eq]",
        "      have : u * (V0 + 32 * V1 + 1024 * V2 + 32768 * V3 + 1048576 * V4) = (U0 + 32 * U1 + 1024 * U2 + 32768 * U3 + 1048576 * U4) * (V0 + 32 * V1 + 1024 * V2 + 32768 * V3) + u * (1048576 * V4) := by",
        "        rw [Nat.mul_add]; congr 1; rw [← hu_eq]",
        "      rw [this]; ring",
        "    rw [hexp, ← huv4]; omega",
        "  have huv_ub : u * v ≤ u * 2025264 := Nat.mul_le_mul_left u hv",
        "  have hpd1_le_u : ((u % 32 * (v / 32768 % 32)) / 32 + (u / 32 % 32 * (v / 1024 % 32)) / 32 + (u / 1024 % 32 * (v / 32 % 32)) / 32 + (u / 32768 % 32 * (v % 32)) / 32)",
        "      + (u / 32 % 32 * (v / 32768 % 32) + u / 1024 % 32 * (v / 1024 % 32) + u / 32768 % 32 * (v / 32 % 32) + u / 1048576 * (v % 32))",
        "      + 32 * (u / 1024 % 32 * (v / 32768 % 32) + u / 32768 % 32 * (v / 1024 % 32) + u / 1048576 * (v / 32 % 32))",
        "      + 1024 * (u / 32768 % 32 * (v / 32768 % 32) + u / 1048576 * (v / 1024 % 32))",
        "      + 32768 * (u / 1048576 * (v / 32768 % 32))",
        "      + (if v / 1048576 = 0 then 0 else u) ≤ 2 * u := by omega",
        "  set p_d1 := ((u % 32 * (v / 32768 % 32)) / 32 + (u / 32 % 32 * (v / 1024 % 32)) / 32 + (u / 1024 % 32 * (v / 32 % 32)) / 32 + (u / 32768 % 32 * (v % 32)) / 32)",
        "      + (u / 32 % 32 * (v / 32768 % 32) + u / 1024 % 32 * (v / 1024 % 32) + u / 32768 % 32 * (v / 32 % 32) + u / 1048576 * (v % 32))",
        "      + 32 * (u / 1024 % 32 * (v / 32768 % 32) + u / 32768 % 32 * (v / 1024 % 32) + u / 1048576 * (v / 32 % 32))",
        "      + 1024 * (u / 32768 % 32 * (v / 32768 % 32) + u / 1048576 * (v / 1024 % 32))",
        "      + 32768 * (u / 1048576 * (v / 32768 % 32))",
        "      + (if v / 1048576 = 0 then 0 else u)",
        "  have hpd1_lt : p_d1 < 16777216 := by omega",
        "  have hpd1_le_t0 : p_d1 ≤ t0 := by omega",
        "  set p1 := t0 - p_d1",
        "  set q := p1 / 16384",
        "  have hq_eq : q = q % 32 + 32 * (q / 32 % 32) + 1024 * (q / 1024) := by omega",
        "  have hc_eq : c = c % 16 + 16 * (c / 16) := by omega",
        "  have ht_mul : 64 * ((q % 32 * (c % 16)) / 64 + (q % 32 * (c / 16)) / 4 + (q / 32 % 32 * (c % 16)) / 2 + 8 * (q / 32 % 32 * (c / 16)) + 16 * (q / 1024 * (c % 16)) + 256 * (q / 1024 * (c / 16))) ≤ q * c := by",
        "    set Q0 := q % 32; set Q1 := q / 32 % 32; set Q2 := q / 1024; set C0 := c % 16; set C1 := c / 16",
        "    have ht0 : 64 * ((Q0 * C0) / 64) ≤ Q0 * C0 := Nat.mul_div_le _ _",
        "    have ht1 : 4 * ((Q0 * C1) / 4) ≤ Q0 * C1 := Nat.mul_div_le _ _",
        "    have ht2 : 2 * ((Q1 * C0) / 2) ≤ Q1 * C0 := Nat.mul_div_le _ _",
        "    have hqc : q * c = Q0 * C0 + 16 * (Q0 * C1) + 32 * (Q1 * C0) + 512 * (Q1 * C1) + 1024 * (Q2 * C0) + 16384 * (Q2 * C1) := by",
        "      conv_lhs => rw [hq_eq, hc_eq]",
        "      ring",
        "    rw [hqc]; omega",
        "  have hqc_ub : q * c ≤ q * 255 := Nat.mul_le_mul_left q (by omega)",
        "  refine ⟨hpd1_lt, hpd1_le_t0, by omega, by omega⟩",
        "",
    ])

    # Emit parallelizable top-level CSA/CLA lemmas BEFORE `exp24_csa_spec`!
    csa_calls: dict[str, str] = {}
    lem_cis: set[int] = set()
    for st in meta["csas"]:
        top_l, call_l, cis = _emit_csa_step_lemmas(st, ext)
        out.extend(top_l)
        csa_calls[st["step_name"]] = call_l
        lem_cis |= cis
    adder_calls: dict[str, str] = {}
    for aname in ("p1_add", "y_add"):
        top_a, call_a, cis_a = _emit_cla_adder_lemmas(aname, meta["adders"][aname], ext)
        out.extend(top_a)
        adder_calls[aname] = call_a
        lem_cis |= cis_a

    # Main algebraic theorem `exp24_csa_spec`
    out.extend([
        "set_option maxHeartbeats 0 in",
        "theorem exp24_csa_spec (x : Nat) (hx : x < 2 ^ 24) :",
        "    circuit aagExp24Csa x = exp24Model x := by",
        "  obtain ⟨c, ho, hni, houts, hcirc, hcones⟩ :=",
        "    checkCircuitCones_sound dep aagExp24Csa 24 25 wantSymsExp24Csa wantOutsExp24Csa exp24CsaCones checkExp24CsaCones",
        "  have hs0 : (c.wireVal x) 0 = false := wireVal_zero c ho x",
        "  have hcirc_x := hcirc x",
        "  set a := x / 65536",
        "  set b := (x / 256) % 256",
        "  set c_in := x % 256",
        "  have ha_lt : a < 256 := by omega",
        "  have hb_lt : b < 256 := by omega",
        "  have hc_lt : c_in < 256 := by omega",
        "  have hc0_eq : word ((inputLits 0 4).map (litB (c.wireVal x))) = c_in % 16 := by rw [word_inputLits c ho 0 4 x (by omega)]; omega",
        "  have hc1_eq : word ((inputLits 4 4).map (litB (c.wireVal x))) = c_in / 16 := by rw [word_inputLits c ho 4 4 x (by omega)]; omega",
        "  have hb_eq  : word ((inputLits 8 8).map (litB (c.wireVal x))) = b := by rw [word_inputLits c ho 8 8 x (by omega)]; omega",
        "  have ha_eq  : word ((inputLits 16 8).map (litB (c.wireVal x))) = a := by rw [word_inputLits c ho 16 8 x (by omega)]; omega",
        "  have hall : ∀ a b g sp, (a, b, g, sp) ∈ exp24CsaCones → word (b.map (litB (c.wireVal x))) = sp (word (a.map (litB (c.wireVal x)))) := fun a b g sp hm => hcones a b g sp hm x",
        "  generalize c.wireVal x = s at hs0 hcirc_x hc0_eq hc1_eq hb_eq ha_eq hall",
        "  unfold exp24CsaCones at hall",
    ])
    for i in range(len(cones)):
        out.append(f"  obtain ⟨hc{i}, hall⟩ := peel_cone hall")
        if i not in lem_cis:
            out.append(f"  dsimp only [c{i}_in, c{i}_out, c{i}_gvs, c{i}_spec] at hc{i}")
    out.append("  clear hall hcones")

    # Convert inputLits matches to exact cone input lists
    out.extend([
        f"  have ht0_eq : word ({_lit_list(t0_lits)}.map (litB s)) = t0Tab a := by clear * - hc{refs['t0_cone']} ha_eq; simpa [inputLits] using ha_eq ▸ hc{refs['t0_cone']}",
        f"  have hd1_eq : word ({_lit_list(d1_lits)}.map (litB s)) = d1Tab b := by clear * - hc{refs['d1_cone']} hb_eq; simpa [inputLits] using hb_eq ▸ hc{refs['d1_cone']}",
        "  have ht0_le : t0Tab a ≤ 2 ^ 28 := t0_le a ha_lt",
        "  have hd1_le : d1Tab b ≤ 2025264 := d1_le b hb_lt",
        "  have hbounds := pd1_and_tail_bounds (t0Tab a) (d1Tab b) c_in ht0_le hd1_le hc_lt",
        "  dsimp only at hbounds",
    ])

    # u, u0..u4, v0..v4
    out.extend([
        f"  have hu_eq : word ({_lit_list(u_lits)}.map (litB s)) = t0Tab a / 32 := by",
        "    clear * - ht0_eq",
        f"    have hsp : word ({_lit_list(t0_lits)}.map (litB s)) = word ({_lit_list(t0_lits[0:5])}.map (litB s)) + 32 * word ({_lit_list(u_lits)}.map (litB s)) := word_map_append s {_lit_list(t0_lits[0:5])} {_lit_list(u_lits)}",
        f"    have hlo : word ({_lit_list(t0_lits[0:5])}.map (litB s)) < 32 := word_map_lt s {_lit_list(t0_lits[0:5])}",
        "    omega",
    ])
    for ui, (lo, hi, expr) in enumerate([
        (0, 5, "(t0Tab a / 32) % 32"),
        (5, 10, "((t0Tab a / 32) / 32) % 32"),
        (10, 15, "((t0Tab a / 32) / 1024) % 32"),
        (15, 20, "((t0Tab a / 32) / 32768) % 32"),
        (20, 24, "(t0Tab a / 32) / 1048576"),
    ]):
        ul = u_lits[lo:hi]
        out.extend(_emit_chunk_split_proof(f"hu_sp_{ui}", u_lits, [(0, u_lits[0:5], False), (5, u_lits[5:10], False), (10, u_lits[10:15], False), (15, u_lits[15:20], False), (20, u_lits[20:24], False)]) if ui == 0 else [])
        out.extend([
            f"  have hu{ui}_eq : word ({_lit_list(ul)}.map (litB s)) = {expr} := by",
            "    clear * - hu_eq hu_sp_0 ht0_le",
            f"    have h0 := word_lt ({_lit_list(u_lits[0:5])}.map (litB s)); have h1 := word_lt ({_lit_list(u_lits[5:10])}.map (litB s)); have h2 := word_lt ({_lit_list(u_lits[10:15])}.map (litB s)); have h3 := word_lt ({_lit_list(u_lits[15:20])}.map (litB s)); have h4 := word_lt ({_lit_list(u_lits[20:24])}.map (litB s))",
            "    simp only [List.length_map, List.length_cons, List.length_nil] at h0 h1 h2 h3 h4; omega",
        ])
    for vi, (lo, hi, expr) in enumerate([
        (0, 5, "d1Tab b % 32"),
        (5, 10, "(d1Tab b / 32) % 32"),
        (10, 15, "(d1Tab b / 1024) % 32"),
        (15, 20, "(d1Tab b / 32768) % 32"),
        (20, 21, "d1Tab b / 1048576"),
    ]):
        vl = d1_lits[lo:hi]
        out.extend(_emit_chunk_split_proof("hv_sp_0", d1_lits, [(0, d1_lits[0:5], False), (5, d1_lits[5:10], False), (10, d1_lits[10:15], False), (15, d1_lits[15:20], False), (20, d1_lits[20:21], False)]) if vi == 0 else [])
        out.extend([
            f"  have hv{vi}_eq : word ({_lit_list(vl)}.map (litB s)) = {expr} := by",
            "    clear * - hd1_eq hv_sp_0 hd1_le",
            f"    have h0 := word_lt ({_lit_list(d1_lits[0:5])}.map (litB s)); have h1 := word_lt ({_lit_list(d1_lits[5:10])}.map (litB s)); have h2 := word_lt ({_lit_list(d1_lits[10:15])}.map (litB s)); have h3 := word_lt ({_lit_list(d1_lits[15:20])}.map (litB s)); have h4 := word_lt ({_lit_list(d1_lits[20:21])}.map (litB s))",
            "    simp only [List.length_map, List.length_cons, List.length_nil] at h0 h1 h2 h3 h4; omega",
        ])

    # uv4
    uv4_lits = ext.net_lits("uv4")
    for k, (ci, in_l, out_l) in enumerate(refs["uv4_cones"]):
        out.extend([
            f"  have huv4_s{k}_eq : word ({_lit_list(out_l)}.map (litB s)) = if d1Tab b / 1048576 = 0 then 0 else word ({_lit_list(u_lits[4*k:4*k+4])}.map (litB s)) := by",
            f"    clear * - hc{ci} hv4_eq",
            f"    have hin : word ({_lit_list(in_l)}.map (litB s)) = word ({_lit_list(u_lits[4*k:4*k+4])}.map (litB s)) + 16 * word ({_lit_list([d1_lits[20]])}.map (litB s)) := word_map_append s {_lit_list(u_lits[4*k:4*k+4])} {_lit_list([d1_lits[20]])}",
            f"    have hlt : word ({_lit_list(u_lits[4*k:4*k+4])}.map (litB s)) < 16 := word_map_lt s {_lit_list(u_lits[4*k:4*k+4])}",
            f"    rw [hin, div_add_mul_of_lt hlt, mod_add_mul_of_lt hlt, hv4_eq] at hc{ci}; exact hc{ci}",
        ])
    out.extend(_emit_chunk_split_proof("hu_sp4", u_lits, [(4 * k, u_lits[4 * k : 4 * k + 4], False) for k in range(6)]))
    out.extend(_emit_chunk_split_proof("hv_sp4", uv4_lits, [(4 * k, uv4_lits[4 * k : 4 * k + 4], False) for k in range(6)]))
    out.extend([
        f"  have huv4_eq : word ({_lit_list(uv4_lits)}.map (litB s)) = if d1Tab b / 1048576 = 0 then 0 else t0Tab a / 32 := by",
        "    clear * - hu_eq hu_sp4 hv_sp4 " + " ".join(f"huv4_s{k}_eq" for k in range(6)),
        "    by_cases hzv : d1Tab b / 1048576 = 0",
        "    · simp only [hzv, ↓reduceIte] at huv4_s0_eq huv4_s1_eq huv4_s2_eq huv4_s3_eq huv4_s4_eq huv4_s5_eq ⊢; omega",
        "    · simp only [hzv, ↓reduceIte] at huv4_s0_eq huv4_s1_eq huv4_s2_eq huv4_s3_eq huv4_s4_eq huv4_s5_eq ⊢; omega",
    ])

    u_exprs = {
        "u0": "((t0Tab a / 32) % 32)",
        "u1": "(((t0Tab a / 32) / 32) % 32)",
        "u2": "(((t0Tab a / 32) / 1024) % 32)",
        "u3": "(((t0Tab a / 32) / 32768) % 32)",
        "u4": "((t0Tab a / 32) / 1048576)",
    }
    v_exprs = {
        "v0": "(d1Tab b % 32)",
        "v1": "((d1Tab b / 32) % 32)",
        "v2": "((d1Tab b / 1024) % 32)",
        "v3": "((d1Tab b / 32768) % 32)",
    }
    for mn, mod, ae, be, ow, wa, wb, rsh in meta["mults"]:
        ci, in_l, out_l, *_ = refs["mult_cones"][mn]
        al, bl = ext.net_lits(ae), ext.net_lits(be)
        rhs = f"(({u_exprs[ae]}) * ({v_exprs[be]})) / {1<<rsh}" if rsh > 0 else f"({u_exprs[ae]}) * ({v_exprs[be]})"
        out.extend([
            f"  have h_{mn}_eq : word ({_lit_list(out_l)}.map (litB s)) = {rhs} := by",
            f"    clear * - hc{ci} h{ae}_eq h{be}_eq",
            f"    have hin : word ({_lit_list(in_l)}.map (litB s)) = word ({_lit_list(al)}.map (litB s)) + {1<<wa} * word ({_lit_list(bl)}.map (litB s)) := word_map_append s {_lit_list(al)} {_lit_list(bl)}",
            f"    have hlt : word ({_lit_list(al)}.map (litB s)) < {1<<wa} := word_map_lt s {_lit_list(al)}",
            f"    rw [hin, mod_add_mul_of_lt hlt, div_add_mul_of_lt hlt, h{ae}_eq, h{be}_eq] at hc{ci}; exact hc{ci}",
        ])

    def _emit_packed_word_eq(hname: str, full_lits: list[int], parts: list[tuple[str, int]]) -> list[str]:
        """Prove `word full_lits = sum (2^sh * word pn)` using ONLY `word_map_append` + `word_zero_lits` (instant!)."""
        rhs = " + ".join(f"{1<<sh} * word ({_lit_list(ext.net_lits(pn))}.map (litB s))" if sh > 0 else f"word ({_lit_list(ext.net_lits(pn))}.map (litB s))" for pn, sh in parts)
        chunks = []
        pos = 0
        for pn, sh in parts:
            pl = ext.net_lits(pn)
            if sh > pos:
                chunks.append(("zero", pos, full_lits[pos:sh]))
            chunks.append(("part", sh, pl))
            pos = sh + len(pl)
        if pos < len(full_lits):
            chunks.append(("zero", pos, full_lits[pos:]))
        ls = [f"  have {hname} : word ({_lit_list(full_lits)}.map (litB s)) = {rhs} := by", "    clear * - hs0"]
        rem = list(full_lits)
        for ci, (ck, coff, clits) in enumerate(chunks[:-1]):
            tail = rem[len(clits):]
            ls.append(f"    have hs_{ci} : word ({_lit_list(rem)}.map (litB s)) = word ({_lit_list(clits)}.map (litB s)) + {1<<len(clits)} * word ({_lit_list(tail)}.map (litB s)) := word_map_append s {_lit_list(clits)} {_lit_list(tail)}")
            if ck == "zero":
                ls.append(f"    have hz_{ci} : word ({_lit_list(clits)}.map (litB s)) = 0 := by simp [word, litB, hs0]")
            rem = tail
        if chunks[-1][0] == "zero":
            ls.append(f"    have hz_last : word ({_lit_list(rem)}.map (litB s)) = 0 := by simp [word, litB, hs0]")
        ls.append("    omega")
        return ls

    w_lits_all = [cl.net_lits_pad(ext, f"W{k}", 24) for k in range(9)]
    for wi, (wn, parts) in enumerate([
        ("W0", [("pp03", 0), ("pp23", 5), ("pp43", 15)]),
        ("W1", [("pp13", 0), ("pp33", 10)]),
        ("W2", [("pp22", 0), ("pp42", 10)]),
        ("W3", [("pp12", 0), ("pp32", 5)]),
        ("W4", [("pp21", 0), ("pp41", 5)]),
        ("W5", [("pp31", 0)]),
        ("W6", [("pp40", 0)]),
        ("W7", [("pp30", 0)]),
    ]):
        out.extend(_emit_packed_word_eq(f"h_{wn}_eq", w_lits_all[wi], parts))
    out.append(f"  have h_W8_eq : word ({_lit_list(w_lits_all[8])}.map (litB s)) = word ({_lit_list(uv4_lits)}.map (litB s)) := rfl")

    pd1_csas = [st for st in meta["csas"] if st["step_name"].startswith("p_l")]
    for st in pd1_csas:
        out.append(csa_calls[st["step_name"]])

    pd1_model_expr = (
        f"(({u_exprs['u0']} * {v_exprs['v3']}) / 32 + ({u_exprs['u1']} * {v_exprs['v2']}) / 32 + ({u_exprs['u2']} * {v_exprs['v1']}) / 32 + ({u_exprs['u3']} * {v_exprs['v0']}) / 32"
        f" + ({u_exprs['u1']} * {v_exprs['v3']} + {u_exprs['u2']} * {v_exprs['v2']} + {u_exprs['u3']} * {v_exprs['v1']} + {u_exprs['u4']} * {v_exprs['v0']})"
        f" + 32 * ({u_exprs['u2']} * {v_exprs['v3']} + {u_exprs['u3']} * {v_exprs['v2']} + {u_exprs['u4']} * {v_exprs['v1']})"
        f" + 1024 * ({u_exprs['u3']} * {v_exprs['v3']} + {u_exprs['u4']} * {v_exprs['v2']})"
        f" + 32768 * ({u_exprs['u4']} * {v_exprs['v3']})"
        f" + (if d1Tab b / 1048576 = 0 then 0 else t0Tab a / 32))"
    )
    out.append(f"  set pd1_m := {pd1_model_expr} with hpd1_m_def")
    out.append("  have hW_sum : " + " + ".join(f"word ({_lit_list(w_lits_all[k])}.map (litB s))" for k in range(9)) + " = pd1_m := by")
    out.append("    clear * - hpd1_m_def huv4_eq " + " ".join(f"h_W{k}_eq" for k in range(9)) + " " + " ".join(f"h_{m[0]}_eq" for m in meta["mults"]))
    out.append("    omega")
    out.append("  have hpd1_lt : pd1_m < 16777216 := hbounds.1")

    for st in pd1_csas:
        sn = st["step_name"]
        cr_l = cl.net_lits_pad(ext, st["c_raw"], 23)
        c2_l = cl.net_lits_pad(ext, st["c2"], 24)
        out.append(f"  have h_{sn}_c2 : word ({_lit_list(c2_l)}.map (litB s)) = 2 * word ({_lit_list(cr_l)}.map (litB s)) := word_cons_zero s hs0 {_lit_list(cr_l)}")

    prev_eqs: list[str] = []
    for st in pd1_csas:
        sn = st["step_name"]
        s_l = cl.net_lits_pad(ext, st["s"], 24)
        c2_l = cl.net_lits_pad(ext, st["c2"], 24)
        a_l = cl.net_lits_pad(ext, st["a"], 24)
        b_l = cl.net_lits_pad(ext, st["b"], 24)
        c_l = cl.net_lits_pad(ext, st["c"], 24)
        out.append(
            f"  have h_{sn}_eq : word ({_lit_list(s_l)}.map (litB s)) + word ({_lit_list(c2_l)}.map (litB s)) = "
            f"word ({_lit_list(a_l)}.map (litB s)) + word ({_lit_list(b_l)}.map (litB s)) + word ({_lit_list(c_l)}.map (litB s)) := by"
        )
        out.append(f"    clear * - h_{sn}_raw h_{sn}_c2 hW_sum hpd1_lt {' '.join(prev_eqs)}")
        out.append(f"    have hlt : word ({_lit_list(a_l)}.map (litB s)) + word ({_lit_list(b_l)}.map (litB s)) + word ({_lit_list(c_l)}.map (litB s)) < 2 ^ 24 := by omega")
        out.append(f"    have hno := csa_no_overflow (W := 24) h_{sn}_raw hlt (by decide)")
        out.append(f"    rw [h_{sn}_c2]; exact hno")
        prev_eqs.append(f"h_{sn}_eq")

    ps_l = cl.net_lits_pad(ext, "p_l4_S", 24)
    pc2_l = cl.net_lits_pad(ext, "p_l4_C2", 24)
    out.append(f"  have h_ps_pc2 : word ({_lit_list(ps_l)}.map (litB s)) + word ({_lit_list(pc2_l)}.map (litB s)) = pd1_m := by clear * - hW_sum {' '.join(prev_eqs)}; omega")

    p1_sub_st = [st for st in meta["csas"] if st["step_name"] == "p1_sub"][0]
    out.append(csa_calls[p1_sub_st["step_name"]])
    out.append(adder_calls["p1_add"])

    p1cr_l = cl.net_lits_pad(ext, "p1_sub_Craw", 28, fill_lit=1)
    p1c2_l = cl.net_lits_pad(ext, "p1_sub_C2", 29, fill_lit=1)
    ps29_l = cl.net_lits_pad(ext, "ps29", 29)
    pc29_l = cl.net_lits_pad(ext, "pc29", 29)
    out.extend(_emit_packed_word_eq("h_ps29", ps29_l, [("p_l4_S", 0)]))
    out.extend(_emit_packed_word_eq("h_pc29", pc29_l, [("p_l4_C2", 0)]))
    out.extend([
        f"  have h_p1c2 : word ({_lit_list(p1c2_l)}.map (litB s)) = 1 + 2 * word ({_lit_list(p1cr_l)}.map (litB s)) := word_cons_one s hs0 {_lit_list(p1cr_l)}",
        f"  have hp1_eq : word ({_lit_list(p1_lits)}.map (litB s)) = t0Tab a - pd1_m := by",
        "    clear * - h_p1_add_eq h_p1_sub_raw h_ps29 h_pc29 h_p1c2 h_ps_pc2 ht0_eq ht0_le hbounds hpd1_m_def",
        "    rw [h_ps29, h_pc29] at h_p1_sub_raw",
        f"    have hA : word ({_lit_list(t0_lits)}.map (litB s)) < 2 ^ 29 := by omega",
        f"    have hB : word ({_lit_list(ps_l)}.map (litB s)) < 2 ^ 29 := by omega",
        f"    have hC : word ({_lit_list(pc2_l)}.map (litB s)) < 2 ^ 29 := by omega",
        f"    have hle : word ({_lit_list(ps_l)}.map (litB s)) + word ({_lit_list(pc2_l)}.map (litB s)) ≤ word ({_lit_list(t0_lits)}.map (litB s)) := by omega",
        f"    have ha28 := bit_le_one (litB s {t0_lits[28]})",
        f"    have hb28 := bit_le_one (litB s {ps29_l[28]})",
        f"    have hc28 := bit_le_one (litB s {pc29_l[28]})",
        f"    have hct : ({_bit_expr(t0_lits[28])} + (1 - {_bit_expr(ps29_l[28])}) + (1 - {_bit_expr(pc29_l[28])})) / 2 ≤ 1 := by omega",
        f"    have hmod := invbc_mod_sub (W := 29) h_p1_sub_raw (by decide) hA hB hC hle hct",
        "    have h2p : (2 ^ 29 : Nat) = 536870912 := by decide",
        "    rw [h2p] at hmod; rw [h_p1_add_eq, h_p1c2, hmod]; omega",
    ])

    # q0, q1, q2, tail mults
    out.extend([
        f"  have hq_eq : word ({_lit_list(q_lits)}.map (litB s)) = (t0Tab a - pd1_m) / 16384 := by",
        "    clear * - hp1_eq",
        f"    have hsp : word ({_lit_list(p1_lits)}.map (litB s)) = word ({_lit_list(p1_lits[0:14])}.map (litB s)) + 16384 * word ({_lit_list(q_lits)}.map (litB s)) := word_map_append s {_lit_list(p1_lits[0:14])} {_lit_list(q_lits)}",
        f"    have hlo : word ({_lit_list(p1_lits[0:14])}.map (litB s)) < 16384 := word_map_lt s {_lit_list(p1_lits[0:14])}",
        "    omega",
    ])
    q_exprs = {
        "q0": "(((t0Tab a - pd1_m) / 16384) % 32)",
        "q1": "((((t0Tab a - pd1_m) / 16384) / 32) % 32)",
        "q2": "(((t0Tab a - pd1_m) / 16384) / 1024)",
    }
    out.extend(_emit_chunk_split_proof("hq_sp_0", q_lits, [(0, q_lits[0:5], False), (5, q_lits[5:10], False), (10, q_lits[10:15], False)]))
    for qi, (lo, hi, qn) in enumerate([(0, 5, "q0"), (5, 10, "q1"), (10, 15, "q2")]):
        ql = q_lits[lo:hi]
        out.extend([
            f"  have h{qn}_eq : word ({_lit_list(ql)}.map (litB s)) = {q_exprs[qn]} := by",
            "    clear * - hq_eq hq_sp_0 ht0_le",
            f"    have h0 := word_lt ({_lit_list(q_lits[0:5])}.map (litB s)); have h1 := word_lt ({_lit_list(q_lits[5:10])}.map (litB s)); have h2 := word_lt ({_lit_list(q_lits[10:15])}.map (litB s))",
            "    simp only [List.length_map, List.length_cons, List.length_nil] at h0 h1 h2; omega",
        ])

    c_exprs = {"c0": "(c_in % 16)", "c1": "(c_in / 16)"}
    for mn, mod, ae, be, ow, wa, wb, rsh in meta["tail_mults"]:
        ci, in_l, out_l, *_ = refs["mult_cones"][mn]
        al, bl = ext.net_lits(ae), ext.net_lits(be)
        rhs = f"(({q_exprs[ae]}) * ({c_exprs[be]})) / {1<<rsh}" if rsh > 0 else f"({q_exprs[ae]}) * ({c_exprs[be]})"
        out.extend([
            f"  have h_{mn}_eq : word ({_lit_list(out_l)}.map (litB s)) = {rhs} := by",
            f"    clear * - hc{ci} h{ae}_eq h{be}_eq",
            f"    have hbe' : word ({_lit_list(bl)}.map (litB s)) = {c_exprs[be]} := by simpa [inputLits] using h{be}_eq",
            f"    have hin : word ({_lit_list(in_l)}.map (litB s)) = word ({_lit_list(al)}.map (litB s)) + {1<<wa} * word ({_lit_list(bl)}.map (litB s)) := word_map_append s {_lit_list(al)} {_lit_list(bl)}",
            f"    have hlt : word ({_lit_list(al)}.map (litB s)) < {1<<wa} := word_map_lt s {_lit_list(al)}",
            f"    rw [hin, mod_add_mul_of_lt hlt, div_add_mul_of_lt hlt, h{ae}_eq, hbe'] at hc{ci}; exact hc{ci}",
        ])

    t_lits_all = [cl.net_lits_pad(ext, f"T{k}", 17) for k in range(4)]
    for ti, (tn, parts) in enumerate([
        ("T0", [("tl10", 0), ("tl21", 8)]),
        ("T1", [("tl00", 0), ("tl11", 3)]),
        ("T2", [("tl20", 4)]),
        ("T3", [("tl01", 0)]),
    ]):
        out.extend(_emit_packed_word_eq(f"h_{tn}_eq", t_lits_all[ti], parts))

    tail_m_expr = (
        f"(({q_exprs['q0']} * {c_exprs['c0']}) / 64 + ({q_exprs['q0']} * {c_exprs['c1']}) / 4 + ({q_exprs['q1']} * {c_exprs['c0']}) / 2"
        f" + 8 * ({q_exprs['q1']} * {c_exprs['c1']}) + 16 * ({q_exprs['q2']} * {c_exprs['c0']}) + 256 * ({q_exprs['q2']} * {c_exprs['c1']}))"
    )
    out.append(f"  set tail_m := {tail_m_expr} with htail_m_def")
    out.append("  have hT_sum : " + " + ".join(f"word ({_lit_list(t_lits_all[k])}.map (litB s))" for k in range(4)) + " = tail_m := by")
    out.append("    clear * - htail_m_def " + " ".join(f"h_T{k}_eq" for k in range(4)) + " " + " ".join(f"h_{m[0]}_eq" for m in meta["tail_mults"]))
    out.append("    omega")
    out.append("  have htail_lt : tail_m < 131072 := hbounds.2.2.1")

    tail_csas = [st for st in meta["csas"] if st["step_name"].startswith("t_l")]
    for st in tail_csas:
        out.append(csa_calls[st["step_name"]])
        sn = st["step_name"]
        cr_l = cl.net_lits_pad(ext, st["c_raw"], 16)
        c2_l = cl.net_lits_pad(ext, st["c2"], 17)
        out.append(f"  have h_{sn}_c2 : word ({_lit_list(c2_l)}.map (litB s)) = 2 * word ({_lit_list(cr_l)}.map (litB s)) := word_cons_zero s hs0 {_lit_list(cr_l)}")

    t_prev: list[str] = []
    for st in tail_csas:
        sn = st["step_name"]
        s_l = cl.net_lits_pad(ext, st["s"], 17)
        c2_l = cl.net_lits_pad(ext, st["c2"], 17)
        a_l = cl.net_lits_pad(ext, st["a"], 17)
        b_l = cl.net_lits_pad(ext, st["b"], 17)
        c_l = cl.net_lits_pad(ext, st["c"], 17)
        out.append(
            f"  have h_{sn}_eq : word ({_lit_list(s_l)}.map (litB s)) + word ({_lit_list(c2_l)}.map (litB s)) = "
            f"word ({_lit_list(a_l)}.map (litB s)) + word ({_lit_list(b_l)}.map (litB s)) + word ({_lit_list(c_l)}.map (litB s)) := by"
        )
        out.append(f"    clear * - h_{sn}_raw h_{sn}_c2 hT_sum htail_lt {' '.join(t_prev)}")
        out.append(f"    have hlt : word ({_lit_list(a_l)}.map (litB s)) + word ({_lit_list(b_l)}.map (litB s)) + word ({_lit_list(c_l)}.map (litB s)) < 2 ^ 17 := by omega")
        out.append(f"    have hno := csa_no_overflow (W := 17) h_{sn}_raw hlt (by decide)")
        out.append(f"    rw [h_{sn}_c2]; exact hno")
        t_prev.append(f"h_{sn}_eq")

    ts2_l = cl.net_lits_pad(ext, "t_l2_S", 17)
    tc2_l = cl.net_lits_pad(ext, "t_l2_C2", 17)
    out.append(f"  have h_ts_tc2 : word ({_lit_list(ts2_l)}.map (litB s)) + word ({_lit_list(tc2_l)}.map (litB s)) = tail_m := by clear * - hT_sum {' '.join(t_prev)}; omega")

    y_sub_st = [st for st in meta["csas"] if st["step_name"] == "y_sub"][0]
    out.append(csa_calls[y_sub_st["step_name"]])
    out.append(adder_calls["y_add"])

    ycr_l = cl.net_lits_pad(ext, "y_sub_Craw", 28, fill_lit=1)
    yc2_l = cl.net_lits_pad(ext, "y_sub_C2", 29, fill_lit=1)
    ts29_l = cl.net_lits_pad(ext, "ts29", 29)
    tc29_l = cl.net_lits_pad(ext, "tc29", 29)
    out.extend(_emit_packed_word_eq("h_ts29", ts29_l, [("t_l2_S", 0)]))
    out.extend(_emit_packed_word_eq("h_tc29", tc29_l, [("t_l2_C2", 0)]))
    out.extend([
        f"  have h_yc2 : word ({_lit_list(yc2_l)}.map (litB s)) = 1 + 2 * word ({_lit_list(ycr_l)}.map (litB s)) := word_cons_one s hs0 {_lit_list(ycr_l)}",
        f"  have hy_fin : word ({_lit_list(y_lits)}.map (litB s)) = ((t0Tab a - pd1_m) - tail_m) / 16 := by",
        "    clear * - h_y_add_eq h_y_sub_raw h_ts29 h_tc29 h_yc2 h_ts_tc2 hp1_eq ht0_le hbounds hpd1_m_def htail_m_def",
        "    rw [h_ts29, h_tc29] at h_y_sub_raw",
        f"    have hA : word ({_lit_list(p1_lits)}.map (litB s)) < 2 ^ 29 := by omega",
        f"    have hB : word ({_lit_list(ts2_l)}.map (litB s)) < 2 ^ 29 := by omega",
        f"    have hC : word ({_lit_list(tc2_l)}.map (litB s)) < 2 ^ 29 := by omega",
        f"    have hle : word ({_lit_list(ts2_l)}.map (litB s)) + word ({_lit_list(tc2_l)}.map (litB s)) ≤ word ({_lit_list(p1_lits)}.map (litB s)) := by omega",
        f"    have ha28 := bit_le_one (litB s {p1_lits[28]})",
        f"    have hb28 := bit_le_one (litB s {ts29_l[28]})",
        f"    have hc28 := bit_le_one (litB s {tc29_l[28]})",
        f"    have hct : ({_bit_expr(p1_lits[28])} + (1 - {_bit_expr(ts29_l[28])}) + (1 - {_bit_expr(tc29_l[28])})) / 2 ≤ 1 := by omega",
        f"    have hmod := invbc_mod_sub (W := 29) h_y_sub_raw (by decide) hA hB hC hle hct",
        "    have h2p : (2 ^ 29 : Nat) = 536870912 := by decide",
        "    rw [h2p] at hmod; rw [h_y_add_eq, h_yc2, hmod]; omega",
        "  rw [hcirc_x]",
        "  exact hy_fin",
        "",
    ])

    return "\n".join(out) + "\n" + _extract_real_analysis_part2()


def run_exp24_csa(
    build_dir: Path = Path("/dev/shm/vmh_kt1_exp24_csa"),
    *,
    stub_only: bool = False,
    reuse_synth: bool = False,
) -> dict[str, Any]:
    build_dir.mkdir(parents=True, exist_ok=True)
    t0_tab, d1_tab = pe.compute_exp24_tables()

    v_src, meta = generate_exp24_csa_verilog(t0_tab, d1_tab)
    v_path = build_dir / "exp24_csa.v"
    v_flat_csa = build_dir / "exp24_csa_flat.v"
    if not reuse_synth or not (build_dir / "exp24_csa.aag").exists():
        v_path.write_text(v_src)
        flat_csa_src = v_src.replace("(* keep_hierarchy *)", "").replace("module exp24_csa", "module exp24_csa_flat")
        v_flat_csa.write_text(flat_csa_src)
        sres = ac.synthesize_to_flat_aig(v_path, "exp24_csa", build_dir, "exp24_csa", flatten_synth=False)
        sres_fc = ac.synthesize_to_flat_aig(v_flat_csa, "exp24_csa_flat", build_dir, "exp24_csa_flat", flatten_synth=True)
        ppa_struct = sp.evaluate_netlist_ppa(sres.mapped_v, "exp24_csa", build_dir, name="exp24_csa").to_dict()
        ppa_flat_csa = sp.evaluate_netlist_ppa(sres_fc.mapped_v, "exp24_csa_flat", build_dir, name="exp24_csa_flat").to_dict()
        aag_path, aig_json = sres.aag_path, sres.aig_json_path
        synth_s = {"cells": sres.num_cells, "area_um2": sres.chip_area_um2, "aig_ands": sres.aig_header[4]}
        synth_fc = {"cells": sres_fc.num_cells, "area_um2": sres_fc.chip_area_um2, "aig_ands": sres_fc.aig_header[4]}
    else:
        aag_path, aig_json = build_dir / "exp24_csa.aag", build_dir / "exp24_csa.aig.json"
        cs, areas = ac.parse_yosys_stat((build_dir / "exp24_csa.stat").read_text())
        cfc, areafc = ac.parse_yosys_stat((build_dir / "exp24_csa_flat.stat").read_text())
        hs = [int(z) for z in aag_path.read_text().splitlines()[0].split()[1:]]
        hfc = [int(z) for z in (build_dir / "exp24_csa_flat.aag").read_text().splitlines()[0].split()[1:]]
        synth_s = {"cells": cs, "area_um2": areas, "aig_ands": hs[4]}
        synth_fc = {"cells": cfc, "area_um2": areafc, "aig_ands": hfc[4]}
        ppa_struct = sp.parse_openroad_report((build_dir / "exp24_csa.openroad.log").read_text())
        ppa_flat_csa = sp.parse_openroad_report((build_dir / "exp24_csa_flat.openroad.log").read_text())

    ext = ac.FlatAigConeExtractor(aag_path, aig_json, "exp24_csa")
    cones, refs = _extract_and_build_cones(ext, t0_tab, d1_tab, meta)
    max_k = max(len(c["in_lits"]) for c in cones)
    print(f"[exp24_csa] Extracted & Python-verified {len(cones)} cones (max k={max_k})", flush=True)
    print(f"[exp24_csa] Struct: synth={synth_s['area_um2']:.2f} um^2, PnR area={ppa_struct['pnr_area_um2']:.2f} um^2, PnR delay={ppa_struct['pnr_delay_ns']:.4f} ns", flush=True)
    print(f"[exp24_csa] FlatCSA: synth={synth_fc['area_um2']:.2f} um^2, PnR area={ppa_flat_csa['pnr_area_um2']:.2f} um^2, PnR delay={ppa_flat_csa['pnr_delay_ns']:.4f} ns", flush=True)

    full_lean = generate_exp24_csa_lean(aag_path.name, ext, t0_tab, d1_tab, meta, cones, refs, stub_cones=stub_only)

    lean_bin, _ = ac.find_lean()
    env = ac.lean_env(build_dir)
    aig_olean = build_dir / "AigCore.olean"
    src_olean = Path("/dev/shm/vmh_exp24/AigCore.olean")
    if not aig_olean.exists():
        if src_olean.exists():
            aig_olean.write_bytes(src_olean.read_bytes())
        else:
            subprocess.run(
                [lean_bin, "-o", str(aig_olean), str(ac.ROOT / "experiments/verified_math_hw/lean/AigCore.lean")],
                env=env, check=True,
            )

    lean_name = "StubExp24Csa.lean" if stub_only else "Exp24CsaProof.lean"
    lean_path = build_dir / lean_name
    lean_path.write_text(full_lean)
    olean_path = build_dir / lean_name.replace(".lean", ".olean")

    t0_s = time.time()
    p = subprocess.run([lean_bin, "-R", str(build_dir), "-o", str(olean_path), str(lean_path)], cwd=str(build_dir), env=env, capture_output=True, text=True)
    dt_lean = round(time.time() - t0_s, 2)
    if p.returncode != 0:
        print(p.stdout[-2500:])
        print(p.stderr[-2500:])
        raise RuntimeError(f"Lean failed on {lean_name} (rc={p.returncode})")
    print(f"[exp24_csa] {lean_name} PASSED in {dt_lean}s!\n{p.stdout.strip()}", flush=True)

    if stub_only:
        return {"stub_ok": True, "stub_time_s": dt_lean, "num_cones": len(cones), "max_k": max_k}

    # 3 planted gate-level fault negative controls
    aag_lines = aag_path.read_text().splitlines()
    hdr = aag_lines[0].split()
    ni, no, na = int(hdr[2]), int(hdr[4]), int(hdr[5])

    bad1 = list(aag_lines)
    g_idx = 1 + ni + no + (na // 2)
    a_g, b_g, c_g = [int(z) for z in bad1[g_idx].split()]
    bad1[g_idx] = f"{a_g} {b_g ^ 1} {c_g}"
    (build_dir / "exp24_csa_bad_gate.aag").write_text("\n".join(bad1) + "\n")

    bad2 = list(aag_lines)
    i0_l = next(i for i, l in enumerate(bad2) if l.startswith("i0 "))
    i1_l = next(i for i, l in enumerate(bad2) if l.startswith("i1 "))
    bad2[i0_l], bad2[i1_l] = "i0 " + bad2[i1_l].split(" ", 1)[1], "i1 " + bad2[i0_l].split(" ", 1)[1]
    (build_dir / "exp24_csa_bad_port.aag").write_text("\n".join(bad2) + "\n")

    bad3 = list(aag_lines)
    o_idx = 1 + ni + 12
    bad3[o_idx] = str(int(bad3[o_idx]) ^ 1)
    (build_dir / "exp24_csa_bad_out.aag").write_text("\n".join(bad3) + "\n")

    neg_lean = build_dir / "NegExp24Csa.lean"
    neg_lean.write_text(
        "import Exp24CsaProof\n"
        "open VerifiedMathHW VerifiedMathHW.Exp24Csa\n\n"
        'def badGate : String := include_str "exp24_csa_bad_gate.aag"\n'
        'def badPort : String := include_str "exp24_csa_bad_port.aag"\n'
        'def badOut  : String := include_str "exp24_csa_bad_out.aag"\n\n'
        "set_option maxHeartbeats 0 in\n"
        "theorem reject_bad_gate : checkCircuitCones VerifiedMathHW.Exp24Csa.dep badGate 24 25 wantSymsExp24Csa wantOutsExp24Csa exp24CsaCones = false := by decide +kernel\n"
        "set_option maxHeartbeats 0 in\n"
        "theorem reject_bad_port : checkCircuitCones VerifiedMathHW.Exp24Csa.dep badPort 24 25 wantSymsExp24Csa wantOutsExp24Csa exp24CsaCones = false := by decide +kernel\n"
        "set_option maxHeartbeats 0 in\n"
        "theorem reject_bad_out  : checkCircuitCones VerifiedMathHW.Exp24Csa.dep badOut  24 25 wantSymsExp24Csa wantOutsExp24Csa exp24CsaCones = false := by decide +kernel\n"
        "#print axioms reject_bad_gate\n"
        "#print axioms reject_bad_port\n"
        "#print axioms reject_bad_out\n"
    )
    t0_n = time.time()
    pn = subprocess.run([lean_bin, "-R", str(build_dir), "-o", str(build_dir / "NegExp24Csa.olean"), str(neg_lean)], cwd=str(build_dir), env=env, capture_output=True, text=True)
    dt_neg = round(time.time() - t0_n, 2)
    if pn.returncode != 0:
        raise RuntimeError(f"NegExp24Csa failed:\n{pn.stdout}\n{pn.stderr}")
    print(f"[exp24_csa] 3/3 planted faults rejected in {dt_neg}s!\n{pn.stdout.strip()}", flush=True)

    res = {
        "circuit": "exp24_csa",
        "num_cones": len(cones),
        "max_k": max_k,
        "lean_time_s": dt_lean,
        "neg_time_s": dt_neg,
        "axioms_stdout": p.stdout.strip(),
        "neg_stdout": pn.stdout.strip(),
        "struct_synth": synth_s,
        "struct_ppa": ppa_struct,
        "flat_csa_synth": synth_fc,
        "flat_csa_ppa": ppa_flat_csa,
    }
    (build_dir / "result.json").write_text(json.dumps(res, indent=2) + "\n")
    return res


if __name__ == "__main__":
    stub = "--stub" in sys.argv
    reuse = "--reuse-synth" in sys.argv
    run_exp24_csa(stub_only=stub, reuse_synth=reuse)
