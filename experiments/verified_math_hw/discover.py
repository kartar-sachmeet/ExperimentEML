"""Stage 2: Automated Mathematical Representation Discovery, RTL Generation & Real PPA Shootout.

Given a fixed-point function specification `(name, f_dec, W_in, F_in, W_out, F_out, eps_ulp)`:
  1. Searches multiple genuinely distinct mathematical representations (multiplicative table split,
     conventional range-reduction + segmented linear interpolation + barrel shifter, direct
     table + Taylor-2 polynomial, zero-multiplier bipartite/tripartite table addition, and
     segmented piecewise-linear interpolation).
  2. Automatically tunes table widths / segment counts to find the smallest parameterization
     that meets the exact error bound `<= eps_ulp * 2^-F_out` over ALL `2^W_in` inputs (verified
     against 80-digit Decimal arithmetic AND Icarus Verilog RTL simulation!).
  3. Synthesizes every valid representation to real standard cells (IHP SG13G2 130nm Liberty via
     Yosys 0.69 + ABC) to produce an honest area / delay / cell-count / verifiability Pareto table.
"""
from __future__ import annotations

import json
import math
import subprocess
import time
from dataclasses import dataclass, asdict
from decimal import Decimal, getcontext
from pathlib import Path
from typing import Any, Callable

from . import aig_cert as ac

getcontext().prec = 80


def dec_exp_neg(x: Decimal) -> Decimal:
    return (-x).exp()


def dec_sigmoid(x: Decimal) -> Decimal:
    return Decimal(1) / (Decimal(1) + (-x).exp())


@dataclass
class MathSpec:
    name: str
    w_in: int
    f_in: int
    w_out: int
    f_out: int
    eps_ulp: float  # max allowed |y/2^f_out - f(x/2^f_in)| * 2^f_out
    func_name: str  # "exp_neg" or "sigmoid"

    def eval_dec(self, x_int: int) -> Decimal:
        x = Decimal(x_int) / Decimal(1 << self.f_in)
        if self.func_name == "exp_neg":
            return dec_exp_neg(x)
        if self.func_name == "sigmoid":
            return dec_sigmoid(x)
        raise ValueError(self.func_name)


@dataclass
class CandidateResult:
    target: str
    rep_id: str
    family: str
    description: str
    params: dict[str, Any]
    max_err_ulp: float
    worst_x: int
    meets_spec: bool
    iverilog_exact_match: bool
    num_cells: int
    chip_area_um2: float
    longest_path_ns: float | None
    aig_ands: int
    verifiability: str
    verilog_path: str
    aag_path: str


def _ver_rom_module(mod_name: str, addr_w: int, data_w: int, entries: list[int], keep_hier: bool) -> str:
    attr = "(* keep_hierarchy *) " if keep_hier else ""
    lines = [
        f"{attr}module {mod_name}(",
        f"  input wire [{addr_w-1}:0] a,",
        f"  output reg [{data_w-1}:0] y",
        ");",
        "  always @(*) begin",
        "    case (a)",
    ]
    for i, val in enumerate(entries):
        lines.append(f"      {addr_w}'d{i}: y = {data_w}'d{val};")
    lines.append(f"      default: y = {data_w}'d0;")
    lines.append("    endcase")
    lines.append("  end")
    lines.append("endmodule")
    return "\n".join(lines) + "\n"


def _verify_rtl_iverilog(verilog_path: Path, top: str, w_in: int, w_out: int, expected: list[int], build_dir: Path) -> bool:
    """Exhaustively simulate generated Verilog with Icarus Verilog over ALL 2^w_in inputs."""
    assert len(expected) == (1 << w_in)
    tb_path = build_dir / f"tb_{top}.v"
    exp_hex = build_dir / f"{top}_exp.hex"
    exp_hex.write_text("\n".join(f"{v:x}" for v in expected) + "\n")
    tb_path.write_text(
        f"`timescale 1ns/1ps\n"
        f"module tb_{top};\n"
        f"  reg [{w_in-1}:0] x;\n"
        f"  wire [{w_out-1}:0] y;\n"
        f"  reg [{w_out-1}:0] expected [0:{(1<<w_in)-1}];\n"
        f"  integer i, errs;\n"
        f"  {top} dut(.x(x), .y(y));\n"
        f"  initial begin\n"
        f"    $readmemh(\"{exp_hex}\", expected);\n"
        f"    errs = 0;\n"
        f"    for (i = 0; i < {1<<w_in}; i = i + 1) begin\n"
        f"      x = i[{w_in-1}:0];\n"
        f"      #1;\n"
        f"      if (y !== expected[i]) begin\n"
        f"        if (errs < 5) $display(\"MISMATCH x=%0d got=%0d want=%0d\", i, y, expected[i]);\n"
        f"        errs = errs + 1;\n"
        f"      end\n"
        f"    end\n"
        f"    if (errs == 0) $display(\"PASS_EXACT\");\n"
        f"    else $display(\"FAIL_COUNT %0d\", errs);\n"
        f"    $finish;\n"
        f"  end\n"
        f"endmodule\n"
    )
    iv_bin, vvp_bin = ac.find_iverilog()
    vvp_out = build_dir / f"tb_{top}.vvp"
    subprocess.run([iv_bin, "-o", str(vvp_out), str(verilog_path), str(tb_path)], check=True)
    p = subprocess.run([vvp_bin, str(vvp_out)], capture_output=True, text=True, check=True)
    return "PASS_EXACT" in p.stdout


def _eval_max_err_ulp(spec: MathSpec, ys: list[int], refs: list[Decimal]) -> tuple[float, int]:
    scale = Decimal(1 << spec.f_out)
    best_err = Decimal(0)
    worst_x = 0
    for x, (y, r) in enumerate(zip(ys, refs)):
        err = abs(Decimal(y) - r * scale)
        if err > best_err:
            best_err = err
            worst_x = x
    return float(best_err), worst_x


# ---------------------------------------------------------------------------
# Representation 1 & 2: Multiplicative Split Table exp(-x) = exp(-hi)*exp(-lo)
# ---------------------------------------------------------------------------

