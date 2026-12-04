"""Tests for the 4 Monogate-inspired upgrades:
1. Machine-audited Epistemic Ledger & Lean sorry/axiom check
2. Constructive Khovanskii multi-point Pfaffian real-zero bounds
3. F16 signed exp/ln operator census & DAG circuit compression
4. C99 & Verilog-2001 hardware codegen + gcc -O2 exact parity verification
"""
from __future__ import annotations

import json
from pathlib import Path

from eml import f16_compression as F16
from eml import hardware_codegen as HW
from eml import khovanskii as KH
from eml import ledger as LG

ROOT = Path(__file__).resolve().parent.parent


def test_lean_audit_clean_and_epistemic_ledger():
    audit = LG.audit_lean_codebase()
    assert audit["lean_files_scanned"] >= 5
    assert audit["total_formal_declarations"] >= 40
    assert audit["sorry_count"] == 0
    assert audit["custom_axiom_declarations"] == 0
    assert audit["lean_clean"] is True

    rep = LG.build_epistemic_ledger()
    grades = {c["grade"] for c in rep["claims"]}
    assert "PROVED_LEAN4" in grades
    assert "CERTIFIED_ARB_256B" in grades
    assert "VERIFIED_EXACT_CLIFFORD" in grades
    assert "OPTIMIZED_EMPIRICAL_FLOAT" in grades
    assert "BOUNDED_FINITE_CHECK" in grades
    assert len(rep["claims"]) >= 11


def test_khovanskii_pfaffian_multipoint_certificates():
    res = KH.certify_khovanskii_identities()
    assert res["certified_count"] == res["total_checked"] == 6
    for cert in res["certificates"]:
        assert cert["universally_certified_on_domain"] is True
        assert cert["arb_probes_verified"] == cert["khovanskii_zero_bound"] + 1
        assert cert["arb_256b_max_err"] < 1e-55
    assert len(res["infinite_zeros_barriers"]) >= 2


def test_f16_census_and_dag_compression():
    res = F16.compress_discovered_circuits()
    assert res["f16_census"]["f16_operator_count"] == 16
    assert res["f16_census"]["arb_256b_passed"] is True
    assert res["all_arb_256b_passed"] is True
    assert res["max_saving_pct"] >= 75.0
    for b in res["compression_benchmarks"]:
        assert b["arb_256b_passed"] is True
        assert b["f16_dag_gates"] < b["raw_total_eml_gates"]


def test_hardware_codegen_c99_and_verilog_rtl():
    res = HW.generate_and_verify_hardware_kernels()
    assert res["c99_compiled_and_passed"] is True
    assert "C99_VERIFY_OK total_scalar_checks=" in res["c99_test_output"]
    assert len(res["verilog_rtl_files"]) >= 5
    for v_rel in res["verilog_rtl_files"]:
        v_path = ROOT / v_rel
        assert v_path.exists()
        txt = v_path.read_text()
        assert "endmodule" in txt
    assert (ROOT / "generated_hw" / "fast_bilinear_kernels.h").exists()
    assert (ROOT / "generated_hw" / "eml4s_symplectic_step.h").exists()


def test_exp20_saved_summaries_present():
    s = json.loads((ROOT / "experiments" / "exp20_inspirations_summary.json").read_text())
    l = json.loads((ROOT / "experiments" / "exp20_ledger_summary.json").read_text())
    assert s["khovanskii"]["certified_count"] == 6
    assert s["f16_compression"]["max_saving_pct"] >= 75.0
    assert s["hardware_codegen"]["c99_compiled_and_passed"] is True
    assert l["lean_audit"]["lean_clean"] is True
