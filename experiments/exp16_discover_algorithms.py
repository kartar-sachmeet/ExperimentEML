"""Exp 16: Automated Discovery of New Quantum & Symbolic Algorithms
(Oracle-Advantage Hunter + PyTorch Angle/PSLQ Rounding + T/CNOT Compiler Optimizer).

    .venv/bin/python experiments/exp16_discover_algorithms.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import algo_discovery as AD  # noqa: E402

HERE = Path(__file__).resolve().parent


def main() -> None:
    report = AD.run_algorithm_discovery(verify_limit=24)

    print(f"=== 1. ORACLE-ADVANTAGE HUNTER ({len(report['oracle_advantage'])} circuits exceeding classical query bounds) ===")
    for item in report["oracle_advantage"]:
        print(
            f"  [{item['task']:40s}] Q={item['quantum_queries']} vs Classical={item['classical_det_bound']} "
            f"({item['speedup_ratio']}x) oracles={item['oracles_verified']} arb={item['arb_256b_passed']} "
            f"(err={item['arb_max_err']:.1e}, gates={item['eml_gates']}) | {' -> '.join(item['discovered_circuit'])}"
        )

    print(f"\n=== 2. PYTORCH + 50-DIGIT PSLQ SYMBOLIC ALGORITHMS ({len(report['pytorch_pslq_symbolic'])} exact closed-form laws) ===")
    for item in report["pytorch_pslq_symbolic"]:
        print(
            f"  [{item['task']:46s}] numeric={item['discovered_numeric_angles']} -> "
            f"PSLQ={item['pslq_symbolic_angles']} obj={item['objective_value']} (target={item['exact_symbolic_target']}) "
            f"arb={item['arb_256b_passed']} (err={item['arb_max_err']:.1e}, gates={item['eml_gates']})"
        )

    print(f"\n=== 3. MINIMUM-RESOURCE COMPILER REDUCTIONS ({len(report['resource_reductions'])} T/CNOT savings rules) ===")
    for item in report["resource_reductions"]:
        mode = "EXACT" if item["exact_equality"] else "MOD U(1)"
        print(
            f"  [{item['subfamily']:19s} | -{item['gates_saved']} {item['resource_metric']:10s} | {mode:8s}] "
            f"err={item['arb_max_err']:.1e} | {item['expensive_lhs']}  ==>  {item['cheaper_rhs']}"
        )

    out_path = HERE / "exp16_discovered_algorithms_summary.json"
    out_path.write_text(json.dumps(report, indent=2) + "\n")
    print(f"\nSaved {out_path} ({report['seconds']}s)")


if __name__ == "__main__":
    main()
