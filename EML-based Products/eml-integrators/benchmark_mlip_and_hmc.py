"""Reproducible float64 benchmarks for the v1.1 integrators."""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
from scipy.linalg import expm

from benchmark_real_world import _tfim_blocks
from eml_integrators import get_scheme, hmc_step
from mlip_integrator import _fg4a_step, symplectic_step_torch
from trotter_adapters import trotter_schedule


def benchmark_mlip():
    import torch

    torch.manual_seed(21)
    dtype = torch.float64
    lattice = torch.arange(4, dtype=dtype) * 1.35
    q0 = torch.cartesian_prod(lattice, lattice, lattice)
    box = 5.4
    p0 = 0.25 * torch.randn_like(q0)
    p0 -= p0.mean(dim=0)
    left, right = torch.triu_indices(64, 64, offset=1)
    centers = torch.linspace(1.0, 2.4, 8, dtype=dtype)
    network = torch.nn.Sequential(
        torch.nn.Linear(8, 16, dtype=dtype), torch.nn.SiLU(),
        torch.nn.Linear(16, 1, dtype=dtype),
    ).requires_grad_(False)

    def energy(q):
        displacement = q[left] - q[right]
        displacement -= box * (displacement / box).round()
        r2 = displacement.square().sum(dim=1)
        radius = r2.sqrt()
        # C^4 cutoff, strictly inside the minimum-image box.
        u = ((radius - 1.8) / 0.65).clamp(0, 1)
        cutoff = (1 - u)**5 * (1 + 5*u + 15*u**2 + 35*u**3 + 70*u**4)
        features = (-8 * (radius[:, None] - centers).square()).exp() * cutoff[:, None]
        environment = q.new_zeros((64, 8)).index_add(0, left, features)
        environment = environment.index_add(0, right, features)
        return (cutoff * (r2**-6 - r2**-3)).sum() + network(environment).sum()

    initial = (energy(q0) + 0.5 * p0.square().sum()).item()
    rows = []
    for scheme in ("VERLET", "PEFRL", "SUZUKI-4", "EML-5S", "FG-4A-AUTODIFF"):
        for steps in (20, 40, 80):
            dt = 2 / steps
            q, p, grad = q0, p0, None
            count = 0

            def counted_energy(x):
                nonlocal count
                count += 1
                return energy(x)

            drifts = []
            start = time.perf_counter()
            for _ in range(steps):
                if scheme == "FG-4A-AUTODIFF":
                    q, p, grad = _fg4a_step(q, p, counted_energy, dt, 1.0, grad)
                else:
                    q, p = symplectic_step_torch(q, p, counted_energy, dt, scheme)
                drifts.append((energy(q) + 0.5 * p.square().sum()).item() - initial)
            rows.append(dict(
                scheme=scheme, dt=dt, steps=steps, force_calls=count,
                hvp_calls=steps if scheme == "FG-4A-AUTODIFF" else 0,
                time_ms=(time.perf_counter() - start) * 1000,
                rel_rms_dE=float(np.sqrt(np.mean(np.square(drifts))) / abs(initial)),
            ))
    return rows