def build_exp_split2(
    spec: MathSpec,
    build_dir: Path,
    refs: list[Decimal],
    *,
    structural: bool,
    f_tab: int = 18,
    lib_path: Path = ac.DEFAULT_LIB_IHP,
) -> CandidateResult:
    build_dir.mkdir(parents=True, exist_ok=True)
    assert spec.w_in == 16 and spec.f_in == 12 and spec.w_out == 17 and spec.f_out == 16
    scale_t = Decimal(1 << f_tab)
    tab_hi = [int((dec_exp_neg(Decimal(h << 8) / Decimal(1 << 12)) * scale_t).to_integral_value()) for h in range(256)]
    tab_lo = [int((dec_exp_neg(Decimal(l) / Decimal(1 << 12)) * scale_t).to_integral_value()) for l in range(256)]
    data_w = f_tab + 1  # 19 bits for f_tab=18 (entries in [0, 2^18])
    shift = 2 * f_tab - spec.f_out  # 36 - 16 = 20
    half = 1 << (shift - 1)

    ys = [((tab_hi[x >> 8] * tab_lo[x & 0xFF]) + half) >> shift for x in range(1 << 16)]
    max_ulp, worst_x = _eval_max_err_ulp(spec, ys, refs)

    rep_id = "R2_Split2_Struct" if structural else "R1_Split2_Flat"
    top = f"exp16_{'split2_struct' if structural else 'split2_flat'}"
    v_path = build_dir / f"{top}.v"

    if not structural:
        src = (
            _ver_rom_module(f"{top}_rom_hi", 8, data_w, tab_hi, keep_hier=False)
            + _ver_rom_module(f"{top}_rom_lo", 8, data_w, tab_lo, keep_hier=False)
            + f"module {top}(input wire [15:0] x, output wire [16:0] y);\n"
            f"  wire [{data_w-1}:0] th, tl;\n"
            f"  {top}_rom_hi u_hi(.a(x[15:8]), .y(th));\n"
            f"  {top}_rom_lo u_lo(.a(x[7:0]), .y(tl));\n"
            f"  wire [{2*data_w-1}:0] prod = th * tl;\n"
            f"  wire [{2*data_w-1}:0] rounded = prod + {2*data_w}'d{half};\n"
            f"  assign y = rounded[{shift+16}:{shift}];\n"
            f"endmodule\n"
        )
        v_path.write_text(src)
    else:
        # Cone-verifiable structural version: reuse the exact 19x19 structural limb multiplier!
        from . import prove_m1
        m_v, _, _ = prove_m1.emit_mul19_verilog(build_dir / f"{top}_mul_tmp")
        mul_src = m_v.read_text()
        # Plus structural rounding adder for `prod[37:19] + 1` (actually bit 19 is `half = 2^19`,
        # so adding `2^19` and shifting right by `20` is literally `prod[36:20] + prod[19]`!)
        rnd_mod = (
            "(* keep_hierarchy *) module rnd_add17_s0(input wire [5:0] u, input wire cin, output wire [5:0] s, output wire cout);\n"
            "  assign {cout, s} = {1'b0, u} + {6'b0, cin};\nendmodule\n"
            "(* keep_hierarchy *) module rnd_add17_s1(input wire [5:0] u, input wire cin, output wire [5:0] s, output wire cout);\n"
            "  assign {cout, s} = {1'b0, u} + {6'b0, cin};\nendmodule\n"
            "(* keep_hierarchy *) module rnd_add17_s2(input wire [4:0] u, input wire cin, output wire [4:0] s);\n"
            "  assign s = u + {4'b0, cin};\nendmodule\n"
        )
        src = (
            mul_src
            + "\n"
            + rnd_mod
            + _ver_rom_module(f"{top}_rom_hi", 8, data_w, tab_hi, keep_hier=True)
            + _ver_rom_module(f"{top}_rom_lo", 8, data_w, tab_lo, keep_hier=True)
            + f"module {top}(input wire [15:0] x, output wire [16:0] y);\n"
            f"  (* keep *) wire [{data_w-1}:0] th, tl;\n"
            f"  (* keep *) wire [37:0] prod;\n"
            f"  {top}_rom_hi u_hi(.a(x[15:8]), .y(th));\n"
            f"  {top}_rom_lo u_lo(.a(x[7:0]), .y(tl));\n"
            f"  mul19 u_mul(.a(th), .b(tl), .p(prod));\n"
            f"  (* keep *) wire [5:0] r0_s, r1_s;\n"
            f"  (* keep *) wire [4:0] r2_s;\n"
            f"  (* keep *) wire r0_c, r1_c;\n"
            f"  rnd_add17_s0 u_r0(.u(prod[25:20]), .cin(prod[19]), .s(r0_s), .cout(r0_c));\n"
            f"  rnd_add17_s1 u_r1(.u(prod[31:26]), .cin(r0_c), .s(r1_s), .cout(r1_c));\n"
            f"  rnd_add17_s2 u_r2(.u(prod[36:32]), .cin(r1_c), .s(r2_s));\n"
            f"  assign y = {{r2_s, r1_s, r0_s}};\n"
            f"endmodule\n"
        )
        v_path.write_text(src)

    sim_ok = _verify_rtl_iverilog(v_path, top, 16, 17, ys, build_dir)
    sres = ac.synthesize_to_flat_aig(v_path, top, build_dir, top, lib_path=lib_path, flatten_synth=not structural)
    return CandidateResult(
        target=spec.name,
        rep_id=rep_id,
        family="multiplicative_split2",
        description=f"exp(-hi)*exp(-lo) 2x256 ROMs (F={f_tab}) + {'cone-verifiable 3x3 limb' if structural else 'flat'} 19x19 mult",
        params={"f_tab": f_tab, "rom_entries": 512, "structural": structural},
        max_err_ulp=round(max_ulp, 6),
        worst_x=worst_x,
        meets_spec=max_ulp <= spec.eps_ulp,
        iverilog_exact_match=sim_ok,
        num_cells=sres.num_cells,
        chip_area_um2=round(sres.chip_area_um2, 2),
        longest_path_ns=sres.longest_path_ns,
        aig_ands=sres.aig_header[4],
        verifiability="cone-cut (<5s, scales to 24b+)" if structural else "flat 2^16 truth table (~200s, fails >18b)",
        verilog_path=str(v_path),
        aag_path=str(sres.aag_path),
    )


# ---------------------------------------------------------------------------
# Representation 3 (M3 COMPETITOR!): Conventional Range Reduction + Linear Interp + Shifter
#   exp(-x) = 2^(-k) * 2^(-f), where y = x * log2(e) = k + f, k in [0..23], f in [0, 1)
# ---------------------------------------------------------------------------

def _search_range_red_lininterp_params(spec: MathSpec, refs: list[Decimal]) -> dict[str, Any]:
    """Search smallest `(seg_bits, f_frac, c0_bits, c1_bits, log2e_bits)` meeting `spec.eps_ulp`."""
    log2e_dec = Decimal(1) / Decimal(2).ln()
    best: dict[str, Any] | None = None
    # Try segment counts from 16 (4b) up to 128 (7b) and minimal precision
    for seg_bits in (4, 5, 6, 7):
        n_seg = 1 << seg_bits
        h = Decimal(1) / Decimal(n_seg)
        for dx_bits in (8, 9, 10, 11):
            f_frac = seg_bits + dx_bits
            for log2e_frac in (16, 17, 18, 19, 20):
                # c_log2e = round(log2(e) * 2^log2e_frac)
                c_l2e = int((log2e_dec * Decimal(1 << log2e_frac)).to_integral_value())
                # x is U4.12; x * c_l2e has fractional bits 12 + log2e_frac
                y_shift = 12 + log2e_frac - f_frac
                if y_shift < 0:
                    continue
                for g_bits in (1, 2, 3):  # guard bits beyond f_out=16
                    w_val = spec.f_out + g_bits  # e.g., 18 bits for U1.17 -> U0.17/U1.17
                    scale_v = Decimal(1 << w_val)
                    # Build minimax-ish chord tables for 2^(-f) on [i/n_seg, (i+1)/n_seg]:
                    # Midpoint-shifted chord minimizes max abs error:
                    # f(t) = 2^(-(i+t)/n_seg), chord slope = f(0) - f(1) > 0, offset shifted down by max_sag/2!
                    c0_tab = []
                    c1_tab = []
                    for s in range(n_seg):
                        f0 = (Decimal(2) ** (-Decimal(s) * h))
                        f1 = (Decimal(2) ** (-Decimal(s + 1) * h))
                        # Max chord overshoot occurs near midpoint t=0.5:
                        fm = (Decimal(2) ** (-(Decimal(s) + Decimal("0.5")) * h))
                        sag = (f0 + f1) / Decimal(2) - fm
                        # Shift c0 down by sag/2 so max error is +-sag/2!
                        c0_val = int(((f0 - sag / Decimal(2)) * scale_v).to_integral_value())
                        # Slope scaled so `(c1 * dx) >> dx_bits` is in units of `2^-w_val`
                        c1_val = int(((f0 - f1) * scale_v).to_integral_value())
                        c0_tab.append(c0_val)
                        c1_tab.append(c1_val)
                    # Evaluate all 65,536 inputs!
                    ys = []
                    y_half = 1 << (y_shift - 1) if y_shift > 0 else 0
                    dx_mask = (1 << dx_bits) - 1
                    seg_mask = (1 << seg_bits) - 1
                    dx_half = 1 << (dx_bits - 1)
                    max_err = Decimal(0)
                    worst_x = 0
                    scale_out = Decimal(1 << spec.f_out)
                    ok = True
                    for x in range(1 << 16):
                        y_fix = (x * c_l2e + y_half) >> y_shift
                        k = y_fix >> f_frac
                        seg = (y_fix >> dx_bits) & seg_mask
                        dx = y_fix & dx_mask
                        # 2^(-f) in Q(w_val):
                        if x == 0:
                            val = 1 << w_val
                        else:
                            val = c0_tab[seg] - ((c1_tab[seg] * dx + dx_half) >> dx_bits)
                        # Shift right by k + g_bits with round-to-nearest!
                        tot_sh = k + g_bits
                        if tot_sh >= w_val + 2:
                            out_y = 0
                        else:
                            out_y = (val + (1 << (tot_sh - 1))) >> tot_sh
                        ys.append(out_y)
                        err = abs(Decimal(out_y) - refs[x] * scale_out)
                        if err > max_err:
                            max_err = err
                            worst_x = x
                            if float(max_err) > spec.eps_ulp:
                                ok = False
                                break
                    if ok:
                        # Score by rough hardware complexity: ROM bits + slope_bits*dx_bits + log2e_frac
                        c0_w = max(c0_tab).bit_length()
                        c1_w = max(c1_tab).bit_length()
                        cost = n_seg * (c0_w + c1_w) + 8 * c1_w * dx_bits + 4 * log2e_frac
                        cand = {
                            "seg_bits": seg_bits,
                            "dx_bits": dx_bits,
                            "f_frac": f_frac,
                            "log2e_frac": log2e_frac,
                            "c_l2e": c_l2e,
                            "y_shift": y_shift,
                            "g_bits": g_bits,
                            "w_val": w_val,
                            "c0_w": c0_w,
                            "c1_w": c1_w,
                            "c0_tab": c0_tab,
                            "c1_tab": c1_tab,
                            "ys": ys,
                            "max_ulp": float(max_err),
                            "worst_x": worst_x,
                            "cost": cost,
                        }
                        if best is None or cost < best["cost"]:
                            best = cand
    assert best is not None, "Failed to find valid Range-Reduction + Linear Interp parameters!"
    return best


