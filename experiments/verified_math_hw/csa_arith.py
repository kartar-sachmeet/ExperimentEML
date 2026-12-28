"""Reusable cone-verifiable (k <= 10) high-speed arithmetic primitives for CertiMath-HW KT-1.

Provides:
  1. Carry-Save Adders (`csa_1/2/3`, `ha_1/2/3`, `csa_invbc_1/2/3`, `csa_invb_1/2/3`)
     for O(log N)-depth Wallace/Dadda partial-product reduction with k <= 9 inputs per cone.
  2. Carry-Select + Group-Prefix Lookahead Adders (`add4_cin0/1`, `add4_cout1`, `add4_dual`,
     `cla2/3/4_grp`, `sel1/2/3/4`, `add1_c_nc`) for O(log W)-depth final addition with k <= 9.
  3. Structural Barrel Shifter (`sel4`/`sel3`/`sel2`/`sel1` mux stages, k <= 9).
  4. Zero-gate constant-aware CSA tree builder (`CsaNetBuilder`) that tracks static zero/one
     bits so no cone ever wastes gates on constant-0 upper bits, AND records exact cone
     metadata for automated Lean 4.19.0 proof generation.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


def emit_csa_primitives_verilog() -> str:
    """Emit all `(* keep_hierarchy *)` k <= 9 CSA, CLA/Carry-Select, and mux leaf modules."""
    lines: list[str] = [
        "// --- Reusable k <= 9 CSA, Carry-Select/CLA, and Mux primitives ---",
    ]
    # 1..3-bit Carry-Save Adders (parallel independent 1-bit full adders)
    for w in (1, 2, 3):
        rng = f"[{w-1}:0] " if w > 1 else ""
        lines.append(
            f"(* keep_hierarchy *) module csa_{w} ("
            f"input wire {rng}a, input wire {rng}b, input wire {rng}c, "
            f"output wire {rng}s, output wire {rng}cout);\n"
            f"  assign s = a ^ b ^ c;\n"
            f"  assign cout = (a & b) | (a & c) | (b & c);\n"
            f"endmodule"
        )
        lines.append(
            f"(* keep_hierarchy *) module ha_{w} ("
            f"input wire {rng}a, input wire {rng}b, "
            f"output wire {rng}s, output wire {rng}cout);\n"
            f"  assign s = a ^ b;\n"
            f"  assign cout = a & b;\n"
            f"endmodule"
        )
        lines.append(
            f"(* keep_hierarchy *) module csa_invbc_{w} ("
            f"input wire {rng}a, input wire {rng}b, input wire {rng}c, "
            f"output wire {rng}s, output wire {rng}cout);\n"
            f"  wire {rng}nb = ~b;\n"
            f"  wire {rng}nc = ~c;\n"
            f"  assign s = a ^ nb ^ nc;\n"
            f"  assign cout = (a & nb) | (a & nc) | (nb & nc);\n"
            f"endmodule"
        )
        lines.append(
            f"(* keep_hierarchy *) module csa_invb_{w} ("
            f"input wire {rng}a, input wire {rng}b, input wire {rng}c, "
            f"output wire {rng}s, output wire {rng}cout);\n"
            f"  wire {rng}nb = ~b;\n"
            f"  assign s = a ^ nb ^ c;\n"
            f"  assign cout = (a & nb) | (a & c) | (nb & c);\n"
            f"endmodule"
        )

    # 1-bit MSB sum-only cones (no dead carry-out wire at bit width-1!)
    lines.extend([
        "(* keep_hierarchy *) module xor3_1 (input wire a, input wire b, input wire c, output wire s); assign s = a ^ b ^ c; endmodule",
        "(* keep_hierarchy *) module xor2_1 (input wire a, input wire b, output wire s); assign s = a ^ b; endmodule",
    ])

    # Carry-Select / Prefix Lookahead building blocks (all k <= 9)
    for w in (1, 2, 3, 4):
        rng = f"[{w-1}:0] " if w > 1 else ""
        one = f"{w}'d1" if w > 1 else "1'b1"
        lines.append(
            f"(* keep_hierarchy *) module add{w}_cin0 ("
            f"input wire {rng}a, input wire {rng}b, "
            f"output wire {rng}s, output wire cout);\n"
            f"  assign {{cout, s}} = {{1'b0, a}} + {{1'b0, b}};\n"
            f"endmodule"
        )
        lines.append(
            f"(* keep_hierarchy *) module add{w}_cin1 ("
            f"input wire {rng}a, input wire {rng}b, "
            f"output wire {rng}s, output wire cout);\n"
            f"  assign {{cout, s}} = {{1'b0, a}} + {{1'b0, b}} + {{1'b0, {one}}};\n"
            f"endmodule"
        )
        lines.append(
            f"(* keep_hierarchy *) module add{w}_cout1 ("
            f"input wire {rng}a, input wire {rng}b, output wire cout);\n"
            f"  wire [{w}:0] r = {{1'b0, a}} + {{1'b0, b}} + {{1'b0, {one}}};\n"
            f"  assign cout = r[{w}];\n"
            f"endmodule"
        )
        lines.append(
            f"(* keep_hierarchy *) module add{w}_cout0 ("
            f"input wire {rng}a, input wire {rng}b, output wire cout);\n"
            f"  wire [{w}:0] r = {{1'b0, a}} + {{1'b0, b}};\n"
            f"  assign cout = r[{w}];\n"
            f"endmodule"
        )
        lines.append(
            f"(* keep_hierarchy *) module add{w}_dual ("
            f"input wire {rng}a, input wire {rng}b, "
            f"output wire {rng}s0, output wire c0, "
            f"output wire {rng}s1, output wire c1);\n"
            f"  assign {{c0, s0}} = {{1'b0, a}} + {{1'b0, b}};\n"
            f"  assign {{c1, s1}} = {{1'b0, a}} + {{1'b0, b}} + {{1'b0, {one}}};\n"
            f"endmodule"
        )
        lines.append(
            f"(* keep_hierarchy *) module add{w}_cout_dual ("
            f"input wire {rng}a, input wire {rng}b, "
            f"output wire c0, output wire c1);\n"
            f"  wire [{w}:0] r0 = {{1'b0, a}} + {{1'b0, b}};\n"
            f"  wire [{w}:0] r1 = {{1'b0, a}} + {{1'b0, b}} + {{1'b0, {one}}};\n"
            f"  assign c0 = r0[{w}];\n"
            f"  assign c1 = r1[{w}];\n"
            f"endmodule"
        )
        lines.append(
            f"(* keep_hierarchy *) module sel{w} ("
            f"input wire {rng}s0, input wire {rng}s1, input wire sel, "
            f"output wire {rng}y);\n"
            f"  assign y = sel ? s1 : s0;\n"
            f"endmodule"
        )
        lines.append(
            f"(* keep_hierarchy *) module add{w}_c_nc ("
            f"input wire {rng}a, input wire {rng}b, input wire cin, "
            f"output wire {rng}s);\n"
            f"  assign s = a + b + cin;\n"
            f"endmodule"
        )

    # Prefix carry lookahead group cones (g = 2, 3, 4 blocks; k = 2*g + 1 <= 9)
    for g in (2, 3, 4):
        body = []
        prev = "cin"
        for i in range(g):
            body.append(f"  wire b{i} = {prev} ? c1[{i}] : c0[{i}];")
            prev = f"b{i}"
        cat = ", ".join(f"b{i}" for i in range(g - 1, -1, -1))
        lines.append(
            f"(* keep_hierarchy *) module cla{g}_grp ("
            f"input wire [{g-1}:0] c0, input wire [{g-1}:0] c1, input wire cin, "
            f"output wire [{g-1}:0] bc);\n"
            + "\n".join(body) + "\n"
            f"  assign bc = {{{cat}}};\n"
            f"endmodule"
        )

    return "\n".join(lines) + "\n\n"


@dataclass
class CsaWord:
    """A Verilog wire expression with known width and exact bit-level constant mask.

    `non_zero_width`: all bits at index >= `non_zero_width` are statically 0.
    """
    name: str
    width: int
    non_zero_lo: int = 0
    non_zero_hi: int = -1  # exclusive; defaults to `width` if -1

    def __post_init__(self) -> None:
        if self.non_zero_hi < 0:
            self.non_zero_hi = self.width


def emit_csa_step(
    top: list[str],
    meta_csas: list[dict[str, Any]],
    step_name: str,
    wa: CsaWord,
    wb: CsaWord,
    wc: CsaWord,
    width: int,
    *,
    inv_bc: bool = False,
    inv_b: bool = False,
) -> tuple[CsaWord, CsaWord]:
    """Emit one 3-to-2 CSA level of `width` bits using 3-bit slices (`k <= 9`),
    skipping constant-0 upper/lower slices cleanly.

    Returns `(S_word, C2_word)` where `C2_word` is ALREADY shifted left by 1 bit (`{cout, 1'b0}`)
    or truncated to `width` bits when `inv_bc` (modulo `2^width` arithmetic!).
    """
    assert not (inv_bc and inv_b)
    slices: list[dict[str, Any]] = []
    s_parts: list[str] = []
    c_parts: list[str] = []

    off = 0
    si = 0
    # Lower bits `0 .. width-2` produce both `s` and `cout` (all live in `C2`!).
    # MSB bit `width-1` produces ONLY `s` (sum-only XOR; its carry-out is always dropped by mod 2^width!).
    lo_w = width - 1
    while off < lo_w:
        sw = min(3, lo_w - off)
        hi, lo = off + sw - 1, off
        a_act = (wa.non_zero_lo < off + sw) and (wa.non_zero_hi > off)
        b_act = (wb.non_zero_lo < off + sw) and (wb.non_zero_hi > off)
        c_act = (wc.non_zero_lo < off + sw) and (wc.non_zero_hi > off)

        def sl(w: CsaWord) -> str:
            return f"{w.name}[{hi}:{lo}]" if sw > 1 else f"{w.name}[{lo}]"

        sp = f"{step_name}_s{si}"
        rng = f"[{sw-1}:0] " if sw > 1 else ""

        if inv_bc:
            if not b_act and not c_act:
                s_parts.append(sl(wa) if a_act else f"{sw}'d0")
                c_parts.append(f"{sw}'d{(1<<sw)-1}")
                slices.append({
                    "kind": "invbc_const_all1", "off": off, "sw": sw, "a_act": a_act,
                })
            else:
                top.append(f"  wire {rng}{sp}_s, {sp}_c;")
                a_arg = sl(wa) if a_act else f"{sw}'d0"
                b_arg = sl(wb) if b_act else f"{sw}'d0"
                c_arg = sl(wc) if c_act else f"{sw}'d0"
                top.append(f"  csa_invbc_{sw} u_{sp} (.a({a_arg}), .b({b_arg}), .c({c_arg}), .s({sp}_s), .cout({sp}_c));")
                s_parts.append(f"{sp}_s")
                c_parts.append(f"{sp}_c")
                slices.append({
                    "kind": "csa_invbc", "name": sp, "off": off, "sw": sw,
                    "a_act": a_act, "b_act": b_act, "c_act": c_act,
                })
        elif inv_b:
            top.append(f"  wire {rng}{sp}_s, {sp}_c;")
            a_arg = sl(wa) if a_act else f"{sw}'d0"
            b_arg = sl(wb) if b_act else f"{sw}'d0"
            c_arg = sl(wc) if c_act else f"{sw}'d0"
            top.append(f"  csa_invb_{sw} u_{sp} (.a({a_arg}), .b({b_arg}), .c({c_arg}), .s({sp}_s), .cout({sp}_c));")
            s_parts.append(f"{sp}_s")
            c_parts.append(f"{sp}_c")
            slices.append({
                "kind": "csa_invb", "name": sp, "off": off, "sw": sw,
                "a_act": a_act, "b_act": b_act, "c_act": c_act,
            })
        else:
            active = [(lbl, w) for lbl, act, w in (("a", a_act, wa), ("b", b_act, wb), ("c", c_act, wc)) if act]
            if len(active) == 0:
                s_parts.append(f"{sw}'d0")
                c_parts.append(f"{sw}'d0")
                slices.append({"kind": "zero", "off": off, "sw": sw})
            elif len(active) == 1:
                lbl, w_only = active[0]
                s_parts.append(sl(w_only))
                c_parts.append(f"{sw}'d0")
                slices.append({"kind": "pass1", "which": lbl, "off": off, "sw": sw})
            elif len(active) == 2:
                (l0, w0), (l1, w1) = active
                top.append(f"  wire {rng}{sp}_s, {sp}_c;")
                top.append(f"  ha_{sw} u_{sp} (.a({sl(w0)}), .b({sl(w1)}), .s({sp}_s), .cout({sp}_c));")
                s_parts.append(f"{sp}_s")
                c_parts.append(f"{sp}_c")
                slices.append({"kind": "ha", "name": sp, "which": (l0, l1), "off": off, "sw": sw})
            else:
                top.append(f"  wire {rng}{sp}_s, {sp}_c;")
                top.append(f"  csa_{sw} u_{sp} (.a({sl(wa)}), .b({sl(wb)}), .c({sl(wc)}), .s({sp}_s), .cout({sp}_c));")
                s_parts.append(f"{sp}_s")
                c_parts.append(f"{sp}_c")
                slices.append({"kind": "csa", "name": sp, "off": off, "sw": sw})

        off += sw
        si += 1

    # MSB bit `width - 1`: sum-only (no dead carry-out!)
    msb = width - 1
    a_m = (wa.non_zero_lo <= msb) and (wa.non_zero_hi > msb)
    b_m = (wb.non_zero_lo <= msb) and (wb.non_zero_hi > msb)
    c_m = (wc.non_zero_lo <= msb) and (wc.non_zero_hi > msb)
    msb_sp = f"{step_name}_msb"
    # Note: for inv_bc, a ^ (~b) ^ (~c) == a ^ b ^ c (double inversion cancels in XOR!!)!
    active_m = [(lbl, w) for lbl, act, w in (("a", a_m, wa), ("b", b_m, wb), ("c", c_m, wc)) if act]
    if inv_b:
        # a ^ (~b) ^ c == ~(a ^ b ^ c) — not used in exp24, keep general if needed
        raise NotImplementedError("MSB inv_b not needed")
    if len(active_m) == 0:
        s_parts.append("1'b0")
        msb_info = {"kind": "zero", "off": msb, "sw": 1}
    elif len(active_m) == 1:
        lbl, w_only = active_m[0]
        s_parts.append(f"{w_only.name}[{msb}]")
        msb_info = {"kind": "pass1", "which": lbl, "off": msb, "sw": 1}
    elif len(active_m) == 2:
        (l0, w0), (l1, w1) = active_m
        top.append(f"  wire {msb_sp}_s;")
        top.append(f"  xor2_1 u_{msb_sp} (.a({w0.name}[{msb}]), .b({w1.name}[{msb}]), .s({msb_sp}_s));")
        s_parts.append(f"{msb_sp}_s")
        msb_info = {"kind": "xor2", "name": msb_sp, "which": (l0, l1), "off": msb, "sw": 1}
    else:
        top.append(f"  wire {msb_sp}_s;")
        top.append(f"  xor3_1 u_{msb_sp} (.a({wa.name}[{msb}]), .b({wb.name}[{msb}]), .c({wc.name}[{msb}]), .s({msb_sp}_s));")
        s_parts.append(f"{msb_sp}_s")
        msb_info = {"kind": "xor3", "name": msb_sp, "off": msb, "sw": 1}

    s_name = f"{step_name}_S"
    c_raw_name = f"{step_name}_Craw"
    c2_name = f"{step_name}_C2"
    top.append(f"  wire [{width-1}:0] {s_name} = {{{', '.join(reversed(s_parts))}}};")
    top.append(f"  wire [{lo_w-1}:0] {c_raw_name} = {{{', '.join(reversed(c_parts))}}};")
    if inv_bc:
        top.append(f"  wire [{width-1}:0] {c2_name} = {{{c_raw_name}, 1'b1}};")
    else:
        top.append(f"  wire [{width-1}:0] {c2_name} = {{{c_raw_name}, 1'b0}};")

    # Compute tight non-zero ranges
    if inv_bc or inv_b:
        s_lo, s_hi = 0, width
        c2_lo, c2_hi = 0, width
    else:
        act_los = [w.non_zero_lo for w in (wa, wb, wc) if w.non_zero_hi > w.non_zero_lo]
        act_his = [w.non_zero_hi for w in (wa, wb, wc) if w.non_zero_hi > w.non_zero_lo]
        s_lo = min(act_los) if act_los else width
        s_hi = min(width, max(act_his)) if act_his else 0
        c_act_offs = [s["off"] for s in slices if s["kind"] in ("ha", "csa")]
        c_act_ends = [s["off"] + s["sw"] for s in slices if s["kind"] in ("ha", "csa")]
        if c_act_offs:
            c2_lo = min(c_act_offs) + 1
            c2_hi = min(width, max(c_act_ends) + 1)
        else:
            c2_lo, c2_hi = width, 0

    meta_csas.append({
        "step_name": step_name,
        "a": wa.name, "b": wb.name, "c": wc.name,
        "s": s_name, "c_raw": c_raw_name, "c2": c2_name,
        "width": width, "inv_bc": inv_bc, "inv_b": inv_b,
        "slices": slices, "msb": msb_info,
    })
    return CsaWord(s_name, width, s_lo, s_hi), CsaWord(c2_name, width, c2_lo, c2_hi)


def emit_carry_select_adder(
    top: list[str],
    meta_adders: dict[str, Any],
    name: str,
    a_expr: str,
    b_expr: str,
    width: int,
    *,
    cin: int = 0,
    drop_lo_bits: int = 0,
    drop_top_carry: bool = True,
) -> str:
    """Emit a fast O(log W) Carry-Select + Group-Prefix Lookahead adder (`k <= 9` per cone!).

    Supports:
      - `cin` in {0, 1}
      - `drop_lo_bits` in {0, 4}: if 4, block 0 uses `add4_cout{0|1}` (drops dead sum[3:0]!).
      - `drop_top_carry`: if True, returns `width - drop_lo_bits` bits = `((a + b + cin) mod 2^width) >> drop_lo_bits`.
                          if False, returns `width + 1 - drop_lo_bits` bits = `(a + b + cin) >> drop_lo_bits`.
    """
    assert cin in (0, 1)
    assert drop_lo_bits in (0, 2, 4, 7, 8)
    assert width >= 5

    top.append(f"  wire [{width-1}:0] {name}_a = {a_expr};")
    top.append(f"  wire [{width-1}:0] {name}_b = {b_expr};")

    # Partition `width` bits:
    # - drop_lo_bits in (2, 4): Block 0 has width `drop_lo_bits` (cout-only).
    # - drop_lo_bits in (7, 8): Block 0 has width 4 (cout-only), Block 1 has width `drop_lo_bits - 4` (cout_dual, no sum!).
    blocks: list[tuple[int, int]] = []  # (off, sw)
    off = 0
    if drop_lo_bits in (2, 4):
        blocks.append((0, drop_lo_bits))
        off = drop_lo_bits
    elif drop_lo_bits in (7, 8):
        blocks.append((0, 4))
        blocks.append((4, drop_lo_bits - 4))
        off = drop_lo_bits
    while off < width:
        sw = min(4, width - off)
        blocks.append((off, sw))
        off += sw

    # Block 0: known cin -> direct add{sw}_cin{0|1} (or add{sw}_cout{0|1} if drop_lo_bits > 0)
    b0_off, b0_sw = blocks[0]
    b0_mod = f"add{b0_sw}_{'cout' if drop_lo_bits > 0 else 'cin'}{cin}"
    top.append(f"  wire {name}_bc1;")
    if drop_lo_bits == 0:
        top.append(f"  wire [{b0_sw-1}:0] {name}_b0_s;")
        top.append(f"  {b0_mod} u_{name}_b0 (.a({name}_a[{b0_sw-1}:0]), .b({name}_b[{b0_sw-1}:0]), .s({name}_b0_s), .cout({name}_bc1));")
    else:
        top.append(f"  {b0_mod} u_{name}_b0 (.a({name}_a[{b0_sw-1}:0]), .b({name}_b[{b0_sw-1}:0]), .cout({name}_bc1));")

    # Middle blocks 1 .. M-1: dual carry-select blocks!
    last_is_1b_nc = (drop_top_carry and blocks[-1][1] == 1 and len(blocks) >= 2)
    dual_end = len(blocks) - 1 if last_is_1b_nc else len(blocks)

    dual_blocks: list[dict[str, Any]] = []
    for bi in range(1, dual_end):
        boff, bsw = blocks[bi]
        bhi, blo = boff + bsw - 1, boff
        rng = f"[{bsw-1}:0] " if bsw > 1 else ""
        bn = f"{name}_b{bi}"
        a_sl = f"{name}_a[{bhi}:{blo}]" if bsw > 1 else f"{name}_a[{blo}]"
        b_sl = f"{name}_b[{bhi}:{blo}]" if bsw > 1 else f"{name}_b[{blo}]"
        cout_only = (drop_lo_bits in (7, 8) and bi == 1)
        if cout_only:
            top.append(f"  wire {bn}_c0, {bn}_c1;")
            top.append(f"  add{bsw}_cout_dual u_{bn} (.a({a_sl}), .b({b_sl}), .c0({bn}_c0), .c1({bn}_c1));")
        else:
            top.append(f"  wire {rng}{bn}_s0, {bn}_s1;")
            top.append(f"  wire {bn}_c0, {bn}_c1;")
            top.append(f"  add{bsw}_dual u_{bn} (.a({a_sl}), .b({b_sl}), .s0({bn}_s0), .c0({bn}_c0), .s1({bn}_s1), .c1({bn}_c1));")
        dual_blocks.append({"bi": bi, "off": boff, "sw": bsw, "bn": bn, "cout_only": cout_only})

    # Prefix CLA groups over dual blocks (group size up to 4 -> k <= 9!)
    # Note: we only need carry-outs for blocks 1..(dual_end-1) if drop_top_carry and not last_is_1b_nc ->
    # actually we only need bc_{bi} for bi = 1 .. len(blocks)-1 (and bc_{len} if not drop_top_carry)!
    n_needed_carries = (len(blocks) - 1) if drop_top_carry else len(blocks)
    # Block 0 already produced bc1 (carry into block 1). Remaining carries needed: bc2 .. bc_{n_needed_carries}.
    # These come from dual_blocks[0 .. n_needed_carries - 2]!
    n_cla_blocks = n_needed_carries - 1  # number of dual blocks whose c0/c1 feed CLA
    cla_groups: list[dict[str, Any]] = []
    cur_cin = f"{name}_bc1"
    idx = 0
    gi = 0
    while idx < n_cla_blocks:
        rem = n_cla_blocks - idx
        g = min(4, rem)
        # cla{g}_grp exists for g in (2, 3, 4); if g == 1, use sel1(c0, c1, cur_cin)
        gn = f"{name}_cla{gi}"
        sub_dbs = dual_blocks[idx : idx + g]
        if g == 1:
            db = sub_dbs[0]
            out_c = f"{name}_bc{db['bi'] + 1}"
            top.append(f"  wire {out_c};")
            top.append(f"  sel1 u_{gn} (.s0({db['bn']}_c0), .s1({db['bn']}_c1), .sel({cur_cin}), .y({out_c}));")
            cla_groups.append({
                "kind": "sel1", "name": gn, "cin": cur_cin,
                "blocks": [db["bi"]], "out_carries": [out_c],
            })
            cur_cin = out_c
        else:
            c0_cat = ", ".join(f"{db['bn']}_c0" for db in reversed(sub_dbs))
            c1_cat = ", ".join(f"{db['bn']}_c1" for db in reversed(sub_dbs))
            top.append(f"  wire [{g-1}:0] {gn}_bc;")
            top.append(f"  cla{g}_grp u_{gn} (.c0({{{c0_cat}}}), .c1({{{c1_cat}}}), .cin({cur_cin}), .bc({gn}_bc));")
            out_carries = []
            for j, db in enumerate(sub_dbs):
                oc = f"{name}_bc{db['bi'] + 1}"
                top.append(f"  wire {oc} = {gn}_bc[{j}];")
                out_carries.append(oc)
            cla_groups.append({
                "kind": f"cla{g}", "name": gn, "g": g, "cin": cur_cin,
                "blocks": [db["bi"] for db in sub_dbs], "out_carries": out_carries,
            })
            cur_cin = out_carries[-1]
        idx += g
        gi += 1

    # Mux-select all dual block sums IN PARALLEL!
    sel_parts: list[str] = []
    if drop_lo_bits == 0:
        sel_parts.append(f"{name}_b0_s")

    for db in dual_blocks:
        if db.get("cout_only"):
            continue
        bi, bsw, bn = db["bi"], db["sw"], db["bn"]
        rng = f"[{bsw-1}:0] " if bsw > 1 else ""
        top.append(f"  wire {rng}{bn}_s;")
        top.append(f"  sel{bsw} u_{bn}_sel (.s0({bn}_s0), .s1({bn}_s1), .sel({name}_bc{bi}), .y({bn}_s));")
        sel_parts.append(f"{bn}_s")

    last_1b_info = None
    if last_is_1b_nc:
        lbi = len(blocks) - 1
        loff, _ = blocks[lbi]
        ln = f"{name}_b{lbi}"
        top.append(f"  wire {ln}_s;")
        top.append(f"  add1_c_nc u_{ln} (.a({name}_a[{loff}]), .b({name}_b[{loff}]), .cin({name}_bc{lbi}), .s({ln}_s));")
        sel_parts.append(f"{ln}_s")
        last_1b_info = {"bi": lbi, "off": loff, "name": ln, "cin": f"{name}_bc{lbi}"}

    if not drop_top_carry:
        sel_parts.append(f"{name}_bc{len(blocks)}")

    out_w = (width if drop_top_carry else width + 1) - drop_lo_bits
    out_name = f"{name}_sum"
    top.append(f"  wire [{out_w-1}:0] {out_name} = {{{', '.join(reversed(sel_parts))}}};")

    meta_adders[name] = {
        "width": width,
        "out_w": out_w,
        "out": out_name,
        "cin": cin,
        "drop_lo_bits": drop_lo_bits,
        "drop_top_carry": drop_top_carry,
        "blocks": blocks,
        "b0_mod": b0_mod,
        "dual_blocks": dual_blocks,
        "cla_groups": cla_groups,
        "last_1b": last_1b_info,
    }
    return out_name
