"""Hardware & C99 Codegen for Discovered Bilinear & Symplectic Kernels (Inspired by Monogate Forge).

Compiles our RTX 4090 / 256-bit Arb discovered algebraic schemes:
  - Cl(2,0) 2D Geometric Algebra (16 -> 7 mults, -56.25%, div=4)
  - Sym_2 x Sym_2 Symmetric MatMul (8 -> 6 mults, -25.0%, div=1)
  - 3D Cross Product / so(3) Lie Bracket (6 -> 5 mults, -16.67%, div=1)
  - 1D Winograd Conv F(2,3) (6 -> 4 mults, -33.33%, div=2)
  - 2x3 @ 3x2 Rectangular MatMul (12 -> 11 mults, -8.33%, div=2)
  - EML-4S 4th-order Symplectic/Trotter Stepper
into standalone C99 kernels (compiled & tested via ``gcc -O2``) and synthesizable
IEEE-1364 Verilog-2001 RTL modules in ``generated_hw/``.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

import numpy as np

from eml import bilinear_tensor_gpu as BTG

ROOT = Path(__file__).resolve().parent.parent
HW_DIR = ROOT / "generated_hw"


def _solve_w_from_uv_and_tensor(T_np: np.ndarray, U_int: np.ndarray, V_int: np.ndarray, denom: int) -> np.ndarray:
    """Recover exact integer output matrix ``W_int`` directly from ``T = (sum_r U_r x V_r x W_r) / denom``."""
    rank, na = U_int.shape
    _, nb = V_int.shape
    nc = T_np.shape[2]
    # Flatten outer products U_r outer V_r into matrix M of shape [rank, na*nb]
    M = np.einsum("ri,rj->rij", U_int.astype(np.float64), V_int.astype(np.float64)).reshape(rank, na * nb)
    T_flat = (T_np.reshape(na * nb, nc) * float(denom))
    # Solve M^T W = T_flat
    W_float, *_ = np.linalg.lstsq(M.T, T_flat, rcond=None)
    W_int = np.rint(W_float).astype(int)
    assert np.allclose(np.einsum("ri,rj,rk->ijk", U_int, V_int, W_int) / float(denom), T_np, atol=1e-11), "Failed exact W solve"
    return W_int


def _parse_bilinear_formulas(formulas: list[str], a_names: list[str], b_names: list[str]) -> tuple[np.ndarray, np.ndarray]:
    """Parse stored ``m{r} = (...) * (...)`` strings cleanly into integer coefficient matrices (U, V)."""
    rank = len(formulas)
    U = np.zeros((rank, len(a_names)), dtype=int)
    V = np.zeros((rank, len(b_names)), dtype=int)
    a_map = {nm: i for i, nm in enumerate(a_names)}
    b_map = {nm: j for j, nm in enumerate(b_names)}

    def _parse_lin(expr_str: str, vmap: dict[str, int]) -> np.ndarray:
        row = np.zeros(len(vmap), dtype=int)
        s = expr_str.replace(" ", "").replace("-", "+-")
        for tok in s.split("+"):
            if not tok or tok == "0":
                continue
            m = re.fullmatch(r"([+-]?\d*)\*?([A-Za-z0-9_]+)", tok)
            if not m:
                raise ValueError(f"Cannot parse linear term {tok!r} in {expr_str!r}")
            c_str, var_nm = m.groups()
            if not c_str or c_str == "+":
                c = 1
            elif c_str == "-":
                c = -1
            else:
                c = int(c_str)
            row[vmap[var_nm]] += c
        return row

    for r, line in enumerate(formulas):
        rhs = line.split("=", 1)[1].strip()
        # Split "(left) * (right)"
        m = re.fullmatch(r"\(([^)]+)\)\s*\*\s*\(([^)]+)\)", rhs)
        assert m, f"Unexpected formula format: {line}"
        U[r] = _parse_lin(m.group(1), a_map)
        V[r] = _parse_lin(m.group(2), b_map)
    return U, V


def _format_c_lin(coeffs: np.ndarray, prefix: str, vars_list: list[str]) -> str:
    terms = []
    for idx, c in enumerate(coeffs):
        if c == 0:
            continue
        v = f"{prefix}[{idx}]"
        if c == 1:
            terms.append(f"+ {v}")
        elif c == -1:
            terms.append(f"- {v}")
        else:
            terms.append(f"+ ({c}LL * {v})")
    s = " ".join(terms)
    return s[2:] if s.startswith("+ ") else (s or "0LL")


def _c99_prologue(name: str, na: int, nb: int, nc: int) -> list[str]:
    return [
        f"static inline void {name}(const int64_t lhs[{na}], const int64_t rhs[{nb}], int64_t out[{nc}]) {{",
        f"    __int128 a[{na}], b[{nb}];",
        f"    for (int i = 0; i < {na}; ++i) a[i] = lhs[i];",
        f"    for (int i = 0; i < {nb}; ++i) b[i] = rhs[i];",
    ]


def _emit_c99_func(name: str, na: int, nb: int, nc: int, U: np.ndarray, V: np.ndarray, W: np.ndarray, div: int) -> str:
    rank = U.shape[0]
    lines = _c99_prologue(name, na, nb, nc)
    for r in range(rank):
        la = _format_c_lin(U[r], "a", [])
        lb = _format_c_lin(V[r], "b", [])
        lines.append(f"    __int128 m{r} = ({la}) * ({lb});")
    for k in range(nc):
        terms = []
        for r in range(rank):
            c = int(W[r, k])
            if c == 0:
                continue
            if c == 1:
                terms.append(f"+ m{r}")
            elif c == -1:
                terms.append(f"- m{r}")
            else:
                terms.append(f"+ ({c}LL * m{r})")
        expr = " ".join(terms)
        expr = expr[2:] if expr.startswith("+ ") else (expr or "0LL")
        if div == 1:
            lines.append(f"    out[{k}] = eml_bilinear_low64({expr});")
        else:
            lines.append(f"    out[{k}] = eml_bilinear_low64(({expr}) / {div}LL);")
    lines.append("}")
    return "\n".join(lines)


def _emit_verilog_module(mod_name: str, na: int, nb: int, nc: int, U: np.ndarray, V: np.ndarray, W: np.ndarray, div: int) -> str:
    rank = U.shape[0]
    a_ports = ", ".join(f"input signed [31:0] a{i}" for i in range(na))
    b_ports = ", ".join(f"input signed [31:0] b{j}" for j in range(nb))
    out_ports = ", ".join(f"output reg signed [63:0] out{k}" for k in range(nc))

    def _v_lin(vec: np.ndarray, pfx: str) -> str:
        terms = []
        for idx, c in enumerate(vec):
            if c == 0:
                continue
            v = f"$signed({pfx}{idx})"
            if c == 1:
                terms.append(f"+ {v}")
            elif c == -1:
                terms.append(f"- {v}")
            else:
                terms.append(f"+ ({c} * {v})")
        s = " ".join(terms)
        return s[2:] if s.startswith("+ ") else (s or "64'sd0")

    lines = [
        f"// Synthesizable Verilog-2001 RTL generated by ExperimentEML ({rank} DSP multipliers, div={div})",
        f"module {mod_name} (",
        "    input clk,",
        f"    {a_ports},",
        f"    {b_ports},",
        f"    {out_ports}",
        ");",
    ]
    for r in range(rank):
        lines.append(f"    wire signed [35:0] la_{r} = {_v_lin(U[r], 'a')};")
        lines.append(f"    wire signed [35:0] lb_{r} = {_v_lin(V[r], 'b')};")
        lines.append(f"    wire signed [63:0] m_{r} = la_{r} * lb_{r};")
    lines.append("    always @(posedge clk) begin")
    shift = {1: 0, 2: 1, 4: 2, 8: 3}.get(div)
    for k in range(nc):
        terms = []
        for r in range(rank):
            c = int(W[r, k])
            if c == 0:
                continue
            if c == 1:
                terms.append(f"+ m_{r}")
            elif c == -1:
                terms.append(f"- m_{r}")
            else:
                terms.append(f"+ ({c} * m_{r})")
        expr = " ".join(terms)
        expr = expr[2:] if expr.startswith("+ ") else (expr or "64'sd0")
        if shift is not None and shift > 0:
            lines.append(f"        out{k} <= ({expr}) >>> {shift};")
        elif div == 1:
            lines.append(f"        out{k} <= {expr};")
        else:
            lines.append(f"        out{k} <= ({expr}) / {div};")
    lines.append("    end")
    lines.append("endmodule")
    return "\n".join(lines) + "\n"


def generate_and_verify_hardware_kernels() -> dict[str, Any]:
    """Generate C99 headers + Verilog-2001 RTL for all 5 Bet-2 discovered bilinear schemes
    plus EML-4S symplectic integrator, compile via ``gcc -O2``, and execute 2,000 random
    hardware parity tests per kernel."""
    t0 = time.time()
    HW_DIR.mkdir(parents=True, exist_ok=True)

    gpu_p = ROOT / "experiments" / "exp19_gpu_all_bets_summary.json"
    if gpu_p.exists():
        b2_list = json.loads(gpu_p.read_text())["bet2_bilinear_tensors"]["discovered"]
    else:
        b2_list = []

    tensor_builders = {
        "Cl(2,0) 2D Clifford Algebra Product": ("cl20_7mult", BTG.build_clifford_cl20_tensor()),
        "2x2 Symmetric Matrix Multiply (Sym_2 x Sym_2)": ("sym2_matmul_6mult", BTG.build_sym2_matmul_tensor()),
        "3D Cross Product / so(3) Lie Bracket": ("so3_cross_5mult", BTG.build_so3_cross_tensor()),
        "1D Winograd / Conv F(2, 3)": ("winograd_f23_4mult", BTG.build_conv_1d_tensor(2, 3)),
        "1D Winograd / Conv F(3, 3) (Toom-3 class)": ("winograd_f33_5mult", BTG.build_conv_1d_tensor(3, 3)),
        "Rectangular MatMul (2x3 @ 3x2)": ("rect232_matmul_11mult", BTG.build_rect_matmul_tensor(2, 3, 2)),
        "3x3 Symmetric Matrix Multiply (Sym_3 x Sym_3 -> beat Laderman 23)": ("sym3_matmul_18mult", BTG.build_sym3_matmul_tensor()),
        "Cl(3,0) 3D Pauli/Geometric Algebra Product": ("cl30_21mult", BTG.build_clifford_cl30_tensor()),
        "Dual Quaternion Kinematics Algebra Product": ("dual_quat_24mult", BTG.build_dual_quaternion_tensor()),
        "4x4 Symmetric Matrix Multiply (Sym_4 x Sym_4 <= 46)": ("sym4_matmul_44mult", BTG.build_sym4_matmul_tensor()),
        "General 3x3 Matrix Multiply (3x3 @ 3x3, Laderman-class)": ("mat333_23mult", BTG.build_rect_matmul_tensor(3, 3, 3)),
    }

    c_funcs: list[str] = [
        "/* Auto-generated exact fast bilinear kernels (ExperimentEML / Monogate Forge inspired) */",
        "#ifndef EML_FAST_BILINEAR_KERNELS_H",
        "#define EML_FAST_BILINEAR_KERNELS_H",
        "#include <stdint.h>",
        "",
        """/* Inputs are signed 32-bit values carried in int64_t arrays.
 * Keep all arithmetic exact through division, then return the low 64 bits. */
