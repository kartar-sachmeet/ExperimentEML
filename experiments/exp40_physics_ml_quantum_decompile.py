"""Exp 40: Unified EML-to-Human-Math Decompiler Showcase across ALL Algebras & Tracks.

Demonstrates Stage-2 Decompiler (`eml/decompiler.py`) + Physics/ML/Complex-i EML Circuits
(`eml/physics_ml_targets.py`) across:
  1. **HEAT TRANSFER EQUATION ALERT:** Exact pure-EML circuit for the 1D Heat Transfer Kernel
     `G(x, t) = exp(-x^2/(4*t)) / sqrt(4*pi*t)`, verified by exact PDE residual (`dG/dt = d^2G/dx^2`)
     and automatically recognized by `decompile_tree`!
  2. **Complex-i Euler / Trig / Hyperbolic Identities** built from Lean-certified `i_compact_tree`
     (`exp(i*x)`, `(cos x, sin x)` SO(2) rotor, `cos^2 + sin^2 = 1`, `cosh^2 - sinh^2 = 1`).
  3. **Transformer Neural Network Circuit in EML** (`Softmax_1`, `LogSumExp`, `SiLU`, `tanh`)
     automatically recognized as `"transformer_circuit"`!
  4. **Stage-2 Re-Simplification of Our Size 28-35 Lean-4-Proved Big Boys** (cleaning `-ln(1/x) -> ln(x)`!).
  5. **Non-Commuting Quantum, Quaternion & Lie-Trotter Decompilation** of our 2-hour RTX 4090
     harvest (`7-gate compressed Grover`, `3-qubit CCZ / Toffoli / Fredkin / QFT_3`,
     `95.02% Fixed-Point Grover L=100`, `SU(2)/SO(3)` Quaternion rotor, and 4th-order Yoshida Trotter).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import sys

import numpy as np

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from eml.canonical import deserialize
from eml.dag_macros import tree_to_dag_macro_tokens
from eml.decompiler import (
    check_heat_equation_pde,
    decompile_circuit,
    decompile_grover_schedule,
    decompile_quantum_unitary,
    decompile_quaternion_state,
    decompile_tree,
    decompile_trotter_formula,
)
from eml.physics_ml_targets import (
    cos_eml_tree,
    euler_exp_ix_tree,
    heat_gaussian_core_tree,
    heat_kernel_1d_tree,
    hyperbolic_identity_lhs_tree,
    pythagorean_trig_lhs_tree,
    sin_eml_tree,
    transformer_block_eml_outputs,
)
from eml.quantum_track3 import GATE2Q_TO_ID, PauliCircuit, PauliTerm, eval_2q_circuit
from eml.tree import internal_count


def main() -> None:
    report: dict = {}

    # ------------------------------------------------------------------ 1. HEAT TRANSFER EQUATION ALERT!
    print("=== [1/5] 1D HEAT TRANSFER EQUATION IN PURE EML ===", flush=True)
    hk = heat_kernel_1d_tree()
    pde = check_heat_equation_pde(hk, tol=1e-3)
    dhk = decompile_tree(hk, run_simplify=False)
    hcore = heat_gaussian_core_tree()
    dcore = decompile_tree(hcore, run_simplify=False)
    print(
        f"  ALERT: 1D Heat Transfer Kernel G(x, t) = exp(-x^2/(4*t)) / sqrt(4*pi*t)\n"
        f"    EML tree size = {dhk.size} gates ({dhk.dag_tokens} DAG tokens)\n"
        f"    Recognized    = {dhk.recognized_name} ({dhk.recognized_category})\n"
        f"    PDE Verified  = dG/dt = {pde['alpha']} * d^2G/dx^2 (rel_err={pde['rel_err']:.2e})\n"
        f"    Gaussian Core = {dcore.recognized_name} ({dcore.size} gates)",
        flush=True,
    )
    report["heat_transfer_equation"] = {
        "recognized_name": dhk.recognized_name,
        "latex": dhk.latex,
        "eml_gates": dhk.size,
        "dag_tokens": dhk.dag_tokens,
        "pde_check": pde,
    }

    # ------------------------------------------------------------------ 2. Complex-i Trig & Euler Circuits
    print("\n=== [2/5] COMPLEX-i EULER, TRIG & HYPERBOLIC CIRCUITS IN PURE EML ===", flush=True)
    de = decompile_tree(euler_exp_ix_tree(), run_simplify=False)
    dc_rot = decompile_circuit([cos_eml_tree(), sin_eml_tree()], names=["cos_x", "sin_x"])
    dp = decompile_tree(pythagorean_trig_lhs_tree(), run_simplify=False)
    dh = decompile_tree(hyperbolic_identity_lhs_tree(), run_simplify=False)
    print(f"  Euler U(1)      : {de.recognized_name} ({de.size} gates, {de.recognized_category})", flush=True)
    print(f"  SO(2) Rotor     : {dc_rot.circuit_kind} -> {dc_rot.summary}", flush=True)
    print(f"  cos^2 + sin^2   : recognized as `{dp.recognized_name}` ({dp.size} gates)", flush=True)
    print(f"  cosh^2 - sinh^2 : recognized as `{dh.recognized_name}` ({dh.size} gates)", flush=True)
    report["complex_i_trig"] = {
        "euler_u1": {"name": de.recognized_name, "gates": de.size},
        "so2_rotor": {"kind": dc_rot.circuit_kind, "summary": dc_rot.summary},
        "pythagorean_trig_equals": dp.recognized_name,
        "hyperbolic_identity_equals": dh.recognized_name,
    }

    # ------------------------------------------------------------------ 3. Transformer Block in Pure EML
    print("\n=== [3/5] TRANSFORMER CIRCUIT IN PURE EML ===", flush=True)
    tf_outs, tf_names = transformer_block_eml_outputs()
    dc_tf = decompile_circuit(tf_outs, names=tf_names)
    print(f"  Detected Kind : {dc_tf.circuit_kind}", flush=True)
    print(f"  Summary       : {dc_tf.summary}", flush=True)
    for c in dc_tf.components:
        print(f"    - {c['output']:16s}: {c['recognized']:18s} ({c['size']:2d} gates -> {c['dag_tokens']:2d} DAG toks) [{c['category']}]", flush=True)
    report["transformer_circuit"] = {
        "kind": dc_tf.circuit_kind,
        "summary": dc_tf.summary,
        "components": dc_tf.components,
    }

    # ------------------------------------------------------------------ 4. Stage-2 Cleanup of Size 28-35 Lean Big Boys
    print("\n=== [4/5] STAGE-2 SIMPLIFICATION OF SIZE 28-35 LEAN-4-PROVED BIG BOYS ===", flush=True)
    big_path = REPO / "laws" / "rules_big_dag_lean.json"
    cleaned_big = []
    if big_path.exists():
        recs = [r for r in json.loads(big_path.read_text()) if r["max_size"] >= 28]
        for r in sorted(recs, key=lambda x: -x["max_size"]):
            lhs = deserialize(bytes.fromhex(r["lhs_hex"]))
            d_clean = decompile_tree(lhs, run_simplify=True, assume_pos_real=True)
            print(f"  {r['name']} (sz={r['max_size']}): {r['human_math']}  ==>  {d_clean.human_math}", flush=True)
            cleaned_big.append({"name": r["name"], "size": r["max_size"], "before": r["human_math"], "after": d_clean.human_math})
    report["cleaned_big_boys"] = cleaned_big

    # ------------------------------------------------------------------ 5. Non-Commuting Quantum, Quaternion & Trotter
    print("\n=== [5/5] NON-COMMUTING QUANTUM (RTX 4090 HARVEST), QUATERNION & LIE-TROTTER ===", flush=True)
    q_reports = {}
    # A. Compressed 7-gate Grover Diffusion from Neural GateNet
    g7 = ["X1", "X0", "H0", "H1", "CZ", "H1", "H0"]
    dq_g7 = decompile_quantum_unitary(eval_2q_circuit([GATE2Q_TO_ID[g] for g in g7]), gates=g7)
    print(f"  [Neural GateNet] {dq_g7.plain_english}", flush=True)
    q_reports["grover_7gate"] = dq_g7.plain_english

    # B. Actual 3-qubit Pauli circuits from our 2-hour RTX 4090 run!
    pauli_path = REPO / "experiments" / "runpod_2h_final" / "runpod_out" / "track3_pauli_raw.json"
    if pauli_path.exists():
        pr = json.loads(pauli_path.read_text())
        for name in ("QFT_2", "CCZ_3q", "Toffoli_3q", "Fredkin_3q", "QFT_3"):
            if name not in pr:
                continue
            basis = pr[name]["basis"]
            thetas = pr[name]["best_thetas"]
            terms = [PauliTerm(p, float(t)) for p, t in zip(basis, thetas)]
            U = PauliCircuit(len(basis[0]), terms).to_unitary_np()
            dq = decompile_quantum_unitary(U, pauli_terms=[(t.pauli, t.theta) for t in terms])
            print(f"  [RTX 4090 {name:10s}] {dq.plain_english}", flush=True)
            q_reports[name] = dq.plain_english

    # C. Fixed-Point Grover L=100 from RTX 4090 Hour 2!
    g_h2_path = REPO / "experiments" / "runpod_2h_final" / "runpod_out_h2" / "track3_h2_grover_raw.json"
    if g_h2_path.exists():
        gr = json.loads(g_h2_path.read_text())["lam0.0005_L100"]
        dg = decompile_grover_schedule(gr["alphas_rad"], gr["betas_rad"], gr["lam_min"], certified_min_p=0.9502)
        print(f"  [RTX 4090 Grover] {dg['plain_english']}", flush=True)
        q_reports["grover_fixed_point_L100"] = dg["plain_english"]

    # D. Quaternion 3D Rotor & 4th-Order Yoshida Symplectic/Quantum Trotter
    q_rot = decompile_quaternion_state([math.cos(math.pi / 6), 0.0, math.sin(math.pi / 6), 0.0], label="q_y(60deg)")
    print(f"  [Quaternion SU(2)] {q_rot['plain_english']}", flush=True)
    w1 = 1.0 / (2.0 - 2.0 ** (1.0 / 3.0))
    w0 = 1.0 - 2.0 * w1
    tr = decompile_trotter_formula([w1 / 2, (w1 + w0) / 2, (w1 + w0) / 2, w1 / 2], [w1, w0, w1])
    print(f"  [Lie-Trotter BCH ] {tr['plain_english']}", flush=True)
    q_reports["quaternion_rotor"] = q_rot["plain_english"]
    q_reports["trotter_yoshida_4th"] = tr["plain_english"]
    report["noncommuting_decompilations"] = q_reports

    out_path = REPO / "experiments" / "exp40_decompiler_showcase_summary.json"
    out_path.write_text(json.dumps(report, indent=2) + "\n")
    print(f"\n[Exp 40] Showcase complete! Saved report -> {out_path}", flush=True)


if __name__ == "__main__":
    main()
