"""Verification suite for multiplication-free continuous Transformer, JEPA, and RTX models in eml-core-rs."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "eml-core-rs"))

import eml_core_rs as emlrs  # noqa: E402


def test_continuous_suite_zero_multiplication_and_godel_registers():
    """Verify canonical DAG Gödel integers decode into pure {One, Var, Eml} register programs with 0 multiplications."""
    info = emlrs.continuous_suite_info(n_streams=3, latent_dim=4, n_spheres=2)
    comm = info["commonalities"]
    assert comm["zero_multiplications"] is True
    assert comm["zero_complex_macro_i"] is True
    assert comm["shared_gate_reduction_pct"] > 25.0

    for key in ("transformer", "jepa", "jepa_rollout", "rtx"):
        meta = info[key]
        code = int(meta["godel_hex"], 16)
        arity, gates, roots = emlrs.dagn_registers(code)
        assert arity == meta["num_vars"]
        assert len(gates) == meta["dag_gates"]
        assert len(roots) == meta["num_outputs"]
        # Every register reference in every gate is either 0 (One), 1..=arity (Var), or arity+1..=arity+len(gates) (Eml)
        max_reg = arity + len(gates)
        for idx, (left, right) in enumerate(gates):
            cur_reg = arity + 1 + idx
            assert 0 <= left < cur_reg <= max_reg
            assert 0 <= right < cur_reg <= max_reg


def test_continuous_transformer_discrete_to_continuous_convergence_and_gpu_parity():
    """Discrete N-grid token attention converges monotonically as N -> infinity to the closed-form continuous EML DAG."""
    inp = np.array(
        [[
            0.35, 0.40,
            -0.85, 0.25, 0.15, 1.25, 0.55,
             0.45, 0.70, 0.40, -0.65, 0.80,
             1.55, -0.10, -0.25, 2.05, -0.45,
        ]],
        dtype=np.float64,
    )
    gpu_out = emlrs.continuous_transformer_eval(inp, n_streams=3, backend="auto")
    cpu_out = emlrs.continuous_transformer_eval(inp, n_streams=3, backend="cpu_soa")
    np.testing.assert_allclose(gpu_out, cpu_out, rtol=1e-12, atol=1e-12)
    # Partition weights sum to 1
    np.testing.assert_allclose(np.sum(cpu_out[0, 2:]), 1.0, rtol=1e-12, atol=1e-12)

    # Compare discrete token approximations on [-12, 12] across coarsening-to-refining grids N in {12, 32, 128, 4096}
    row = inp[0]
    tau_q, pq = row[0], np.exp(row[1])
    errors = []
    for n_grid in (12, 32, 128, 4096):
        ts = np.linspace(-12.0, 12.0, n_grid)
        dt_step = (ts[-1] - ts[0]) / (n_grid - 1)
        weights_trap = np.full(n_grid, dt_step)
        weights_trap[0] *= 0.5
        weights_trap[-1] *= 0.5
        qk = np.exp(-0.5 * pq * (ts - tau_q) ** 2)
        num_total = 0.0
        den_total = 0.0
        for m in range(3):
            b = 2 + 5 * m
            mu, pm, bias, v0, v1 = row[b], np.exp(row[b + 1]), row[b + 2], row[b + 3], row[b + 4]
            km = np.exp(bias - 0.5 * pm * (ts - mu) ** 2)
            vm = v0 + v1 * (ts - mu)
            kern = weights_trap * qk * km
            den_total += float(np.sum(kern))
            num_total += float(np.sum(kern * vm))
        discrete_val = num_total / den_total
        errors.append(abs(discrete_val - float(cpu_out[0, 0])))

    # Coarse discrete attention has noticeable discretization error (> 1e-2 at N=12) that collapses < 1e-11 at N=4096!
    assert errors[0] > errors[1] > errors[2] > errors[3]
    assert errors[-1] < 1e-11


def test_continuous_jepa_bregman_minimum_and_gpu_rollout():
    """Verify Itakura-Saito Bregman loss vanishes iff target == predicted continuous latent, plus GPU rollout parity."""
    rng = np.random.default_rng(42)
    batch = 16
    latent_dim = 4
    inp = rng.uniform(-0.6, 0.6, size=(batch, 3 * latent_dim + 3))
    inp[:, -3] = rng.uniform(0.1, 0.6, size=batch)  # laplace_s
    inp[:, -2] = rng.uniform(0.1, 0.8, size=batch)  # horizon_delta

    first_gpu = emlrs.continuous_jepa_eval(inp, latent_dim=latent_dim, backend="auto")
    first_cpu = emlrs.continuous_jepa_eval(inp, latent_dim=latent_dim, backend="cpu_soa")
    np.testing.assert_allclose(first_gpu, first_cpu, rtol=1e-12, atol=1e-12)
    assert np.all(first_gpu[:, 1] >= -1e-12)  # Bregman divergence is strictly non-negative

    # Plug exact predicted latents into target slots -> Bregman loss vanishes across entire batch!
    matched_inp = inp.copy()
    matched_inp[:, 2 * latent_dim : 3 * latent_dim] = first_gpu[:, 2:]
    matched_out = emlrs.continuous_jepa_eval(matched_inp, latent_dim=latent_dim, backend="auto")
    np.testing.assert_allclose(matched_out[:, 1], 0.0, atol=1e-11)
    assert np.all(matched_out[:, 0] > 0.0)  # Anti-collapse barrier keeps total energy positive

    # Multi-step GPU world-model rollout parity
    states = rng.uniform(-0.7, 0.7, size=(32, latent_dim))
    params = np.column_stack([rng.uniform(0.1, 0.5, size=32), rng.uniform(-0.3, 0.3, size=32)])
    ro_gpu = emlrs.continuous_jepa_rollout(states, params, n_steps=12, record_stride=3, backend="auto")
    ro_cpu = emlrs.continuous_jepa_rollout(states, params, n_steps=12, record_stride=3, backend="cpu_soa")
    assert ro_gpu.shape == (5, 32, latent_dim)
    np.testing.assert_allclose(ro_gpu, ro_cpu, rtol=1e-12, atol=1e-12)


def test_continuous_rtx_discrete_raymarching_convergence_and_gpu_frame():
    """Discrete N-step ray-marching transmittance converges as N -> infinity to the closed-form multiplication-free EML RTX ray integral."""
    dirs = np.array([[0.08, -0.06, 1.0], [-0.15, 0.12, 1.0], [0.0, 0.0, 1.0]], dtype=np.float64)
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    light = np.array([0.55, 0.70, -0.65], dtype=np.float64)
    light /= np.linalg.norm(light)

    spheres = np.array([
        0.10, -0.08, 0.0, 0.75, -0.15, 1.2, -0.4, -0.3,
        -0.18, 0.10, 1.2, 0.45, 0.10, -0.5, 0.8, 1.4,
    ], dtype=np.float64)

    batch = len(dirs)
    inp = np.zeros((batch, 9 + 16), dtype=np.float64)
    inp[:, 2] = -2.8  # oz
    inp[:, 3:6] = dirs
    inp[:, 6:9] = light
    inp[:, 9:] = spheres[None, :]

    gpu_rgba = emlrs.continuous_rtx_render(inp, n_spheres=2, backend="auto")
    cpu_rgba = emlrs.continuous_rtx_render(inp, n_spheres=2, backend="cpu_soa")
    np.testing.assert_allclose(gpu_rgba, cpu_rgba, rtol=1e-12, atol=1e-12)
    assert np.all((gpu_rgba > 0.0) & (gpu_rgba < 1.0))

    # Discrete ray-marching Beer-Lambert convergence on ray 0 over [-12, 12]
    errs = []
    for n_march in (16, 48, 192, 8192):
        ts = np.linspace(-12.0, 12.0, n_march)
        h = (ts[-1] - ts[0]) / (n_march - 1)
        w = np.full(n_march, h)
        w[0] *= 0.5
        w[-1] *= 0.5
        pts = inp[0, :3][None, :] + ts[:, None] * dirs[0][None, :]
        tau = 0.0
        for k in range(2):
            s = spheres[8 * k : 8 * (k + 1)]
            d2 = np.sum((pts - s[:3][None, :]) ** 2, axis=1)
            tau += float(np.sum(w * np.exp(s[4]) * np.exp(-0.5 * np.exp(s[3]) * d2)))
        errs.append(abs(np.exp(-tau) - float(cpu_rgba[0, 3])))

    assert errs[0] > errs[-1]
    assert errs[-1] < 1e-11
