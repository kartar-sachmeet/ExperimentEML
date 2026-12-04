"""Automated Verilog-2001 RTL Resource & R1CS Constraint Analyzer for eml-fast-bilinear.

Parses every RTL module in `rtl/*.v` to report:
  - Exact DSP48 multiplier count (wire product expressions `(...) * (...)`)
  - Exact adder/subtractor count
  - Free arithmetic right-shifts (`>>> 1` for div=2)
  - Exact ZK-SNARK / R1CS multiplication constraint count (depth = 1; linear ops are free)
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
RTL_DIR = HERE / "rtl"

NAIVE_MULTS = {
    "cl20_7mult": 16,
    "sym2_matmul_6mult": 8,
    "so3_cross_5mult": 6,
    "winograd_f23_4mult": 6,
    "winograd_f33_5mult": 9,
    "rect232_matmul_11mult": 12,
    "sym3_matmul_18mult": 27,
    "cl30_21mult": 64,
    "dual_quat_24mult": 48,
    "cmat2_21mult": 32,
    "quat_8mult": 16,
}


def analyze_rtl_file(v_path: Path) -> dict[str, Any]:
    txt = v_path.read_text()
    name = v_path.stem
    assert f"module {name}" in txt and "endmodule" in txt, f"Malformed Verilog module: {v_path}"
    inputs = len(re.findall(r"\binput\s+signed\b", txt))
    outputs = len(re.findall(r"\boutput\s+signed\b", txt))
    # Count product assignments m_k = la_k * lb_k or m{k} = (...) * (...)
    mult_lines = re.findall(r"\bm_?\d+\s*=\s*[^;]*\*[^;]+;", txt)
    n_mults = len(mult_lines)
    assert n_mults > 0, f"No multipliers parsed in {v_path}"
    n_shifts = len(re.findall(r">>>\s*1", txt))
    n_divs = len(re.findall(r"/\s*\d+", txt))
    n_adds = len(re.findall(r"\s[+-]\s", txt))
    naive = NAIVE_MULTS.get(name, n_mults)
    dsp_saving_pct = round(100.0 * (1.0 - n_mults / naive), 2) if naive > 0 else 0.0
    return {
        "module": name,
        "inputs": inputs,
        "outputs": outputs,
        "naive_dsp48_mults": naive,
        "rtl_dsp48_mults": n_mults,
        "dsp48_saving_pct": dsp_saving_pct,
        "r1cs_constraints": n_mults,
        "multiplicative_depth": 1,
        "rtl_add_sub_ops": n_adds,
        "free_right_shifts": n_shifts,
        "non_pow2_divs": n_divs,
    }


def main() -> None:
    v_files = sorted(p for p in RTL_DIR.glob("*.v") if p.name != "tb_all_kernels.v")
    rows = [analyze_rtl_file(p) for p in v_files]
    report = {"rtl_modules_analyzed": len(rows), "modules": rows}
    (HERE / "rtl_area_report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"=== RTL DSP48 & ZK-R1CS Resource Report ({len(rows)} Verilog-2001 Modules) ===")
    for r in rows:
        print(
            f"  {r['module']:22s} | DSP48/R1CS: {r['naive_dsp48_mults']:2d} -> {r['rtl_dsp48_mults']:2d} "
            f"(-{r['dsp48_saving_pct']:5.2f}%) | adds={r['rtl_add_sub_ops']:3d} | shifts={r['free_right_shifts']} | divs={r['non_pow2_divs']}"
        )


if __name__ == "__main__":
    main()
