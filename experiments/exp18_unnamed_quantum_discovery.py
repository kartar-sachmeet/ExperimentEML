"""Exp 18: Exhaustive & Zero-Trust Discovery of Unnamed Exact Quantum Algorithms (Q_E(f) < D(f)).

    .venv/bin/python experiments/exp18_unnamed_quantum_discovery.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import unnamed_quantum_discovery as UQD  # noqa: E402

HERE = Path(__file__).resolve().parent


def main() -> None:
    report = UQD.discover_unnamed_quantum_algorithms(
        include_n3_exhaustive=True,
        n3_symbolic_limit=6,
        n4_scan=True,
    )

    print(f"=== 1. EXHAUSTIVE 3-BIT TOTAL BOOLEAN FUNCTIONS (D=3 -> Q_E=2 Exact Zero-Error, {len(report['n3_discovered'])} classes) ===")
    for item in report["n3_discovered"]:
        tag = "UNNAMED" if item["is_unnamed"] else item["named_status"]
        arb = f"Arb256={item['arb_max_err']:.1e} ({item['eml_gates']}g)" if item["arb_256b_certified"] else f"snapped={item['snapped_givens']} ip={item['max_cross_inner_product']:.1e}"
        print(f"  [{tag:28s}] ANF: {item['anf']:24s} | Q={item['quantum_queries']}<D={item['classical_det_D']} ({item['speedup']}x) | {arb}")

    print(f"\n=== 2. 4-BIT ZERO-TRUST TOTAL BOOLEAN FUNCTIONS (D=4 -> Q_E=2 or 3 Exact Zero-Error, {len(report['n4_discovered'])} discovered) ===")
    for item in report["n4_discovered"]:
        tag = "UNNAMED" if item["is_unnamed"] else item["named_status"]
        arb = f"Arb256={item['arb_max_err']:.1e} ({item['eml_gates']}g)" if item["arb_256b_certified"] else f"ip={item['max_cross_inner_product']:.1e}"
        print(f"  [{tag:28s}] ANF: {item['anf']:36s} | Q={item['quantum_queries']}<D={item['classical_det_D']} ({item['speedup']}x) | {arb}")

    print(f"\nCounts: {report['counts']} ({report['seconds']}s)")
    out_path = HERE / "exp18_unnamed_quantum_summary.json"
    out_path.write_text(json.dumps(report, indent=2) + "\n")
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
