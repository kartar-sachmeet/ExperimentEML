"""Advance a homogeneous periodic harmonic chain by powering its discrete Verlet map."""
import ctypes
import json
from pathlib import Path
import platform
import subprocess
import tempfile
import time

import numpy as np

from eml.verlet_compile import compile_verlet

SPRING_FORCE = "(right - center) + (left - center)"


def jump(q, v, dt, steps, *, doubling=False):
    if steps < 0:
        raise ValueError("Step count must be nonnegative")
    # Unit masses and springs. The discrete lattice Laplacian has eigenvalues -omega^2.
    omega = 2 * np.sin(np.pi * np.fft.rfftfreq(q.size))
    half = dt * omega / 2
    if np.max(np.abs(half)) >= 1:
        raise ValueError("This oscillatory formula requires dt * omega_max < 2")
    frequency = omega * np.sqrt(1 - half**2)
    if doubling:
        # M has form [[a,b],[-f^2*b,a]]. Two arrays describe every power.
        # Each square doubles the number of discrete steps it represents.
        f2 = frequency**2
        a, b = 1 - 2*half**2, np.full_like(omega, dt)
        c, drift = np.ones_like(a), np.zeros_like(b)
        count = steps
        while count:
            if count & 1:
                c, drift = c*a - f2*drift*b, c*b + drift*a
            count >>= 1
            if count:
                a, b = a*a - f2*b*b, 2*a*b
    else:
        angle = steps * 2 * np.arcsin(half)
        c, s = np.cos(angle), np.sin(angle)
        # The zero mode is free translation at constant velocity.
        drift = np.full_like(s, steps * dt)
        np.divide(s, frequency, out=drift, where=frequency != 0)
    Q, V = np.fft.rfft(q), np.fft.rfft(v)
    return (np.fft.irfft(c*Q + drift*V, n=q.size),
            np.fft.irfft(-(frequency**2)*drift*Q + c*V, n=q.size))


NATIVE = """
void verlet(double *restrict q, double *restrict v, int n, double dt, int steps) {
    if (steps == 0) return;
    // Ghost cells implement periodic boundaries. Fuse adjacent half kicks.
    for (int t = 0; t <= steps; ++t) {
        q[0] = q[n];
        q[n+1] = q[1];
        double kick = (t == 0 || t == steps) ? dt/2 : dt;
        for (int i = 1; i <= n; ++i)
            v[i] += kick * ((q[i+1]-q[i]) + (q[i-1]-q[i]));
        if (t < steps)
            for (int i = 1; i <= n; ++i) q[i] += dt*v[i];
    }
}
"""


def measure(fn):
    fn()  # warm up both implementations
    times = []
    for _ in range(7):
        start = time.perf_counter_ns()
        output = fn()
        times.append((time.perf_counter_ns() - start) / 1000)
    return float(np.median(times)), output


def benchmark():
    dt = .05
    rng = np.random.default_rng(123)
    cpu = platform.processor() or platform.machine()
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.exists():
        cpu = next((line.split(":", 1)[1].strip() for line in cpuinfo.read_text().splitlines()
                    if line.startswith("model name")), cpu)
    report = {"cpu": cpu, "numpy": np.__version__, "dt": dt, "rows": []}
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        (root / "verlet.c").write_text(NATIVE)
        subprocess.run(["cc", "-O3", "-march=native", "-shared", "-fPIC", "verlet.c",
                        "-o", "verlet.so"], cwd=root, check=True)
        verlet = ctypes.CDLL(str(root / "verlet.so")).verlet
        array = np.ctypeslib.ndpointer(dtype=np.float64, ndim=1, flags="C_CONTIGUOUS")
        verlet.argtypes = [array, array, ctypes.c_int, ctypes.c_double, ctypes.c_int]
        verlet.restype = None
        for n in (127, 1024, 4096):
            q, v = rng.normal(size=(2, n))
            for steps in (1, 64, 73, 4096):
                def native():
                    pos, vel = np.empty(n+2), np.empty(n+2)
                    pos[1:-1], vel[1:-1] = q, v
                    verlet(pos, vel, n, dt, steps)
                    return pos[1:-1], vel[1:-1]

                def recognized():
                    return compile_verlet(SPRING_FORCE, n, dt, steps).run(q, v)

                loop_us, expected = measure(native)
                recognized_us, endpoint = measure(recognized)
                recognized_error = max(np.linalg.norm(a-b)/np.linalg.norm(b) for a, b in zip(endpoint, expected))
                if not recognized_error < 1e-10:
                    raise ValueError(f"Recognized endpoint mismatch: {recognized_error}")
                jump_us, measured = measure(lambda: jump(q, v, dt, steps))
                errors = [np.linalg.norm(a-b)/np.linalg.norm(b) for a, b in zip(measured, expected)]
                power_us, powered = measure(lambda: jump(q, v, dt, steps, doubling=True))
                power_error = max(np.linalg.norm(a-b)/np.linalg.norm(b) for a, b in zip(powered, expected))
                if max(*errors, power_error) > 1e-10:
                    raise ValueError(f"Discrete endpoint mismatch: {errors}, {power_error}")
                report["rows"].append(dict(sites=n, steps=steps, native_us=loop_us,
                                           recognized_compile_and_run_us=recognized_us,
                                           recognized_speedup=loop_us/recognized_us,
                                           recognized_relative_l2_max=recognized_error,
                                           fourier_us=jump_us, speedup=loop_us/jump_us,
                                           doubling_us=power_us, doubling_squares=steps.bit_length()-1,
                                           doubling_relative_l2_max=power_error,
                                           relative_position_l2=errors[0], relative_velocity_l2=errors[1]))
    return report


if __name__ == "__main__":
    print(json.dumps(benchmark(), indent=2, allow_nan=False))
