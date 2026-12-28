"""Wall 1 Demo #2: 24-bit `exp(-x)` (`U4.20 -> U1.24`, 2^24 = 16,777,216 inputs) End-to-End Silicon-to-Reals Proof.

Proves directly on a single flat IHP SG13G2 technology-mapped ASCII AIGER netlist (`exp24.aag`):
    ∀ x < 2^24, |(circuit aagExp24 x : ℝ) / 2^24 - Real.exp (-(x : ℝ) / 2^20)| ≤ 1 / 2^23
(≤ 2.0 ULP = 1.19e-7, empirical max error ~1.12 ULP) using ONLY Lean's 3 standard axioms
`[propext, Classical.choice, Quot.sound]` — 256x beyond flat truth tables, with ZERO trusted synthesis.

Architecture (2-ROM + truncated 24x21 mult + 15x8 linear tail, zero rounding adder, zero dead wires,
every cone has k <= 10 inputs):
  x = (a << 16) | (b << 8) | c   (a, b, c each 8 bits)
  T0[a] = round(exp(-a/16) * 2^28)            (29 bits, <= 2^28)
  D1[b] = round((1 - exp(-b/4096)) * 2^25)    (21 bits, < 2^21)
  u = T0[a] >> 5  (24b = 5,5,5,5,4), v = D1[b] (21b = 5,5,5,5,1)
  p_d1 = d3 + d4 + (d5<<5) + (d6<<10) + (d7<<15) + (v4 ? u : 0)   (24b, at 2^-28)
  p1   = T0[a] - p_d1                                             (29b, at 2^-28)
  tail = tail_hi(p1 >> 14, c)                                     (16b, at 2^-28)
  y    = (p1 - tail) >> 4                                         (25b, U1.24)
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from dataclasses import dataclass
from decimal import Decimal, getcontext
from pathlib import Path

from . import aig_cert as ac


def compute_exp24_tables() -> tuple[list[int], list[int]]:
    getcontext().prec = 80
    t0 = [int((Decimal(-a) / Decimal(16)).exp() * (1 << 28) + Decimal("0.5")) for a in range(256)]
    d1 = [int((Decimal(1) - (Decimal(-b) / Decimal(4096)).exp()) * (1 << 25) + Decimal("0.5")) for b in range(256)]
    assert t0[0] == (1 << 28) and all(0 < v <= (1 << 28) for v in t0)
    assert d1[0] == 0 and all(0 <= v < (1 << 21) for v in d1)
    return t0, d1


def exp24_exact_model(x: int, t0_tab: list[int], d1_tab: list[int]) -> int:
    a = (x >> 16) & 0xFF
    b = (x >> 8) & 0xFF
    c = x & 0xFF
    t0 = t0_tab[a]
    u = t0 >> 5
    v = d1_tab[b]
    u0, u1, u2, u3, u4 = u & 31, (u >> 5) & 31, (u >> 10) & 31, (u >> 15) & 31, (u >> 20) & 15
    v0, v1, v2, v3, v4 = v & 31, (v >> 5) & 31, (v >> 10) & 31, (v >> 15) & 31, (v >> 20) & 1
    d3 = ((u0 * v3) >> 5) + ((u1 * v2) >> 5) + ((u2 * v1) >> 5) + ((u3 * v0) >> 5)
    d4 = u1 * v3 + u2 * v2 + u3 * v1 + u4 * v0
    d5 = u2 * v3 + u3 * v2 + u4 * v1
    d6 = u3 * v3 + u4 * v2
    d7 = u4 * v3
    uv4 = u if v4 else 0
    p_d1 = d3 + d4 + (d5 << 5) + (d6 << 10) + (d7 << 15) + uv4
    p1 = t0 - p_d1
    q = p1 >> 14
    q0, q1, q2 = q & 31, (q >> 5) & 31, (q >> 10) & 31
    c0, c1 = c & 15, (c >> 4) & 15
    tail = (
        ((q0 * c0) >> 6)
        + ((q0 * c1) >> 2)
        + ((q1 * c0) >> 1)
        + ((q1 * c1) << 3)
        + ((q2 * c0) << 4)
        + ((q2 * c1) << 8)
    )
    return (p1 - tail) >> 4


def _emit_rom_module(mod_name: str, out_w: int, table: list[int]) -> list[str]:
    lines = [
        "(* keep_hierarchy *)",
        f"module {mod_name} (input wire [7:0] a, output reg [{out_w - 1}:0] y);",
        "  always @(*) begin",
        "    case (a)",
    ]
    for i, val in enumerate(table):
        lines.append(f"      8'd{i}: y = {out_w}'d{val};")
    lines.extend([
        f"      default: y = {out_w}'d0;",
        "    endcase",
        "  end",
        "endmodule",
        "",
    ])
    return lines


def generate_exp24_verilog(t0_tab: list[int], d1_tab: list[int]) -> tuple[str, str, dict]:
    """Emit (structural Verilog, flat baseline Verilog, slice metadata)."""
    lines: list[str] = [
        "// 24-bit exp(-x) (U4.20 -> U1.24, 2^24 inputs) with k <= 10 structural cone boundaries",
        "",
    ]
    lines.extend(_emit_rom_module("exp24_t0_rom", 29, t0_tab))
    lines.extend(_emit_rom_module("exp24_d1_rom", 21, d1_tab))

    # Multiplier & mask leaf primitives (all k <= 10, zero dead wires)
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

    # Ripple adders (w = 1..4) and subtractors (w = 1, 4) + sub_4_borrow
    for w in (1, 2, 3, 4):
        lines.extend([
            f"(* keep_hierarchy *) module add_{w}_0 (input wire [{w-1}:0] a, input wire [{w-1}:0] b, output wire [{w-1}:0] s, output wire cout); assign {{cout, s}} = a + b; endmodule",
            f"(* keep_hierarchy *) module add_{w}_c (input wire [{w-1}:0] a, input wire [{w-1}:0] b, input wire cin, output wire [{w-1}:0] s, output wire cout); assign {{cout, s}} = a + b + cin; endmodule",
            f"(* keep_hierarchy *) module add_{w}_c_nc (input wire [{w-1}:0] a, input wire [{w-1}:0] b, input wire cin, output wire [{w-1}:0] s); assign s = a + b + cin; endmodule",
        ])
    lines.extend([
        "(* keep_hierarchy *) module sub_4_0 (input wire [3:0] a, input wire [3:0] b, output wire [3:0] d, output wire bout); wire [4:0] r = {1'b0, a} - {1'b0, b}; assign d = r[3:0]; assign bout = r[4]; endmodule",
        "(* keep_hierarchy *) module sub_4_b (input wire [3:0] a, input wire [3:0] b, input wire bin, output wire [3:0] d, output wire bout); wire [4:0] r = {1'b0, a} - {1'b0, b} - {4'd0, bin}; assign d = r[3:0]; assign bout = r[4]; endmodule",
        "(* keep_hierarchy *) module sub_1_b_nb (input wire a, input wire b, input wire bin, output wire d); assign d = a ^ b ^ bin; endmodule",
        "(* keep_hierarchy *) module sub_4_borrow (input wire [3:0] a, input wire [3:0] b, output wire bout); assign bout = (a < b); endmodule",
        "",
    ])

    top: list[str] = [
        "module exp24_struct (input wire [23:0] x, output wire [24:0] y);",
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
        "",
        "  // 6 mask_4 cones for uv4 = v4 ? u : 0",
        "  wire [23:0] uv4;",
    ]
    for k in range(6):
        top.append(f"  wire [3:0] uv4_s{k};")
        top.append(f"  mask_4 u_uv4_{k} (.x(u[{4*k+3}:{4*k}]), .en(v4), .y(uv4_s{k}));")
    top.append("  assign uv4 = {uv4_s5, uv4_s4, uv4_s3, uv4_s2, uv4_s1, uv4_s0};")
    top.append("")

    # 14 limb multipliers for p_d1
    mult_specs = [
        # (name, mod, a_expr, b_expr, ow, wa, wb, rshift)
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

    meta: dict = {"mults": mult_specs, "adders": {}, "subs": {}}

    def emit_adder(name: str, u_expr: str, v_expr: str, width: int, drop_top_carry: bool = False) -> str:
        out_w = width if drop_top_carry else width + 1
        top.append(f"  wire [{width-1}:0] {name}_u = {u_expr};")
        top.append(f"  wire [{width-1}:0] {name}_v = {v_expr};")
        slices = []
        off = 0
        si = 0
        prev_c = None
        while off < width:
            sw = min(4, width - off)
            is_last = (off + sw == width)
            sp = f"{name}_s{si}"
            top.append(f"  wire [{sw-1}:0] {sp}_s;")
            has_cout = not (is_last and drop_top_carry)
            if has_cout:
                top.append(f"  wire {sp}_c;")
            hi, lo = off + sw - 1, off
            if prev_c is None:
                assert has_cout
                top.append(f"  add_{sw}_0 u_{sp} (.a({name}_u[{hi}:{lo}]), .b({name}_v[{hi}:{lo}]), .s({sp}_s), .cout({sp}_c));")
            elif has_cout:
                top.append(f"  add_{sw}_c u_{sp} (.a({name}_u[{hi}:{lo}]), .b({name}_v[{hi}:{lo}]), .cin({prev_c}), .s({sp}_s), .cout({sp}_c));")
            else:
                top.append(f"  add_{sw}_c_nc u_{sp} (.a({name}_u[{hi}:{lo}]), .b({name}_v[{hi}:{lo}]), .cin({prev_c}), .s({sp}_s));")
            slices.append((sp, off, sw, prev_c is not None, has_cout))
            prev_c = f"{sp}_c" if has_cout else None
            off += sw
            si += 1
        parts = [f"{sp}_s" for sp, *_ in slices]
        if not drop_top_carry:
            parts.append(prev_c)
        out_w_name = f"{name}_sum"
        top.append(f"  wire [{out_w-1}:0] {out_w_name} = {{{', '.join(reversed(parts))}}};")
        meta["adders"][name] = {
            "width": width, "out_w": out_w, "out": out_w_name,
            "drop_top_carry": drop_top_carry, "slices": slices,
        }
        return out_w_name

    def emit_sub(name: str, a_expr: str, b_expr: str, width: int, init_bin: str | None = None) -> str:
        """Unsigned subtractor a - b - init_bin (width = 4*k + 1, top slice 1-bit no-borrow-out)."""
        assert width % 4 == 1
        top.append(f"  wire [{width-1}:0] {name}_a = {a_expr};")
        top.append(f"  wire [{width-1}:0] {name}_b = {b_expr};")
        slices = []
        off = 0
        si = 0
        prev_b = init_bin
        while off < width:
            sw = 1 if (off + 1 == width) else 4
            is_last = (off + sw == width)
            sp = f"{name}_s{si}"
            if sw == 1:
                top.append(f"  wire {sp}_d;")
                top.append(f"  sub_1_b_nb u_{sp} (.a({name}_a[{off}]), .b({name}_b[{off}]), .bin({prev_b}), .d({sp}_d));")
                slices.append((sp, off, 1, True, False))
                prev_b = None
            else:
                top.append(f"  wire [3:0] {sp}_d;")
                top.append(f"  wire {sp}_b;")
                hi, lo = off + 3, off
                if prev_b is None:
                    top.append(f"  sub_4_0 u_{sp} (.a({name}_a[{hi}:{lo}]), .b({name}_b[{hi}:{lo}]), .d({sp}_d), .bout({sp}_b));")
                    slices.append((sp, off, 4, False, True))
                else:
                    top.append(f"  sub_4_b u_{sp} (.a({name}_a[{hi}:{lo}]), .b({name}_b[{hi}:{lo}]), .bin({prev_b}), .d({sp}_d), .bout({sp}_b));")
                    slices.append((sp, off, 4, True, True))
                prev_b = f"{sp}_b"
            off += sw
            si += 1
        parts = [f"{sp}_d" for sp, *_ in slices]
        out_name = f"{name}_diff"
        top.append(f"  wire [{width-1}:0] {out_name} = {{{', '.join(reversed(parts))}}};")
        meta["subs"][name] = {"width": width, "out": out_name, "init_bin": init_bin, "slices": slices}
        return out_name

    # Diagonal sums for p_d1
    emit_adder("d3a", "pp03", "pp12", 5)                         # 6b
    emit_adder("d3b", "pp21", "pp30", 5)                         # 6b
    emit_adder("d3",  "d3a_sum", "d3b_sum", 6)                   # 7b
    emit_adder("d4a", "pp13", "pp22", 10)                        # 11b
    emit_adder("d4b", "pp31", "{1'b0, pp40}", 10)                # 11b
    emit_adder("d4",  "d4a_sum", "d4b_sum", 11)                  # 12b
    emit_adder("d34", "d4_sum", "{5'd0, d3_sum}", 12, drop_top_carry=True)  # 12b (<=3468)
    emit_adder("d5a", "pp23", "pp32", 10)                        # 11b
    emit_adder("d5",  "d5a_sum", "{2'd0, pp41}", 11)             # 12b (<=2387)
    emit_adder("d6",  "pp33", "{1'b0, pp42}", 10)                # 11b (<=1426)
    emit_adder("evh", "d6_sum", "{9'd0, d34_sum[11:10]}", 11, drop_top_carry=True)  # 11b (<=1429)
    emit_adder("odh", "pp43", "{7'd0, d5_sum[11:10]}", 9, drop_top_carry=True)      # 9b  (<=467)
    top.append("  wire [20:0] ev_bus = {evh_sum, d34_sum[9:0]};")
    top.append("  wire [18:0] od_bus = {odh_sum, d5_sum[9:0]};")
    emit_adder("pd1h", "{3'd0, ev_bus[20:5]}", "od_bus", 19, drop_top_carry=True)   # 19b
    top.append("  wire [23:0] pd1_a = {pd1h_sum, ev_bus[4:0]};")
    emit_adder("pd1", "pd1_a", "uv4", 24, drop_top_carry=True)                      # 24b

    # Stage 3: p1 = t0 - pd1_sum (29b)
    emit_sub("p1", "t0", "{5'd0, pd1_sum}", 29)

    # Stage 4: Linear tail on q = p1[28:14] (15b) and c = x[7:0] (8b)
    top.extend([
        "  wire [4:0] q0 = p1_diff[18:14];",
        "  wire [4:0] q1 = p1_diff[23:19];",
        "  wire [4:0] q2 = p1_diff[28:24];",
        "  wire [3:0] c0 = c[3:0];",
        "  wire [3:0] c1 = c[7:4];",
    ])
    tail_mults = [
        ("t00", "mul_5x4_hi6", "q0", "c0", 3, 5, 4, 6),
        ("t01", "mul_5x4_hi2", "q0", "c1", 7, 5, 4, 2),
        ("t10", "mul_5x4_hi1", "q1", "c0", 8, 5, 4, 1),
        ("t11", "mul_5x4",     "q1", "c1", 9, 5, 4, 0),
        ("t20", "mul_5x4",     "q2", "c0", 9, 5, 4, 0),
        ("t21", "mul_5x4",     "q2", "c1", 9, 5, 4, 0),
    ]
    meta["tail_mults"] = tail_mults
    for mn, mod, ae, be, ow, *_ in tail_mults:
        top.append(f"  wire [{ow-1}:0] {mn};")
        top.append(f"  {mod} u_{mn} (.a({ae}), .b({be}), .p({mn}));")

    emit_adder("ta", "t01", "{4'd0, t00}", 7, drop_top_carry=True)          # 7b (<=123)
    emit_adder("tb", "t10", "{1'b0, ta_sum}", 8)                            # 9b (<=355)
    emit_adder("tch", "{1'b0, t11[8:1]}", "t20", 9)                         # 10b (<=697)
    top.append("  wire [10:0] tc_bus = {tch_sum, t11[0]};")
    emit_adder("tdh", "{5'd0, tb_sum[8:3]}", "tc_bus", 11, drop_top_carry=True)  # 11b (<=1439)
    top.append("  wire [13:0] td_bus = {tdh_sum, tb_sum[2:0]};")
    emit_adder("tlh", "{3'd0, td_bus[13:8]}", "t21", 9, drop_top_carry=True)  # 9b (uses ALL 9 bits of t21!)
    top.append("  wire [16:0] tail_bus = {tlh_sum, td_bus[7:0]};")

    # Stage 5: y = (p1_diff - tail_bus) >> 4 (25b U1.24, zero dead wires!)
    top.extend([
        "  wire y_b0;",
        "  sub_4_borrow u_yb0 (.a(p1_diff[3:0]), .b(tail_bus[3:0]), .bout(y_b0));",
    ])
    emit_sub("y", "p1_diff[28:4]", "{12'd0, tail_bus[16:4]}", 25, init_bin="y_b0")
    top.extend([
        "  assign y = y_diff;",
        "endmodule",
        "",
    ])

    v_struct = "\n".join(lines + top)

    # Flat behavioral baseline (for honest structural-vs-flat IHP SG13G2 area comparison)
    flat_lines: list[str] = ["// Flat behavioral 24-bit exp(-x) baseline (same math, flattened by ABC)", ""]
    flat_lines.extend(_emit_rom_module("exp24_flat_t0", 29, t0_tab))
    flat_lines.extend(_emit_rom_module("exp24_flat_d1", 21, d1_tab))
    # Strip keep_hierarchy for the flat baseline
    flat_lines = [l.replace("(* keep_hierarchy *)", "") for l in flat_lines]
    flat_lines.extend([
        "module exp24_flat (input wire [23:0] x, output wire [24:0] y);",
        "  wire [28:0] t0;",
        "  wire [20:0] d1;",
        "  exp24_flat_t0 u_t0 (.a(x[23:16]), .y(t0));",
        "  exp24_flat_d1 u_d1 (.a(x[15:8]),  .y(d1));",
        "  wire [23:0] u = t0[28:5];",
        "  wire [44:0] prod = u * d1;",
        "  wire [28:0] p1 = t0 - {4'd0, prod[44:20]};",
        "  wire [22:0] tprod = p1[28:14] * x[7:0];",
        "  wire [28:0] res = p1 - {12'd0, tprod[22:6]};",
        "  assign y = res[28:4];",
        "endmodule",
        "",
    ])
    return v_struct, "\n".join(flat_lines), meta


def _lit_list_lean(lits: list[int]) -> str:
    return "[" + ", ".join(str(v) for v in lits) + "]"


def _clean_in_lits_and_add_spec(
    u_lits: list[int], v_lits: list[int], cin_lit: int | None, mod_bits: int | None = None
) -> tuple[list[int], str, object]:
    raw_in = list(u_lits) + list(v_lits) + ([cin_lit] if cin_lit is not None else [])
    w = len(u_lits)
    in_lits: list[int] = []
    pos_map: dict[int, int] = {}
    for l in raw_in:
        if l in (0, 1):
            continue
        if l not in pos_map:
            pos_map[l] = len(in_lits)
            in_lits.append(l)

    def bit_lean(l: int, wt: int) -> str | None:
        if l == 0:
            return None
        if l == 1:
            return str(wt)
        p = pos_map[l]
        b = f"((x / 2 ^ {p}) % 2)"
        return b if wt == 1 else f"{wt} * {b}"

    terms: list[str] = []
    for i, l in enumerate(u_lits):
        t = bit_lean(l, 1 << i)
        if t:
            terms.append(t)
    for i, l in enumerate(v_lits):
        t = bit_lean(l, 1 << i)
        if t:
            terms.append(t)
    if cin_lit is not None:
        t = bit_lean(cin_lit, 1)
        if t:
            terms.append(t)
    sum_lean = " + ".join(terms) if terms else "0"
    lean_spec = f"(fun x => ({sum_lean}) % {1 << mod_bits})" if mod_bits is not None else f"(fun x => {sum_lean})"

    def py_spec(x: int) -> int:
        def bval(l: int) -> int:
            if l == 0:
                return 0
            if l == 1:
                return 1
            return (x >> pos_map[l]) & 1
        s = sum(bval(l) << i for i, l in enumerate(u_lits)) + sum(bval(l) << i for i, l in enumerate(v_lits))
        if cin_lit is not None:
            s += bval(cin_lit)
        return s % (1 << mod_bits) if mod_bits is not None else s

    return in_lits, lean_spec, py_spec


def _clean_in_lits_and_sub_spec(
    a_lits: list[int], b_lits: list[int], bin_lit: int | None, *, w: int, has_bout: bool, borrow_only: bool = False
) -> tuple[list[int], str, object]:
    raw_in = list(a_lits) + list(b_lits) + ([bin_lit] if bin_lit is not None else [])
    in_lits: list[int] = []
    pos_map: dict[int, int] = {}
    for l in raw_in:
        if l in (0, 1):
            continue
        if l not in pos_map:
            pos_map[l] = len(in_lits)
            in_lits.append(l)

    def word_lean(lits: list[int]) -> str:
        terms = []
        for i, l in enumerate(lits):
            if l == 0:
                continue
            if l == 1:
                terms.append(str(1 << i))
            else:
                p = pos_map[l]
                b = f"((x / 2 ^ {p}) % 2)"
                terms.append(b if i == 0 else f"{1 << i} * {b}")
        return " + ".join(terms) if terms else "0"

    a_lean = word_lean(a_lits)
    b_lean = word_lean(b_lits)
    bi_lean = "0" if (bin_lit is None or bin_lit == 0) else ("1" if bin_lit == 1 else f"((x / 2 ^ {pos_map[bin_lit]}) % 2)")
    M = 1 << w
    if borrow_only:
        lean_spec = f"(fun x => if ({a_lean}) < ({b_lean}) then 1 else 0)"
    elif has_bout:
        # Output is {bout, diff[w-1:0]} -> diff + M * bout
        lean_spec = f"(fun x => (({M} + ({a_lean}) - ({b_lean}) - ({bi_lean})) % {M}) + {M} * (if ({a_lean}) < ({b_lean}) + ({bi_lean}) then 1 else 0))"
    else:
        # 1-bit XOR top slice: (a + b + bin) % 2 (matches a - b - bin when a >= b + bin!)
        lean_spec = f"(fun x => (({a_lean}) + ({b_lean}) + ({bi_lean})) % 2)"

    def py_spec(x: int) -> int:
        def bval(l: int) -> int:
            if l == 0:
                return 0
            if l == 1:
                return 1
            return (x >> pos_map[l]) & 1
        av = sum(bval(l) << i for i, l in enumerate(a_lits))
        bv = sum(bval(l) << i for i, l in enumerate(b_lits))
        biv = bval(bin_lit) if bin_lit is not None else 0
        if borrow_only:
            return 1 if av < bv else 0
        if has_bout:
            return ((M + av - bv - biv) % M) + (M if av < bv + biv else 0)
        return (av + bv + biv) % 2

    return in_lits, lean_spec, py_spec


@dataclass
class ConeSpec:
    name: str
    in_lits: list[int]
    out_lits: list[int]
    gate_vars: list[int]
    lean_spec: str


def verify_exp24_iverilog(v_path: Path, build_dir: Path, t0_tab: list[int], d1_tab: list[int]) -> float:
    """Test 4,096 stratified + corner vectors on iverilog against exp24_exact_model and 80-digit Decimal."""
    getcontext().prec = 80
    vecs: list[int] = []
    # Corners + dense sweep across a, b, c
    for a in list(range(16)) + [32, 64, 128, 192, 254, 255]:
        for b in [0, 1, 2, 64, 127, 128, 254, 255]:
            for c in [0, 1, 127, 128, 254, 255]:
                vecs.append((a << 16) | (b << 8) | c)
    # Plus pseudo-random sweep covering all 256 a-buckets
    rng = 0x12345678
    for a in range(256):
        for _ in range(16):
            rng = (rng * 1103515245 + 12345) & 0x7FFFFFFF
            b = (rng >> 8) & 0xFF
            c = rng & 0xFF
            vecs.append((a << 16) | (b << 8) | c)

    vec_hex = build_dir / "exp24_vecs.hex"
    exp_hex = build_dir / "exp24_exp.hex"
    vec_hex.write_text("\n".join(f"{x:06x}" for x in vecs) + "\n")
    exp_vals = [exp24_exact_model(x, t0_tab, d1_tab) for x in vecs]
    exp_hex.write_text("\n".join(f"{y:07x}" for y in exp_vals) + "\n")

    tb = build_dir / "tb_exp24.v"
    n = len(vecs)
    tb.write_text(f"""`timescale 1ns/1ps
module tb_exp24;
  reg [23:0] x;
  wire [24:0] y;
  reg [23:0] vx [0:{n-1}];
  reg [24:0] ex [0:{n-1}];
  integer i, errs;
  exp24_struct dut (.x(x), .y(y));
  initial begin
    $readmemh("{vec_hex}", vx);
    $readmemh("{exp_hex}", ex);
    errs = 0;
    for (i = 0; i < {n}; i = i + 1) begin
      x = vx[i];
      #1;
      if (y !== ex[i]) begin
        if (errs < 5) $display("MISMATCH x=%h got=%h exp=%h", x, y, ex[i]);
        errs = errs + 1;
      end
    end
    $display("TESTED=%0d ERRS=%0d", {n}, errs);
    if (errs != 0) $fatal(1, "exp24 mismatch");
    $finish;
  end
endmodule
""")
    iv_bin, vvp_bin = ac.find_iverilog()
    vvp = build_dir / "tb_exp24.vvp"
    subprocess.run([iv_bin, "-o", str(vvp), str(v_path), str(tb)], check=True)
    p = subprocess.run([vvp_bin, str(vvp)], capture_output=True, text=True, check=True)
    assert f"TESTED={n} ERRS=0" in p.stdout, p.stdout

    max_err_ulp = 0.0
    for x, y in zip(vecs, exp_vals):
        exact = (Decimal(-x) / Decimal(1 << 20)).exp() * (1 << 24)
        err = float(abs(Decimal(y) - exact))
        if err > max_err_ulp:
            max_err_ulp = err
    return max_err_ulp


def _load_existing_synth(build_dir: Path, name: str, top: str) -> ac.SynthResult | None:
    aag_p = build_dir / f"{name}.aag"
    json_p = build_dir / f"{name}.aig.json"
    stat_p = build_dir / f"{name}.stat"
    mapped_v = build_dir / f"{name}.mapped.v"
    synth_log = build_dir / f"{name}.synth.log"
    if not (aag_p.is_file() and json_p.is_file() and stat_p.is_file()):
        return None
    cells, area = ac.parse_yosys_stat(stat_p.read_text())
    delay = ac.parse_abc_delay_ns(synth_log.read_text()) if synth_log.is_file() else None
    hdr_toks = aag_p.read_text().splitlines()[0].split()
    hdr = tuple(int(x) for x in hdr_toks[1:6])
    return ac.SynthResult(name, top, mapped_v, aag_p, json_p, stat_p, cells, area, delay, hdr)  # type: ignore[arg-type]


def extract_and_prove_exp24(build_dir: Path, *, reuse_synth: bool = False) -> dict:
    t0 = time.perf_counter()
    build_dir.mkdir(parents=True, exist_ok=True)
    t0_tab, d1_tab = compute_exp24_tables()
    v_struct, v_flat, meta = generate_exp24_verilog(t0_tab, d1_tab)
    v_struct_path = build_dir / "exp24.v"
    v_flat_path = build_dir / "exp24_flat.v"
    v_struct_path.write_text(v_struct)
    v_flat_path.write_text(v_flat)

    max_err_ulp = verify_exp24_iverilog(v_struct_path, build_dir, t0_tab, d1_tab)

    res_struct = (_load_existing_synth(build_dir, "exp24", "exp24_struct") if reuse_synth else None) or ac.synthesize_to_flat_aig(
        v_struct_path, "exp24_struct", build_dir, "exp24", flatten_synth=False
    )
    res_flat = (_load_existing_synth(build_dir, "exp24_flat", "exp24_flat") if reuse_synth else None) or ac.synthesize_to_flat_aig(
        v_flat_path, "exp24_flat", build_dir, "exp24_flat", flatten_synth=True
    )

    ext = ac.FlatAigConeExtractor(res_struct.aag_path, res_struct.aig_json_path, "exp24_struct")
    aag = ext.aag
    assert aag.ni == 24 and aag.no == 25
    assert all(aag.input_syms[i] == f"x[{i}]" for i in range(24))
    assert all(aag.output_syms[i] == f"y[{i}]" for i in range(25))

    x_lits = [2 * (i + 1) for i in range(24)]
    c_lits = x_lits[0:8]
    b_lits = x_lits[8:16]
    a_lits = x_lits[16:24]

    t0_l = ext.net_lits("t0")
    d1_l = ext.net_lits("d1")
    assert len(t0_l) == 29 and len(d1_l) == 21

    cones: list[ConeSpec] = []
    wire_lits: dict[str, list[int]] = {"t0": t0_l, "d1": d1_l}

    # Cones 0, 1: T0 and D1 ROMs
    gvs_t0 = ext.extract_cone(a_lits, t0_l)
    ext.verify_cone_python(a_lits, t0_l, gvs_t0, lambda v: t0_tab[v])
    cones.append(ConeSpec("t0_rom", a_lits, t0_l, gvs_t0, "t0Tab"))

    gvs_d1 = ext.extract_cone(b_lits, d1_l)
    ext.verify_cone_python(b_lits, d1_l, gvs_d1, lambda v: d1_tab[v])
    cones.append(ConeSpec("d1_rom", b_lits, d1_l, gvs_d1, "d1Tab"))

    # Cones 2..7: 6 mask_4 cones for uv4 = v4 ? u : 0
    u_l = t0_l[5:29]
    v4_l = d1_l[20]
    uv4_l: list[int] = []
    for k in range(6):
        in_l = u_l[4 * k : 4 * k + 4] + [v4_l]
        out_l = ext.net_lits(f"uv4_s{k}")
        assert len(out_l) == 4
        gvs = ext.extract_cone(in_l, out_l)
        ext.verify_cone_python(in_l, out_l, gvs, lambda z: (z & 15) if (z >> 4) else 0)
        cones.append(ConeSpec(f"uv4_s{k}", in_l, out_l, gvs, "(fun z => if z / 16 = 0 then 0 else z % 16)"))
        wire_lits[f"uv4_s{k}"] = out_l
        uv4_l.extend(out_l)
    wire_lits["uv4"] = uv4_l

    limb_lits = {
        "u0": u_l[0:5], "u1": u_l[5:10], "u2": u_l[10:15], "u3": u_l[15:20], "u4": u_l[20:24],
        "v0": d1_l[0:5], "v1": d1_l[5:10], "v2": d1_l[10:15], "v3": d1_l[15:20],
        "c0": c_lits[0:4], "c1": c_lits[4:8],
    }

    # 14 limb multipliers for p_d1
    for mn, mod, ae, be, ow, wa, wb, rsh in meta["mults"]:
        in_l = limb_lits[ae] + limb_lits[be]
        out_l = ext.net_lits(mn)
        assert len(out_l) == ow
        gvs = ext.extract_cone(in_l, out_l)
        pow_a = 1 << wa
        if rsh == 0:
            ext.verify_cone_python(in_l, out_l, gvs, lambda z, pa=pow_a: (z % pa) * (z // pa))
            lsp = f"(fun z => (z % {pow_a}) * (z / {pow_a}))"
        else:
            ext.verify_cone_python(in_l, out_l, gvs, lambda z, pa=pow_a, rs=rsh: ((z % pa) * (z // pa)) >> rs)
            lsp = f"(fun z => ((z % {pow_a}) * (z / {pow_a})) / {1 << rsh})"
        cones.append(ConeSpec(mn, in_l, out_l, gvs, lsp))
        wire_lits[mn] = out_l

    def add_adder_cones(aname: str, u_bus: list[int], v_bus: list[int]) -> list[int]:
        ainfo = meta["adders"][aname]
        assert len(u_bus) == ainfo["width"] and len(v_bus) == ainfo["width"]
        sum_lits: list[int] = []
        prev_c: int | None = None
        for sp, off, sw, has_cin, has_cout in ainfo["slices"]:
            u_sl = u_bus[off : off + sw]
            v_sl = v_bus[off : off + sw]
            cin_l = prev_c if has_cin else None
            s_out = ext.net_lits(f"{sp}_s")
            assert len(s_out) == sw
            if has_cout:
                c_out = ext.net_lits(f"{sp}_c")
                assert len(c_out) == 1
                out_l = s_out + c_out
                in_l, lsp, pysp = _clean_in_lits_and_add_spec(u_sl, v_sl, cin_l)
                prev_c = c_out[0]
            else:
                out_l = s_out
                in_l, lsp, pysp = _clean_in_lits_and_add_spec(u_sl, v_sl, cin_l, mod_bits=sw)
                prev_c = None
            gvs = ext.extract_cone(in_l, out_l)
            ext.verify_cone_python(in_l, out_l, gvs, pysp)
            cones.append(ConeSpec(sp, in_l, out_l, gvs, lsp))
            wire_lits[f"{sp}_s"] = s_out
            if has_cout:
                wire_lits[f"{sp}_c"] = c_out
            sum_lits.extend(s_out)
        if not ainfo["drop_top_carry"]:
            assert prev_c is not None
            sum_lits.append(prev_c)
        wire_lits[ainfo["out"]] = sum_lits
        return sum_lits

    def add_sub_cones(sname: str, a_bus: list[int], b_bus: list[int], init_bin_lit: int | None = None) -> list[int]:
        sinfo = meta["subs"][sname]
        assert len(a_bus) == sinfo["width"] and len(b_bus) == sinfo["width"]
        diff_lits: list[int] = []
        prev_b = init_bin_lit
        for sp, off, sw, has_bin, has_bout in sinfo["slices"]:
            a_sl = a_bus[off : off + sw]
            b_sl = b_bus[off : off + sw]
            bin_l = prev_b if has_bin else None
            d_out = ext.net_lits(f"{sp}_d")
            assert len(d_out) == sw
            if has_bout:
                bo_out = ext.net_lits(f"{sp}_b")
                assert len(bo_out) == 1
                out_l = d_out + bo_out
                in_l, lsp, pysp = _clean_in_lits_and_sub_spec(a_sl, b_sl, bin_l, w=sw, has_bout=True)
                prev_b = bo_out[0]
            else:
                out_l = d_out
                in_l, lsp, pysp = _clean_in_lits_and_sub_spec(a_sl, b_sl, bin_l, w=sw, has_bout=False)
                prev_b = None
            gvs = ext.extract_cone(in_l, out_l)
            ext.verify_cone_python(in_l, out_l, gvs, pysp)
            cones.append(ConeSpec(sp, in_l, out_l, gvs, lsp))
            wire_lits[f"{sp}_d"] = d_out
            if has_bout:
                wire_lits[f"{sp}_b"] = bo_out
            diff_lits.extend(d_out)
        wire_lits[sinfo["out"]] = diff_lits
        return diff_lits

    # Stage 2 adders
    d3a = add_adder_cones("d3a", wire_lits["pp03"], wire_lits["pp12"])
    d3b = add_adder_cones("d3b", wire_lits["pp21"], wire_lits["pp30"])
    d3 = add_adder_cones("d3", d3a, d3b)
    d4a = add_adder_cones("d4a", wire_lits["pp13"], wire_lits["pp22"])
    d4b = add_adder_cones("d4b", wire_lits["pp31"], wire_lits["pp40"] + [0])
    d4 = add_adder_cones("d4", d4a, d4b)
    d34 = add_adder_cones("d34", d4, d3 + [0] * 5)
    d5a = add_adder_cones("d5a", wire_lits["pp23"], wire_lits["pp32"])
    d5 = add_adder_cones("d5", d5a, wire_lits["pp41"] + [0, 0])
    d6 = add_adder_cones("d6", wire_lits["pp33"], wire_lits["pp42"] + [0])
    evh = add_adder_cones("evh", d6, d34[10:12] + [0] * 9)
    odh = add_adder_cones("odh", wire_lits["pp43"], d5[10:12] + [0] * 7)
    ev_bus = d34[0:10] + evh
    od_bus = d5[0:10] + odh
    pd1h = add_adder_cones("pd1h", ev_bus[5:21] + [0, 0, 0], od_bus)
    pd1_a = ev_bus[0:5] + pd1h
    pd1 = add_adder_cones("pd1", pd1_a, uv4_l)
    wire_lits["ev_bus"] = ev_bus
    wire_lits["od_bus"] = od_bus
    wire_lits["pd1_a"] = pd1_a

    # Stage 3: p1 = t0 - pd1 (29b)
    p1 = add_sub_cones("p1", t0_l, pd1 + [0] * 5)

    # Stage 4: tail multipliers + adders
    limb_lits["q0"] = p1[14:19]
    limb_lits["q1"] = p1[19:24]
    limb_lits["q2"] = p1[24:29]
    for mn, mod, ae, be, ow, wa, wb, rsh in meta["tail_mults"]:
        in_l = limb_lits[ae] + limb_lits[be]
        out_l = ext.net_lits(mn)
        assert len(out_l) == ow
        gvs = ext.extract_cone(in_l, out_l)
        pow_a = 1 << wa
        if rsh == 0:
            ext.verify_cone_python(in_l, out_l, gvs, lambda z, pa=pow_a: (z % pa) * (z // pa))
            lsp = f"(fun z => (z % {pow_a}) * (z / {pow_a}))"
        else:
            ext.verify_cone_python(in_l, out_l, gvs, lambda z, pa=pow_a, rs=rsh: ((z % pa) * (z // pa)) >> rs)
            lsp = f"(fun z => ((z % {pow_a}) * (z / {pow_a})) / {1 << rsh})"
        cones.append(ConeSpec(mn, in_l, out_l, gvs, lsp))
        wire_lits[mn] = out_l

    ta = add_adder_cones("ta", wire_lits["t01"], wire_lits["t00"] + [0] * 4)
    tb = add_adder_cones("tb", wire_lits["t10"], ta + [0])
    tch = add_adder_cones("tch", wire_lits["t11"][1:9] + [0], wire_lits["t20"])
    tc_bus = [wire_lits["t11"][0]] + tch
    tdh = add_adder_cones("tdh", tb[3:9] + [0] * 5, tc_bus)
    td_bus = tb[0:3] + tdh
    tlh = add_adder_cones("tlh", td_bus[8:14] + [0] * 3, wire_lits["t21"])
    tail_bus = td_bus[0:8] + tlh
    wire_lits["tc_bus"] = tc_bus
    wire_lits["td_bus"] = td_bus
    wire_lits["tail_bus"] = tail_bus

    # Stage 5: y_b0 + y = (p1 - tail) >> 4
    yb0_out = ext.net_lits("y_b0")
    assert len(yb0_out) == 1
    in_b0, lsp_b0, pysp_b0 = _clean_in_lits_and_sub_spec(p1[0:4], tail_bus[0:4], None, w=4, has_bout=True, borrow_only=True)
    gvs_b0 = ext.extract_cone(in_b0, yb0_out)
    ext.verify_cone_python(in_b0, yb0_out, gvs_b0, pysp_b0)
    cones.append(ConeSpec("y_b0", in_b0, yb0_out, gvs_b0, lsp_b0))
    wire_lits["y_b0"] = yb0_out

    y_diff = add_sub_cones("y", p1[4:29], tail_bus[4:17] + [0] * 12, init_bin_lit=yb0_out[0])
    assert aag.outputs == y_diff, "Top outputs mismatch y_diff!"

    cone_idx = {c.name: i for i, c in enumerate(cones)}

    def _codes_lit(s: str) -> str:
        return "[" + ", ".join(str(ord(ch)) for ch in s) + "]"

    want_syms = [f"  {_codes_lit(f'i{k} {sym}')}" for k, sym in sorted(aag.input_syms.items())] + [
        f"  {_codes_lit(f'o{k} {sym}')}" for k, sym in sorted(aag.output_syms.items())
    ]

    # Exact 48-bit brackets for exp(-1/16) and exp(-1/4096)
    getcontext().prec = 80
    r0 = (Decimal(-1) / Decimal(16)).exp()
    r1 = (Decimal(-1) / Decimal(4096)).exp()
    S48 = 1 << 48
    r0_lo = int(r0 * S48)
    r0_hi = r0_lo + 1
    r1_lo = int(r1 * S48)
    r1_hi = r1_lo + 1

    # Emit Lean 4.19.0 proof file
    lean_lines: list[str] = [
        "import AigCore",
        "import Mathlib.Analysis.SpecialFunctions.ExpDeriv",
        "",
        "/-! # Wall 1 Demo #2: Flat Mapped 24-bit `exp(-x)` (`2^24 = 16,777,216` inputs) Silicon-to-Reals Proof",
        "Proves `∀ x < 2^24, |(circuit aagExp24 x : ℝ) / 2^24 - Real.exp (-(x : ℝ) / 2^20)| ≤ 1 / 2^23`",
        "directly on the flat IHP SG13G2 standard-cell `.aag` file using ONLY `[propext, Classical.choice, Quot.sound]`.",
        "-/",
        "",
        "namespace VerifiedMathHW.Exp24",
        "open VerifiedMathHW",
        "",
        'def aagExp24 : String := include_str "exp24.aag"',
        "",
        "def wantSymsExp24 : List (List Nat) := [",
        ",\n".join(want_syms),
        "]",
        "",
        f"def wantOutsExp24 : List Nat := {_lit_list_lean(aag.outputs)}",
        "",
        "def t0List : List Nat := [" + ", ".join(str(v) for v in t0_tab) + "]",
        "def d1List : List Nat := [" + ", ".join(str(v) for v in d1_tab) + "]",
        "def t0Tab (i : Nat) : Nat := t0List.getD i 0",
        "def d1Tab (i : Nat) : Nat := d1List.getD i 0",
        "",
    ]

    for i, cn in enumerate(cones):
        lean_lines.append(f"def c{i}_in : List Nat := {_lit_list_lean(cn.in_lits)}")
        lean_lines.append(f"def c{i}_out : List Nat := {_lit_list_lean(cn.out_lits)}")
        lean_lines.append(f"def c{i}_gvs : List Nat := {_lit_list_lean(cn.gate_vars)}")
        lean_lines.append(f"def c{i}_spec : Nat → Nat := {cn.lean_spec}")

    cone_tuples = ",\n  ".join(f"(c{i}_in, c{i}_out, c{i}_gvs, c{i}_spec)" for i in range(len(cones)))
    lean_lines.extend([
        "",
        "def exp24Cones : List (List Nat × List Nat × List Nat × (Nat → Nat)) := [",
        f"  {cone_tuples}",
        "]",
        "",
        "set_option maxHeartbeats 0 in",
        "theorem checkExp24Cones : checkCircuitCones dep aagExp24 24 25 wantSymsExp24 wantOutsExp24 exp24Cones = true := by",
        "  decide +kernel",
        "",
        "private lemma word_lit_const0 (s : Nat → Bool) (hs0 : s 0 = false) : litB s 0 = false := by simp [litB, hs0]",
        "private lemma word_zero_lits (s : Nat → Bool) (hs0 : s 0 = false) (n : Nat) :",
        "    word ((List.replicate n 0).map (litB s)) = 0 := by",
        "  induction n with",
        "  | zero => rfl",
        "  | succ n ih => rw [List.replicate_succ, List.map_cons, word, word_lit_const0 s hs0, ih]; rfl",
        "private lemma word_singleton (b : Bool) : word [b] = bif b then 1 else 0 := by simp [word]",
        "private lemma bit_le_one (b : Bool) : (bif b then 1 else 0) ≤ 1 := by cases b <;> decide",
        "private lemma word_bit_div_mod (w : List Bool) (j : Nat) :",
        "    (word w / 2 ^ j) % 2 = (bif w.getD j false then 1 else 0) := by",
        "  have htb := word_testBit w j",
        "  rw [Nat.testBit_to_div_mod] at htb",
        "  rcases Nat.mod_two_eq_zero_or_one (word w / 2 ^ j) with h | h <;> rw [h] at htb ⊢",
        "  · have hf : w.getD j false = false := by simpa using htb.symm",
        "    rw [hf]; rfl",
        "  · have ht : w.getD j false = true := by simpa using htb.symm",
        "    rw [ht]; rfl",
        "private lemma word_map_append (s : Nat → Bool) (l1 l2 : List Nat) :",
        "    word ((l1 ++ l2).map (litB s)) = word (l1.map (litB s)) + 2 ^ l1.length * word (l2.map (litB s)) := by",
        "  rw [List.map_append, word_append, List.length_map]",
        "private lemma mod_add_mul_of_lt {a b k : Nat} (ha : a < k) : (a + k * b) % k = a := by",
        "  rw [Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt ha]",
        "private lemma div_add_mul_of_lt {a b k : Nat} (ha : a < k) : (a + k * b) / k = b := by",
        "  rw [Nat.add_mul_div_left _ _ (by omega : 0 < k), Nat.div_eq_of_lt ha, Nat.zero_add]",
        "",
        "private lemma t0_le : ∀ a < 256, t0Tab a ≤ 2 ^ 28 := by",
        "  have h : (List.range 256).all (fun a => decide (t0Tab a ≤ 2 ^ 28)) = true := by decide +kernel",
        "  intro a ha; have hm := List.all_eq_true.mp h a (List.mem_range.mpr ha); exact of_decide_eq_true hm",
        "",
        "private lemma d1_le : ∀ b < 256, d1Tab b ≤ 2025264 := by",
        "  have h : (List.range 256).all (fun b => decide (d1Tab b ≤ 2025264)) = true := by decide +kernel",
        "  intro b hb; have hm := List.all_eq_true.mp h b (List.mem_range.mpr hb); exact of_decide_eq_true hm",
        "",
        "private lemma t0_pos : ∀ a < 256, 30 ≤ t0Tab a := by",
        "  have h : (List.range 256).all (fun a => decide (30 ≤ t0Tab a)) = true := by decide +kernel",
        "  intro a ha; have hm := List.all_eq_true.mp h a (List.mem_range.mpr ha); exact of_decide_eq_true hm",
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
        "  let tail := (q0 * c0) / 64 + (q0 * c1) / 4 + (q1 * c0) / 2 + 8 * (q1 * c1) + 16 * (q2 * c0) + 256 * (q2 * c1)",
        "  (p1 - tail) / 16",
        "",
    ])

    for wname, wlits in wire_lits.items():
        if not wname.endswith("_s") and not wname.endswith("_c") and not wname.endswith("_d") and not wname.endswith("_b"):
            lean_lines.append(f"def bus_{wname} : List Nat := {_lit_list_lean(wlits)}")
    lean_lines.append("")

    all_hc_clear = " ".join([f"hc{i}" for i in range(len(cones))] + ["hcones", "hcirc", "ho", "hni", "houts"])

    # Circuit-to-exp24Model theorem
    lean_lines.extend([
        "private lemma peel_cone {s : Nat → Bool} {inL outL gvs : List Nat} {spec : Nat → Nat}",
        "    {l : List (List Nat × List Nat × List Nat × (Nat → Nat))}",
        "    (h : ∀ a b g sp, (a, b, g, sp) ∈ (inL, outL, gvs, spec) :: l → word (b.map (litB s)) = sp (word (a.map (litB s)))) :",
        "    (word (outL.map (litB s)) = spec (word (inL.map (litB s)))) ∧",
        "    (∀ a b g sp, (a, b, g, sp) ∈ l → word (b.map (litB s)) = sp (word (a.map (litB s)))) :=",
        "  ⟨h inL outL gvs spec (List.Mem.head l), fun a b g sp hm => h a b g sp (List.Mem.tail _ hm)⟩",
        "",
        "set_option maxHeartbeats 0 in",
        "theorem exp24_spec (x : Nat) (hx : x < 2 ^ 24) :",
        "    circuit aagExp24 x = exp24Model x := by",
        "  obtain ⟨c, ho, hni, houts, hcirc, hcones⟩ :=",
        "    checkCircuitCones_sound dep aagExp24 24 25 wantSymsExp24 wantOutsExp24 exp24Cones checkExp24Cones",
        "  set s := c.wireVal x",
        "  have hs0 : s 0 = false := wireVal_zero c ho x",
        "  set a := x / 65536",
        "  set b := (x / 256) % 256",
        "  set c_in := x % 256",
        "  have ha_lt : a < 256 := by omega",
        "  have hb_lt : b < 256 := by omega",
        "  have hc_lt : c_in < 256 := by omega",
        "  have h_c0_in : word ((inputLits 0 4).map (litB s)) = c_in % 16 := by rw [word_inputLits c ho 0 4 x (by omega)]; omega",
        "  have h_c1_in : word ((inputLits 4 4).map (litB s)) = c_in / 16 := by rw [word_inputLits c ho 4 4 x (by omega)]; omega",
        "  have h_b_in  : word ((inputLits 8 8).map (litB s)) = b := by rw [word_inputLits c ho 8 8 x (by omega)]; omega",
        "  have h_a_in  : word ((inputLits 16 8).map (litB s)) = a := by rw [word_inputLits c ho 16 8 x (by omega)]; omega",
    ])
    lean_lines.append(
        "  have hall : ∀ a b g sp, (a, b, g, sp) ∈ exp24Cones → word (b.map (litB s)) = sp (word (a.map (litB s))) := fun a b g sp hm => hcones a b g sp hm x"
    )
    lean_lines.append("  unfold exp24Cones at hall")
    for i in range(len(cones)):
        lean_lines.append(f"  obtain ⟨hc{i}, hall⟩ := peel_cone hall")
    lean_lines.append("  clear hall")

    lean_lines.extend([
        "  have h_t0 : word (bus_t0.map (litB s)) = t0Tab a := by",
        "    have hi : c0_in = inputLits 16 8 := by decide",
        "    have ho' : c0_out = bus_t0 := by decide",
        "    rw [ho', hi, h_a_in] at hc0; exact hc0",
        "  have h_d1 : word (bus_d1.map (litB s)) = d1Tab b := by",
        "    have hi : c1_in = inputLits 8 8 := by decide",
        "    have ho' : c1_out = bus_d1 := by decide",
        "    rw [ho', hi, h_b_in] at hc1; exact hc1",
        "  have ht0_le : t0Tab a ≤ 2 ^ 28 := t0_le a ha_lt",
        "  have hd1_le : d1Tab b ≤ 2025264 := d1_le b hb_lt",
        "  set u := t0Tab a / 32",
        "  set v := d1Tab b",
        "  set u0 := u % 32; set u1 := (u / 32) % 32; set u2 := (u / 1024) % 32; set u3 := (u / 32768) % 32; set u4 := u / 1048576",
        "  set v0 := v % 32; set v1 := (v / 32) % 32; set v2 := (v / 1024) % 32; set v3 := (v / 32768) % 32; set v4 := v / 1048576",
        "  have hu_le : u ≤ 2 ^ 23 := by clear " + all_hc_clear + "; omega",
        "  have hv_lt : v < 2 ^ 21 := by clear " + all_hc_clear + "; omega",
        "  have hu0_lt : u0 < 32 := Nat.mod_lt _ (by decide)",
        "  have hu1_lt : u1 < 32 := Nat.mod_lt _ (by decide)",
        "  have hu2_lt : u2 < 32 := Nat.mod_lt _ (by decide)",
        "  have hu3_lt : u3 < 32 := Nat.mod_lt _ (by decide)",
        "  have hu4_lt : u4 < 16 := by clear " + all_hc_clear + "; omega",
        "  -- Extract u0..u4 from bus_t0 and v0..v4 from bus_d1",
        f"  have ht0_sp : bus_t0 = ({_lit_list_lean(t0_l[0:5])}) ++ ({_lit_list_lean(u_l[0:5])}) ++ ({_lit_list_lean(u_l[5:10])}) ++ ({_lit_list_lean(u_l[10:15])}) ++ ({_lit_list_lean(u_l[15:20])}) ++ ({_lit_list_lean(u_l[20:24])}) := by decide",
        f"  have hd1_sp : bus_d1 = ({_lit_list_lean(d1_l[0:5])}) ++ ({_lit_list_lean(d1_l[5:10])}) ++ ({_lit_list_lean(d1_l[10:15])}) ++ ({_lit_list_lean(d1_l[15:20])}) ++ [{v4_l}] := by decide",
        "  have h_u_limbs : word ((" + _lit_list_lean(u_l[0:5]) + ").map (litB s)) = u0 ∧ word ((" + _lit_list_lean(u_l[5:10]) + ").map (litB s)) = u1 ∧ word ((" + _lit_list_lean(u_l[10:15]) + ").map (litB s)) = u2 ∧ word ((" + _lit_list_lean(u_l[15:20]) + ").map (litB s)) = u3 ∧ word ((" + _lit_list_lean(u_l[20:24]) + ").map (litB s)) = u4 := by",
        f"    clear {all_hc_clear}",
        "    rw [ht0_sp] at h_t0; repeat rw [word_map_append] at h_t0",
        f"    have l0 := word_lt (({_lit_list_lean(t0_l[0:5])}).map (litB s))",
        f"    have l1 := word_lt (({_lit_list_lean(u_l[0:5])}).map (litB s))",
        f"    have l2 := word_lt (({_lit_list_lean(u_l[5:10])}).map (litB s))",
        f"    have l3 := word_lt (({_lit_list_lean(u_l[10:15])}).map (litB s))",
        f"    have l4 := word_lt (({_lit_list_lean(u_l[15:20])}).map (litB s))",
        "    simp only [List.length_append, List.length_map, List.length_cons, List.length_nil] at h_t0 l0 l1 l2 l3 l4",
        "    omega",
        "  obtain ⟨h_u0, h_u1, h_u2, h_u3, h_u4⟩ := h_u_limbs",
        "  have h_v_limbs : word ((" + _lit_list_lean(d1_l[0:5]) + ").map (litB s)) = v0 ∧ word ((" + _lit_list_lean(d1_l[5:10]) + ").map (litB s)) = v1 ∧ word ((" + _lit_list_lean(d1_l[10:15]) + ").map (litB s)) = v2 ∧ word ((" + _lit_list_lean(d1_l[15:20]) + ").map (litB s)) = v3 ∧ (bif litB s " + str(v4_l) + " then 1 else 0) = v4 := by",
        f"    clear {all_hc_clear}",
        "    rw [hd1_sp] at h_d1; repeat rw [word_map_append] at h_d1",
        f"    have l0 := word_lt (({_lit_list_lean(d1_l[0:5])}).map (litB s))",
        f"    have l1 := word_lt (({_lit_list_lean(d1_l[5:10])}).map (litB s))",
        f"    have l2 := word_lt (({_lit_list_lean(d1_l[10:15])}).map (litB s))",
        f"    have l3 := word_lt (({_lit_list_lean(d1_l[15:20])}).map (litB s))",
        f"    have lb := bit_le_one (litB s {v4_l})",
        "    simp only [List.length_append, List.length_map, List.length_cons, List.length_nil, List.map_singleton, word_singleton] at h_d1 l0 l1 l2 l3",
        "    omega",
        "  obtain ⟨h_v0, h_v1, h_v2, h_v3, h_v4⟩ := h_v_limbs",
        "  -- Assemble uv4 = if v4 = 0 then 0 else u",
        f"  have hu_4s : bus_t0 = ({_lit_list_lean(t0_l[0:5])}) ++ " + " ++ ".join(f"({_lit_list_lean(u_l[4*k:4*k+4])})" for k in range(6)) + " := by decide",
        "  have h_uv4 : word (bus_uv4.map (litB s)) = if v4 = 0 then 0 else u := by",
    ])
    for k in range(6):
        ci = cone_idx[f"uv4_s{k}"]
        lean_lines.extend([
            f"    have hm_{k} : word (({_lit_list_lean(wire_lits[f'uv4_s{k}'])}).map (litB s)) = if v4 = 0 then 0 else word (({_lit_list_lean(u_l[4*k:4*k+4])}).map (litB s)) := by",
            f"      have hi : c{ci}_in = ({_lit_list_lean(u_l[4*k:4*k+4])}) ++ [{v4_l}] := by decide",
            f"      have ho' : c{ci}_out = ({_lit_list_lean(wire_lits[f'uv4_s{k}'])}) := by decide",
            f"      rw [ho', hi, word_map_append] at hc{ci}",
            f"      have hlt := word_lt (({_lit_list_lean(u_l[4*k:4*k+4])}).map (litB s))",
            f"      simp only [c{ci}_spec, List.length_map, List.length_cons, List.length_nil, List.map_singleton, word_singleton, h_v4] at hc{ci} hlt",
            f"      have hlt16 : word (({_lit_list_lean(u_l[4*k:4*k+4])}).map (litB s)) < 16 := hlt",
            f"      rw [hc{ci}]",
            f"      change (if (word (({_lit_list_lean(u_l[4*k:4*k+4])}).map (litB s)) + 16 * v4) / 16 = 0 then 0 else (word (({_lit_list_lean(u_l[4*k:4*k+4])}).map (litB s)) + 16 * v4) % 16) = _",
            f"      rw [div_add_mul_of_lt hlt16, mod_add_mul_of_lt hlt16]",
        ])
    lean_lines.extend([
        f"    have huv_sp : bus_uv4 = " + " ++ ".join(f"({_lit_list_lean(wire_lits[f'uv4_s{k}'])})" for k in range(6)) + " := by decide",
        "    rw [huv_sp]; repeat rw [word_map_append]",
        "    rw [hm_0, hm_1, hm_2, hm_3, hm_4, hm_5]",
        "    rw [hu_4s] at h_t0; repeat rw [word_map_append] at h_t0",
        f"    have l0 := word_lt (({_lit_list_lean(t0_l[0:5])}).map (litB s))",
        f"    clear {all_hc_clear}",
        "    simp only [List.length_append, List.length_map, List.length_cons, List.length_nil] at h_t0 l0 ⊢",
        "    by_cases hv4z : v4 = 0 <;> simp only [hv4z, ↓reduceIte] <;> omega",
    ])

    # Prove all 14 p_d1 limb multipliers
    for mn, mod, ae, be, ow, wa, wb, rsh in meta["mults"]:
        ci = cone_idx[mn]
        pa = 1 << wa
        expr = f"({ae} * {be}) / {1 << rsh}" if rsh > 0 else f"{ae} * {be}"
        if rsh > 0:
            chg = f"((({ae} + {pa} * {be}) % {pa}) * (({ae} + {pa} * {be}) / {pa})) / {1 << rsh} = _"
        else:
            chg = f"(({ae} + {pa} * {be}) % {pa}) * (({ae} + {pa} * {be}) / {pa}) = _"
        lean_lines.extend([
            f"  have h_{mn} : word (bus_{mn}.map (litB s)) = {expr} := by",
            f"    have hi : c{ci}_in = ({_lit_list_lean(limb_lits[ae])}) ++ ({_lit_list_lean(limb_lits[be])}) := by decide",
            f"    have ho' : c{ci}_out = bus_{mn} := by decide",
            f"    rw [ho', hi, word_map_append, h_{ae}, h_{be}] at hc{ci}",
            f"    have hlen : ({_lit_list_lean(limb_lits[ae])} : List Nat).length = {wa} := rfl",
            f"    rw [hlen] at hc{ci}",
            f"    simp only [c{ci}_spec] at hc{ci}",
            f"    rw [hc{ci}]",
            f"    change {chg}",
            f"    rw [mod_add_mul_of_lt h{ae}_lt, div_add_mul_of_lt h{ae}_lt]",
        ])

    # Helper to emit ripple-adder proof cleanly (ZERO List.map/word unfolding in omega!)
    def emit_adder_proof(
        aname: str, u_bus: list[int], v_bus: list[int], u_val_tactics: list[str], v_val_tactics: list[str],
        u_expr: str, v_expr: str, bound_tactics: list[str] | None = None
    ) -> None:
        ainfo = meta["adders"][aname]
        out_name = ainfo["out"]
        drop_c = ainfo["drop_top_carry"]
        lean_lines.append(f"  have h_{out_name} : word (bus_{out_name}.map (litB s)) = ({u_expr}) + ({v_expr}) := by")
        prev_c = None
        hs_names = []
        u_parts = []
        v_parts = []
        o_parts = []
        for si, (sp, off, sw, has_cin, has_cout) in enumerate(ainfo["slices"]):
            ci = cone_idx[sp]
            u_sl = u_bus[off : off + sw]
            v_sl = v_bus[off : off + sw]
            u_parts.append(f"({_lit_list_lean(u_sl)})")
            v_parts.append(f"({_lit_list_lean(v_sl)})")
            o_parts.append(f"({_lit_list_lean(wire_lits[f'{sp}_s'])})")
            cin_t = f"(bif litB s {prev_c} then 1 else 0)" if has_cin else "0"
            rhs_sum = f"word (({_lit_list_lean(u_sl)}).map (litB s)) + word (({_lit_list_lean(v_sl)}).map (litB s)) + {cin_t}"
            rhs = rhs_sum if has_cout else f"({rhs_sum}) % {1 << sw}"
            lean_lines.extend([
                f"    have hs_{si} : word (c{ci}_out.map (litB s)) = {rhs} := by",
                f"      rw [hc{ci}]",
                f"      clear * - hs0",
                f"      simp only [c{ci}_spec, word_bit_div_mod]",
                f"      simp only [c{ci}_in, List.map, List.getD, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.getD_some, word, word_lit_const0 s hs0, cond_false, cond_true]",
                f"      try omega",
            ])
            if has_cout:
                co = wire_lits[f"{sp}_c"][0]
                lean_lines.extend([
                    f"    have hco_{si} : c{ci}_out = ({_lit_list_lean(wire_lits[f'{sp}_s'])}) ++ [{co}] := by decide",
                    f"    rw [hco_{si}, word_map_append] at hs_{si}",
                    f"    have hco_{si}_l : ({_lit_list_lean(wire_lits[f'{sp}_s'])} : List Nat).length = {sw} := rfl",
                    f"    rw [hco_{si}_l] at hs_{si}",
                    f"    simp only [List.map_singleton, word_singleton] at hs_{si}",
                ])
                prev_c = co
            else:
                lean_lines.extend([
                    f"    have hco_{si} : c{ci}_out = ({_lit_list_lean(wire_lits[f'{sp}_s'])}) := by decide",
                    f"    rw [hco_{si}] at hs_{si}",
                ])
                prev_c = None
            hs_names.append(f"hs_{si}")
        if not drop_c:
            o_parts.append(f"[{prev_c}]")
        lean_lines.append(f"    have h_o_eq : bus_{out_name} = {' ++ '.join(o_parts)} := by decide")
        lean_lines.append(f"    have h_u_eq : ({_lit_list_lean(u_bus)}) = {' ++ '.join(u_parts)} := by decide")
        lean_lines.append(f"    have h_v_eq : ({_lit_list_lean(v_bus)}) = {' ++ '.join(v_parts)} := by decide")
        lean_lines.append(f"    have h_u_val : word (({_lit_list_lean(u_bus)}).map (litB s)) = {u_expr} := by")
        if not any(t.startswith("clear ") for t in u_val_tactics):
            lean_lines.append(f"      clear {all_hc_clear}")
        lean_lines.extend("      " + t for t in u_val_tactics)
        lean_lines.append(f"    have h_v_val : word (({_lit_list_lean(v_bus)}).map (litB s)) = {v_expr} := by")
        if not any(t.startswith("clear ") for t in v_val_tactics):
            lean_lines.append(f"      clear {all_hc_clear}")
        lean_lines.extend("      " + t for t in v_val_tactics)
        if bound_tactics:
            lean_lines.extend("    " + t for t in bound_tactics)
        keep_final = " ".join(hs_names + ["h_u_val", "h_v_val"] + (["hlt"] if bound_tactics else []))
        lean_lines.extend([
            "    rw [h_o_eq]; rw [h_u_eq] at h_u_val; rw [h_v_eq] at h_v_val",
            "    repeat rw [word_map_append]",
            "    repeat rw [word_map_append] at h_u_val",
            "    repeat rw [word_map_append] at h_v_val",
            f"    clear * - {keep_final}",
            f"    simp only [List.length_append, List.length_cons, List.length_nil, List.map_singleton, word_singleton] at {' '.join(hs_names)} h_u_val h_v_val ⊢",
            "    omega",
        ])

    def emit_sub_proof(
        sname: str, a_bus: list[int], b_bus: list[int], init_bin_lit: int | None,
        a_val_tactics: list[str], b_val_tactics: list[str], a_expr: str, b_expr: str,
        init_bin_expr: str, le_tactics: list[str],
    ) -> None:
        sinfo = meta["subs"][sname]
        out_name = sinfo["out"]
        lean_lines.append(
            f"  have h_{out_name} : word (bus_{out_name}.map (litB s)) + ({b_expr}) + ({init_bin_expr}) = ({a_expr}) := by"
        )
        prev_b = init_bin_lit
        hs_names = []
        a_parts, b_parts, d_parts = [], [], []
        for si, (sp, off, sw, has_bin, has_bout) in enumerate(sinfo["slices"]):
            ci = cone_idx[sp]
            a_sl = a_bus[off : off + sw]
            b_sl = b_bus[off : off + sw]
            a_parts.append(f"({_lit_list_lean(a_sl)})")
            b_parts.append(f"({_lit_list_lean(b_sl)})")
            d_parts.append(f"({_lit_list_lean(wire_lits[f'{sp}_d'])})")
            bi_t = f"(bif litB s {prev_b} then 1 else 0)" if has_bin else "0"
            if has_bout:
                bo = wire_lits[f"{sp}_b"][0]
                hbi_line = [f"      have hbi := bit_le_one (litB s {prev_b})"] if has_bin else []
                keep_slice = "hcopy hlt_a hlt_b hlt_d hbo" + (" hbi" if has_bin else "")
                lean_lines.extend([
                    f"    have hs_{si} : word (({_lit_list_lean(wire_lits[f'{sp}_d'])}).map (litB s)) + word (({_lit_list_lean(b_sl)}).map (litB s)) + {bi_t} = word (({_lit_list_lean(a_sl)}).map (litB s)) + 16 * (bif litB s {bo} then 1 else 0) := by",
                    f"      have hco : c{ci}_out = ({_lit_list_lean(wire_lits[f'{sp}_d'])}) ++ [{bo}] := by decide",
                    f"      rw [hco, word_map_append] at hc{ci}",
                    f"      have hlen : ({_lit_list_lean(wire_lits[f'{sp}_d'])} : List Nat).length = 4 := rfl",
                    f"      rw [hlen] at hc{ci}",
                    f"      have hlt_a := word_lt (({_lit_list_lean(a_sl)}).map (litB s))",
                    f"      have hlt_b := word_lt (({_lit_list_lean(b_sl)}).map (litB s))",
                    f"      have hlt_d := word_lt (({_lit_list_lean(wire_lits[f'{sp}_d'])}).map (litB s))",
                    f"      have hbo := bit_le_one (litB s {bo})",
                    *hbi_line,
                    f"      simp only [c{ci}_spec, word_bit_div_mod] at hc{ci}",
                    f"      simp only [c{ci}_in, List.map, List.getD, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.getD_some, word, word_lit_const0 s hs0, List.map_singleton, word_singleton, List.length_map, List.length_cons, List.length_nil, cond_false, cond_true] at hc{ci} hlt_a hlt_b hlt_d ⊢",
                    f"      have hcopy := hc{ci}",
                    f"      clear * - {keep_slice}",
                    f"      split_ifs at hcopy <;> omega",
                ])
                prev_b = bo
            else:
                # Top 1-bit slice: d = (a + b + bin) % 2
                lean_lines.extend([
                    f"    have hs_{si} : word (({_lit_list_lean(wire_lits[f'{sp}_d'])}).map (litB s)) = (word (({_lit_list_lean(a_sl)}).map (litB s)) + word (({_lit_list_lean(b_sl)}).map (litB s)) + {bi_t}) % 2 := by",
                    f"      have hco : c{ci}_out = ({_lit_list_lean(wire_lits[f'{sp}_d'])}) := by decide",
                    f"      rw [hco] at hc{ci}",
                    f"      rw [hc{ci}]",
                    f"      clear * - hs0",
                    f"      simp only [c{ci}_spec, word_bit_div_mod]",
                    f"      simp only [c{ci}_in, List.map, List.getD, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.getD_some, word, word_lit_const0 s hs0, cond_false, cond_true]",
                    f"      try omega",
                ])
                prev_b = None
            hs_names.append(f"hs_{si}")
        lean_lines.append(f"    have h_o_eq : bus_{out_name} = {' ++ '.join(d_parts)} := by decide")
        lean_lines.append(f"    have h_a_eq : ({_lit_list_lean(a_bus)}) = {' ++ '.join(a_parts)} := by decide")
        lean_lines.append(f"    have h_b_eq : ({_lit_list_lean(b_bus)}) = {' ++ '.join(b_parts)} := by decide")
        lean_lines.append(f"    have h_a_val : word (({_lit_list_lean(a_bus)}).map (litB s)) = {a_expr} := by")
        if not any(t.startswith("clear ") for t in a_val_tactics):
            lean_lines.append(f"      clear {all_hc_clear}")
        lean_lines.extend("      " + t for t in a_val_tactics)
        lean_lines.append(f"    have h_b_val : word (({_lit_list_lean(b_bus)}).map (litB s)) = {b_expr} := by")
        if not any(t.startswith("clear ") for t in b_val_tactics):
            lean_lines.append(f"      clear {all_hc_clear}")
        lean_lines.extend("      " + t for t in b_val_tactics)
        lean_lines.extend("    " + t for t in le_tactics)
        # Need word_lt on every 4-bit d slice (so d_low < 2^(4*k)) + top 1-bit slices of a,b + prev_b <= 1!
        last_sp = sinfo["slices"][-1][0]
        last_off = sinfo["slices"][-1][1]
        prev_sp_b = wire_lits[f"{sinfo['slices'][-2][0]}_b"][0]
        hltd_names = []
        for si, (sp, off, sw, has_bin, has_bout) in enumerate(sinfo["slices"][:-1]):
            lean_lines.append(f"    have hltd_{si} := word_lt (({_lit_list_lean(wire_lits[f'{sp}_d'])}).map (litB s))")
            hltd_names.append(f"hltd_{si}")
        keep_sub = " ".join(hs_names + hltd_names + ["h_a_val", "h_b_val", "hle", "htop_a", "htop_b", "htop_bi", "hs0"] + (["hbi_eq"] if init_bin_lit is not None else []))
        lean_lines.extend([
            f"    have htop_a := word_lt (({_lit_list_lean(a_bus[last_off:last_off+1])}).map (litB s))",
            f"    have htop_b := word_lt (({_lit_list_lean(b_bus[last_off:last_off+1])}).map (litB s))",
            f"    have htop_bi := bit_le_one (litB s {prev_sp_b})",
            "    rw [h_o_eq]; rw [h_a_eq] at h_a_val; rw [h_b_eq] at h_b_val",
            "    repeat rw [word_map_append]",
            "    repeat rw [word_map_append] at h_a_val",
            "    repeat rw [word_map_append] at h_b_val",
            f"    clear * - {keep_sub}",
            f"    simp only [List.length_append, List.length_map, List.length_cons, List.length_nil, List.map_singleton, word_singleton, word_lit_const0 s hs0, cond_false, cond_true] at {' '.join(hs_names + hltd_names)} h_a_val h_b_val htop_a htop_b ⊢",
            "    omega",
        ])

    def pad_zero_tactic(src_bus_name: str, bus_lits: list[int], nzeros: int) -> list[str]:
        return [
            f"have hz : ({_lit_list_lean(bus_lits)}) = bus_{src_bus_name} ++ List.replicate {nzeros} 0 := by decide",
            f"rw [hz, word_map_append, word_zero_lits s hs0 {nzeros}, h_{src_bus_name}]; simp only [Nat.mul_zero, Nat.add_zero]; try omega",
        ]

    # Emit Stage 2 adder proofs
    D3 = "(u0 * v3) / 32 + (u1 * v2) / 32 + (u2 * v1) / 32 + (u3 * v0) / 32"
    D4 = "u1 * v3 + u2 * v2 + u3 * v1 + u4 * v0"
    D5 = "u2 * v3 + u3 * v2 + u4 * v1"
    D6 = "u3 * v3 + u4 * v2"
    D7 = "u4 * v3"
    UV4 = "(if v4 = 0 then 0 else u)"

    emit_adder_proof("d3a", wire_lits["pp03"], wire_lits["pp12"], ["exact h_pp03"], ["exact h_pp12"], "(u0 * v3) / 32", "(u1 * v2) / 32")
    emit_adder_proof("d3b", wire_lits["pp21"], wire_lits["pp30"], ["exact h_pp21"], ["exact h_pp30"], "(u2 * v1) / 32", "(u3 * v0) / 32")
    emit_adder_proof("d3", d3a, d3b, ["exact h_d3a_sum"], ["exact h_d3b_sum"], "(u0 * v3) / 32 + (u1 * v2) / 32", "(u2 * v1) / 32 + (u3 * v0) / 32")
    emit_adder_proof("d4a", wire_lits["pp13"], wire_lits["pp22"], ["exact h_pp13"], ["exact h_pp22"], "u1 * v3", "u2 * v2")
    emit_adder_proof("d4b", wire_lits["pp31"], wire_lits["pp40"] + [0], ["exact h_pp31"], pad_zero_tactic("pp40", wire_lits["pp40"] + [0], 1), "u3 * v1", "u4 * v0")
    emit_adder_proof("d4", d4a, d4b, ["exact h_d4a_sum"], ["exact h_d4b_sum"], "u1 * v3 + u2 * v2", "u3 * v1 + u4 * v0")
    emit_adder_proof(
        "d34", d4, d3 + [0] * 5, ["change word (bus_d4_sum.map (litB s)) = _; rw [h_d4_sum]; omega"], pad_zero_tactic("d3_sum", d3 + [0] * 5, 5),
        f"({D4})", f"({D3})",
        bound_tactics=[
            f"have hlt : ({D4}) + ({D3}) < 4096 := by",
            "  clear * - hu4_lt hv_lt",
            "  have := Nat.mul_le_mul (by omega : u0 ≤ 31) (by omega : v3 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u1 ≤ 31) (by omega : v2 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u2 ≤ 31) (by omega : v1 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u3 ≤ 31) (by omega : v0 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u1 ≤ 31) (by omega : v3 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u2 ≤ 31) (by omega : v2 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u3 ≤ 31) (by omega : v1 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u4 ≤ 15) (by omega : v0 ≤ 31)",
            "  omega",
        ],
    )
    emit_adder_proof("d5a", wire_lits["pp23"], wire_lits["pp32"], ["exact h_pp23"], ["exact h_pp32"], "u2 * v3", "u3 * v2")
    emit_adder_proof("d5", d5a, wire_lits["pp41"] + [0, 0], ["exact h_d5a_sum"], pad_zero_tactic("pp41", wire_lits["pp41"] + [0, 0], 2), "u2 * v3 + u3 * v2", "u4 * v1")
    emit_adder_proof("d6", wire_lits["pp33"], wire_lits["pp42"] + [0], ["exact h_pp33"], pad_zero_tactic("pp42", wire_lits["pp42"] + [0], 1), "u3 * v3", "u4 * v2")

    emit_adder_proof(
        "evh", d6, d34[10:12] + [0] * 9, ["exact h_d6_sum"],
        [
            f"have hz : ({_lit_list_lean(d34[10:12] + [0]*9)}) = ({_lit_list_lean(d34[10:12])}) ++ List.replicate 9 0 := by decide",
            f"have hsp : bus_d34_sum = ({_lit_list_lean(d34[0:10])}) ++ ({_lit_list_lean(d34[10:12])}) := by decide",
            "rw [hz, word_map_append, word_zero_lits s hs0 9]; simp only [Nat.mul_zero, Nat.add_zero]",
            "rw [hsp, word_map_append] at h_d34_sum",
            f"have hlt := word_lt (({_lit_list_lean(d34[0:10])}).map (litB s))",
            "clear * - h_d34_sum hlt",
            "simp only [List.length_map, List.length_cons, List.length_nil] at h_d34_sum hlt; omega",
        ],
        f"({D6})", f"(({D4}) + ({D3})) / 1024",
        bound_tactics=[
            f"have hlt : ({D6}) + (({D4}) + ({D3})) / 1024 < 2048 := by",
            "  clear * - hu4_lt hv_lt",
            "  have := Nat.mul_le_mul (by omega : u0 ≤ 31) (by omega : v3 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u1 ≤ 31) (by omega : v2 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u2 ≤ 31) (by omega : v1 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u3 ≤ 31) (by omega : v0 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u1 ≤ 31) (by omega : v3 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u2 ≤ 31) (by omega : v2 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u3 ≤ 31) (by omega : v1 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u4 ≤ 15) (by omega : v0 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u3 ≤ 31) (by omega : v3 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u4 ≤ 15) (by omega : v2 ≤ 31)",
            "  omega",
        ],
    )
    emit_adder_proof(
        "odh", wire_lits["pp43"], d5[10:12] + [0] * 7, ["exact h_pp43"],
        [
            f"have hz : ({_lit_list_lean(d5[10:12] + [0]*7)}) = ({_lit_list_lean(d5[10:12])}) ++ List.replicate 7 0 := by decide",
            f"have hsp : bus_d5_sum = ({_lit_list_lean(d5[0:10])}) ++ ({_lit_list_lean(d5[10:12])}) := by decide",
            "rw [hz, word_map_append, word_zero_lits s hs0 7]; simp only [Nat.mul_zero, Nat.add_zero]",
            "rw [hsp, word_map_append] at h_d5_sum",
            f"have hlt := word_lt (({_lit_list_lean(d5[0:10])}).map (litB s))",
            "clear * - h_d5_sum hlt",
            "simp only [List.length_map, List.length_cons, List.length_nil] at h_d5_sum hlt; omega",
        ],
        f"({D7})", f"({D5}) / 1024",
        bound_tactics=[
            f"have hlt : ({D7}) + ({D5}) / 1024 < 512 := by",
            "  clear * - hu4_lt hv_lt",
            "  have := Nat.mul_le_mul (by omega : u2 ≤ 31) (by omega : v3 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u3 ≤ 31) (by omega : v2 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u4 ≤ 15) (by omega : v1 ≤ 31)",
            "  have := Nat.mul_le_mul (by omega : u4 ≤ 15) (by omega : v3 ≤ 31)",
            "  omega",
        ],
    )

    # Assemble ev_bus and od_bus
    EV_E = f"({D3}) + ({D4}) + 1024 * ({D6})"
    OD_E = f"({D5}) + 1024 * ({D7})"
    PD1_E = f"({D3}) + ({D4}) + 32 * ({D5}) + 1024 * ({D6}) + 32768 * ({D7}) + {UV4}"
    lean_lines.extend([
        f"  have h_ev_bus : word (bus_ev_bus.map (litB s)) = {EV_E} := by",
        f"    have hsp : bus_ev_bus = ({_lit_list_lean(d34[0:10])}) ++ bus_evh_sum := by decide",
        f"    have hd34s : bus_d34_sum = ({_lit_list_lean(d34[0:10])}) ++ ({_lit_list_lean(d34[10:12])}) := by decide",
        "    rw [hsp, word_map_append, h_evh_sum]",
        "    rw [hd34s, word_map_append] at h_d34_sum",
        f"    have hlt := word_lt (({_lit_list_lean(d34[0:10])}).map (litB s))",
        "    clear * - h_d34_sum hlt",
        "    simp only [List.length_map, List.length_cons, List.length_nil] at h_d34_sum hlt ⊢; omega",
        f"  have h_od_bus : word (bus_od_bus.map (litB s)) = {OD_E} := by",
        f"    have hsp : bus_od_bus = ({_lit_list_lean(d5[0:10])}) ++ bus_odh_sum := by decide",
        f"    have hd5s : bus_d5_sum = ({_lit_list_lean(d5[0:10])}) ++ ({_lit_list_lean(d5[10:12])}) := by decide",
        "    rw [hsp, word_map_append, h_odh_sum]",
        "    rw [hd5s, word_map_append] at h_d5_sum",
        f"    have hlt := word_lt (({_lit_list_lean(d5[0:10])}).map (litB s))",
        "    clear * - h_d5_sum hlt",
        "    simp only [List.length_map, List.length_cons, List.length_nil] at h_d5_sum hlt ⊢; omega",
        "  -- Bound p_d1 <= (u * v) / 2^20 < 2^24 and p_d1 <= t0Tab a",
        f"  have h_pd1_le_uv : {PD1_E} ≤ (u * v) / 2 ^ 20 := by",
        "    clear * - hv_lt",
        "    have hdu : u = u0 + 32 * u1 + 1024 * u2 + 32768 * u3 + 1048576 * u4 := by omega",
        "    have hdv : v = v0 + 32 * v1 + 1024 * v2 + 32768 * v3 + 1048576 * v4 := by omega",
        "    have huv4_eq : (if v4 = 0 then 0 else u) = u * v4 := by",
        "      by_cases h : v4 = 0",
        "      · simp [h]",
        "      · have hv1 : v4 = 1 := by omega",
        "        simp [h, hv1]",
        "    rw [huv4_eq]",
        "    have hprod : u * v = (u0 * v0 + 32 * (u0 * v1 + u1 * v0) + 1024 * (u0 * v2 + u1 * v1 + u2 * v0))",
        "      + 32768 * (u0 * v3 + u1 * v2 + u2 * v1 + u3 * v0)",
        "      + 1048576 * ((u1 * v3 + u2 * v2 + u3 * v1 + u4 * v0) + 32 * (u2 * v3 + u3 * v2 + u4 * v1)",
        "        + 1024 * (u3 * v3 + u4 * v2) + 32768 * (u4 * v3) + u * v4) := by",
        "      calc u * v = u * ((v0 + 32 * v1 + 1024 * v2 + 32768 * v3) + 1048576 * v4) := by rw [show v = (v0 + 32 * v1 + 1024 * v2 + 32768 * v3) + 1048576 * v4 by omega]",
        "        _ = u * (v0 + 32 * v1 + 1024 * v2 + 32768 * v3) + u * (1048576 * v4) := Nat.mul_add _ _ _",
        "        _ = (u0 + 32 * u1 + 1024 * u2 + 32768 * u3 + 1048576 * u4) * (v0 + 32 * v1 + 1024 * v2 + 32768 * v3) + u * (1048576 * v4) := by rw [← hdu]",
        "        _ = _ := by ring",
        "    clear * - hprod; omega",
        "  have h_uv_le : (u * v) / 2 ^ 20 ≤ 16202112 := by",
        "    clear * - hu_le hd1_le",
        "    have := Nat.mul_le_mul hu_le hd1_le; omega",
        f"  have h_pd1_le_t0 : {PD1_E} ≤ t0Tab a := by",
        "    clear * - h_pd1_le_uv hd1_le",
        "    have := Nat.mul_le_mul (by omega : u ≤ t0Tab a / 32) hd1_le",
        "    have h2 : (t0Tab a / 32) * 2025264 ≤ t0Tab a * 2025264 / 32 := by omega",
        "    omega",
    ])

    emit_adder_proof(
        "pd1h", ev_bus[5:21] + [0, 0, 0], od_bus,
        [
            f"have hz : ({_lit_list_lean(ev_bus[5:21] + [0,0,0])}) = ({_lit_list_lean(ev_bus[5:21])}) ++ List.replicate 3 0 := by decide",
            f"have hsp : bus_ev_bus = ({_lit_list_lean(ev_bus[0:5])}) ++ ({_lit_list_lean(ev_bus[5:21])}) := by decide",
            "rw [hz, word_map_append, word_zero_lits s hs0 3]; simp only [Nat.mul_zero, Nat.add_zero]",
            "rw [hsp, word_map_append] at h_ev_bus",
            f"have hlt := word_lt (({_lit_list_lean(ev_bus[0:5])}).map (litB s))",
            "clear * - h_ev_bus hlt",
            "simp only [List.length_map, List.length_cons, List.length_nil] at h_ev_bus hlt; omega",
        ],
        ["exact h_od_bus"],
        f"({EV_E}) / 32", f"({OD_E})",
        bound_tactics=[f"have hlt : ({EV_E}) / 32 + ({OD_E}) < 2 ^ 19 := by clear * - h_pd1_le_uv h_uv_le; omega"],
    )
    lean_lines.extend([
        f"  have h_pd1_a : word (bus_pd1_a.map (litB s)) = ({EV_E}) + 32 * ({OD_E}) := by",
        f"    have hsp : bus_pd1_a = ({_lit_list_lean(ev_bus[0:5])}) ++ bus_pd1h_sum := by decide",
        f"    have hevs : bus_ev_bus = ({_lit_list_lean(ev_bus[0:5])}) ++ ({_lit_list_lean(ev_bus[5:21])}) := by decide",
        "    rw [hsp, word_map_append, h_pd1h_sum]",
        "    rw [hevs, word_map_append] at h_ev_bus",
        f"    have hlt := word_lt (({_lit_list_lean(ev_bus[0:5])}).map (litB s))",
        "    clear * - h_ev_bus hlt",
        "    simp only [List.length_map, List.length_cons, List.length_nil] at h_ev_bus hlt ⊢; omega",
    ])
    emit_adder_proof(
        "pd1", pd1_a, uv4_l, ["exact h_pd1_a"], ["exact h_uv4"],
        f"({EV_E}) + 32 * ({OD_E})", f"{UV4}",
        bound_tactics=[f"have hlt : ({EV_E}) + 32 * ({OD_E}) + {UV4} < 2 ^ 24 := by clear * - h_pd1_le_uv h_uv_le; omega"],
    )

    # Stage 3: p1 = t0 - pd1_sum
    emit_sub_proof(
        "p1", t0_l, pd1 + [0] * 5, None,
        ["exact h_t0"], pad_zero_tactic("pd1_sum", pd1 + [0] * 5, 5),
        "t0Tab a", f"({PD1_E})", "0",
        le_tactics=[f"have hle : ({PD1_E}) + 0 ≤ t0Tab a := by clear * - h_pd1_le_t0; omega"],
    )

    # Extract q0, q1, q2 from p1_diff
    lean_lines.extend([
        f"  set p1_val := t0Tab a - ({PD1_E})",
        "  have hp1_eq : word (bus_p1_diff.map (litB s)) = p1_val := by clear * - h_p1_diff; omega",
        "  have hp1_le : p1_val ≤ 2 ^ 28 := by clear * - ht0_le; omega",
        "  set q := p1_val / 16384",
        "  set q0 := q % 32; set q1 := (q / 32) % 32; set q2 := q / 1024",
        "  set c0 := c_in % 16; set c1 := c_in / 16",
        "  have hq_le : q ≤ 16384 := by clear * - hp1_le; omega",
        "  have hq0_lt : q0 < 32 := Nat.mod_lt _ (by decide)",
        "  have hq1_lt : q1 < 32 := Nat.mod_lt _ (by decide)",
        "  have hq2_lt : q2 < 32 := by clear * - hq_le; omega",
        f"  have hp1_sp : bus_p1_diff = ({_lit_list_lean(p1[0:14])}) ++ ({_lit_list_lean(p1[14:19])}) ++ ({_lit_list_lean(p1[19:24])}) ++ ({_lit_list_lean(p1[24:29])}) := by decide",
        "  have h_q_limbs : word ((" + _lit_list_lean(p1[14:19]) + ").map (litB s)) = q0 ∧ word ((" + _lit_list_lean(p1[19:24]) + ").map (litB s)) = q1 ∧ word ((" + _lit_list_lean(p1[24:29]) + ").map (litB s)) = q2 := by",
        f"    clear {all_hc_clear}",
        "    rw [hp1_sp] at hp1_eq; repeat rw [word_map_append] at hp1_eq",
        f"    have l0 := word_lt (({_lit_list_lean(p1[0:14])}).map (litB s))",
        f"    have l1 := word_lt (({_lit_list_lean(p1[14:19])}).map (litB s))",
        f"    have l2 := word_lt (({_lit_list_lean(p1[19:24])}).map (litB s))",
        "    simp only [List.length_append, List.length_map, List.length_cons, List.length_nil] at hp1_eq l0 l1 l2",
        "    omega",
        "  obtain ⟨h_q0, h_q1, h_q2⟩ := h_q_limbs",
    ])
    lean_lines.append("  have h_c0 : word ((" + _lit_list_lean(c_lits[0:4]) + ").map (litB s)) = c0 := by exact h_c0_in")
    lean_lines.append("  have h_c1 : word ((" + _lit_list_lean(c_lits[4:8]) + ").map (litB s)) = c1 := by exact h_c1_in")

    # Stage 4: 6 tail limb mults
    for mn, mod, ae, be, ow, wa, wb, rsh in meta["tail_mults"]:
        ci = cone_idx[mn]
        pa = 1 << wa
        expr = f"({ae} * {be}) / {1 << rsh}" if rsh > 0 else f"{ae} * {be}"
        if rsh > 0:
            chg = f"((({ae} + {pa} * {be}) % {pa}) * (({ae} + {pa} * {be}) / {pa})) / {1 << rsh} = _"
        else:
            chg = f"(({ae} + {pa} * {be}) % {pa}) * (({ae} + {pa} * {be}) / {pa}) = _"
        lean_lines.extend([
            f"  have h_{mn} : word (bus_{mn}.map (litB s)) = {expr} := by",
            f"    have hi : c{ci}_in = ({_lit_list_lean(limb_lits[ae])}) ++ ({_lit_list_lean(limb_lits[be])}) := by decide",
            f"    have ho' : c{ci}_out = bus_{mn} := by decide",
            f"    rw [ho', hi, word_map_append, h_{ae}, h_{be}] at hc{ci}",
            f"    have hlen : ({_lit_list_lean(limb_lits[ae])} : List Nat).length = {wa} := rfl",
            f"    rw [hlen] at hc{ci}",
            f"    simp only [c{ci}_spec] at hc{ci}",
            f"    rw [hc{ci}]",
            f"    change {chg}",
            f"    rw [mod_add_mul_of_lt h{ae}_lt, div_add_mul_of_lt h{ae}_lt]",
        ])

    # Stage 4 adders
    TA = "(q0 * c1) / 4 + (q0 * c0) / 64"
    TB = "(q1 * c0) / 2 + (" + TA + ")"
    TC = "q1 * c1 + 2 * (q2 * c0)"
    TD = f"({TB}) + 8 * ({TC})"
    TAIL = f"({TD}) + 256 * (q2 * c1)"

    emit_adder_proof(
        "ta", wire_lits["t01"], wire_lits["t00"] + [0] * 4,
        ["exact h_t01"], pad_zero_tactic("t00", wire_lits["t00"] + [0] * 4, 4),
        "(q0 * c1) / 4", "(q0 * c0) / 64",
        bound_tactics=[
            "have hlt : (q0 * c1) / 4 + (q0 * c0) / 64 < 128 := by",
            "  clear * - hc_lt",
            "  have := Nat.mul_le_mul (by omega : q0 ≤ 31) (by omega : c1 ≤ 15)",
            "  have := Nat.mul_le_mul (by omega : q0 ≤ 31) (by omega : c0 ≤ 15); omega",
        ],
    )
    emit_adder_proof("tb", wire_lits["t10"], ta + [0], ["exact h_t10"], pad_zero_tactic("ta_sum", ta + [0], 1), "(q1 * c0) / 2", f"({TA})")
    emit_adder_proof(
        "tch", wire_lits["t11"][1:9] + [0], wire_lits["t20"],
        [
            f"have hz : ({_lit_list_lean(wire_lits['t11'][1:9] + [0])}) = ({_lit_list_lean(wire_lits['t11'][1:9])}) ++ List.replicate 1 0 := by decide",
            f"have hsp : bus_t11 = [{wire_lits['t11'][0]}] ++ ({_lit_list_lean(wire_lits['t11'][1:9])}) := by decide",
            "rw [hz, word_map_append, word_zero_lits s hs0 1]; simp only [Nat.mul_zero, Nat.add_zero]",
            "rw [hsp, word_map_append] at h_t11",
            f"have hlt := word_lt ([{wire_lits['t11'][0]}].map (litB s))",
            "clear * - h_t11 hlt",
            "simp only [List.length_map, List.length_cons, List.length_nil] at h_t11 hlt; omega",
        ],
        ["exact h_t20"],
        "(q1 * c1) / 2", "q2 * c0",
    )
    lean_lines.extend([
        f"  have h_tc_bus : word (bus_tc_bus.map (litB s)) = {TC} := by",
        f"    have hsp : bus_tc_bus = [{wire_lits['t11'][0]}] ++ bus_tch_sum := by decide",
        f"    have ht11s : bus_t11 = [{wire_lits['t11'][0]}] ++ ({_lit_list_lean(wire_lits['t11'][1:9])}) := by decide",
        "    rw [hsp, word_map_append, h_tch_sum]",
        "    rw [ht11s, word_map_append] at h_t11",
        f"    have hlt := word_lt ([{wire_lits['t11'][0]}].map (litB s))",
        "    clear * - h_t11 hlt",
        "    simp only [List.length_map, List.length_cons, List.length_nil] at h_t11 hlt ⊢; omega",
    ])
    emit_adder_proof(
        "tdh", tb[3:9] + [0] * 5, tc_bus,
        [
            f"have hz : ({_lit_list_lean(tb[3:9] + [0]*5)}) = ({_lit_list_lean(tb[3:9])}) ++ List.replicate 5 0 := by decide",
            f"have hsp : bus_tb_sum = ({_lit_list_lean(tb[0:3])}) ++ ({_lit_list_lean(tb[3:9])}) := by decide",
            "rw [hz, word_map_append, word_zero_lits s hs0 5]; simp only [Nat.mul_zero, Nat.add_zero]",
            "rw [hsp, word_map_append] at h_tb_sum",
            f"have hlt := word_lt (({_lit_list_lean(tb[0:3])}).map (litB s))",
            "clear * - h_tb_sum hlt",
            "simp only [List.length_map, List.length_cons, List.length_nil] at h_tb_sum hlt; omega",
        ],
        ["exact h_tc_bus"],
        f"({TB}) / 8", f"({TC})",
        bound_tactics=[
            f"have hlt : ({TB}) / 8 + ({TC}) < 2048 := by",
            "  clear * - hq_le hc_lt",
            "  have := Nat.mul_le_mul (by omega : q0 ≤ 31) (by omega : c0 ≤ 15)",
            "  have := Nat.mul_le_mul (by omega : q0 ≤ 31) (by omega : c1 ≤ 15)",
            "  have := Nat.mul_le_mul (by omega : q1 ≤ 31) (by omega : c0 ≤ 15)",
            "  have := Nat.mul_le_mul (by omega : q1 ≤ 31) (by omega : c1 ≤ 15)",
            "  have := Nat.mul_le_mul (by omega : q2 ≤ 16) (by omega : c0 ≤ 15); omega",
        ],
    )
    lean_lines.extend([
        f"  have h_td_bus : word (bus_td_bus.map (litB s)) = {TD} := by",
        f"    have hsp : bus_td_bus = ({_lit_list_lean(tb[0:3])}) ++ bus_tdh_sum := by decide",
        f"    have htbs : bus_tb_sum = ({_lit_list_lean(tb[0:3])}) ++ ({_lit_list_lean(tb[3:9])}) := by decide",
        "    rw [hsp, word_map_append, h_tdh_sum]",
        "    rw [htbs, word_map_append] at h_tb_sum",
        f"    have hlt := word_lt (({_lit_list_lean(tb[0:3])}).map (litB s))",
        "    clear * - h_tb_sum hlt",
        "    simp only [List.length_map, List.length_cons, List.length_nil] at h_tb_sum hlt ⊢; omega",
    ])
    emit_adder_proof(
        "tlh", td_bus[8:14] + [0] * 3, wire_lits["t21"],
        [
            f"have hz : ({_lit_list_lean(td_bus[8:14] + [0]*3)}) = ({_lit_list_lean(td_bus[8:14])}) ++ List.replicate 3 0 := by decide",
            f"have hsp : bus_td_bus = ({_lit_list_lean(td_bus[0:8])}) ++ ({_lit_list_lean(td_bus[8:14])}) := by decide",
            "rw [hz, word_map_append, word_zero_lits s hs0 3]; simp only [Nat.mul_zero, Nat.add_zero]",
            "rw [hsp, word_map_append] at h_td_bus",
            f"have hlt := word_lt (({_lit_list_lean(td_bus[0:8])}).map (litB s))",
            "clear * - h_td_bus hlt",
            "simp only [List.length_map, List.length_cons, List.length_nil] at h_td_bus hlt; omega",
        ],
        ["exact h_t21"],
        f"({TD}) / 256", "q2 * c1",
        bound_tactics=[
            f"have hlt : ({TD}) / 256 + q2 * c1 < 512 := by",
            "  clear * - hq_le hc_lt",
            "  have := Nat.mul_le_mul (by omega : q0 ≤ 31) (by omega : c0 ≤ 15)",
            "  have := Nat.mul_le_mul (by omega : q0 ≤ 31) (by omega : c1 ≤ 15)",
            "  have := Nat.mul_le_mul (by omega : q1 ≤ 31) (by omega : c0 ≤ 15)",
            "  have := Nat.mul_le_mul (by omega : q1 ≤ 31) (by omega : c1 ≤ 15)",
            "  have := Nat.mul_le_mul (by omega : q2 ≤ 16) (by omega : c0 ≤ 15)",
            "  have := Nat.mul_le_mul (by omega : q2 ≤ 16) (by omega : c1 ≤ 15); omega",
        ],
    )
    lean_lines.extend([
        f"  have h_tail_bus : word (bus_tail_bus.map (litB s)) = {TAIL} := by",
        f"    have hsp : bus_tail_bus = ({_lit_list_lean(td_bus[0:8])}) ++ bus_tlh_sum := by decide",
        f"    have htds : bus_td_bus = ({_lit_list_lean(td_bus[0:8])}) ++ ({_lit_list_lean(td_bus[8:14])}) := by decide",
        "    rw [hsp, word_map_append, h_tlh_sum]",
        "    rw [htds, word_map_append] at h_td_bus",
        f"    have hlt := word_lt (({_lit_list_lean(td_bus[0:8])}).map (litB s))",
        "    clear * - h_td_bus hlt",
        "    simp only [List.length_map, List.length_cons, List.length_nil] at h_td_bus hlt ⊢; omega",
        f"  set tail_val := {TAIL}",
        "  have h_tail_le_p1 : tail_val ≤ p1_val := by",
        "    clear * - hc_lt",
        "    have hdq : q = q0 + 32 * q1 + 1024 * q2 := by omega",
        "    have hdc : c_in = c0 + 16 * c1 := by omega",
        "    have hqc : q * c_in = q0 * c0 + 16 * (q0 * c1) + 32 * (q1 * c0) + 512 * (q1 * c1) + 1024 * (q2 * c0) + 16384 * (q2 * c1) := by",
        "      calc q * c_in = (q0 + 32 * q1 + 1024 * q2) * (c0 + 16 * c1) := by conv_lhs => rw [hdq, hdc]",
        "        _ = _ := by ring",
        "    have htle : tail_val ≤ (q * c_in) / 64 := by clear * - hqc; omega",
        "    have hqm : q * c_in ≤ q * 255 := Nat.mul_le_mul_left q (by omega)",
        "    clear * - htle hqm; omega",
    ])

    # Stage 5: y_b0 and y = (p1 - tail) / 16
    ci_b0 = cone_idx["y_b0"]
    yb0_lit = yb0_out[0]
    lean_lines.extend([
        f"  have h_yb0 : (bif litB s {yb0_lit} then 1 else 0) = if p1_val % 16 < tail_val % 16 then 1 else 0 := by",
        f"    have hp1s : bus_p1_diff = ({_lit_list_lean(p1[0:4])}) ++ ({_lit_list_lean(p1[4:29])}) := by decide",
        f"    have htls : bus_tail_bus = ({_lit_list_lean(tail_bus[0:4])}) ++ ({_lit_list_lean(tail_bus[4:17])}) := by decide",
        "    rw [hp1s, word_map_append] at hp1_eq",
        "    rw [htls, word_map_append] at h_tail_bus",
        f"    have hlt1 := word_lt (({_lit_list_lean(p1[0:4])}).map (litB s))",
        f"    have hlt2 := word_lt (({_lit_list_lean(tail_bus[0:4])}).map (litB s))",
        f"    have hco : c{ci_b0}_out = [{yb0_lit}] := by decide",
        f"    rw [hco] at hc{ci_b0}",
        f"    simp only [c{ci_b0}_spec, word_bit_div_mod] at hc{ci_b0}",
        f"    simp only [c{ci_b0}_in, List.map, List.getD, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.getD_some, word, word_lit_const0 s hs0, List.map_singleton, word_singleton, List.length_map, List.length_cons, List.length_nil, cond_false, cond_true] at hc{ci_b0} hp1_eq h_tail_bus hlt1 hlt2",
        f"    have hcopy := hc{ci_b0}",
        "    clear * - hcopy hp1_eq h_tail_bus hlt1 hlt2",
        f"    have hmod1 : word (({_lit_list_lean(p1[0:4])}).map (litB s)) = p1_val % 16 := by",
        "      simp only [List.map, word] at hp1_eq hlt1 ⊢; omega",
        f"    have hmod2 : word (({_lit_list_lean(tail_bus[0:4])}).map (litB s)) = tail_val % 16 := by",
        "      simp only [List.map, word] at h_tail_bus hlt2 ⊢; omega",
        "    simp only [List.map, word] at hmod1 hmod2",
        "    rw [hcopy]",
        "    split_ifs <;> omega",
    ])
    emit_sub_proof(
        "y", p1[4:29], tail_bus[4:17] + [0] * 12, yb0_lit,
        [
            f"have hp1s : bus_p1_diff = ({_lit_list_lean(p1[0:4])}) ++ ({_lit_list_lean(p1[4:29])}) := by decide",
            "rw [hp1s, word_map_append] at hp1_eq",
            f"have hlt := word_lt (({_lit_list_lean(p1[0:4])}).map (litB s))",
            "clear * - hp1_eq hlt",
            "simp only [List.length_map, List.length_cons, List.length_nil] at hp1_eq hlt; omega",
        ],
        [
            f"have hz : ({_lit_list_lean(tail_bus[4:17] + [0]*12)}) = ({_lit_list_lean(tail_bus[4:17])}) ++ List.replicate 12 0 := by decide",
            f"have htls : bus_tail_bus = ({_lit_list_lean(tail_bus[0:4])}) ++ ({_lit_list_lean(tail_bus[4:17])}) := by decide",
            "rw [hz, word_map_append, word_zero_lits s hs0 12]; simp only [Nat.mul_zero, Nat.add_zero]",
            "rw [htls, word_map_append] at h_tail_bus",
            f"have hlt := word_lt (({_lit_list_lean(tail_bus[0:4])}).map (litB s))",
            "clear * - h_tail_bus hlt",
            "simp only [List.length_map, List.length_cons, List.length_nil] at h_tail_bus hlt; omega",
        ],
        "p1_val / 16", "tail_val / 16", "(if p1_val % 16 < tail_val % 16 then 1 else 0)",
        le_tactics=[
            f"have hbi_eq : (bif litB s {yb0_lit} then 1 else 0) = if p1_val % 16 < tail_val % 16 then 1 else 0 := h_yb0",
            "have hle : tail_val / 16 + (if p1_val % 16 < tail_val % 16 then 1 else 0) ≤ p1_val / 16 := by clear * - h_tail_le_p1; split_ifs <;> omega",
        ],
    )
    # Wait: in emit_sub_proof for `y`, hs_0 has `(bif litB s yb0_lit then 1 else 0)` while the goal has `(if p1_val % 16 < tail_val % 16 then 1 else 0)` -> h_yb0 links them!
    # Check: `h_yb0` is in context when `omega` runs inside `emit_sub_proof("y")`!

    lean_lines.extend([
        "  rw [hcirc]",
        "  have hwo : wantOutsExp24 = bus_y_diff := by decide",
        "  change word (wantOutsExp24.map (litB s)) = _",
        "  rw [hwo]",
        "  dsimp only [exp24Model]",
        "  have htail_norm : tail_val = (q0 * c0) / 64 + (q0 * c1) / 4 + (q1 * c0) / 2 + 8 * (q1 * c1) + 16 * (q2 * c0) + 256 * (q2 * c1) := by",
        "    dsimp only [tail_val]; ring",
        "  have hgoal : word (bus_y_diff.map (litB s)) = (p1_val - tail_val) / 16 := by",
        "    clear * - h_y_diff h_tail_le_p1; split_ifs at h_y_diff <;> omega",
        "  rw [htail_norm] at hgoal",
        "  simpa only [a, b, c_in, u, v, u0, u1, u2, u3, u4, v0, v1, v2, v3, v4, p1_val, q, q0, q1, q2, c0, c1] using hgoal",
        "",
    ])

    # Real-Analysis section: prove `∀ x < 2^24, |(circuit aagExp24 x : ℝ) / 2^24 - Real.exp (-(x : ℝ) / 2^20)| ≤ 1 / 2^23`
    lean_lines.extend([
        "/-! ### Real-Analysis Proof: `T0`, `D1` Certified 48-bit Brackets + `c` Taylor Bound -> `≤ 1 / 2^23` (`2.0 ULP`) -/",
        "",
        f"def r0Lo : Nat := {r0_lo}",
        f"def r0Hi : Nat := {r0_hi}",
        f"def r1Lo : Nat := {r1_lo}",
        f"def r1Hi : Nat := {r1_hi}",
        "",
        "private lemma exp_neg_inv16_bounds :",
        "    (r0Lo : ℝ) / 2 ^ 48 ≤ Real.exp (-(1 / 16 : ℝ)) ∧ Real.exp (-(1 / 16 : ℝ)) ≤ (r0Hi : ℝ) / 2 ^ 48 := by",
        "  have hb := Real.exp_bound (x := -(1 / 16 : ℝ)) (n := 14) (by norm_num [abs_le]) (by norm_num)",
        "  rw [abs_le] at hb",
        "  norm_num [Finset.sum_range_succ, Finset.sum_range_zero, Nat.factorial, abs_of_pos, abs_of_neg, r0Lo, r0Hi] at hb ⊢",
        "  constructor <;> linarith",
        "",
        "private lemma exp_neg_inv4096_bounds :",
        "    (r1Lo : ℝ) / 2 ^ 48 ≤ Real.exp (-(1 / 4096 : ℝ)) ∧ Real.exp (-(1 / 4096 : ℝ)) ≤ (r1Hi : ℝ) / 2 ^ 48 := by",
        "  have hb := Real.exp_bound (x := -(1 / 4096 : ℝ)) (n := 6) (by norm_num [abs_le]) (by norm_num)",
        "  rw [abs_le] at hb",
        "  norm_num [Finset.sum_range_succ, Finset.sum_range_zero, Nat.factorial, abs_of_pos, abs_of_neg, r1Lo, r1Hi] at hb ⊢",
        "  constructor <;> linarith",
        "",
        "-- Check |t0Tab a / 2^28 - exp(-a/16)| <= 1 / 2^28 (actually <= 3 / 2^30) for all a < 256",
        "def checkT0All : Nat → Nat → Nat → Nat → Bool",
        "  | 0, _, _, _ => true",
        "  | n + 1, a, elo, ehi =>",
        "    let t := t0Tab a",
        "    -- Require (t * 2^20 - 3 * 2^18) <= elo and ehi <= (t * 2^20 + 3 * 2^18) -> |t/2^28 - e| <= 3/2^30",
        "    let ok := decide (t * 2 ^ 20 ≤ elo + 3 * 2 ^ 18 ∧ ehi ≤ t * 2 ^ 20 + 3 * 2 ^ 18)",
        "    let elo' := (elo * r0Lo) / 2 ^ 48",
        "    let ehi' := (ehi * r0Hi + 2 ^ 48 - 1) / 2 ^ 48",
        "    ok && checkT0All n (a + 1) elo' ehi'",
        "",
        "def checkD1All : Nat → Nat → Nat → Nat → Bool",
        "  | 0, _, _, _ => true",
        "  | n + 1, b, elo, ehi =>",
        "    let d := d1Tab b",
        "    -- 1 - d/2^25 = (2^25 - d) / 2^25; require |(2^25 - d)/2^25 - e| <= 3 / 2^27",
        "    let ok := decide (d ≤ 2 ^ 25 ∧ (2 ^ 25 - d) * 2 ^ 23 ≤ elo + 3 * 2 ^ 21 ∧ ehi ≤ (2 ^ 25 - d) * 2 ^ 23 + 3 * 2 ^ 21)",
        "    let elo' := (elo * r1Lo) / 2 ^ 48",
        "    let ehi' := (ehi * r1Hi + 2 ^ 48 - 1) / 2 ^ 48",
        "    ok && checkD1All n (b + 1) elo' ehi'",
        "",
        "theorem t0AllOk : checkT0All 256 0 (2 ^ 48) (2 ^ 48) = true := by decide +kernel",
        "theorem d1AllOk : checkD1All 256 0 (2 ^ 48) (2 ^ 48) = true := by decide +kernel",
        "",
        "private lemma checkT0All_sound (n a elo ehi : Nat)",
        "    (hlo : (elo : ℝ) / 2 ^ 48 ≤ Real.exp (-(a : ℝ) / 16))",
        "    (hhi : Real.exp (-(a : ℝ) / 16) ≤ (ehi : ℝ) / 2 ^ 48)",
        "    (hok : checkT0All n a elo ehi = true) :",
        "    ∀ k, a ≤ k → k < a + n → |(t0Tab k : ℝ) / 2 ^ 28 - Real.exp (-(k : ℝ) / 16)| ≤ 3 / 2 ^ 30 := by",
        "  induction n generalizing a elo ehi with",
        "  | zero => intro k hk1 hk2; omega",
        "  | succ n ih =>",
        "    simp only [checkT0All, Bool.and_eq_true, decide_eq_true_eq] at hok",
        "    obtain ⟨⟨hc1, hc2⟩, hrest⟩ := hok",
        "    intro k hk1 hk2",
        "    by_cases hkeq : k = a",
        "    · subst hkeq",
        "      have r1 : (t0Tab k : ℝ) * 2 ^ 20 ≤ (elo : ℝ) + 3 * 2 ^ 18 := by exact_mod_cast hc1",
        "      have r2 : (ehi : ℝ) ≤ (t0Tab k : ℝ) * 2 ^ 20 + 3 * 2 ^ 18 := by exact_mod_cast hc2",
        "      rw [abs_le]; constructor <;> linarith",
        "    · have hr := exp_neg_inv16_bounds",
        "      have hadd : -(((a + 1 : Nat) : ℝ) / 16) = -(a : ℝ) / 16 + -(1 / 16 : ℝ) := by push_cast; ring",
        "      have hlo' : (((elo * r0Lo) / 2 ^ 48 : Nat) : ℝ) / 2 ^ 48 ≤ Real.exp (-((a + 1 : Nat) : ℝ) / 16) := by",
        "        have hneg : -((a + 1 : Nat) : ℝ) / 16 = -(((a + 1 : Nat) : ℝ) / 16) := by ring",
        "        rw [hneg, hadd, Real.exp_add]",
        "        have hm := mul_le_mul hlo hr.1 (by positivity) (by positivity)",
        "        have hd : (((elo * r0Lo) / 2 ^ 48 : Nat) : ℝ) * 2 ^ 48 ≤ (elo : ℝ) * (r0Lo : ℝ) := by",
        "          exact_mod_cast Nat.div_mul_le_self (elo * r0Lo) (2 ^ 48)",
        "        have hs : (((elo * r0Lo) / 2 ^ 48 : Nat) : ℝ) / 2 ^ 48 ≤ ((elo : ℝ) / 2 ^ 48) * ((r0Lo : ℝ) / 2 ^ 48) := by",
        "          rw [div_mul_div_comm, div_le_div_iff₀ (by positivity) (by positivity)]; nlinarith",
        "        linarith",
        "      have hhi' : Real.exp (-((a + 1 : Nat) : ℝ) / 16) ≤ (((ehi * r0Hi + 2 ^ 48 - 1) / 2 ^ 48 : Nat) : ℝ) / 2 ^ 48 := by",
        "        have hneg : -((a + 1 : Nat) : ℝ) / 16 = -(((a + 1 : Nat) : ℝ) / 16) := by ring",
        "        rw [hneg, hadd, Real.exp_add]",
        "        have hm := mul_le_mul hhi hr.2 (by positivity) (by positivity)",
        "        have hnat : ehi * r0Hi ≤ ((ehi * r0Hi + 2 ^ 48 - 1) / 2 ^ 48) * 2 ^ 48 := by omega",
        "        have hd : (ehi : ℝ) * (r0Hi : ℝ) ≤ (((ehi * r0Hi + 2 ^ 48 - 1) / 2 ^ 48 : Nat) : ℝ) * 2 ^ 48 := by exact_mod_cast hnat",
        "        have hs : ((ehi : ℝ) / 2 ^ 48) * ((r0Hi : ℝ) / 2 ^ 48) ≤ (((ehi * r0Hi + 2 ^ 48 - 1) / 2 ^ 48 : Nat) : ℝ) / 2 ^ 48 := by",
        "          rw [div_mul_div_comm, div_le_div_iff₀ (by positivity) (by positivity)]; nlinarith",
        "        linarith",
        "      exact ih (a + 1) _ _ hlo' hhi' hrest k (by omega) (by omega)",
        "",
        "private lemma checkD1All_sound (n b elo ehi : Nat)",
        "    (hlo : (elo : ℝ) / 2 ^ 48 ≤ Real.exp (-(b : ℝ) / 4096))",
        "    (hhi : Real.exp (-(b : ℝ) / 4096) ≤ (ehi : ℝ) / 2 ^ 48)",
        "    (hok : checkD1All n b elo ehi = true) :",
        "    ∀ k, b ≤ k → k < b + n → |(1 - (d1Tab k : ℝ) / 2 ^ 25) - Real.exp (-(k : ℝ) / 4096)| ≤ 3 / 2 ^ 27 := by",
        "  induction n generalizing b elo ehi with",
        "  | zero => intro k hk1 hk2; omega",
        "  | succ n ih =>",
        "    simp only [checkD1All, Bool.and_eq_true, decide_eq_true_eq] at hok",
        "    obtain ⟨⟨hdle, hc1, hc2⟩, hrest⟩ := hok",
        "    intro k hk1 hk2",
        "    by_cases hkeq : k = b",
        "    · subst hkeq",
        "      have r1 : ((2 ^ 25 - d1Tab k : Nat) : ℝ) * 2 ^ 23 ≤ (elo : ℝ) + 3 * 2 ^ 21 := by exact_mod_cast hc1",
        "      have r2 : (ehi : ℝ) ≤ ((2 ^ 25 - d1Tab k : Nat) : ℝ) * 2 ^ 23 + 3 * 2 ^ 21 := by exact_mod_cast hc2",
        "      have hsub : ((2 ^ 25 - d1Tab k : Nat) : ℝ) = 2 ^ 25 - (d1Tab k : ℝ) := by",
        "        rw [Nat.cast_sub hdle]; norm_num",
        "      rw [hsub] at r1 r2",
        "      rw [abs_le]; constructor <;> linarith",
        "    · have hr := exp_neg_inv4096_bounds",
        "      have hadd : -(((b + 1 : Nat) : ℝ) / 4096) = -(b : ℝ) / 4096 + -(1 / 4096 : ℝ) := by push_cast; ring",
        "      have hlo' : (((elo * r1Lo) / 2 ^ 48 : Nat) : ℝ) / 2 ^ 48 ≤ Real.exp (-((b + 1 : Nat) : ℝ) / 4096) := by",
        "        have hneg : -((b + 1 : Nat) : ℝ) / 4096 = -(((b + 1 : Nat) : ℝ) / 4096) := by ring",
        "        rw [hneg, hadd, Real.exp_add]",
        "        have hm := mul_le_mul hlo hr.1 (by positivity) (by positivity)",
        "        have hd : (((elo * r1Lo) / 2 ^ 48 : Nat) : ℝ) * 2 ^ 48 ≤ (elo : ℝ) * (r1Lo : ℝ) := by",
        "          exact_mod_cast Nat.div_mul_le_self (elo * r1Lo) (2 ^ 48)",
        "        have hs : (((elo * r1Lo) / 2 ^ 48 : Nat) : ℝ) / 2 ^ 48 ≤ ((elo : ℝ) / 2 ^ 48) * ((r1Lo : ℝ) / 2 ^ 48) := by",
        "          rw [div_mul_div_comm, div_le_div_iff₀ (by positivity) (by positivity)]; nlinarith",
        "        linarith",
        "      have hhi' : Real.exp (-((b + 1 : Nat) : ℝ) / 4096) ≤ (((ehi * r1Hi + 2 ^ 48 - 1) / 2 ^ 48 : Nat) : ℝ) / 2 ^ 48 := by",
        "        have hneg : -((b + 1 : Nat) : ℝ) / 4096 = -(((b + 1 : Nat) : ℝ) / 4096) := by ring",
        "        rw [hneg, hadd, Real.exp_add]",
        "        have hm := mul_le_mul hhi hr.2 (by positivity) (by positivity)",
        "        have hnat : ehi * r1Hi ≤ ((ehi * r1Hi + 2 ^ 48 - 1) / 2 ^ 48) * 2 ^ 48 := by omega",
        "        have hd : (ehi : ℝ) * (r1Hi : ℝ) ≤ (((ehi * r1Hi + 2 ^ 48 - 1) / 2 ^ 48 : Nat) : ℝ) * 2 ^ 48 := by exact_mod_cast hnat",
        "        have hs : ((ehi : ℝ) / 2 ^ 48) * ((r1Hi : ℝ) / 2 ^ 48) ≤ (((ehi * r1Hi + 2 ^ 48 - 1) / 2 ^ 48 : Nat) : ℝ) / 2 ^ 48 := by",
        "          rw [div_mul_div_comm, div_le_div_iff₀ (by positivity) (by positivity)]; nlinarith",
        "        linarith",
        "      exact ih (b + 1) _ _ hlo' hhi' hrest k (by omega) (by omega)",
        "",
        "private lemma exp_neg_c_bound {c : Nat} (hc : c < 256) :",
        "    |Real.exp (-((c : ℝ) / 2 ^ 20)) - (1 - (c : ℝ) / 2 ^ 20)| ≤ 1 / 2 ^ 25 := by",
        "  have hcr : (c : ℝ) ≤ 255 := by exact_mod_cast (show c ≤ 255 by omega)",
        "  have hc0 : (0 : ℝ) ≤ (c : ℝ) := by positivity",
        "  have hlo : 1 - (c : ℝ) / 2 ^ 20 ≤ Real.exp (-((c : ℝ) / 2 ^ 20)) := by",
        "    have h := Real.add_one_le_exp (-((c : ℝ) / 2 ^ 20)); linarith",
        "  have hx1 : |(-((c : ℝ) / 2 ^ 20))| ≤ 1 := by",
        "    rw [abs_neg, abs_of_nonneg (by positivity)]; linarith",
        "  have hb := Real.exp_bound (x := -((c : ℝ) / 2 ^ 20)) (n := 3) hx1 (by norm_num)",
        "  norm_num [Finset.sum_range_succ, Finset.sum_range_zero, Nat.factorial] at hb",
        "  rw [abs_le] at hb",
        "  have ht0 : (0 : ℝ) ≤ (c : ℝ) / 1048576 := by positivity",
        "  rw [abs_of_nonneg ht0] at hb",
        "  have ht_le : (c : ℝ) / 1048576 ≤ 255 / 1048576 := by linarith",
        "  have hsq : ((c : ℝ) / 1048576) ^ 2 ≤ (255 / 1048576 : ℝ) ^ 2 := pow_le_pow_left₀ ht0 ht_le 2",
        "  have hcb : ((c : ℝ) / 1048576) ^ 3 ≤ (255 / 1048576 : ℝ) ^ 3 := pow_le_pow_left₀ ht0 ht_le 3",
        "  have hhi_rem : ((c : ℝ) / 1048576) ^ 2 / 2 + ((c : ℝ) / 1048576) ^ 3 * (2 / 9 : ℝ) ≤ 1 / 2 ^ 25 := by",
        "    norm_num at hsq hcb ⊢; linarith",
        "  have h2 : (2 ^ 20 : ℝ) = 1048576 := by norm_num",
        "  rw [h2] at hlo ⊢",
        "  rw [abs_le]; constructor <;> linarith",
        "",
        "set_option maxHeartbeats 0 in",
        "/-- **Wall 1 Demo #2 — End-to-End Silicon-to-Reals Theorem (`2^24 = 16,777,216` inputs):**",
        "    For ALL `x < 2^24`, the flat IHP SG13G2 mapped `exp24.aag` approximates `Real.exp (-x / 2^20)`",
        "    to within `1 / 2^23` (`2.0 ULP = 1.19e-7`). -/",
        "theorem exp24_error (x : Nat) (hx : x < 2 ^ 24) :",
        "    |(circuit aagExp24 x : ℝ) / 2 ^ 24 - Real.exp (-((x : ℝ) / 2 ^ 20))| ≤ 1 / 2 ^ 23 := by",
        "  rw [exp24_spec x hx]",
        "  dsimp only [exp24Model]",
        "  set a := x / 65536",
        "  set b := (x / 256) % 256",
        "  set c := x % 256",
        "  have ha : a < 256 := by omega",
        "  have hb : b < 256 := by omega",
        "  have hc : c < 256 := by omega",
        "  set t0 := t0Tab a",
        "  set u := t0 / 32",
        "  set v := d1Tab b",
        "  set u0 := u % 32; set u1 := (u / 32) % 32; set u2 := (u / 1024) % 32; set u3 := (u / 32768) % 32; set u4 := u / 1048576",
        "  set v0 := v % 32; set v1 := (v / 32) % 32; set v2 := (v / 1024) % 32; set v3 := (v / 32768) % 32; set v4 := v / 1048576",
        "  set d3 := (u0 * v3) / 32 + (u1 * v2) / 32 + (u2 * v1) / 32 + (u3 * v0) / 32",
        "  set d4 := u1 * v3 + u2 * v2 + u3 * v1 + u4 * v0",
        "  set d5 := u2 * v3 + u3 * v2 + u4 * v1",
        "  set d6 := u3 * v3 + u4 * v2",
        "  set d7 := u4 * v3",
        "  set uv4 := if v4 = 0 then 0 else u",
        "  set p_d1 := d3 + d4 + 32 * d5 + 1024 * d6 + 32768 * d7 + uv4",
        "  set p1 := t0 - p_d1",
        "  set q := p1 / 16384",
        "  set q0 := q % 32; set q1 := (q / 32) % 32; set q2 := q / 1024",
        "  set c0 := c % 16; set c1 := c / 16",
        "  set tail := (q0 * c0) / 64 + (q0 * c1) / 4 + (q1 * c0) / 2 + 8 * (q1 * c1) + 16 * (q2 * c0) + 256 * (q2 * c1)",
        "  have ht0_le : t0 ≤ 2 ^ 28 := t0_le a ha",
        "  have hv_le : v ≤ 2025264 := d1_le b hb",
        "  have hu_le : u ≤ 2 ^ 23 := by omega",
        "  -- 1. Discrete bound on p_d1 vs (t0 * v) / 2^25: 0 <= (t0 * v)/2^25 - p_d1 <= 9 (at 2^-28)",
        "  have hpd1_bounds : (t0 : ℝ) * (v : ℝ) / 2 ^ 25 - 9 ≤ (p_d1 : ℝ) ∧ (p_d1 : ℝ) ≤ (t0 : ℝ) * (v : ℝ) / 2 ^ 25 := by",
        "    have hdu : u = u0 + 32 * u1 + 1024 * u2 + 32768 * u3 + 1048576 * u4 := by omega",
        "    have hdv : v = v0 + 32 * v1 + 1024 * v2 + 32768 * v3 + 1048576 * v4 := by omega",
        "    have huv4_eq : uv4 = u * v4 := by",
        "      dsimp only [uv4]",
        "      by_cases h : v4 = 0",
        "      · simp [h]",
        "      · have hv1 : v4 = 1 := by omega",
        "        simp [h, hv1]",
        "    have hprod : u * v = (u0 * v0 + 32 * (u0 * v1 + u1 * v0) + 1024 * (u0 * v2 + u1 * v1 + u2 * v0))",
        "      + 32768 * (u0 * v3 + u1 * v2 + u2 * v1 + u3 * v0)",
        "      + 1048576 * (d4 + 32 * d5 + 1024 * d6 + 32768 * d7 + u * v4) := by",
        "      calc u * v = u * ((v0 + 32 * v1 + 1024 * v2 + 32768 * v3) + 1048576 * v4) := by rw [show v = (v0 + 32 * v1 + 1024 * v2 + 32768 * v3) + 1048576 * v4 by omega]",
        "        _ = u * (v0 + 32 * v1 + 1024 * v2 + 32768 * v3) + u * (1048576 * v4) := Nat.mul_add _ _ _",
        "        _ = (u0 + 32 * u1 + 1024 * u2 + 32768 * u3 + 1048576 * u4) * (v0 + 32 * v1 + 1024 * v2 + 32768 * v3) + u * (1048576 * v4) := by rw [← hdu]",
        "        _ = _ := by dsimp only [d4, d5, d6, d7]; ring",
        "    have hdrop : u0 * v0 + 32 * (u0 * v1 + u1 * v0) + 1024 * (u0 * v2 + u1 * v1 + u2 * v0) ≤ 3014657 := by",
        "      have := Nat.mul_le_mul (by omega : u0 ≤ 31) (by omega : v0 ≤ 31)",
        "      have := Nat.mul_le_mul (by omega : u0 ≤ 31) (by omega : v1 ≤ 31)",
        "      have := Nat.mul_le_mul (by omega : u1 ≤ 31) (by omega : v0 ≤ 31)",
        "      have := Nat.mul_le_mul (by omega : u0 ≤ 31) (by omega : v2 ≤ 31)",
        "      have := Nat.mul_le_mul (by omega : u1 ≤ 31) (by omega : v1 ≤ 31)",
        "      have := Nat.mul_le_mul (by omega : u2 ≤ 31) (by omega : v0 ≤ 31); omega",
        "    have h_uv_lo : u * v ≤ 2 ^ 20 * p_d1 + 8 * 2 ^ 20 := by",
        "      dsimp only [p_d1, d3] at *; rw [huv4_eq]; omega",
        "    have h_uv_hi : 2 ^ 20 * p_d1 ≤ u * v := by",
        "      dsimp only [p_d1, d3] at *; rw [huv4_eq]; omega",
        "    have ht0_u : t0 ≤ 32 * u + 31 ∧ 32 * u ≤ t0 := by omega",
        "    have hmul_hi : 32 * (u * v) ≤ t0 * v := by",
        "      have := Nat.mul_le_mul_right v ht0_u.2; linarith",
        "    have hmul_lo : t0 * v ≤ 32 * (u * v) + 31 * 2025264 := by",
        "      have h1 := Nat.mul_le_mul_right v ht0_u.1",
        "      have h2 : 31 * v ≤ 31 * 2025264 := Nat.mul_le_mul_left 31 hv_le; linarith",
        "    have hr_lo : (t0 : ℝ) * (v : ℝ) ≤ (2 ^ 25 : ℝ) * (p_d1 : ℝ) + 9 * 2 ^ 25 := by",
        "      have hnat : t0 * v ≤ 2 ^ 25 * p_d1 + 9 * 2 ^ 25 := by omega",
        "      exact_mod_cast hnat",
        "    have hr_hi : (2 ^ 25 : ℝ) * (p_d1 : ℝ) ≤ (t0 : ℝ) * (v : ℝ) := by",
        "      have hnat : 2 ^ 25 * p_d1 ≤ t0 * v := by omega",
        "      exact_mod_cast hnat",
        "    constructor <;> linarith",
        "  -- 2. Discrete bound on tail vs (p1 * c) / 2^20: 0 <= (p1 * c)/2^20 - tail <= 8 (at 2^-28)",
        "  have hpd1_le_t0 : p_d1 ≤ t0 := by",
        "    have h1 : (p_d1 : ℝ) ≤ (t0 : ℝ) * (v : ℝ) / 2 ^ 25 := hpd1_bounds.2",
        "    have h2 : (v : ℝ) ≤ 2025264 := by exact_mod_cast hv_le",
        "    have h3 : (p_d1 : ℝ) ≤ (t0 : ℝ) := by nlinarith [show (0 : ℝ) ≤ (t0 : ℝ) by positivity]",
        "    exact_mod_cast h3",
        "  have htail_bounds : (p1 : ℝ) * (c : ℝ) / 2 ^ 20 - 8 ≤ (tail : ℝ) ∧ (tail : ℝ) ≤ (p1 : ℝ) * (c : ℝ) / 2 ^ 20 := by",
        "    have hdq : q = q0 + 32 * q1 + 1024 * q2 := by omega",
        "    have hdc : c = c0 + 16 * c1 := by omega",
        "    have hqc : q * c = q0 * c0 + 16 * (q0 * c1) + 32 * (q1 * c0) + 512 * (q1 * c1) + 1024 * (q2 * c0) + 16384 * (q2 * c1) := by",
        "      calc q * c = (q0 + 32 * q1 + 1024 * q2) * (c0 + 16 * c1) := by rw [hdq, hdc]",
        "        _ = _ := by ring",
        "    have htl_lo : q * c ≤ 64 * tail + 3 * 64 := by dsimp only [tail]; omega",
        "    have htl_hi : 64 * tail ≤ q * c := by dsimp only [tail]; omega",
        "    have hp1_q : p1 ≤ 16384 * q + 16383 ∧ 16384 * q ≤ p1 := by omega",
        "    have hmc_hi : 16384 * (q * c) ≤ p1 * c := by",
        "      have := Nat.mul_le_mul_right c hp1_q.2; linarith",
        "    have hmc_lo : p1 * c ≤ 16384 * (q * c) + 16383 * 255 := by",
        "      have h1 := Nat.mul_le_mul_right c hp1_q.1",
        "      have h2 : 16383 * c ≤ 16383 * 255 := Nat.mul_le_mul_left 16383 (by omega); linarith",
        "    have hr_lo : (p1 : ℝ) * (c : ℝ) ≤ (2 ^ 20 : ℝ) * (tail : ℝ) + 8 * 2 ^ 20 := by",
        "      have hnat : p1 * c ≤ 2 ^ 20 * tail + 8 * 2 ^ 20 := by omega",
        "      exact_mod_cast hnat",
        "    have hr_hi : (2 ^ 20 : ℝ) * (tail : ℝ) ≤ (p1 : ℝ) * (c : ℝ) := by",
        "      have hnat : 2 ^ 20 * tail ≤ p1 * c := by omega",
        "      exact_mod_cast hnat",
        "    constructor <;> linarith",
        "  have htail_le_p1 : tail ≤ p1 := by",
        "    have h1 := htail_bounds.2",
        "    have h2 : (c : ℝ) ≤ 255 := by exact_mod_cast (show c ≤ 255 by omega)",
        "    have h3 : (tail : ℝ) ≤ (p1 : ℝ) := by nlinarith [show (0 : ℝ) ≤ (p1 : ℝ) by positivity]",
        "    exact_mod_cast h3",
        "  -- 3. Combine discrete chain: y = (p1 - tail) / 16",
        "  set y := (p1 - tail) / 16",
        "  have hy_bounds : ((p1 : ℝ) - (tail : ℝ)) / 16 - 1 ≤ (y : ℝ) ∧ (y : ℝ) ≤ ((p1 : ℝ) - (tail : ℝ)) / 16 := by",
        "    have h1 : 16 * y ≤ p1 - tail := by omega",
        "    have h2 : p1 - tail < 16 * y + 16 := by omega",
        "    have hr1 : 16 * (y : ℝ) ≤ ((p1 - tail : Nat) : ℝ) := by exact_mod_cast h1",
        "    have hr2 : ((p1 - tail : Nat) : ℝ) < 16 * (y : ℝ) + 16 := by exact_mod_cast h2",
        "    rw [Nat.cast_sub htail_le_p1] at hr1 hr2",
        "    constructor <;> linarith",
        "  have hp1_r : (p1 : ℝ) = (t0 : ℝ) - (p_d1 : ℝ) := by dsimp only [p1]; exact Nat.cast_sub hpd1_le_t0",
        "  -- Idealized rational product P_rat = (t0/2^28) * (1 - v/2^25) * (1 - c/2^20)",
        "  set A0 : ℝ := (t0 : ℝ) / 2 ^ 28",
        "  set B1 : ℝ := 1 - (v : ℝ) / 2 ^ 25",
        "  set C2 : ℝ := 1 - (c : ℝ) / 2 ^ 20",
        "  have hA0_0 : 0 ≤ A0 := by positivity",
        "  have hA0_1 : A0 ≤ 1 := by",
        "    dsimp only [A0]",
        "    have h : (t0 : ℝ) ≤ 2 ^ 28 := by exact_mod_cast ht0_le",
        "    linarith",
        "  have hB1_0 : 0 ≤ B1 := by",
        "    dsimp only [B1]",
        "    have h : (v : ℝ) ≤ 2025264 := by exact_mod_cast hv_le",
        "    linarith",
        "  have hB1_1 : B1 ≤ 1 := by",
        "    dsimp only [B1]",
        "    have h : (0 : ℝ) ≤ (v : ℝ) := by positivity",
        "    linarith",
        "  have hC2_0 : 0 ≤ C2 := by",
        "    dsimp only [C2]",
        "    have h : (c : ℝ) ≤ 255 := by exact_mod_cast (show c ≤ 255 by omega)",
        "    linarith",
        "  have hC2_1 : C2 ≤ 1 := by",
        "    dsimp only [C2]",
        "    have h : (0 : ℝ) ≤ (c : ℝ) := by positivity",
        "    linarith",
        "  have h_disc_err : |(y : ℝ) / 2 ^ 24 - A0 * B1 * C2| ≤ 17 / 2 ^ 28 := by",
        "    have hp1_diff : 0 ≤ (p1 : ℝ) / 2 ^ 28 - A0 * B1 ∧ (p1 : ℝ) / 2 ^ 28 - A0 * B1 ≤ 9 / 2 ^ 28 := by",
        "      have hid : (p1 : ℝ) / 2 ^ 28 - A0 * B1 = ((t0 : ℝ) * (v : ℝ) / 2 ^ 25 - (p_d1 : ℝ)) / 2 ^ 28 := by",
        "        rw [hp1_r]; dsimp only [A0, B1]; ring",
        "      rw [hid]; constructor <;> linarith [hpd1_bounds.1, hpd1_bounds.2]",
        "    have hpt_diff : 0 ≤ ((p1 : ℝ) - (tail : ℝ)) / 2 ^ 28 - (p1 : ℝ) / 2 ^ 28 * C2 ∧",
        "        ((p1 : ℝ) - (tail : ℝ)) / 2 ^ 28 - (p1 : ℝ) / 2 ^ 28 * C2 ≤ 8 / 2 ^ 28 := by",
        "      have hid : ((p1 : ℝ) - (tail : ℝ)) / 2 ^ 28 - (p1 : ℝ) / 2 ^ 28 * C2 = ((p1 : ℝ) * (c : ℝ) / 2 ^ 20 - (tail : ℝ)) / 2 ^ 28 := by",
        "        dsimp only [C2]; ring",
        "      rw [hid]; constructor <;> linarith [htail_bounds.1, htail_bounds.2]",
        "    have hmul_c : 0 ≤ ((p1 : ℝ) / 2 ^ 28 - A0 * B1) * C2 ∧ ((p1 : ℝ) / 2 ^ 28 - A0 * B1) * C2 ≤ 9 / 2 ^ 28 := by",
        "      constructor",
        "      · exact mul_nonneg hp1_diff.1 hC2_0",
        "      · have h1 := mul_le_mul_of_nonneg_right hp1_diff.2 hC2_0",
        "        have h2 := mul_le_mul_of_nonneg_left hC2_1 (by norm_num : (0 : ℝ) ≤ 9 / 2 ^ 28)",
        "        linarith",
        "    have hsum_d : ((p1 : ℝ) - (tail : ℝ)) / 2 ^ 28 - A0 * B1 * C2 =",
        "        (((p1 : ℝ) - (tail : ℝ)) / 2 ^ 28 - (p1 : ℝ) / 2 ^ 28 * C2) + ((p1 : ℝ) / 2 ^ 28 - A0 * B1) * C2 := by ring",
        "    rw [abs_le]; constructor <;> linarith [hy_bounds.1, hy_bounds.2, hpt_diff.1, hpt_diff.2, hmul_c.1, hmul_c.2, hsum_d]",
        "  -- 4. Analytic error |A0*B1*C2 - exp(-x/2^20)| via triangle inequality",
        "  have he0 := checkT0All_sound 256 0 (2 ^ 48) (2 ^ 48) (by norm_num) (by norm_num) t0AllOk a (by omega) (by omega)",
        "  have he1 := checkD1All_sound 256 0 (2 ^ 48) (2 ^ 48) (by norm_num) (by norm_num) d1AllOk b (by omega) (by omega)",
        "  have he2 := exp_neg_c_bound hc",
        "  set E0 : ℝ := Real.exp (-(a : ℝ) / 16)",
        "  set E1 : ℝ := Real.exp (-(b : ℝ) / 4096)",
        "  set E2 : ℝ := Real.exp (-((c : ℝ) / 2 ^ 20))",
        "  have hE0_0 : 0 ≤ E0 := le_of_lt (Real.exp_pos _)",
        "  have hE0_1 : E0 ≤ 1 := Real.exp_le_one_iff.mpr (by linarith [show (0 : ℝ) ≤ a by positivity])",
        "  have hE1_0 : 0 ≤ E1 := le_of_lt (Real.exp_pos _)",
        "  have hE1_1 : E1 ≤ 1 := Real.exp_le_one_iff.mpr (by linarith [show (0 : ℝ) ≤ b by positivity])",
        "  have hE2_0 : 0 ≤ E2 := le_of_lt (Real.exp_pos _)",
        "  have hE2_1 : E2 ≤ 1 := Real.exp_le_one_iff.mpr (by linarith [show (0 : ℝ) ≤ c by positivity])",
        "  have hexp_split : Real.exp (-((x : ℝ) / 2 ^ 20)) = E0 * E1 * E2 := by",
        "    have hx_nat : x = 65536 * a + 256 * b + c := by omega",
        "    have hx_r : (x : ℝ) = 65536 * (a : ℝ) + 256 * (b : ℝ) + (c : ℝ) := by exact_mod_cast hx_nat",
        "    have hsum : -((x : ℝ) / 2 ^ 20) = (-(a : ℝ) / 16) + (-(b : ℝ) / 4096) + (-((c : ℝ) / 2 ^ 20)) := by",
        "      rw [hx_r]; ring",
        "    rw [hsum, Real.exp_add, Real.exp_add]",
        "  rw [hexp_split]",
        "  change |A0 - E0| ≤ 3 / 2 ^ 30 at he0",
        "  change |B1 - E1| ≤ 3 / 2 ^ 27 at he1",
        "  change |E2 - C2| ≤ 1 / 2 ^ 25 at he2",
        "  have h_ana_err : |A0 * B1 * C2 - E0 * E1 * E2| ≤ 3 / 2 ^ 30 + 3 / 2 ^ 27 + 1 / 2 ^ 25 := by",
        "    have hid : A0 * B1 * C2 - E0 * E1 * E2 = (A0 - E0) * (B1 * C2) + E0 * ((B1 - E1) * C2) + (E0 * E1) * (C2 - E2) := by ring",
        "    rw [hid]",
        "    have t1 : |(A0 - E0) * (B1 * C2)| ≤ 3 / 2 ^ 30 := by",
        "      rw [abs_mul, abs_of_nonneg (mul_nonneg hB1_0 hC2_0)]",
        "      have hbc : B1 * C2 ≤ 1 := by",
        "        have := mul_le_mul hB1_1 hC2_1 hC2_0 (by norm_num : (0 : ℝ) ≤ 1); linarith",
        "      have h1 := mul_le_mul he0 hbc (mul_nonneg hB1_0 hC2_0) (by norm_num : (0 : ℝ) ≤ 3 / 2 ^ 30)",
        "      linarith",
        "    have t2 : |E0 * ((B1 - E1) * C2)| ≤ 3 / 2 ^ 27 := by",
        "      rw [abs_mul, abs_mul, abs_of_nonneg hE0_0, abs_of_nonneg hC2_0]",
        "      have h1 := mul_le_mul_of_nonneg_right he1 hC2_0",
        "      have h2 := mul_le_mul_of_nonneg_left hC2_1 (by norm_num : (0 : ℝ) ≤ 3 / 2 ^ 27)",
        "      have h12 : |B1 - E1| * C2 ≤ 3 / 2 ^ 27 := by linarith",
        "      have h3 := mul_le_mul hE0_1 h12 (mul_nonneg (abs_nonneg _) hC2_0) (by norm_num : (0 : ℝ) ≤ 1)",
        "      linarith",
        "    have t3 : |(E0 * E1) * (C2 - E2)| ≤ 1 / 2 ^ 25 := by",
        "      rw [abs_mul, abs_of_nonneg (mul_nonneg hE0_0 hE1_0), abs_sub_comm]",
        "      have he01 : E0 * E1 ≤ 1 := by",
        "        have := mul_le_mul hE0_1 hE1_1 hE1_0 (by norm_num : (0 : ℝ) ≤ 1); linarith",
        "      have h1 := mul_le_mul he01 he2 (abs_nonneg _) (by norm_num : (0 : ℝ) ≤ 1)",
        "      linarith",
        "    calc |(A0 - E0) * (B1 * C2) + E0 * ((B1 - E1) * C2) + (E0 * E1) * (C2 - E2)|",
        "        ≤ |(A0 - E0) * (B1 * C2) + E0 * ((B1 - E1) * C2)| + |(E0 * E1) * (C2 - E2)| := abs_add_le _ _",
        "      _ ≤ |(A0 - E0) * (B1 * C2)| + |E0 * ((B1 - E1) * C2)| + |(E0 * E1) * (C2 - E2)| := by linarith [abs_add_le ((A0 - E0) * (B1 * C2)) (E0 * ((B1 - E1) * C2))]",
        "      _ ≤ _ := by linarith",
        "  have htot := abs_add_le ((y : ℝ) / 2 ^ 24 - A0 * B1 * C2) (A0 * B1 * C2 - E0 * E1 * E2)",
        "  have hsub : ((y : ℝ) / 2 ^ 24 - A0 * B1 * C2) + (A0 * B1 * C2 - E0 * E1 * E2) = (y : ℝ) / 2 ^ 24 - E0 * E1 * E2 := by ring",
        "  rw [hsub] at htot",
        "  have hnum : (17 : ℝ) / 2 ^ 28 + (3 / 2 ^ 30 + 3 / 2 ^ 27 + 1 / 2 ^ 25) ≤ 1 / 2 ^ 23 := by norm_num",
        "  linarith",
        "",
        "end VerifiedMathHW.Exp24",
        "",
        "#print axioms VerifiedMathHW.Exp24.exp24_error",
        "",
    ])

    proof_lean = build_dir / "Exp24Proof.lean"
    proof_lean.write_text("\n".join(lean_lines))

    # 3 planted gate-level faults on `exp24.aag`
    aag_lines = res_struct.aag_path.read_text().splitlines()
    hdr_m, hdr_i, hdr_l, hdr_o, hdr_a = aag.m, aag.ni, aag.nl, aag.no, aag.na
    # Fault 1: invert gate input inside t0 ROM cone
    bad1 = list(aag_lines)
    tv = cones[0].gate_vars[len(cones[0].gate_vars) // 2]
    ri = 1 + hdr_i + hdr_o + (tv - hdr_i - 1)
    ga, gb, gc = (int(z) for z in bad1[ri].split())
    bad1[ri] = f"{ga} {gb ^ 1} {gc}"
    (build_dir / "exp24_bad_gate.aag").write_text("\n".join(bad1) + "\n")
    # Fault 2: swap x[0] and x[1] symbols
    bad2 = list(aag_lines)
    ss = 1 + hdr_i + hdr_o + hdr_a
    p0 = next(k for k in range(ss, len(bad2)) if bad2[k].startswith("i0 "))
    p1 = next(k for k in range(ss, len(bad2)) if bad2[k].startswith("i1 "))
    bad2[p0], bad2[p1] = f"i0 {bad2[p1].split(' ',1)[1]}", f"i1 {bad2[p0].split(' ',1)[1]}"
    (build_dir / "exp24_bad_port.aag").write_text("\n".join(bad2) + "\n")
    # Fault 3: invert output bit 11
    bad3 = list(aag_lines)
    bad3[1 + hdr_i + 11] = str(int(bad3[1 + hdr_i + 11]) ^ 1)
    (build_dir / "exp24_bad_out.aag").write_text("\n".join(bad3) + "\n")

    neg_lean = build_dir / "NegExp24.lean"
    neg_lean.write_text("\n".join([
        "import Exp24Proof",
        "namespace VerifiedMathHW.Exp24.Neg",
        "open VerifiedMathHW VerifiedMathHW.Exp24",
        'def aagBadGate : String := include_str "exp24_bad_gate.aag"',
        'def aagBadPort : String := include_str "exp24_bad_port.aag"',
        'def aagBadOut  : String := include_str "exp24_bad_out.aag"',
        "set_option maxHeartbeats 0 in",
        "theorem bad_gate_rejected : checkCircuitCones dep aagBadGate 24 25 wantSymsExp24 wantOutsExp24 exp24Cones = false := by decide +kernel",
        "set_option maxHeartbeats 0 in",
        "theorem bad_port_rejected : checkCircuitCones dep aagBadPort 24 25 wantSymsExp24 wantOutsExp24 exp24Cones = false := by decide +kernel",
        "set_option maxHeartbeats 0 in",
        "theorem bad_out_rejected  : checkCircuitCones dep aagBadOut  24 25 wantSymsExp24 wantOutsExp24 exp24Cones = false := by decide +kernel",
        "end VerifiedMathHW.Exp24.Neg",
        "#print axioms VerifiedMathHW.Exp24.Neg.bad_gate_rejected",
        "#print axioms VerifiedMathHW.Exp24.Neg.bad_port_rejected",
        "#print axioms VerifiedMathHW.Exp24.Neg.bad_out_rejected",
        "",
    ]))

    lean_bin, toolchain = ac.find_lean()
    env = ac.lean_env(build_dir)
    aig_core_src = Path(__file__).resolve().parent / "lean/AigCore.lean"
    if not (build_dir / "AigCore.olean").is_file():
        subprocess.run([lean_bin, "-o", str(build_dir / "AigCore.olean"), str(aig_core_src)],
                       cwd=aig_core_src.parent, env=env, check=True)

    t1 = time.perf_counter()
    p_exp = subprocess.run(
        [lean_bin, "-o", str(build_dir / "Exp24Proof.olean"), str(proof_lean)],
        cwd=build_dir, env=env, capture_output=True, text=True, check=False,
    )
    t_exp_s = time.perf_counter() - t1
    if p_exp.returncode != 0:
        raise RuntimeError(f"Exp24Proof.lean FAILED ({t_exp_s:.2f}s):\n{p_exp.stdout}\n{p_exp.stderr}")

    t2 = time.perf_counter()
    p_neg = subprocess.run(
        [lean_bin, "-o", str(build_dir / "NegExp24.olean"), str(neg_lean)],
        cwd=build_dir, env=env, capture_output=True, text=True, check=False,
    )
    t_neg_s = time.perf_counter() - t2
    if p_neg.returncode != 0:
        raise RuntimeError(f"NegExp24.lean FAILED ({t_neg_s:.2f}s):\n{p_neg.stdout}\n{p_neg.stderr}")

    return {
        "status": "PASS",
        "lean_toolchain": toolchain,
        "target": "exp(-x), U4.20 -> U1.24 (2^24 = 16,777,216 inputs)",
        "proved_bound_ulp": 2.0,
        "empirical_max_err_ulp": round(max_err_ulp, 6),
        "num_cones": len(cones),
        "max_cone_inputs": max(len(c.in_lits) for c in cones),
        "total_cone_gates": sum(len(c.gate_vars) for c in cones),
        "exp24_struct": {
            "cells": res_struct.num_cells,
            "area_um2": round(res_struct.chip_area_um2, 2),
            "delay_ns": res_struct.longest_path_ns,
            "aig_ands": res_struct.aig_header[4],
        },
        "exp24_flat": {
            "cells": res_flat.num_cells,
            "area_um2": round(res_flat.chip_area_um2, 2),
            "delay_ns": res_flat.longest_path_ns,
            "aig_ands": res_flat.aig_header[4],
        },
        "area_ratio_struct_vs_flat": round(res_struct.chip_area_um2 / max(res_flat.chip_area_um2, 1e-9), 4),
        "lean_proof_seconds": round(t_exp_s, 2),
        "lean_neg_3faults_seconds": round(t_neg_s, 2),
        "axioms": p_exp.stdout.strip(),
        "neg_axioms": p_neg.stdout.strip(),
        "total_elapsed_s": round(time.perf_counter() - t0, 2),
    }


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    reuse = "--reuse-synth" in sys.argv[1:]
    bd = Path(args[0]) if args else Path("/dev/shm/vmh_exp24")
    print(json.dumps(extract_and_prove_exp24(bd, reuse_synth=reuse), indent=2))
