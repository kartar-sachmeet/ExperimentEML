"""Tests for automated algorithm discovery (Oracle Advantage, PyTorch+PSLQ, T/CNOT Optimizer)."""
from __future__ import annotations

from eml import algo_discovery as AD


def test_oracle_advantage_hunter():
    algos = AD.discover_oracle_advantage_circuits()
    assert len(algos) == 4
    by_task = {a["task"]: a for a in algos}
    assert by_task["Bernstein-Vazirani 2-bit Secret Mask"]["speedup_ratio"] == 2.0
    assert by_task["Deutsch-Jozsa 2-bit Constant vs Balanced"]["speedup_ratio"] == 3.0
    assert by_task["Unstructured 4-Item 1-Query Exact Search"]["speedup_ratio"] == 3.0
    assert by_task["Simon 2-Bit Orthogonal Fourier Subspace"]["quantum_queries"] == 1
    assert all(a["arb_256b_passed"] for a in algos)


def test_pytorch_pslq_symbolic_discovery():
    algos = AD.discover_variational_symbolic_algorithms(seed=17)
    assert len(algos) == 3
    by_task = {a["task"]: a for a in algos}
    qaoa = by_task["QAOA p=1 Exact Max-Cut on 4-Cycle C_4"]
    assert qaoa["arb_256b_passed"] is True
    assert abs(qaoa["objective_value"] - 3.0) < 1e-4
    assert all(a["arb_256b_passed"] for a in algos)


def test_minimum_resource_compiler_reductions():
    rules = AD.discover_resource_reductions(verify_limit=16)
    assert len(rules) >= 10
    assert any(r["resource_metric"] == "T-gates" and r["gates_saved"] >= 2 for r in rules)
    assert any(r["resource_metric"] == "CNOT-gates" and r["gates_saved"] >= 2 for r in rules)
    assert all(r["arb_256b_passed"] for r in rules)
