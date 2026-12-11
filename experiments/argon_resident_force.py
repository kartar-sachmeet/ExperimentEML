"""Run the coordinate-to-force RTL benchmark. Supply --chip and a Verilator 5 executable."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from .exp23_argon_fg_respa import C_SOURCE, HEADER_PATH


def run(chip, verilator, trajectory):
    source = Path(__file__).resolve().parent / "argon_resident"
    lane = chip / "rtl/lane"
    result = {"target_clock_hz_assumed": 100_000_000,
              "chip_revision": subprocess.check_output(["git", "-C", chip, "rev-parse", "HEAD"], text=True).strip(),
              "verilator": subprocess.check_output([verilator, "--version"], text=True).strip(),
              "shape": {"atoms": 108, "candidate_pairs": 5778, "coord_fraction_bits": 30,
                        "minimum_squared_distance": 0.75, "cutoff_squared": 6.25},
              "interface": "One scalar per clock. Box sampled on start. No overlap or board-link cost assumed.",
              "runs": {}}
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "exp23.c").write_text(C_SOURCE)
        grad = C_SOURCE[C_SOURCE.index("static void lj_grad_v"):C_SOURCE.index("/* Compute grad V")]
        (work / "fast_grad.inc").write_text(grad.replace("lj_grad_v(", "fast_grad(").replace("wrap_delta(", "fast_wrap("))
        for style in ("eml", "newton"):
            obj = work / style
            cmd = [verilator, "--cc", "--exe", "--build", "-j", "4", "-MAKEFLAGS", "OPT_FAST=-O3", "-Wno-fatal", "--top-module",
                   "argon_resident", "--Mdir", str(obj), f"-GUSE_EML={int(style=='eml')}",
                   f"-I{lane}", f"-I{chip/'build/lane'}", "-CFLAGS", f'-O3 -march=native -I{work}',
                   str(source/"argon_resident.sv"), str(lane/"eml_lane_blocks.v"),
                   str(lane/"eml_exponential.v"), str(lane/"eml_real_lane.v"), str(source/"bench.cpp")]
            shutil.copyfile(HEADER_PATH, work/HEADER_PATH.name)
            build = subprocess.run(cmd, cwd=chip, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if build.returncode:
                raise RuntimeError(build.stdout[-6000:])
            args = [obj/"Vargon_resident"]
            if trajectory and style == "eml":
                args.append("trajectory")
            log = subprocess.check_output(args, cwd=chip, text=True)
            frames = []
            for line in log.splitlines():
                if line.startswith("TRAJECTORY "):
                    _, mode, calls, cycles, rms, rdf = line.split()
                    target = "eml" if mode == "1" else "native"
                    result.setdefault("trajectory", {})[target] = {
                        "steps": 700, "device_calls": int(calls), "device_interface_cycles": int(cycles),
                        "relative_rms_energy_drift": float(rms), "rdf_l2": float(rdf),
                        "passes_exp23_thresholds": float(rms) <= 1e-5 and float(rdf) <= .05}
                if not line or not line[0].isdigit():
                    continue
                step,pairs,writes,run_cycles,reads,cpu,prep,post,rel,worst,erel = map(float,line.split())
                cycles = int(writes+run_cycles+reads)
                frames.append(dict(step=int(step), active_pairs=int(pairs), coordinate_writes=int(writes),
                                   compute_and_clear_cycles=int(run_cycles), result_reads=int(reads),
                                   total_interface_cycles=cycles, native_us=cpu, pack_us=prep, unpack_us=post,
                                   projected_us_at_100mhz=prep+post+cycles/100,
                                   break_even_mhz=cycles/(cpu-prep-post),
                                   relative_force_l2=rel, worst_force_component=worst, relative_energy_error=erel))
            if [f["step"] for f in frames] != [0,350,700]:
                raise ValueError(log)
            result["runs"][style] = frames
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chip", type=Path, required=True)
    parser.add_argument("--verilator", default="verilator")
    parser.add_argument("--trajectory", action="store_true", help="Drive all 2,800 forces of the EML trajectory through RTL")
    args = parser.parse_args()
    print(json.dumps(run(args.chip.resolve(), args.verilator, args.trajectory), indent=2, allow_nan=False))