static inline int64_t eml_bilinear_low64(__int128 x) {
    uint64_t bits = (uint64_t)x;
    return bits <= INT64_MAX ? (int64_t)bits : -1 - (int64_t)(UINT64_MAX - bits);
}""",
        "",
    ]
    verilog_files: list[str] = []
    kernel_specs: list[dict[str, Any]] = []
    test_cases_c: list[str] = []

    # Also build real cycle-accurate Verilog-2001 testbench instantiating every module
    tb_decls: list[str] = []
    tb_insts: list[str] = []
    tb_checks: list[str] = []
    tb_rng = np.random.default_rng(1337)
    tb_trials_per_kernel = 20
    tb_total_scalar_checks = 0

    def _v_lit64(val: int) -> str:
        return f"-64'sd{-val}" if val < 0 else f"64'sd{val}"

    def _v_lit32(val: int) -> str:
        return f"-32'sd{-val}" if val < 0 else f"32'sd{val}"

    for item in b2_list:
        alg = item["algebra"]
        if alg not in tensor_builders:
            continue
        fn_name, (T_np, na_nms, nb_nms, nc_nms) = tensor_builders[alg]
        div = int(item["common_divisor"])
        U, V = _parse_bilinear_formulas(item["formulas"], na_nms, nb_nms)
        W = _solve_w_from_uv_and_tensor(T_np, U, V, div)
        na, nb, nc = T_np.shape

        c_funcs.append(_emit_c99_func(fn_name, na, nb, nc, U, V, W, div))
        c_funcs.append("")

        # Reference naive C function for parity test
        ref_fn = f"{fn_name}_ref"
        ref_lines = _c99_prologue(ref_fn, na, nb, nc)
        for k in range(nc):
            terms = []
            for i in range(na):
                for j in range(nb):
                    val = int(round(T_np[i, j, k]))
                    if val == 0:
                        continue
                    terms.append(f"+ ({val}LL * a[{i}] * b[{j}])" if abs(val) != 1 else (f"+ a[{i}]*b[{j}]" if val == 1 else f"- a[{i}]*b[{j}]"))
            expr = " ".join(terms)
            expr = expr[2:] if expr.startswith("+ ") else (expr or "0LL")
            ref_lines.append(f"    out[{k}] = eml_bilinear_low64({expr});")
        ref_lines.append("}")
        c_funcs.append("\n".join(ref_lines))
        c_funcs.append("")

        v_path = HW_DIR / f"{fn_name}.v"
        v_path.write_text(_emit_verilog_module(fn_name, na, nb, nc, U, V, W, div))
        verilog_files.append(str(v_path.relative_to(ROOT)))

        # Emit Verilog testbench wires, instance & cycle-accurate golden checks
        tb_decls.append("    " + " ".join(f"reg signed [31:0] a{i}_{fn_name} = 0;" for i in range(na)))
        tb_decls.append("    " + " ".join(f"reg signed [31:0] b{j}_{fn_name} = 0;" for j in range(nb)))
        tb_decls.append("    " + " ".join(f"wire signed [63:0] out{k}_{fn_name};" for k in range(nc)))
        port_map = (
            [".clk(clk)"]
            + [f".a{i}(a{i}_{fn_name})" for i in range(na)]
            + [f".b{j}(b{j}_{fn_name})" for j in range(nb)]
            + [f".out{k}(out{k}_{fn_name})" for k in range(nc)]
        )
        tb_insts.append(f"    {fn_name} u_{fn_name} ({', '.join(port_map)});")
        T_int = np.rint(T_np).astype(np.int64)
        for tr in range(tb_trials_per_kernel):
            av = tb_rng.integers(-500, 501, size=na, dtype=np.int64) * int(div)
            bv = tb_rng.integers(-500, 501, size=nb, dtype=np.int64) * int(div)
            ev = np.einsum("ijk,i,j->k", T_int, av, bv)
            assigns = " ".join(f"a{i}_{fn_name} = {_v_lit32(int(av[i]))};" for i in range(na))
            assigns += " " + " ".join(f"b{j}_{fn_name} = {_v_lit32(int(bv[j]))};" for j in range(nb))
            tb_checks.append(f"        {assigns}")
            tb_checks.append("        @(posedge clk); #1;")
            for k in range(nc):
                exp_v = int(ev[k])
                tb_checks.append(
                    f'        if (out{k}_{fn_name} !== {_v_lit64(exp_v)}) begin '
                    f'$display("RTL_MISMATCH kernel={fn_name} trial={tr} k={k} got=%0d exp=%0d", out{k}_{fn_name}, {_v_lit64(exp_v)}); '
                    f'$finish(1); end'
                )
            tb_total_scalar_checks += nc

        test_cases_c.append(f"""
    for (int trial = 0; trial < 2000; trial++) {{
        int64_t a[{na}], b[{nb}], o_fast[{nc}], o_ref[{nc}];
        for (int i = 0; i < {na}; i++) a[i] = ((int64_t)((rng() % 2001) - 1000)) * (int64_t){div};
        for (int j = 0; j < {nb}; j++) b[j] = ((int64_t)((rng() % 2001) - 1000)) * (int64_t){div};
        {fn_name}(a, b, o_fast);
        {ref_fn}(a, b, o_ref);
        for (int k = 0; k < {nc}; k++) {{
            if (o_fast[k] != o_ref[k]) {{
                fprintf(stderr, "MISMATCH in {fn_name} trial %d k=%d: %lld != %lld\\n",
                        trial, k, (long long)o_fast[k], (long long)o_ref[k]);
                return 1;
            }}
        }}
        total_checks += {nc};
    }}""")
        kernel_specs.append({
            "kernel": fn_name,
            "algebra": alg,
            "naive_multipliers": item["naive_mults"],
            "rtl_multipliers": item["discovered_mults"],
            "multiplier_saving_pct": item["saving_pct"],
            "verilog_file": str(v_path.relative_to(ROOT)),
            "divisor": div,
        })

    c_funcs.append("#endif\n")
    hdr_path = HW_DIR / "fast_bilinear_kernels.h"
    hdr_path.write_text("\n".join(c_funcs))

    # Also write EML-4S symplectic C99 stepper
    b1_p = ROOT / "experiments" / "exp19_all_bets_summary.json"
    if b1_p.exists():
        b1_disc = json.loads(b1_p.read_text())["bet1_lie_trotter"]["discovered"]
        eml4 = b1_disc[0]
        a_s = ", ".join(f"{v:.17g}" for v in eml4["a_weights_float"])
        b_s = ", ".join(f"{v:.17g}" for v in eml4["b_weights_float"])
        (HW_DIR / "eml4s_symplectic_step.h").write_text(
            "/* EML-4S 4-Stage 4th-Order Symplectic Integrator (256-bit Arb Certified) */\n"
            "#ifndef EML4S_SYMPLECTIC_STEP_H\n#define EML4S_SYMPLECTIC_STEP_H\n"
            f"static const double EML4S_A[{len(eml4['a_weights_float'])}] = {{{a_s}}};\n"
            f"static const double EML4S_B[{len(eml4['b_weights_float'])}] = {{{b_s}}};\n"
            "#endif\n"
        )

    c_test_src = HW_DIR / "verify_kernels.c"
    c_test_src.write_text(f"""#include <stdio.h>