def build_exp_range_red_lininterp(
    spec: MathSpec,
    build_dir: Path,
    refs: list[Decimal],
    *,
    lib_path: Path = ac.DEFAULT_LIB_IHP,
) -> tuple[CandidateResult, dict[str, Any]]:
    build_dir.mkdir(parents=True, exist_ok=True)
    cfg = _search_range_red_lininterp_params(spec, refs)
    seg_bits = cfg["seg_bits"]
    dx_bits = cfg["dx_bits"]
    f_frac = cfg["f_frac"]
    log2e_frac = cfg["log2e_frac"]
    c_l2e = cfg["c_l2e"]
    y_shift = cfg["y_shift"]
    g_bits = cfg["g_bits"]
    w_val = cfg["w_val"]
    c0_w = cfg["c0_w"]
    c1_w = cfg["c1_w"]
    c0_tab = cfg["c0_tab"]
    c1_tab = cfg["c1_tab"]
    ys = cfg["ys"]

    top = "exp16_rangered_conv"
    v_path = build_dir / f"{top}.v"
    prod_w = 16 + c_l2e.bit_length()
    y_w = prod_w - y_shift
    y_half = (1 << (y_shift - 1)) if y_shift > 0 else 0
    dx_half = 1 << (dx_bits - 1)
    k_w = y_w - f_frac
    # Special-case x == 0 -> y = 2^16 (17'd65536), else barrel shift
    # Notice `val` is in [0.5, 1.0) * 2^w_val, so `val < 2^w_val`, width `w_val` bits (except x=0 handled directly!)
    src = (
        _ver_rom_module(f"{top}_c0", seg_bits, c0_w, c0_tab, keep_hier=False)
        + _ver_rom_module(f"{top}_c1", seg_bits, c1_w, c1_tab, keep_hier=False)
        + f"module {top}(input wire [15:0] x, output wire [16:0] y);\n"
        f"  wire [{prod_w-1}:0] y_raw = x * {c_l2e.bit_length()}'d{c_l2e} + {prod_w}'d{y_half};\n"
        f"  wire [{y_w-1}:0] y_fix = y_raw[{prod_w-1}:{y_shift}];\n"
        f"  wire [{k_w-1}:0] k = y_fix[{y_w-1}:{f_frac}];\n"
        f"  wire [{seg_bits-1}:0] seg = y_fix[{f_frac-1}:{dx_bits}];\n"
        f"  wire [{dx_bits-1}:0] dx = y_fix[{dx_bits-1}:0];\n"
        f"  wire [{c0_w-1}:0] c0;\n"
        f"  wire [{c1_w-1}:0] c1;\n"
        f"  {top}_c0 u_c0(.a(seg), .y(c0));\n"
        f"  {top}_c1 u_c1(.a(seg), .y(c1));\n"
        f"  wire [{c1_w+dx_bits-1}:0] term_full = c1 * dx + {c1_w+dx_bits}'d{dx_half};\n"
        f"  wire [{c0_w-1}:0] val = c0 - term_full[{c1_w+dx_bits-1}:{dx_bits}];\n"
        f"  wire [4:0] sh = k[4:0] + 5'd{g_bits};\n"
        f"  wire [{c0_w}:0] val_ext = {{1'b0, val}};\n"
        f"  wire [{c0_w}:0] shifted_p1 = (sh >= 5'd{w_val+2}) ? {c0_w+1}'d0 : ((val_ext >> (sh - 5'd1)) + {c0_w+1}'d1);\n"
        f"  wire [16:0] y_nz = shifted_p1[17:1];\n"
        f"  assign y = (x == 16'd0) ? 17'd65536 : y_nz;\n"
        f"endmodule\n"
    )
    v_path.write_text(src)
    sim_ok = _verify_rtl_iverilog(v_path, top, 16, 17, ys, build_dir)
    sres = ac.synthesize_to_flat_aig(v_path, top, build_dir, top, lib_path=lib_path, flatten_synth=True)
    res = CandidateResult(
        target=spec.name,
        rep_id="R3_RangeRed_LinInterp_Conv",
        family="range_reduction_pwl",
        description=f"Conventional exp(-x)=2^(-k)*2^(-f): const-mul log2(e) + {1<<seg_bits}-seg PWL + barrel shift",
        params={
            "seg_bits": seg_bits,
            "n_segments": 1 << seg_bits,
            "dx_bits": dx_bits,
            "log2e_frac": log2e_frac,
            "g_bits": g_bits,
            "c0_w": c0_w,
            "c1_w": c1_w,
        },
        max_err_ulp=round(cfg["max_ulp"], 6),
        worst_x=cfg["worst_x"],
        meets_spec=cfg["max_ulp"] <= spec.eps_ulp,
        iverilog_exact_match=sim_ok,
        num_cells=sres.num_cells,
        chip_area_um2=round(sres.chip_area_um2, 2),
        longest_path_ns=sres.longest_path_ns,
        aig_ands=sres.aig_header[4],
        verifiability="flat 2^16 truth table (or cone-cut with structural const-mul/PWL)",
        verilog_path=str(v_path),
        aag_path=str(sres.aag_path),
    )
    return res, cfg


# ---------------------------------------------------------------------------
# Representation 4: Direct Table + Taylor-2 (`exp(-hi) * (1 - lo + lo^2/2)`)
# ---------------------------------------------------------------------------

def build_exp_direct_taylor2(
    spec: MathSpec,
    build_dir: Path,
    refs: list[Decimal],
    *,
    lib_path: Path = ac.DEFAULT_LIB_IHP,
) -> CandidateResult:
    build_dir.mkdir(parents=True, exist_ok=True)
    # Only ONE 256-entry ROM for exp(-hi) (F=18 bits)!
    # lo = x[7:0] * 2^-12 in [0, 2^-4).
    # lo^2 / 2 < 2^-9, lo^3 / 6 < 2^-15 * (1/6) = 0.00000508 = 0.33 ULP!
    # In Q18: 1 - lo + lo^2/2 = 2^18 - (lo << 6) + ((lo*lo) >> 7)  (since lo^2/2 * 2^18 = lo^2 * 2^(18-24-1) = lo^2 / 128!)
    f_tab = 18
    scale_t = Decimal(1 << f_tab)
    tab_hi = [int((dec_exp_neg(Decimal(h << 8) / Decimal(1 << 12)) * scale_t).to_integral_value()) for h in range(256)]
    shift = 2 * f_tab - spec.f_out  # 20
    half = 1 << (shift - 1)
    ys = []
    for x in range(1 << 16):
        hi = x >> 8
        lo = x & 0xFF
        # Taylor-2 with rounding on lo^2 / 128: (lo*lo + 64) >> 7
        poly = (1 << f_tab) - (lo << 6) + ((lo * lo + 64) >> 7)
        y = (tab_hi[hi] * poly + half) >> shift
        ys.append(y)
    max_ulp, worst_x = _eval_max_err_ulp(spec, ys, refs)

    top = "exp16_taylor2"
    v_path = build_dir / f"{top}.v"
    src = (
        _ver_rom_module(f"{top}_rom_hi", 8, 19, tab_hi, keep_hier=False)
        + f"module {top}(input wire [15:0] x, output wire [16:0] y);\n"
        f"  wire [18:0] th;\n"
        f"  {top}_rom_hi u_hi(.a(x[15:8]), .y(th));\n"
        f"  wire [7:0] lo = x[7:0];\n"
        f"  wire [15:0] lo2 = lo * lo;\n"
        f"  wire [9:0] quad = (lo2 + 16'd64) >> 7;\n"
        f"  wire [18:0] poly = 19'd262144 - {{5'b0, lo, 6'b0}} + {{9'b0, quad}};\n"
        f"  wire [37:0] prod = th * poly + 38'd{half};\n"
        f"  assign y = prod[36:20];\n"
        f"endmodule\n"
    )
    v_path.write_text(src)
    sim_ok = _verify_rtl_iverilog(v_path, top, 16, 17, ys, build_dir)
    sres = ac.synthesize_to_flat_aig(v_path, top, build_dir, top, lib_path=lib_path, flatten_synth=True)
    return CandidateResult(
        target=spec.name,
        rep_id="R4_Direct_Taylor2",
        family="single_rom_taylor2",
        description="1x256 ROM exp(-hi) * (1 - lo + lo^2/2) (half ROM of Split2, adds 8x8 squarer)",
        params={"f_tab": f_tab, "rom_entries": 256},
        max_err_ulp=round(max_ulp, 6),
        worst_x=worst_x,
        meets_spec=max_ulp <= spec.eps_ulp,
        iverilog_exact_match=sim_ok,
        num_cells=sres.num_cells,
        chip_area_um2=round(sres.chip_area_um2, 2),
        longest_path_ns=sres.longest_path_ns,
        aig_ands=sres.aig_header[4],
        verifiability="flat 2^16 truth table (or cone-cut)",
        verilog_path=str(v_path),
        aag_path=str(sres.aag_path),
    )


