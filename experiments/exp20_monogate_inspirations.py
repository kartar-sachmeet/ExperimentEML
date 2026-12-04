"""Experiment 20 — All 4 Monogate Inspirations End-to-End Pipeline.

Runs and persists:
1. Constructive Khovanskii Real-Zero Bounds (domain-wide Pfaffian certificates + Infinite-Zeros barrier notes)
2. F16 Signed Exp/Ln Binary Operator Census & DAG Gate Compression (256-bit Arb verified)
3. C99 & Verilog-2001 Hardware RTL Codegen for Bet 2 fast bilinear schemes + EML-4S stepper (gcc -O2 verified)
4. Machine-Audited Epistemic Ledger across Lean 4 + Arb 256-bit + Clifford + Float + Finite checks
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from eml import f16_compression as F16
from eml import hardware_codegen as HW
from eml import khovanskii as KH
from eml import ledger as LG


def main() -> None:
    t0 = time.time()
    kh = KH.certify_khovanskii_identities()
    f16 = F16.compress_discovered_circuits()
    hw = HW.generate_and_verify_hardware_kernels()

    summary = {
        "experiment": "exp20_monogate_inspirations",
        "khovanskii": kh,
        "f16_compression": f16,
        "hardware_codegen": hw,
        "seconds": round(time.time() - t0, 4),
    }

    exp_dir = ROOT / "experiments"
    out_summary = exp_dir / "exp20_inspirations_summary.json"
    out_summary.write_text(json.dumps(summary, indent=2, default=str) + "\n")

    # Build epistemic ledger AFTER writing exp20_inspirations_summary.json so C12 is populated accurately
    ledger = LG.build_epistemic_ledger()
    out_ledger = exp_dir / "exp20_ledger_summary.json"
    out_ledger.write_text(json.dumps(ledger, indent=2, default=str) + "\n")

    print(
        f"exp20 done in {summary['seconds']}s | "
        f"Khovanskii: {kh['certified_count']}/{kh['total_checked']} | "
        f"F16 max saving: -{f16['max_saving_pct']}% (arb_ok={f16['all_arb_256b_passed']}) | "
        f"HW C99: {hw['c99_test_output']} ({len(hw['verilog_rtl_files'])} Verilog modules) | "
        f"Ledger: {len(ledger['claims'])} claims, Lean sorry={ledger['lean_audit']['sorry_count']}"
    )


if __name__ == "__main__":
    main()
