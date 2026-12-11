"""Simulate the autonomous 108-particle PEFRL and spatial Fourier RTL."""
import argparse
import filecmp
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from .exp23_argon_fg_respa import C_SOURCE, HEADER_PATH


def run(chip, verilator, buffered=False, trace=None):
    experiments = Path(__file__).resolve().parent
    src = experiments / "argon_trajectory"
    lane = chip / "rtl/lane"
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        (work / "exp23.c").write_text(C_SOURCE)
        shutil.copyfile(HEADER_PATH, work / HEADER_PATH.name)
        (work / "build").mkdir()
        (work / "build/lane").symlink_to(chip / "build/lane")
        (work / "sin_q15.hex").symlink_to(src / "sin_q15.hex")
        cmd = [verilator, "--cc", "--exe", "--build", "-j", "4", "-MAKEFLAGS",
               "OPT_FAST=-O3", "-Wno-fatal", "--top-module", "argon_trajectory",
               f"-GBUFFERED={int(buffered)}", f"-I{lane}", f"-I{chip/'build/lane'}", "-CFLAGS", f"-O3 -march=native -I{work}",
               src / "argon_trajectory.sv", experiments / "argon_resident/argon_resident.sv",
               lane / "eml_lane_blocks.v", lane / "eml_exponential.v",
               lane / "eml_real_lane.v", src / "bench.cpp"]
        build = subprocess.run(cmd, cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if build.returncode:
            raise RuntimeError(build.stdout[-8000:])
        args = [work / "obj_dir/Vargon_trajectory"]
        if trace is not None:
            args.append(trace)
        return json.loads(subprocess.check_output(args, cwd=work, text=True))


def compare(chip, verilator):
    with tempfile.TemporaryDirectory() as temp:
        baseline, candidate = (Path(temp) / name for name in ("all.trace", "buffered.trace"))
        direct = run(chip, verilator, trace=baseline)
        buffered = run(chip, verilator, buffered=True, trace=candidate)
        if baseline.stat().st_size != 700*108*6*8 or not filecmp.cmp(baseline, candidate, shallow=False):
            raise ValueError("Particle state differs between pair schedules")
        if any(direct[k] != v for k, v in buffered.items() if k != "compute_cycles"):
            raise ValueError("Trajectory diagnostics differ")
        return {"all_pairs": direct, "buffered": buffered, "matching_step_endpoints": 700}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chip", type=Path, required=True)
    parser.add_argument("--verilator", default="verilator")
    parser.add_argument("--compare-buffered", action="store_true",
                        help="Compare the full particle state after every step with the all-pairs core")
    args = parser.parse_args()
    execute = compare if args.compare_buffered else run
    print(json.dumps(execute(args.chip.resolve(), args.verilator), indent=2, allow_nan=False))