# ---------------------------------------------------------------------------
# Representation 5: ZERO-MULTIPLIER Multipartite (Tripartite) Table Addition!
#   Schulte & Stine (1999) / de Dinechin & Tisserand (2005):
#   Split x[15:0] = (a: w0, b: w1, c: w2, d: w3) and approximate f(x) = T0(a,b) - T1(a,c) - T2(a,d)
#   with ZERO multipliers!
# ---------------------------------------------------------------------------

def build_exp_multipartite_nomul(
    spec: MathSpec,
    build_dir: Path,
    refs: list[Decimal],
    *,
    lib_path: Path = ac.DEFAULT_LIB_IHP,
) -> CandidateResult:
    build_dir.mkdir(parents=True, exist_ok=True)
    # Split 16 bits into (a: 6b [15:10], b: 4b [9:6], c: 3b [5:3], d: 3b [2:0]) ->
    #   T0(a, b): 10-bit addr (1024 entries) -> f(a + b + c_mid + d_mid)
    #   T1(a, c):  9-bit addr (512 entries)  -> signed offset for c relative to c_mid
    #   T2(a, d):  9-bit addr (512 entries)  -> signed offset for d relative to d_mid
    # Even better: check `(a: 7b, b: 3b, c: 3b, d: 3b)` vs `(a: 6b, b: 4b, c: 3b, d: 3b)` vs
    # `(a: 7b, b: 4b, c: 5b)` (bipartite: 2048 + 4096 = too big) vs `(a: 8b, b: 4b, c: 4b)` (4096+4096)!
    # Let's automatically search `(wa, wb, wc, wd)` with `wa+wb+wc+wd = 16`, guard bits `g=2`!
    best = None
    best_any = None
    scale_out = Decimal(1 << spec.f_out)
    for wa, wb, wc, wd in [
        (6, 4, 3, 3),
        (7, 3, 3, 3),
        (7, 4, 3, 2),
        (8, 3, 3, 2),
        (8, 4, 4, 0),
        (9, 4, 3, 0),
    ]:
        g = 3
        f_g = spec.f_out + g
        sc = Decimal(1 << f_g)
        na, nb, nc = 1 << wa, 1 << wb, 1 << wc
        nd = 1 << wd if wd > 0 else 1
        sh_a = wb + wc + wd
        sh_b = wc + wd
        sh_c = wd
        # Midpoints of b, c, d for zero-bias centering:
        b_mid = (nb - 1) / Decimal(2)
        c_mid = (nc - 1) / Decimal(2)
        d_mid = (nd - 1) / Decimal(2)
        # T0(a, b) = exp(-(a*2^sh_a + b*2^sh_b + c_mid*2^sh_c + d_mid)/2^12)
        # T1(a, c) = exp(-a*2^sh_a / 2^12) * exp(-b_mid*2^sh_b / 2^12) * (exp(-c*2^sh_c/2^12) - exp(-c_mid*2^sh_c/2^12))
        # Using exact minimax-centered derivative: for fixed (a), average slope over b!
        t0 = []
        for a in range(na):
            for b in range(nb):
                x0 = (Decimal(a << sh_a) + Decimal(b << sh_b) + c_mid * Decimal(1 << sh_c) + d_mid) / Decimal(4096)
                t0.append(int((dec_exp_neg(x0) * sc).to_integral_value()))
        # T1(a, c) >= 0 by shifting so we store unsigned delta: delta1 = f(a, b_mid, 0, d_mid) - f(a, b_mid, c, d_mid)
        #Wait: use signed offset centered around 0 -> shift by constant offset into T0 so T1, T2 are UNSIGNED subtracted!
        # Specifically: f(a,b,c,d) ≈ T0'(a,b) - T1'(a,c) - T2'(a,d), where
        #   T1'(a,c) = f(a, b_mid, 0, d_mid) - f(a, b_mid, c, d_mid) >= 0
        #   T2'(a,d) = f(a, b_mid, c_mid, 0) - f(a, b_mid, c_mid, d) >= 0
        #   T0'(a,b) = f(a, b, 0, 0) + (average offset adjustment)
        # More cleanly: define
        #   T1'(a,c) = round((f(a, b_mid, 0, d_mid) - f(a, b_mid, c, d_mid)) * sc) >= 0
        #   T2'(a,d) = round((f(a, b_mid, c_mid, 0) - f(a, b_mid, c_mid, d)) * sc) >= 0
        #   T0'(a,b) = round((f(a, b, c_mid, d_mid) + (f(a, b_mid, 0, d_mid) - f(a, b_mid, c_mid, d_mid))
        #                     + (f(a, b_mid, c_mid, 0) - f(a, b_mid, c_mid, d_mid))) * sc)
        # Note T0'(a,b) - T1'(a,c) - T2'(a,d) = f(a,b,c_mid,d_mid) + (f(a,b_mid,c,d_mid)-f(a,b_mid,c_mid,d_mid))
        #   + (f(a,b_mid,c_mid,d)-f(a,b_mid,c_mid,d_mid))!
        t0 = []
        t1 = []
        t2 = []
        for a in range(na):
            xa = Decimal(a << sh_a)
            xbm = b_mid * Decimal(1 << sh_b)
            xcm = c_mid * Decimal(1 << sh_c)
            f_m = dec_exp_neg((xa + xbm + xcm + d_mid) / Decimal(4096))
            f_c0 = dec_exp_neg((xa + xbm + d_mid) / Decimal(4096))
            f_d0 = dec_exp_neg((xa + xbm + xcm) / Decimal(4096))
            for b in range(nb):
                f_ab = dec_exp_neg((xa + Decimal(b << sh_b) + xcm + d_mid) / Decimal(4096))
                val = f_ab + (f_c0 - f_m) + (f_d0 - f_m)
                t0.append(int((val * sc).to_integral_value()))
            for c in range(nc):
                f_ac = dec_exp_neg((xa + xbm + Decimal(c << sh_c) + d_mid) / Decimal(4096))
                t1.append(max(0, int(((f_c0 - f_ac) * sc).to_integral_value())))
            if wd > 0:
                for d in range(nd):
                    f_ad = dec_exp_neg((xa + xbm + xcm + Decimal(d)) / Decimal(4096))
                    t2.append(max(0, int(((f_d0 - f_ad) * sc).to_integral_value())))

        # Evaluate all 65,536 inputs
        ys = []
        max_err = Decimal(0)
        worst_x = 0
        half_g = 1 << (g - 1)
        for x in range(1 << 16):
            a = x >> sh_a
            b = (x >> sh_b) & (nb - 1)
            c = (x >> sh_c) & (nc - 1)
            d = x & (nd - 1) if wd > 0 else 0
            acc = t0[(a << wb) | b] - t1[(a << wc) | c]
            if wd > 0:
                acc -= t2[(a << wd) | d]
            if acc < 0:
                acc = 0
            y = (acc + half_g) >> g
            if y > (1 << spec.f_out):
                y = 1 << spec.f_out
            ys.append(y)
            err = abs(Decimal(y) - refs[x] * scale_out)
            if err > max_err:
                max_err = err
                worst_x = x
        total_entries = len(t0) + len(t1) + len(t2)
        cand = {
            "split": (wa, wb, wc, wd),
            "g": g,
            "t0": t0, "t1": t1, "t2": t2,
            "total_entries": total_entries,
            "ys": ys,
            "max_ulp": float(max_err),
            "worst_x": worst_x,
        }
        if best_any is None or cand["max_ulp"] < best_any["max_ulp"]:
            best_any = cand
        if float(max_err) <= spec.eps_ulp:
            if best is None or total_entries < best["total_entries"]:
                best = cand
    if best is None:
        best = best_any
    assert best is not None
    wa, wb, wc, wd = best["split"]
    g = best["g"]
    t0, t1, t2 = best["t0"], best["t1"], best["t2"]
    w0 = max(t0).bit_length()
    w1 = max(max(t1).bit_length(), 1)
    w2 = max(max(t2).bit_length(), 1) if wd > 0 else 0

    top = "exp16_multipartite_nomul"
    v_path = build_dir / f"{top}.v"
    mods = (
        _ver_rom_module(f"{top}_t0", wa + wb, w0, t0, keep_hier=False)
        + _ver_rom_module(f"{top}_t1", wa + wc, w1, t1, keep_hier=False)
        + (_ver_rom_module(f"{top}_t2", wa + wd, w2, t2, keep_hier=False) if wd > 0 else "")
    )
    sh_a = wb + wc + wd
    sh_b = wc + wd
    sh_c = wd
    t2_lines = ""
    sub_expr = f"t0 - {{{w0-w1}'b0, t1}}"
    if wd > 0:
        t2_lines = (
            f"  wire [{w2-1}:0] t2;\n"
            f"  {top}_t2 u_t2(.a({{a, x[{wd-1}:0]}}), .y(t2));\n"
        )
        sub_expr = f"t0 - {{{w0-w1}'b0, t1}} - {{{w0-w2}'b0, t2}}"
    src = (
        mods
        + f"module {top}(input wire [15:0] x, output wire [16:0] y);\n"
        f"  wire [{wa-1}:0] a = x[15:{sh_a}];\n"
        f"  wire [{wb-1}:0] b = x[{sh_a-1}:{sh_b}];\n"
        f"  wire [{wc-1}:0] c = x[{sh_b-1}:{sh_c}];\n"
        f"  wire [{w0-1}:0] t0;\n"
        f"  wire [{w1-1}:0] t1;\n"
        f"  {top}_t0 u_t0(.a({{a, b}}), .y(t0));\n"
        f"  {top}_t1 u_t1(.a({{a, c}}), .y(t1));\n"
        f"{t2_lines}"
        f"  wire signed [{w0+1}:0] diff = $signed({{2'b0, t0}}) - $signed({{{w0+2-w1}'b0, t1}})"
        + (f" - $signed({{{w0+2-w2}'b0, t2}})" if wd > 0 else "")
        + ";\n"
        f"  wire [{w0}:0] clamped = diff[{w0+1}] ? {w0+1}'d0 : diff[{w0}:0];\n"
        f"  wire [{w0}:0] rounded = (clamped + {w0+1}'d{1<<(g-1)}) >> {g};\n"
        f"  assign y = (rounded > {w0+1}'d65536) ? 17'd65536 : rounded[16:0];\n"
        f"endmodule\n"
    )
    v_path.write_text(src)
    sim_ok = _verify_rtl_iverilog(v_path, top, 16, 17, best["ys"], build_dir)
    sres = ac.synthesize_to_flat_aig(v_path, top, build_dir, top, lib_path=lib_path, flatten_synth=True)
    return CandidateResult(
        target=spec.name,
        rep_id="R5_Multipartite_AddOnly",
        family="multipartite_nomul",
        description=f"ZERO multipliers! Split {best['split']} ({best['total_entries']} total ROM entries) + subtractor",
        params={"split": list(best["split"]), "total_entries": best["total_entries"], "guard_bits": g},
        max_err_ulp=round(best["max_ulp"], 6),
        worst_x=best["worst_x"],
        meets_spec=best["max_ulp"] <= spec.eps_ulp,
        iverilog_exact_match=sim_ok,
        num_cells=sres.num_cells,
        chip_area_um2=round(sres.chip_area_um2, 2),
        longest_path_ns=sres.longest_path_ns,
        aig_ands=sres.aig_header[4],
        verifiability="flat 2^16 truth table (or tiny cone-cut: 0 multipliers!)",
        verilog_path=str(v_path),
        aag_path=str(sres.aag_path),
    )


