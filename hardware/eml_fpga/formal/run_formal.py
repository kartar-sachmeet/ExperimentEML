"""Run every formal / exhaustive check of the Gate-0 guard and write formal_summary.json.

Run from the repo root:  .venv/bin/python hardware/eml_fpga/formal/run_formal.py [--tree-smt]

1. yowasp-sby gate0_pipeline_prove  (k-induction, z3): Theorem 1 (Gate-0 soundness and
   completeness) and Theorem 2 (overflow/underflow saturation, no sign wrap) for ALL 32-bit x
   and ALL 30-bit y, over the full 3-stage pipeline.
2. yowasp-sby reachability_cover: every outcome (trap+overflow, underflow, overflow, normal)
   is reachable under the same guard as the assertions (non-vacuity).
3. Mutation tests: three seeded RTL bugs must each make the proof FAIL.
4. Exhaustive CXXRTL check of the two CSD trees against exact integer products
   (186,065,329 in-range exp inputs, all 2^28 ln inputs) plus monotonicity.
   The SMT version (tree_exact_prove) is time-boxed; run it with --tree-smt.
5. yowasp-yosys synth_ecp5 / synth_xilinx -family xcup cell counts: 0 MULT18X18D, 0 DSP48E2,
   0 $mul after proc/opt.
YoWASP tools mount only $PWD, so every path passed to them is relative to this directory.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
VENV = ROOT / ".venv" / "bin"
ENV = dict(os.environ, PATH=f"{VENV}:{os.environ.get('PATH', '')}", YOSYS="yowasp-yosys",
           SMTBMC="yowasp-yosys-smtbmc", WITNESS="yowasp-yosys-witness")
CXXRTL_INC = next((ROOT / ".venv" / "lib").glob("python3*/site-packages/yowasp_yosys/share/include/backends/cxxrtl/runtime"))

MUTANTS = {
    "M1_trap_ignores_zero_flag": ("nonpos1 <= y_word[29] | y_word[28];", "nonpos1 <= y_word[28];"),
    "M2_overflow_threshold_off_by_one": ("localparam signed [31:0] X_OV_MIN =  32'sd93032665;",
                                         "localparam signed [31:0] X_OV_MIN =  32'sd93032666;"),
    "M3_overflow_wraps_instead_of_saturating": ("assign exp_word  = overflow  ? {2'b00, 28'h7FFFFFF} :",
                                                "assign exp_word  = overflow  ? {2'b01, e_q20} :"),
}


def sby(task: str, sbyfile: str = "eml_gate0.sby", cwd: Path = HERE, timeout: int = 1200) -> dict:
    t0 = time.perf_counter()
    try:
        p = subprocess.run([str(VENV / "yowasp-sby"), "-f", sbyfile, task], cwd=cwd, env=ENV,
                           capture_output=True, text=True, timeout=timeout)
        out = p.stdout + p.stderr
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        out += "\nTIMEOUT"
    wall = time.perf_counter() - t0
    m = re.search(r"DONE \((\w+), rc=(\d+)\)", out)
    status = m.group(1) if m else ("TIMEOUT" if "TIMEOUT" in out else "UNKNOWN")
    lines = [l.split("] ", 1)[-1] for l in out.splitlines()
             if any(k in l for k in ("summary:", "DONE", "Temporal induction", "Assert failed", "reached cover"))]
    return {"task": task, "status": status, "wall_seconds": round(wall, 2), "log_excerpt": lines[-14:]}


def mutants() -> dict:
    mdir = HERE / "mutants"
    mdir.mkdir(exist_ok=True)
    src = (HERE / "eml_gate0_formal.v").read_text()
    sby_src = (HERE / "eml_gate0.sby").read_text()
    res = {}
    for name, (old, new) in MUTANTS.items():
        assert src.count(old) == 1, name
        (mdir / f"{name}.v").write_text(src.replace(old, new))
        (mdir / f"{name}.sby").write_text(sby_src.replace("eml_gate0_formal.v", f"{name}.v"))
        r = sby("gate0_pipeline_prove", f"{name}.sby", cwd=mdir)
        r["expected"] = "FAIL"
        r["killed"] = r["status"] == "FAIL"
        res[name] = r
    return res


def exhaustive() -> dict:
    y = VENV / "yowasp-yosys"
    subprocess.run([str(y), "-q", "-p", "read_verilog eml_gate0_formal.v tree_ports.v; hierarchy -top eml_tree_ports; "
                    "proc; flatten; write_cxxrtl tree_sim.cc"], cwd=HERE, env=ENV, check=True)
    subprocess.run(["g++", "-O3", "-std=c++17", f"-I{CXXRTL_INC}", "-I.", "tree_exhaustive.cc", "-o", "tree_exhaustive"],
                   cwd=HERE, check=True)
    p = subprocess.run(["./tree_exhaustive"], cwd=HERE, capture_output=True, text=True)
    r = json.loads(p.stdout.strip())
    r["returncode"] = p.returncode
    r["grade"] = "BOUNDED_FINITE_CHECK (exhaustive over the whole in-range input domain, on the CXXRTL of the RTL)"
    return r


def synth() -> dict:
    y = VENV / "yowasp-yosys"
    res = {}
    for name, cmd in {
        "pre_techmap": "read_verilog eml_gate0_formal.v; hierarchy -top eml_gate0_guard; proc; flatten; opt; tee -q -o st_pre.json stat -json",
        "ecp5": "read_verilog eml_gate0_formal.v; synth_ecp5 -top eml_gate0_guard; tee -q -o st_ecp5.json stat -json",
        "xcup": "read_verilog eml_gate0_formal.v; synth_xilinx -family xcup -top eml_gate0_guard -flatten; tee -q -o st_xcup.json stat -json",
    }.items():
        subprocess.run([str(y), "-q", "-p", cmd], cwd=HERE, env=ENV, check=True)
        fn = HERE / {"pre_techmap": "st_pre.json", "ecp5": "st_ecp5.json", "xcup": "st_xcup.json"}[name]
        st = json.loads(fn.read_text())
        fn.unlink()
        cells = st["design"].get("num_cells_by_type") or st["modules"]["\\eml_gate0_guard"]["num_cells_by_type"]
        res[name] = {k: v for k, v in sorted(cells.items())}
    res["zero_multipliers"] = (res["pre_techmap"].get("$mul", 0) == 0 and res["ecp5"].get("MULT18X18D", 0) == 0
                               and res["xcup"].get("DSP48E2", 0) == 0)
    return res


def main() -> None:
    rerun_tree = "--tree-smt" in sys.argv
    summary = {
        "module": "hardware/eml_fpga/formal/eml_gate0_formal.v :: eml_gate0_guard (3-stage pipeline)",
        "tool": "yowasp-sby (SymbiYosys) + yowasp-yosys-smtbmc 0.71, solver z3 " + subprocess.run(
            [str(VENV / "z3"), "--version"], capture_output=True, text=True).stdout.strip(),
        "theorem_1": "for ALL x[31:0], y[29:0]: in_valid at t -> at t+3 out_valid, and gate0_trap == (y zero-flag OR sign) "
                     "and result_tag == TRAP when so (sound AND complete; no silent NaN / complex value can commit untagged)",
        "theorem_2": "for ALL x: overflow_flag == (x >= 93032665 ~ 88.7229 = 128 ln 2 in Q.20) with exp_word == SAT_MAX; "
                     "underflow_flag == (x <= -93032665) with exp_word == ZERO; exp_word sign bit is 0 for every input "
                     "(saturates, never wraps); no flag fires without in_valid",
        "gate0_pipeline_prove": sby("gate0_pipeline_prove"),
        "reachability_cover": sby("reachability_cover"),
    }
    log = HERE / "eml_gate0_tree_exact_prove" / "logfile.txt"
    if rerun_tree:
        summary["tree_exact_prove_smt"] = sby("tree_exact_prove")
    elif log.exists():
        txt = log.read_text()
        m = re.search(r"DONE \((\w+), rc=(\d+)\)", txt)
        summary["tree_exact_prove_smt"] = {"task": "tree_exact_prove", "status": m.group(1) if m else "TIMEOUT_900s (z3 undecided; exactness carried by the exhaustive CXXRTL check)",
                                           "note": "z3 on the 28x21-bit constant-multiplier equivalence; time-boxed at 900 s",
                                           "log_excerpt": [l.split('] ', 1)[-1] for l in txt.splitlines() if 'DONE' in l or 'summary' in l][-6:]}
    summary["tree_exhaustive_cxxrtl"] = exhaustive()
    summary["mutation_tests"] = mutants()
    summary["synthesis_cell_counts"] = synth()
    summary["all_pass"] = (summary["gate0_pipeline_prove"]["status"] == "PASS"
                           and summary["reachability_cover"]["status"] == "PASS"
                           and summary["tree_exhaustive_cxxrtl"]["returncode"] == 0
                           and all(m["killed"] for m in summary["mutation_tests"].values())
                           and summary["synthesis_cell_counts"]["zero_multipliers"])
    (HERE / "formal_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps({k: (v.get("status") if isinstance(v, dict) and "status" in v else v)
                      for k, v in summary.items() if k not in ("theorem_1", "theorem_2", "synthesis_cell_counts", "mutation_tests")}, indent=1))
    print({k: v["status"] for k, v in summary["mutation_tests"].items()})


if __name__ == "__main__":
    main()
