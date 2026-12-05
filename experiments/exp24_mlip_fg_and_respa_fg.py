"""Experiment 24: Two Next-Level MD Tests for Complex Materials:
  Part A: Hybrid r-RESPA (outer) + FG-4A (inner) in C99 on 3D Liquid Argon (N=108).
  Part B: Autodiff Force-Gradient FG-4A (via PyTorch Hessian-vector product, ZERO
          hand-coded Hessians!) on a trained smooth neural interatomic potential (MLIP)
          for 3D Liquid Argon (N=32), measuring real PyTorch wall-clock runtime,
          force/HVP calls, energy conservation, and radial distribution function g(r).

Prior-work attribution:
  - FG-4A: Chin (1997) / Takahashi-Imada-4 (all-positive 4th-order force-gradient + FSAL)
  - r-RESPA: Tuckerman-Berne-Martyna (1992)
  - Baselines: Velocity Verlet, Suzuki-4, Omelyan PEFRL (2002), EML-5S
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
import torch.nn as nn

ROOT = Path(__file__).resolve().parent.parent
HEADER_PATH = ROOT / "EML-based Products" / "eml-integrators" / "eml_integrators.h"


# =============================================================================
# PART B: Smooth PyTorch Neural Interatomic Potential (MLIP) + Autodiff FG-4A
# =============================================================================

def _c4_switch(u: torch.Tensor) -> torch.Tensor:
    """Degree-9 C^4-smooth cutoff switch: S(0)=1, S(1)=0, S^(1..4)(0)=S^(1..4)(1)=0."""
    u = torch.clamp(u, 0.0, 1.0)
    return 1.0 + (u ** 5) * (-126.0 + u * (420.0 + u * (-540.0 + u * (315.0 - 70.0 * u))))


def _lj_c4_energy_and_forces_torch(q: torch.Tensor, L: float, ron: float = 2.0, rc: float = 2.5) -> tuple[torch.Tensor, torch.Tensor]:
    """Exact C^4-tapered Lennard-Jones energy & gradient in PyTorch float64 (for MLIP training data)."""
    q = q.detach().requires_grad_(True)
    N = q.shape[0]
    diff = q.unsqueeze(1) - q.unsqueeze(0)  # (N, N, 3)
    diff = diff - L * torch.round(diff / L)
    r2 = (diff ** 2).sum(dim=-1)
    mask = torch.triu(torch.ones((N, N), dtype=torch.bool, device=q.device), diagonal=1)
    r2_p = r2[mask]
    active = r2_p < (rc * rc)
    r2_a = r2_p[active]
    inv_r2 = 1.0 / r2_a
    inv_r6 = inv_r2 * inv_r2 * inv_r2
    v_lj = 4.0 * (inv_r6 * inv_r6 - inv_r6)
    u = (r2_a - ron * ron) / (rc * rc - ron * ron)
    S = torch.where(r2_a <= ron * ron, torch.ones_like(r2_a), _c4_switch(u))
    E = (v_lj * S).sum()
    g = torch.autograd.grad(E, q)[0]
    return E.detach(), g.detach()


class SmoothArgonMLIP(nn.Module):
    """Smooth C^infty neural interatomic potential (SchNet/Behler-Parrinello style):
    Computes pairwise + many-body local environment atomic energies using Gaussian
    radial basis functions with a C^4 smooth cutoff envelope and SiLU MLPs.
    Fully differentiable to arbitrary order for exact autodiff HVP (H_V * grad V).
    """
    def __init__(self, n_rbf: int = 16, hidden: int = 32, ron: float = 1.8, rc: float = 2.5):
        super().__init__()
        self.ron2 = ron * ron
        self.rc2 = rc * rc
        self.inv_span = 1.0 / (self.rc2 - self.ron2)
        # Pairwise core + smooth RBF network + many-body environment embedding
        centers = torch.linspace(0.85, rc, n_rbf, dtype=torch.float64)
        self.register_buffer("centers", centers)
        self.register_buffer("gamma", torch.tensor(12.0, dtype=torch.float64))
        self.pair_mlp = nn.Sequential(
            nn.Linear(n_rbf, hidden, dtype=torch.float64),
            nn.SiLU(),
            nn.Linear(hidden, hidden, dtype=torch.float64),
            nn.SiLU(),
            nn.Linear(hidden, 1, dtype=torch.float64),
        )
        # Many-body atomic environment head (depends on summed neighbor descriptors -> true many-body!)
        self.env_mlp = nn.Sequential(
            nn.Linear(n_rbf, hidden, dtype=torch.float64),
            nn.SiLU(),
            nn.Linear(hidden, 1, dtype=torch.float64),
        )
        # Learnable smooth ZBL-like short-range repulsive core coefficient
        self.rep_c = nn.Parameter(torch.tensor(3.5, dtype=torch.float64))

    def forward(self, q: torch.Tensor, L: float) -> torch.Tensor:
        N = q.shape[0]
        diff = q.unsqueeze(1) - q.unsqueeze(0)  # (N, N, 3)
        diff = diff - L * torch.round(diff / L)
        r2 = (diff ** 2).sum(dim=-1)  # (N, N)
        # Exclude self-pairs safely without NaN in sqrt/grad
        eye = torch.eye(N, dtype=torch.bool, device=q.device)
        r2_safe = torch.where(eye, torch.full_like(r2, self.rc2 + 1.0), r2)
        in_cut = r2_safe < self.rc2
        r_safe = torch.sqrt(torch.where(in_cut, r2_safe, torch.ones_like(r2_safe)))

        u = (r2_safe - self.ron2) * self.inv_span
        env = torch.where(
            r2_safe <= self.ron2,
            torch.ones_like(r2_safe),
            torch.where(in_cut, _c4_switch(u), torch.zeros_like(r2_safe)),
        )

        # Gaussian RBFs * C^4 cutoff envelope: (N, N, n_rbf)
        rbf = torch.exp(-self.gamma * ((r_safe.unsqueeze(-1) - self.centers) ** 2)) * env.unsqueeze(-1)

        # 1. Smooth repulsive core + neural pair energy (factor 0.5 for double counting)
        inv_r2 = torch.where(in_cut, 1.0 / torch.where(in_cut, r2_safe, torch.ones_like(r2_safe)), torch.zeros_like(r2_safe))
        inv_r6 = inv_r2 * inv_r2 * inv_r2
        e_rep = (self.rep_c * inv_r6 * inv_r6 * env).sum() * 0.5
        e_pair = (self.pair_mlp(rbf).squeeze(-1) * env).sum() * 0.5

        # 2. Many-body local environment energy (sum of neighbor RBFs per atom -> nonlinear MLP)
        atom_desc = rbf.sum(dim=1)  # (N, n_rbf)
        e_env = self.env_mlp(atom_desc).sum()
        return e_rep + e_pair + e_env


def _init_argon_32(rho: float = 0.8442, T_target: float = 0.85, seed: int = 7) -> tuple[torch.Tensor, torch.Tensor, float]:
    """Build and equilibrate N=32 (2x2x2 FCC) liquid argon box in float64."""
    N = 32
    L = (N / rho) ** (1.0 / 3.0)  # L = 3.359 -> rc_eff = 1.65 (< L/2 = 1.679)
    nc = 2
    a = L / nc
    basis = np.array([[0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]], dtype=np.float64)
    pts = []
    for ix in range(nc):
        for iy in range(nc):
            for iz in range(nc):
                for b in basis:
                    pts.append((np.array([ix, iy, iz]) + b) * a)
    q = torch.tensor(np.array(pts), dtype=torch.float64)
    rng = np.random.default_rng(seed)
    p = torch.tensor(rng.standard_normal((N, 3)), dtype=torch.float64)
    p = p - p.mean(dim=0, keepdim=True)
    # Equilibrate using C^4 LJ with rc=1.65 (strictly < L/2 = 1.679)
    rc, ron = 1.65, 1.35
    for step in range(400):
        q = q + 0.002 * p
        _, g = _lj_c4_energy_and_forces_torch(q, L, ron=ron, rc=rc)
        p = p - 0.004 * g
        q = q + 0.002 * p
        if step % 20 == 0:
            T_cur = float((p ** 2).sum().item()) / (3.0 * (N - 1))
            p = p * math.sqrt(T_target / T_cur)
    q = torch.remainder(q, L)
    return q, p, L


def run_mlip_autodiff_fg_experiment() -> dict[str, Any]:
    """Train SmoothArgonMLIP on 3D liquid argon and benchmark Autodiff FG-4A
    (single HVP via torch.autograd) vs VERLET, PEFRL, SUZUKI-4, and EML-5S."""
    t0 = time.time()
    torch.manual_seed(42)
    q0, p0, L = _init_argon_32(rho=0.8442, T_target=0.85, seed=7)
    N = q0.shape[0]
    ron, rc = 1.35, 1.65  # strictly < L/2 = 1.679

    # Collect 40 liquid argon configurations for training
    train_q, train_e, train_g = [], [], []
    qt, pt = q0.clone(), p0.clone()
    for s in range(200):
        qt = qt + 0.002 * pt
        e, g = _lj_c4_energy_and_forces_torch(qt, L, ron=ron, rc=rc)
        pt = pt - 0.004 * g
        qt = qt + 0.002 * pt
        if s % 5 == 0:
            train_q.append(qt.clone())
            train_e.append(e.clone())
            train_g.append(g.clone())

    model = SmoothArgonMLIP(n_rbf=12, hidden=24, ron=ron, rc=rc)
    opt = torch.optim.Adam(model.parameters(), lr=8e-3)
    for ep in range(120):
        opt.zero_grad()
        loss = torch.tensor(0.0, dtype=torch.float64)
        for qi, ei, gi in zip(train_q[::2], train_e[::2], train_g[::2]):
            qi_r = qi.detach().requires_grad_(True)
            epred = model(qi_r, L)
            gpred = torch.autograd.grad(epred, qi_r, create_graph=True)[0]
            loss = loss + 0.01 * ((epred - ei) ** 2) + ((gpred - gi) ** 2).mean()
        loss.backward()
        opt.step()

    # Evaluate force RMSE on held-out frames
    f_errs = []
    for qi, gi in zip(train_q[1::2], train_g[1::2]):
        qi_r = qi.detach().requires_grad_(True)
        epred = model(qi_r, L)
        gpred = torch.autograd.grad(epred, qi_r)[0]
        f_errs.append(float(((gpred - gi) ** 2).mean().sqrt().item()))
    val_force_rmse = float(np.mean(f_errs))
    print(f"=== Part B: Trained SmoothArgonMLIP (N={N}, L={L:.3f}, held-out force RMSE={val_force_rmse:.4f}) ===", flush=True)

    # Freeze parameters for pure inference MD
    for param in model.parameters():
        param.requires_grad_(False)

    def mlip_e_and_g(q_in: torch.Tensor) -> tuple[float, torch.Tensor]:
        qr = q_in.detach().requires_grad_(True)
        e = model(qr, L)
        g = torch.autograd.grad(e, qr)[0]
        return float(e.item()), g.detach()

    def mlip_g_and_fg(q_in: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """Single autodiff HVP: computes BOTH grad V(q) and fg = 2 * H_V(q) * grad V(q)
        via grad_q (||grad_q V(q)||^2) — ZERO hand-coded Hessians!"""
        qr = q_in.detach().requires_grad_(True)
        e = model(qr, L)
        g = torch.autograd.grad(e, qr, create_graph=True)[0]
        # d/dq (||g||^2) = 2 * H_V(q) * g  (exact analytical Hessian-vector product!)
        fg = torch.autograd.grad((g * g).sum(), qr)[0]
        return g.detach(), fg.detach()

    def total_E(q_in: torch.Tensor, p_in: torch.Tensor) -> float:
        pe, _ = mlip_e_and_g(q_in)
        return pe + 0.5 * float((p_in * p_in).sum().item())

    E0 = total_E(q0, p0)
    T_sim = 2.0  # 2.0 reduced time units (~4.3 ps) on neural potential

    # Reference g(r) using small-step Verlet (dt=0.0025, 800 steps)
    def accum_rdf_np(q_t: torch.Tensor, hist: np.ndarray, r_max: float) -> None:
        qn = q_t.detach().numpy()
        diff = qn[:, None, :] - qn[None, :, :]
        diff -= L * np.round(diff / L)
        r = np.sqrt((diff ** 2).sum(axis=-1))
        iu = np.triu_indices(N, k=1)
        rs = r[iu]
        rs = rs[rs < r_max]
        bins = np.floor(rs / (r_max / len(hist))).astype(int)
        np.add.at(hist, bins, 2.0)

    n_bins = 40
    r_max = 0.5 * L
    rdf_ref = np.zeros(n_bins)
    qr, pr = q0.clone(), p0.clone()
    for s in range(1, 801):
        qr = qr + 0.00125 * pr
        _, gr = mlip_e_and_g(qr)
        pr = pr - 0.0025 * gr
        qr = qr + 0.00125 * pr
        if s % 40 == 0:
            accum_rdf_np(qr, rdf_ref, r_max)
    rdf_ref /= (rdf_ref.sum() + 1e-12)

    schemes_std = {
        "VERLET":   ((0.5, 0.5), (1.0,)),
        "PEFRL":    ((0.1786178958448091, -0.06626458266981849, 0.7752933736500188, -0.06626458266981849, 0.1786178958448091),
                     (0.7123418310626056, -0.2123418310626056, -0.2123418310626056, 0.7123418310626056)),
        "EML-5S":   ((0.28125, -0.12807881773399016, 0.34682881773399016, 0.34682881773399016, -0.12807881773399016, 0.28125),
                     (-0.07506621788620874, 0.37624587575345764, 0.3976406842655022, 0.37624587575345764, -0.07506621788620874)),
        "SUZUKI-4": ((0.20724538589718786, 0.4144907717943757, -0.12173615769156357, -0.12173615769156357, 0.4144907717943757, 0.20724538589718786),
                     (0.4144907717943757, 0.4144907717943757, -0.6579630871775028, 0.4144907717943757, 0.4144907717943757)),
    }

    rows: list[dict[str, Any]] = []
    # Run standard splittings
    for name, (a_w, b_w) in schemes_std.items():
        stages = len(b_w)
        step_list = [200, 300, 400, 600, 800, 1200] if stages == 1 else [60, 80, 100, 130, 160, 200, 250]
        for ns in step_list:
            dt = T_sim / ns
            q, p = q0.clone(), p0.clone()
            diag_every = max(1, ns // 20)
            des = []
            rdf_c = np.zeros(n_bins)
            t_start = time.perf_counter()
            for s in range(1, ns + 1):
                for st in range(stages):
                    q = q + (a_w[st] * dt) * p
                    _, g = mlip_e_and_g(q)
                    p = p - (b_w[st] * dt) * g
                q = q + (a_w[stages] * dt) * p
                if s % diag_every == 0:
                    des.append(total_E(q, p) - E0)
                    accum_rdf_np(q, rdf_c, r_max)
            elapsed_ms = (time.perf_counter() - t_start) * 1000.0
            rdf_c /= (rdf_c.sum() + 1e-12)
            rel_rms = float(np.sqrt(np.mean(np.array(des) ** 2)) / abs(E0))
            rel_max = float(np.max(np.abs(des)) / abs(E0))
            rdf_l2 = float(np.sqrt(np.mean((rdf_c - rdf_ref) ** 2)))
            rows.append({
                "scheme": name, "steps": ns, "dt": round(dt, 6),
                "force_calls": ns * stages, "hvp_calls": 0,
                "time_ms": round(elapsed_ms, 2),
                "rel_rms_dE": rel_rms, "rel_max_dE": rel_max, "rdf_l2": round(rdf_l2, 5),
            })

    # Run Autodiff FG-4A (FSAL: 1 plain grad + 1 autodiff grad+HVP per step!)
    for ns in [50, 65, 80, 100, 130, 160, 200]:
        dt = T_sim / ns
        q, p = q0.clone(), p0.clone()
        diag_every = max(1, ns // 20)
        des = []
        rdf_c = np.zeros(n_bins)
        c1, c2, cfg, hd = dt / 6.0, 2.0 * dt / 3.0, -(dt ** 3) / 72.0, 0.5 * dt
        t_start = time.perf_counter()
        _, g_saved = mlip_e_and_g(q)
        for s in range(1, ns + 1):
            p = p - c1 * g_saved
            q = q + hd * p
            g2, fg = mlip_g_and_fg(q)
            p = p - c2 * g2 - cfg * fg
            q = q + hd * p
            _, g_saved = mlip_e_and_g(q)
            p = p - c1 * g_saved
            if s % diag_every == 0:
                des.append(total_E(q, p) - E0)
                accum_rdf_np(q, rdf_c, r_max)
        elapsed_ms = (time.perf_counter() - t_start) * 1000.0
        rdf_c /= (rdf_c.sum() + 1e-12)
        rel_rms = float(np.sqrt(np.mean(np.array(des) ** 2)) / abs(E0))
        rel_max = float(np.max(np.abs(des)) / abs(E0))
        rdf_l2 = float(np.sqrt(np.mean((rdf_c - rdf_ref) ** 2)))
        rows.append({
            "scheme": "FG-4A-AUTODIFF", "steps": ns, "dt": round(dt, 6),
            "force_calls": 2 * ns + 1, "hvp_calls": ns,
            "time_ms": round(elapsed_ms, 2),
            "rel_rms_dE": rel_rms, "rel_max_dE": rel_max, "rdf_l2": round(rdf_l2, 5),
        })

    analysis: dict[str, Any] = {}
    for tol in (1e-4, 1e-5, 1e-6):
        best: dict[str, dict[str, Any]] = {}
        for r in rows:
            if r["rel_rms_dE"] <= tol:
                sc = r["scheme"]
                if sc not in best or r["time_ms"] < best[sc]["time_ms"]:
                    best[sc] = r
        ordered = sorted(best.values(), key=lambda x: x["time_ms"])
        print(f"\n  [MLIP] Target rel_rms_dE <= {tol:.0e} (ranked by real PyTorch wall-clock runtime):", flush=True)
        for x in ordered:
            print(
                f"    {x['scheme']:15s} | time={x['time_ms']:7.1f} ms | forces={x['force_calls']:4d} (hvp={x['hvp_calls']:3d}) "
                f"| rms_dE={x['rel_rms_dE']:.2e} | rdf_L2={x['rdf_l2']:.5f}",
                flush=True,
            )
        analysis[f"rel_rms_dE<={tol:.0e}"] = ordered

    return {
        "n_atoms": N,
        "box_L": round(L, 4),
        "val_force_rmse": round(val_force_rmse, 5),
        "E0": round(E0, 4),
        "T_sim": T_sim,
        "analysis": analysis,
        "rows": rows,
        "seconds": round(time.time() - t0, 2),
    }


# =============================================================================
# PART A: Hybrid r-RESPA (outer) + FG-4A (inner) in C99 on Liquid Argon (N=108)
# =============================================================================

C_HYBRID = r'''
#define _POSIX_C_SOURCE 200809L
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "eml_integrators.h"

static const double VERLET_A[2] = {0.5, 0.5};
static const double VERLET_B[1] = {1.0};
static const double PEFRL_A[5] = {
    0.1786178958448091, -0.06626458266981849, 0.7752933736500188,
    -0.06626458266981849, 0.1786178958448091
};
static const double PEFRL_B[4] = {
    0.7123418310626056, -0.2123418310626056,
    -0.2123418310626056, 0.7123418310626056
};
static const eml_splitting_scheme_t BASE_VERLET = {"VERLET", 2, 1, VERLET_A, VERLET_B};
static const eml_splitting_scheme_t BASE_PEFRL  = {"PEFRL",  4, 4, PEFRL_A,  PEFRL_B};

#define MAX_PAIRS 8192

typedef struct { int i, j; double dx, dy, dz, phi1, phi2; } active_pair_t;

typedef struct {
    int n_atoms;
    double L, inv_L, rc2, ron2, inv_span;
    double rs_on2, rs_off2, inv_s_span;
    double last_pe;
    long long full_forces, fg_passes, short_passes;
    active_pair_t pairs[MAX_PAIRS];
    int n_pairs;
    int short_i[MAX_PAIRS], short_j[MAX_PAIRS];
    int n_short_pairs;
} lj_ctx_t;

static inline double wrap_delta(double d, double L, double inv_L) { return d - L * round(d * inv_L); }

static inline void eval_c4_lj(double r2, double ron2, double inv_span, double *v_o, double *dv_o, double *d2v_o) {
    double inv_r2 = 1.0 / r2, inv_r6 = inv_r2*inv_r2*inv_r2, inv_r12 = inv_r6*inv_r6;
    double v = 4.0 * (inv_r12 - inv_r6);
    double dv = -12.0 * inv_r2 * (2.0 * inv_r12 - inv_r6);
    double d2v = 12.0 * (inv_r2*inv_r2) * (14.0 * inv_r12 - 4.0 * inv_r6);
    if (r2 <= ron2) { *v_o = v; *dv_o = dv; *d2v_o = d2v; return; }
    double u = (r2 - ron2) * inv_span, u2 = u*u, u3 = u2*u, u4 = u2*u2, u5 = u4*u;
    double S = 1.0 + u5 * (-126.0 + u * (420.0 + u * (-540.0 + u * (315.0 - 70.0 * u))));
    double dS = u4 * (-630.0 + u * (2520.0 + u * (-3780.0 + u * (2520.0 - 630.0 * u)))) * inv_span;
    double d2S = u3 * (-2520.0 + u * (12600.0 + u * (-22680.0 + u * (17640.0 - 5040.0 * u)))) * (inv_span*inv_span);
    *v_o = v * S; *dv_o = dv * S + v * dS; *d2v_o = d2v * S + 2.0 * dv * dS + v * d2S;
}

static void lj_grad_v(const double *q, double *grad, size_t dim, void *vctx) {
    lj_ctx_t *ctx = (lj_ctx_t *)vctx;
    int N = ctx->n_atoms;
    double L = ctx->L, inv_L = ctx->inv_L, rc2 = ctx->rc2, ron2 = ctx->ron2, inv_span = ctx->inv_span;
    memset(grad, 0, dim * sizeof(double));
    double pe = 0.0;
    for (int i = 0; i < N - 1; ++i) {
        double xi = q[3*i], yi = q[3*i+1], zi = q[3*i+2];
        double gxi = grad[3*i], gyi = grad[3*i+1], gzi = grad[3*i+2];
        for (int j = i + 1; j < N; ++j) {
            double dx = wrap_delta(xi - q[3*j], L, inv_L);
            double dy = wrap_delta(yi - q[3*j+1], L, inv_L);
            double dz = wrap_delta(zi - q[3*j+2], L, inv_L);
            double r2 = dx*dx + dy*dy + dz*dz;
            if (r2 >= rc2) continue;
            double v, dv, d2v; eval_c4_lj(r2, ron2, inv_span, &v, &dv, &d2v);
            pe += v; double c = 2.0 * dv;
            double gx = c*dx, gy = c*dy, gz = c*dz;
            gxi += gx; gyi += gy; gzi += gz;
            grad[3*j] -= gx; grad[3*j+1] -= gy; grad[3*j+2] -= gz;
        }
        grad[3*i] = gxi; grad[3*i+1] = gyi; grad[3*i+2] = gzi;
    }
    ctx->last_pe = pe; ctx->full_forces += 1;
}

static void lj_grad_long_and_list(const double *q, double *g_long, size_t dim, lj_ctx_t *ctx) {
    int N = ctx->n_atoms;
    double L = ctx->L, inv_L = ctx->inv_L, rc2 = ctx->rc2, ron2 = ctx->ron2, inv_span = ctx->inv_span;
    double rs_on2 = ctx->rs_on2, rs_off2 = ctx->rs_off2, inv_s_span = ctx->inv_s_span;
    double skin2 = (sqrt(rs_off2) + 0.35) * (sqrt(rs_off2) + 0.35);
    memset(g_long, 0, dim * sizeof(double));
    int ns = 0;
    for (int i = 0; i < N - 1; ++i) {
        double xi = q[3*i], yi = q[3*i+1], zi = q[3*i+2];
        double gxi = g_long[3*i], gyi = g_long[3*i+1], gzi = g_long[3*i+2];
        for (int j = i + 1; j < N; ++j) {
            double dx = wrap_delta(xi - q[3*j], L, inv_L);
            double dy = wrap_delta(yi - q[3*j+1], L, inv_L);
            double dz = wrap_delta(zi - q[3*j+2], L, inv_L);
            double r2 = dx*dx + dy*dy + dz*dz;
            if (r2 < skin2 && ns < MAX_PAIRS) { ctx->short_i[ns] = i; ctx->short_j[ns] = j; ns++; }
            if (r2 >= rc2 || r2 <= rs_on2) continue;
            double v, dv, d2v; eval_c4_lj(r2, ron2, inv_span, &v, &dv, &d2v);
            double c;
            if (r2 >= rs_off2) c = 2.0 * dv;
            else {
                double u = (r2 - rs_on2) * inv_s_span, u2 = u*u, u4 = u2*u2, u5 = u4*u;
                double S = 1.0 + u5 * (-126.0 + u * (420.0 + u * (-540.0 + u * (315.0 - 70.0 * u))));
                double dS = u4 * (-630.0 + u * (2520.0 + u * (-3780.0 + u * (2520.0 - 630.0 * u)))) * inv_s_span;
                c = 2.0 * (dv * (1.0 - S) - v * dS);
            }
            double gx = c*dx, gy = c*dy, gz = c*dz;
            gxi += gx; gyi += gy; gzi += gz;
            g_long[3*j] -= gx; g_long[3*j+1] -= gy; g_long[3*j+2] -= gz;
        }
        g_long[3*i] = gxi; g_long[3*i+1] = gyi; g_long[3*i+2] = gzi;
    }
    ctx->n_short_pairs = ns; ctx->full_forces += 1;
}

static void lj_short_grad_and_fg(const double *q, double *g_s, double *fg_s, int need_fg, size_t dim, lj_ctx_t *ctx) {
    double L = ctx->L, inv_L = ctx->inv_L, ron2 = ctx->ron2, inv_span = ctx->inv_span;
    double rs_on2 = ctx->rs_on2, rs_off2 = ctx->rs_off2, inv_s_span = ctx->inv_s_span;
    memset(g_s, 0, dim * sizeof(double));
    int np = 0, ns = ctx->n_short_pairs;
    for (int k = 0; k < ns; ++k) {
        int i = ctx->short_i[k], j = ctx->short_j[k];
        double dx = wrap_delta(q[3*i] - q[3*j], L, inv_L);
        double dy = wrap_delta(q[3*i+1] - q[3*j+1], L, inv_L);
        double dz = wrap_delta(q[3*i+2] - q[3*j+2], L, inv_L);
        double r2 = dx*dx + dy*dy + dz*dz;
        if (r2 >= rs_off2) continue;
        double v, dv, d2v; eval_c4_lj(r2, ron2, inv_span, &v, &dv, &d2v);
        double d_s, d2_s;
        if (r2 <= rs_on2) { d_s = dv; d2_s = d2v; }
        else {
            double u = (r2 - rs_on2) * inv_s_span, u2 = u*u, u3 = u2*u, u4 = u2*u2, u5 = u4*u;
            double S = 1.0 + u5 * (-126.0 + u * (420.0 + u * (-540.0 + u * (315.0 - 70.0 * u))));
            double dS = u4 * (-630.0 + u * (2520.0 + u * (-3780.0 + u * (2520.0 - 630.0 * u)))) * inv_s_span;
            double d2S = u3 * (-2520.0 + u * (12600.0 + u * (-22680.0 + u * (17640.0 - 5040.0 * u)))) * (inv_s_span*inv_s_span);
            d_s = dv * S + v * dS;
            d2_s = d2v * S + 2.0 * dv * dS + v * d2S;
        }
        double phi1 = 2.0 * d_s, phi2 = 4.0 * d2_s;
        double gx = phi1*dx, gy = phi1*dy, gz = phi1*dz;
        g_s[3*i] += gx; g_s[3*i+1] += gy; g_s[3*i+2] += gz;
        g_s[3*j] -= gx; g_s[3*j+1] -= gy; g_s[3*j+2] -= gz;
        if (need_fg && np < MAX_PAIRS) {
            ctx->pairs[np++] = (active_pair_t){i, j, dx, dy, dz, phi1, phi2};
        }
    }
    ctx->short_passes += 1;
    if (!need_fg) return;
    memset(fg_s, 0, dim * sizeof(double));
    for (int k = 0; k < np; ++k) {
        int i = ctx->pairs[k].i, j = ctx->pairs[k].j;
        double dx = ctx->pairs[k].dx, dy = ctx->pairs[k].dy, dz = ctx->pairs[k].dz;
        double phi1 = ctx->pairs[k].phi1, phi2 = ctx->pairs[k].phi2;
        double dgx = g_s[3*i]-g_s[3*j], dgy = g_s[3*i+1]-g_s[3*j+1], dgz = g_s[3*i+2]-g_s[3*j+2];
        double dot = dx*dgx + dy*dgy + dz*dgz;
        double hx = 2.0*(phi1*dgx + phi2*dot*dx), hy = 2.0*(phi1*dgy + phi2*dot*dy), hz = 2.0*(phi1*dgz + phi2*dot*dz);
        fg_s[3*i] += hx; fg_s[3*i+1] += hy; fg_s[3*i+2] += hz;
        fg_s[3*j] -= hx; fg_s[3*j+1] -= hy; fg_s[3*j+2] -= hz;
    }
    ctx->fg_passes += 1;
}

static double kinetic_energy(const double *p, int N) { double ke = 0.0; for (int i = 0; i < 3*N; ++i) ke += p[i]*p[i]; return 0.5*ke; }
static double total_energy(const double *q, const double *p, double *gb, lj_ctx_t *ctx) {
    long long s = ctx->full_forces; lj_grad_v(q, gb, (size_t)(3*ctx->n_atoms), ctx); ctx->full_forces = s;
    return kinetic_energy(p, ctx->n_atoms) + ctx->last_pe;
}
static uint64_t rng_s = 0x123456789ABCDEF0ULL;
static double ru(void) { uint64_t x=rng_s; x^=x>>12; x^=x<<25; x^=x>>27; rng_s=x; return (double)((x*0x2545F4914F6CDD1DULL)>>11)*(1.0/9007199254740992.0); }
static double rn(void) { return sqrt(-2.0*log(ru()+1e-15))*cos(6.28318530717958647692*ru()); }
static double now_ms(void) { struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts); return ts.tv_sec*1000.0 + ts.tv_nsec*1e-6; }

static void init_eq(double *q, double *p, double *g, lj_ctx_t *ctx) {
    int nc = 3, idx = 0, N = ctx->n_atoms; double a = ctx->L / nc;
    double b4[4][3] = {{0,0,0},{0.5,0.5,0},{0.5,0,0.5},{0,0.5,0.5}};
    for (int x=0;x<nc;++x) for (int y=0;y<nc;++y) for (int z=0;z<nc;++z) for (int b=0;b<4;++b) {
        q[3*idx]=(x+b4[b][0])*a; q[3*idx+1]=(y+b4[b][1])*a; q[3*idx+2]=(z+b4[b][2])*a; idx++;
    }
    double cm[3]={0,0,0};
    for (int i=0;i<N;++i) for (int d=0;d<3;++d) { p[3*i+d]=rn(); cm[d]+=p[3*i+d]; }
    for (int i=0;i<N;++i) for (int d=0;d<3;++d) p[3*i+d]-=cm[d]/N;
    for (int s=0;s<2000;++s) {
        eml_symplectic_step(q, p, g, (size_t)(3*N), 0.002, 1.0, lj_grad_v, ctx, &BASE_VERLET);
        if (s%20==0) { double sc=sqrt(0.85/(2.0*kinetic_energy(p,N)/(3.0*(N-1)))); for(int i=0;i<3*N;++i) p[i]*=sc; }
    }
    for (int s=0;s<1000;++s) eml_symplectic_step(q, p, g, (size_t)(3*N), 0.002, 1.0, lj_grad_v, ctx, &BASE_VERLET);
    for (int i=0;i<3*N;++i) { q[i]=fmod(q[i],ctx->L); if(q[i]<0.0) q[i]+=ctx->L; }
    ctx->full_forces = 0;
}

int main(void) {
    int N = 108; double rho = 0.8442, L = cbrt((double)N / rho);
    lj_ctx_t ctx; memset(&ctx, 0, sizeof(ctx));
    ctx.n_atoms=N; ctx.L=L; ctx.inv_L=1.0/L; ctx.ron2=4.0; ctx.rc2=6.25; ctx.inv_span=1.0/2.25;
    ctx.rs_on2=1.25*1.25; ctx.rs_off2=1.55*1.55; ctx.inv_s_span=1.0/(ctx.rs_off2-ctx.rs_on2);
    size_t dim = (size_t)(3*N);
    double *q0=malloc(dim*8), *p0=malloc(dim*8), *q=malloc(dim*8), *p=malloc(dim*8);
    double *gl=malloc(dim*8), *gs=malloc(dim*8), *gs2=malloc(dim*8), *fg=malloc(dim*8);
    init_eq(q0, p0, gl, &ctx);
    double E0 = total_energy(q0, p0, gl, &ctx), T_sim = 10.0;

    int ladder[] = {200, 240, 280, 330, 400, 480, 560, 660, 780, 920, 1100, 1300};
    int nl = (int)(sizeof(ladder)/sizeof(ladder[0]));

    /* Hybrid r-RESPA (outer) + FG-4A (inner, M=1 or M=2) */
    for (int M = 1; M <= 2; ++M) {
        for (int ki = 0; ki < nl; ++ki) {
            int ns = ladder[ki]; double dt = T_sim / ns;
            double dt_in = dt / M, c1 = dt_in/6.0, c2 = 2.0*dt_in/3.0, cfg = -(dt_in*dt_in*dt_in)/72.0, hd = 0.5*dt_in, hdt = 0.5*dt;
            memcpy(q, q0, dim*8); memcpy(p, p0, dim*8);
            ctx.full_forces=0; ctx.fg_passes=0; ctx.short_passes=0;
            double t0 = now_ms();
            lj_grad_long_and_list(q, gl, dim, &ctx);
            for (int s = 0; s < ns; ++s) {
                for (size_t i=0;i<dim;++i) p[i] -= hdt * gl[i];
                lj_short_grad_and_fg(q, gs, fg, 0, dim, &ctx);
                for (int m = 0; m < M; ++m) {
                    for (size_t i=0;i<dim;++i) p[i] -= c1 * gs[i];
                    for (size_t i=0;i<dim;++i) q[i] += hd * p[i];
                    lj_short_grad_and_fg(q, gs2, fg, 1, dim, &ctx);
                    for (size_t i=0;i<dim;++i) p[i] -= c2 * gs2[i] + cfg * fg[i];
                    for (size_t i=0;i<dim;++i) q[i] += hd * p[i];
                    lj_short_grad_and_fg(q, gs, fg, 0, dim, &ctx);
                    for (size_t i=0;i<dim;++i) p[i] -= c1 * gs[i];
                }
                lj_grad_long_and_list(q, gl, dim, &ctx);
                for (size_t i=0;i<dim;++i) p[i] -= hdt * gl[i];
            }
            double ems = now_ms() - t0;
            long long ff = ctx.full_forces, fgp = ctx.fg_passes, sp = ctx.short_passes;

            /* Pass 2: energy trace */
            memcpy(q, q0, dim*8); memcpy(p, p0, dim*8);
            int de = ns / 100; if (de < 1) de = 1;
            int nd = 0, blown = 0; double sum2 = 0.0, mx = 0.0;
            lj_grad_long_and_list(q, gl, dim, &ctx);
            for (int s = 1; s <= ns; ++s) {
                for (size_t i=0;i<dim;++i) p[i] -= hdt * gl[i];
                lj_short_grad_and_fg(q, gs, fg, 0, dim, &ctx);
                for (int m = 0; m < M; ++m) {
                    for (size_t i=0;i<dim;++i) p[i] -= c1 * gs[i];
                    for (size_t i=0;i<dim;++i) q[i] += hd * p[i];
                    lj_short_grad_and_fg(q, gs2, fg, 1, dim, &ctx);
                    for (size_t i=0;i<dim;++i) p[i] -= c2 * gs2[i] + cfg * fg[i];
                    for (size_t i=0;i<dim;++i) q[i] += hd * p[i];
                    lj_short_grad_and_fg(q, gs, fg, 0, dim, &ctx);
                    for (size_t i=0;i<dim;++i) p[i] -= c1 * gs[i];
                }
                lj_grad_long_and_list(q, gl, dim, &ctx);
                for (size_t i=0;i<dim;++i) p[i] -= hdt * gl[i];
                if (s % de == 0) {
                    double E = total_energy(q, p, gs2, &ctx);
                    if (!isfinite(E) || fabs(E-E0) > 1e4) { blown = 1; break; }
                    double d = fabs(E-E0); if (d > mx) mx = d; sum2 += d*d; nd++;
                }
            }
            if (blown || nd == 0) continue;
            printf("HROW scheme=r-RESPA-FG4-M%d steps=%d full_forces=%lld fg_passes=%lld short_passes=%lld time_ms=%.3f rel_rms_dE=%.6e rel_max_dE=%.6e\n",
                   M, ns, ff, fgp, sp, ems, sqrt(sum2/nd)/fabs(E0), mx/fabs(E0));
        }
    }
    free(q0); free(p0); free(q); free(p); free(gl); free(gs); free(gs2); free(fg);
    return 0;
}
'''


def run_hybrid_respa_fg4_c99() -> dict[str, Any]:
    gcc = shutil.which("gcc")
    assert gcc
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "hybrid.c"
        exe = Path(td) / "hybrid"
        src.write_text(C_HYBRID)
        subprocess.run([gcc, "-O3", "-march=native", "-std=c99", f"-I{HEADER_PATH.parent}", str(src), "-lm", "-o", str(exe)], check=True)
        proc = subprocess.run([str(exe)], capture_output=True, text=True, check=True)

    rows = []
    for ln in proc.stdout.strip().splitlines():
        if not ln.startswith("HROW"):
            continue
        r: dict[str, Any] = {}
        for tok in ln.split()[1:]:
            k, v = tok.split("=", 1)
            if k == "scheme": r[k] = v
            elif k in ("steps", "full_forces", "fg_passes", "short_passes"): r[k] = int(v)
            else: r[k] = float(v)
        rows.append(r)

    print("\n=== Part A: Hybrid r-RESPA (outer) + FG-4A (inner) on C99 Liquid Argon (N=108, T_sim=10.0) ===", flush=True)
    summary = {}
    for tol in (1e-4, 1e-5):
        best = {}
        for r in rows:
            if r["rel_rms_dE"] <= tol:
                sc = r["scheme"]
                if sc not in best or r["time_ms"] < best[sc]["time_ms"]:
                    best[sc] = r
        print(f"  Target rel_rms_dE <= {tol:.0e}:", flush=True)
        for sc, x in sorted(best.items(), key=lambda kv: kv[1]["time_ms"]):
            print(f"    {sc:16s} | time={x['time_ms']:6.1f} ms | full_forces={x['full_forces']:4d} (fg={x['fg_passes']:4d}, short={x['short_passes']:4d}) | rms_dE={x['rel_rms_dE']:.2e}", flush=True)
        summary[f"rel_rms_dE<={tol:.0e}"] = best
    return {"summary": summary, "rows": rows}


def main() -> None:
    t0 = time.time()
    part_a = run_hybrid_respa_fg4_c99()
    part_b = run_mlip_autodiff_fg_experiment()
    out = {
        "experiment": "exp24_mlip_fg_and_respa_fg",
        "part_a_hybrid_respa_fg4_c99": part_a,
        "part_b_mlip_autodiff_fg4_pytorch": part_b,
        "seconds": round(time.time() - t0, 2),
    }
    p = ROOT / "experiments" / "exp24_mlip_fg_and_respa_fg_summary.json"
    p.write_text(json.dumps(out, indent=2) + "\n")
    print(f"\nSaved {p} in {out['seconds']}s")


if __name__ == "__main__":
    main()
