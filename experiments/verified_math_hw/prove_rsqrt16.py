"""KT-1 Benchmark 3: 16-bit `rsqrt(m) = 1 / sqrt(m)` on normalized mantissa `m in [1, 4)`
(`x = {e0, frac[14:0]}`, 2^16 = 65,536 inputs -> U1.16, faithful rounding `<= 1.0 ULP = 2^-16`).

Evaluates 3 fair arms on real IHP SG13G2 130 nm silicon (Yosys + OpenSTA + OpenROAD P&R):
  1. `rsqrt16_unpruned_flat`:  256-seg PWL, full 10x8 mult + rounding adders (`flatten_synth=True`)
  2. `rsqrt16_pruned_struct`:  256-seg PWL, dropped 4x4 low limb + CSA + Carry-Select CLA (`k <= 10`),
                               formally proved end-to-end in Lean 4.19.0 against `1 / Real.sqrt`
  3. `rsqrt16_pruned_flat`:    exact same pruned math flattened by ABC (`flatten_synth=True`)

Formal theorem (strictly `[propext, Classical.choice, Quot.sound]`, zero `native_decide`/`ofReduceBool`,
plus 3/3 planted gate-level faults rejected):

    ∀ x < 2^16, |(circuit aagRsqrt16 x : ℝ) / 2^16 - 1 / Real.sqrt (rsqrtInput x)| ≤ 1 / 2^16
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


def compute_rsqrt16_tables() -> tuple[list[int], list[int], list[int], list[int]]:
    """Return `(c0_unpruned, c1_unpruned, c0_pruned, c1_pruned)` for 256-seg PWL on `[1, 4)`."""
    getcontext().prec = 80
    step = Decimal(1) / Decimal(128)
    scale_v = Decimal(1 << 18)  # g = 2 guard bits -> U1.18
    c0_u, c1_u, c0_p, c1_p = [], [], [], []
    for s in range(256):
        e0 = s >> 7
        sf = s & 127
        mult = Decimal(2) if e0 else Decimal(1)
        m0 = (Decimal(1) + Decimal(sf) * step) * mult
        m1 = (Decimal(1) + Decimal(sf + 1) * step) * mult
        mm = (Decimal(1) + (Decimal(sf) + Decimal("0.5")) * step) * mult
        f0, f1, fm = Decimal(1) / m0.sqrt(), Decimal(1) / m1.sqrt(), Decimal(1) / mm.sqrt()
        sag = (f0 + f1) / Decimal(2) - fm
        c0_u.append(int(((f0 - sag / Decimal(2)) * scale_v).to_integral_value()))
        c1_val = int(((f0 - f1) * scale_v).to_integral_value())
        c1_u.append(c1_val)
        # Pruned: absorbs +2 (for >>2 rounding) and -1.00 (centering dropped 4x4 limb + floor -> 0.930 ULP max)
        c0_p.append(int(((f0 - sag / Decimal(2)) * scale_v + Decimal("2") - Decimal("1.00")).to_integral_value()))
        c1_p.append(c1_val)
    return c0_u, c1_u, c0_p, c1_p


def rsqrt16_pruned_model(x: int, c0_p: list[int], c1_p: list[int]) -> int:
    s = x >> 8
    dx = x & 0xFF
    c1 = c1_p[s]
    c1_hi, c1_lo = c1 >> 4, c1 & 15
    dx_hi, dx_lo = dx >> 4, dx & 15
    term = c1_hi * dx_hi + ((c1_hi * dx_lo + c1_lo * dx_hi) >> 4)
    return (c0_p[s] - term) >> 2


def rsqrt16_unpruned_model(x: int, c0_u: list[int], c1_u: list[int]) -> int:
    s = x >> 8
    dx = x & 0xFF
    return ((c0_u[s] - ((c1_u[s] * dx + 128) >> 8)) + 2) >> 2


def _emit_rom(name: str, aw: int, dw: int, tab: list[int], kh: bool) -> str:
    attr = "(* keep_hierarchy *) " if kh else ""
    ls = [f"{attr}module {name}(input wire [{aw-1}:0] a, output reg [{dw-1}:0] y);", "  always @(*) begin", "    case (a)"]
    for i, v in enumerate(tab):
        ls.append(f"      {aw}'d{i}: y = {dw}'d{v};")
    ls.extend([f"      default: y = {dw}'d0;", "    endcase", "  end", "endmodule\n"])
    return "\n".join(ls)


def generate_rsqrt16_verilogs(
    c0_u: list[int], c1_u: list[int], c0_p: list[int], c1_p: list[int]
) -> tuple[str, str, str, dict[str, Any]]:
    """Return `(unpruned_flat_v, pruned_struct_v, pruned_flat_v, meta)`."""
    u_src = (
        _emit_rom("rsq_u_c0", 8, 18, c0_u, False)
        + _emit_rom("rsq_u_c1", 8, 10, c1_u, False)
        + "module rsqrt16_unpruned_flat(input wire [15:0] x, output wire [16:0] y);\n"
        "  wire [17:0] c0; wire [9:0] c1;\n"
        "  rsq_u_c0 u0(.a(x[15:8]), .y(c0)); rsq_u_c1 u1(.a(x[15:8]), .y(c1));\n"
        "  wire [17:0] prod = c1 * x[7:0] + 18'd128;\n"
        "  wire [18:0] val = {1'b0, c0} - {9'd0, prod[17:8]};\n"
        "  wire [18:0] rnd = val + 19'd2;\n"
        "  assign y = rnd[18:2];\n"
        "endmodule\n"
    )

    p_lines = [
        _emit_rom("rsq_p_c0", 8, 19, c0_p, True),
        _emit_rom("rsq_p_c1", 8, 10, c1_p, True),
        "(* keep_hierarchy *) module mul_6x4 (input wire [5:0] a, input wire [3:0] b, output wire [9:0] p); assign p = a * b; endmodule\n",
        "(* keep_hierarchy *) module mul_4x4 (input wire [3:0] a, input wire [3:0] b, output wire [7:0] p); assign p = a * b; endmodule\n",
        ca.emit_csa_primitives_verilog(),
    ]
    top = [
        "module rsqrt16_pruned_struct(input wire [15:0] x, output wire [16:0] y);",
        "  wire [18:0] c0; wire [9:0] c1;",
        "  rsq_p_c0 u_c0(.a(x[15:8]), .y(c0));",
        "  rsq_p_c1 u_c1(.a(x[15:8]), .y(c1));",
        "  wire [5:0] c1_hi = c1[9:4];",
        "  wire [3:0] c1_lo = c1[3:0];",
        "  wire [3:0] dx_hi = x[7:4];",
        "  wire [3:0] dx_lo = x[3:0];",
        "  wire [9:0] p_hh, p_hl;",
        "  wire [7:0] p_lh;",
        "  mul_6x4 u_hh(.a(c1_hi), .b(dx_hi), .p(p_hh));",
        "  mul_6x4 u_hl(.a(c1_hi), .b(dx_lo), .p(p_hl));",
        "  mul_4x4 u_lh(.a(c1_lo), .b(dx_hi), .p(p_lh));",
        "  wire c_low4;",
        "  add4_cout0 u_clow(.a(p_hl[3:0]), .b(p_lh[3:0]), .cout(c_low4));",
        "  wire [10:0] T0 = {1'b0, p_hh};",
        "  wire [10:0] T1 = {5'd0, p_hl[9:4]};",
        "  wire [10:0] T2 = {7'd0, p_lh[7:4]};",
        "  wire [10:0] T3 = {10'd0, c_low4};",
    ]
    mcsas: list[dict[str, Any]] = []
    madds: dict[str, Any] = {}
    ts1, tc1 = ca.emit_csa_step(top, mcsas, "rt1", ca.CsaWord("T0", 11, 0, 10), ca.CsaWord("T1", 11, 0, 6), ca.CsaWord("T2", 11, 0, 4), 11)
    ts2, tc2 = ca.emit_csa_step(top, mcsas, "rt2", ts1, tc1, ca.CsaWord("T3", 11, 0, 1), 11)
    top.append(f"  wire [18:0] ts19 = {{8'd0, {ts2.name}}};")
    top.append(f"  wire [18:0] tc19 = {{8'd0, {tc2.name}}};")
    ys, yc2 = ca.emit_csa_step(top, mcsas, "rsub", ca.CsaWord("c0", 19, 0, 19), ca.CsaWord("ts19", 19, 0, 11), ca.CsaWord("tc19", 19, 0, 11), 19, inv_bc=True)
    ysum = ca.emit_carry_select_adder(top, madds, "radd", ys.name, yc2.name, 19, cin=1, drop_lo_bits=2, drop_top_carry=True)
    top.append(f"  assign y = {ysum};")
    top.append("endmodule\n")

    p_src = "\n".join(p_lines + top)
    pf_src = p_src.replace("(* keep_hierarchy *)", "").replace("module rsqrt16_pruned_struct", "module rsqrt16_pruned_flat")
    meta = {"csas": mcsas, "adders": madds, "ysum": ysum}
    return u_src, p_src, pf_src, meta


def _lit_list(lits: list[int]) -> str:
    return "[" + ", ".join(str(x) for x in lits) + "]"


def _bit_expr(lit: int) -> str:
    return f"(bif litB s {lit} then 1 else 0)"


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


def _extract_cones_rsqrt16(
    ext: ac.FlatAigConeExtractor, c0_p: list[int], c1_p: list[int], meta: dict[str, Any]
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

    x_lits = ext.net_lits("x")
    s_lits = x_lits[8:16]
    c0_lits = ext.net_lits("c0")
    c1_lits = ext.net_lits("c1")
    refs: dict[str, Any] = {}
    refs["c0_cone"] = add_cone("rom_c0", s_lits, c0_lits, lambda v: c0_p[v], "c0Tab")
    refs["c1_cone"] = add_cone("rom_c1", s_lits, c1_lits, lambda v: c1_p[v], "c1Tab")

    c1_hi = c1_lits[4:10]
    c1_lo = c1_lits[0:4]
    dx_hi = x_lits[4:8]
    dx_lo = x_lits[0:4]
    p_hh = ext.net_lits("p_hh")
    p_hl = ext.net_lits("p_hl")
    p_lh = ext.net_lits("p_lh")
    refs["hh_cone"] = add_cone("m_hh", c1_hi + dx_hi, p_hh, lambda v: (v & 63) * (v >> 6), "(fun v => (v % 64) * (v / 64))")
    refs["hl_cone"] = add_cone("m_hl", c1_hi + dx_lo, p_hl, lambda v: (v & 63) * (v >> 6), "(fun v => (v % 64) * (v / 64))")
    refs["lh_cone"] = add_cone("m_lh", c1_lo + dx_hi, p_lh, lambda v: (v & 15) * (v >> 4), "(fun v => (v % 16) * (v / 16))")

    c_low4 = ext.net_lits("c_low4")
    v2p: dict[int, int] = {}
    inu: list[int] = []
    am = cl.emit_generic_cone_in_map(p_hl[0:4], v2p, inu)
    bm = cl.emit_generic_cone_in_map(p_lh[0:4], v2p, inu)
    refs["clow_cone"] = (
        add_cone(
            "clow4", inu, c_low4,
            lambda inp, am=am, bm=bm: (cl.eval_omap_py(am, inp) + cl.eval_omap_py(bm, inp)) >> 4,
            f"(fun v => (({cl.omap_to_lean(am)}) + ({cl.omap_to_lean(bm)})) / 16)",
        ),
        inu, c_low4, am, bm,
    )

    for st in meta["csas"]:
        cl.register_csa_step_cones(ext, add_cone, st)

    # Register CLA adder `radd`
    aname = "radd"
    ameta = meta["adders"][aname]
    w = ameta["width"]
    a_l = cl.net_lits_pad(ext, f"{aname}_a", w, fill_lit=0)
    b_l = cl.net_lits_pad(ext, f"{aname}_b", w, fill_lit=1)
    cin = ameta["cin"]
    b0_sw = ameta["blocks"][0][1]
    bc1_l = ext.net_lits(f"{aname}_bc1")
    v2p0: dict[int, int] = {}
    inu0: list[int] = []
    am0 = cl.emit_generic_cone_in_map(a_l[0:b0_sw], v2p0, inu0)
    bm0 = cl.emit_generic_cone_in_map(b_l[0:b0_sw], v2p0, inu0)
    ameta["b0_cone"] = (
        add_cone(
            f"{aname}_b0", inu0, bc1_l,
            lambda inp, am=am0, bm=bm0, cin=cin, sw=b0_sw: (cl.eval_omap_py(am, inp) + cl.eval_omap_py(bm, inp) + cin) >> sw,
            f"(fun v => (({cl.omap_to_lean(am0)}) + ({cl.omap_to_lean(bm0)}) + {cin}) / {1<<b0_sw})",
        ),
        inu0, None, bc1_l, am0, bm0,
    )
    for db in ameta["dual_blocks"]:
        boff, bsw, bn = db["off"], db["sw"], db["bn"]
        v2pd: dict[int, int] = {}
        inud: list[int] = []
        amd = cl.emit_generic_cone_in_map(a_l[boff : boff + bsw], v2pd, inud)
        bmd = cl.emit_generic_cone_in_map(b_l[boff : boff + bsw], v2pd, inud)
        s0d, c0d = ext.net_lits(f"{bn}_s0"), ext.net_lits(f"{bn}_c0")
        s1d, c1d = ext.net_lits(f"{bn}_s1"), ext.net_lits(f"{bn}_c1")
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
            cur = cl.eval_omap_py(cinm, inp); r = 0
            for j in range(g):
                cur = cl.eval_omap_py(c1ms[j], inp) if cur else cl.eval_omap_py(c0ms[j], inp)
                r |= cur << j
            return r
        lets = [f"let c_in := {cl.omap_to_lean(cinm)}"]
        prev = "c_in"; terms = []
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
    return cones, refs


def generate_rsqrt16_lean(
    aag_filename: str,
    ext: ac.FlatAigConeExtractor,
    c0_p: list[int],
    c1_p: list[int],
    meta: dict[str, Any],
    cones: list[dict[str, Any]],
    refs: dict[str, Any],
    *,
    stub_cones: bool = False,
) -> str:
    syms = [f"i{i} x[{i}]" for i in range(16)] + [f"o{i} y[{i}]" for i in range(17)]
    y_lits = ext.net_lits("y")
    c0_lits = ext.net_lits("c0")
    c1_lits = ext.net_lits("c1")
    p_hh = ext.net_lits("p_hh")
    p_hl = ext.net_lits("p_hl")
    p_lh = ext.net_lits("p_lh")
    ysum_lits = ext.net_lits(meta["ysum"])
    dep = max(1, (ext.aag.ni + 1 + ext.aag.na).bit_length())

    out: list[str] = [
        "import AigCore",
        "import Mathlib.Data.Real.Sqrt",
        "import Mathlib.Tactic.Linarith",
        "",
        "namespace VerifiedMathHW.Rsqrt16",
        "open VerifiedMathHW",
        "",
        f'def aagRsqrt16 : String := include_str "{aag_filename}"',
        f"def wantSymsRsqrt16 : List (List Nat) := {cl.syms_to_lean_ascii(syms)}",
        f"def wantOutsRsqrt16 : List Nat := {_lit_list(y_lits)}",
        f"def c0List : List Nat := [{', '.join(str(v) for v in c0_p)}]",
        f"def c1List : List Nat := [{', '.join(str(v) for v in c1_p)}]",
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
    out.append("def rsqrt16Cones : List (List Nat × List Nat × List Nat × (Nat → Nat)) := [")
    for i, c in enumerate(cones):
        idx = c["idx"]
        out.append(f"  (c{idx}_in, c{idx}_out, c{idx}_gvs, c{idx}_spec){',' if i < len(cones)-1 else ''}")
    out.append("]")
    out.append(f"def dep : Nat := {dep}")
    out.append("")
    out.append("set_option maxHeartbeats 0 in")
    if stub_cones:
        out.append("theorem checkRsqrt16Cones : checkCircuitCones dep aagRsqrt16 16 17 wantSymsRsqrt16 wantOutsRsqrt16 rsqrt16Cones = true := sorry")
    else:
        out.append("theorem checkRsqrt16Cones : checkCircuitCones dep aagRsqrt16 16 17 wantSymsRsqrt16 wantOutsRsqrt16 rsqrt16Cones = true := by")
        out.append("  decide +kernel")
    out.append("")
    out.extend(cl.emit_csa_lean_helpers())

    out.extend([
        "def rsqrt16Model (x : Nat) : Nat :=",
        "  let s := x / 256",
        "  let dx := x % 256",
        "  let c1 := c1Tab s",
        "  let term := (c1 / 16) * (dx / 16) + ((c1 / 16) * (dx % 16) + (c1 % 16) * (dx / 16)) / 16",
        "  (c0Tab s - term) / 4",
        "",
        "def rsqrtNum (x : Nat) : Nat := (32768 + x % 32768) * (if x < 32768 then 1 else 2)",
        "noncomputable def rsqrtInput (x : Nat) : ℝ := (rsqrtNum x : ℝ) / 32768",
        "",
        "private lemma c0_bounds : ∀ s < 256, 130000 ≤ c0Tab s ∧ c0Tab s < 2 ^ 19 := by",
        "  have h : c0List.all (fun v => decide (130000 ≤ v ∧ v < 524288)) = true := by decide +kernel",
        "  have hlen : c0List.length = 256 := by decide +kernel",
        "  intro s hs; exact of_decide_eq_true (list_all_getD c0List h s (by omega))",
        "",
        "private lemma c1_bounds : ∀ s < 256, c1Tab s < 1024 := by",
        "  have h : c1List.all (fun v => decide (v < 1024)) = true := by decide +kernel",
        "  have hlen : c1List.length = 256 := by decide +kernel",
        "  intro s hs; exact of_decide_eq_true (list_all_getD c1List h s (by omega))",
        "",
    ])

    # Emit parallelizable top-level CSA/CLA lemmas BEFORE `rsqrt16_spec`!
    csa_calls: dict[str, str] = {}
    lem_cis: set[int] = set()
    for st in meta["csas"]:
        top_l, call_l, cis = pec._emit_csa_step_lemmas(st, ext)
        out.extend(top_l)
        csa_calls[st["step_name"]] = call_l
        lem_cis |= cis
    top_radd, call_radd, cis_radd = pec._emit_cla_adder_lemmas("radd", meta["adders"]["radd"], ext)
    out.extend(top_radd)
    lem_cis |= cis_radd

    out.extend([
        "set_option maxHeartbeats 0 in",
        "theorem rsqrt16_spec (x : Nat) (hx : x < 2 ^ 16) :",
        "    circuit aagRsqrt16 x = rsqrt16Model x := by",
        "  obtain ⟨c, ho, hni, houts, hcirc, hcones⟩ :=",
        "    checkCircuitCones_sound dep aagRsqrt16 16 17 wantSymsRsqrt16 wantOutsRsqrt16 rsqrt16Cones checkRsqrt16Cones",
        "  have hs0 : (c.wireVal x) 0 = false := wireVal_zero c ho x",
        "  have hcirc_x := hcirc x",
        "  set seg := x / 256",
        "  set dx := x % 256",
        "  have hseg_lt : seg < 256 := by omega",
        "  have hdx_lt : dx < 256 := by omega",
        "  have hdx0 : word ((inputLits 0 4).map (litB (c.wireVal x))) = dx % 16 := by rw [word_inputLits c ho 0 4 x (by omega)]; omega",
        "  have hdx1 : word ((inputLits 4 4).map (litB (c.wireVal x))) = dx / 16 := by rw [word_inputLits c ho 4 4 x (by omega)]; omega",
        "  have hseg : word ((inputLits 8 8).map (litB (c.wireVal x))) = seg := by rw [word_inputLits c ho 8 8 x (by omega)]; omega",
        "  have hall : ∀ a b g sp, (a, b, g, sp) ∈ rsqrt16Cones → word (b.map (litB (c.wireVal x))) = sp (word (a.map (litB (c.wireVal x)))) := fun a b g sp hm => hcones a b g sp hm x",
        "  generalize c.wireVal x = s at hs0 hcirc_x hdx0 hdx1 hseg hall",
        "  unfold rsqrt16Cones at hall",
    ])
    for i in range(len(cones)):
        out.append(f"  obtain ⟨hc{i}, hall⟩ := peel_cone hall")
        if i not in lem_cis:
            out.append(f"  dsimp only [c{i}_in, c{i}_out, c{i}_gvs, c{i}_spec] at hc{i}")
    out.append("  clear hall hcones")

    out.extend([
        f"  have hc0_eq : word ({_lit_list(c0_lits)}.map (litB s)) = c0Tab seg := by clear * - hc{refs['c0_cone']} hseg; simpa [inputLits] using hseg ▸ hc{refs['c0_cone']}",
        f"  have hc1_eq : word ({_lit_list(c1_lits)}.map (litB s)) = c1Tab seg := by clear * - hc{refs['c1_cone']} hseg; simpa [inputLits] using hseg ▸ hc{refs['c1_cone']}",
        "  have hc0_b := c0_bounds seg hseg_lt",
        "  have hc1_b := c1_bounds seg hseg_lt",
        "  have hc1_lo_eq : word (" + _lit_list(c1_lits[0:4]) + ".map (litB s)) = c1Tab seg % 16 := by",
        "    clear * - hc1_eq",
        f"    have hsp : word ({_lit_list(c1_lits)}.map (litB s)) = word ({_lit_list(c1_lits[0:4])}.map (litB s)) + 16 * word ({_lit_list(c1_lits[4:10])}.map (litB s)) := word_map_append s {_lit_list(c1_lits[0:4])} {_lit_list(c1_lits[4:10])}",
        f"    have hlo : word ({_lit_list(c1_lits[0:4])}.map (litB s)) < 16 := word_map_lt s {_lit_list(c1_lits[0:4])}",
        "    omega",
        "  have hc1_hi_eq : word (" + _lit_list(c1_lits[4:10]) + ".map (litB s)) = c1Tab seg / 16 := by",
        "    clear * - hc1_eq hc1_b",
        f"    have hsp : word ({_lit_list(c1_lits)}.map (litB s)) = word ({_lit_list(c1_lits[0:4])}.map (litB s)) + 16 * word ({_lit_list(c1_lits[4:10])}.map (litB s)) := word_map_append s {_lit_list(c1_lits[0:4])} {_lit_list(c1_lits[4:10])}",
        f"    have hlo : word ({_lit_list(c1_lits[0:4])}.map (litB s)) < 16 := word_map_lt s {_lit_list(c1_lits[0:4])}",
        "    omega",
        f"  have h_hh : word ({_lit_list(p_hh)}.map (litB s)) = (c1Tab seg / 16) * (dx / 16) := by",
        f"    clear * - hc{refs['hh_cone']} hc1_hi_eq hdx1",
        f"    have hd' : word ({_lit_list(ext.net_lits('x')[4:8])}.map (litB s)) = dx / 16 := by simpa [inputLits] using hdx1",
        f"    have hin : word ({_lit_list(c1_lits[4:10] + ext.net_lits('x')[4:8])}.map (litB s)) = word ({_lit_list(c1_lits[4:10])}.map (litB s)) + 64 * word ({_lit_list(ext.net_lits('x')[4:8])}.map (litB s)) := word_map_append s {_lit_list(c1_lits[4:10])} {_lit_list(ext.net_lits('x')[4:8])}",
        f"    have hlt : word ({_lit_list(c1_lits[4:10])}.map (litB s)) < 64 := word_map_lt s {_lit_list(c1_lits[4:10])}",
        f"    rw [hin, mod_add_mul_of_lt hlt, div_add_mul_of_lt hlt, hc1_hi_eq, hd'] at hc{refs['hh_cone']}; exact hc{refs['hh_cone']}",
        f"  have h_hl : word ({_lit_list(p_hl)}.map (litB s)) = (c1Tab seg / 16) * (dx % 16) := by",
        f"    clear * - hc{refs['hl_cone']} hc1_hi_eq hdx0",
        f"    have hd' : word ({_lit_list(ext.net_lits('x')[0:4])}.map (litB s)) = dx % 16 := by simpa [inputLits] using hdx0",
        f"    have hin : word ({_lit_list(c1_lits[4:10] + ext.net_lits('x')[0:4])}.map (litB s)) = word ({_lit_list(c1_lits[4:10])}.map (litB s)) + 64 * word ({_lit_list(ext.net_lits('x')[0:4])}.map (litB s)) := word_map_append s {_lit_list(c1_lits[4:10])} {_lit_list(ext.net_lits('x')[0:4])}",
        f"    have hlt : word ({_lit_list(c1_lits[4:10])}.map (litB s)) < 64 := word_map_lt s {_lit_list(c1_lits[4:10])}",
        f"    rw [hin, mod_add_mul_of_lt hlt, div_add_mul_of_lt hlt, hc1_hi_eq, hd'] at hc{refs['hl_cone']}; exact hc{refs['hl_cone']}",
        f"  have h_lh : word ({_lit_list(p_lh)}.map (litB s)) = (c1Tab seg % 16) * (dx / 16) := by",
        f"    clear * - hc{refs['lh_cone']} hc1_lo_eq hdx1",
        f"    have hd' : word ({_lit_list(ext.net_lits('x')[4:8])}.map (litB s)) = dx / 16 := by simpa [inputLits] using hdx1",
        f"    have hin : word ({_lit_list(c1_lits[0:4] + ext.net_lits('x')[4:8])}.map (litB s)) = word ({_lit_list(c1_lits[0:4])}.map (litB s)) + 16 * word ({_lit_list(ext.net_lits('x')[4:8])}.map (litB s)) := word_map_append s {_lit_list(c1_lits[0:4])} {_lit_list(ext.net_lits('x')[4:8])}",
        f"    have hlt : word ({_lit_list(c1_lits[0:4])}.map (litB s)) < 16 := word_map_lt s {_lit_list(c1_lits[0:4])}",
        f"    rw [hin, mod_add_mul_of_lt hlt, div_add_mul_of_lt hlt, hc1_lo_eq, hd'] at hc{refs['lh_cone']}; exact hc{refs['lh_cone']}",
    ])

    ci_cl, inu_cl, clow_l, am_cl, bm_cl = refs["clow_cone"]
    out.extend([
        f"  have h_clow : word ({_lit_list(clow_l)}.map (litB s)) = (word ({_lit_list(p_hl[0:4])}.map (litB s)) + word ({_lit_list(p_lh[0:4])}.map (litB s))) / 16 := by",
        f"    clear * - hs0 hc{ci_cl}",
    ])
    out.extend(["  " + l for l in cl.emit_word_from_omap_lean("ham", p_hl[0:4], am_cl, inu_cl)])
    out.extend(["  " + l for l in cl.emit_word_from_omap_lean("hbm", p_lh[0:4], bm_cl, inu_cl)])
    out.append(f"    rw [← ham, ← hbm] at hc{ci_cl}; exact hc{ci_cl}")

    # T0, T1, T2, T3 sum = term_m
    t_lits = [cl.net_lits_pad(ext, f"T{k}", 11) for k in range(4)]
    out.extend([
        f"  have h_T0 : word ({_lit_list(t_lits[0])}.map (litB s)) = word ({_lit_list(p_hh)}.map (litB s)) := word_append_zeros s hs0 {_lit_list(p_hh)} [0] rfl",
        f"  have h_T1 : word ({_lit_list(t_lits[1])}.map (litB s)) = word ({_lit_list(p_hl[4:10])}.map (litB s)) := word_append_zeros s hs0 {_lit_list(p_hl[4:10])} [0, 0, 0, 0, 0] rfl",
        f"  have h_T2 : word ({_lit_list(t_lits[2])}.map (litB s)) = word ({_lit_list(p_lh[4:8])}.map (litB s)) := word_append_zeros s hs0 {_lit_list(p_lh[4:8])} [0, 0, 0, 0, 0, 0, 0] rfl",
        f"  have h_T3 : word ({_lit_list(t_lits[3])}.map (litB s)) = word ({_lit_list(clow_l)}.map (litB s)) := word_append_zeros s hs0 {_lit_list(clow_l)} [0, 0, 0, 0, 0, 0, 0, 0, 0, 0] rfl",
        "  set term_m := (c1Tab seg / 16) * (dx / 16) + ((c1Tab seg / 16) * (dx % 16) + (c1Tab seg % 16) * (dx / 16)) / 16 with hterm_def",
        "  have hT_sum : " + " + ".join(f"word ({_lit_list(t_lits[k])}.map (litB s))" for k in range(4)) + " = term_m := by",
        "    clear * - hterm_def h_T0 h_T1 h_T2 h_T3 h_hh h_hl h_lh h_clow",
        f"    have hphl : word ({_lit_list(p_hl)}.map (litB s)) = word ({_lit_list(p_hl[0:4])}.map (litB s)) + 16 * word ({_lit_list(p_hl[4:10])}.map (litB s)) := word_map_append s {_lit_list(p_hl[0:4])} {_lit_list(p_hl[4:10])}",
        f"    have hplh : word ({_lit_list(p_lh)}.map (litB s)) = word ({_lit_list(p_lh[0:4])}.map (litB s)) + 16 * word ({_lit_list(p_lh[4:8])}.map (litB s)) := word_map_append s {_lit_list(p_lh[0:4])} {_lit_list(p_lh[4:8])}",
        f"    have hlo1 : word ({_lit_list(p_hl[0:4])}.map (litB s)) < 16 := word_map_lt s {_lit_list(p_hl[0:4])}",
        f"    have hlo2 : word ({_lit_list(p_lh[0:4])}.map (litB s)) < 16 := word_map_lt s {_lit_list(p_lh[0:4])}",
        "    omega",
        "  have hterm_lt : term_m < 2048 := by",
        "    clear * - hterm_def hc1_b hdx_lt",
        "    have h1 : (c1Tab seg / 16) * (dx / 16) ≤ 63 * 15 := Nat.mul_le_mul (by omega) (by omega)",
        "    have h2 : (c1Tab seg / 16) * (dx % 16) ≤ 63 * 15 := Nat.mul_le_mul (by omega) (by omega)",
        "    have h3 : (c1Tab seg % 16) * (dx / 16) ≤ 15 * 15 := Nat.mul_le_mul (by omega) (by omega)",
        "    omega",
    ])

    for st in meta["csas"]:
        out.append(csa_calls[st["step_name"]])
    out.append(call_radd)

    # Combine rt1, rt2 -> ts2 + tc2 = term_m, then rsub + radd -> ysum = c0 - term_m!
    for sn in ("rt1", "rt2"):
        st = [x for x in meta["csas"] if x["step_name"] == sn][0]
        cr_l = cl.net_lits_pad(ext, st["c_raw"], 10)
        c2_l = cl.net_lits_pad(ext, st["c2"], 11)
        out.append(f"  have h_{sn}_c2 : word ({_lit_list(c2_l)}.map (litB s)) = 2 * word ({_lit_list(cr_l)}.map (litB s)) := word_cons_zero s hs0 {_lit_list(cr_l)}")

    rt1_st = [x for x in meta["csas"] if x["step_name"] == "rt1"][0]
    rt2_st = [x for x in meta["csas"] if x["step_name"] == "rt2"][0]
    out.extend([
        f"  have h_rt1_eq : word ({_lit_list(cl.net_lits_pad(ext, rt1_st['s'], 11))}.map (litB s)) + word ({_lit_list(cl.net_lits_pad(ext, rt1_st['c2'], 11))}.map (litB s)) = word ({_lit_list(t_lits[0])}.map (litB s)) + word ({_lit_list(t_lits[1])}.map (litB s)) + word ({_lit_list(t_lits[2])}.map (litB s)) := by",
        "    clear * - h_rt1_raw h_rt1_c2 hT_sum hterm_lt",
        f"    have hlt : word ({_lit_list(t_lits[0])}.map (litB s)) + word ({_lit_list(t_lits[1])}.map (litB s)) + word ({_lit_list(t_lits[2])}.map (litB s)) < 2 ^ 11 := by omega",
        "    rw [h_rt1_c2]; exact csa_no_overflow (W := 11) h_rt1_raw hlt (by decide)",
        f"  have h_rt2_eq : word ({_lit_list(cl.net_lits_pad(ext, rt2_st['s'], 11))}.map (litB s)) + word ({_lit_list(cl.net_lits_pad(ext, rt2_st['c2'], 11))}.map (litB s)) = term_m := by",
        "    clear * - h_rt2_raw h_rt2_c2 h_rt1_eq hT_sum hterm_lt",
        f"    have hlt : word ({_lit_list(cl.net_lits_pad(ext, rt1_st['s'], 11))}.map (litB s)) + word ({_lit_list(cl.net_lits_pad(ext, rt1_st['c2'], 11))}.map (litB s)) + word ({_lit_list(t_lits[3])}.map (litB s)) < 2 ^ 11 := by omega",
        "    have hno := csa_no_overflow (W := 11) h_rt2_raw hlt (by decide)",
        "    rw [h_rt2_c2] at *; omega",
    ])

    ts19_l = cl.net_lits_pad(ext, "ts19", 19)
    tc19_l = cl.net_lits_pad(ext, "tc19", 19)
    ts2_l = cl.net_lits_pad(ext, rt2_st["s"], 11)
    tc2_l = cl.net_lits_pad(ext, rt2_st["c2"], 11)
    rcr_l = cl.net_lits_pad(ext, "rsub_Craw", 18, fill_lit=1)
    rc2_l = cl.net_lits_pad(ext, "rsub_C2", 19, fill_lit=1)
    out.extend([
        f"  have h_ts19 : word ({_lit_list(ts19_l)}.map (litB s)) = word ({_lit_list(ts2_l)}.map (litB s)) := word_append_zeros s hs0 {_lit_list(ts2_l)} [0, 0, 0, 0, 0, 0, 0, 0] rfl",
        f"  have h_tc19 : word ({_lit_list(tc19_l)}.map (litB s)) = word ({_lit_list(tc2_l)}.map (litB s)) := word_append_zeros s hs0 {_lit_list(tc2_l)} [0, 0, 0, 0, 0, 0, 0, 0] rfl",
        f"  have h_rc2 : word ({_lit_list(rc2_l)}.map (litB s)) = 1 + 2 * word ({_lit_list(rcr_l)}.map (litB s)) := word_cons_one s hs0 {_lit_list(rcr_l)}",
        f"  have hy_eq : word ({_lit_list(y_lits)}.map (litB s)) = (c0Tab seg - term_m) / 4 := by",
        "    clear * - h_radd_eq h_rsub_raw h_ts19 h_tc19 h_rc2 h_rt2_eq hc0_eq hc0_b hterm_lt",
        "    rw [h_ts19, h_tc19] at h_rsub_raw",
        f"    have hA : word ({_lit_list(c0_lits)}.map (litB s)) < 2 ^ 19 := by omega",
        f"    have hB : word ({_lit_list(ts2_l)}.map (litB s)) < 2 ^ 19 := by omega",
        f"    have hC : word ({_lit_list(tc2_l)}.map (litB s)) < 2 ^ 19 := by omega",
        f"    have hle : word ({_lit_list(ts2_l)}.map (litB s)) + word ({_lit_list(tc2_l)}.map (litB s)) ≤ word ({_lit_list(c0_lits)}.map (litB s)) := by omega",
        f"    have ha18 := bit_le_one (litB s {c0_lits[18]})",
        f"    have hb18 := bit_le_one (litB s {ts19_l[18]})",
        f"    have hc18 := bit_le_one (litB s {tc19_l[18]})",
        f"    have hct : ({_bit_expr(c0_lits[18])} + (1 - {_bit_expr(ts19_l[18])}) + (1 - {_bit_expr(tc19_l[18])})) / 2 ≤ 1 := by omega",
        f"    have hmod := invbc_mod_sub (W := 19) h_rsub_raw (by decide) hA hB hC hle hct",
        "    have h2p : (2 ^ 19 : Nat) = 524288 := by decide",
        "    rw [h2p] at hmod; rw [h_radd_eq, h_rc2, hmod]; omega",
        "  rw [hcirc_x]",
        f"  change word ({_lit_list(y_lits)}.map (litB s)) = rsqrt16Model x",
        "  rw [hy_eq]; rfl",
        "",
        "-- ============================================================================",
        "-- Part 2: Exact Real-Analysis Proof `|circuit x / 2^16 - 1 / Real.sqrt (rsqrtInput x)| <= 1 / 2^16`",
        "-- ============================================================================",
        "",
        "private def allRange (P : Nat → Bool) : Nat → Nat → Bool",
        "  | 0, lo => P lo",
        "  | k + 1, lo => allRange P k lo && allRange P k (lo + 2 ^ k)",
        "",
        "private lemma allRange_sound (P : Nat → Bool) : ∀ k lo, allRange P k lo = true → ∀ i, lo ≤ i → i < lo + 2 ^ k → P i = true",
        "  | 0, lo, h, i, h1, h2 => by",
        "    have hEq : i = lo := by omega",
        "    subst hEq; exact h",
        "  | k + 1, lo, h, i, h1, h2 => by",
        "    simp only [allRange, Bool.and_eq_true] at h",
        "    by_cases hlt : i < lo + 2 ^ k",
        "    · exact allRange_sound P k lo h.1 i h1 hlt",
        "    · exact allRange_sound P k (lo + 2 ^ k) h.2 i (by omega) (by rw [Nat.pow_succ] at h2; omega)",
        "",
        "private def checkSeg (s c0 c1 : Nat) : Bool :=",
        "  let mult := if s < 128 then 1 else 2",
        "  let base := 32768 + (s % 128) * 256",
        "  let c1hi := c1 / 16; let c1lo := c1 % 16",
        "  allRange (fun dx =>",
        "    let dxhi := dx / 16; let dxlo := dx % 16",
        "    let term := c1hi * dxhi + (c1hi * dxlo + c1lo * dxhi) / 16",
        "    let y := (c0 - term) / 4",
        "    let num := (base + dx) * mult",
        "    decide (1 ≤ y ∧ (y - 1) * (y - 1) * num ≤ 140737488355328 ∧ 140737488355328 ≤ (y + 1) * (y + 1) * num)",
        "  ) 8 0",
        "",
        "private def checkSegIdx (s : Nat) : Bool := checkSeg s (c0Tab s) (c1Tab s)",
        "",
    ] + [
        f"set_option maxHeartbeats 0 in\nprivate theorem segChunk{j} : allRange checkSegIdx 4 {16 * j} = true := by decide +kernel"
        for j in range(16)
    ] + [
        "",
        "private theorem allRsqrtSegsOk (s : Nat) (hs : s < 256) : checkSegIdx s = true := by",
    ] + [
        f"  {'if' if j == 0 else 'else if'} h{j} : s < {16 * (j + 1)} then exact allRange_sound checkSegIdx 4 {16 * j} segChunk{j} s (by omega) (by omega)"
        for j in range(15)
    ] + [
        "  else exact allRange_sound checkSegIdx 4 240 segChunk15 s (by omega) (by omega)",
        "",
        "theorem rsqrt16_error (x : Nat) (hx : x < 2 ^ 16) :",
        "    |(circuit aagRsqrt16 x : ℝ) / 2 ^ 16 - 1 / Real.sqrt (rsqrtInput x)| ≤ 1 / 2 ^ 16 := by",
        "  rw [rsqrt16_spec x hx]",
        "  set s := x / 256",
        "  set dx := x % 256",
        "  have hs_lt : s < 256 := by omega",
        "  have hdx_lt : dx < 256 := by omega",
        "  have hseg : checkSeg s (c0Tab s) (c1Tab s) = true := allRsqrtSegsOk s hs_lt",
        "  have hpt := allRange_sound _ 8 0 hseg dx (Nat.zero_le dx) (by omega)",
        "  simp only [decide_eq_true_eq] at hpt",
        "  have hnum_eq : (32768 + s % 128 * 256 + dx) * (if s < 128 then 1 else 2) = rsqrtNum x := by",
        "    clear * - hx",
        "    unfold rsqrtNum",
        "    by_cases hlt : x < 32768",
        "    · have hs : s < 128 := by omega",
        "      simp only [hlt, hs, ↓reduceIte]; omega",
        "    · have hs : ¬(s < 128) := by omega",
        "      simp only [hlt, hs, ↓reduceIte]; omega",
        "  have hy_def : (c0Tab s - (c1Tab s / 16 * (dx / 16) + (c1Tab s / 16 * (dx % 16) + c1Tab s % 16 * (dx / 16)) / 16)) / 4 = rsqrt16Model x := rfl",
        "  rw [hy_def, hnum_eq] at hpt",
        "  obtain ⟨hy1, hlo_n, hhi_n⟩ := hpt",
        "  have hnum_pos : (0 : ℝ) < (rsqrtNum x : ℝ) := by unfold rsqrtNum; positivity",
        "  unfold rsqrtInput",
        "  generalize rsqrt16Model x = y at hy1 hlo_n hhi_n ⊢",
        "  generalize rsqrtNum x = num at hlo_n hhi_n hnum_pos ⊢",
        "  clear * - hy1 hlo_n hhi_n hnum_pos",
        "  have h_in_pos : (0 : ℝ) < (num : ℝ) / 32768 := by positivity",
        "  have hsq_pos : (0 : ℝ) < Real.sqrt ((num : ℝ) / 32768) := Real.sqrt_pos.mpr h_in_pos",
        "  have hlo_r : ((y : ℝ) - 1) ^ 2 * (num : ℝ) ≤ (2 ^ 16 : ℝ) ^ 2 * 32768 := by",
        "    have hcast : ((y - 1 : Nat) : ℝ) = (y : ℝ) - 1 := by rw [Nat.cast_sub hy1]; simp",
        "    have h1 : (((y - 1) * (y - 1) * num : Nat) : ℝ) ≤ (140737488355328 : ℝ) := by exact_mod_cast hlo_n",
        "    push_cast at h1; rw [hcast] at h1; linarith",
        "  have hhi_r : (2 ^ 16 : ℝ) ^ 2 * 32768 ≤ ((y : ℝ) + 1) ^ 2 * (num : ℝ) := by",
        "    have h1 : (140737488355328 : ℝ) ≤ (((y + 1) * (y + 1) * num : Nat) : ℝ) := by exact_mod_cast hhi_n",
        "    push_cast at h1; linarith",
        "  have hlo_div : ((y : ℝ) - 1) / 2 ^ 16 ≤ 1 / Real.sqrt ((num : ℝ) / 32768) := by",
        "    rw [div_le_div_iff₀ (by positivity) hsq_pos, one_mul]",
        "    have h1 : (((y : ℝ) - 1) * Real.sqrt ((num : ℝ) / 32768)) ^ 2 ≤ (2 ^ 16 : ℝ) ^ 2 := by",
        "      rw [mul_pow, Real.sq_sqrt (le_of_lt h_in_pos)]",
        "      have : ((y : ℝ) - 1) ^ 2 * ((num : ℝ) / 32768) = (((y : ℝ) - 1) ^ 2 * (num : ℝ)) / 32768 := by ring",
        "      rw [this, div_le_iff₀ (by norm_num)]; linarith",
        "    nlinarith [sq_nonneg (((y : ℝ) - 1) * Real.sqrt ((num : ℝ) / 32768) - 2 ^ 16)]",
        "  have hhi_div : 1 / Real.sqrt ((num : ℝ) / 32768) ≤ ((y : ℝ) + 1) / 2 ^ 16 := by",
        "    rw [div_le_div_iff₀ hsq_pos (by positivity), one_mul]",
        "    have h1 : (2 ^ 16 : ℝ) ^ 2 ≤ (((y : ℝ) + 1) * Real.sqrt ((num : ℝ) / 32768)) ^ 2 := by",
        "      rw [mul_pow, Real.sq_sqrt (le_of_lt h_in_pos)]",
        "      have : ((y : ℝ) + 1) ^ 2 * ((num : ℝ) / 32768) = (((y : ℝ) + 1) ^ 2 * (num : ℝ)) / 32768 := by ring",
        "      rw [this, le_div_iff₀ (by norm_num)]; linarith",
        "    have hnn : 0 ≤ ((y : ℝ) + 1) * Real.sqrt ((num : ℝ) / 32768) := by positivity",
        "    nlinarith",
        "  rw [abs_le]; constructor <;> linarith",
        "",
        "end VerifiedMathHW.Rsqrt16",
        "",
        "#print axioms VerifiedMathHW.Rsqrt16.rsqrt16_error",
    ])
    return "\n".join(out) + "\n"


def run_rsqrt16(
    build_dir: Path = Path("/dev/shm/vmh_kt1_rsqrt16"),
    *,
    stub_only: bool = False,
    reuse_synth: bool = False,
) -> dict[str, Any]:
    build_dir.mkdir(parents=True, exist_ok=True)
    c0_u, c1_u, c0_p, c1_p = compute_rsqrt16_tables()
    u_src, p_src, pf_src, meta = generate_rsqrt16_verilogs(c0_u, c1_u, c0_p, c1_p)

    v_u = build_dir / "rsqrt16_unpruned_flat.v"
    v_p = build_dir / "rsqrt16_pruned_struct.v"
    v_pf = build_dir / "rsqrt16_pruned_flat.v"
    if not reuse_synth or not (build_dir / "rsqrt16_pruned_struct.aag").exists():
        v_u.write_text(u_src)
        v_p.write_text(p_src)
        v_pf.write_text(pf_src)
        ys_u = [rsqrt16_unpruned_model(x, c0_u, c1_u) for x in range(1 << 16)]
        ys_p = [rsqrt16_pruned_model(x, c0_p, c1_p) for x in range(1 << 16)]
        assert _verify_iverilog_65536(v_u, "rsqrt16_unpruned_flat", ys_u, build_dir)
        assert _verify_iverilog_65536(v_p, "rsqrt16_pruned_struct", ys_p, build_dir)
        assert _verify_iverilog_65536(v_pf, "rsqrt16_pruned_flat", ys_p, build_dir)
        sr_u = ac.synthesize_to_flat_aig(v_u, "rsqrt16_unpruned_flat", build_dir, "rsqrt16_unpruned_flat", flatten_synth=True)
        sr_p = ac.synthesize_to_flat_aig(v_p, "rsqrt16_pruned_struct", build_dir, "rsqrt16_pruned_struct", flatten_synth=False)
        sr_pf = ac.synthesize_to_flat_aig(v_pf, "rsqrt16_pruned_flat", build_dir, "rsqrt16_pruned_flat", flatten_synth=True)
        ppa_u = sp.evaluate_netlist_ppa(sr_u.mapped_v, "rsqrt16_unpruned_flat", build_dir, name="rsqrt16_unpruned_flat").to_dict()
        ppa_p = sp.evaluate_netlist_ppa(sr_p.mapped_v, "rsqrt16_pruned_struct", build_dir, name="rsqrt16_pruned_struct").to_dict()
        ppa_pf = sp.evaluate_netlist_ppa(sr_pf.mapped_v, "rsqrt16_pruned_flat", build_dir, name="rsqrt16_pruned_flat").to_dict()
        aag_path, aig_json = sr_p.aag_path, sr_p.aig_json_path
        synth_u = {"cells": sr_u.num_cells, "area_um2": sr_u.chip_area_um2, "aig_ands": sr_u.aig_header[4]}
        synth_p = {"cells": sr_p.num_cells, "area_um2": sr_p.chip_area_um2, "aig_ands": sr_p.aig_header[4]}
        synth_pf = {"cells": sr_pf.num_cells, "area_um2": sr_pf.chip_area_um2, "aig_ands": sr_pf.aig_header[4]}
    else:
        aag_path, aig_json = build_dir / "rsqrt16_pruned_struct.aag", build_dir / "rsqrt16_pruned_struct.aig.json"
        def _load(nm: str):
            c, a = ac.parse_yosys_stat((build_dir / f"{nm}.stat").read_text())
            h = [int(z) for z in (build_dir / f"{nm}.aag").read_text().splitlines()[0].split()[1:]]
            return {"cells": c, "area_um2": a, "aig_ands": h[4]}, sp.parse_openroad_report((build_dir / f"{nm}.openroad.log").read_text())
        synth_u, ppa_u = _load("rsqrt16_unpruned_flat")
        synth_p, ppa_p = _load("rsqrt16_pruned_struct")
        synth_pf, ppa_pf = _load("rsqrt16_pruned_flat")

    ext = ac.FlatAigConeExtractor(aag_path, aig_json, "rsqrt16_pruned_struct")
    cones, refs = _extract_cones_rsqrt16(ext, c0_p, c1_p, meta)
    max_k = max(len(c["in_lits"]) for c in cones)
    print(f"[rsqrt16] Extracted & Python-verified {len(cones)} cones (max k={max_k})", flush=True)

    lean_txt = generate_rsqrt16_lean(aag_path.name, ext, c0_p, c1_p, meta, cones, refs, stub_cones=stub_only)
    lean_bin, _ = ac.find_lean()
    env = ac.lean_env(build_dir)
    aig_olean = build_dir / "AigCore.olean"
    src_olean = Path("/dev/shm/vmh_exp24/AigCore.olean")
    if not aig_olean.exists():
        if src_olean.exists():
            aig_olean.write_bytes(src_olean.read_bytes())
        else:
            subprocess.run([lean_bin, "-o", str(aig_olean), str(ac.ROOT / "experiments/verified_math_hw/lean/AigCore.lean")], env=env, check=True)

    lean_name = "StubRsqrt16.lean" if stub_only else "Rsqrt16Proof.lean"
    lp = build_dir / lean_name
    lp.write_text(lean_txt)
    op = build_dir / lean_name.replace(".lean", ".olean")

    t0 = time.time()
    p = subprocess.run([lean_bin, "-R", str(build_dir), "-o", str(op), str(lp)], cwd=str(build_dir), env=env, capture_output=True, text=True)
    dt_lean = round(time.time() - t0, 2)
    if p.returncode != 0:
        print(p.stdout[-2500:])
        print(p.stderr[-2500:])
        raise RuntimeError(f"Lean failed on {lean_name} (rc={p.returncode})")
    print(f"[rsqrt16] {lean_name} PASSED in {dt_lean}s!\n{p.stdout.strip()}", flush=True)
    if stub_only:
        return {"stub_ok": True, "stub_time_s": dt_lean, "num_cones": len(cones), "max_k": max_k}

    # 3 planted gate-level faults
    aag_lines = aag_path.read_text().splitlines()
    hdr = aag_lines[0].split()
    ni, no, na = int(hdr[2]), int(hdr[4]), int(hdr[5])

    bad1 = list(aag_lines)
    g_idx = 1 + ni + no + (na // 2)
    a_g, b_g, c_g = [int(z) for z in bad1[g_idx].split()]
    bad1[g_idx] = f"{a_g} {b_g ^ 1} {c_g}"
    (build_dir / "rsqrt16_bad_gate.aag").write_text("\n".join(bad1) + "\n")

    bad2 = list(aag_lines)
    i0_l = next(i for i, l in enumerate(bad2) if l.startswith("i0 "))
    i1_l = next(i for i, l in enumerate(bad2) if l.startswith("i1 "))
    bad2[i0_l], bad2[i1_l] = "i0 " + bad2[i1_l].split(" ", 1)[1], "i1 " + bad2[i0_l].split(" ", 1)[1]
    (build_dir / "rsqrt16_bad_port.aag").write_text("\n".join(bad2) + "\n")

    bad3 = list(aag_lines)
    o_idx = 1 + ni + 8
    bad3[o_idx] = str(int(bad3[o_idx]) ^ 1)
    (build_dir / "rsqrt16_bad_out.aag").write_text("\n".join(bad3) + "\n")

    neg_lean = build_dir / "NegRsqrt16.lean"
    neg_lean.write_text(
        "import Rsqrt16Proof\n"
        "open VerifiedMathHW VerifiedMathHW.Rsqrt16\n\n"
        'def badGate : String := include_str "rsqrt16_bad_gate.aag"\n'
        'def badPort : String := include_str "rsqrt16_bad_port.aag"\n'
        'def badOut  : String := include_str "rsqrt16_bad_out.aag"\n\n'
        "set_option maxHeartbeats 0 in\n"
        "theorem reject_bad_gate : checkCircuitCones VerifiedMathHW.Rsqrt16.dep badGate 16 17 wantSymsRsqrt16 wantOutsRsqrt16 rsqrt16Cones = false := by decide +kernel\n"
        "set_option maxHeartbeats 0 in\n"
        "theorem reject_bad_port : checkCircuitCones VerifiedMathHW.Rsqrt16.dep badPort 16 17 wantSymsRsqrt16 wantOutsRsqrt16 rsqrt16Cones = false := by decide +kernel\n"
        "set_option maxHeartbeats 0 in\n"
        "theorem reject_bad_out  : checkCircuitCones VerifiedMathHW.Rsqrt16.dep badOut  16 17 wantSymsRsqrt16 wantOutsRsqrt16 rsqrt16Cones = false := by decide +kernel\n"
        "#print axioms reject_bad_gate\n"
        "#print axioms reject_bad_port\n"
        "#print axioms reject_bad_out\n"
    )
    t0_n = time.time()
    pn = subprocess.run([lean_bin, "-R", str(build_dir), "-o", str(build_dir / "NegRsqrt16.olean"), str(neg_lean)], cwd=str(build_dir), env=env, capture_output=True, text=True)
    dt_neg = round(time.time() - t0_n, 2)
    if pn.returncode != 0:
        raise RuntimeError(f"NegRsqrt16 failed:\n{pn.stdout}\n{pn.stderr}")
    print(f"[rsqrt16] 3/3 planted faults rejected in {dt_neg}s!\n{pn.stdout.strip()}", flush=True)

    res = {
        "circuit": "rsqrt16_pruned_struct",
        "num_cones": len(cones),
        "max_k": max_k,
        "lean_time_s": dt_lean,
        "neg_time_s": dt_neg,
        "axioms_stdout": p.stdout.strip(),
        "neg_stdout": pn.stdout.strip(),
        "unpruned_flat": {"synth": synth_u, "ppa": ppa_u},
        "pruned_struct": {"synth": synth_p, "ppa": ppa_p},
        "pruned_flat":   {"synth": synth_pf, "ppa": ppa_pf},
    }
    (build_dir / "result.json").write_text(json.dumps(res, indent=2) + "\n")
    return res


if __name__ == "__main__":
    run_rsqrt16(stub_only="--stub" in sys.argv, reuse_synth="--reuse-synth" in sys.argv)
