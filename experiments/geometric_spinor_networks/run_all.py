"""Run all Geometric Spinor Networks verifications, traces, and $0 CPU benchmarks.

Emits ``docs/research/GEOMETRIC_SPINOR_NETWORKS.json``.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from experiments.geometric_spinor_networks.benchmarks import (
    run_byte_lm_micro_probe,
    run_spin3_kinematics_benchmark,
)
from experiments.geometric_spinor_networks.quantization_and_chip import (
    compute_chip_cost_accounting,
    run_quantization_benchmark,
)
from experiments.geometric_spinor_networks.rotor_layer import (
    trace_compiler_lowering_and_fusion,
    verify_logmup_quat_folding,
)
from experiments.geometric_spinor_networks.spinor_algebra import (
    verify_dirac_cl13_invariants,
    verify_operator_and_involution_identities,
    verify_pauli_cl30_witness,
    verify_spin3_physical_invariants,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = REPO_ROOT / "docs" / "research" / "GEOMETRIC_SPINOR_NETWORKS.json"


def _json_default(obj):
    if hasattr(obj, "item"):
        return obj.item()
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


def main() -> None:
    t0 = time.perf_counter()
    print("[1/5] Certifying Pauli <-> Cl(3,0)+ witness, operator map, Spin(3) invariants, and Cl(1,3) Dirac...")
    witness = verify_pauli_cl30_witness(prec=256)
    op_ids = verify_operator_and_involution_identities(prec=256)
    spin3_inv = verify_spin3_physical_invariants(prec=256)
    dirac_inv = verify_dirac_cl13_invariants(prec=256)

    print(
        f"  Witness (2/3,0,1/3,2/3) -> {witness['clifford_values_float']} | "
        f"combined_6out_gates={witness['gates_combined_6out']} (matches 985: {witness['matches_985_gate_benchmark']})"
    )

    print("[2/5] Tracing learned QuaternionLinear & RotorSandwich compiler lowering, fusion, and LogMuP folding...")
    compiler_trace = trace_compiler_lowering_and_fusion(prec=256)
    logmup_fold = verify_logmup_quat_folding(d_in=16, d_out=16, seed=42)
    print(
        f"  4x4 Naive={compiler_trace['single_block_4x4']['naive_hamilton']['unique_dag_gates']} gates, "
        f"quat_8mult={compiler_trace['single_block_4x4']['quat_8mult']['unique_dag_gates']} gates, "
        f"L=4 fusion={compiler_trace['rotor_sandwich_fusion']['L=4']['gate_reduction_factor']:.2f}x"
    )

    print("[3/5] Running quantization stress-tests and strict chip cost accounting...")
    quant = run_quantization_benchmark(seed=2026)
    chip = compute_chip_cost_accounting(d_in=256, d_out=256)

    print("[4/5] Running $0 3-seed Benchmark A (Spin(3) 3D kinematics & OOD equivariance)...")
    bench_spin3 = run_spin3_kinematics_benchmark(seeds=(101, 202, 303), steps=350)
    for arm, rec in bench_spin3["arms"].items():
        print(
            f"  [Spin3] {arm:18s} params={rec['params']:5d}  "
            f"ID_MSE={rec['id_mse_mean']:.5f}  OOD_MSE={rec['ood_mse_mean']:.5f}  OOD_cos={rec['ood_cos_mean']:.4f}"
        )

    print("[5/5] Running $0 3-seed Benchmark B (100K Byte-LM micro-probe on b3_corpus_ctx128.npz)...")
    bench_lm = run_byte_lm_micro_probe(seeds=(101, 202, 303), steps=320, batch_size=24, test_windows=64)
    for arm, rec in bench_lm["arms"].items():
        print(
            f"  [ByteLM] {arm:20s} blk_params={rec['train_params_block_linear']:6d}  "
            f"bytes={rec['deployed_bytes']:7d}  KV={rec['kv_bytes_per_tok_bf16']:4d}B  "
            f"test_NLL={rec['test_nll_mean']:.5f}+/-{rec['test_nll_std']:.5f}  "
            f"dB0={rec['delta_vs_B0_mean']:+.5f}"
        )

    payload = {
        "title": "Geometric Spinor Networks — Dirac/Clifford EML to Chip and Software (Wave Direction 4)",
        "date": "2026-12-25",
        "spend_usd": 0.0,
        "total_runtime_s": round(time.perf_counter() - t0, 2),
        "foundation": {
            "pauli_cl30_witness": witness,
            "operator_and_involution_identities": op_ids,
            "spin3_physical_invariants": spin3_inv,
            "dirac_cl13_invariants": dirac_inv,
        },
        "software_compiler_trace": {
            "compiler_lowering_and_fusion": compiler_trace,
            "logmup_quat_folding": logmup_fold,
        },
        "quantization_audit": quant,
        "chip_cost_accounting_256x256": chip,
        "benchmarks": {
            "benchmark_a_spin3_kinematics": bench_spin3,
            "benchmark_b_byte_lm_100k": bench_lm,
        },
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2, default=_json_default) + "\n")
    print(f"Wrote {OUT_JSON} in {payload['total_runtime_s']}s")


if __name__ == "__main__":
    main()
