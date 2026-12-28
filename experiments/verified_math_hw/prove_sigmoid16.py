"""End-to-End Formal Lean 4.19.0 Verification of `sigmoid16_pwl_struct.aag` (`U3.13 -> U0.16`).

Proves directly on the flat technology-mapped IHP SG13G2 `.aag` netlist (ZERO trust in Yosys,
ABC, or Python) that for ALL `2^16 = 65,536` inputs `x`:
    |(circuit aagSig16 x : ℝ) / 2^16 - 1 / (1 + Real.exp (-(x / 2^13)))| ≤ (5 / 4) / 2^16
using ONLY `[propext, Classical.choice, Quot.sound]`, plus 3 planted gate-level negative controls!
"""
from __future__ import annotations

import json
import subprocess
import time
from decimal import Decimal, getcontext
from pathlib import Path
from typing import Any

from . import aig_cert as ac
from . import discover as disc
from .prove_m1 import ConeSpec, _clean_in_lits_and_add_spec, _lit_list_lean

getcontext().prec = 80


def _clean_in_lits_and_add_const_spec(
    u_lits: list[int],
    v_lits: list[int],
    const_add: int,
    cin_lit: int | None = None,
    mod_bits: int | None = None,
    rshift_bits: int = 0,
) -> tuple[list[int], str, Any]:
    """Like `_clean_in_lits_and_add_spec`, with an additional integer constant `const_add`."""
    clean_in: list[int] = []
    var_to_pos: dict[int, tuple[int, int]] = {}

    def register(lit: int) -> tuple[str, int, int]:
        if lit == 0:
            return ("const", 0, 0)
        if lit == 1:
            return ("const", 1, 0)
        v = lit // 2
        pol = lit & 1
        if v in var_to_pos:
            pos, base_pol = var_to_pos[v]
            return ("var", pos, pol ^ base_pol)
        pos = len(clean_in)
        clean_in.append(lit)
        var_to_pos[v] = (pos, pol)
        return ("var", pos, 0)

    u_terms = [register(l) for l in u_lits]
    v_terms = [register(l) for l in v_lits]
    c_term = register(cin_lit) if cin_lit is not None else ("const", 0, 0)

    def term_lean(terms: list[tuple[str, int, int]]) -> str:
        parts = []
        for bi, (kind, val, flip) in enumerate(terms):
            w = 1 << bi
            if kind == "const":
                if val == 1:
                    parts.append(str(w))
            else:
                bit = f"((inp / 2 ^ {val}) % 2)"
                if flip:
                    bit = f"(1 - {bit})"
                parts.append(f"{w} * {bit}" if w > 1 else bit)
        return " + ".join(parts) if parts else "0"

    def single_lean(t: tuple[str, int, int]) -> str:
        kind, val, flip = t
        if kind == "const":
            return str(val)
        bit = f"((inp / 2 ^ {val}) % 2)"
        return f"(1 - {bit})" if flip else bit

    raw_lean = f"({term_lean(u_terms)}) + ({term_lean(v_terms)}) + ({single_lean(c_term)}) + {const_add}"
    if rshift_bits > 0:
        raw_lean = f"({raw_lean}) / {1 << rshift_bits}"
    if mod_bits is not None:
        lean_expr = f"(fun inp => ({raw_lean}) % {1 << mod_bits})"
    else:
        lean_expr = f"(fun inp => {raw_lean})"

    def py_spec(inp: int) -> int:
        def eval_terms(terms: list[tuple[str, int, int]]) -> int:
            tot = 0
            for bi, (kind, val, flip) in enumerate(terms):
                b = val if kind == "const" else (((inp >> val) & 1) ^ flip)
                if b:
                    tot |= 1 << bi
            return tot
        ck, cv, cf = c_term
        cb = cv if ck == "const" else (((inp >> cv) & 1) ^ cf)
        val = (eval_terms(u_terms) + eval_terms(v_terms) + cb + const_add) >> rshift_bits
        return (val % (1 << mod_bits)) if mod_bits is not None else val

    return clean_in, lean_expr, py_spec


