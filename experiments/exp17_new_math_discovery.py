"""Exp 17: Cross-Domain Mathematical Discovery Across the Board.

    .venv/bin/python experiments/exp17_new_math_discovery.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import discover_new_math as DNM  # noqa: E402

HERE = Path(__file__).resolve().parent


def main() -> None:
    report = DNM.run_new_math_discovery()

    print(f"=== 1. DIFFERENTIAL & PHYSICS LAWS ({len(report['differential_physics'])} Arb-certified) ===")
    for item in report["differential_physics"]:
        print(f"  [{item['domain']:28s}] err={item['arb_max_err']:.1e} gates={item['eml_gates']:4d} | {item['statement']}")

    print(f"\n=== 2. SPECIAL FUNCTION & PSLQ IDENTITIES ({len(report['special_function_pslq'])} at 100-digit PSLQ) ===")
    for item in report["special_function_pslq"]:
        print(f"  [{item['family']:18s}] coeffs={item['pslq_coeffs']} | {item['discovered_identity']}")

    print(f"\n=== 3. FAST BILINEAR ARITHMETIC ALGORITHMS ({len(report['fast_bilinear_algorithms'])} discovered via PyTorch -> Arb) ===")
    for item in report["fast_bilinear_algorithms"]:
        print(
            f"  [{item['algebra']:55s}] {item['naive_mults']} -> {item['discovered_mults']} mults "
            f"(-{item['saving_pct']}%) arb={item['arb_256b_passed']} err={item['arb_max_err']:.1e} gates={item['eml_gates']}"
        )

    print(f"\n=== 4. LIE ALGEBRA CASIMIRS & 4-VARIABLE IDENTITIES ({len(report['lie_and_multivar'])} Arb-certified) ===")
    for item in report["lie_and_multivar"]:
        print(f"  [{item['family']:26s}] err={item['arb_max_err']:.1e} gates={item['eml_gates']:4d} | {item['lhs']} = {item['rhs']}")

    out_path = HERE / "exp17_new_math_summary.json"
    out_path.write_text(json.dumps(report, indent=2) + "\n")
    print(f"\nSaved {out_path} ({report['seconds']}s)")


if __name__ == "__main__":
    main()
