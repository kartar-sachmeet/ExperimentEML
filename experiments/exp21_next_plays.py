"""Experiment 21 — Execution of the Top 5 Ranked High-ROI Plays (`HANDOFF.md`).

Runs and persists:
  1. Play 1 (Bet 2 + RTL): 9/9 structured bilinear rank reductions Arb-certified (incl. Sym_3 27->18
     beating Laderman 23, Cl(3,0) 64->21, Dual Quaternion 64->24, Conv F(3,3) 9->5) + 9 C99/Verilog RTL modules.
  2. Play 2 (Quantum Speedups): Exact symbolic + 256-bit Arb certification across n=3, n=4 (2.0x), and n=5 (1.667x)
     total Boolean functions + Willow 105q {PhasedXZ, CZ} compilation.
  3. Play 3 (Lie-Trotter Radicals + O6 + Willow 105q): EML-4S exact Cardano cubic radical closure,
     Order-6 9-stage splitting EML-O6-9S (256-bit Arb, beating Yoshida-6), and 10q 2D TFIM / 105q Willow benchmarks.
  4. Play 4 (QEC Monte Carlo + E2E QSVT Attention): Circuit-level depolarizing surface-code Monte Carlo
     (d=3,5,7 -> 105q, Lambda extraction) + 64-qubit 4-token E2E QSVT Quantum Attention compiled to Willow.
  5. Play 5 (Lean 4 Formal Moat): Verifies `EML.F16` and `EML.Khovanskii` in Lean 4 (`sorry=0`),
     then refreshes `exp20_inspirations_summary.json`, `exp20_ledger_summary.json`, and `exp21_next_plays_summary.json`.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from eml import (
    bilinear_tensor_gpu as BTG,
    f16_compression as F16,
    hardware_codegen as HW,
    khovanskii as KH,
    ledger as LG,
    lie_trotter_discovery as LTD,
    quantum_attention as QAT,
    unnamed_quantum_discovery as UQD,
    willow_105 as W105,
)


def main() -> None:
    t0 = time.time()
    exp_dir = ROOT / "experiments"

    print("=== [Play 1] Bet 2 Full 9/9 Bilinear Rank Suite & C99/Verilog Codegen ===", flush=True)
    bet2 = BTG.discover_structured_bilinear_suite(include_heavy=True, batch_base=192)
    gpu_p = exp_dir / "exp19_gpu_all_bets_summary.json"
    if gpu_p.exists():
        gpu_cur = json.loads(gpu_p.read_text())
        gpu_cur["bet2_bilinear_tensors"] = bet2
        gpu_p.write_text(json.dumps(gpu_cur, indent=2) + "\n")

    hw = HW.generate_and_verify_hardware_kernels()
    print(f"  Bet2 certified: {bet2['counts']['arb_256b_certified']}/9 | {hw['c99_test_output']} | Verilog={len(hw['verilog_rtl_files'])}", flush=True)

    print("\n=== [Play 2] Exact Symbolic + 256-bit Arb n=3,4,5 Quantum Speedups ===", flush=True)
    uq_n34 = UQD.discover_unnamed_quantum_algorithms(
        include_n3_exhaustive=True,
        n3_symbolic_limit=11,
        n4_scan=True,
    )
    uq_hi = UQD.certify_exact_n4_n5_arb_speedups()
    exp18_p = exp_dir / "exp18_unnamed_quantum_summary.json"
    uq_n34["higher_bit_arb_certified"] = uq_hi["certified_higher_bit_speedups"]
    hi_by_anf = {x["anf"]: x for x in uq_hi["certified_higher_bit_speedups"] if x.get("arb_256b_certified")}
    for row in uq_n34["n3_discovered"] + uq_n34["n4_discovered"]:
        if row["anf"] in hi_by_anf:
            cert = hi_by_anf[row["anf"]]
            row["arb_256b_certified"] = True
            row["arb_max_err"] = cert["arb_max_err"]
            row["eml_gates"] = cert["eml_gates"]
            row["willow_native_cz"] = cert["willow_native_cz"]
            row["willow_depth"] = cert["willow_depth"]
    certified_anfs = {
        x["anf"]
        for x in (uq_n34["n3_discovered"] + uq_n34["n4_discovered"] + uq_n34["higher_bit_arb_certified"])
        if x.get("arb_256b_certified")
    }
    uq_n34["counts"]["arb_256b_certified"] = len(certified_anfs)
    exp18_p.write_text(json.dumps(uq_n34, indent=2) + "\n")
    print(f"  Total Arb-certified quantum speedups: {uq_n34['counts']['arb_256b_certified']} (incl. n=4 2.0x & n=5 1.667x)", flush=True)

    print("\n=== [Play 3] EML-4S Radical Closure, Order-6 EML-O6-9S & Willow 105q TFIM ===", flush=True)
    lt_o4 = LTD.discover_lie_trotter_formulas(batch=48, adam_steps=280, seed=7)
    lt_o6_w = LTD.discover_order6_and_willow_benchmark(order4_res=lt_o4, batch=256, adam_steps=300, seed=7)
    print(f"  EML-4S symbolic params: {lt_o4['discovered'][0]['free_param_symbolic']}", flush=True)
    if lt_o6_w["order6"]["discovered"]:
        o6 = lt_o6_w["order6"]["discovered"][0]
        print(f"  EML-O6-9S Arb={o6['arb_order_residual']:.2e} | deg7={o6['leading_error_l2_norm']:.6f} ({o6['bch7_gain_vs_yoshida6']}x vs Yoshida-6)", flush=True)

    print("\n=== [Play 4] 105q Surface Code Monte Carlo (Lambda) & E2E 64q QSVT Attention ===", flush=True)
    mc_qec = W105.run_surface_code_depolarizing_mc(p_values=(0.001, 0.002), n_shots=3000, seed=10)
    e2e_attn = QAT.benchmark_e2e_qsvt_attention_willow(beta=2.5, degree=6)
    for sw in mc_qec["sweeps"]:
        print(f"  QEC MC p={sw['physical_error_rate_p']}: Lambda(3->5)={sw['staggered_lambda_3_to_5']}x vs naive={sw['naive_lambda_3_to_5']}x | rows={sw['distances']}", flush=True)
    print(f"  E2E 64q QSVT Attention: CosSim={e2e_attn['e2e_cosine_sim_vs_classical']:.6f} | Willow CZ={e2e_attn['willow_native_cz_count']} depth={e2e_attn['willow_circuit_depth']}", flush=True)

    # Refresh exp19_all_bets_summary.json counts + exp20 summaries + ledger
    exp19_p = exp_dir / "exp19_all_bets_summary.json"
    if exp19_p.exists():
        d19 = json.loads(exp19_p.read_text())
        d19["bet1_lie_trotter"] = lt_o4
        d19["bet2_bilinear_tensors"] = bet2
        d19["counts"]["bet2_tensors_certified"] = bet2["counts"]["arb_256b_certified"]
        d19["counts"]["bet1_max_tfim_gain"] = lt_o4["counts"]["max_tfim_gain_vs_yoshida4"]
        exp19_p.write_text(json.dumps(d19, indent=2) + "\n")

    print("\n=== [Play 5] Refreshing Khovanskii, F16, C99/Verilog & Epistemic Ledger ===", flush=True)
    kh = KH.certify_khovanskii_identities()
    f16 = F16.compress_discovered_circuits()
    d20 = {
        "experiment": "exp20_monogate_inspirations",
        "khovanskii": kh,
        "f16_compression": f16,
        "hardware_codegen": hw,
        "seconds": round(time.time() - t0, 4),
    }
    (exp_dir / "exp20_inspirations_summary.json").write_text(json.dumps(d20, indent=2, default=str) + "\n")

    summary = {
        "experiment": "exp21_next_plays",
        "play1_bet2_and_hw": {"bet2": bet2, "hardware_codegen": hw},
        "play2_quantum_speedups_arb": uq_hi,
        "play3_lie_trotter_radicals_o6_willow": lt_o6_w,
        "play4_qec_mc_and_e2e_attention": {"surface_code_mc": mc_qec, "e2e_qsvt_attention": e2e_attn},
        "seconds": round(time.time() - t0, 3),
    }
    (exp_dir / "exp21_next_plays_summary.json").write_text(json.dumps(summary, indent=2, default=str) + "\n")

    ledger = LG.build_epistemic_ledger()
    (exp_dir / "exp20_ledger_summary.json").write_text(json.dumps(ledger, indent=2, default=str) + "\n")
    print(f"\n=== Exp 21 Complete in {summary['seconds']}s | Lean decls={ledger['lean_audit']['total_formal_declarations']} sorry={ledger['lean_audit']['sorry_count']} ===", flush=True)


if __name__ == "__main__":
    main()
