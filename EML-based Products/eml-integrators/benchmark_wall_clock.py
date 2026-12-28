"""Local CPU time to accuracy and HMC throughput. See README for cost conventions."""
import os

if __name__ == "__main__":
    for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[key] = "1"

import json
import platform
from pathlib import Path
from statistics import median
from time import perf_counter_ns

import numpy as np
import scipy
from scipy.integrate import solve_ivp
from scipy.linalg import expm
import torch

from benchmark_mlip_and_hmc import _heisenberg_blocks, effective_sample_size, schedule_unitary
from eml_integrators import SplittingScheme, get_scheme
from mlip_integrator import _fg4a_step, _gradient, symplectic_step_torch
from trotter_adapters import trotter_schedule


# Omelyan et al. 4MN5FV (kick first), hep-lat/0505020 eqs. 24-25.
theta, rho, lam, mu = 0.08398315262876693, 0.2539785108410595, 0.6822365335719091, -0.03230286765269967
OMF = SplittingScheme("OMF4", 4,
    (0., rho, mu, 1 - 2*(rho + mu), mu, rho, 0.),
    (theta, lam, .5-theta-lam, .5-theta-lam, lam, theta),
    "LITERATURE_BASELINE", None, "4MN5FV")
# Blanes & Moan (2002), six-stage ABA scheme.
a, b, c = .0792036964311957, .353172906049774, -.0420650803577195
d, e = .209515106613362, -.143851773179818
BM = SplittingScheme("BM4", 4, (a, b, c, 1-2*(a+b+c), c, b, a),
                     (d, e, .5-d-e, .5-d-e, e, d), "LITERATURE_BASELINE", None, "ABA")
SPLITS = {name: get_scheme(name) for name in ("PEFRL", "EML-RKN-4S", "EML-5S")}
SPLITS.update(BM4=BM, OMF4=OMF)
CLASSICAL = ["Velocity Verlet", *SPLITS, "FG-4A"]
QUANTUM = {**SPLITS, "Suzuki-4": get_scheme("SUZUKI-4"), "Strang": get_scheme("VERLET")}
REPEATS = 4
SEED = 20261221


def measure(jobs, repeats=REPEATS):
    """One untimed warmup per job, then forward/reverse paired passes."""
    for job in jobs.values():
        job()
    samples = {key: [] for key in jobs}
    values = {}
    for i in range(repeats):
        for key in (reversed(jobs) if i % 2 else jobs):
            start = perf_counter_ns()
            result = jobs[key]()
            samples[key].append((perf_counter_ns() - start) / 1e9)
            values[key] = result
    return [(key, values[key], dict(seconds=median(times), trials_s=times))
            for key, times in samples.items()]


def plan(name, budget):
    # Kick-first schemes have one extra endpoint evaluation per trajectory.
    if name in ("Velocity Verlet", "OMF4", "FG-4A"):
        stages = {"Velocity Verlet": 1, "OMF4": 5, "FG-4A": 2}[name]
        steps = (budget - 1) // stages
        calls = stages * steps + 1
    else:
        stages = SPLITS[name].stages
        steps = budget // stages
        calls = stages * steps
    if not steps:
        raise ValueError("Insufficient force budget")
    return dict(steps=steps, force_calls=calls, hvp_calls=steps if name == "FG-4A" else 0)


def propagate(name, q, p, energy, horizon, steps):
    dt = horizon / steps
    if name == "FG-4A":
        grad = None
        for _ in range(steps):
            q, p, grad = _fg4a_step(q, p, energy, dt, 1., grad)
    elif name in ("Velocity Verlet", "OMF4"):
        drifts, kicks = ((1.,), (.5, .5)) if name == "Velocity Verlet" else (OMF.a[1:-1], OMF.b)
        p = p - dt * kicks[0] * _gradient(q, energy)
        for i in range(steps):
            for j, drift in enumerate(drifts, 1):
                q = q + dt * drift * p
                weight = kicks[j]
                if j == len(drifts) and i + 1 < steps:
                    weight += kicks[0]
                p = p - dt * weight * _gradient(q, energy)
    else:
        for _ in range(steps):
            q, p = symplectic_step_torch(q, p, energy, dt, SPLITS[name])
    return q, p