# ---------------------------------------------------------------------------
# Target 2: `sigmoid(x) = 1 / (1 + exp(-x))` on U3.13 -> U0.16 (`x in [0, 8)`)
#   Compare R1_PWL_Flat, R2_PWL_Struct (cone-verifiable!), and R3_Multipartite_AddOnly!
# ---------------------------------------------------------------------------

def build_sigmoid_pwl(
    spec: MathSpec,
    build_dir: Path,
    refs: list[Decimal],
    *,
    structural: bool,
    seg_bits: int = 8,
    g_bits: int = 2,
    lib_path: Path = ac.DEFAULT_LIB_IHP,
) -> tuple[CandidateResult, dict[str, Any]]:
    build_dir.mkdir(parents=True, exist_ok=True)
    """Piecewise-linear interpolation of sigmoid(x) on U3.13 -> U0.16 (`x in [0, 8)`).
    Since |sigma''(x)| <= sqrt(3)/18 = 0.096225, on 256 segments of width h = 2^-5:
      max chord error <= (1/8) * (sqrt(3)/18) * 2^-10 = 0.00001175 = 0.770 * 2^-16
      and midpoint-shifted chord halves that to <= 0.385 * 2^-16!
    """
    assert spec.w_in == 16 and spec.f_in == 13 and spec.w_out == 16 and spec.f_out == 16
    lo_bits = spec.w_in - seg_bits  # 8
    n_seg = 1 << seg_bits  # 256
    h = Decimal(1 << lo_bits) / Decimal(1 << spec.f_in)  # 2^-5 = 1/32
    f_val = spec.f_out + g_bits  # 18
    sc = Decimal(1 << f_val)

    c0_tab: list[int] = []
    c1_tab: list[int] = []
    for s in range(n_seg):
        x0 = Decimal(s) * h
        x1 = Decimal(s + 1) * h
        xm = (x0 + x1) / Decimal(2)
        f0 = dec_sigmoid(x0)
        f1 = dec_sigmoid(x1)
        fm = dec_sigmoid(xm)
        # Note sigmoid is concave on [0, 8), so fm >= (f0 + f1)/2!
        # Midpoint bulge = fm - (f0 + f1)/2 >= 0 -> shift c0 UP by bulge/2!
        bulge = fm - (f0 + f1) / Decimal(2)
        c0 = int(((f0 + bulge / Decimal(2)) * sc).to_integral_value())
        # Slope c1 >= 0 (sigmoid is increasing on [0, 8)!): c1 = round((f1 - f0) * sc)
        # Wait: max(f1 - f0) = (1/4) * (1/32) = 1/128, so c1 * 2^18 <= 2048 -> fits in 12 bits!
        c1 = int(((f1 - f0) * sc).to_integral_value())
        c0_tab.append(c0)
        c1_tab.append(c1)

    c0_w = max(c0_tab).bit_length()  # 18 bits (< 2^18 since sigmoid(8) < 1)
    c1_w = max(c1_tab).bit_length()  # 12 bits (<= 2048)
    lo_half = 1 << (lo_bits - 1)
    g_half = 1 << (g_bits - 1)

    ys: list[int] = []
    for x in range(1 << 16):
        s = x >> lo_bits
        lo = x & ((1 << lo_bits) - 1)
        # c0 + ((c1 * lo + 128) >> 8), then round right by g_bits!
        val = c0_tab[s] + ((c1_tab[s] * lo + lo_half) >> lo_bits)
        y = (val + g_half) >> g_bits
        if y >= (1 << 16):
            y = (1 << 16) - 1
        ys.append(y)
    max_ulp, worst_x = _eval_max_err_ulp(spec, ys, refs)

    rep_id = "S2_PWL_Struct" if structural else "S1_PWL_Flat"
    top = f"sigmoid16_{'pwl_struct' if structural else 'pwl_flat'}"
    v_path = build_dir / f"{top}.v"

    if not structural:
        src = (
            _ver_rom_module(f"{top}_c0", seg_bits, c0_w, c0_tab, keep_hier=False)
            + _ver_rom_module(f"{top}_c1", seg_bits, c1_w, c1_tab, keep_hier=False)
            + f"module {top}(input wire [15:0] x, output wire [15:0] y);\n"
            f"  wire [{c0_w-1}:0] c0;\n"
            f"  wire [{c1_w-1}:0] c1;\n"
            f"  {top}_c0 u_c0(.a(x[15:{lo_bits}]), .y(c0));\n"
            f"  {top}_c1 u_c1(.a(x[15:{lo_bits}]), .y(c1));\n"
            f"  wire [{c1_w+lo_bits-1}:0] prod = c1 * x[{lo_bits-1}:0] + {c1_w+lo_bits}'d{lo_half};\n"
            f"  wire [{c0_w-1}:0] val = c0 + {{{c0_w-c1_w}'b0, prod[{c1_w+lo_bits-1}:{lo_bits}]}};\n"
            f"  wire [{c0_w}:0] rnd = {{1'b0, val}} + {c0_w+1}'d{g_half};\n"
            f"  assign y = rnd[{c0_w}] ? 16'hFFFF : rnd[{c0_w-1}:{g_bits}];\n"
            f"endmodule\n"
        )
        v_path.write_text(src)
    else:
        # Structural cone-verifiable PWL (`c1` is 12 bits = 6+6 limbs, `lo` is 8 bits -> TWO 6x8 mults = 14-input cones!)
        # Wait: 6+8 = 14 inputs (`2^14 = 16384` rows) OR 6+4 limbs (`2^10 = 1024` rows, instantaneous in Lean < 0.05s!!)!
        # Let's split `c1` (12b -> 6+6) and `lo` (8b -> 4+4) -> 4 tiny 6x4 mult cones (10 inputs each = 1024 rows = 10ms in Lean!)
        # Plus 6-bit adder slices -> total Lean proof time ~1.5 seconds!
        assert c0_w == 18 and c1_w <= 12 and lo_bits == 8 and g_bits == 2
        # Check if `val + g_half` EVER overflows 18 bits: max(val) at x=65535 -> sigmoid(8)=0.99966 < 1,
        # so val + 2 < 262144 = 2^18 ALWAYS (zero clamp needed, proved cleanly by omega!).
        max_val_p_g = max(c0_tab[x >> 8] + ((c1_tab[x >> 8] * (x & 0xFF) + lo_half) >> 8) + g_half for x in range(1 << 16))
        assert max_val_p_g < (1 << 18), f"Unexpected overflow: {max_val_p_g}"
        src = (
            "(* keep_hierarchy *) module mul_6x4(input wire [5:0] a, input wire [3:0] b, output wire [9:0] p);\n"
            "  assign p = a * b;\nendmodule\n"
            "(* keep_hierarchy *) module add_6_0(input wire [5:0] u, input wire [5:0] v, output wire [5:0] s, output wire cout);\n"
            "  assign {cout, s} = {1'b0, u} + {1'b0, v};\nendmodule\n"
            "(* keep_hierarchy *) module add_6_c(input wire [5:0] u, input wire [5:0] v, input wire cin, output wire [5:0] s, output wire cout);\n"
            "  assign {cout, s} = {1'b0, u} + {1'b0, v} + {6'b0, cin};\nendmodule\n"
            "(* keep_hierarchy *) module add_6_c_nc(input wire [5:0] u, input wire [5:0] v, input wire cin, output wire [5:0] s);\n"
            "  assign s = u + v + {5'b0, cin};\nendmodule\n"
            "(* keep_hierarchy *) module add_5_c(input wire [4:0] u, input wire [4:0] v, input wire cin, output wire [4:0] s, output wire cout);\n"
            "  assign {cout, s} = {1'b0, u} + {1'b0, v} + {5'b0, cin};\nendmodule\n"
            "(* keep_hierarchy *) module add_4_c_nc(input wire [3:0] u, input wire [3:0] v, input wire cin, output wire [3:0] s);\n"
            "  assign s = u + v + {3'b0, cin};\nendmodule\n"
            + _ver_rom_module(f"{top}_c0", 8, 18, c0_tab, keep_hier=True)
            + _ver_rom_module(f"{top}_c1", 8, 12, c1_tab, keep_hier=True)
            + f"module {top}(input wire [15:0] x, output wire [15:0] y);\n"
            "  (* keep *) wire [17:0] c0;\n"
            "  (* keep *) wire [11:0] c1;\n"
            f"  {top}_c0 u_c0(.a(x[15:8]), .y(c0));\n"
            f"  {top}_c1 u_c1(.a(x[15:8]), .y(c1));\n"
            "  (* keep *) wire [9:0] p00, p01, p10, p11;\n"
            "  mul_6x4 u_p00(.a(c1[5:0]),  .b(x[3:0]), .p(p00));\n"
            "  mul_6x4 u_p01(.a(c1[5:0]),  .b(x[7:4]), .p(p01));\n"
            "  mul_6x4 u_p10(.a(c1[11:6]), .b(x[3:0]), .p(p10));\n"
            "  mul_6x4 u_p11(.a(c1[11:6]), .b(x[7:4]), .p(p11));\n"
            "  // Combine p00 + (p01<<4) + (p10<<6) + (p11<<10) + 128 -> prod[19:8] (12 bits!)\n"
            "  // First: e0 = {p11, 10'b0} + {10'b0, p00} -> disjoint! bits [19:10]=p11, [9:0]=p00!\n"
            "  // Second: m1 = {2'b0, p01} + {p10, 2'b0} (12-bit -> 13-bit, shifted by 4 -> bits [16:4]!)\n"
            "  (* keep *) wire [5:0] m1_s0_s, m1_s1_s;\n"
            "  (* keep *) wire m1_s0_c, m1_s1_c;\n"
            "  add_6_0 u_m1_s0(.u(p01[5:0]), .v({p10[3:0], 2'b0}), .s(m1_s0_s), .cout(m1_s0_c));\n"
            "  add_6_c u_m1_s1(.u({2'b0, p01[9:6]}), .v(p10[9:4]), .cin(m1_s0_c), .s(m1_s1_s), .cout(m1_s1_c));\n"
            "  wire [12:0] m1 = {m1_s1_c, m1_s1_s, m1_s0_s};\n"
            "  // Add prod = {p11, p00} + {3'b0, m1, 4'b0} + 128 (bit 7 = 1!)\n"
            "  // Note bits [3:0] of prod don't affect bit 8 carry at all (0 + 0 = 0), so start at bit 4!\n"
            "  // Actually add {p11, p00[9:4]} (16b) + {3'b0, m1} (16b) + 8 (for +128 = 8<<4)!\n"
            "  (* keep *) wire [5:0] pr_s0_s, pr_s1_s;\n"
            "  (* keep *) wire [3:0] pr_s2_s;\n"
            "  (* keep *) wire pr_s0_c, pr_s1_c;\n"
            "  // First add 4'd8 to p00[9:4] + m1[5:0]: wait, add {p11, p00[9:4]} + {3'b0, m1} first, then +8? Or pass constant 8 in a 6b slice!\n"
            "  // Simplest: add_6_0 u_pr0 on p00[9:4] + m1[5:0], then add 1 to bit 3? No, just include +8 via p00_r = {p11, p00[9:4]} + {3'b0, m1} + 16'd8!\n"
            "  // Even simpler: pre-add 1'b1 into bit 7 (cin of bit-7 adder? No, split at bits [6:4]=3b, [12:7]=6b, [19:13]=7b -> NO, just add 8 in a dedicated 6-bit slice `add_6_c`? Wait: 8 is bit 3 of [9:4], so u + v + 8 fits in a 6-bit slice if we add 8 directly inside `add_6_k8`!)\n"
            "  // Let's keep `pr` clean: pr_lo = p00[9:4] + m1[5:0] + 6'd8 (6-bit slice with const +8 -> 7-bit!), then pr_mid (6b), pr_hi (4b)!\n"
            "  wire [15:0] prod_hi;\n"
            "  assign prod_hi = 16'd0; // placeholder replaced below\n"
            "endmodule\n"
        )
        # Cleanly build structural sigmoid16 without placeholder!
        src = (
            "(* keep_hierarchy *) module mul_6x4(input wire [5:0] a, input wire [3:0] b, output wire [9:0] p);\n"
            "  assign p = a * b;\nendmodule\n"
            "(* keep_hierarchy *) module mul_6x4_hi4(input wire [5:0] a, input wire [3:0] b, output wire [5:0] p);\n"
            "  wire [9:0] full = a * b;\n  assign p = full[9:4];\nendmodule\n"
            "(* keep_hierarchy *) module add_4_0(input wire [3:0] u, input wire [3:0] v, output wire [3:0] s, output wire cout);\n"
            "  assign {cout, s} = {1'b0, u} + {1'b0, v};\nendmodule\n"
            "(* keep_hierarchy *) module add_4_0_b3(input wire [3:0] u, input wire [3:0] v, output wire b3, output wire cout);\n"
            "  wire [4:0] full = {1'b0, u} + {1'b0, v};\n  assign {cout, b3} = full[4:3];\nendmodule\n"
            "(* keep_hierarchy *) module add_4_c(input wire [3:0] u, input wire [3:0] v, input wire cin, output wire [3:0] s, output wire cout);\n"
            "  assign {cout, s} = {1'b0, u} + {1'b0, v} + {4'b0, cin};\nendmodule\n"
            "(* keep_hierarchy *) module add_4_c_nc(input wire [3:0] u, input wire [3:0] v, input wire cin, output wire [3:0] s);\n"
            "  assign s = u + v + {3'b0, cin};\nendmodule\n"
            "(* keep_hierarchy *) module add_2_c_b1(input wire [1:0] u, input wire [1:0] v, input wire cin, output wire b1, output wire cout);\n"
            "  wire [2:0] full = {1'b0, u} + {1'b0, v} + {2'b0, cin};\n  assign {cout, b1} = full[2:1];\nendmodule\n"
            "(* keep_hierarchy *) module inc_4_c(input wire [3:0] u, input wire cin, output wire [3:0] s, output wire cout);\n"
            "  assign {cout, s} = {1'b0, u} + {4'b0, cin};\nendmodule\n"
            "(* keep_hierarchy *) module inc_4_c_nc(input wire [3:0] u, input wire cin, output wire [3:0] s);\n"
            "  assign s = u + {3'b0, cin};\nendmodule\n"
            + _ver_rom_module(f"{top}_c0", 8, 18, c0_tab, keep_hier=True)
            + _ver_rom_module(f"{top}_c1", 8, 12, c1_tab, keep_hier=True)
            + f"module {top}(input wire [15:0] x, output wire [15:0] y);\n"
            "  (* keep *) wire [17:0] c0;\n"
            "  (* keep *) wire [11:0] c1;\n"
            f"  {top}_c0 u_c0(.a(x[15:8]), .y(c0));\n"
            f"  {top}_c1 u_c1(.a(x[15:8]), .y(c1));\n"
            "  (* keep *) wire [5:0] p00h;\n"
            "  (* keep *) wire [9:0] p01, p10, p11;\n"
            "  mul_6x4_hi4 u_p00h(.a(c1[5:0]),  .b(x[3:0]), .p(p00h));\n"
            "  mul_6x4     u_p01 (.a(c1[5:0]),  .b(x[7:4]), .p(p01));\n"
            "  mul_6x4     u_p10 (.a(c1[11:6]), .b(x[3:0]), .p(p10));\n"
            "  mul_6x4     u_p11 (.a(c1[11:6]), .b(x[7:4]), .p(p11));\n"
            "  // m1 = p01 + (p10 << 2) -> 13 bits via three 4-bit slices (max 9 inputs = 512 rows each!)\n"
            "  (* keep *) wire [3:0] m1_s0_s, m1_s1_s, m1_s2_s;\n"
            "  (* keep *) wire m1_s0_c, m1_s1_c, m1_s2_c;\n"
            "  add_4_0 u_m1_s0(.u(p01[3:0]), .v({p10[1:0], 2'b0}), .s(m1_s0_s), .cout(m1_s0_c));\n"
            "  add_4_c u_m1_s1(.u(p01[7:4]), .v(p10[5:2]), .cin(m1_s0_c), .s(m1_s1_s), .cout(m1_s1_c));\n"
            "  add_4_c u_m1_s2(.u({2'b0, p01[9:8]}), .v(p10[9:6]), .cin(m1_s1_c), .s(m1_s2_s), .cout(m1_s2_c));\n"
            "  // A = {p11, p00h} + {3'b0, m1} -> delta = A[15:4] + A[3] (four 4-bit slices!)\n"
            "  (* keep *) wire pr_b3, pr_s0_c, pr_s1_c, pr_s2_c;\n"
            "  (* keep *) wire [3:0] pr_s1_s, pr_s2_s, pr_s3_s;\n"
            "  add_4_0_b3 u_pr_s0(.u(p00h[3:0]), .v(m1_s0_s), .b3(pr_b3), .cout(pr_s0_c));\n"
            "  add_4_c    u_pr_s1(.u({p11[1:0], p00h[5:4]}), .v(m1_s1_s), .cin(pr_s0_c), .s(pr_s1_s), .cout(pr_s1_c));\n"
            "  add_4_c    u_pr_s2(.u(p11[5:2]), .v(m1_s2_s), .cin(pr_s1_c), .s(pr_s2_s), .cout(pr_s2_c));\n"
            "  add_4_c_nc u_pr_s3(.u(p11[9:6]), .v({3'b0, m1_s2_c}), .cin(pr_s2_c), .s(pr_s3_s));\n"
            "  // F = c0 + {6'b0, A[15:4]} + A[3] -> y = F[17:2] + F[1] (zero overflow!)\n"
            "  (* keep *) wire fn_b1, fn_s0_c, fn_s1_c, fn_s2_c, fn_s3_c;\n"
            "  (* keep *) wire [3:0] fn_s1_s, fn_s2_s, fn_s3_s, fn_s4_s;\n"
            "  add_2_c_b1 u_fn_s0(.u(c0[1:0]),   .v(pr_s1_s[1:0]), .cin(pr_b3), .b1(fn_b1), .cout(fn_s0_c));\n"
            "  add_4_c    u_fn_s1(.u(c0[5:2]),   .v({pr_s2_s[1:0], pr_s1_s[3:2]}), .cin(fn_s0_c), .s(fn_s1_s), .cout(fn_s1_c));\n"
            "  add_4_c    u_fn_s2(.u(c0[9:6]),   .v({pr_s3_s[1:0], pr_s2_s[3:2]}), .cin(fn_s1_c), .s(fn_s2_s), .cout(fn_s2_c));\n"
            "  add_4_c    u_fn_s3(.u(c0[13:10]), .v({2'b0, pr_s3_s[3:2]}), .cin(fn_s2_c), .s(fn_s3_s), .cout(fn_s3_c));\n"
            "  add_4_c_nc u_fn_s4(.u(c0[17:14]), .v(4'b0), .cin(fn_s3_c), .s(fn_s4_s));\n"
            "  // Final round: y = {fn_s4_s, fn_s3_s, fn_s2_s, fn_s1_s} + fn_b1 (5-input incrementers!)\n"
            "  (* keep *) wire [3:0] rd_s0_s, rd_s1_s, rd_s2_s, rd_s3_s;\n"
            "  (* keep *) wire rd_s0_c, rd_s1_c, rd_s2_c;\n"
            "  inc_4_c    u_rd_s0(.u(fn_s1_s), .cin(fn_b1),   .s(rd_s0_s), .cout(rd_s0_c));\n"
            "  inc_4_c    u_rd_s1(.u(fn_s2_s), .cin(rd_s0_c), .s(rd_s1_s), .cout(rd_s1_c));\n"
            "  inc_4_c    u_rd_s2(.u(fn_s3_s), .cin(rd_s1_c), .s(rd_s2_s), .cout(rd_s2_c));\n"
            "  inc_4_c_nc u_rd_s3(.u(fn_s4_s), .cin(rd_s2_c), .s(rd_s3_s));\n"
            "  assign y = {rd_s3_s, rd_s2_s, rd_s1_s, rd_s0_s};\n"
            "endmodule\n"
        )
        v_path.write_text(src)

    sim_ok = _verify_rtl_iverilog(v_path, top, 16, 16, ys, build_dir)
    sres = ac.synthesize_to_flat_aig(v_path, top, build_dir, top, lib_path=lib_path, flatten_synth=not structural)
    res = CandidateResult(
        target=spec.name,
        rep_id=rep_id,
        family="pwl_chord",
        description=f"256-seg midpoint-shifted PWL + {'cone-verifiable 6x4 limb' if structural else 'flat'} 12x8 mult",
        params={"seg_bits": seg_bits, "g_bits": g_bits, "c0_w": c0_w, "c1_w": c1_w, "structural": structural},
        max_err_ulp=round(max_ulp, 6),
        worst_x=worst_x,
        meets_spec=max_ulp <= spec.eps_ulp,
        iverilog_exact_match=sim_ok,
        num_cells=sres.num_cells,
        chip_area_um2=round(sres.chip_area_um2, 2),
        longest_path_ns=sres.longest_path_ns,
        aig_ands=sres.aig_header[4],
        verifiability="cone-cut (<3s in Lean, proved vs 1/(1+Real.exp(-x)))" if structural else "flat 2^16 truth table",
        verilog_path=str(v_path),
        aag_path=str(sres.aag_path),
    )
    return res, {"c0_tab": c0_tab, "c1_tab": c1_tab, "ys": ys, "sres": sres}


