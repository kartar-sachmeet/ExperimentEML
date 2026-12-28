"""Compare fast and reference Verilog after Yosys Xilinx 7-series mapping."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

from eml_fast_bilinear import KERNELS
from rtl_area_report import RTL_DIR, analyze_rtl_file
from zk_gadgets import extract_form, linear_expression

HERE = Path(__file__).resolve().parent
PRE_FIX = "c41bd016deab8833761656c1426380485a382e01"
CORRECTED = ("cl20_7mult", "cl30_21mult", "dual_quat_24mult", "sym2_matmul_6mult",
             "winograd_f23_4mult", "winograd_f33_5mult")
REPRESENTATIVE = ("cl30_21mult", "sym3_matmul_18mult", "sym4_matmul_44mult", "mat333_23mult")


def reference_rtl(name: str) -> str:
    _, _, na, nb, no, _ = KERNELS[name]
    form = extract_form(name, reference=True)
    ports = ["input clk"]
    ports.extend(f"input signed [31:0] a{i}" for i in range(na))
    ports.extend(f"input signed [31:0] b{i}" for i in range(nb))
    ports.extend(f"output reg signed [63:0] out{i}" for i in range(no))
    lines = [f"module {name}_ref (", "    " + ",\n    ".join(ports), ");"]
    for i, (u, v) in enumerate(zip(form.U, form.V, strict=True)):
        a = linear_expression(u, lambda j: f"a{j}")
        b = linear_expression(v, lambda j: f"b{j}")
        lines.append(f"    wire signed [63:0] m{i} = ({a}) * ({b});")
    lines.append("    always @(posedge clk) begin")
    for j, w in enumerate(form.W):
        expr = linear_expression(w, lambda i: f"m{i}")
        lines.append(f"        out{j} <= {expr};")
    return "\n".join([*lines, "    end", "endmodule", ""])


def synthesize(command: list[str], directory: Path, top: str) -> dict:
    script = f"read_verilog {top}.v; synth_xilinx -family xc7 -top {top}; write_json mapped.json"
    subprocess.run(command + ["-Q", "-q", "-p", script], cwd=directory,
                   check=True, capture_output=True, text=True, timeout=180,
                   env={**os.environ, "TMPDIR": "."})
    cells = json.loads((directory / "mapped.json").read_text())["modules"][top]["cells"]
    types = Counter(cell["type"] for cell in cells.values())
    return {
        "DSP48E1": types["DSP48E1"],
        "LUTs": sum(types[f"LUT{i}"] for i in range(1, 7)),
        "total_cells": len(cells),
        "cell_types": dict(sorted(types.items())),
    }


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--paired", action="store_true", help="compare corrected RTL against Git pre-fix revision")
    paired = parser.parse_args().paired
    report = {"epistemic_grade": "AST_ESTIMATE_ONLY", "family": "xc7", "attempt_errors": []}
    commands = [] if paired else [["nix", "shell", "nixpkgs#yosys", "-c", "yosys"]]
    if local := shutil.which("yosys"):
        commands.append([local])
    rows = []
    with tempfile.TemporaryDirectory(prefix=".yosys-", dir=HERE) as temp:
        work = Path(temp)
        for command in commands:
            try:
                version = subprocess.run(command + ["-V"], cwd=work, check=True, capture_output=True,
                                         text=True, timeout=45).stdout.strip()
                candidate_rows = []
                for name in CORRECTED if paired else REPRESENTATIVE:
                    shutil.copyfile(RTL_DIR / f"{name}.v", work / f"{name}.v")
                    (work / f"{name}_ref.v").write_text(reference_rtl(name))
                    candidate_rows.append({
                        "kernel": name,
                        "fast": synthesize(command, work, name),
                        "reference": synthesize(command, work, f"{name}_ref"),
                    })
                    if paired:
                        row = candidate_rows[-1]
                        path = work / f"{name}.v"
                        row["fast"]["rtl_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
                        path.write_bytes(subprocess.check_output(
                            ["git", "show", f"{PRE_FIX}:./rtl/{name}.v"], cwd=HERE))
                        row["pre_fix_fast"] = synthesize(command, work, name)
                        row["pre_fix_fast"]["rtl_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
            except (OSError, subprocess.SubprocessError) as exc:
                detail = (getattr(exc, "stderr", None) or str(exc))
                if isinstance(detail, bytes):
                    detail = detail.decode(errors="replace")
                report["attempt_errors"].append(detail.strip())
                continue
            rows = candidate_rows
            report.update(epistemic_grade="YOSYS_XILINX_SYNTHESIS", yosys_version=version)
            break

    if paired:
        if not rows:
            raise SystemExit(f"Paired mapping requires Yosys on PATH and Git history: {report['attempt_errors']}")
        report["pre_fix_revision"] = PRE_FIX
    if not rows:
        for name in REPRESENTATIVE:
            source = analyze_rtl_file(RTL_DIR / f"{name}.v")
            rows.append({
                "kernel": name,
                "fast_source_products": source["rtl_dsp48_mults"],
                "reference_source_products": source["naive_dsp48_mults"],
            })
    report["kernels"] = rows
    output = "yosys_synthesis_report.json" if paired else "yosys_representative.json"
    (HERE / output).write_text(json.dumps(report, indent=2) + "\n")
    print(f"{report['epistemic_grade']} kernels={len(rows)}")
    for row in rows:
        if "fast" in row:
            print(row["kernel"], *(f"{key} {row['reference'][key]} -> {row['fast'][key]}"
                                  for key in ("DSP48E1", "LUTs", "total_cells")), sep=" | ")
        else:
            print(f"{row['kernel']} | source products {row['reference_source_products']} -> {row['fast_source_products']}")


if __name__ == "__main__":
    main()
