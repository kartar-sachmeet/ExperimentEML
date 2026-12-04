"""Tests for multi-notation layer predictor (Clifford, Dirac Bra-Ket, Quantum)."""
from __future__ import annotations

from eml import notation_predictor as NP


def test_clifford_layer_predictor():
    res = NP.predict_clifford_identities(max_ops=2, max_terms=700, verify_limit=30)
    assert res["notation"] == "clifford"
    assert res["terms_explored"] >= 100
    assert len(res["verified"]) >= 12
    assert all(r["arb_256b_passed"] for r in res["verified"])
    subfamilies = {r["subfamily"] for r in res["verified"]}
    assert "Cl(3,0)" in subfamilies
    assert "Cl(1,3)_Dirac" in subfamilies


def test_dirac_braket_layer_predictor():
    res = NP.predict_dirac_identities(max_ops=3, max_terms=600, verify_limit=24)
    assert res["notation"] == "dirac"
    assert res["terms_explored"] >= 50
    assert len(res["verified"]) >= 8
    assert all(r["arb_256b_passed"] for r in res["verified"])
    types = {r["alg_type"] for r in res["verified"]}
    assert len(types) >= 2


def test_quantum_gate_and_algorithm_predictor():
    res = NP.predict_quantum_identities(max_depth=3, max_words=800, verify_limit=32, include_algorithms=True)
    assert res["notation"] == "quantum"
    assert len(res["verified"]) >= 12
    assert res["exact_count"] >= 4
    assert res["mod_phase_count"] >= 2
    assert all(r["arb_256b_passed"] for r in res["verified"])
    algo_names = {a["name"] for a in res["algorithms"]}
    assert {"bell_state_phi_plus", "swap_from_cnots", "grover_2q_diffuser", "deutsch_1_query", "qft_2_unitary", "shor_factor_15"} <= algo_names
    assert all(a["arb_verified"] for a in res["algorithms"])