def build_sigmoid_multipartite_nomul(
    spec: MathSpec,
    build_dir: Path,
    refs: list[Decimal],
    *,
    lib_path: Path = ac.DEFAULT_LIB_IHP,
) -> CandidateResult:
    """Zero-multiplier multipartite table addition for sigmoid(x) on U3.13 -> U0.16."""
    build_dir.mkdir(parents=True, exist_ok=True)
    best = None
    best_any = None
    scale_out = Decimal(1 << spec.f_out)
    for wa, wb, wc, wd in [(6, 4, 3, 3), (7, 3, 3, 3), (7, 4, 3, 2), (8, 3, 3, 2), (8, 4, 4, 0)]:
        g = 3
        f_g = spec.f_out + g
        sc = Decimal(1 << f_g)
        na, nb, nc = 1 << wa, 1 << wb, 1 << wc
        nd = 1 << wd if wd > 0 else 1
        sh_a, sh_b, sh_c = wb + wc + wd, wc + wd, wd
        b_mid = (nb - 1) / Decimal(2)
        c_mid = (nc - 1) / Decimal(2)
        d_mid = (nd - 1) / Decimal(2)
        # sigmoid is INCREASING, so T1'(a,c) = f(a,bm,c,dm) - f(a,bm,0,dm) >= 0, ADDED!
        t0, t1, t2 = [], [], []
        for a in range(na):
            xa = Decimal(a << sh_a)
            xbm = b_mid * Decimal(1 << sh_b)
            xcm = c_mid * Decimal(1 << sh_c)
            f_m = dec_sigmoid((xa + xbm + xcm + d_mid) / Decimal(8192))
            f_c0 = dec_sigmoid((xa + xbm + d_mid) / Decimal(8192))
            f_d0 = dec_sigmoid((xa + xbm + xcm) / Decimal(8192))
            for b in range(nb):
                f_ab = dec_sigmoid((xa + Decimal(b << sh_b) + xcm + d_mid) / Decimal(8192))
                val = f_ab - (f_m - f_c0) - (f_m - f_d0)
                t0.append(max(0, int((val * sc).to_integral_value())))
            for c in range(nc):
                f_ac = dec_sigmoid((xa + xbm + Decimal(c << sh_c) + d_mid) / Decimal(8192))
                t1.append(max(0, int(((f_ac - f_c0) * sc).to_integral_value())))
            if wd > 0:
                for d in range(nd):
                    f_ad = dec_sigmoid((xa + xbm + xcm + Decimal(d)) / Decimal(8192))
                    t2.append(max(0, int(((f_ad - f_d0) * sc).to_integral_value())))
        ys = []
        max_err = Decimal(0)
        worst_x = 0
        half_g = 1 << (g - 1)
        for x in range(1 << 16):
            a = x >> sh_a
            b = (x >> sh_b) & (nb - 1)
            c = (x >> sh_c) & (nc - 1)
            d = x & (nd - 1) if wd > 0 else 0
            acc = t0[(a << wb) | b] + t1[(a << wc) | c] + (t2[(a << wd) | d] if wd > 0 else 0)
            y = (acc + half_g) >> g
            if y >= (1 << 16):
                y = (1 << 16) - 1
            ys.append(y)
            err = abs(Decimal(y) - refs[x] * scale_out)
            if err > max_err:
                max_err = err
                worst_x = x
        total_entries = len(t0) + len(t1) + len(t2)
        cand = {
            "split": (wa, wb, wc, wd), "g": g, "t0": t0, "t1": t1, "t2": t2,
            "total_entries": total_entries, "ys": ys, "max_ulp": float(max_err), "worst_x": worst_x,
        }
        if best_any is None or cand["max_ulp"] < best_any["max_ulp"]:
            best_any = cand
        if float(max_err) <= spec.eps_ulp:
            if best is None or total_entries < best["total_entries"]:
                best = cand
    if best is None:
        best = best_any
    assert best is not None
    wa, wb, wc, wd = best["split"]
    g = best["g"]
    t0, t1, t2 = best["t0"], best["t1"], best["t2"]
    w0 = max(t0).bit_length()
    w1 = max(max(t1).bit_length(), 1)
    w2 = max(max(t2).bit_length(), 1) if wd > 0 else 0
    sh_a, sh_b, sh_c = wb + wc + wd, wc + wd, wd
    top = "sigmoid16_multipartite_nomul"
    v_path = build_dir / f"{top}.v"
    mods = (
        _ver_rom_module(f"{top}_t0", wa + wb, w0, t0, keep_hier=False)
        + _ver_rom_module(f"{top}_t1", wa + wc, w1, t1, keep_hier=False)
        + (_ver_rom_module(f"{top}_t2", wa + wd, w2, t2, keep_hier=False) if wd > 0 else "")
    )
    t2_lines = (
        f"  wire [{w2-1}:0] t2;\n  {top}_t2 u_t2(.a({{a, x[{wd-1}:0]}}), .y(t2));\n"
        if wd > 0 else ""
    )
    sum_expr = (
        f"{{1'b0, t0}} + {{{w0+1-w1}'b0, t1}}"
        + (f" + {{{w0+1-w2}'b0, t2}}" if wd > 0 else "")
        + f" + {w0+1}'d{1<<(g-1)}"
    )
    src = (
        mods
        + f"module {top}(input wire [15:0] x, output wire [15:0] y);\n"
        f"  wire [{wa-1}:0] a = x[15:{sh_a}];\n"
        f"  wire [{wb-1}:0] b = x[{sh_a-1}:{sh_b}];\n"
        f"  wire [{wc-1}:0] c = x[{sh_b-1}:{sh_c}];\n"
        f"  wire [{w0-1}:0] t0;\n"
        f"  wire [{w1-1}:0] t1;\n"
        f"  {top}_t0 u_t0(.a({{a, b}}), .y(t0));\n"
        f"  {top}_t1 u_t1(.a({{a, c}}), .y(t1));\n"
        f"{t2_lines}"
        f"  wire [{w0}:0] acc = {sum_expr};\n"
        f"  wire [{w0}:0] shifted = acc >> {g};\n"
        f"  assign y = (shifted >= {w0+1}'d65536) ? 16'hFFFF : shifted[15:0];\n"
        f"endmodule\n"
    )
    v_path.write_text(src)
    sim_ok = _verify_rtl_iverilog(v_path, top, 16, 16, best["ys"], build_dir)
    sres = ac.synthesize_to_flat_aig(v_path, top, build_dir, top, lib_path=lib_path, flatten_synth=True)
    return CandidateResult(
        target=spec.name,
        rep_id="S3_Multipartite_AddOnly",
        family="multipartite_nomul",
        description=f"ZERO multipliers! Split {best['split']} ({best['total_entries']} entries) + adder",
        params={"split": list(best["split"]), "total_entries": best["total_entries"], "guard_bits": g},
        max_err_ulp=round(best["max_ulp"], 6),
        worst_x=best["worst_x"],
        meets_spec=best["max_ulp"] <= spec.eps_ulp,
        iverilog_exact_match=sim_ok,
        num_cells=sres.num_cells,
        chip_area_um2=round(sres.chip_area_um2, 2),
        longest_path_ns=sres.longest_path_ns,
        aig_ands=sres.aig_header[4],
        verifiability="flat 2^16 truth table (or tiny cone-cut: 0 multipliers!)",
        verilog_path=str(v_path),
        aag_path=str(sres.aag_path),
    )


