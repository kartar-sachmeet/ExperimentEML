"""Compare complete hybrid argon force evaluations using the four-lane chip's RTL.

Requires a built eml-chip/build/lane/verilator_mp and its Verilator headers.
Run: python -m experiments.argon_force_rtl --chip /path/to/eml-chip
"""
import argparse
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile

from .exp23_argon_fg_respa import C_SOURCE, HEADER_PATH


def write_program(api, style, width, path):
    target = api.TARGET_ARTY_4L
    ec = api.compiler.ExprCompiler(assume_bounded_real=True)
    roots = []
    for lane in range(width):
        x = ec.var(lane + 1)  # Positive squared distance for one interacting pair.
        neg_log = ec.eml(-math.inf, x)
        if style == "stock":
            outputs = [ec.pow_const(x, p) for p in (-1, -3, -6)]
        elif style == "shared_log":
            outputs = [ec.exp(ec.mul(k, neg_log)) for k in (1, 3, 6)]
        elif style in ("fused", "fused_force"):
            cube = ec.exp(ec.mul(3, neg_log))
            fourth = ec.exp(ec.mul(4, neg_log))
            # Bare potential / 4 and derivative / -12. Host applies the C4 taper.
            coefficient = fourth * (2 * cube - 1)
            outputs = [coefficient] if style == "fused_force" else [cube * (cube - 1), coefficient]
        elif style == "reciprocal":
            outputs = [ec.exp(neg_log)]
        else:
            raise ValueError(style)
        roots.extend(outputs)
    program = ec.compile(roots, lanes=target.lanes, latency=target.latency, batch=target.warp_threads)
    bundles = api.CompiledKernel(style, program, target, width).emit_bundles()
    assert program.slot_count <= 32 and len(bundles) <= 256
    rows = [[len(bundles), len(program.constant_slots), width, len(outputs), int(style == "fused_force")],
            [program.input_slots[i+1] for i in range(width)], program.output_slots]
    for word in bundles:
        rows.append([word & 0xffffffff, (word >> 32) & 0xffffffff, word >> 64])
    overwritten = {ins.destination for bundle in program.bundles for ins in bundle}
    for slot, words in program.constant_slots.items():
        rows.append([slot, *words, int(slot not in overwritten)])
    path.write_text("\n".join(" ".join(map(str,row)) for row in rows))
    return {"cold_setup_cycles": len(bundles) + target.warp_threads * len(program.constant_slots.keys() - overwritten),
            "gates_per_thread": program.gate_count, "issue_bundles": len(program.bundles),
            "pairs_per_thread": width, "results_per_pair": len(outputs)}


def run(chip):
    sys.path.insert(0, str(chip / "model"))
    import emlc

    obj = chip / "build/lane/verilator_mp"
    deps = (obj / "eml_mp_tb.d").read_text().split()
    include = next(Path(p).parent for p in deps if p.endswith("/verilated.h"))
    freq = emlc.TARGET_ARTY_4L.clock_hz
    result = {"clock_hz_assumed": freq, "chip_revision": subprocess.check_output(
        ["git", "-C", chip, "rev-parse", "HEAD"], text=True).strip(), "runs": {}}
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "exp23.c").write_text(C_SOURCE)
        grad = C_SOURCE[C_SOURCE.index("static void lj_grad_v"):C_SOURCE.index("/* Compute grad V")]
        (work / "fast_grad.inc").write_text(grad.replace("lj_grad_v(", "fast_grad(")
                                            .replace("wrap_delta(", "fast_wrap("))
        exe = work / "probe"
        subprocess.run(["g++", "-std=c++17", "-O3", "-march=native", "-I", str(work),
                        "-I", str(HEADER_PATH.parent), "-I", str(obj), "-I", str(include),
                        str(Path(__file__).with_suffix(".cpp")), str(obj / "Veml_multiprocessor__ALL.a"),
                        str(obj / "verilated.o"), str(obj / "verilated_threads.o"),
                        "-pthread", "-o", exe], check=True)
        result["programs"] = {}
        cases = [(style, width) for style in ("stock", "shared_log", "fused", "reciprocal") for width in (1, 4)]
        cases.extend([("fused_force", 4), ("reciprocal", 16)])
        for style, width in cases:
            name = style if width == 1 else f"{style}_x{width}"
            path = work / name
            info = write_program(emlc, style, width, path)
            result["programs"][name] = info
            cold_setup = info["cold_setup_cycles"]
            args = [exe, path, "trajectory"] if name == "stock" else [exe, path]
            output = subprocess.check_output(args, cwd=chip, text=True)
            if name == "stock":
                trajectory = {"stock": [], "fast_wrap": []}
                for line in output.splitlines():
                    if line.startswith("TRAJECTORY "):
                        _, variant, ms = line.split()
                        trajectory[variant].append(float(ms))
                if any(len(times) != 5 for times in trajectory.values()):
                    raise ValueError("Incomplete trajectory timing series")
                result["cpu_trajectory"] = {"steps": 700, "endpoint_bitwise_equal": True, "times_ms": trajectory,
                                            "median_ms": {k: statistics.median(v) for k, v in trajectory.items()}}
            rows = []
            for line in output.splitlines():
                if not line or not line[0].isdigit():
                    continue
                parts = line.split()
                step, pairs, compute, writes, reads, launches = map(int, parts[:6])
                cpu, prep, post, rel, worst, energy, imag, control, fast_cpu, fast_prep = map(float, parts[6:])
                cycles = compute + writes + reads + launches
                rows.append(dict(step=step, active_pairs=pairs, warps=launches, compute_cycles=compute,
                                 rf_writes=writes, rf_reads=reads, warm_cycles=cycles,
                                 cold_cycles=cycles+cold_setup, native_us=cpu, prepare_us=prep, finish_us=post,
                                 fast_wrap_native_us=fast_cpu, fast_wrap_prepare_us=fast_prep,
                                 fast_wrap_projected_us=fast_prep+post+cycles*1e6/freq,
                                 projected_serial_us=prep+post+cycles*1e6/freq,
                                 force_relative_l2=rel, max_abs_force_component_error=worst,
                                 host_control_max_abs_force_error=control, potential_relative_error=energy, max_abs_imaginary_power=imag))
            if [r["step"] for r in rows] != [0, 350, 700]:
                raise ValueError(output)
            result["runs"][name] = rows
    result["timing_basis"] = {
        "host": "Median of 31 warm calls per stage. Native reference computes forces and potential.",
        "rtl": "Actual four-lane RTL ticks. One complex RF transfer per tick. Final warp padded.",
        "projection": "Serial host prepare + warm RTL ticks at target clock + host finish. "
                      "Excludes physical host link, launch software, and overlap.",
        "accuracy": "Forces versus the independent original Exp 23 binary64 routine on identical coordinates. "
                    "Host uses real power components. Imaginary residuals reported separately.",
    }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chip", type=Path, required=True)
    print(json.dumps(run(parser.parse_args().chip.resolve()), indent=2, allow_nan=False))