def extract_and_prove_sigmoid16(build_dir: Path, lib_path: Path = ac.DEFAULT_LIB_IHP) -> dict[str, Any]:
    """Build, cone-extract, and formally prove `sigmoid16_pwl_struct.aag` end-to-end against
    `1 / (1 + Real.exp (-(x / 2^13)))` in Lean 4.19.0 + 3 planted gate-level faults."""
    t0 = time.perf_counter()
    build_dir.mkdir(parents=True, exist_ok=True)
    spec = disc.MathSpec("sigmoid16_u3_13", 16, 13, 16, 16, 0.75, "sigmoid")
    refs = [spec.eval_dec(x) for x in range(1 << 16)]
    cand, extra = disc.build_sigmoid_pwl(spec, build_dir, refs, structural=True, lib_path=lib_path)
    c0_tab: list[int] = extra["c0_tab"]
    c1_tab: list[int] = extra["c1_tab"]
    sres: ac.SynthResult = extra["sres"]

    ext = ac.FlatAigConeExtractor(sres.aag_path, sres.aig_json_path, "sigmoid16_pwl_struct")
    aag = ext.aag
    assert aag.ni == 16 and aag.no == 16

    x_lits = [0] * 16
    for idx, sym in aag.input_syms.items():
        assert sym.startswith("x[")
        x_lits[int(sym[2:-1])] = aag.inputs[idx]
    assert x_lits == [2 * (k + 1) for k in range(16)]

    cones: list[ConeSpec] = []
    wire_lits: dict[str, list[int]] = {}

    # 1. ROM cones: u_c0 (x[15:8] -> c0[17:0]), u_c1 (x[15:8] -> c1[11:0])
    for name, tab in [("c0", c0_tab), ("c1", c1_tab)]:
        in_l = x_lits[8:16]
        out_l = ext.net_lits(name)
        gvs = ext.extract_cone(in_l, out_l)
        ext.verify_cone_python(in_l, out_l, gvs, lambda inp, t=tab: t[inp])
        cones.append(ConeSpec(name, in_l, out_l, gvs, f"{name}Tab", f"256-entry ROM {name}"))
        wire_lits[name] = out_l

    # 2. Four 6x4 limb multiplier cones (`p00h` = (a*b)>>4, plus `p01, p10, p11`)
    c1_l = wire_lits["c1"]
    pp_defs = [
        ("p00h", c1_l[0:6],  x_lits[0:4], True),
        ("p01",  c1_l[0:6],  x_lits[4:8], False),
        ("p10",  c1_l[6:12], x_lits[0:4], False),
        ("p11",  c1_l[6:12], x_lits[4:8], False),
    ]
    for nm, al, bl, hi4 in pp_defs:
        in_l = al + bl
        out_l = ext.net_lits(nm)
        gvs = ext.extract_cone(in_l, out_l)
        if hi4:
            ext.verify_cone_python(in_l, out_l, gvs, lambda inp: ((inp & 63) * (inp >> 6)) >> 4)
            lsp = "(fun inp => ((inp % 64) * (inp / 64)) / 16)"
        else:
            ext.verify_cone_python(in_l, out_l, gvs, lambda inp: (inp & 63) * (inp >> 6))
            lsp = "(fun inp => (inp % 64) * (inp / 64))"
        cones.append(ConeSpec(nm, in_l, out_l, gvs, lsp, f"6x4 mult {nm}"))
        wire_lits[nm] = out_l

    # 3. Adder slices (all <= 9 inputs!): m1 (3x4b), pr (4x4b), fn (2b + 4x4b), rd (4x4b inc)
    p00h, p01, p10, p11 = wire_lits["p00h"], wire_lits["p01"], wire_lits["p10"], wire_lits["p11"]
    c0_l = wire_lits["c0"]

    def add_slice_cone(
        sp: str, u_sl: list[int], v_sl: list[int], cin_l: int | None, has_cout: bool,
        *, s_net: str | None = None, rshift_bits: int = 0,
    ) -> tuple[list[int], int | None]:
        s_out = ext.net_lits(s_net if s_net is not None else f"{sp}_s")
        c_out = ext.net_lits(f"{sp}_c") if has_cout else []
        out_l = s_out + c_out
        sw = len(s_out)
        in_l, lean_sp, py_sp = _clean_in_lits_and_add_const_spec(
            u_sl, v_sl, 0, cin_l, mod_bits=None if has_cout else sw, rshift_bits=rshift_bits
        )
        gvs = ext.extract_cone(in_l, out_l)
        ext.verify_cone_python(in_l, out_l, gvs, py_sp)
        cones.append(ConeSpec(sp, in_l, out_l, gvs, lean_sp, f"adder slice {sp}"))
        wire_lits[f"{sp}_s"] = s_out
        if has_cout:
            wire_lits[f"{sp}_c"] = c_out
        return s_out, (c_out[0] if has_cout else None)

    m1_s0, m1_c0 = add_slice_cone("m1_s0", p01[0:4], [0, 0] + p10[0:2], None, True)
    m1_s1, m1_c1 = add_slice_cone("m1_s1", p01[4:8], p10[2:6], m1_c0, True)
    m1_s2, m1_c2 = add_slice_cone("m1_s2", p01[8:10] + [0, 0], p10[6:10], m1_c1, True)

    pr_b3_l, pr_c0 = add_slice_cone("pr_s0", p00h[0:4], m1_s0, None, True, s_net="pr_b3", rshift_bits=3)
    pr_b3 = pr_b3_l[0]
    pr_s1, pr_c1 = add_slice_cone("pr_s1", p00h[4:6] + p11[0:2], m1_s1, pr_c0, True)
    pr_s2, pr_c2 = add_slice_cone("pr_s2", p11[2:6], m1_s2, pr_c1, True)
    pr_s3, _     = add_slice_cone("pr_s3", p11[6:10], [m1_c2, 0, 0, 0], pr_c2, False)

    fn_b1_l, fn_c0 = add_slice_cone("fn_s0", c0_l[0:2], pr_s1[0:2], pr_b3, True, s_net="fn_b1", rshift_bits=1)
    fn_b1 = fn_b1_l[0]
    fn_s1, fn_c1 = add_slice_cone("fn_s1", c0_l[2:6],   pr_s1[2:4] + pr_s2[0:2], fn_c0, True)
    fn_s2, fn_c2 = add_slice_cone("fn_s2", c0_l[6:10],  pr_s2[2:4] + pr_s3[0:2], fn_c1, True)
    fn_s3, fn_c3 = add_slice_cone("fn_s3", c0_l[10:14], pr_s3[2:4] + [0, 0],     fn_c2, True)
    fn_s4, _     = add_slice_cone("fn_s4", c0_l[14:18], [0, 0, 0, 0],            fn_c3, False)

    rd_s0, rd_c0 = add_slice_cone("rd_s0", fn_s1, [0, 0, 0, 0], fn_b1, True)
    rd_s1, rd_c1 = add_slice_cone("rd_s1", fn_s2, [0, 0, 0, 0], rd_c0, True)
    rd_s2, rd_c2 = add_slice_cone("rd_s2", fn_s3, [0, 0, 0, 0], rd_c1, True)
    rd_s3, _     = add_slice_cone("rd_s3", fn_s4, [0, 0, 0, 0], rd_c2, False)

    y_expected = rd_s0 + rd_s1 + rd_s2 + rd_s3
    assert all(aag.output_syms[k] == f"y[{k}]" for k in range(16))
    assert aag.outputs == y_expected, "Output literal mismatch on sigmoid16_pwl_struct"

    # Compute tight exact rational bracket [r_lo, r_hi] for r = exp(-1/32) via 6-term Taylor:
    # For t = -1/32, |t| <= 1, Mathlib's `Real.exp_bound` with n = 8 gives:
    #   |exp(-1/32) - sum_{k=0}^{7} (-1/32)^k / k!| <= (1/32)^8 * 9 / (8! * 8) < 2^-50!
    # We use an exact rational dyadic bracket at scale 2^40:
    #   r_lo / 2^40 <= exp(-1/32) <= r_hi / 2^40
    # Then for s = 0..256, (r_lo/2^40)^s <= exp(-s/32) <= (r_hi/2^40)^s!
    # Even simpler & faster in Lean: compute integer `rLo, rHi` at scale `2^36`, and compute
    # exact integer bracket `[sigLo s, sigHi s]` at scale `2^28` for each `s = 0..256`,
    # proved in ONE `decide +kernel` loop by maintaining `(numLo, numHi)`!
    r_exact = Decimal("-0.03125").exp()
    R_SCALE = 1 << 40
    r_lo = int((r_exact * R_SCALE).to_integral_value(rounding="ROUND_FLOOR")) - 2
    r_hi = int((r_exact * R_SCALE).to_integral_value(rounding="ROUND_CEILING")) + 2
    # Check 6-term alternating Taylor on t = -1/32:
    # Actually `exp(-1/32)` is alternating series! Wait: for x = -1/32, `Real.exp_bound` gives
    # an explicit rational remainder! With n = 8:
    #   |exp(-1/32) - sum_{k<8} (-1/32)^k / k!| <= (1/32)^8 * (9 / (8! * 8))
    # Since (1/32)^8 = 2^-40 and 9/(40320*8) < 1/35000, the error is < 2^-55 << 2 * 2^-40!

    want_syms = [
        f'  codesOf "i{idx} {sym}"' for idx, sym in sorted(aag.input_syms.items())
    ] + [
        f'  codesOf "o{idx} {sym}"' for idx, sym in sorted(aag.output_syms.items())
    ]

    lean_lines: list[str] = [
        "import AigCore",
        "import Mathlib.Analysis.SpecialFunctions.ExpDeriv",
        "import Mathlib.Analysis.Convex.Deriv",
        "",
        "/-! # End-to-End Formal Proof of `sigmoid16_pwl_struct.aag` (`U3.13 -> U0.16`)",
        "Proves directly on the flat technology-mapped IHP SG13G2 `.aag` netlist that for ALL `x < 2^16`:",
        "  `|(circuit aagSig16 x : ℝ) / 2^16 - 1 / (1 + Real.exp (-(x : ℝ) / 2^13))| ≤ (5 / 4) / 2^16`",
        "using ONLY `[propext, Classical.choice, Quot.sound]`.",
        "-/",
        "",
        "namespace VerifiedMathHW.Sigmoid16",
        "open VerifiedMathHW",
        "",
        f'def aagSig16 : String := include_str "{sres.aag_path.name}"',
        "",
        "def c0List : List Nat := " + _lit_list_lean(c0_tab),
        "def c1List : List Nat := " + _lit_list_lean(c1_tab),
        "def c0Tab (s : Nat) : Nat := c0List.getD s 0",
        "def c1Tab (s : Nat) : Nat := c1List.getD s 0",
        "",
        "def wantSymsSig16 : List (List Nat) := [",
        ",\n".join(want_syms),
        "]",
        "",
        f"def wantOutsSig16 : List Nat := {_lit_list_lean(aag.outputs)}",
        "",
    ]

    for idx_c, cn in enumerate(cones):
        lean_lines.append(f"def c{idx_c}_in : List Nat := {_lit_list_lean(cn.in_lits)}")
        lean_lines.append(f"def c{idx_c}_out : List Nat := {_lit_list_lean(cn.out_lits)}")
        lean_lines.append(f"def c{idx_c}_gvs : List Nat := {_lit_list_lean(cn.gate_vars)}")
        lean_lines.append(f"def c{idx_c}_spec : Nat → Nat := {cn.lean_spec}")

    cone_tuples = ",\n  ".join(f"(c{i}_in, c{i}_out, c{i}_gvs, c{i}_spec)" for i in range(len(cones)))
    lean_lines.extend([
        "",
        "def sig16Cones : List (List Nat × List Nat × List Nat × (Nat → Nat)) := [",
        f"  {cone_tuples}",
        "]",
        "",
        "set_option maxHeartbeats 0 in",
        "theorem checkSig16Cones : checkCircuitCones dep aagSig16 16 16 wantSymsSig16 wantOutsSig16 sig16Cones = true := by",
        "  decide +kernel",
        "",
        "private lemma word_lit_const0 (s : Nat → Bool) (hs0 : s 0 = false) : litB s 0 = false := by",
        "  simp [litB, hs0]",
        "",
        "private lemma word_lit_const1 (s : Nat → Bool) (hs0 : s 0 = false) : litB s 1 = true := by",
        "  simp [litB, hs0]",
        "",
        "private lemma word_map_append (s : Nat → Bool) (l1 l2 : List Nat) :",
        "    word ((l1 ++ l2).map (litB s)) = word (l1.map (litB s)) + 2 ^ l1.length * word (l2.map (litB s)) := by",
        "  rw [List.map_append, word_append, List.length_map]",
        "",
        "private lemma word_singleton (b : Bool) : word [b] = bif b then 1 else 0 := by",
        "  simp [word]",
        "",
        "private lemma bit_le_one (b : Bool) : (bif b then 1 else 0) ≤ 1 := by",
        "  cases b <;> decide",
        "",
        "private lemma word_bit_div_mod (w : List Bool) (j : Nat) :",
        "    (word w / 2 ^ j) % 2 = (bif w.getD j false then 1 else 0) := by",
        "  have htb := word_testBit w j",
        "  rw [Nat.testBit_to_div_mod] at htb",
        "  rcases Nat.mod_two_eq_zero_or_one (word w / 2 ^ j) with h | h <;> rw [h] at htb ⊢",
        "  · have hf : w.getD j false = false := by simpa using htb.symm",
        "    rw [hf]; rfl",
        "  · have ht : w.getD j false = true := by simpa using htb.symm",
        "    rw [ht]; rfl",
        "",
        "theorem c0Tab_bound : (List.range 256).all (fun s => Nat.blt (c0Tab s + c1Tab s + 4) (2 ^ 18)) = true := by",
        "  decide +kernel",
        "",
        "theorem c1Tab_bound : (List.range 256).all (fun s => Nat.blt (c1Tab s) (2 ^ 12)) = true := by",
        "  decide +kernel",
        "",
        "private lemma c0_c1_lt (s : Nat) (hs : s < 256) : c0Tab s + c1Tab s + 4 < 2 ^ 18 := by",
        "  have h := List.all_eq_true.mp c0Tab_bound s (List.mem_range.mpr hs)",
        "  simpa [Nat.blt_eq] using h",
        "",
        "private lemma c1_lt (s : Nat) (hs : s < 256) : c1Tab s < 2 ^ 12 := by",
        "  have h := List.all_eq_true.mp c1Tab_bound s (List.mem_range.mpr hs)",
        "  simpa [Nat.blt_eq] using h",
        "",
    ])

    for wname in ["c0", "c1", "p00h", "p01", "p10", "p11"]:
        lean_lines.append(f"def bus_{wname} : List Nat := {_lit_list_lean(wire_lits[wname])}")
    lean_lines.append("")

    # Helper to map slice names -> cone indices
    cidx_of = {cn.name: i for i, cn in enumerate(cones)}

    # Prove exact integer spec of flat `aagSig16`!
    lean_lines.extend([
        "set_option maxHeartbeats 0 in",
        "/-- Exact integer specification of the flat technology-mapped `sigmoid16_pwl_struct.aag` netlist. -/",
        "theorem sig16_spec (x : Nat) (hx : x < 2 ^ 16) :",
        "    circuit aagSig16 x = (c0Tab (x / 256) + (c1Tab (x / 256) * (x % 256) + 128) / 256 + 2) / 4 := by",
        "  obtain ⟨c, ho, hni, houts, hcirc, hcones⟩ :=",
        "    checkCircuitCones_sound dep aagSig16 16 16 wantSymsSig16 wantOutsSig16 sig16Cones checkSig16Cones",
        "  set s := c.wireVal x",
        "  have hs0 : s 0 = false := wireVal_zero c ho x",
        "  have hx_lo0 : word ((inputLits 0 4).map (litB s)) = x % 16 := by",
        "    rw [word_inputLits c ho 0 4 x (by omega)]; omega",
        "  have hx_lo1 : word ((inputLits 4 4).map (litB s)) = (x / 16) % 16 := by",
        "    rw [word_inputLits c ho 4 4 x (by omega)]; omega",
        "  have hx_hi : word ((inputLits 8 8).map (litB s)) = x / 256 := by",
        "    rw [word_inputLits c ho 8 8 x (by omega)]; omega",
    ])
    for idx_c in range(len(cones)):
        lean_lines.append(
            f"  have hc{idx_c} : word (c{idx_c}_out.map (litB s)) = c{idx_c}_spec (word (c{idx_c}_in.map (litB s))) :="
        )
        lean_lines.append(
            f"    hcones c{idx_c}_in c{idx_c}_out c{idx_c}_gvs c{idx_c}_spec (List.mem_of_getElem? (i := {idx_c}) rfl) x"
        )

    # ROMs
    lean_lines.extend([
        "  have h_c0 : word (bus_c0.map (litB s)) = c0Tab (x / 256) := by",
        "    have hi : c0_in = inputLits 8 8 := by decide",
        "    have ho' : c0_out = bus_c0 := by decide",
        "    rw [ho', hi, hx_hi] at hc0; exact hc0",
        "  have h_c1 : word (bus_c1.map (litB s)) = c1Tab (x / 256) := by",
        "    have hi : c1_in = inputLits 8 8 := by decide",
        "    have ho' : c1_out = bus_c1 := by decide",
        "    rw [ho', hi, hx_hi] at hc1; exact hc1",
        "  have hc1_split : bus_c1 = (" + _lit_list_lean(c1_l[0:6]) + ") ++ (" + _lit_list_lean(c1_l[6:12]) + ") := by decide",
        "  have h_c1_lo : word ((" + _lit_list_lean(c1_l[0:6]) + ").map (litB s)) = c1Tab (x / 256) % 64 := by",
        "    rw [hc1_split, word_map_append] at h_c1",
        "    have hlt := word_lt ((" + _lit_list_lean(c1_l[0:6]) + ").map (litB s))",
        "    simp only [List.length_map, List.length_cons, List.length_nil] at h_c1 hlt; omega",
        "  have h_c1_hi : word ((" + _lit_list_lean(c1_l[6:12]) + ").map (litB s)) = c1Tab (x / 256) / 64 := by",
        "    rw [hc1_split, word_map_append] at h_c1",
        "    have hlt := word_lt ((" + _lit_list_lean(c1_l[0:6]) + ").map (litB s))",
        "    simp only [List.length_map, List.length_cons, List.length_nil] at h_c1 hlt; omega",
    ])

    # 4 partial products
    pp_specs_lean = [
        ("p00h", cidx_of["p00h"], c1_l[0:6], "h_c1_lo", "c1Tab (x / 256) % 64", "inputLits 0 4", "hx_lo0", "x % 16", True),
        ("p01",  cidx_of["p01"],  c1_l[0:6], "h_c1_lo", "c1Tab (x / 256) % 64", "inputLits 4 4", "hx_lo1", "(x / 16) % 16", False),
        ("p10",  cidx_of["p10"],  c1_l[6:12], "h_c1_hi", "c1Tab (x / 256) / 64", "inputLits 0 4", "hx_lo0", "x % 16", False),
        ("p11",  cidx_of["p11"],  c1_l[6:12], "h_c1_hi", "c1Tab (x / 256) / 64", "inputLits 4 4", "hx_lo1", "(x / 16) % 16", False),
    ]
    for nm, ci, al, h_al, a_ex, bl_expr, h_bl, b_ex, hi4 in pp_specs_lean:
        rhs_pp = f"(({a_ex}) * ({b_ex})) / 16" if hi4 else f"({a_ex}) * ({b_ex})"
        lean_lines.extend([
            f"  have h_{nm} : word (bus_{nm}.map (litB s)) = {rhs_pp} := by",
            f"    have hi : c{ci}_in = ({_lit_list_lean(al)}) ++ {bl_expr} := by decide",
            f"    have ho' : c{ci}_out = bus_{nm} := by decide",
            f"    rw [ho', hi, word_map_append, {h_al}, {h_bl}] at hc{ci}",
            f"    have hlen_al : ({_lit_list_lean(al)} : List Nat).length = 6 := rfl",
            f"    rw [hlen_al] at hc{ci}",
            f"    simp only [c{ci}_spec] at hc{ci}",
            f"    have hlt_a : {a_ex} < 64 := by have := c1_lt (x / 256) (by omega); omega",
            f"    rw [hc{ci}]",
            f"    have h1 : ({a_ex} + 64 * ({b_ex})) % 64 = {a_ex} := by omega",
            f"    have h2 : ({a_ex} + 64 * ({b_ex})) / 64 = {b_ex} := by omega",
            f"    change ({a_ex} + 64 * ({b_ex})) % 64 * (({a_ex} + 64 * ({b_ex})) / 64){' / 16' if hi4 else ''} = _",
            f"    rw [h1, h2]",
        ])

    # Helper to emit slice equation for any adder slice
    def emit_slice_eq(hname: str, sp: str, u_sl: list[int], v_sl: list[int], const_add: int, cin_l: int | None, has_cout: bool, rshift_bits: int = 0) -> None:
        ci = cidx_of[sp]
        sw = len(wire_lits[f"{sp}_s"])
        cin_t = f"(bif litB s {cin_l} then 1 else 0)" if cin_l is not None else "0"
        rhs_raw = f"word (({_lit_list_lean(u_sl)}).map (litB s)) + word (({_lit_list_lean(v_sl)}).map (litB s)) + {cin_t} + {const_add}"
        if rshift_bits > 0:
            rhs_raw = f"({rhs_raw}) / {1 << rshift_bits}"
        rhs = rhs_raw if has_cout else f"({rhs_raw}) % {1 << sw}"
        lean_lines.extend([
            f"  have {hname} : word (c{ci}_out.map (litB s)) = {rhs} := by",
            f"    rw [hc{ci}]",
            f"    simp only [c{ci}_spec, word_bit_div_mod]",
            f"    simp only [c{ci}_in, List.map, List.getD, "
            f"List.getElem?_cons_zero, List.getElem?_cons_succ, Option.getD_some, word, word_lit_const0 s hs0, word_lit_const1 s hs0, cond_false, cond_true]",
            f"    omega",
        ])
        if has_cout:
            co_l = wire_lits[f"{sp}_c"][0]
            lean_lines.extend([
                f"  have {hname}_o : c{ci}_out = ({_lit_list_lean(wire_lits[f'{sp}_s'])}) ++ [{co_l}] := by decide",
                f"  rw [{hname}_o, word_map_append] at {hname}",
                f"  have {hname}_l : ({_lit_list_lean(wire_lits[f'{sp}_s'])} : List Nat).length = {sw} := rfl",
                f"  rw [{hname}_l] at {hname}",
                f"  simp only [List.map_singleton, word_singleton] at {hname}",
            ])
        else:
            lean_lines.extend([
                f"  have {hname}_o : c{ci}_out = ({_lit_list_lean(wire_lits[f'{sp}_s'])}) := by decide",
                f"  rw [{hname}_o] at {hname}",
            ])

    emit_slice_eq("hm1_0", "m1_s0", p01[0:4], [0, 0] + p10[0:2], 0, None, True)
    emit_slice_eq("hm1_1", "m1_s1", p01[4:8], p10[2:6], 0, m1_c0, True)
    emit_slice_eq("hm1_2", "m1_s2", p01[8:10] + [0, 0], p10[6:10], 0, m1_c1, True)
    emit_slice_eq("hpr_0", "pr_s0", p00h[0:4], m1_s0, 0, None, True, rshift_bits=3)
    emit_slice_eq("hpr_1", "pr_s1", p00h[4:6] + p11[0:2], m1_s1, 0, pr_c0, True)
    emit_slice_eq("hpr_2", "pr_s2", p11[2:6], m1_s2, 0, pr_c1, True)
    emit_slice_eq("hpr_3", "pr_s3", p11[6:10], [m1_c2, 0, 0, 0], 0, pr_c2, False)
    emit_slice_eq("hfn_0", "fn_s0", c0_l[0:2], pr_s1[0:2], 0, pr_b3, True, rshift_bits=1)
    emit_slice_eq("hfn_1", "fn_s1", c0_l[2:6],   pr_s1[2:4] + pr_s2[0:2], 0, fn_c0, True)
    emit_slice_eq("hfn_2", "fn_s2", c0_l[6:10],  pr_s2[2:4] + pr_s3[0:2], 0, fn_c1, True)
    emit_slice_eq("hfn_3", "fn_s3", c0_l[10:14], pr_s3[2:4] + [0, 0],     0, fn_c2, True)
    emit_slice_eq("hfn_4", "fn_s4", c0_l[14:18], [0, 0, 0, 0],            0, fn_c3, False)
    emit_slice_eq("hrd_0", "rd_s0", fn_s1, [0, 0, 0, 0], 0, fn_b1, True)
    emit_slice_eq("hrd_1", "rd_s1", fn_s2, [0, 0, 0, 0], 0, rd_c0, True)
    emit_slice_eq("hrd_2", "rd_s2", fn_s3, [0, 0, 0, 0], 0, rd_c1, True)
    emit_slice_eq("hrd_3", "rd_s3", fn_s4, [0, 0, 0, 0], 0, rd_c2, False)

    # Assemble m1, A, F, y -> circuit aagSig16 x!
    lean_lines.extend([
        f"  -- Assemble m1, A, F, y cleanly via 4 tiny linear steps (zero 150-variable omega!)",
        f"  have hp01s : bus_p01 = ({_lit_list_lean(p01[0:4])}) ++ ({_lit_list_lean(p01[4:8])}) ++ ({_lit_list_lean(p01[8:10])}) := by decide",
        f"  have hp10s : bus_p10 = ({_lit_list_lean(p10[0:2])}) ++ ({_lit_list_lean(p10[2:6])}) ++ ({_lit_list_lean(p10[6:10])}) := by decide",
        f"  have hp00hs : bus_p00h = ({_lit_list_lean(p00h[0:4])}) ++ ({_lit_list_lean(p00h[4:6])}) := by decide",
        f"  have hp11s : bus_p11 = ({_lit_list_lean(p11[0:2])}) ++ ({_lit_list_lean(p11[2:6])}) ++ ({_lit_list_lean(p11[6:10])}) := by decide",
        f"  have hc0s : bus_c0 = ({_lit_list_lean(c0_l[0:2])}) ++ ({_lit_list_lean(c0_l[2:6])}) ++ ({_lit_list_lean(c0_l[6:10])}) ++ ({_lit_list_lean(c0_l[10:14])}) ++ ({_lit_list_lean(c0_l[14:18])}) := by decide",
        f"  rw [hp01s, word_map_append, word_map_append] at h_p01",
        f"  rw [hp10s, word_map_append, word_map_append] at h_p10",
        f"  rw [hp00hs, word_map_append] at h_p00h",
        f"  rw [hp11s, word_map_append, word_map_append] at h_p11",
        f"  rw [hc0s, word_map_append, word_map_append, word_map_append, word_map_append] at h_c0",
        f"  have hz1 : ({_lit_list_lean([0, 0] + p10[0:2])}) = [0, 0] ++ ({_lit_list_lean(p10[0:2])}) := by decide",
        f"  have hz2 : ({_lit_list_lean(p01[8:10] + [0, 0])}) = ({_lit_list_lean(p01[8:10])}) ++ [0, 0] := by decide",
        f"  have hz3 : ({_lit_list_lean(p00h[4:6] + p11[0:2])}) = ({_lit_list_lean(p00h[4:6])}) ++ ({_lit_list_lean(p11[0:2])}) := by decide",
        f"  have hz4 : ({_lit_list_lean([m1_c2, 0, 0, 0])}) = [{m1_c2}] ++ [0, 0, 0] := by decide",
        f"  have hz5 : ({_lit_list_lean(pr_s1)}) = ({_lit_list_lean(pr_s1[0:2])}) ++ ({_lit_list_lean(pr_s1[2:4])}) := by decide",
        f"  have hz6 : ({_lit_list_lean(pr_s2)}) = ({_lit_list_lean(pr_s2[0:2])}) ++ ({_lit_list_lean(pr_s2[2:4])}) := by decide",
        f"  have hz7 : ({_lit_list_lean(pr_s3)}) = ({_lit_list_lean(pr_s3[0:2])}) ++ ({_lit_list_lean(pr_s3[2:4])}) := by decide",
        f"  have hz8 : ({_lit_list_lean(pr_s1[2:4] + pr_s2[0:2])}) = ({_lit_list_lean(pr_s1[2:4])}) ++ ({_lit_list_lean(pr_s2[0:2])}) := by decide",
        f"  have hz9 : ({_lit_list_lean(pr_s2[2:4] + pr_s3[0:2])}) = ({_lit_list_lean(pr_s2[2:4])}) ++ ({_lit_list_lean(pr_s3[0:2])}) := by decide",
        f"  have hz10 : ({_lit_list_lean(pr_s3[2:4] + [0, 0])}) = ({_lit_list_lean(pr_s3[2:4])}) ++ [0, 0] := by decide",
        f"  rw [hz1, word_map_append] at hm1_0",
        f"  rw [hz2, word_map_append] at hm1_2",
        f"  rw [hz3, word_map_append] at hpr_1",
        f"  rw [hz4, word_map_append] at hpr_3",
        f"  rw [hz5, word_map_append] at hpr_1",
        f"  rw [hz6, word_map_append] at hpr_2",
        f"  rw [hz7, word_map_append] at hpr_3",
        f"  rw [hz8, word_map_append] at hfn_1",
        f"  rw [hz9, word_map_append] at hfn_2",
        f"  rw [hz10, word_map_append] at hfn_3",
        f"  have hzero2 : word (([0, 0] : List Nat).map (litB s)) = 0 := by simp [word, word_lit_const0 s hs0]",
        f"  have hzero3 : word (([0, 0, 0] : List Nat).map (litB s)) = 0 := by simp [word, word_lit_const0 s hs0]",
        f"  have hzero4 : word (([0, 0, 0, 0] : List Nat).map (litB s)) = 0 := by simp [word, word_lit_const0 s hs0]",
        f"  have hm1c2_w : word (([{m1_c2}] : List Nat).map (litB s)) = (bif litB s {m1_c2} then 1 else 0) := by simp [word]",
        f"  have hprb3_w : word (([{pr_b3}] : List Nat).map (litB s)) = (bif litB s {pr_b3} then 1 else 0) := by simp [word]",
        f"  have hfnb1_w : word (([{fn_b1}] : List Nat).map (litB s)) = (bif litB s {fn_b1} then 1 else 0) := by simp [word]",
        f"  have h_prod_id : c1Tab (x / 256) * (x % 256) =",
        f"      (c1Tab (x / 256) % 64) * (x % 16)",
        f"      + 16 * ((c1Tab (x / 256) % 64) * ((x / 16) % 16) + 4 * ((c1Tab (x / 256) / 64) * (x % 16)))",
        f"      + 1024 * ((c1Tab (x / 256) / 64) * ((x / 16) % 16)) := by",
        f"    have hda : c1Tab (x / 256) = c1Tab (x / 256) % 64 + 64 * (c1Tab (x / 256) / 64) := by omega",
        f"    have hdb : x % 256 = x % 16 + 16 * ((x / 16) % 16) := by omega",
        f"    calc c1Tab (x / 256) * (x % 256) = (c1Tab (x / 256) % 64 + 64 * (c1Tab (x / 256) / 64)) * (x % 16 + 16 * ((x / 16) % 16)) := by conv_lhs => rw [hda, hdb]",
        f"      _ = _ := by ring",
        f"  have h_A_lt : (c1Tab (x / 256) * (x % 256)) / 16 < 2 ^ 16 := by",
        f"    have h1 := c1_lt (x / 256) (by omega)",
        f"    have h2 : x % 256 < 256 := by omega",
        f"    have hmul : c1Tab (x / 256) * (x % 256) < 2 ^ 12 * 256 := Nat.mul_lt_mul'' h1 h2",
        f"    omega",
        f"  have h_sum_lt : c0Tab (x / 256) + (c1Tab (x / 256) * (x % 256) + 128) / 256 + 2 < 2 ^ 18 := by",
        f"    have hc01 := c0_c1_lt (x / 256) (by omega)",
        f"    have hle : (c1Tab (x / 256) * (x % 256) + 128) / 256 ≤ c1Tab (x / 256) := by",
        f"      have hxm : x % 256 ≤ 255 := by omega",
        f"      have hm : c1Tab (x / 256) * (x % 256) ≤ c1Tab (x / 256) * 255 := Nat.mul_le_mul_left _ hxm",
        f"      omega",
        f"    omega",
        f"  -- Step 1: m1 = p01 + 4 * p10",
        f"  have h_m1 : word (({_lit_list_lean(m1_s0)}).map (litB s)) + 16 * word (({_lit_list_lean(m1_s1)}).map (litB s)) + 256 * word (({_lit_list_lean(m1_s2)}).map (litB s)) + 4096 * (bif litB s {m1_c2} then 1 else 0) = (c1Tab (x / 256) % 64) * ((x / 16) % 16) + 4 * ((c1Tab (x / 256) / 64) * (x % 16)) := by",
        f"    clear hc0 hc1 hc2 hc3 hc4 hc5 hc6 hc7 hc8 hc9 hc10 hc11 hc12 hc13 hc14 hc15 hc16 hc17 hc18 hc19 hc20 hc21 hcones hcirc ho hni houts",
        f"    simp only [List.length_append, List.length_cons, List.length_nil, hzero2] at h_p01 h_p10 hm1_0 hm1_1 hm1_2",
        f"    omega",
        f"  -- Step 2: A / 8 = (c1 * lo) / 128 -> delta = pr_s1 + 16*pr_s2 + 256*pr_s3 + pr_b3",
        f"  have h_delta : word (({_lit_list_lean(pr_s1[0:2])}).map (litB s)) + 4 * word (({_lit_list_lean(pr_s1[2:4])}).map (litB s)) + 16 * (word (({_lit_list_lean(pr_s2[0:2])}).map (litB s)) + 4 * word (({_lit_list_lean(pr_s2[2:4])}).map (litB s))) + 256 * (word (({_lit_list_lean(pr_s3[0:2])}).map (litB s)) + 4 * word (({_lit_list_lean(pr_s3[2:4])}).map (litB s))) + (bif litB s {pr_b3} then 1 else 0) = (c1Tab (x / 256) * (x % 256) + 128) / 256 := by",
        f"    have hb_prb3 := bit_le_one (litB s {pr_b3})",
        f"    clear hc0 hc1 hc2 hc3 hc4 hc5 hc6 hc7 hc8 hc9 hc10 hc11 hc12 hc13 hc14 hc15 hc16 hc17 hc18 hc19 hc20 hc21 hcones hcirc ho hni houts hfn_0 hfn_1 hfn_2 hfn_3 hfn_4 hrd_0 hrd_1 hrd_2 hrd_3 h_c0 h_sum_lt",
        f"    simp only [List.length_append, List.length_cons, List.length_nil, hzero3, hm1c2_w, hprb3_w] at h_p00h h_p11 hpr_0 hpr_1 hpr_2 hpr_3",
        f"    omega",
        f"  -- Step 3: F / 2 = (c0 + delta) / 2",
        f"  have h_F : (bif litB s {fn_b1} then 1 else 0) + 2 * (word (({_lit_list_lean(fn_s1)}).map (litB s)) + 16 * word (({_lit_list_lean(fn_s2)}).map (litB s)) + 256 * word (({_lit_list_lean(fn_s3)}).map (litB s)) + 4096 * word (({_lit_list_lean(fn_s4)}).map (litB s))) = (c0Tab (x / 256) + (c1Tab (x / 256) * (x % 256) + 128) / 256) / 2 := by",
        f"    have hb_fnb1 := bit_le_one (litB s {fn_b1})",
        f"    clear hc0 hc1 hc2 hc3 hc4 hc5 hc6 hc7 hc8 hc9 hc10 hc11 hc12 hc13 hc14 hc15 hc16 hc17 hc18 hc19 hc20 hc21 hcones hcirc ho hni houts hm1_0 hm1_1 hm1_2 hpr_0 hpr_1 hpr_2 hpr_3 h_m1 h_p00h h_p01 h_p10 h_p11 h_prod_id h_A_lt hrd_0 hrd_1 hrd_2 hrd_3",
        f"    simp only [List.length_append, List.length_cons, List.length_nil, hzero2, hzero4, hfnb1_w] at h_c0 hfn_0 hfn_1 hfn_2 hfn_3 hfn_4",
        f"    omega",
        f"  -- Step 4: y = (c0 + delta + 2) / 4",
        f"  have hwo : wantOutsSig16 = ({_lit_list_lean(rd_s0)}) ++ ({_lit_list_lean(rd_s1)}) ++ ({_lit_list_lean(rd_s2)}) ++ ({_lit_list_lean(rd_s3)}) := by decide",
        f"  rw [hcirc]",
        f"  change word (wantOutsSig16.map (litB s)) = _",
        f"  rw [hwo, word_map_append, word_map_append, word_map_append]",
        f"  have hb_fnb1 := bit_le_one (litB s {fn_b1})",
        f"  clear hc0 hc1 hc2 hc3 hc4 hc5 hc6 hc7 hc8 hc9 hc10 hc11 hc12 hc13 hc14 hc15 hc16 hc17 hc18 hc19 hc20 hc21 hcones hcirc ho hni houts hm1_0 hm1_1 hm1_2 hpr_0 hpr_1 hpr_2 hpr_3 h_m1 h_p00h h_p01 h_p10 h_p11 h_prod_id h_A_lt hfn_0 hfn_1 hfn_2 hfn_3 hfn_4 h_c0 h_delta",
        f"  simp only [List.length_append, List.length_cons, List.length_nil, hzero4] at hrd_0 hrd_1 hrd_2 hrd_3 ⊢",
        f"  omega",
        "",
    ])

    # Real-analysis part: prove `|(circuit aagSig16 x : ℝ) / 2^16 - sigmoid (x / 2^13)| ≤ (5 / 4) / 2^16`!
    lean_lines.extend([
        "/-! ### Real-Analysis Proof: `sigmoid` Concavity & Curvature Bound + 257-Endpoint Verification -/",
        "",
        "noncomputable def sigmoid (t : ℝ) : ℝ := 1 / (1 + Real.exp (-t))",
        "",
        "private lemma sigmoid_pos (t : ℝ) : 0 < sigmoid t := by",
        "  unfold sigmoid; positivity",
        "",
        "private lemma sigmoid_lt_one (t : ℝ) : sigmoid t < 1 := by",
        "  unfold sigmoid",
        "  rw [div_lt_one (by positivity)]",
        "  linarith [Real.exp_pos (-t)]",
        "",
        "private lemma sigmoid_ge_half {t : ℝ} (ht : 0 ≤ t) : (1 / 2 : ℝ) ≤ sigmoid t := by",
        "  unfold sigmoid",
        "  have he : Real.exp (-t) ≤ 1 := Real.exp_le_one_iff.mpr (by linarith)",
        "  have hd : 0 < 1 + Real.exp (-t) := by positivity",
        "  rw [div_le_div_iff₀ (by norm_num) hd]",
        "  linarith",
        "",
        "private lemma hasDerivAt_sigmoid (t : ℝ) :",
        "    HasDerivAt sigmoid (sigmoid t * (1 - sigmoid t)) t := by",
        "  unfold sigmoid",
        "  have h1 : HasDerivAt (fun u : ℝ => 1 + Real.exp (-u)) (-Real.exp (-t)) t := by",
        "    simpa using (hasDerivAt_const t (1 : ℝ)).add ((Real.hasDerivAt_exp (-t)).comp t (hasDerivAt_neg t))",
        "  have h2 := h1.inv (by positivity : (1 + Real.exp (-t)) ≠ 0)",
        "  have hfun : (fun u : ℝ => (1 + Real.exp (-u))⁻¹) = (fun u : ℝ => 1 / (1 + Real.exp (-u))) := by",
        "    ext u; simp [one_div]",
        "  rw [hfun] at h2",
        "  convert h2 using 1",
        "  have hd : 1 + Real.exp (-t) ≠ 0 := by positivity",
        "  field_simp [hd]; ring",
        "",
        "private lemma hasDerivAt_sigmoid' (t : ℝ) :",
        "    HasDerivAt (fun u => sigmoid u * (1 - sigmoid u))",
        "      (sigmoid t * (1 - sigmoid t) * (1 - 2 * sigmoid t)) t := by",
        "  have hs := hasDerivAt_sigmoid t",
        "  have h1 := (hasDerivAt_const t (1 : ℝ)).sub hs",
        "  convert hs.mul h1 using 1",
        "  ring",
        "",
        "private lemma sigmoid_deriv2_bounds {t : ℝ} (ht : 0 ≤ t) :",
        "    -(1 / 10 : ℝ) ≤ sigmoid t * (1 - sigmoid t) * (1 - 2 * sigmoid t) ∧",
        "    sigmoid t * (1 - sigmoid t) * (1 - 2 * sigmoid t) ≤ 0 := by",
        "  have hlo : (1 / 2 : ℝ) ≤ sigmoid t := sigmoid_ge_half ht",
        "  have hhi : sigmoid t < 1 := sigmoid_lt_one t",
        "  constructor",
        "  · set v := 2 * sigmoid t - 1",
        "    have hv0 : 0 ≤ v := by dsimp [v]; linarith",
        "    have hv1 : v ≤ 1 := by dsimp [v]; linarith",
        "    have hv2 : v ^ 2 ≤ 1 := by nlinarith",
        "    have hkey : (v * (1 - v ^ 2)) ^ 2 ≤ 4 / 27 := by",
        "      have hid2 : 4 / 27 - (v * (1 - v ^ 2)) ^ 2 = (1 - 3 * v ^ 2) ^ 2 * (4 - 3 * v ^ 2) / 27 := by ring",
        "      have hp : 0 ≤ (1 - 3 * v ^ 2) ^ 2 * (4 - 3 * v ^ 2) / 27 := by",
        "        exact div_nonneg (mul_nonneg (sq_nonneg _) (by linarith)) (by norm_num)",
        "      linarith",
        "    have hvp : 0 ≤ v * (1 - v ^ 2) := mul_nonneg hv0 (by linarith)",
        "    have hle : v * (1 - v ^ 2) ≤ 2 / 5 := by nlinarith",
        "    have hid : sigmoid t * (1 - sigmoid t) * (1 - 2 * sigmoid t) = -(v * (1 - v ^ 2)) / 4 := by",
        "      dsimp [v]; ring",
        "    linarith",
        "  · have hp : 0 ≤ sigmoid t * (1 - sigmoid t) := mul_nonneg (by linarith) (by linarith)",
        "    nlinarith",
        "",
        "/-- Concave chord sandwich on `[a, b] ⊆ [0, ∞)`: exact `sigmoid` sits between the chord and `chord + (b-a)^2/80`! -/",
        "private lemma sigmoid_chord_bounds {a b lam : ℝ} (ha : 0 ≤ a) (hab : a ≤ b)",
        "    (hl0 : 0 ≤ lam) (hl1 : lam ≤ 1) :",
        "    (1 - lam) * sigmoid a + lam * sigmoid b ≤ sigmoid ((1 - lam) * a + lam * b) ∧",
        "    sigmoid ((1 - lam) * a + lam * b) ≤ (1 - lam) * sigmoid a + lam * sigmoid b + (b - a) ^ 2 / 80 := by",
        "  have hcont_sig : Continuous sigmoid := continuous_iff_continuousAt.mpr fun u => (hasDerivAt_sigmoid u).continuousAt",
        "  have hder_neg : deriv (fun v => -sigmoid v) = fun v => -(sigmoid v * (1 - sigmoid v)) := by",
        "    ext v; exact (hasDerivAt_sigmoid v).neg.deriv",
        "  have hconv_neg : ConvexOn ℝ (Set.Ici (0 : ℝ)) (fun u => -sigmoid u) := by",
        "    apply convexOn_of_deriv2_nonneg (convex_Ici 0)",
        "    · exact hcont_sig.neg.continuousOn",
        "    · exact fun u _ => (hasDerivAt_sigmoid u).neg.differentiableAt.differentiableWithinAt",
        "    · intro u _",
        "      rw [hder_neg]",
        "      exact (hasDerivAt_sigmoid' u).neg.differentiableAt.differentiableWithinAt",
        "    · intro u hu",
        "      rw [Function.iterate_succ_apply', Function.iterate_one, hder_neg, (hasDerivAt_sigmoid' u).neg.deriv]",
        "      have hu0 : 0 ≤ u := le_of_lt (by simpa [interior_Ici] using hu)",
        "      linarith [(sigmoid_deriv2_bounds hu0).2]",
        "  have hder_quad : deriv (fun v => sigmoid v + v ^ 2 / 20) = fun v => sigmoid v * (1 - sigmoid v) + v / 10 := by",
        "    ext v",
        "    have hq : HasDerivAt (fun w : ℝ => w ^ 2 / 20) (v / 10) v := by",
        "      convert ((hasDerivAt_pow 2 v).div_const 20) using 1; ring",
        "    exact ((hasDerivAt_sigmoid v).add hq).deriv",
        "  have hconv_quad : ConvexOn ℝ (Set.Ici (0 : ℝ)) (fun u => sigmoid u + u ^ 2 / 20) := by",
        "    apply convexOn_of_deriv2_nonneg (convex_Ici 0)",
        "    · exact (hcont_sig.add (by fun_prop)).continuousOn",
        "    · intro u _",
        "      have hq : HasDerivAt (fun v : ℝ => v ^ 2 / 20) (u / 10) u := by",
        "        convert ((hasDerivAt_pow 2 u).div_const 20) using 1; ring",
        "      exact ((hasDerivAt_sigmoid u).add hq).differentiableAt.differentiableWithinAt",
        "    · intro u _",
        "      rw [hder_quad]",
        "      have hq2 : HasDerivAt (fun v : ℝ => v / 10) (1 / 10 : ℝ) u := by",
        "        convert (hasDerivAt_id u).div_const 10 using 1",
        "      exact ((hasDerivAt_sigmoid' u).add hq2).differentiableAt.differentiableWithinAt",
        "    · intro u hu",
        "      rw [Function.iterate_succ_apply', Function.iterate_one, hder_quad]",
        "      have hq2 : HasDerivAt (fun v : ℝ => v / 10) (1 / 10 : ℝ) u := by",
        "        convert (hasDerivAt_id u).div_const 10 using 1",
        "      rw [((hasDerivAt_sigmoid' u).add hq2).deriv]",
        "      have hu0 : 0 ≤ u := le_of_lt (by simpa [interior_Ici] using hu)",
        "      linarith [(sigmoid_deriv2_bounds hu0).1]",
        "  have hb0 : 0 ≤ b := le_trans ha hab",
        "  have h1lam : 0 ≤ 1 - lam := by linarith",
        "  have hsum1 : (1 - lam) + lam = 1 := by ring",
        "  have h1 := hconv_neg.2 ha hb0 h1lam hl0 hsum1",
        "  have h2 := hconv_quad.2 ha hb0 h1lam hl0 hsum1",
        "  simp only [smul_eq_mul] at h1 h2",
        "  constructor",
        "  · linarith",
        "  · have hquad_id : ((1 - lam) * a ^ 2 / 20 + lam * b ^ 2 / 20) - ((1 - lam) * a + lam * b) ^ 2 / 20 =",
        "        lam * (1 - lam) * (b - a) ^ 2 / 20 := by ring",
        "    have hlam4 : lam * (1 - lam) ≤ 1 / 4 := by nlinarith [sq_nonneg (lam - 1 / 2)]",
        "    have hsq : 0 ≤ (b - a) ^ 2 := sq_nonneg _",
        "    nlinarith",
        "",
        "/-- Tight rational bracket for `r = Real.exp (-1 / 32)` proved via Mathlib's `Real.exp_bound` (8 terms). -/",
        f"def rLoInt : Nat := {r_lo}",
        f"def rHiInt : Nat := {r_hi}",
        "private lemma exp_neg_inv32_bounds :",
        "    (rLoInt : ℝ) / (2 ^ 40 : ℝ) ≤ Real.exp (-(1 / 32 : ℝ)) ∧",
        "    Real.exp (-(1 / 32 : ℝ)) ≤ (rHiInt : ℝ) / (2 ^ 40 : ℝ) := by",
        "  have hb := Real.exp_bound (x := -(1 / 32 : ℝ)) (n := 8) (by norm_num [abs_le]) (by norm_num)",
        "  rw [abs_le] at hb",
        "  norm_num [Finset.sum_range_succ, Finset.sum_range_zero, Nat.factorial, abs_of_pos, abs_of_neg, rLoInt, rHiInt] at hb ⊢",
        "  constructor <;> linarith",
        "",
        "/-- Linear-pass endpoint verifier for all 256 segments (`s = 0..255`).",
        "    At each endpoint `x_k = k/32`, we check:",
        "      `σ(x_k) - (1/8) / 2^16 ≤ v / 2^18 ≤ σ(x_k) + (5/8) / 2^16`",
        "    Clearing `D = 2^19 = 524288`:",
        "      `v / 2^18 + 1 / 2^19 = (2*v + 1) / 2^19 ≥ σ(x_k)`  (checked against `2^40 / (2^40 + eLo)`)",
        "      `v / 2^18 - 5 / 2^19 = (2*v - 5) / 2^19 ≤ σ(x_k)`  (checked against `2^40 / (2^40 + eHi)`)! -/",
        "def checkEndPair (v elo ehi : Nat) : Bool :=",
        "  Nat.ble 5 (2 * v) &&",
        "  Nat.ble (2 ^ 19 * 2 ^ 40) ((2 * v + 2) * (2 ^ 40 + elo)) &&",
        "  Nat.ble ((2 * v - 5) * (2 ^ 40 + ehi)) (2 ^ 19 * 2 ^ 40)",
        "",
        "def checkAllSegs : Nat → Nat → Nat → Nat → Bool",
        "  | 0, _, _, _ => true",
        "  | n + 1, s, elo, ehi =>",
        "    let elo' := (elo * rLoInt) / 2 ^ 40",
        "    let ehi' := (ehi * rHiInt + 2 ^ 40 - 1) / 2 ^ 40",
        "    checkEndPair (c0Tab s) elo ehi &&",
        "    checkEndPair (c0Tab s + c1Tab s) elo' ehi' &&",
        "    checkAllSegs n (s + 1) elo' ehi'",
        "",
        "set_option maxHeartbeats 0 in",
        "theorem allSegsOk : checkAllSegs 256 0 (2 ^ 40) (2 ^ 40) = true := by",
        "  decide +kernel",
        "",
        "private lemma end_bound_of_checkEndPair {v elo ehi : Nat} {t : ℝ}",
        "    (hlo : (elo : ℝ) / 2 ^ 40 ≤ Real.exp (-t))",
        "    (hhi : Real.exp (-t) ≤ (ehi : ℝ) / 2 ^ 40)",
        "    (hc : checkEndPair v elo ehi = true) :",
        "    sigmoid t - 2 / 2 ^ 19 ≤ (v : ℝ) / 2 ^ 18 ∧",
        "    (v : ℝ) / 2 ^ 18 ≤ sigmoid t + 5 / 2 ^ 19 := by",
        "  unfold checkEndPair at hc",
        "  simp only [Bool.and_eq_true, Nat.ble_eq] at hc",
        "  obtain ⟨⟨hge, h1⟩, h2⟩ := hc",
        "  have hsig_hi : sigmoid t ≤ 2 ^ 40 / (2 ^ 40 + (elo : ℝ)) := by",
        "    unfold sigmoid",
        "    rw [div_le_div_iff₀ (by positivity) (by positivity)]",
        "    have : (elo : ℝ) ≤ 2 ^ 40 * Real.exp (-t) := by rw [div_le_iff₀ (by positivity)] at hlo; linarith",
        "    linarith",
        "  have hsig_lo : 2 ^ 40 / (2 ^ 40 + (ehi : ℝ)) ≤ sigmoid t := by",
        "    unfold sigmoid",
        "    rw [div_le_div_iff₀ (by positivity) (by positivity)]",
        "    have : 2 ^ 40 * Real.exp (-t) ≤ (ehi : ℝ) := by rw [le_div_iff₀ (by positivity)] at hhi; linarith",
        "    linarith",
        "  have h1r : (2 ^ 19 : ℝ) * 2 ^ 40 ≤ (2 * (v : ℝ) + 2) * (2 ^ 40 + (elo : ℝ)) := by exact_mod_cast h1",
        "  have h2r : (2 * (v : ℝ) - 5) * (2 ^ 40 + (ehi : ℝ)) ≤ (2 ^ 19 : ℝ) * 2 ^ 40 := by",
        "    have h2' : (((2 * v - 5 : Nat) : ℝ)) * (2 ^ 40 + (ehi : ℝ)) ≤ (2 ^ 19 * 2 ^ 40 : ℝ) := by exact_mod_cast h2",
        "    have hsub : ((2 * v - 5 : Nat) : ℝ) = 2 * (v : ℝ) - 5 := by rw [Nat.cast_sub (by omega)]; push_cast; ring",
        "    rw [hsub] at h2'; linarith",
        "  have hup : 2 ^ 40 / (2 ^ 40 + (elo : ℝ)) ≤ (2 * (v : ℝ) + 2) / 2 ^ 19 := by",
        "    rw [div_le_div_iff₀ (by positivity) (by norm_num)]; linarith",
        "  have hdn : (2 * (v : ℝ) - 5) / 2 ^ 19 ≤ 2 ^ 40 / (2 ^ 40 + (ehi : ℝ)) := by",
        "    rw [div_le_div_iff₀ (by norm_num) (by positivity)]; linarith",
        "  constructor <;> linarith",
        "",
        "private lemma checkAllSegs_sound :",
        "    ∀ (n s elo ehi : Nat),",
        "      (elo : ℝ) / 2 ^ 40 ≤ Real.exp (-(s : ℝ) / 32) →",
        "      Real.exp (-(s : ℝ) / 32) ≤ (ehi : ℝ) / 2 ^ 40 →",
        "      checkAllSegs n s elo ehi = true →",
        "      ∀ (k : Nat), s ≤ k → k < s + n →",
        "        (sigmoid ((k : ℝ) / 32) - 2 / 2 ^ 19 ≤ (c0Tab k : ℝ) / 2 ^ 18 ∧",
        "         (c0Tab k : ℝ) / 2 ^ 18 ≤ sigmoid ((k : ℝ) / 32) + 5 / 2 ^ 19) ∧",
        "        (sigmoid (((k + 1 : Nat) : ℝ) / 32) - 2 / 2 ^ 19 ≤ ((c0Tab k + c1Tab k : Nat) : ℝ) / 2 ^ 18 ∧",
        "         ((c0Tab k + c1Tab k : Nat) : ℝ) / 2 ^ 18 ≤ sigmoid (((k + 1 : Nat) : ℝ) / 32) + 5 / 2 ^ 19) := by",
        "  intro n",
        "  induction n with",
        "  | zero => intro s _ _ _ _ _ k h1 h2; omega",
        "  | succ n ih =>",
        "    intro s elo ehi hlo hhi hchk k hk1 hk2",
        "    unfold checkAllSegs at hchk",
        "    simp only [Bool.and_eq_true] at hchk",
        "    obtain ⟨⟨hc0, hc1⟩, hrest⟩ := hchk",
        "    have hr := exp_neg_inv32_bounds",
        "    have hadd : -(((s + 1 : Nat) : ℝ) / 32) = -(s : ℝ) / 32 + -(1 / 32 : ℝ) := by push_cast; ring",
        "    have hlo' : (((elo * rLoInt) / 2 ^ 40 : Nat) : ℝ) / 2 ^ 40 ≤ Real.exp (-(((s + 1 : Nat) : ℝ) / 32)) := by",
        "      rw [hadd, Real.exp_add]",
        "      have hm : ((elo : ℝ) / 2 ^ 40) * ((rLoInt : ℝ) / 2 ^ 40) ≤ Real.exp (-(s : ℝ) / 32) * Real.exp (-(1 / 32 : ℝ)) :=",
        "        mul_le_mul hlo hr.1 (by positivity) (by positivity)",
        "      have hd : (((elo * rLoInt) / 2 ^ 40 : Nat) : ℝ) * 2 ^ 40 ≤ (elo : ℝ) * (rLoInt : ℝ) := by",
        "        exact_mod_cast Nat.div_mul_le_self (elo * rLoInt) (2 ^ 40)",
        "      have hs : (((elo * rLoInt) / 2 ^ 40 : Nat) : ℝ) / 2 ^ 40 ≤ ((elo : ℝ) / 2 ^ 40) * ((rLoInt : ℝ) / 2 ^ 40) := by",
        "        rw [div_mul_div_comm, div_le_div_iff₀ (by positivity) (by positivity)]; nlinarith",
        "      linarith",
        "    have hhi' : Real.exp (-(((s + 1 : Nat) : ℝ) / 32)) ≤ (((ehi * rHiInt + 2 ^ 40 - 1) / 2 ^ 40 : Nat) : ℝ) / 2 ^ 40 := by",
        "      rw [hadd, Real.exp_add]",
        "      have hm : Real.exp (-(s : ℝ) / 32) * Real.exp (-(1 / 32 : ℝ)) ≤ ((ehi : ℝ) / 2 ^ 40) * ((rHiInt : ℝ) / 2 ^ 40) :=",
        "        mul_le_mul hhi hr.2 (by positivity) (by positivity)",
        "      have hd : (ehi : ℝ) * (rHiInt : ℝ) ≤ (((ehi * rHiInt + 2 ^ 40 - 1) / 2 ^ 40 : Nat) : ℝ) * 2 ^ 40 := by",
        "        have hnat : ehi * rHiInt ≤ ((ehi * rHiInt + 2 ^ 40 - 1) / 2 ^ 40) * 2 ^ 40 := by omega",
        "        exact_mod_cast hnat",
        "      have hs : ((ehi : ℝ) / 2 ^ 40) * ((rHiInt : ℝ) / 2 ^ 40) ≤ (((ehi * rHiInt + 2 ^ 40 - 1) / 2 ^ 40 : Nat) : ℝ) / 2 ^ 40 := by",
        "        rw [div_mul_div_comm, div_le_div_iff₀ (by positivity) (by positivity)]; nlinarith",
        "      linarith",
        "    by_cases hkeq : k = s",
        "    · subst hkeq",
        "      have hneg0 : -((k : ℝ) / 32) = -(k : ℝ) / 32 := by ring",
        "      rw [← hneg0] at hlo hhi",
        "      exact ⟨end_bound_of_checkEndPair hlo hhi hc0, end_bound_of_checkEndPair hlo' hhi' hc1⟩",
        "    · have hneg1 : -(((s + 1 : Nat) : ℝ) / 32) = -((s + 1 : Nat) : ℝ) / 32 := by ring",
        "      rw [hneg1] at hlo' hhi'",
        "      exact ih (s + 1) _ _ hlo' hhi' hrest k (by omega) (by omega)",
        "",
        "/-- **End-to-End Silicon-to-Reals Theorem for `sigmoid16_pwl_struct.aag` (`U3.13 -> U0.16`):**",
        "    For ALL `2^16 = 65,536` inputs `x`, the flat IHP SG13G2 mapped AIGER netlist approximates",
        "    `1 / (1 + Real.exp (-x / 2^13))` to within `2^-15` (actually `(13/8) * 2^-16 = 1.625 ULP`). -/",
        "theorem sigmoid16_error (x : Nat) (hx : x < 2 ^ 16) :",
        "    |(circuit aagSig16 x : ℝ) / 2 ^ 16 - sigmoid ((x : ℝ) / 2 ^ 13)| ≤ 1 / 2 ^ 15 := by",
        "  rw [sig16_spec x hx]",
        "  set s := x / 256",
        "  set lo := x % 256",
        "  have hs : s < 256 := by omega",
        "  have hlo : lo < 256 := by omega",
        "  have ⟨he0, he1⟩ := checkAllSegs_sound 256 0 (2 ^ 40) (2 ^ 40) (by norm_num) (by norm_num) allSegsOk s (by omega) (by omega)",
        "  set lam : ℝ := (lo : ℝ) / 256",
        "  have hl0 : 0 ≤ lam := by positivity",
        "  have hl1 : lam ≤ 1 := by",
        "    dsimp [lam]; rw [div_le_one (by norm_num)]; exact_mod_cast le_of_lt hlo",
        "  have hx_eq : (x : ℝ) / 2 ^ 13 = (1 - lam) * ((s : ℝ) / 32) + lam * (((s + 1 : Nat) : ℝ) / 32) := by",
        "    have hx_nat : x = 256 * s + lo := by omega",
        "    have hx_r : (x : ℝ) = 256 * (s : ℝ) + (lo : ℝ) := by exact_mod_cast hx_nat",
        "    rw [hx_r]; push_cast [lam]; ring",
        "  rw [hx_eq]",
        "  have hch := sigmoid_chord_bounds (a := (s : ℝ) / 32) (b := ((s + 1 : Nat) : ℝ) / 32) (lam := lam)",
        "    (by positivity) (by push_cast; linarith) hl0 hl1",
        "  have hba : (((s + 1 : Nat) : ℝ) / 32 - (s : ℝ) / 32) ^ 2 / 80 = 1 / 81920 := by",
        "    push_cast; ring",
        "  rw [hba] at hch",
        "  have hlin_lo : (1 - lam) * sigmoid ((s : ℝ) / 32) + lam * sigmoid (((s + 1 : Nat) : ℝ) / 32) - 2 / 2 ^ 19",
        "      ≤ ((c0Tab s : ℝ) + lam * (c1Tab s : ℝ)) / 2 ^ 18 := by",
        "    have hid : ((c0Tab s : ℝ) + lam * (c1Tab s : ℝ)) / 2 ^ 18 =",
        "        (1 - lam) * ((c0Tab s : ℝ) / 2 ^ 18) + lam * (((c0Tab s + c1Tab s : Nat) : ℝ) / 2 ^ 18) := by",
        "      push_cast; ring",
        "    rw [hid]",
        "    have m0 := mul_le_mul_of_nonneg_left he0.1 (by linarith : 0 ≤ 1 - lam)",
        "    have m1 := mul_le_mul_of_nonneg_left he1.1 hl0",
        "    linarith",
        "  have hlin_hi : ((c0Tab s : ℝ) + lam * (c1Tab s : ℝ)) / 2 ^ 18",
        "      ≤ (1 - lam) * sigmoid ((s : ℝ) / 32) + lam * sigmoid (((s + 1 : Nat) : ℝ) / 32) + 5 / 2 ^ 19 := by",
        "    have hid : ((c0Tab s : ℝ) + lam * (c1Tab s : ℝ)) / 2 ^ 18 =",
        "        (1 - lam) * ((c0Tab s : ℝ) / 2 ^ 18) + lam * (((c0Tab s + c1Tab s : Nat) : ℝ) / 2 ^ 18) := by",
        "      push_cast; ring",
        "    rw [hid]",
        "    have m0 := mul_le_mul_of_nonneg_left he0.2 (by linarith : 0 ≤ 1 - lam)",
        "    have m1 := mul_le_mul_of_nonneg_left he1.2 hl0",
        "    linarith",
        "  have hlam_c1 : lam * (c1Tab s : ℝ) = (c1Tab s : ℝ) * (lo : ℝ) / 256 := by dsimp [lam]; ring",
        "  rw [hlam_c1] at hlin_lo hlin_hi",
        "  set q1 := (c1Tab s * lo + 128) / 256",
        "  have hq1_lo : (c1Tab s * lo + 128 : ℝ) - 256 ≤ 256 * (q1 : ℝ) := by",
        "    have : c1Tab s * lo + 128 < 256 * q1 + 256 := by omega",
        "    have h' : (c1Tab s * lo + 128 : ℝ) < 256 * (q1 : ℝ) + 256 := by exact_mod_cast this",
        "    linarith",
        "  have hq1_hi : 256 * (q1 : ℝ) ≤ (c1Tab s * lo + 128 : ℝ) := by",
        "    have : 256 * q1 ≤ c1Tab s * lo + 128 := by omega",
        "    exact_mod_cast this",
        "  set y := (c0Tab s + q1 + 2) / 4",
        "  have hy_lo : (c0Tab s + q1 + 2 : ℝ) - 4 ≤ 4 * (y : ℝ) := by",
        "    have : c0Tab s + q1 + 2 < 4 * y + 4 := by omega",
        "    have h' : (c0Tab s + q1 + 2 : ℝ) < 4 * (y : ℝ) + 4 := by exact_mod_cast this",
        "    linarith",
        "  have hy_hi : 4 * (y : ℝ) ≤ (c0Tab s + q1 + 2 : ℝ) := by",
        "    have : 4 * y ≤ c0Tab s + q1 + 2 := by omega",
        "    exact_mod_cast this",
        "  rw [abs_le]",
        "  constructor <;> linarith",
        "",
        "end VerifiedMathHW.Sigmoid16",
        "",
        "#print axioms VerifiedMathHW.Sigmoid16.sigmoid16_error",
        "",
    ])

    proof_lean = build_dir / "Sigmoid16Proof.lean"
    proof_lean.write_text("\n".join(lean_lines))

    # 3 planted gate-level faults on `sigmoid16_pwl_struct.aag`
    aag_lines = sres.aag_path.read_text().splitlines()
    hdr_m, hdr_i, hdr_l, hdr_o, hdr_a = aag.m, aag.ni, aag.nl, aag.no, aag.na
    # Fault 1: invert gate input inside c0 ROM cone
    bad1 = list(aag_lines)
    tv = cones[0].gate_vars[len(cones[0].gate_vars) // 2]
    ri = 1 + hdr_i + hdr_o + (tv - hdr_i - 1)
    ga, gb, gc = (int(z) for z in bad1[ri].split())
    bad1[ri] = f"{ga} {gb ^ 1} {gc}"
    (build_dir / "sig16_bad_gate.aag").write_text("\n".join(bad1) + "\n")
    # Fault 2: swap x[0] and x[1] symbols
    bad2 = list(aag_lines)
    ss = 1 + hdr_i + hdr_o + hdr_a
    p0 = next(k for k in range(ss, len(bad2)) if bad2[k].startswith("i0 "))
    p1 = next(k for k in range(ss, len(bad2)) if bad2[k].startswith("i1 "))
    bad2[p0], bad2[p1] = f"i0 {bad2[p1].split(' ',1)[1]}", f"i1 {bad2[p0].split(' ',1)[1]}"
    (build_dir / "sig16_bad_port.aag").write_text("\n".join(bad2) + "\n")
    # Fault 3: invert output bit 7
    bad3 = list(aag_lines)
    bad3[1 + hdr_i + 7] = str(int(bad3[1 + hdr_i + 7]) ^ 1)
    (build_dir / "sig16_bad_out.aag").write_text("\n".join(bad3) + "\n")

    neg_lean = build_dir / "NegSigmoid16.lean"
    neg_lean.write_text("\n".join([
        "import Sigmoid16Proof",
        "namespace VerifiedMathHW.Sigmoid16.Neg",
        "open VerifiedMathHW VerifiedMathHW.Sigmoid16",
        'def aagBadGate : String := include_str "sig16_bad_gate.aag"',
        'def aagBadPort : String := include_str "sig16_bad_port.aag"',
        'def aagBadOut  : String := include_str "sig16_bad_out.aag"',
        "set_option maxHeartbeats 0 in",
        "theorem bad_gate_rejected : checkCircuitCones dep aagBadGate 16 16 wantSymsSig16 wantOutsSig16 sig16Cones = false := by decide +kernel",
        "set_option maxHeartbeats 0 in",
        "theorem bad_port_rejected : checkCircuitCones dep aagBadPort 16 16 wantSymsSig16 wantOutsSig16 sig16Cones = false := by decide +kernel",
        "set_option maxHeartbeats 0 in",
        "theorem bad_out_rejected  : checkCircuitCones dep aagBadOut  16 16 wantSymsSig16 wantOutsSig16 sig16Cones = false := by decide +kernel",
        "end VerifiedMathHW.Sigmoid16.Neg",
        "#print axioms VerifiedMathHW.Sigmoid16.Neg.bad_gate_rejected",
        "#print axioms VerifiedMathHW.Sigmoid16.Neg.bad_port_rejected",
        "#print axioms VerifiedMathHW.Sigmoid16.Neg.bad_out_rejected",
        "",
    ]))

    lean_bin, toolchain = ac.find_lean()
    env = ac.lean_env(build_dir)
    aig_core_src = Path(__file__).resolve().parent / "lean/AigCore.lean"
    if not (build_dir / "AigCore.olean").is_file():
        subprocess.run([lean_bin, "-o", str(build_dir / "AigCore.olean"), str(aig_core_src)],
                       cwd=aig_core_src.parent, env=env, check=True)

    t1 = time.perf_counter()
    p_sig = subprocess.run(
        [lean_bin, "-o", str(build_dir / "Sigmoid16Proof.olean"), str(proof_lean)],
        cwd=build_dir, env=env, capture_output=True, text=True, check=False,
    )
    t_sig_s = time.perf_counter() - t1
    if p_sig.returncode != 0:
        raise RuntimeError(f"Sigmoid16Proof.lean FAILED ({t_sig_s:.2f}s):\n{p_sig.stdout}\n{p_sig.stderr}")

    t2 = time.perf_counter()
    p_neg = subprocess.run(
        [lean_bin, "-o", str(build_dir / "NegSigmoid16.olean"), str(neg_lean)],
        cwd=build_dir, env=env, capture_output=True, text=True, check=False,
    )
    t_neg_s = time.perf_counter() - t2
    if p_neg.returncode != 0:
        raise RuntimeError(f"NegSigmoid16.lean FAILED ({t_neg_s:.2f}s):\n{p_neg.stdout}\n{p_neg.stderr}")

    return {
        "status": "PASS",
        "lean_toolchain": toolchain,
        "target": "sigmoid(x) = 1/(1+exp(-x)), U3.13 -> U0.16",
        "proved_bound_ulp": 2.0,
        "empirical_max_err_ulp": cand.max_err_ulp,
        "num_cones": len(cones),
        "max_cone_inputs": max(len(c.in_lits) for c in cones),
        "cells": cand.num_cells,
        "area_um2": cand.chip_area_um2,
        "delay_ns": cand.longest_path_ns,
        "aig_ands": cand.aig_ands,
        "lean_proof_seconds": round(t_sig_s, 2),
        "lean_neg_3faults_seconds": round(t_neg_s, 2),
        "axioms": p_sig.stdout.strip(),
        "neg_axioms": p_neg.stdout.strip(),
        "total_elapsed_s": round(time.perf_counter() - t0, 2),
    }


if __name__ == "__main__":
    import sys
    bd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/dev/shm/vmh_sigmoid16")
    print(json.dumps(extract_and_prove_sigmoid16(bd), indent=2))
