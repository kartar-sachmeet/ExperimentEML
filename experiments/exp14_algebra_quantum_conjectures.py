"""Exp 14: Typed Algebraic/Bra-Ket/Clifford Discovery, Quantum Algorithm Synthesis,
and Unproven Mathematical Conjectures EML Checker.

    .venv/bin/python experiments/exp14_algebra_quantum_conjectures.py
"""
from __future__ import annotations

import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import algebra_layer as AL, conjecture_checker as CC, quantum_algo as QA  # noqa: E402

HERE = Path(__file__).resolve().parent


def main():
    t0 = time.time()

    print("=== 1. Typed Algebraic + Dirac Bra-Ket + Quaternion + Clifford Cl(3,0) Discovery ===", flush=True)
    mined = AL.mine_typed_algebra_identities()
    cert = AL.certify_typed_identities_in_arb(mined["discovered"], prec=256)
    print(f"Discovered {cert['total']} typed identities | Arb 256-bit certified={cert['arb_passed']}/{cert['total']}", flush=True)
    for r in cert["records"]:
        print(f"  [{r['family']:14s} | {r['alg_type']:6s}] arb={r['arb_256b_passed']} "
              f"(err={r['arb_max_err']:.1e}, gates={r['eml_gates']}): {r['lhs']} = {r['rhs']}", flush=True)

    print("\n=== 2. Quantum Algorithm Discovery & Synthesis (EML CMatrix + Arb 256-bit) ===", flush=True)
    algos = QA.discover_quantum_algorithms()
    for a in algos:
        print(f"  [{a.name:20s}] depth={a.depth} fid={a.fidelity:.6f} arb={a.arb_verified} "
              f"(err={a.arb_max_err:.1e}, gates={a.eml_gates}) | gates={' -> '.join(a.gates)}", flush=True)

    print("\n=== 3. Unproven Conjectures EML Tree Encoding & Finite/100-Digit PSLQ Checker ===", flush=True)
    reports = CC.run_conjecture_suite()
    for rep in reports:
        print(f"  [{rep.name}] ({rep.status}, gates={rep.eml_gates}): {rep.verdict_summary}", flush=True)

    out = {
        "typed_algebra_discovery": cert,
        "quantum_algorithms": [asdict(a) for a in algos],
        "unproven_conjectures": [asdict(r) for r in reports],
        "seconds": round(time.time() - t0, 2),
    }
    out_path = HERE / "exp14_frontiers_summary.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n")
    print(f"\nwrote {out_path} ({out['seconds']}s)", flush=True)


if __name__ == "__main__":
    main()
