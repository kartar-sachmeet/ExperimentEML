"""Compile spring-chain phase advances and replay their outputs on the four-lane EML RTL."""
import argparse
import cmath
import json
import math
from pathlib import Path
import subprocess
import sys

import numpy as np

from eml.verlet_compile import compile_verlet
from .argon_power_probe import rtl_replay
from .wave_chain import SPRING_FORCE


def run(chip):
    sys.path.insert(0, str(chip / "model"))
    import emlc

    target = emlc.TARGET_ARTY_4L
    steps = 4096
    # Sample discrete lattice modes from zero to Nyquist, including both ends.
    indices = [round(2048*j/(target.warp_threads-1)) for j in range(target.warp_threads)]
    plan = compile_verlet(SPRING_FORCE, 4096, .05, steps)
    angles = plan.angles[indices]
    phases = [cmath.exp(1j*a) for a in angles]
    reference = [cmath.exp(1j*(steps*a)) for a in angles]
    results = {}
    for name in ("repeated_square", "power", "scale_phase_exp", "wrapped_phase_exp"):
        compiler = emlc.compiler.ExprCompiler(assume_bounded_real=False)
        x = compiler.var(1)
        inputs = phases
        if name == "repeated_square":
            root = x
            for _ in range(12):
                root = compiler.mul(root, root)
        elif name == "power":
            root = compiler.pow_const(x, steps)
        elif name == "scale_phase_exp":
            inputs = [1j*a for a in angles]
            root = compiler.exp(compiler.mul(steps, x))
        else:
            inputs = [1j*math.remainder(steps*a, math.tau) for a in angles]
            root = compiler.exp(x)
        program = compiler.compile([root], lanes=target.lanes, latency=target.latency,
                                   batch=target.warp_threads)
        kernel = emlc.CompiledKernel(name, program, target, 1)
        outputs = emlc.compiler.run(program, [{1: v} for v in inputs])
        errors = [abs(emlc.model.words_to_complex(row[0])-ref) for row, ref in zip(outputs,reference)]
        finite = [e for e in errors if math.isfinite(e)]
        results[name] = {"gates_per_mode": program.gate_count, "bundles": len(program.bundles),
                         "nonfinite_outputs": len(errors)-len(finite),
                         "worst_finite_complex_error": max(finite, default=None),
                         "rtl": rtl_replay(chip, emlc, kernel, inputs)}
    # Every mode of this odd-length ring fits into one reference warp.
    # The input expression also includes a pinning spring, so the recognizer
    # must derive a different dispersion relation from the earlier experiment.
    sites = 2*target.warp_threads-1
    plan = compile_verlet("0.75*(left+right-2*center)-0.125*center", sites, .05, steps)
    kernel = plan.compile_eml_phase(emlc, target)
    program = kernel.program
    inputs = list(1j*plan.angles)
    rtl = rtl_replay(chip, emlc, kernel, inputs)
    outputs = emlc.compiler.run(program, [{1: v} for v in inputs])
    phase = np.array([emlc.model.words_to_complex(row[0]) for row in outputs])
    q, v = np.random.default_rng(312).normal(size=(2, sites))
    endpoint = plan.apply_phase(q, v, phase.real, phase.imag)
    # Independent site-by-site time stepping.
    def force(x):
        return .75*(np.roll(x, 1)+np.roll(x, -1)-2*x)-.125*x
    for _ in range(steps):
        v += (.5*plan.dt)*force(q)
        q += plan.dt*v
        v += (.5*plan.dt)*force(q)
    errors = [float(np.linalg.norm(x-y)/np.linalg.norm(y)) for x, y in zip(endpoint, (q, v))]
    if not all(e < 1e-3 for e in errors):
        raise ValueError(f"EML endpoint error: {errors}")
    endpoint_result = dict(sites=sites, reason=plan.reason, rtl=rtl,
                           relative_position_l2=errors[0], relative_velocity_l2=errors[1])
    return {"steps": steps, "mode_indices": indices, "recognized_endpoint": endpoint_result, "chip_revision": subprocess.check_output(
        ["git", "-C", chip, "rev-parse", "HEAD"], text=True).strip(), "kernels": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chip", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.chip.resolve()), indent=2, allow_nan=False))
