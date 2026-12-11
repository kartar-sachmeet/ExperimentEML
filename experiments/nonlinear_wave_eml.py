"""Fourier drift and compiled EML kicks for a nearest-neighbor Lennard-Jones ring.

Lengths use the equilibrium bond length. Time units give the potential
U(r)=(r**-6 - 1)**2/72 unit curvature at equilibrium.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from .argon_power_probe import rtl_replay


def lengths(q):
    r = 1 + np.roll(q, -1) - q
    if not np.all(r > 0):
        raise ValueError("Particles crossed")
    return r


def tension(r):
    return (r**-7 - r**-13)/6


def divergence(t):
    return t - np.roll(t, 1)


def energy(q, v):
    return .5*np.dot(v, v) + np.sum((lengths(q)**-6 - 1)**2)/72


def verlet(q, v, duration, count):
    q, v = q.copy(), v.copy()
    h = duration/count
    a = divergence(tension(lengths(q)))
    for _ in range(count):
        v += .5*h*a
        q += h*v
        a = divergence(tension(lengths(q)))
        v += .5*h*a
    return q, v


def wave_drift(n, h):
    omega = 2*np.sin(np.pi*np.fft.rfftfreq(n))
    c = np.cos(h*omega)
    drift = h*np.sinc(h*omega/np.pi)
    kick = -omega*np.sin(h*omega)
    def advance(q, v):
        Q, V = np.fft.rfft(q), np.fft.rfft(v)
        return np.fft.irfft(c*Q+drift*V, n=n), np.fft.irfft(kick*Q+c*V, n=n)
    return advance


def split(q, v, duration, count, residual):
    q, v = q.copy(), v.copy()
    h = duration/count
    advance = wave_drift(q.size, h)
    a = divergence(residual(lengths(q)))
    for _ in range(count):
        v += .5*h*a
        q, v = advance(q, v)
        a = divergence(residual(lengths(q)))
        v += .5*h*a
    return q, v


def error(state, reference):
    return float(np.linalg.norm(np.subtract(state, reference))/np.linalg.norm(reference))


def run(chip):
    sys.path.insert(0, str(chip / "model"))
    import emlc

    target = emlc.TARGET_ARTY_4L
    n = target.warp_threads
    compiler = emlc.compiler.ExprCompiler(assume_bounded_real=True)
    r = compiler.var(1)
    t = (compiler.pow_const(r, -7)-compiler.pow_const(r, -13))*(1/6)
    program = compiler.compile([t-(r-1)], lanes=target.lanes, latency=target.latency, batch=n)
    kernel = emlc.CompiledKernel("nonlinear_bond_tension", program, target, 1)
    report = dict(chip_revision=subprocess.check_output(["git", "-C", chip, "rev-parse", "HEAD"],
                  text=True).strip(), sites=n, duration=2., excited_mode=5, gates_per_bond=program.gate_count,
                  cases=[])
    for strain in (.002, .02, .08):
        mode = 5
        q = np.sin(2*np.pi*mode*np.arange(n)/n)
        q *= strain/np.max(np.abs(lengths(q)-1))
        v = np.zeros(n)
        duration = report["duration"]
        reference = verlet(q, v, duration, 8192)
        convergence = error(verlet(q, v, duration, 4096), reference)
        if convergence > 1e-6:
            raise ArithmeticError("Reference time step too large")
        linear = wave_drift(n, duration)(q, v)
        case = dict(initial_max_strain=strain, reference_refinement_relative_l2=convergence,
                    linear_only_relative_l2=error(linear, reference), runs=[])
        initial_energy = energy(q, v)
        def second_harmonic(state):
            spectrum = np.fft.rfft(state[0])
            return float(abs(spectrum[2*mode])/abs(np.fft.rfft(q)[mode]))
        case["reference_second_harmonic"] = second_harmonic(reference)
        for count in (8, 16, 32):
            replay = strain == .08 and count == 32
            stats = dict(kicks=0, rtl_warps=0, rtl_compute_cycles=0, max_complex_force_error=0.,
                         max_imaginary=0., min_length=1., max_length=1.)
            def residual(r):
                outputs = emlc.compiler.run(program, [{1: float(x)} for x in r])
                computed = np.array([emlc.model.words_to_complex(row[0]) for row in outputs])
                if not np.all(np.isfinite(computed)):
                    raise ArithmeticError("Nonfinite compiled force")
                stats["max_complex_force_error"] = max(stats["max_complex_force_error"],
                    float(np.max(np.abs(computed-(tension(r)-(r-1))))))
                stats["max_imaginary"] = max(stats["max_imaginary"], float(np.max(np.abs(computed.imag))))
                stats["min_length"] = min(stats["min_length"], float(np.min(r)))
                stats["max_length"] = max(stats["max_length"], float(np.max(r)))
                stats["kicks"] += 1
                if replay:
                    result = rtl_replay(chip, emlc, kernel, list(r))
                    stats["rtl_warps"] += 1
                    stats["rtl_compute_cycles"] += result["cycles"]
                return computed.real
            state = split(q, v, duration, count, residual)
            double = split(q, v, duration, count, lambda r: tension(r)-(r-1))
            case["runs"].append(dict(intervals=count, hybrid_relative_l2=error(state, reference),
                double_split_relative_l2=error(double, reference), eml_vs_double_relative_l2=error(state, double),
                matched_verlet_relative_l2=error(verlet(q, v, duration, count), reference),
                endpoint_relative_energy_error=float(abs(energy(*state)/initial_energy-1)),
                second_harmonic=second_harmonic(state), **stats))
        report["cases"].append(case)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chip", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.chip.resolve()), indent=2, allow_nan=False))
