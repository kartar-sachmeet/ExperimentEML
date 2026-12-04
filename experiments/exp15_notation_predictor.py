"""Exp 15: Multi-Notation Layer Predictor across Clifford, Dirac Bra-Ket, and Quantum Circuits.

    .venv/bin/python experiments/exp15_notation_predictor.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import notation_predictor as NP  # noqa: E402

HERE = Path(__file__).resolve().parent


def main() -> None:
    cl = NP.predict_clifford_identities(max_ops=2, max_terms=900, verify_limit=48, seed=2026)
    dr = NP.predict_dirac_identities(max_ops=3, max_terms=750, verify_limit=48, seed=2026)
    qa = NP.predict_quantum_identities(max_depth=3, max_words=950, verify_limit=52, include_algorithms=True)

    print(f"=== 1. CLIFFORD Cl(3,0) + Cl(1,3) ({len(cl['verified'])} Arb-certified, {cl['terms_explored']} explored, {cl['seconds']}s) ===")
    for item in cl["verified"]:
        print(f"  [{item['subfamily']:12s}] err={item['arb_max_err']:.1e} gates={item['eml_gates']:4d} | {item['lhs']} = {item['rhs']}")

    print(f"\n=== 2. DIRAC BRA-KET ({len(dr['verified'])} Arb-certified, {dr['terms_explored']} explored, {dr['seconds']}s) ===")
    for item in dr["verified"]:
        print(f"  [{item['alg_type']:6s}] err={item['arb_max_err']:.1e} gates={item['eml_gates']:4d} | {item['lhs']} = {item['rhs']}")

    print(f"\n=== 3. QUANTUM GATE ALGEBRA ({len(qa['verified'])} Arb-certified: {qa['exact_count']} exact, {qa['mod_phase_count']} mod-U(1), {qa['terms_explored']} words, {qa['seconds']}s) ===")
    for item in qa["verified"]:
        tag = "EXACT" if item["exact_equality"] else f"MOD U(1) φ={item['global_phase']}"
        print(f"  [{item['subfamily']:17s} | {tag:18s}] err={item['arb_max_err']:.1e} gates={item['eml_gates']:4d} | {item['lhs']} = {item['rhs']}")

    print(f"\n=== 4. QUANTUM ALGORITHMS SYNTHESIZED ({len(qa['algorithms'])}) ===")
    for a in qa["algorithms"]:
        print(f"  [{a['name']:20s}] depth={a['depth']} fid={a['fidelity']:.6f} arb={a['arb_verified']} err={a['arb_max_err']:.1e} gates={a['eml_gates']} | {' -> '.join(a['gates'])}")

    summary = {
        "clifford": cl,
        "dirac": dr,
        "quantum": qa,
        "totals": {
            "clifford_verified": len(cl["verified"]),
            "dirac_verified": len(dr["verified"]),
            "quantum_gate_verified": len(qa["verified"]),
            "quantum_algorithms": len(qa["algorithms"]),
        },
    }
    out_path = HERE / "exp15_notation_identities_summary.json"
    out_path.write_text(json.dumps(summary, indent=2) + "\n")
    print(f"\nSaved {out_path}")


if __name__ == "__main__":
    main()
