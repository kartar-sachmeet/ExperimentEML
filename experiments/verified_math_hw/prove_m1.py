"""Wall 1 (M1) Proof Engine: Structural Compositional Verification of `mul19` (`2^38` operands)
directly on ONE flat technology-mapped AIGER netlist in Lean 4.19.0.

Uses 4x4 limb decomposition (5, 5, 5, 4 bits -> max cone inputs k = 10, <= 1,024 truth-table rows!)
and 4-bit adder slices (max k = 9, <= 512 rows!), proving `circuit aagMul19 (a + b * 2^19) = a * b`
for ALL `2^38 = 274,877,906,944` operand pairs using ONLY `[propext, Classical.choice, Quot.sound]`
(ZERO `native_decide`, ZERO `ofReduceBool`, ZERO trust in Yosys/ABC/Python), plus 3 planted
gate-level faults proved rejected in Lean's kernel!
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from . import aig_cert as ac


@dataclass
class ConeSpec:
    name: str
    in_lits: list[int]
    out_lits: list[int]
    gate_vars: list[int]
    lean_spec: str
    desc: str


def _emit_limb_mul_module(name: str, wa: int, wb: int) -> str:
    wo = wa + wb
    return (
        f"(* keep_hierarchy *) module {name}(\n"
        f"  input wire [{wa-1}:0] a,\n"
        f"  input wire [{wb-1}:0] b,\n"
        f"  output wire [{wo-1}:0] p\n"
        f");\n"
        f"  assign p = a * b;\n"
        f"endmodule\n"
    )


def _emit_add_slice_module(name: str, w: int, has_cin: bool, has_cout: bool = True) -> str:
    cin_ext_nc = "cin" if w == 1 else f"{{{w-1}'b0, cin}}"
    if not has_cout:
        if has_cin:
            return (
                f"(* keep_hierarchy *) module {name}(\n"
                f"  input wire [{w-1}:0] u, input wire [{w-1}:0] v, input wire cin,\n"
                f"  output wire [{w-1}:0] s\n);\n"
                f"  assign s = u + v + {cin_ext_nc};\nendmodule\n"
            )
        return (
            f"(* keep_hierarchy *) module {name}(\n"
            f"  input wire [{w-1}:0] u, input wire [{w-1}:0] v,\n"
            f"  output wire [{w-1}:0] s\n);\n"
            f"  assign s = u + v;\nendmodule\n"
        )
    if has_cin:
        return (
            f"(* keep_hierarchy *) module {name}(\n"
            f"  input wire [{w-1}:0] u, input wire [{w-1}:0] v, input wire cin,\n"
            f"  output wire [{w-1}:0] s, output wire cout\n);\n"
            f"  assign {{cout, s}} = {{1'b0, u}} + {{1'b0, v}} + {{{w}'b0, cin}};\nendmodule\n"
        )
    return (
        f"(* keep_hierarchy *) module {name}(\n"
        f"  input wire [{w-1}:0] u, input wire [{w-1}:0] v,\n"
        f"  output wire [{w-1}:0] s, output wire cout\n);\n"
        f"  assign {{cout, s}} = {{1'b0, u}} + {{1'b0, v}};\nendmodule\n"
    )


def emit_chain_adder_verilog(
    inst_prefix: str,
    u_expr: str,
    v_expr: str,
    w: int,
    slice_w: int = 4,
    drop_top_carry: bool = False,
) -> tuple[list[str], list[tuple[str, int, int, bool, bool]], str]:
    lines: list[str] = []
    out_wire = f"{inst_prefix}_sum"
    out_hi = w - 1 if drop_top_carry else w
    lines.append(f"  (* keep *) wire [{out_hi}:0] {out_wire};")
    meta: list[tuple[str, int, int, bool, bool]] = []
    off = 0
    idx = 0
    prev_c = None
    while off < w:
        sw = min(slice_w, w - off)
        is_last = (off + sw >= w)
        has_cout = not (drop_top_carry and is_last)
        sp = f"{inst_prefix}_s{idx}"
        has_cin = prev_c is not None
        lines.append(f"  (* keep *) wire [{sw-1}:0] {sp}_s;")
        if has_cout:
            lines.append(f"  (* keep *) wire {sp}_c;")
        mod = f"add_{sw}_{'c' if has_cin else '0'}{'' if has_cout else '_nc'}"
        ports = [f".u({u_expr}[{off+sw-1}:{off}])", f".v({v_expr}[{off+sw-1}:{off}])"]
        if has_cin:
            ports.append(f".cin({prev_c})")
        ports.append(f".s({sp}_s)")
        if has_cout:
            ports.append(f".cout({sp}_c)")
        lines.append(f"  {mod} u_{sp}({', '.join(ports)});")
        lines.append(f"  assign {out_wire}[{off+sw-1}:{off}] = {sp}_s;")
        meta.append((sp, off, sw, has_cin, has_cout))
        prev_c = f"{sp}_c" if has_cout else None
        off += sw
        idx += 1
    if not drop_top_carry:
        lines.append(f"  assign {out_wire}[{w}] = {prev_c};")
    return lines, meta, out_wire


def emit_mul19_verilog(out_dir: Path) -> tuple[Path, Path, dict[str, Any]]:
    """Generate both structural cone-verifiable `mul19.v` (4x4 limbs of 5,5,5,4 bits -> max cone k=10!)
    and flat reference `mul19_flat.v` (`assign p = a * b;`)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    mods: list[str] = []
    for wa, wb in ((5, 5), (5, 4), (4, 5), (4, 4)):
        mods.append(_emit_limb_mul_module(f"mul_{wa}x{wb}", wa, wb))
    needed_adds: set[tuple[int, bool, bool]] = set()

    body: list[str] = [
        "module mul19(input wire [18:0] a, input wire [18:0] b, output wire [37:0] p);",
        "  wire [4:0] a0 = a[4:0];",
        "  wire [4:0] a1 = a[9:5];",
        "  wire [4:0] a2 = a[14:10];",
        "  wire [3:0] a3 = a[18:15];",
        "  wire [4:0] b0 = b[4:0];",
        "  wire [4:0] b1 = b[9:5];",
        "  wire [4:0] b2 = b[14:10];",
        "  wire [3:0] b3 = b[18:15];",
    ]
    limbs = [(0, 5, 0), (1, 5, 5), (2, 5, 10), (3, 4, 15)]
    pp_info: dict[str, tuple[int, int, int, int]] = {}
    for i, wa, _ in limbs:
        for j, wb, _ in limbs:
            wo = wa + wb
            nm = f"pp{i}{j}"
            pp_info[nm] = (i, j, wa, wb)
            body.append(f"  (* keep *) wire [{wo-1}:0] {nm};")
            body.append(f"  mul_{wa}x{wb} u_{nm}(.a(a{i}), .b(b{j}), .p({nm}));")

    adders_meta: dict[str, dict[str, Any]] = {}

    def add_pair(name: str, u_name: str, v_name: str, w: int, drop_top_carry: bool = False) -> str:
        lines, meta, out_w = emit_chain_adder_verilog(
            name, u_name, v_name, w, slice_w=4, drop_top_carry=drop_top_carry
        )
        for _sp, _off, sw, hc, hco in meta:
            needed_adds.add((sw, hc, hco))
        body.extend(lines)
        adders_meta[name] = {
            "u": u_name, "v": v_name, "w": w, "out": out_w,
            "slices": meta, "drop_top_carry": drop_top_carry,
        }
        return out_w

    # Diagonals d1..d5 (all 4-bit slices, k <= 9!)
    d1 = add_pair("d1", "pp01", "pp10", 10)  # 11b
    d2a = add_pair("d2a", "pp02", "pp20", 10)  # 11b
    body.append("  wire [10:0] pp11_z = {1'b0, pp11};")
    d2 = add_pair("d2", d2a, "pp11_z", 11)  # 12b
    d3a = add_pair("d3a", "pp03", "pp30", 9)  # 10b
    d3b = add_pair("d3b", "pp12", "pp21", 10)  # 11b
    body.append(f"  wire [10:0] d3a_z = {{1'b0, {d3a}}};")
    d3 = add_pair("d3", "d3a_z", d3b, 11)  # 12b
    d4a = add_pair("d4a", "pp13", "pp31", 9)  # 10b
    d4 = add_pair("d4", d4a, "pp22", 10)  # 11b
    d5 = add_pair("d5", "pp23", "pp32", 9)  # 10b

    # Even diagonals (shifts 0, 10, 20, 30):
    body.append(f"  wire [10:0] ev20_v = {{9'b0, {d2}[11:10]}};")
    ev20 = add_pair("ev20", d4, "ev20_v", 11, drop_top_carry=True)  # 11b (max 1893 < 2048)
    body.append(f"  wire [7:0] ev30_v = {{7'b0, {ev20}[10]}};")
    ev30 = add_pair("ev30", "pp33", "ev30_v", 8, drop_top_carry=True)  # 8b (max 226 < 256)

    # Odd diagonals (shifts 5, 15, 25):
    body.append(f"  wire [11:0] od15_v = {{11'b0, {d1}[10]}};")
    od15 = add_pair("od15", d3, "od15_v", 12, drop_top_carry=True)  # 12b (max 2853 < 4096)
    body.append(f"  wire [9:0] od25_v = {{8'b0, {od15}[11:10]}};")
    od25 = add_pair("od25", d5, "od25_v", 10, drop_top_carry=True)  # 10b (max 932 < 1024)

    # Final sum: p[4:0] = pp00[4:0]; p[37:5] = ev[37:5] + od[37:5] (33b, drop_top_carry=True)
    body.append(f"  wire [32:0] fin_u = {{{ev30}[7:0], {ev20}[9:0], {d2}[9:0], pp00[9:5]}};")
    body.append(f"  wire [32:0] fin_v = {{3'b0, {od25}[9:0], {od15}[9:0], {d1}[9:0]}};")
    fin = add_pair("fin", "fin_u", "fin_v", 33, drop_top_carry=True)
    body.append(f"  assign p = {{{fin}[32:0], pp00[4:0]}};")
    body.append("endmodule\n")

    for sw, hc, hco in sorted(needed_adds):
        mods.append(_emit_add_slice_module(f"add_{sw}_{'c' if hc else '0'}{'' if hco else '_nc'}", sw, hc, hco))

    struct_v = out_dir / "mul19.v"
    struct_v.write_text("\n".join(mods) + "\n" + "\n".join(body))

    flat_v = out_dir / "mul19_flat.v"
    flat_v.write_text(
        "module mul19_flat(input wire [18:0] a, input wire [18:0] b, output wire [37:0] p);\n"
        "  assign p = a * b;\n"
        "endmodule\n"
    )
    return struct_v, flat_v, {"pp": pp_info, "adders": adders_meta}


