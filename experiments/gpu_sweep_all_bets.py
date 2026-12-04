"""GPU All-Bets Discovery Sweep Runner (runs on RunPod RTX 4090 or local CPU).

Runs intensive GPU sweeps across:
  - Bet 1: High-batch 4th-order & 6th-order Lie-Trotter / Spin-Hamiltonian splitting
  - Bet 2: Heavy GPU Bilinear Tensor Rank Search (Cl(2,0), Sym_2, Sym_3, Cl(3,0),
           Dual Quaternions, 2x3@3x2, Winograd F(3,3), plus exploratory 3x3 rank-22)
  - Bet 4: n=5 & n=6 Zero-Error Quantum Query Predicates + Quantum Attention QSVT
Outputs ``experiments/exp19_gpu_all_bets_summary.json``.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from eml import (
    bilinear_tensor_gpu as BTG,
    lie_trotter_discovery as LTD,
    quantum_attention as QAT,
    willow_105 as W105,
)


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--gpu-only", action="store_true", help="Skip CPU-bound Bet 1/3 if running on GPU pod")
    args = ap.parse_args()

    t0 = time.time()
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"=== Running All-Bets Discovery on device={dev} ===", flush=True)

    lt_res = None
    if not args.gpu_only:
        # 1. Bet 1: Lie-Trotter Formulas (runs cleanly on CPU in ~30s)
        print("\n--- [BET 1] Lie-Trotter & Symplectic Formulas ---", flush=True)
        lt_res = LTD.discover_lie_trotter_formulas(
            batch=64,
            adam_steps=300,
            seed=7,
        )
        for sc in lt_res["baselines"] + lt_res["discovered"]:
            print(
                f"  {sc['name']} | B={sc['num_b_stages']} | Arb={sc['arb_order_residual']:.2e} "
                f"| BCH5_gain={sc['bch5_improvement_vs_yoshida4']}x "
                f"| TFIM_gain={sc['tfim_improvement_vs_yoshida4']}x "
                f"| Class_gain={sc['classical_improvement_vs_yoshida4']}x",
                flush=True,
            )

    # 2. Bet 2: GPU Structured Bilinear Tensors (standard + heavy!)
    print("\n--- [BET 2] Structured Fast Bilinear & Algebraic Tensors ---", flush=True)
    bt_res = BTG.discover_structured_bilinear_suite(
        include_heavy=True,
        batch_base=2048 if dev == "cuda" else 192,
        device=dev,
    )
    for d in bt_res["discovered"]:
        print(
            f"  [PROVED] {d['algebra']} : {d['naive_mults']} -> {d['discovered_mults']} "
            f"(-{d['saving_pct']}%, div={d['common_divisor']}, Arb={d['arb_max_err']:.2e})",
            flush=True,
        )
    if bt_res["unsolved"]:
        print(f"  Unsolved @ target rank: {bt_res['unsolved']}", flush=True)

    w_res = None
    if not args.gpu_only:
        # 3. Bet 3: 105-Qubit Willow Surface Codes & Native Gadgets
        print("\n--- [BET 3] 105-Qubit Willow Surface Codes & Gate Compilation ---", flush=True)
        w_res = W105.discover_willow_minimal_cz_gadgets()
        for sc in w_res["willow_surface_codes"]:
            print(
                f"  SC d={sc['distance']} ({sc['physical_qubits']} phys q): "
                f"naive_hooks={sc['naive_parallel_hooks']} (d_eff={sc['naive_effective_distance']}) -> "
                f"willow_hooks={sc['willow_staggered_parallel_hooks']} (d_eff={sc['willow_effective_distance']})",
                flush=True,
            )
        print("  Compiled Bell-Overlap vs SWAP CZs:", w_res["compiled_gadgets"]["bell_overlap_attention_2q_keys"]["native_cz_count"],
              "vs", w_res["compiled_gadgets"]["textbook_swap_test_2q_keys"]["native_cz_count"],
              f"(-{w_res['compiled_gadgets']['cz_reduction_pct']}%)", flush=True)

    # 4. Bet 4: Quantum Attention & n=5, 6 Zero-Error Quantum Speedups
    print("\n--- [BET 4] Quantum Attention + n=5,6 Zero-Error Speedups ---", flush=True)
    bell_res = QAT.verify_bell_attention_kernel_arb()
    qsvt_res = QAT.discover_qsvt_softmax_poly(beta=2.5, degree=6)
    print(f"  Bell Attention Kernel: Arb={bell_res['arb_max_err']:.2e}, CNOT -{bell_res['cnot_reduction_pct']}%", flush=True)
    print(f"  QSVT Softmax Poly: L_inf={qsvt_res['arb_256b_linf_err']:.4f}, CosSim={qsvt_res['attention_head_cosine_sim_vs_classical']:.6f}", flush=True)
    n56_res = QAT.discover_n5_n6_exact_quantum_predicates(
        batch=64 if dev == "cuda" else 24,
        adam_steps=280,
        include_n6=True,
        device=dev,
    )
    for x in n56_res["discovered"]:
        print(
            f"  [n={x['n_bits']}] ANF: {x['anf']} | Q={x['quantum_queries']} < D={x['classical_det_D']} "
            f"({x['speedup']}x) | ip={x['max_cross_inner_product']:.2e}",
            flush=True,
        )

    out = {
        "device": dev,
        "bet1_lie_trotter": lt_res,
        "bet2_bilinear_tensors": bt_res,
        "bet3_willow_105": w_res,
        "bet4_quantum_attention": {
            "bell_kernel": bell_res,
            "qsvt_softmax": qsvt_res,
            "n5_n6_predicates": n56_res,
        },
        "total_seconds": round(time.time() - t0, 3),
    }
    p = ROOT / "experiments" / "exp19_gpu_all_bets_summary.json"
    p.write_text(json.dumps(out, indent=2))
    print(f"\nSaved {p} in {out['total_seconds']}s")


if __name__ == "__main__":
    main()
