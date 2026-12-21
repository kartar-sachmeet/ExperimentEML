"""Exp 37: Live Radeon gfx1012 FP32 Trial of Track 3 Quantum Upgrades + Grover & Shor.

Runs ALL 4 cross-cutting Track 3 upgrades + Grover & Shor benchmarks on GPU (FP32 on ROCm):
  1. Continuous-to-Exact GPU Pauli-Circuit Discovery (`CZ`, `SWAP`, `CNOT`, `iSWAP`, `QFT_2`)
     with `mpmath.pslq` snapping & 80-digit certification.
  2. Scalable Exact Zero-Error Grover (`n = 3, 4, 10, 20` qubits -> up to 1,048,576 states!)
     & Souffle-Free Fixed-Point Grover (`lam_min = 0.05`, `L = 10` queries).
  3. Shor's Algorithm Subroutines:
     - Exact & Approximate `QFT_n` Pareto frontier (`n = 2..5`).
     - Verified Reversible Modular Multiplication `U_a |y> = |a*y mod N>` for `N = 15`
       (all coprime `a`) and `N = 21` (`a = 2, 4, 5, 8`) with prime-factor verification!
  4. Neural Quantum Gate Proposer (`QuantumGateExpansionNet` with Exact Bidirectional
     Unitary Residual Subgoals): trains on GPU, saves checkpoint for RunPod, and evaluates
     on held-out unseen 2-qubit Clifford+T circuits + classic algorithmic targets!
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import random
import sys
import time

import numpy as np
import torch

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from eml.law_proposer import resolve_device
from eml.quantum_track3 import (
    QuantumGateExpansionNet,
    build_2q_circuit_dataset,
    classic_2q_benchmarks,
    discover_exact_grover,
    discover_fixed_point_grover,
    exact_qft_matrix_np,
    optimize_pauli_circuit_gpu,
    synthesize_2q_unitary_neural,
    synthesize_qft_pareto,
    synthesize_shor_modmul,
    train_quantum_gate_net,
)


def main() -> None:
    t_all = time.perf_counter()
    dev = resolve_device("auto")
    if dev.type == "cuda":
        torch.set_float32_matmul_precision("high")
        print(f"[Exp 37] Track 3 Quantum Trial on {dev} ({torch.cuda.get_device_name(0)}) FP32", flush=True)
    else:
        print("[Exp 37] Track 3 Quantum Trial on CPU", flush=True)

    # ------------------------------------------------------------------ 1. Pauli Continuous->Exact Discovery
    print("\n[1/4] Continuous GPU Relaxation -> PSLQ Exact Snap -> 80-digit Pauli-Circuit Discovery:", flush=True)
    CZ = np.diag([1.0, 1.0, 1.0, -1.0]).astype(np.complex128)
    SWAP = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], dtype=np.complex128)
    ISWAP = np.array([[1, 0, 0, 0], [0, 0, 1j, 0], [0, 1j, 0, 0], [0, 0, 0, 1]], dtype=np.complex128)
    CNOT = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]], dtype=np.complex128)
    QFT2 = exact_qft_matrix_np(2)

    pauli_targets = [
        ("CZ", ["ZZ", "ZI", "IZ"], CZ),
        ("SWAP", ["XX", "YY", "ZZ"], SWAP),
        ("iSWAP", ["XX", "YY"], ISWAP),
        ("CNOT", ["ZX", "ZI", "IX"], CNOT),
        ("QFT_2", ["XI", "ZI", "IX", "IZ", "ZZ", "XX", "YY", "XZ", "ZX"], QFT2),
    ]
    pauli_results: dict[str, dict] = {}
    for name, basis, U_tgt in pauli_targets:
        r = optimize_pauli_circuit_gpu(
            basis, U_tgt, n_restarts=32, steps=350, lr=0.06, device=dev, seed=42
        )
        pauli_results[name] = r
        print(
            f"  [{name:6s}] fid_80dps={r['certified_fidelity_80dps']:.10f} | "
            f"snapped={r['snapped_used']} | terms={r['resources']['terms']} | "
            f"CNOT={r['resources']['cnot_count']} | T={r['resources']['t_count']}",
            flush=True,
        )

    # ------------------------------------------------------------------ 2. Scalable Exact & Fixed-Point Grover
    print("\n[2/4] Scalable Exact Zero-Error & Fixed-Point Grover Discovery (n = 3, 4, 10, 20 qubits):", flush=True)
    grover_exact_results: dict[str, dict] = {}
    for nq in (3, 4, 10, 20):
        r = discover_exact_grover(nq, marked=1, n_restarts=32, steps=260, device=dev, seed=42)
        grover_exact_results[f"n{nq}"] = r
        print(
            f"  [Grover n={nq:2d}, N={r['N']:7d}] std={r['p_succ_standard']*100:6.2f}% ({r['queries_standard']}q) -> "
            f"exact_80dps={r['certified_p_succ_80dps']*100:6.2f}% ({r['queries_exact']}q, err={r['certified_failure_80dps']:.1e}) | "
            f"Maslov T/refl={r['reflection_t_cost']['maslov_t']} (vs naive {r['reflection_t_cost']['naive_t']})",
            flush=True,
        )

    grover_fp = discover_fixed_point_grover(
        lam_min=0.05, L=10, n_grid=64, n_restarts=32, steps=450, lr=0.05, device=dev, seed=42
    )
    print(
        f"  [Fixed-Point Grover lam>=0.05, L=10] min_P={grover_fp['fixed_point_min_p_succ']*100:5.2f}% "
        f"(mean {grover_fp['fixed_point_mean_p_succ']*100:5.2f}%) vs std Grover min_P={grover_fp['standard_grover_min_p_succ']*100:5.2f}%!",
        flush=True,
    )

    # ------------------------------------------------------------------ 3. Shor Subroutines (QFT Pareto + ModMul)
    print("\n[3/4] Shor's Algorithm Subroutines (QFT_2..5 Pareto + Reversible ModMul N=15, N=21):", flush=True)
    qft_results: dict[str, dict] = {}
    for nq in (2, 3, 4, 5):
        qr = synthesize_qft_pareto(nq)
        qft_results[f"QFT_{nq}"] = qr
        ex = qr["pareto_frontier"][-1]
        ap = qr["pareto_frontier"][max(0, nq - 2)]
        print(
            f"  [QFT_{nq}] exact: fid={ex['fidelity']:.6f}, CNOT={ex['cnot_count']}, T={ex['t_count']} | "
            f"approx(k={ap['k_max']}): fid={ap['fidelity']:.6f}, CNOT={ap['cnot_count']}, T={ap['t_count']}",
            flush=True,
        )

    shor_modmul_results: dict[str, dict] = {}
    for N, a_list in [(15, [2, 4, 7, 8, 11, 13]), (21, [2, 4, 5, 8])]:
        for a in a_list:
            sr = synthesize_shor_modmul(a, N)
            shor_modmul_results[f"N{N}_a{a}"] = sr
            print(
                f"  [Shor U_{a:2d} mod {N}] exact={sr['truth_table_exact']}&unitary={sr['unitary_exact']} | "
                f"order r={sr['verified_order_r']} -> factors={sr['shor_factors_found']} | "
                f"method={sr['method']} | gates={sr['resources']['gate_count']}, T={sr['resources']['t_count']}",
                flush=True,
            )

    # ------------------------------------------------------------------ 4. Neural Quantum Gate Proposer
    print("\n[4/4] Training QuantumGateExpansionNet (Exact Unitary Residuals) on GPU:", flush=True)
    full_ds = build_2q_circuit_dataset(n_samples=3200, max_depth=6, seed=42)
    rng = random.Random(42)
    rng.shuffle(full_ds)
    val_unseen = full_ds[:80]
    train_ds = full_ds[80:]

    model = QuantumGateExpansionNet(d_model=192, n_heads=6, n_layers=4, dropout=0.05)
    n_params = sum(p.numel() for p in model.parameters())
    t_tr = time.perf_counter()
    tr_stats = train_quantum_gate_net(
        model, train_ds, steps=900, batch_size=64, lr=1.5e-3, device=dev, seed=42
    )
    tr_dt = round(time.perf_counter() - t_tr, 1)
    print(
        f"  Trained QuantumGateExpansionNet ({n_params/1e6:.2f}M params) 900 steps in {tr_dt}s | "
        f"loss {tr_stats['first_loss']:.4f} -> {tr_stats['final_loss']:.4f}",
        flush=True,
    )

    ckpt_path = REPO / "experiments" / "overnight_rocm" / "checkpoints" / "quantum_gate_net_rocm.pt"
    ckpt_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save({
        "model_state_dict": model.state_dict(),
        "config": {"d_model": 192, "n_heads": 6, "n_layers": 4},
        "train_stats": tr_stats,
    }, ckpt_path)

    # Evaluate on held-out unseen 2-qubit Clifford+T circuits (depths 1..6)
    unseen_solved = 0
    unseen_nodes = []
    for gt_seq, U_tgt in val_unseen:
        res = synthesize_2q_unitary_neural(
            model, U_tgt, budget=100, max_depth=7, top_k=5, device=dev
        )
        if res.solved:
            unseen_solved += 1
            unseen_nodes.append(res.nodes_expanded)
    unseen_pct = round(100.0 * unseen_solved / len(val_unseen), 1)
    med_nodes = round(float(np.median(unseen_nodes)), 1) if unseen_nodes else None
    print(
        f"  [Held-out Unseen 2q Circuits] solved={unseen_solved}/{len(val_unseen)} ({unseen_pct:.1f}%) | "
        f"median_nodes={med_nodes}",
        flush=True,
    )

    # Evaluate on classic 2-qubit algorithmic targets
    classic_results: dict[str, dict] = {}
    for name, (U_tgt, allowed) in classic_2q_benchmarks().items():
        res = synthesize_2q_unitary_neural(
            model, U_tgt, allowed_gate_names=allowed, budget=150, max_depth=9, top_k=6, device=dev
        )
        classic_results[name] = {
            "solved": res.solved,
            "gates": list(res.gates),
            "depth": res.depth,
            "nodes_expanded": res.nodes_expanded,
            "fidelity": round(res.fidelity, 8),
        }
        print(
            f"  [Classic {name:21s}] solved={str(res.solved):5s} | depth={res.depth:2d} | "
            f"nodes={res.nodes_expanded:3d} | gates={list(res.gates)}",
            flush=True,
        )

    total_s = round(time.perf_counter() - t_all, 1)
    summary = {
        "device": str(dev),
        "elapsed_s": total_s,
        "pauli_discovery": pauli_results,
        "grover_exact": grover_exact_results,
        "grover_fixed_point": grover_fp,
        "shor_qft_pareto": qft_results,
        "shor_modmul": shor_modmul_results,
        "neural_gate_net": {
            "params": n_params,
            "train_time_s": tr_dt,
            "train_stats": tr_stats,
            "checkpoint": str(ckpt_path),
            "val_unseen_n": len(val_unseen),
            "val_unseen_solved": unseen_solved,
            "val_unseen_pct": unseen_pct,
            "val_unseen_median_nodes": med_nodes,
            "classic_benchmarks": classic_results,
        },
    }
    out_path = REPO / "experiments" / "exp37_quantum_track3_summary.json"
    out_path.write_text(json.dumps(summary, indent=2) + "\n")
    print(f"\n[Exp 37] Complete in {total_s}s! Scoreboard saved to {out_path}", flush=True)


if __name__ == "__main__":
    main()