def _lit_list_lean(lits: list[int]) -> str:
    return "[" + ", ".join(str(x) for x in lits) + "]"


def _clean_in_lits_and_add_spec(
    u_lits: list[int],
    v_lits: list[int],
    cin_lit: int | None,
    mod_bits: int | None = None,
) -> tuple[list[int], str, Any]:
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

    raw_lean = f"({term_lean(u_terms)}) + ({term_lean(v_terms)}) + ({single_lean(c_term)})"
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
        val = eval_terms(u_terms) + eval_terms(v_terms) + cb
        return (val % (1 << mod_bits)) if mod_bits is not None else val

    return clean_in, lean_expr, py_spec


def extract_and_prove_mul19(build_dir: Path, lib_path: Path = ac.DEFAULT_LIB_IHP) -> dict[str, Any]:
    """Full Wall 1 (M1) proof & PPA check for 19x19 multiplier (`2^38` operands) + 3 planted faults."""
    t0 = time.perf_counter()
    build_dir.mkdir(parents=True, exist_ok=True)
    struct_v, flat_v, meta = emit_mul19_verilog(build_dir)

    res_struct = ac.synthesize_to_flat_aig(struct_v, "mul19", build_dir, "mul19", lib_path=lib_path, flatten_synth=False)
    res_flat = ac.synthesize_to_flat_aig(flat_v, "mul19_flat", build_dir, "mul19_flat", lib_path=lib_path, flatten_synth=True)

    ext = ac.FlatAigConeExtractor(res_struct.aag_path, res_struct.aig_json_path, "mul19")
    aag = ext.aag
    assert aag.ni == 38 and aag.no == 38

    a_lits = [0] * 19
    b_lits = [0] * 19
    for idx, sym in aag.input_syms.items():
        if sym.startswith("a["):
            a_lits[int(sym[2:-1])] = aag.inputs[idx]
        elif sym.startswith("b["):
            b_lits[int(sym[2:-1])] = aag.inputs[idx]
    a_off = (a_lits[0] // 2) - 1
    b_off = (b_lits[0] // 2) - 1
    assert a_lits == [2 * (a_off + 1 + k) for k in range(19)]
    assert b_lits == [2 * (b_off + 1 + k) for k in range(19)]

    a_limbs = [a_lits[0:5], a_lits[5:10], a_lits[10:15], a_lits[15:19]]
    b_limbs = [b_lits[0:5], b_lits[5:10], b_lits[10:15], b_lits[15:19]]

    cones: list[ConeSpec] = []
    wire_lits: dict[str, list[int]] = {}

    for nm, (i, j, wa, wb) in meta["pp"].items():
        in_l = a_limbs[i] + b_limbs[j]
        out_l = ext.net_lits(nm)
        assert len(out_l) == wa + wb
        gvs = ext.extract_cone(in_l, out_l)
        mask_a = (1 << wa) - 1
        ext.verify_cone_python(in_l, out_l, gvs, lambda inp, ma=mask_a, sh=wa: (inp & ma) * (inp >> sh))
        lean_sp = f"(fun inp => (inp % {1 << wa}) * (inp / {1 << wa}))"
        cones.append(ConeSpec(nm, in_l, out_l, gvs, lean_sp, f"{wa}x{wb} limb mult {nm}"))
        wire_lits[nm] = out_l

    def resolve_bus(name: str) -> list[int]:
        if name in wire_lits:
            return wire_lits[name]
        if name == "pp11_z":
            return wire_lits["pp11"] + [0]
        if name == "d3a_z":
            return wire_lits["d3a_sum"] + [0]
        if name == "ev20_v":
            return wire_lits["d2_sum"][10:12] + [0] * 9
        if name == "ev30_v":
            return [wire_lits["ev20_sum"][10]] + [0] * 7
        if name == "od15_v":
            return [wire_lits["d1_sum"][10]] + [0] * 11
        if name == "od25_v":
            return wire_lits["od15_sum"][10:12] + [0] * 8
        if name == "fin_u":
            return wire_lits["pp00"][5:10] + wire_lits["d2_sum"][0:10] + wire_lits["ev20_sum"][0:10] + wire_lits["ev30_sum"][0:8]
        if name == "fin_v":
            return wire_lits["d1_sum"][0:10] + wire_lits["od15_sum"][0:10] + wire_lits["od25_sum"][0:10] + [0] * 3
        raise KeyError(name)

    adder_order = ["d1", "d2a", "d2", "d3a", "d3b", "d3", "d4a", "d4", "d5", "ev20", "ev30", "od15", "od25", "fin"]
    for aname in adder_order:
        ainfo = meta["adders"][aname]
        u_bus = resolve_bus(ainfo["u"])
        v_bus = resolve_bus(ainfo["v"])
        sum_lits: list[int] = []
        prev_cout_lit: int | None = None
        for sp, off, sw, has_cin, has_cout in ainfo["slices"]:
            u_sl = u_bus[off : off + sw]
            v_sl = v_bus[off : off + sw]
            cin_l = prev_cout_lit if has_cin else None
            s_out = ext.net_lits(f"{sp}_s")
            assert len(s_out) == sw
            if has_cout:
                c_out = ext.net_lits(f"{sp}_c")
                assert len(c_out) == 1
                out_l = s_out + c_out
                in_l, lean_sp, py_sp = _clean_in_lits_and_add_spec(u_sl, v_sl, cin_l)
            else:
                out_l = s_out
                in_l, lean_sp, py_sp = _clean_in_lits_and_add_spec(u_sl, v_sl, cin_l, mod_bits=sw)
            gvs = ext.extract_cone(in_l, out_l)
            ext.verify_cone_python(in_l, out_l, gvs, py_sp)
            cones.append(ConeSpec(sp, in_l, out_l, gvs, lean_sp, f"{sw}b adder slice {sp}"))
            sum_lits.extend(s_out)
            prev_cout_lit = c_out[0] if has_cout else None
        if not ainfo["drop_top_carry"]:
            assert prev_cout_lit is not None
            sum_lits.append(prev_cout_lit)
        wire_lits[ainfo["out"]] = sum_lits

    p_lits_expected = wire_lits["pp00"][0:5] + wire_lits["fin_sum"][0:33]
    assert all(aag.output_syms[k] == f"p[{k}]" for k in range(38))
    assert aag.outputs == p_lits_expected

    # Pre-encode wantSyms as explicit Nat code lists so Lean doesn't re-evaluate String.toList!
    def _codes_lit(s: str) -> str:
        return "[" + ", ".join(str(ord(ch)) for ch in s) + "]"

    want_syms_lines = [
        f"  {_codes_lit(f'i{idx} {sym}')}" for idx, sym in sorted(aag.input_syms.items())
    ] + [
        f"  {_codes_lit(f'o{idx} {sym}')}" for idx, sym in sorted(aag.output_syms.items())
    ]

    lean_lines: list[str] = [
        "import AigCore",
        "",
        "/-! # Wall 1 (M1) Proof: Flat Technology-Mapped 19x19 Multiplier (`2^38` Operands)",
        "Proves `circuit aagMul19 (a + b * 2^19) = a * b` for ALL `2^38 = 274,877,906,944` operand pairs",
        "directly on the single flat IHP SG13G2 standard-cell `.aag` file using ONLY",
        "`[propext, Classical.choice, Quot.sound]`.",
        "-/",
        "",
        "namespace VerifiedMathHW.Mul19",
        "open VerifiedMathHW",
        "",
        'def aagMul19 : String := include_str "mul19.aag"',
        "",
        "def wantSymsMul19 : List (List Nat) := [",
        ",\n".join(want_syms_lines),
        "]",
        "",
        f"def wantOutsMul19 : List Nat := {_lit_list_lean(aag.outputs)}",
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
        "def mul19Cones : List (List Nat × List Nat × List Nat × (Nat → Nat)) := [",
        f"  {cone_tuples}",
        "]",
        "",
        "set_option maxHeartbeats 0 in",
        "theorem checkMul19Cones : checkCircuitCones dep aagMul19 38 38 wantSymsMul19 wantOutsMul19 mul19Cones = true := by",
        "  decide +kernel",
        "",
        "private lemma word_lit_const0 (s : Nat → Bool) (hs0 : s 0 = false) :",
        "    litB s 0 = false := by simp [litB, hs0]",
        "",
        "private lemma word_zero_lits (s : Nat → Bool) (hs0 : s 0 = false) (n : Nat) :",
        "    word ((List.replicate n 0).map (litB s)) = 0 := by",
        "  induction n with",
        "  | zero => rfl",
        "  | succ n ih => rw [List.replicate_succ, List.map_cons, word, word_lit_const0 s hs0, ih]; rfl",
        "",
        "private lemma word_singleton (b : Bool) : word [b] = bif b then 1 else 0 := by",
        "  simp [word]",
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
        "private lemma word_map_append (s : Nat → Bool) (l1 l2 : List Nat) :",
        "    word ((l1 ++ l2).map (litB s)) = word (l1.map (litB s)) + 2 ^ l1.length * word (l2.map (litB s)) := by",
        "  rw [List.map_append, word_append, List.length_map]",
        "",
    ])

    for wname, wlits in wire_lits.items():
        lean_lines.append(f"def bus_{wname} : List Nat := {_lit_list_lean(wlits)}")
    lean_lines.append("")

    x_expr = "a + b * 2 ^ 19" if a_off == 0 else "b + a * 2 ^ 19"
    lean_lines.extend([
        "set_option maxHeartbeats 0 in",
        "/-- **Wall 1 (M1) Theorem (`2^38 = 274,877,906,944` operand pairs):**",
        "    The flat IHP SG13G2 mapped `mul19.aag` netlist computes `a * b` for ALL `a, b < 2^19`! -/",
        f"theorem mul19_sound (a b : Nat) (ha : a < 2 ^ 19) (hb : b < 2 ^ 19) :",
        f"    circuit aagMul19 ({x_expr}) = a * b := by",
        f"  obtain ⟨c, ho, hni, houts, hcirc, hcones⟩ :=",
        f"    checkCircuitCones_sound dep aagMul19 38 38 wantSymsMul19 wantOutsMul19 mul19Cones checkMul19Cones",
        f"  set x := {x_expr}",
        f"  set s := c.wireVal x",
        f"  have hs0 : s 0 = false := wireVal_zero c ho x",
        f"  set a0 := a % 32; set a1 := (a / 32) % 32; set a2 := (a / 1024) % 32; set a3 := a / 32768",
        f"  set b0 := b % 32; set b1 := (b / 32) % 32; set b2 := (b / 1024) % 32; set b3 := b / 32768",
        f"  have ha0_lt : a0 < 32 := by omega",
        f"  have ha1_lt : a1 < 32 := by omega",
        f"  have ha2_lt : a2 < 32 := by omega",
        f"  have ha3_lt : a3 < 16 := by omega",
        f"  have hb0_lt : b0 < 32 := by omega",
        f"  have hb1_lt : b1 < 32 := by omega",
        f"  have hb2_lt : b2 < 32 := by omega",
        f"  have hb3_lt : b3 < 16 := by omega",
        f"  have ha0 : word ((inputLits {a_off} 5).map (litB s)) = a0 := by rw [word_inputLits c ho {a_off} 5 x (by omega)]; omega",
        f"  have ha1 : word ((inputLits {a_off+5} 5).map (litB s)) = a1 := by rw [word_inputLits c ho {a_off+5} 5 x (by omega)]; omega",
        f"  have ha2 : word ((inputLits {a_off+10} 5).map (litB s)) = a2 := by rw [word_inputLits c ho {a_off+10} 5 x (by omega)]; omega",
        f"  have ha3 : word ((inputLits {a_off+15} 4).map (litB s)) = a3 := by rw [word_inputLits c ho {a_off+15} 4 x (by omega)]; omega",
        f"  have hb0 : word ((inputLits {b_off} 5).map (litB s)) = b0 := by rw [word_inputLits c ho {b_off} 5 x (by omega)]; omega",
        f"  have hb1 : word ((inputLits {b_off+5} 5).map (litB s)) = b1 := by rw [word_inputLits c ho {b_off+5} 5 x (by omega)]; omega",
        f"  have hb2 : word ((inputLits {b_off+10} 5).map (litB s)) = b2 := by rw [word_inputLits c ho {b_off+10} 5 x (by omega)]; omega",
        f"  have hb3 : word ((inputLits {b_off+15} 4).map (litB s)) = b3 := by rw [word_inputLits c ho {b_off+15} 4 x (by omega)]; omega",
    ])

    for idx_c in range(len(cones)):
        lean_lines.append(
            f"  have hc{idx_c} : word (c{idx_c}_out.map (litB s)) = c{idx_c}_spec (word (c{idx_c}_in.map (litB s))) :="
        )
        lean_lines.append(
            f"    hcones c{idx_c}_in c{idx_c}_out c{idx_c}_gvs c{idx_c}_spec (List.mem_of_getElem? (i := {idx_c}) rfl) x"
        )

    a_vars = ["a0", "a1", "a2", "a3"]
    b_vars = ["b0", "b1", "b2", "b3"]
    a_hs = ["ha0", "ha1", "ha2", "ha3"]
    b_hs = ["hb0", "hb1", "hb2", "hb3"]
    a_offs = [a_off, a_off + 5, a_off + 10, a_off + 15]
    b_offs = [b_off, b_off + 5, b_off + 10, b_off + 15]

    for idx_c in range(16):
        cn = cones[idx_c]
        i, j, wa, wb = meta["pp"][cn.name]
        pow_a = 1 << wa
        lean_lines.extend([
            f"  have h_{cn.name} : word (bus_{cn.name}.map (litB s)) = {a_vars[i]} * {b_vars[j]} := by",
            f"    have hin_eq : c{idx_c}_in = inputLits {a_offs[i]} {wa} ++ inputLits {b_offs[j]} {wb} := by decide",
            f"    have hout_eq : c{idx_c}_out = bus_{cn.name} := by decide",
            f"    rw [hout_eq, hin_eq, word_map_append, {a_hs[i]}, {b_hs[j]}] at hc{idx_c}",
            f"    have hlen_a : (inputLits {a_offs[i]} {wa}).length = {wa} := rfl",
            f"    rw [hlen_a] at hc{idx_c}",
            f"    simp only [c{idx_c}_spec] at hc{idx_c}",
            f"    rw [hc{idx_c}]",
            f"    have h1 : ({a_vars[i]} + {pow_a} * {b_vars[j]}) % {pow_a} = {a_vars[i]} := by omega",
            f"    have h2 : ({a_vars[i]} + {pow_a} * {b_vars[j]}) / {pow_a} = {b_vars[j]} := by omega",
            f"    change ({a_vars[i]} + {pow_a} * {b_vars[j]}) % {pow_a} * (({a_vars[i]} + {pow_a} * {b_vars[j]}) / {pow_a}) = _",
            f"    rw [h1, h2]",
        ])

    cone_idx_by_name = {cn.name: idx for idx, cn in enumerate(cones)}

    def emit_adder_proof(aname: str, u_expr_lean: str, v_expr_lean: str, bound_tactic: list[str] | None = None) -> None:
        ainfo = meta["adders"][aname]
        u_bus = resolve_bus(ainfo["u"])
        v_bus = resolve_bus(ainfo["v"])
        out_bus_name = ainfo["out"]
        drop_c = ainfo["drop_top_carry"]
        lean_lines.append(
            f"  have h_{out_bus_name} : word (bus_{out_bus_name}.map (litB s)) = ({u_expr_lean}) + ({v_expr_lean}) := by"
        )
        slice_h_names = []
        prev_cout_lit = None
        for si, (sp, off, sw, has_cin, has_cout) in enumerate(ainfo["slices"]):
            cidx = cone_idx_by_name[sp]
            u_sl = u_bus[off : off + sw]
            v_sl = v_bus[off : off + sw]
            cin_l = prev_cout_lit if has_cin else None
            cin_term = f"(bif litB s {cin_l} then 1 else 0)" if cin_l is not None else "0"
            rhs_sum = f"word (({_lit_list_lean(u_sl)}).map (litB s)) + word (({_lit_list_lean(v_sl)}).map (litB s)) + {cin_term}"
            rhs_expr = rhs_sum if has_cout else f"({rhs_sum}) % {1 << sw}"
            lean_lines.extend([
                f"    have hs_{si} : word (c{cidx}_out.map (litB s)) = {rhs_expr} := by",
                f"      rw [hc{cidx}]",
                f"      clear hc0 hc1 hc2 hc3 hc4 hc5 hc6 hc7 hc8 hc9 hc10 hc11 hc12 hc13 hc14 hc15 hc16 hc17 hc18 hc19 hc20 hc21 hc22 hc23 hc24 hc25 hc26 hc27 hc28 hc29 hc30 hc31 hc32 hc33 hc34 hc35 hc36 hc37 hc38 hc39 hc40 hc41 hc42 hc43 hc44 hc45 hc46 hc47 hc48 hc49 hc50 hc51 hc52 hc53 hc54 hc55 hc56 hc57 hc58 hc59 hc60 hc61 hc62 hcones hcirc ho hni houts",
                f"      simp only [c{cidx}_spec, word_bit_div_mod]",
                f"      simp only [c{cidx}_in, List.map, List.getD, "
                f"List.getElem?_cons_zero, List.getElem?_cons_succ, Option.getD_some, word, word_lit_const0 s hs0, cond_false, cond_true]",
                f"      try omega",
            ])
            slice_h_names.append((si, cidx, off, sw, has_cout, u_sl, v_sl))
            prev_cout_lit = ext.net_lits(f"{sp}_c")[0] if has_cout else None

        out_parts = [f"({_lit_list_lean(wire_lits[out_bus_name][off:off+sw])})" for _, _, off, sw, _, _, _ in slice_h_names]
        if not drop_c:
            out_parts.append(f"[{wire_lits[out_bus_name][-1]}]")
        u_parts = [f"({_lit_list_lean(u_sl)})" for _, _, _, _, _, u_sl, _ in slice_h_names]
        v_parts = [f"({_lit_list_lean(v_sl)})" for _, _, _, _, _, _, v_sl in slice_h_names]
        lean_lines.append(f"    have h_o_eq : bus_{out_bus_name} = {' ++ '.join(out_parts)} := by decide")
        lean_lines.append(f"    have h_u_eq : {_lit_list_lean(u_bus)} = {' ++ '.join(u_parts)} := by decide")
        lean_lines.append(f"    have h_v_eq : {_lit_list_lean(v_bus)} = {' ++ '.join(v_parts)} := by decide")
        for si, cidx, off, sw, has_cout, _, _ in slice_h_names:
            if has_cout:
                c_out_lit = ext.net_lits(f"{ainfo['slices'][si][0]}_c")[0]
                lean_lines.append(
                    f"    have hco_{si} : c{cidx}_out = {_lit_list_lean(wire_lits[out_bus_name][off:off+sw])} ++ [{c_out_lit}] := by decide"
                )
                lean_lines.append(f"    rw [hco_{si}, word_map_append] at hs_{si}")
                lean_lines.append(f"    have hco_{si}_l : ({_lit_list_lean(wire_lits[out_bus_name][off:off+sw])} : List Nat).length = {sw} := rfl")
                lean_lines.append(f"    rw [hco_{si}_l] at hs_{si}")
                lean_lines.append(f"    simp only [List.map_singleton, word_singleton] at hs_{si}")
            else:
                lean_lines.append(
                    f"    have hco_{si} : c{cidx}_out = {_lit_list_lean(wire_lits[out_bus_name][off:off+sw])} := by decide"
                )
                lean_lines.append(f"    rw [hco_{si}] at hs_{si}")

        def emit_operand_val(var_h: str, bus_name: str, bus_lits: list[int], expr_lean: str) -> None:
            lean_lines.append(f"    have {var_h} : word (({_lit_list_lean(bus_lits)}).map (litB s)) = {expr_lean} := by")
            if bus_name in wire_lits:
                lean_lines.append(f"      exact h_{bus_name}")
            elif bus_name in ("pp11_z", "d3a_z"):
                src_b = "pp11" if bus_name == "pp11_z" else "d3a_sum"
                lean_lines.append(f"      have hz : {_lit_list_lean(bus_lits)} = bus_{src_b} ++ [0] := by decide")
                lean_lines.append(f"      rw [hz, word_map_append, h_{src_b}]; simp [word, word_lit_const0 s hs0]")
            elif bus_name == "ev20_v":
                lo_l, hi_l = wire_lits["d2_sum"][0:10], wire_lits["d2_sum"][10:12]
                lean_lines.append(f"      have hz : {_lit_list_lean(bus_lits)} = ({_lit_list_lean(hi_l)}) ++ List.replicate 9 0 := by decide")
                lean_lines.append(f"      have hsp : bus_d2_sum = ({_lit_list_lean(lo_l)}) ++ ({_lit_list_lean(hi_l)}) := by decide")
                lean_lines.append(f"      rw [hz, word_map_append, word_zero_lits s hs0 9]; simp only [Nat.mul_zero, Nat.add_zero]")
                lean_lines.append(f"      rw [hsp, word_map_append] at h_d2_sum")
                lean_lines.append(f"      have hlt := word_lt (({_lit_list_lean(lo_l)}).map (litB s))")
                lean_lines.append(f"      simp only [List.length_map, List.length_cons, List.length_nil] at h_d2_sum hlt; omega")
            elif bus_name == "ev30_v":
                lo_l, hi_l = wire_lits["ev20_sum"][0:10], [wire_lits["ev20_sum"][10]]
                lean_lines.append(f"      have hz : {_lit_list_lean(bus_lits)} = ({_lit_list_lean(hi_l)}) ++ List.replicate 7 0 := by decide")
                lean_lines.append(f"      have hsp : bus_ev20_sum = ({_lit_list_lean(lo_l)}) ++ ({_lit_list_lean(hi_l)}) := by decide")
                lean_lines.append(f"      rw [hz, word_map_append, word_zero_lits s hs0 7]; simp only [Nat.mul_zero, Nat.add_zero]")
                lean_lines.append(f"      rw [hsp, word_map_append] at h_ev20_sum")
                lean_lines.append(f"      have hlt := word_lt (({_lit_list_lean(lo_l)}).map (litB s))")
                lean_lines.append(f"      simp only [List.length_map, List.length_cons, List.length_nil] at h_ev20_sum hlt; omega")
            elif bus_name == "od15_v":
                lo_l, hi_l = wire_lits["d1_sum"][0:10], [wire_lits["d1_sum"][10]]
                lean_lines.append(f"      have hz : {_lit_list_lean(bus_lits)} = ({_lit_list_lean(hi_l)}) ++ List.replicate 11 0 := by decide")
                lean_lines.append(f"      have hsp : bus_d1_sum = ({_lit_list_lean(lo_l)}) ++ ({_lit_list_lean(hi_l)}) := by decide")
                lean_lines.append(f"      rw [hz, word_map_append, word_zero_lits s hs0 11]; simp only [Nat.mul_zero, Nat.add_zero]")
                lean_lines.append(f"      rw [hsp, word_map_append] at h_d1_sum")
                lean_lines.append(f"      have hlt := word_lt (({_lit_list_lean(lo_l)}).map (litB s))")
                lean_lines.append(f"      simp only [List.length_map, List.length_cons, List.length_nil] at h_d1_sum hlt; omega")
            elif bus_name == "od25_v":
                lo_l, hi_l = wire_lits["od15_sum"][0:10], wire_lits["od15_sum"][10:12]
                lean_lines.append(f"      have hz : {_lit_list_lean(bus_lits)} = ({_lit_list_lean(hi_l)}) ++ List.replicate 8 0 := by decide")
                lean_lines.append(f"      have hsp : bus_od15_sum = ({_lit_list_lean(lo_l)}) ++ ({_lit_list_lean(hi_l)}) := by decide")
                lean_lines.append(f"      rw [hz, word_map_append, word_zero_lits s hs0 8]; simp only [Nat.mul_zero, Nat.add_zero]")
                lean_lines.append(f"      rw [hsp, word_map_append] at h_od15_sum")
                lean_lines.append(f"      have hlt := word_lt (({_lit_list_lean(lo_l)}).map (litB s))")
                lean_lines.append(f"      simp only [List.length_map, List.length_cons, List.length_nil] at h_od15_sum hlt; omega")
            elif bus_name == "fin_u":
                lean_lines.append(
                    f"      have hfu : {_lit_list_lean(bus_lits)} = ({_lit_list_lean(wire_lits['pp00'][5:10])}) ++ "
                    f"({_lit_list_lean(wire_lits['d2_sum'][0:10])}) ++ ({_lit_list_lean(wire_lits['ev20_sum'][0:10])}) ++ bus_ev30_sum := by decide"
                )
                lean_lines.append(f"      have hp00s : bus_pp00 = ({_lit_list_lean(wire_lits['pp00'][0:5])}) ++ ({_lit_list_lean(wire_lits['pp00'][5:10])}) := by decide")
                lean_lines.append(f"      have hd2s : bus_d2_sum = ({_lit_list_lean(wire_lits['d2_sum'][0:10])}) ++ ({_lit_list_lean(wire_lits['d2_sum'][10:12])}) := by decide")
                lean_lines.append(f"      have hev20s : bus_ev20_sum = ({_lit_list_lean(wire_lits['ev20_sum'][0:10])}) ++ [{wire_lits['ev20_sum'][10]}] := by decide")
                lean_lines.append(f"      rw [hp00s, word_map_append] at h_pp00")
                lean_lines.append(f"      rw [hd2s, word_map_append] at h_d2_sum")
                lean_lines.append(f"      rw [hev20s, word_map_append] at h_ev20_sum")
                lean_lines.append(f"      have hlt1 := word_lt (({_lit_list_lean(wire_lits['pp00'][0:5])}).map (litB s))")
                lean_lines.append(f"      have hlt2 := word_lt (({_lit_list_lean(wire_lits['d2_sum'][0:10])}).map (litB s))")
                lean_lines.append(f"      have hlt3 := word_lt (({_lit_list_lean(wire_lits['ev20_sum'][0:10])}).map (litB s))")
                lean_lines.append(f"      rw [hfu, word_map_append, word_map_append, word_map_append, h_ev30_sum]")
                lean_lines.append(f"      simp only [List.length_append, List.length_map, List.length_cons, List.length_nil] at h_pp00 h_d2_sum h_ev20_sum hlt1 hlt2 hlt3 ⊢")
                lean_lines.append(f"      clear hc0 hc1 hc2 hc3 hc4 hc5 hc6 hc7 hc8 hc9 hc10 hc11 hc12 hc13 hc14 hc15 hc16 hc17 hc18 hc19 hc20 hc21 hc22 hc23 hc24 hc25 hc26 hc27 hc28 hc29 hc30 hc31 hc32 hc33 hc34 hc35 hc36 hc37 hc38 hc39 hc40 hc41 hc42 hc43 hc44 hc45 hc46 hc47 hc48 hc49 hc50 hc51 hc52 hc53 hc54 hc55 hc56 hc57 hc58 hc59 hc60 hc61 hc62 hcones hcirc ho hni houts")
                lean_lines.append(f"      omega")
            elif bus_name == "fin_v":
                lean_lines.append(
                    f"      have hfv : {_lit_list_lean(bus_lits)} = ({_lit_list_lean(wire_lits['d1_sum'][0:10])}) ++ "
                    f"({_lit_list_lean(wire_lits['od15_sum'][0:10])}) ++ bus_od25_sum ++ List.replicate 3 0 := by decide"
                )
                lean_lines.append(f"      have hd1s : bus_d1_sum = ({_lit_list_lean(wire_lits['d1_sum'][0:10])}) ++ [{wire_lits['d1_sum'][10]}] := by decide")
                lean_lines.append(f"      have hod15s : bus_od15_sum = ({_lit_list_lean(wire_lits['od15_sum'][0:10])}) ++ ({_lit_list_lean(wire_lits['od15_sum'][10:12])}) := by decide")
                lean_lines.append(f"      rw [hd1s, word_map_append] at h_d1_sum")
                lean_lines.append(f"      rw [hod15s, word_map_append] at h_od15_sum")
                lean_lines.append(f"      have hlt1 := word_lt (({_lit_list_lean(wire_lits['d1_sum'][0:10])}).map (litB s))")
                lean_lines.append(f"      have hlt2 := word_lt (({_lit_list_lean(wire_lits['od15_sum'][0:10])}).map (litB s))")
                lean_lines.append(f"      rw [hfv, word_map_append, word_map_append, word_map_append, word_zero_lits s hs0 3, h_od25_sum]")
                lean_lines.append(f"      simp only [List.length_append, List.length_map, List.length_cons, List.length_nil, Nat.mul_zero, Nat.add_zero] at h_d1_sum h_od15_sum hlt1 hlt2 ⊢")
                lean_lines.append(f"      clear hc0 hc1 hc2 hc3 hc4 hc5 hc6 hc7 hc8 hc9 hc10 hc11 hc12 hc13 hc14 hc15 hc16 hc17 hc18 hc19 hc20 hc21 hc22 hc23 hc24 hc25 hc26 hc27 hc28 hc29 hc30 hc31 hc32 hc33 hc34 hc35 hc36 hc37 hc38 hc39 hc40 hc41 hc42 hc43 hc44 hc45 hc46 hc47 hc48 hc49 hc50 hc51 hc52 hc53 hc54 hc55 hc56 hc57 hc58 hc59 hc60 hc61 hc62 hcones hcirc ho hni houts")
                lean_lines.append(f"      omega")

        emit_operand_val("h_u_val", ainfo["u"], u_bus, u_expr_lean)
        emit_operand_val("h_v_val", ainfo["v"], v_bus, v_expr_lean)
        if bound_tactic:
            lean_lines.extend(bound_tactic)
        lean_lines.append(f"    rw [h_o_eq]; rw [h_u_eq] at h_u_val; rw [h_v_eq] at h_v_val")
        lean_lines.append(f"    repeat rw [word_map_append]")
        lean_lines.append(f"    repeat rw [word_map_append] at h_u_val")
        lean_lines.append(f"    repeat rw [word_map_append] at h_v_val")
        hs_list = " ".join(f"hs_{si}" for si, *_ in slice_h_names)
        lean_lines.append(f"    clear hc0 hc1 hc2 hc3 hc4 hc5 hc6 hc7 hc8 hc9 hc10 hc11 hc12 hc13 hc14 hc15 hc16 hc17 hc18 hc19 hc20 hc21 hc22 hc23 hc24 hc25 hc26 hc27 hc28 hc29 hc30 hc31 hc32 hc33 hc34 hc35 hc36 hc37 hc38 hc39 hc40 hc41 hc42 hc43 hc44 hc45 hc46 hc47 hc48 hc49 hc50 hc51 hc52 hc53 hc54 hc55 hc56 hc57 hc58 hc59 hc60 hc61 hc62 hcones hcirc ho hni houts")
        lean_lines.append(f"    simp only [List.length_append, List.length_cons, List.length_nil, List.map_singleton, word_singleton] at {hs_list} h_u_val h_v_val ⊢")
        lean_lines.append(f"    omega")

    D1 = "a0 * b1 + a1 * b0"
    D2 = "(a0 * b2 + a2 * b0) + a1 * b1"
    D3 = "(a0 * b3 + a3 * b0) + (a1 * b2 + a2 * b1)"
    D4 = "(a1 * b3 + a3 * b1) + a2 * b2"
    D5 = "a2 * b3 + a3 * b2"
    EV20 = f"({D4}) + ({D2}) / 1024"
    EV30 = f"a3 * b3 + ({EV20}) / 1024"
    OD15 = f"({D3}) + ({D1}) / 1024"
    OD25 = f"({D5}) + ({OD15}) / 1024"

    emit_adder_proof("d1", "a0 * b1", "a1 * b0")
    emit_adder_proof("d2a", "a0 * b2", "a2 * b0")
    emit_adder_proof("d2", "a0 * b2 + a2 * b0", "a1 * b1")
    emit_adder_proof("d3a", "a0 * b3", "a3 * b0")
    emit_adder_proof("d3b", "a1 * b2", "a2 * b1")
    emit_adder_proof("d3", "a0 * b3 + a3 * b0", "a1 * b2 + a2 * b1")
    emit_adder_proof("d4a", "a1 * b3", "a3 * b1")
    emit_adder_proof("d4", "a1 * b3 + a3 * b1", "a2 * b2")
    emit_adder_proof("d5", "a2 * b3", "a3 * b2")
    emit_adder_proof(
        "ev20", D4, f"({D2}) / 1024",
        bound_tactic=[
            f"    have h_lt : ({D4}) + ({D2}) / 1024 < 2048 := by",
            "      have := Nat.mul_lt_mul'' ha0_lt hb2_lt; have := Nat.mul_lt_mul'' ha2_lt hb0_lt",
            "      have := Nat.mul_lt_mul'' ha1_lt hb1_lt; have := Nat.mul_lt_mul'' ha1_lt hb3_lt",
            "      have := Nat.mul_lt_mul'' ha3_lt hb1_lt; have := Nat.mul_lt_mul'' ha2_lt hb2_lt",
            "      omega",
        ],
    )
    emit_adder_proof(
        "ev30", "a3 * b3", f"({EV20}) / 1024",
        bound_tactic=[
            f"    have h_lt : a3 * b3 + ({EV20}) / 1024 < 256 := by",
            "      have := Nat.mul_le_mul (by omega : a3 ≤ 15) (by omega : b3 ≤ 15)",
            "      have := Nat.mul_le_mul (by omega : a0 ≤ 31) (by omega : b2 ≤ 31)",
            "      have := Nat.mul_le_mul (by omega : a2 ≤ 31) (by omega : b0 ≤ 31)",
            "      have := Nat.mul_le_mul (by omega : a1 ≤ 31) (by omega : b1 ≤ 31)",
            "      have := Nat.mul_le_mul (by omega : a1 ≤ 31) (by omega : b3 ≤ 15)",
            "      have := Nat.mul_le_mul (by omega : a3 ≤ 15) (by omega : b1 ≤ 31)",
            "      have := Nat.mul_le_mul (by omega : a2 ≤ 31) (by omega : b2 ≤ 31)",
            "      omega",
        ],
    )
    emit_adder_proof(
        "od15", D3, f"({D1}) / 1024",
        bound_tactic=[
            f"    have h_lt : ({D3}) + ({D1}) / 1024 < 4096 := by",
            "      have := Nat.mul_le_mul (by omega : a0 ≤ 31) (by omega : b1 ≤ 31)",
            "      have := Nat.mul_le_mul (by omega : a1 ≤ 31) (by omega : b0 ≤ 31)",
            "      have := Nat.mul_le_mul (by omega : a0 ≤ 31) (by omega : b3 ≤ 15)",
            "      have := Nat.mul_le_mul (by omega : a3 ≤ 15) (by omega : b0 ≤ 31)",
            "      have := Nat.mul_le_mul (by omega : a1 ≤ 31) (by omega : b2 ≤ 31)",
            "      have := Nat.mul_le_mul (by omega : a2 ≤ 31) (by omega : b1 ≤ 31)",
            "      omega",
        ],
    )
    emit_adder_proof(
        "od25", D5, f"({OD15}) / 1024",
        bound_tactic=[
            f"    have h_lt : ({D5}) + ({OD15}) / 1024 < 1024 := by",
            "      have := Nat.mul_le_mul (by omega : a0 ≤ 31) (by omega : b1 ≤ 31)",
            "      have := Nat.mul_le_mul (by omega : a1 ≤ 31) (by omega : b0 ≤ 31)",
            "      have := Nat.mul_le_mul (by omega : a0 ≤ 31) (by omega : b3 ≤ 15)",
            "      have := Nat.mul_le_mul (by omega : a3 ≤ 15) (by omega : b0 ≤ 31)",
            "      have := Nat.mul_le_mul (by omega : a1 ≤ 31) (by omega : b2 ≤ 31)",
            "      have := Nat.mul_le_mul (by omega : a2 ≤ 31) (by omega : b1 ≤ 31)",
            "      have := Nat.mul_le_mul (by omega : a2 ≤ 31) (by omega : b3 ≤ 15)",
            "      have := Nat.mul_le_mul (by omega : a3 ≤ 15) (by omega : b2 ≤ 31)",
            "      omega",
        ],
    )

    FIN_U = f"(a0 * b0) / 32 + 32 * ({D2}) + 32768 * ({D4}) + 33554432 * (a3 * b3)"
    FIN_V = f"({D1}) + 1024 * ({D3}) + 1048576 * ({D5})"
    emit_adder_proof(
        "fin", FIN_U, FIN_V,
        bound_tactic=[
            f"    have h_fin_lt : ({FIN_U}) + ({FIN_V}) < 2 ^ 33 := by",
            "      have hda : a = a0 + 32 * a1 + 1024 * a2 + 32768 * a3 := by omega",
            "      have hdb : b = b0 + 32 * b1 + 1024 * b2 + 32768 * b3 := by omega",
            "      have hab : a * b < 2 ^ 38 := by",
            "        have := Nat.mul_lt_mul'' ha hb; exact this",
            "      have hid : a * b = a0 * b0 + 32 * (a0 * b1 + a1 * b0) + 1024 * ((a0 * b2 + a2 * b0) + a1 * b1)",
            "        + 32768 * ((a0 * b3 + a3 * b0) + (a1 * b2 + a2 * b1)) + 1048576 * ((a1 * b3 + a3 * b1) + a2 * b2)",
            "        + 33554432 * (a2 * b3 + a3 * b2) + 1073741824 * (a3 * b3) := by",
            "        calc a * b = (a0 + 32 * a1 + 1024 * a2 + 32768 * a3) * (b0 + 32 * b1 + 1024 * b2 + 32768 * b3) := by rw [hda, hdb]",
            "          _ = _ := by ring",
            "      omega",
        ],
    )

    lean_lines.extend([
        f"  rw [hcirc]",
        f"  change word (wantOutsMul19.map (litB s)) = _",
        f"  have hwo : wantOutsMul19 = ({_lit_list_lean(wire_lits['pp00'][0:5])}) ++ bus_fin_sum := by decide",
        f"  have hp00s : bus_pp00 = ({_lit_list_lean(wire_lits['pp00'][0:5])}) ++ ({_lit_list_lean(wire_lits['pp00'][5:10])}) := by decide",
        f"  rw [hp00s, word_map_append] at h_pp00",
        f"  have hlt_lo := word_lt (({_lit_list_lean(wire_lits['pp00'][0:5])}).map (litB s))",
        f"  rw [hwo, word_map_append, h_fin_sum]",
        f"  clear hc0 hc1 hc2 hc3 hc4 hc5 hc6 hc7 hc8 hc9 hc10 hc11 hc12 hc13 hc14 hc15 hc16 hc17 hc18 hc19 hc20 hc21 hc22 hc23 hc24 hc25 hc26 hc27 hc28 hc29 hc30 hc31 hc32 hc33 hc34 hc35 hc36 hc37 hc38 hc39 hc40 hc41 hc42 hc43 hc44 hc45 hc46 hc47 hc48 hc49 hc50 hc51 hc52 hc53 hc54 hc55 hc56 hc57 hc58 hc59 hc60 hc61 hc62 hcones hcirc ho hni houts",
        f"  simp only [List.length_map, List.length_cons, List.length_nil] at h_pp00 hlt_lo ⊢",
        f"  have hda : a = a0 + 32 * a1 + 1024 * a2 + 32768 * a3 := by omega",
        f"  have hdb : b = b0 + 32 * b1 + 1024 * b2 + 32768 * b3 := by omega",
        f"  have hid : a * b = a0 * b0 + 32 * (a0 * b1 + a1 * b0) + 1024 * ((a0 * b2 + a2 * b0) + a1 * b1)",
        f"    + 32768 * ((a0 * b3 + a3 * b0) + (a1 * b2 + a2 * b1)) + 1048576 * ((a1 * b3 + a3 * b1) + a2 * b2)",
        f"    + 33554432 * (a2 * b3 + a3 * b2) + 1073741824 * (a3 * b3) := by",
        f"    calc a * b = (a0 + 32 * a1 + 1024 * a2 + 32768 * a3) * (b0 + 32 * b1 + 1024 * b2 + 32768 * b3) := by rw [hda, hdb]",
        f"      _ = _ := by ring",
        f"  omega",
        "",
        "end VerifiedMathHW.Mul19",
        "",
        "#print axioms VerifiedMathHW.Mul19.mul19_sound",
        "",
    ])

    proof_lean = build_dir / "Mul19Proof.lean"
    proof_lean.write_text("\n".join(lean_lines))

    # 3 planted gate-level faults
    aag_lines = res_struct.aag_path.read_text().splitlines()
    hdr_m, hdr_i, hdr_l, hdr_o, hdr_a = aag.m, aag.ni, aag.nl, aag.no, aag.na
    bad1 = list(aag_lines)
    tv = cones[0].gate_vars[len(cones[0].gate_vars) // 2]
    ri = 1 + hdr_i + hdr_o + (tv - hdr_i - 1)
    ga, gb, gc = (int(z) for z in bad1[ri].split())
    bad1[ri] = f"{ga} {gb ^ 1} {gc}"
    (build_dir / "mul19_bad_gate.aag").write_text("\n".join(bad1) + "\n")

    bad2 = list(aag_lines)
    ss = 1 + hdr_i + hdr_o + hdr_a
    p0 = next(k for k in range(ss, len(bad2)) if bad2[k].startswith("i0 "))
    p1 = next(k for k in range(ss, len(bad2)) if bad2[k].startswith("i1 "))
    bad2[p0], bad2[p1] = f"i0 {bad2[p1].split(' ',1)[1]}", f"i1 {bad2[p0].split(' ',1)[1]}"
    (build_dir / "mul19_bad_port.aag").write_text("\n".join(bad2) + "\n")

    bad3 = list(aag_lines)
    bad3[1 + hdr_i + 17] = str(int(bad3[1 + hdr_i + 17]) ^ 1)
    (build_dir / "mul19_bad_out.aag").write_text("\n".join(bad3) + "\n")

    neg_lean = build_dir / "NegMul19.lean"
    neg_lean.write_text("\n".join([
        "import Mul19Proof",
        "namespace VerifiedMathHW.Mul19.Neg",
        "open VerifiedMathHW VerifiedMathHW.Mul19",
        'def aagBadGate : String := include_str "mul19_bad_gate.aag"',
        'def aagBadPort : String := include_str "mul19_bad_port.aag"',
        'def aagBadOut  : String := include_str "mul19_bad_out.aag"',
        "set_option maxHeartbeats 0 in",
        "theorem bad_gate_rejected : checkCircuitCones dep aagBadGate 38 38 wantSymsMul19 wantOutsMul19 mul19Cones = false := by decide +kernel",
        "set_option maxHeartbeats 0 in",
        "theorem bad_port_rejected : checkCircuitCones dep aagBadPort 38 38 wantSymsMul19 wantOutsMul19 mul19Cones = false := by decide +kernel",
        "set_option maxHeartbeats 0 in",
        "theorem bad_out_rejected  : checkCircuitCones dep aagBadOut  38 38 wantSymsMul19 wantOutsMul19 mul19Cones = false := by decide +kernel",
        "end VerifiedMathHW.Mul19.Neg",
        "#print axioms VerifiedMathHW.Mul19.Neg.bad_gate_rejected",
        "#print axioms VerifiedMathHW.Mul19.Neg.bad_port_rejected",
        "#print axioms VerifiedMathHW.Mul19.Neg.bad_out_rejected",
        "",
    ]))

    lean_bin, toolchain = ac.find_lean()
    env = ac.lean_env(build_dir)
    aig_core_src = Path(__file__).resolve().parent / "lean/AigCore.lean"
    if not (build_dir / "AigCore.olean").is_file():
        subprocess.run([lean_bin, "-o", str(build_dir / "AigCore.olean"), str(aig_core_src)],
                       cwd=aig_core_src.parent, env=env, check=True)

    t1 = time.perf_counter()
    p_mul = subprocess.run(
        [lean_bin, "-o", str(build_dir / "Mul19Proof.olean"), str(proof_lean)],
        cwd=build_dir, env=env, capture_output=True, text=True, check=False,
    )
    t_mul_s = time.perf_counter() - t1
    if p_mul.returncode != 0:
        raise RuntimeError(f"Mul19Proof.lean FAILED ({t_mul_s:.2f}s):\n{p_mul.stdout}\n{p_mul.stderr}")

    t2 = time.perf_counter()
    p_neg = subprocess.run(
        [lean_bin, "-o", str(build_dir / "NegMul19.olean"), str(neg_lean)],
        cwd=build_dir, env=env, capture_output=True, text=True, check=False,
    )
    t_neg_s = time.perf_counter() - t2
    if p_neg.returncode != 0:
        raise RuntimeError(f"NegMul19.lean FAILED ({t_neg_s:.2f}s):\n{p_neg.stdout}\n{p_neg.stderr}")

    return {
        "status": "PASS",
        "lean_toolchain": toolchain,
        "operand_space": "2^38 = 274,877,906,944",
        "num_cones": len(cones),
        "max_cone_inputs": max(len(c.in_lits) for c in cones),
        "total_cone_gates": sum(len(c.gate_vars) for c in cones),
        "mul19_struct": {
            "cells": res_struct.num_cells,
            "area_um2": round(res_struct.chip_area_um2, 2),
            "delay_ns": res_struct.longest_path_ns,
            "aig_ands": res_struct.aig_header[4],
        },
        "mul19_flat": {
            "cells": res_flat.num_cells,
            "area_um2": round(res_flat.chip_area_um2, 2),
            "delay_ns": res_flat.longest_path_ns,
            "aig_ands": res_flat.aig_header[4],
        },
        "area_ratio_struct_vs_flat": round(res_struct.chip_area_um2 / max(res_flat.chip_area_um2, 1e-9), 4),
        "lean_mul19_seconds": round(t_mul_s, 2),
        "lean_neg_3faults_seconds": round(t_neg_s, 2),
        "mul19_axioms": p_mul.stdout.strip(),
        "neg_axioms": p_neg.stdout.strip(),
        "total_elapsed_s": round(time.perf_counter() - t0, 2),
    }


if __name__ == "__main__":
    bd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/dev/shm/vmh_m1_mul19")
    print(json.dumps(extract_and_prove_mul19(bd), indent=2))