def summarize(rows, cost, targets):
    for row in rows:
        for axis in ("seconds", cost):
            row["pareto_" + axis] = not any(
                other[axis] <= row[axis] and other["error"] <= row["error"]
                and (other[axis] < row[axis] or other["error"] < row["error"])
                for other in rows)
    hits = {}
    for target in targets:
        hits[str(target)] = {
            name: min((r["seconds"] for r in rows if r["scheme"] == name
                       and r["error"] <= target), default=None)
            for name in sorted({r["scheme"] for r in rows})}
    return dict(rows=rows, best_seconds_at_target=hits)


def oscillator():
    q = torch.linspace(.1, 1., 16, dtype=torch.float64)
    p = q.flip(0) / 2
    horizon = 3.
    def energy(x):
        return (.5*x.square() + .25*x**4).sum()

    def rhs(_, y):
        x, v = np.split(y, 2)
        return np.r_[v, -x-x**3]

    ref = solve_ivp(rhs, (0, horizon), np.r_[q, p], method="DOP853", rtol=1e-13, atol=1e-15)
    if not ref.success:
        raise RuntimeError(ref.message)
    exact = ref.y[:, -1]
    rows = []
    for cap in (61, 121, 241):
        jobs = {name: lambda n=name: propagate(n, q, p, energy, horizon, plan(n, cap)["steps"])
                for name in CLASSICAL}
        for name, state, timing in measure(jobs):
            error = np.linalg.norm(torch.cat(state).numpy() - exact) / np.linalg.norm(exact)
            rows.append(dict(scheme=name, cap=cap, **plan(name, cap), error=float(error), **timing))
    return summarize(rows, "force_calls", (1e-4, 1e-6, 1e-8))


def quantum():
    h1, h2 = _heisenberg_blocks()
    horizon = 1.
    exact = expm(-1j * horizon * (h1 + h2))
    rows = []
    for cap in (41, 81, 121, 241, 481):
        schedules = {name: trotter_schedule(sc, horizon, (cap-1)//(2*(5 if sc is OMF else sc.stages)))
                     for name, sc in QUANTUM.items()}
        jobs = {name: lambda s=s: schedule_unitary(h1, h2, s) for name, s in schedules.items()}
        for name, matrix, timing in measure(jobs):
            error = np.linalg.norm(matrix - exact, 2)
            rows.append(dict(scheme=name, cap=cap, layers=len(schedules[name]),
                             error=float(error), **timing))
    return summarize(rows, "layers", (1e-3, 1e-4, 1e-5, 1e-6))


def chain(name, draws, burn, cap):
    rng = torch.Generator().manual_seed(SEED)
    precision = torch.logspace(0, 2, 16, dtype=torch.float64)
    def energy(x):
        return .5 * (precision * x.square()).sum()

    def total(x, v):
        return energy(x) + .5 * v.square().sum()

    steps = plan(name, cap)["steps"]
    q = torch.zeros_like(precision)
    states = []
    accepted = 0
    for i in range(burn + draws):
        p = torch.randn(q.shape, dtype=q.dtype, generator=rng)
        x, v = propagate(name, q, p, energy, .8, steps)
        delta = total(x, v) - total(q, p)
        u = torch.rand((), dtype=q.dtype, generator=rng)
        if torch.isfinite(delta) and torch.log(u) < -delta:
            q = x
            accepted += i >= burn
        if i >= burn:
            states.append(q)
    return torch.stack(states).numpy(), accepted / draws


def hmc(draws=512, burn=64, cap=31):
    rows = []
    jobs = {n: lambda name=n: chain(name, draws, burn, cap) for n in CLASSICAL}
    for name, (states, acceptance), timing in measure(jobs):
        ess = min(map(effective_sample_size, states.T))
        rows.append(dict(scheme=name, per_transition=plan(name, cap), acceptance=acceptance,
                         min_ess=ess, ess_per_second=ess/timing["seconds"], **timing))
    return dict(draws=draws, burn=burn, force_cap=cap, seed=SEED, rows=rows)


if __name__ == "__main__":
    torch.set_num_threads(1)
    summary = dict(epistemic_grade="BOUNDED_FINITE_CHECK", platform=platform.platform(),
                   python=platform.python_version(), torch=torch.__version__, numpy=np.__version__,
                   scipy=scipy.__version__, threads=1, repeats=REPEATS, warmups=1,
                   oscillator=oscillator(), heisenberg=quantum(), gaussian=hmc())
    Path(__file__).with_name("wall_clock.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n")