def effective_sample_size(samples):
    """Geyer initial-positive, initial-monotone ESS for a scalar chain."""
    x = np.asarray(samples, dtype=float)
    if x.ndim != 1 or x.size < 2:
        raise ValueError("ESS requires a one-dimensional chain with at least two samples")
    x = x - x.mean()
    if not x.any():
        return 0.0
    transform = np.fft.rfft(x, n=2 * x.size)
    acf = np.fft.irfft(abs(transform)**2)[:x.size]
    acf /= acf[0]
    paired = acf[:2 * (x.size // 2)].reshape(-1, 2).sum(axis=1)
    nonpositive = np.flatnonzero(paired <= 0)
    if nonpositive.size:
        paired = paired[:nonpositive[0]]
    tau = 2 * np.minimum.accumulate(paired).sum() - 1
    return float(x.size / max(1, tau))


def benchmark_hmc_ess(draws=2400, warmup=400):
    precision = np.geomspace(1, 100, 10)

    def gaussian(q):
        grad = precision * q
        return 0.5 * (q @ grad), grad

    def rosenbrock(q):
        x, y = q
        residual = y - x*x
        return (0.5 * (x - 1)**2 + 25 * residual**2,
                np.array([x - 1 - 100*x*residual, 50*residual]))

    rows = []
    for target, potential, initial, length in (
        ("rosenbrock_2d", rosenbrock, np.ones(2), 0.4),
        ("anisotropic_gaussian_10d", gaussian, np.zeros(10), 0.8),
    ):
        for scheme in ("VERLET", "PEFRL", "SUZUKI-4", "EML-4S", "EML-RKN-4S", "EML-5S"):
            rng = np.random.default_rng(42)
            q = initial.copy()
            stages = get_scheme(scheme).stages
            steps = 20 // stages
            samples, accepts, errors = [], [], []
            grad_calls = 0

            def counted_potential(x):
                nonlocal grad_calls
                grad_calls += 1
                return potential(x)

            for i in range(draws + warmup):
                if i == warmup:
                    grad_calls = 0
                dt = length * rng.uniform(0.75, 1.25) / steps
                with np.errstate(over="ignore", invalid="ignore"):
                    q, accepted, error = hmc_step(q, counted_potential, dt, steps,
                                                  scheme=scheme, rng=rng)
                if i >= warmup:
                    samples.append(q)
                    accepts.append(accepted)
                    errors.append(abs(error))
            assert grad_calls == draws * 22
            ess = [effective_sample_size(column) for column in np.asarray(samples).T]
            mean_error = np.mean(errors)
            rows.append(dict(
                target=target, scheme=scheme, draws=draws, warmup=warmup,
                gradient_calls=grad_calls, accept_rate=float(np.mean(accepts)),
                mean_abs_dH=float(mean_error) if np.isfinite(mean_error) else None,
                nonfinite_dH_count=int(np.count_nonzero(~np.isfinite(errors))),
                ess_per_1000_grad_evals=1000 * min(ess) / grad_calls,
                coordinate_ess=ess,
            ))
    return rows


def _heisenberg_blocks():
    paulis = (np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]),
              np.diag([1, -1]))
    blocks = [np.zeros((64, 64), dtype=complex) for _ in range(2)]
    for bond in range(5):
        for pauli in paulis:
            term = np.array([[1]])
            for site in range(6):
                term = np.kron(term, pauli if site in (bond, bond + 1) else np.eye(2))
            blocks[bond % 2] += term
    return blocks


def schedule_unitary(h_a, h_b, schedule):
    eigensystems = {label: np.linalg.eigh(h) for label, h in (("A", h_a), ("B", h_b))}
    unitary = np.eye(len(h_a), dtype=complex)
    for label, dt in schedule:
        eigenvalues, vectors = eigensystems[label]
        unitary = vectors @ (np.exp(-1j * dt * eigenvalues)[:, None] * (vectors.conj().T @ unitary))
    return unitary


def benchmark_trotter(dt=0.25):
    rows = []
    for model, (a, b) in (("tfim_8q_2x4", _tfim_blocks()),
                          ("heisenberg_6q_open", _heisenberg_blocks())):
        exact = expm(-1j * dt * (a + b))
        for scheme in ("SUZUKI-4", "EML-5S"):
            schedule = trotter_schedule(scheme, dt)
            error = np.linalg.norm(schedule_unitary(a, b, schedule) - exact, ord=2)
            rows.append(dict(model=model, scheme=scheme, dt=dt, layers=len(schedule),
                             spectral_norm_err=float(error)))
    return rows


def main():
    import torch

    torch.set_num_threads(1)
    results = {
        "epistemic_grade": "BOUNDED_FINITE_CHECK",
        "mlip_64": benchmark_mlip(),
        "stiff_hmc": benchmark_hmc_ess(),
        "quantum_trotter": benchmark_trotter(),
    }
    report = json.dumps(results, indent=2, allow_nan=False) + "\n"
    Path(__file__).with_name("v1_1_benchmark_results.json").write_text(report)
    print(report, end="")


if __name__ == "__main__":
    main()
