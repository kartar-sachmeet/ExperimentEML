"""Regression & verification tests for the 5 Ranked High-ROI Plays (`exp21_next_plays`)."""
from __future__ import annotations

import json
from pathlib import Path

from eml import (
    bilinear_tensor_gpu as BTG,
    hardware_codegen as HW,
    ledger as LG,
    lie_trotter_discovery as LTD,
    quantum_attention as QAT,
    unnamed_quantum_discovery as UQD,
    willow_105 as W105,
)

ROOT = Path(__file__).resolve().parent.parent


def test_play1_all_eleven_bilinear_records_and_rtl() -> None:
    gpu_p = ROOT / "experiments" / "exp19_gpu_all_bets_summary.json"
    gd = json.loads(gpu_p.read_text())["bet2_bilinear_tensors"]
    assert gd["counts"]["total_discovered"] == 11
    assert gd["counts"]["arb_256b_certified"] == 11
    assert gd["unsolved"] == []
    by_alg = {d["algebra"]: d for d in gd["discovered"]}
    assert by_alg["3x3 Symmetric Matrix Multiply (Sym_3 x Sym_3 -> beat Laderman 23)"]["discovered_mults"] == 18
    assert by_alg["Cl(3,0) 3D Pauli/Geometric Algebra Product"]["discovered_mults"] == 21
    assert by_alg["Dual Quaternion Kinematics Algebra Product"]["discovered_mults"] == 24
    assert by_alg["1D Winograd / Conv F(3, 3) (Toom-3 class)"]["discovered_mults"] == 5
    assert by_alg["4x4 Symmetric Matrix Multiply (Sym_4 x Sym_4 <= 46)"]["discovered_mults"] <= 44
    assert by_alg["General 3x3 Matrix Multiply (3x3 @ 3x3, Laderman-class)"]["discovered_mults"] <= 23

    # Fast deterministic check on Conv F(3,3) + Cl(3,0) in 256-bit Arb
    T_f33, fa, fb, _ = BTG.build_conv_1d_tensor(3, 3)
    res_f33 = BTG._solve_winograd_toom_cook(3, 3)
    assert BTG.certify_bilinear_scheme_arb(T_f33, *res_f33, fa, fb)["arb_256b_passed"] is True

    hw = HW.generate_and_verify_hardware_kernels()
    assert hw["c99_compiled_and_passed"] is True
    assert "C99_VERIFY_OK total_scalar_checks=140000" in hw["c99_test_output"]
    assert len(hw["verilog_rtl_files"]) == 11
    tb_p = ROOT / hw["verilog_testbench"]
    assert tb_p.exists()
    assert "u_sym4_matmul_44mult" in tb_p.read_text()
    assert "u_mat333_23mult" in tb_p.read_text()


def test_play2_exact_n3_to_n6_arb_quantum_speedups() -> None:
    res = UQD.certify_exact_n4_n5_arb_speedups()
    assert res["arb_256b_certified_count"] == 19
    names = {c["name"]: c for c in res["certified_higher_bit_speedups"]}
    assert names["n3: NAE_3"]["arb_256b_certified"] is True
    assert names["n3: MAJ_3"]["arb_256b_certified"] is True
    assert names["n4: (x0^x1)&(x2^x3)"]["arb_256b_certified"] is True
    assert names["n4: (x0^x1)&(x2^x3)"]["speedup"] == 2.0
    assert names["n4: x0^(x1&(x2^x3))"]["arb_256b_certified"] is True
    assert names["n4: x0^(x1&(x2^x3))"]["speedup"] == 2.0
    assert names["n4: NAE_4"]["arb_256b_certified"] is True
    assert names["n5: ((x0^x1)&(x2^x3))^x4"]["arb_256b_certified"] is True
    assert names["n5: ((x0^x1)&(x2^x3))^x4"]["speedup"] == 1.667
    assert names["n6: (x0^x1)&(x2^x3)&(x4^x5)"]["arb_256b_certified"] is True
    assert names["n6: (x0^x1)&(x2^x3)&(x4^x5)"]["speedup"] == 2.0
    d18 = json.loads((ROOT / "experiments" / "exp18_unnamed_quantum_summary.json").read_text())
    assert d18["counts"]["arb_256b_certified"] == 23
    assert all(r["arb_256b_certified"] for r in d18["n3_discovered"] + d18["n4_discovered"])


def test_play3_eml4s_cardano_radicals_and_order6_willow() -> None:
    lt4 = LTD.discover_lie_trotter_formulas(batch=40, adam_steps=260, seed=7)
    eml4 = next(d for d in lt4["discovered"] if "EML-4S" in d["name"])
    assert any("CardanoCubic" in s for s in eml4["free_param_symbolic"])
    assert eml4["arb_256b_order_certified"] is True

    s21 = json.loads((ROOT / "experiments" / "exp21_next_plays_summary.json").read_text())
    lt6w = s21["play3_lie_trotter_radicals_o6_willow"]
    assert lt6w["order6"]["baseline"]["arb_order_residual"] < 1e-13
    assert len(lt6w["order6"]["discovered"]) >= 1
    o6 = lt6w["order6"]["discovered"][0]
    assert o6["arb_256b_order_certified"] is True
    assert o6["bch7_gain_vs_yoshida6"] > 1.5
    rows = {r["name"]: r for r in lt6w["willow_105q_and_2d_tfim_benchmark"]}
    assert rows["Discovered EML-5S (5-stage symmetric 4th-order)"]["tfim_2d_10q_norm_err"] < rows["Suzuki-4 S_4 (5 B-stages baseline)"]["tfim_2d_10q_norm_err"]
    assert rows["Discovered EML-5S (5-stage symmetric 4th-order)"]["willow_105q_swaps"] == 0


def test_play4_qec_mc_and_e2e_qsvt_attention() -> None:
    mc = W105.run_surface_code_depolarizing_mc(p_values=(0.002,), n_shots=1500, seed=10)
    sw = mc["sweeps"][0]
    assert sw["staggered_lambda_3_to_5"] > sw["naive_lambda_3_to_5"]
    assert sw["staggered_lambda_3_to_5"] >= 2.0

    e2e = QAT.benchmark_e2e_qsvt_attention_willow(beta=2.5, degree=6)
    assert e2e["logical_qubits_total"] == 64
    assert e2e["bell_max_score_err"] < 1e-12
    assert e2e["e2e_cosine_sim_vs_classical"] > 0.9985
    assert e2e["willow_native_cz_count"] > 0


def test_play5_lean4_khovanskii_f16_and_ledger() -> None:
    assert (ROOT / "lean" / "EML" / "F16.lean").exists()
    assert (ROOT / "lean" / "EML" / "Khovanskii.lean").exists()
    # Ensure every top-level module in lean/EML/*.lean is imported by lean/EML.lean
    eml_root = (ROOT / "lean" / "EML.lean").read_text()
    for mod_path in sorted((ROOT / "lean" / "EML").glob("*.lean")):
        assert f"import EML.{mod_path.stem}" in eml_root, f"Missing import EML.{mod_path.stem} in lean/EML.lean"
    audit = LG.audit_lean_codebase()
    assert audit["lean_files_scanned"] >= 116
    assert audit["sorry_count"] == 0
    assert audit["custom_axiom_declarations"] == 0
    assert audit["lean_clean"] is True