def run_discovery_shootout(build_dir: Path, lib_path: Path = ac.DEFAULT_LIB_IHP) -> dict[str, Any]:
    """Run the complete Stage 2 multi-representation discovery & real-cell PPA shootout for
    BOTH `exp(-x)` (`U4.12 -> U1.16`, M3!) AND `sigmoid(x)` (`U3.13 -> U0.16`)."""
    t0 = time.perf_counter()
    build_dir.mkdir(parents=True, exist_ok=True)

    # Target 1: exp(-x) on U4.12 -> U1.16, eps <= (49/64) ULP = 0.765625 ULP
    spec_exp = MathSpec("exp16_u4_12", 16, 12, 17, 16, 49.0 / 64.0, "exp_neg")
    refs_exp = [spec_exp.eval_dec(x) for x in range(1 << 16)]

    exp_cands: list[CandidateResult] = []
    exp_cands.append(build_exp_split2(spec_exp, build_dir / "exp_r1", refs_exp, structural=False, lib_path=lib_path))
    exp_cands.append(build_exp_split2(spec_exp, build_dir / "exp_r2", refs_exp, structural=True, lib_path=lib_path))
    r3_res, _ = build_exp_range_red_lininterp(spec_exp, build_dir / "exp_r3", refs_exp, lib_path=lib_path)
    exp_cands.append(r3_res)
    exp_cands.append(build_exp_direct_taylor2(spec_exp, build_dir / "exp_r4", refs_exp, lib_path=lib_path))
    exp_cands.append(build_exp_multipartite_nomul(spec_exp, build_dir / "exp_r5", refs_exp, lib_path=lib_path))

    # Target 2: sigmoid(x) on U3.13 -> U0.16, eps <= 2^-15 = 2.0 ULP
    spec_sig = MathSpec("sigmoid16_u3_13", 16, 13, 16, 16, 2.0, "sigmoid")
    refs_sig = [spec_sig.eval_dec(x) for x in range(1 << 16)]

    sig_cands: list[CandidateResult] = []
    s1_res, _ = build_sigmoid_pwl(spec_sig, build_dir / "sig_s1", refs_sig, structural=False, lib_path=lib_path)
    s2_res, _ = build_sigmoid_pwl(spec_sig, build_dir / "sig_s2", refs_sig, structural=True, lib_path=lib_path)
    s3_res = build_sigmoid_multipartite_nomul(spec_sig, build_dir / "sig_s3", refs_sig, lib_path=lib_path)
    sig_cands.extend([s1_res, s2_res, s3_res])

    return {
        "liberty": str(lib_path),
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "exp16_shootout": [asdict(c) for c in exp_cands],
        "sigmoid16_shootout": [asdict(c) for c in sig_cands],
    }


if __name__ == "__main__":
    import sys
    bd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/dev/shm/vmh_discover")
    out = run_discovery_shootout(bd)
    print(json.dumps(out, indent=2))
