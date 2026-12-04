"""Tests for unnamed exact zero-error quantum query algorithm discovery (Q_E(f) < D(f))."""
from __future__ import annotations

from eml import unnamed_quantum_discovery as UQD


def test_classical_D_and_anf_basics():
    tt_xor = tuple((x ^ (x >> 1) ^ (x >> 2)) & 1 for x in range(8))
    assert UQD.exact_classical_D(tt_xor, 3) == 3
    assert UQD.is_affine_boolean(tt_xor, 3) is True
    assert UQD.boolean_anf(tt_xor, 3) == "x0 ⊕ x1 ⊕ x2"

    # x0 ^ (x1 & x2) is non-affine with D=3
    tt_toff = tuple(((x >> 0) & 1) ^ (((x >> 1) & 1) & ((x >> 2) & 1)) for x in range(8))
    assert UQD.exact_classical_D(tt_toff, 3) == 3
    assert UQD.is_affine_boolean(tt_toff, 3) is False
    assert UQD.boolean_anf(tt_toff, 3) == "x0 ⊕ x1·x2"


def test_unnamed_quantum_speedup_solver_and_arb_certification():
    # x0 ^ (x1 & x2): D=3 -> Q_E=2 exact zero-error + 256-bit Arb certified
    tt_toff = tuple(((x >> 0) & 1) ^ (((x >> 1) & 1) & ((x >> 2) & 1)) for x in range(8))
    sol = UQD.solve_zero_error_quantum_query(tt_toff, n=3, Q=2, dim=4, batch=20, adam_steps=120, seed=7)
    assert sol is not None
    assert sol["quantum_queries"] == 2
    assert sol["max_cross_inner_product"] < 1e-8
    assert sol["arb_256b_certified"] is True
    assert sol["arb_max_err"] < 1e-55

    # 4-bit unnamed speedup: (x0 ^ x1) & (x2 ^ x3) has D=4 -> Q_E=2 (2.0x)
    tt_4 = tuple((((x >> 0) ^ (x >> 1)) & 1) & (((x >> 2) ^ (x >> 3)) & 1) for x in range(16))
    assert UQD.exact_classical_D(tt_4, 4) == 4
    sol4 = UQD.solve_zero_error_quantum_query(tt_4, n=4, Q=2, dim=6, batch=24, adam_steps=180, seed=42, try_symbolic_snap=False)
    assert sol4 is not None
    assert sol4["max_cross_inner_product"] < 1e-6
