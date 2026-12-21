"""Compare generic LUT6 depth, excluding FFs. No placement, routing or MHz model."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[3]
D = Path(__file__).resolve().parent.relative_to(ROOT)
READ = f"read_verilog {D}/champion_bwd_cell.v {D}/claude/b1i_arith.v {D}/adder_timing.v; "


def yosys_path():
    path = os.environ.get("YOSYS") or shutil.which("yosys")
    if path:
        return path
    # Offline Nix hosts may have the tool installed outside PATH.
    return next(iter(sorted(Path("/nix/store").glob("*-yosys-0.69/bin/yosys"))), None)


def run(yosys, script):
    proc = subprocess.run([yosys, "-p", READ + script], cwd=ROOT, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=25)
    if proc.returncode or "End of script." not in proc.stdout:
        raise RuntimeError(proc.stdout[-1500:])
    return proc.stdout


def measure(yosys, top):
    log = run(yosys, f"synth -top {top} -flatten -noabc; abc -lut 6; clean; "
                     "check -assert; ltp -noff")
    path = re.search(rf"Longest topological path in {top} [(]length=(\d+)[)]:", log)
    cells = re.search(r"ABC RESULTS:\s+\$lut cells:\s+(\d+)", log)
    if not path or not cells:
        raise RuntimeError(f"missing mapped depth or LUT count for {top}")
    return dict(levels=int(path[1]), luts=int(cells[1]))


def compare(yosys):
    proof = run(yosys, "prep -flatten -top trainer_add_miter; "
                       "sat -seq 4 -prove-skip 2 -prove same 1 -verify -show-inputs")
    if "SAT proof finished - no model found: SUCCESS!" not in proof:
        raise RuntimeError("missing sequential equivalence proof")
    tops = ("trainer_add1", "b1i_add_comb", "b1i_add2")
    return dict(yosys=re.search(r"Yosys (\S+) [(]git sha1 (\w+)", proof).groups(),
                sat_checked_steps=[3, 4],
                generic_lut6={top: measure(yosys, top) for top in tops})


if __name__ == "__main__":
    tool = yosys_path()
    if not tool:
        raise SystemExit("Set YOSYS to a native Yosys executable with ABC")
    print(json.dumps(compare(tool), indent=2))
