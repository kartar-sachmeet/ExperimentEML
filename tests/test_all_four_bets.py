"""Verification tests across all 4 high-demand discovery bets."""
from __future__ import annotations

import json
from pathlib import Path

from eml import (
    bilinear_tensor_gpu as BTG,
    lie_trotter_discovery as LTD,
    quantum_attention as QAT,
    unnamed_quantum_discovery as UQD,
    willow_105 as W105,
)

ROOT = Path(__file__).resolve().parent.parent


def test_bet1_lie_trotter_arb_and_benchmarks() -> None:
    res = LTD.discover_lie_trotter_formulas(batch=40, adam_steps=260, seed=7)
    assert res["counts"]["total_discovered"] >= 3
    assert res["counts"]["arb_256b_certified"] == res["counts"]["total_discovered"]
    for sc in res["discovered"]:
        assert sc["arb_256b_order_certified"] is True
        assert sc["arb_order_residual"] < 1e-55
        assert sc["bch5_improvement_vs_yoshida4"] > 10.0
        assert sc["tfim_improvement_vs_yoshida4"] > 10.0
        assert sc["classical_improvement_vs_yoshida4"] > 10.0
    # EML-5S must strictly beat 5-stage Suzuki-4 on TFIM and BCH-5!
    suz4 = next(b for b in res["baselines"] if "Suzuki-4" in b["name"])
    eml5 = next(d for d in res["discovered"] if "EML-5S" in d["name"])
    assert eml5["leading_error_l2_norm"] < suz4["leading_error_l2_norm"]
    assert eml5["tfim_4q_unitary_err_t025"] < suz4["tfim_4q_unitary_err_t025"]


def test_bet2_bilinear_tensor_discovery_and_arb() -> None:
    # Fast CPU verification of newly discovered 3D cross-product / so(3) rank-5 & Sym_2 rank-6
    T_so3, na, nb, _ = BTG.build_so3_cross_tensor()
    f_so3 = BTG.search_bilinear_factorization(T_so3, rank=5, batch=96, steps=600, seed=7, max_denom=1)
    assert f_so3 is not None
    c_so3 = BTG.certify_bilinear_scheme_arb(T_so3, *f_so3, na, nb)
    assert c_so3["arb_256b_passed"] is True
    assert c_so3["arb_max_err"] < 1e-55

    T_sym2, sa, sb, _ = BTG.build_sym2_matmul_tensor()
    f_sym2 = BTG.search_bilinear_factorization(T_sym2, rank=6, batch=128, steps=800, seed=7, max_denom=2)
    assert f_sym2 is not None
    c_sym2 = BTG.certify_bilinear_scheme_arb(T_sym2, *f_sym2, sa, sb)
    assert c_sym2["arb_256b_passed"] is True
    assert c_sym2["arb_max_err"] < 1e-55

    # Also check persisted GPU discoveries from RunPod RTX 4090
    gpu_sum = ROOT / "experiments" / "exp19_gpu_all_bets_summary.json"
    if gpu_sum.exists():
        gd = json.loads(gpu_sum.read_text())["bet2_bilinear_tensors"]
        assert gd["counts"]["arb_256b_certified"] >= 5
        assert all(x["arb_256b_passed"] and x["arb_max_err"] < 1e-55 for x in gd["discovered"])


def test_bet3_willow_105q_surface_code_and_gadgets() -> None:
    res = W105.discover_willow_minimal_cz_gadgets()
    codes = {c["distance"]: c for c in res["willow_surface_codes"]}
    assert set(codes.keys()) == {3, 5, 7}
    assert codes[7]["physical_qubits"] == 105
    assert codes[7]["core_qubits"] == 97
    assert codes[7]["flag_spectator_qubits"] == 8
    for d, c in codes.items():
        assert c["noiseless_cycle_verified"] is True
        assert c["logical_z_preserved"] is True
        assert c["naive_parallel_hooks"] > 0
        assert c["willow_staggered_parallel_hooks"] == 0
        assert c["willow_effective_distance"] == d

    g = res["compiled_gadgets"]
    assert g["bell_overlap_attention_2q_keys"]["native_cz_count"] < g["textbook_swap_test_2q_keys"]["native_cz_count"]
    assert g["cz_reduction_pct"] >= 70.0


def test_bet4_quantum_attention_and_n5_predicate() -> None:
    bell = QAT.verify_bell_attention_kernel_arb()
    assert bell["arb_256b_passed"] is True
    assert bell["arb_max_err"] < 1e-55
    assert bell["random_complex_max_err_d4_d8"] < 1e-12
    assert bell["cnot_reduction_pct"] == 87.5

    qsvt = QAT.discover_qsvt_softmax_poly(beta=2.5, degree=6)
    assert qsvt["qsvt_unitary_bounded_le_1"] is True
    assert qsvt["arb_256b_max_val"] <= 1.0
    assert qsvt["arb_256b_linf_err"] < 0.02
    assert qsvt["attention_head_cosine_sim_vs_classical"] > 0.999

    fn5 = lambda x: ((((x >> 0) ^ (x >> 1)) & 1) & (((x >> 2) ^ (x >> 3)) & 1)) ^ ((x >> 4) & 1)
    tt5 = tuple(fn5(x) for x in range(32))
    assert UQD.exact_classical_D(tt5, 5) == 5
