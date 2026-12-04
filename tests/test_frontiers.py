"""Tests for eml.algebra_layer, eml.quantum_algo, and eml.conjecture_checker."""
from __future__ import annotations

import pytest

from eml import algebra_layer as AL, conjecture_checker as CC, quantum_algo as QA


def test_typed_algebra_type_safety_and_discovery():
    u, v = AL.ket("|u⟩"), AL.ket("|v⟩")
    A = AL.op_var("A")
    # Type safety: inner(ket, ket) or apply(ket, op) must fail
    with pytest.raises(TypeError):
        AL.inner(u, v)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        AL.apply_op(u, A)  # type: ignore[arg-type]

    mined = AL.mine_typed_algebra_identities()
    cert = AL.certify_typed_identities_in_arb(mined["discovered"], prec=256)
    assert cert["total"] >= 8
    assert cert["arb_passed"] == cert["total"]
    families = {r["family"] for r in cert["records"]}
    assert {"dirac_braket", "quaternion", "clifford_cl30"} <= families


def test_quantum_algorithm_synthesis_and_arb_verification():
    algos = QA.discover_quantum_algorithms()
    names = {a.name: a for a in algos}
    assert {
        "bell_state_phi_plus",
        "swap_from_cnots",
        "grover_2q_diffuser",
        "deutsch_1_query",
        "qft_2_unitary",
        "shor_factor_15",
    } <= set(names)
    for a in algos:
        assert a.arb_verified is True
        assert a.fidelity > 1.0 - 1e-12
    assert names["swap_from_cnots"].depth == 3
    assert names["deutsch_1_query"].details["oracles_solved"] == 4
    shor = names["shor_factor_15"]
    assert shor.details["factors"] == [3, 5]
    assert shor.details["period_r"] == 4
    assert shor.details["fourier_peaks"] == [0, 2, 4, 6]

    # Also test Shor with base=11 (order r=2) & 2-qubit phase register
    shor_11 = QA.discover_shors_algorithm(N=15, base=11, counting_qubits=2)
    assert shor_11.arb_verified is True
    assert shor_11.details["factors"] == [3, 5]
    assert shor_11.details["period_r"] == 2
    assert shor_11.details["fourier_peaks"] == [0, 2]


def test_conjecture_checker_suite():
    reports = CC.run_conjecture_suite()
    assert len(reports) == 7
    by_name = {r.name: r for r in reports}
    assert by_name["Riemann Hypothesis"].evidence["off_line_min_abs"] > 0.1
    # Calibrated zeta(2)/pi^2 = 1/6 and zeta(4)/pi^4 = 1/90 PSLQ relations recovered cleanly
    z_rep = by_name["Euler gamma & Odd Zeta Ratios (zeta(3)/pi^3, zeta(5)/pi^5)"]
    assert z_rep.evidence["calibrated_pslq_zeta2_pi2"] is not None
    assert z_rep.evidence["calibrated_pslq_zeta4_pi4"] is not None
    assert by_name["Collatz Conjecture (3n + 1)"].evidence["eml_parity_max_err"] < 1e-12
    assert by_name["Brocard's Problem (Brown Numbers)"].evidence["solutions"] == [
        {"n": 4, "m": 5}, {"n": 5, "m": 11}, {"n": 7, "m": 71}
    ]