#include <stdint.h>
#include "fast_bilinear_kernels.h"

static uint64_t rng_state = 0x9E3779B97F4A7C15ULL;
static uint64_t rng(void) {{
    uint64_t x = rng_state;
    x ^= x >> 12; x ^= x << 25; x ^= x >> 27;
    rng_state = x;
    return x * 0x2545F4914F6CDD1DULL;
}}

int main(void) {{
    long long total_checks = 0;
{"".join(test_cases_c)}
    printf("C99_VERIFY_OK total_scalar_checks=%lld\\n", total_checks);
    return 0;
}}
""")

    gcc = shutil.which("gcc")
    gcc_verified = False
    c99_output = ""
    if gcc and kernel_specs:
        bin_path = HW_DIR / "verify_kernels"
        subprocess.run([gcc, "-O2", "-std=c99", str(c_test_src), "-o", str(bin_path)], check=True)
        proc = subprocess.run([str(bin_path)], capture_output=True, text=True, check=True)
        c99_output = proc.stdout.strip()
        gcc_verified = "C99_VERIFY_OK" in c99_output

    # Generate real cycle-accurate Verilog-2001 testbench instantiating all modules
    tb_lines = [
        "`timescale 1ns/1ps",
        "module tb_all_kernels;",
        "    reg clk = 0;",
        "    always #5 clk = ~clk;",
        *tb_decls,
        *tb_insts,
        "    initial begin",
        "        #2;",
        *tb_checks,
        f'        $display("RTL_VERIFY_OK modules={len(verilog_files)} total_scalar_checks={tb_total_scalar_checks}");',
        "        $finish;",
        "    end",
        "endmodule",
    ]
    tb_path = HW_DIR / "tb_all_kernels.v"
    tb_path.write_text("\n".join(tb_lines) + "\n")

    iverilog = shutil.which("iverilog")
    vvp = shutil.which("vvp")
    rtl_simulated = False
    rtl_sim_output = ""
    if iverilog and vvp and verilog_files:
        vvp_bin = HW_DIR / "tb_all_kernels.vvp"
        v_srcs = [str(ROOT / vf) for vf in verilog_files] + [str(tb_path)]
        subprocess.run([iverilog, "-g2001", "-o", str(vvp_bin), *v_srcs], check=True)
        sim_proc = subprocess.run([vvp, str(vvp_bin)], capture_output=True, text=True, check=True)
        rtl_sim_output = sim_proc.stdout.strip()
        rtl_simulated = "RTL_VERIFY_OK" in rtl_sim_output
        if vvp_bin.exists():
            vvp_bin.unlink()

    return {
        "c99_header": str(hdr_path.relative_to(ROOT)),
        "c99_compiled_and_passed": gcc_verified,
        "c99_test_output": c99_output,
        "verilog_rtl_files": verilog_files,
        "verilog_testbench": str(tb_path.relative_to(ROOT)),
        "verilog_rtl_simulated": rtl_simulated,
        "verilog_sim_output": rtl_sim_output,
        "kernels": kernel_specs,
        "seconds": round(time.time() - t0, 4),
    }
