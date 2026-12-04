"""Tests for cross-domain mathematical discovery (ODEs/PDEs, PSLQ special functions,
fast bilinear algorithms, Lie Casimirs & 4-variable identities)."""
from __future__ import annotations

from eml import discover_new_math as DNM


def test_differential_and_physics_laws():
    laws = DNM.discover_differential_physics_laws()
    assert len(laws) >= 8
    domains = {x["domain"] for x in laws}
    assert {"ODE_Riccati", "Quantum_Harmonic_Oscillator", "ODE_Sturm_Liouville", "Spacetime_PDE_Cl(1,3)"} <= domains
    qho = [x["eigenvalue"] for x in laws if x["domain"] == "Quantum_Harmonic_Oscillator"]
    assert qho == [1, 3, 5]
    assert all(x["arb_256b_passed"] for x in laws)


def test_special_function_pslq_relations():
    rels = DNM.discover_special_function_relations()
    fams = {r["family"] for r in rels}
    assert {"PolyLog_Li2", "PolyLog_Li3", "Euler_Arctan", "Machin_Arctan", "Legendre_Elliptic", "Catalan_PolyLog"} <= fams
    by_fam = {r["family"]: r for r in rels}
    assert by_fam["Euler_Arctan"]["pslq_coeffs"] in ([-1, 1, 1], [1, -1, -1])
    assert by_fam["Machin_Arctan"]["pslq_coeffs"] in ([-1, 4, -1], [1, -4, 1])
    assert by_fam["Legendre_Elliptic"]["pslq_coeffs"] in ([-2, 1], [2, -1])


def test_fast_bilinear_algorithms_and_lie_casimirs():
    fast = DNM.discover_fast_bilinear_algorithms()
    assert len(fast) == 3
    assert [f["discovered_mults"] for f in fast] == [3, 2, 7]
    assert all(f["arb_256b_passed"] for f in fast)

    lie_mv = DNM.discover_lie_and_multivar_identities()
    assert len(lie_mv) >= 5
    fams = {x["family"] for x in lie_mv}
    assert {"Lie_Casimir_su(2)", "Lie_Casimir_su(3)", "4Var_Brahmagupta_Fibonacci"} <= fams
    assert all(x["arb_256b_passed"] for x in lie_mv)
