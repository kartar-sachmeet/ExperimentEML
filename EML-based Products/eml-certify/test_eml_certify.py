"""Comprehensive pytest suite for eml-certify (positive + adversarial bug-catching tests)."""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import eml_certify as EC


def test_builtin_8_kernels_all_certified():
    certs = EC.certify_builtin_ml_kernels()
    assert len(certs) == 8
    for c in certs:
        assert c.epistemic_grade == "CERTIFIED_ARB_256B", f"Failed on {c.name}: {c}"
        assert c.all_finite_no_domain_error
        assert c.certified_linf_lower_bound <= c.certified_linf_upper_bound + 1e-12


def test_catches_e001_unitary_bound_violation():
    """Adversarial test: must REJECT a polynomial that exceeds 1.0 by 0.000624 (ERRATA E-001)."""
    cert = EC.certify_1d_interval(
        "e001_bad_poly",
        "exp(2.5*(x - 1))",
        "0.000624 + 1.0 * x**0",  # 1.000624 > 1.0 everywhere!
        domain=(0.0, 1.0),
        max_bound=1.0,
    )
    assert cert.epistemic_grade == "FAILED_CERTIFICATION"
    assert not cert.passed_max_bound
    assert cert.approx_max_upper_bound > 1.0


def test_catches_hidden_pole_inside_interval():
    """Adversarial test: must REJECT an approximation with a pole at an irrational-like point inside [0, 1]."""
    cert = EC.certify_1d_interval(
        "hidden_pole",
        "exp(x)",
        "1 / (x - 0.371234567)",
        domain=(0.0, 1.0),
        error_budget=10.0,
    )
    assert cert.epistemic_grade == "FAILED_CERTIFICATION"
    assert not cert.all_finite_no_domain_error


def test_catches_over_budget_approximation():
    cert = EC.certify_1d_interval(
        "too_coarse_gelu",
        "gelu(x)",
        "x * sigmoid(1.702 * x)",
        domain=(-6.0, 6.0),
        error_budget=0.005,  # QuickGELU has ~0.0203 error, must fail 0.005 budget!
    )
    assert cert.epistemic_grade == "FAILED_CERTIFICATION"
    assert not cert.passed_budget


def test_synthesize_certified_poly_with_max_bound():
    res = EC.synthesize_certified_poly(
        "qsvt_exp_deg6",
        "exp(2.5*(x - 1))",
        domain=(0.0, 1.0),
        degree=6,
        max_bound=1.0,
    )
    cert = res["certificate"]
    assert cert["epistemic_grade"] == "CERTIFIED_ARB_256B"
    assert cert["approx_max_upper_bound"] <= 1.0
    assert cert["certified_linf_upper_bound"] < 5e-4
    assert "@triton.jit" in res["triton"]
    assert "static inline double qsvt_exp_deg6" in res["c99"]


def test_cli_check_exit_codes():
    rc_ok = EC.main([
        "check", "--name", "pade_exp",
        "--target", "exp(x)",
        "--approx", "(120 + 60*x + 12*x**2 + x**3)/(120 - 60*x + 12*x**2 - x**3)",
        "--domain", "-1", "1", "--budget", "5e-5",
    ])
    assert rc_ok == 0

    rc_fail = EC.main([
        "check", "--name", "bad_exp",
        "--target", "exp(x)",
        "--approx", "1 + x",
        "--domain", "-1", "1", "--budget", "0.01",
    ])
    assert rc_fail == 1


def test_audit_lean_catches_sorry_and_custom_axiom():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        (p / "Good.lean").write_text("theorem ok : True := trivial\n")
        assert EC.audit_lean_directory(p)["clean"] is True

        (p / "BadSorry.lean").write_text("theorem bad : False := by sorry\n")
        aud = EC.audit_lean_directory(p)
        assert aud["clean"] is False
        assert aud["sorry_count"] == 1

        (p / "BadSorry.lean").unlink()
        (p / "BadAxiom.lean").write_text("axiom fake_magic : False\n")
        aud2 = EC.audit_lean_directory(p)
        assert aud2["clean"] is False
        assert aud2["custom_axioms"] == 1


def test_c99_emitted_header_compiles_and_runs():
    certs = EC.certify_builtin_ml_kernels()
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        EC.emit_certified_headers(certs, td_p)
        src = td_p / "main.c"
        exe = td_p / "main"
        src.write_text(
            '#include <math.h>\n#include "certified_activations.h"\n'
            'int main(void) {\n'
            '  double e = fabs(eml_pade33_exp(0.5) - exp(0.5));\n'
            '  double s = fabs(eml_fast_rational_silu(1.0) - 1.0/(1.0+exp(-1.0)));\n'
            '  return (e < 5e-5 && s < 0.025 && eml_qsvt_softmax_p6(1.0) <= 1.0) ? 0 : 1;\n'
            '}\n'
        )
        subprocess.run(["gcc", "-O2", "-std=c99", "-Wall", "-Wextra", str(src), "-lm", "-o", str(exe)], check=True)
        subprocess.run([str(exe)], check=True)
