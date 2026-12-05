"""Experiment 23: Force-Gradient (Chin 1997 / Omelyan 2002) & Multi-Timestep r-RESPA
on 3D Liquid Argon NVE Molecular Dynamics.

Directly tests whether the next two algorithmic levers beyond standard ABA/BAB
operator splittings beat the strongest literature baseline (Omelyan PEFRL 2002)
as well as Velocity Verlet, Suzuki-4, EML-4S, and EML-5S by >= 20% in BOTH
force evaluations AND real C99 wall-clock runtime while preserving energy
conservation and liquid radial distribution function g(r):

  1. FG-4A (Chin 1997 / Takahashi-Imada-4, FSAL):
       K(1/6) D(1/2) K_FG(2/3, c_fg=-1/72) D(1/2) K(1/6)
       All-positive 4th-order weights; only 2 full force evaluations + 1 cached-pair
       matrix-free analytical Hessian-vector pass (2 * H_V(q) * grad V(q)) per step.
  2. r-RESPA (Tuckerman-Berne-Martyna 1992):
       C^4-smooth short/long range split at [1.25, 1.55] sigma with M=2, 3, 4 inner
       short-range substeps per outer long-range step (short-range pair list cached).
  3. Baselines on the EXACT same equilibrated N=108 liquid argon microstate:
       VERLET, SUZUKI-4, PEFRL (Omelyan 2002), EML-4S, EML-5S.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
HEADER_PATH = ROOT / "EML-based Products" / "eml-integrators" / "eml_integrators.h"

C_SOURCE = r'''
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
static const double SUZUKI4_A[6] = {
    0.20724538589718786, 0.4144907717943757, -0.12173615769156357,
    -0.12173615769156357, 0.4144907717943757, 0.20724538589718786
};
static const double SUZUKI4_B[5] = {
    0.4144907717943757, 0.4144907717943757, -0.6579630871775028,
    0.4144907717943757, 0.4144907717943757
};
static const double PEFRL_A[5] = {
    0.1786178958448091, -0.06626458266981849, 0.7752933736500188,
    -0.06626458266981849, 0.1786178958448091
};
static const double PEFRL_B[4] = {
    0.7123418310626056, -0.2123418310626056,
    -0.2123418310626056, 0.7123418310626056
};

static const eml_splitting_scheme_t BASE_VERLET  = {"VERLET",   2, 1, VERLET_A,  VERLET_B};
static const eml_splitting_scheme_t BASE_PEFRL   = {"PEFRL",    4, 4, PEFRL_A,   PEFRL_B};
static const eml_splitting_scheme_t BASE_SUZUKI4 = {"SUZUKI-4", 4, 5, SUZUKI4_A, SUZUKI4_B};

#define MAX_PAIRS 8192

typedef struct {
    int i, j;
    double dx, dy, dz;
    double phi1, phi2;
} active_pair_t;

typedef struct {
    int n_atoms;
    double L, inv_L;
    double rc2, ron2, inv_span;
    double rs_on2, rs_off2, inv_s_span;
    double last_pe;
    long long force_calls;
    long long fg_calls;
    long long short_calls;
    active_pair_t pairs[MAX_PAIRS];
    int n_pairs;
    int short_i[MAX_PAIRS], short_j[MAX_PAIRS];
    int n_short_pairs;
} lj_ctx_t;

static inline double wrap_delta(double d, double L, double inv_L) {
    return d - L * round(d * inv_L);
}

static inline void eval_c4_lj(
    double r2, double ron2, double inv_span,
    double *v_out, double *dv_out, double *d2v_out
) {
    double inv_r2 = 1.0 / r2;
    double inv_r6 = inv_r2 * inv_r2 * inv_r2;
    double inv_r12 = inv_r6 * inv_r6;
    double v = 4.0 * (inv_r12 - inv_r6);
    double dv = -12.0 * inv_r2 * (2.0 * inv_r12 - inv_r6);
    double d2v = 12.0 * (inv_r2 * inv_r2) * (14.0 * inv_r12 - 4.0 * inv_r6);
    if (r2 <= ron2) {
        *v_out = v; *dv_out = dv; *d2v_out = d2v;
        return;
    }
    double u = (r2 - ron2) * inv_span;
    double u2 = u * u;
    double u3 = u2 * u;
    double u4 = u2 * u2;
    double u5 = u4 * u;
    double S = 1.0 + u5 * (-126.0 + u * (420.0 + u * (-540.0 + u * (315.0 - 70.0 * u))));
    double dS = u4 * (-630.0 + u * (2520.0 + u * (-3780.0 + u * (2520.0 - 630.0 * u)))) * inv_span;
    double d2S = u3 * (-2520.0 + u * (12600.0 + u * (-22680.0 + u * (17640.0 - 5040.0 * u)))) * (inv_span * inv_span);
    *v_out = v * S;
    *dv_out = dv * S + v * dS;
    *d2v_out = d2v * S + 2.0 * dv * dS + v * d2S;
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
            double v, dv, d2v;
            eval_c4_lj(r2, ron2, inv_span, &v, &dv, &d2v);
            pe += v;
            double c = 2.0 * dv;
            double gx = c * dx, gy = c * dy, gz = c * dz;
            gxi += gx; gyi += gy; gzi += gz;
            grad[3*j] -= gx; grad[3*j+1] -= gy; grad[3*j+2] -= gz;
        }
        grad[3*i] = gxi; grad[3*i+1] = gyi; grad[3*i+2] = gzi;
    }
    ctx->last_pe = pe;
    ctx->force_calls += 1;
}

/* Compute grad V(q) AND cached-pair analytical force-gradient fg = 2 * H_V(q) * grad V(q) */
static void lj_grad_and_fg(const double *q, double *grad, double *fg, size_t dim, lj_ctx_t *ctx) {
    int N = ctx->n_atoms;
    double L = ctx->L, inv_L = ctx->inv_L, rc2 = ctx->rc2, ron2 = ctx->ron2, inv_span = ctx->inv_span;
    memset(grad, 0, dim * sizeof(double));
    memset(fg, 0, dim * sizeof(double));
    double pe = 0.0;
    int np = 0;

    for (int i = 0; i < N - 1; ++i) {
        double xi = q[3*i], yi = q[3*i+1], zi = q[3*i+2];
        double gxi = grad[3*i], gyi = grad[3*i+1], gzi = grad[3*i+2];
        for (int j = i + 1; j < N; ++j) {
            double dx = wrap_delta(xi - q[3*j], L, inv_L);
            double dy = wrap_delta(yi - q[3*j+1], L, inv_L);
            double dz = wrap_delta(zi - q[3*j+2], L, inv_L);
            double r2 = dx*dx + dy*dy + dz*dz;
            if (r2 >= rc2) continue;
            double v, dv, d2v;
            eval_c4_lj(r2, ron2, inv_span, &v, &dv, &d2v);
            pe += v;
            double phi1 = 2.0 * dv;
            double phi2 = 4.0 * d2v;
            double gx = phi1 * dx, gy = phi1 * dy, gz = phi1 * dz;
            gxi += gx; gyi += gy; gzi += gz;
            grad[3*j] -= gx; grad[3*j+1] -= gy; grad[3*j+2] -= gz;
            if (np < MAX_PAIRS) {
                ctx->pairs[np].i = i;
                ctx->pairs[np].j = j;
                ctx->pairs[np].dx = dx;
                ctx->pairs[np].dy = dy;
                ctx->pairs[np].dz = dz;
                ctx->pairs[np].phi1 = phi1;
                ctx->pairs[np].phi2 = phi2;
                np++;
            }
        }
        grad[3*i] = gxi; grad[3*i+1] = gyi; grad[3*i+2] = gzi;
    }
    ctx->last_pe = pe;
    ctx->n_pairs = np;
    ctx->force_calls += 1;

    /* Pass 2: Matrix-free 2 * H_V(q) * grad over ONLY the ~np cached interacting pairs */
    for (int k = 0; k < np; ++k) {
        int i = ctx->pairs[k].i;
        int j = ctx->pairs[k].j;
        double dx = ctx->pairs[k].dx, dy = ctx->pairs[k].dy, dz = ctx->pairs[k].dz;
        double phi1 = ctx->pairs[k].phi1, phi2 = ctx->pairs[k].phi2;
        double dgx = grad[3*i]   - grad[3*j];
        double dgy = grad[3*i+1] - grad[3*j+1];
        double dgz = grad[3*i+2] - grad[3*j+2];
        double dot = dx * dgx + dy * dgy + dz * dgz;
        double hx = 2.0 * (phi1 * dgx + phi2 * dot * dx);
        double hy = 2.0 * (phi1 * dgy + phi2 * dot * dy);
        double hz = 2.0 * (phi1 * dgz + phi2 * dot * dz);
        fg[3*i]   += hx; fg[3*i+1] += hy; fg[3*i+2] += hz;
        fg[3*j]   -= hx; fg[3*j+1] -= hy; fg[3*j+2] -= hz;
    }
    ctx->fg_calls += 1;
}

/* Split force for r-RESPA: computes long-range grad AND caches short-range pair list (r2 < (rs_off + skin)^2) */
static void lj_grad_long_and_build_short_list(const double *q, double *g_long, size_t dim, lj_ctx_t *ctx) {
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
            if (r2 < skin2 && ns < MAX_PAIRS) {
                ctx->short_i[ns] = i;
                ctx->short_j[ns] = j;
                ns++;
            }
            if (r2 >= rc2 || r2 <= rs_on2) continue;
            double v, dv, d2v;
            eval_c4_lj(r2, ron2, inv_span, &v, &dv, &d2v);
            double c;
            if (r2 >= rs_off2) {
                c = 2.0 * dv;
            } else {
                double u = (r2 - rs_on2) * inv_s_span;
                double u2 = u*u, u4 = u2*u2, u5 = u4*u;
                double S = 1.0 + u5 * (-126.0 + u * (420.0 + u * (-540.0 + u * (315.0 - 70.0 * u))));
                double dS = u4 * (-630.0 + u * (2520.0 + u * (-3780.0 + u * (2520.0 - 630.0 * u)))) * inv_s_span;
                /* V_long = V * (1 - S) -> dV_long/dr2 = dv*(1-S) - v*dS */
                c = 2.0 * (dv * (1.0 - S) - v * dS);
            }
            double gx = c * dx, gy = c * dy, gz = c * dz;
            gxi += gx; gyi += gy; gzi += gz;
            g_long[3*j] -= gx; g_long[3*j+1] -= gy; g_long[3*j+2] -= gz;
        }
        g_long[3*i] = gxi; g_long[3*i+1] = gyi; g_long[3*i+2] = gzi;
    }
    ctx->n_short_pairs = ns;
    ctx->force_calls += 1;
}

static void lj_grad_short_cached(const double *q, double *g_short, size_t dim, lj_ctx_t *ctx) {
    double L = ctx->L, inv_L = ctx->inv_L, ron2 = ctx->ron2, inv_span = ctx->inv_span;
    double rs_on2 = ctx->rs_on2, rs_off2 = ctx->rs_off2, inv_s_span = ctx->inv_s_span;
    memset(g_short, 0, dim * sizeof(double));
    int ns = ctx->n_short_pairs;
    for (int k = 0; k < ns; ++k) {
        int i = ctx->short_i[k], j = ctx->short_j[k];
        double dx = wrap_delta(q[3*i] - q[3*j], L, inv_L);
        double dy = wrap_delta(q[3*i+1] - q[3*j+1], L, inv_L);
        double dz = wrap_delta(q[3*i+2] - q[3*j+2], L, inv_L);
        double r2 = dx*dx + dy*dy + dz*dz;
        if (r2 >= rs_off2) continue;
        double v, dv, d2v;
        eval_c4_lj(r2, ron2, inv_span, &v, &dv, &d2v);
        double c;
        if (r2 <= rs_on2) {
            c = 2.0 * dv;
        } else {
            double u = (r2 - rs_on2) * inv_s_span;
            double u2 = u*u, u4 = u2*u2, u5 = u4*u;
            double S = 1.0 + u5 * (-126.0 + u * (420.0 + u * (-540.0 + u * (315.0 - 70.0 * u))));
            double dS = u4 * (-630.0 + u * (2520.0 + u * (-3780.0 + u * (2520.0 - 630.0 * u)))) * inv_s_span;
            c = 2.0 * (dv * S + v * dS);
        }
        double gx = c * dx, gy = c * dy, gz = c * dz;
        g_short[3*i] += gx; g_short[3*i+1] += gy; g_short[3*i+2] += gz;
        g_short[3*j] -= gx; g_short[3*j+1] -= gy; g_short[3*j+2] -= gz;
    }
    ctx->short_calls += 1;
}

static double kinetic_energy(const double *p, int N) {
    double ke = 0.0;
    for (int i = 0; i < 3 * N; ++i) ke += p[i] * p[i];
    return 0.5 * ke;
}

static double total_energy(const double *q, const double *p, double *grad_buf, lj_ctx_t *ctx) {
    long long saved = ctx->force_calls;
    lj_grad_v(q, grad_buf, (size_t)(3 * ctx->n_atoms), ctx);
    ctx->force_calls = saved;
    return kinetic_energy(p, ctx->n_atoms) + ctx->last_pe;
}

static void accum_rdf(const double *q, int N, double L, double inv_L, int n_bins, double r_max, double *hist) {
    double dr = r_max / n_bins;
    for (int i = 0; i < N - 1; ++i) {
        double xi = q[3*i], yi = q[3*i+1], zi = q[3*i+2];
        for (int j = i + 1; j < N; ++j) {
            double dx = wrap_delta(xi - q[3*j], L, inv_L);
            double dy = wrap_delta(yi - q[3*j+1], L, inv_L);
            double dz = wrap_delta(zi - q[3*j+2], L, inv_L);
            double r = sqrt(dx*dx + dy*dy + dz*dz);
            if (r < r_max) {
                int b = (int)(r / dr);
                if (b >= 0 && b < n_bins) hist[b] += 2.0;
            }
        }
    }
}

static void normalize_rdf(double *hist, int n_bins, double r_max, int N, double L, int n_samples) {
    double dr = r_max / n_bins;
    double rho = (double)N / (L * L * L);
    double pi = 3.14159265358979323846;
    for (int b = 0; b < n_bins; ++b) {
        double r1 = b * dr, r2 = (b + 1) * dr;
        double ideal = (4.0 / 3.0) * pi * (r2*r2*r2 - r1*r1*r1) * rho * (double)N * (double)n_samples;
        hist[b] = (ideal > 0.0) ? (hist[b] / ideal) : 0.0;
    }
}

static uint64_t rng_s = 0x123456789ABCDEF0ULL;
static double rand_uniform(void) {
    uint64_t x = rng_s;
    x ^= x >> 12; x ^= x << 25; x ^= x >> 27;
    rng_s = x;
    return (double)((x * 0x2545F4914F6CDD1DULL) >> 11) * (1.0 / 9007199254740992.0);
}
static double rand_normal(void) {
    return sqrt(-2.0 * log(rand_uniform() + 1e-15)) * cos(6.28318530717958647692 * rand_uniform());
}

static void init_fcc_and_equilibrate(double *q, double *p, double *grad, lj_ctx_t *ctx, double target_T) {
    int nc = 3;
    double a = ctx->L / nc;
    double basis[4][3] = {{0,0,0}, {0.5,0.5,0}, {0.5,0,0.5}, {0,0.5,0.5}};
    int idx = 0;
    for (int ix = 0; ix < nc; ++ix)
        for (int iy = 0; iy < nc; ++iy)
            for (int iz = 0; iz < nc; ++iz)
                for (int b = 0; b < 4; ++b) {
                    q[3*idx] = (ix + basis[b][0]) * a;
                    q[3*idx+1] = (iy + basis[b][1]) * a;
                    q[3*idx+2] = (iz + basis[b][2]) * a;
                    idx++;
                }
    int N = ctx->n_atoms;
    double cm[3] = {0, 0, 0};
    for (int i = 0; i < N; ++i)
        for (int d = 0; d < 3; ++d) { p[3*i+d] = rand_normal(); cm[d] += p[3*i+d]; }
    for (int i = 0; i < N; ++i)
        for (int d = 0; d < 3; ++d) p[3*i+d] -= cm[d] / N;

    for (int step = 0; step < 2000; ++step) {
        eml_symplectic_step(q, p, grad, (size_t)(3 * N), 0.002, 1.0, lj_grad_v, ctx, &BASE_VERLET);
        if (step % 20 == 0) {
            double sc = sqrt(target_T / (2.0 * kinetic_energy(p, N) / (3.0 * (N - 1))));
            for (int i = 0; i < 3 * N; ++i) p[i] *= sc;
        }
    }
    for (int step = 0; step < 1000; ++step)
        eml_symplectic_step(q, p, grad, (size_t)(3 * N), 0.002, 1.0, lj_grad_v, ctx, &BASE_VERLET);
    for (int i = 0; i < 3 * N; ++i) { q[i] = fmod(q[i], ctx->L); if (q[i] < 0.0) q[i] += ctx->L; }
    ctx->force_calls = 0; ctx->fg_calls = 0; ctx->short_calls = 0;
}

static double now_ms(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec * 1000.0 + ts.tv_nsec * 1e-6;
}

/* Mode: 0=standard splitting, 1=FG-4A (FSAL), 2=r-RESPA-Verlet (M=2), 3=r-RESPA-Verlet (M=3), 4=r-RESPA-Verlet (M=4) */
static void run_one_method(
    const char *name, int mode, const eml_splitting_scheme_t *sc,
    const double *q0, const double *p0, double *q, double *p,
    double *g, double *g2, double *fg, lj_ctx_t *ctx,
    double T_sim, int n_steps, double E0,
    const double *rdf_ref, double *rdf_cur, int n_bins, double r_max
) {
    int N = ctx->n_atoms;
    size_t dim = (size_t)(3 * N);
    double dt = T_sim / (double)n_steps;

    /* Pass 1: Pure timed integration */
    memcpy(q, q0, dim * sizeof(double));
    memcpy(p, p0, dim * sizeof(double));
    ctx->force_calls = 0; ctx->fg_calls = 0; ctx->short_calls = 0;
    double t0 = now_ms();

    if (mode == 0) {
        for (int s = 0; s < n_steps; ++s)
            eml_symplectic_step(q, p, g, dim, dt, 1.0, lj_grad_v, ctx, sc);
    } else if (mode == 1) {
        /* Chin FG-4A (FSAL): K(1/6) D(1/2) K_FG(2/3, -1/72) D(1/2) K(1/6) */
        double c1 = dt / 6.0, c2 = 2.0 * dt / 3.0, cfg = -(dt * dt * dt) / 72.0, hd = 0.5 * dt;
        lj_grad_v(q, g, dim, ctx); /* initial force, reused via FSAL */
        for (int s = 0; s < n_steps; ++s) {
            for (size_t i = 0; i < dim; ++i) p[i] -= c1 * g[i];
            for (size_t i = 0; i < dim; ++i) q[i] += hd * p[i];
            lj_grad_and_fg(q, g2, fg, dim, ctx);
            for (size_t i = 0; i < dim; ++i) p[i] -= c2 * g2[i] + cfg * fg[i];
            for (size_t i = 0; i < dim; ++i) q[i] += hd * p[i];
            lj_grad_v(q, g, dim, ctx);
            for (size_t i = 0; i < dim; ++i) p[i] -= c1 * g[i];
        }
    } else {
        /* r-RESPA-Verlet with M = mode (2, 3, or 4) inner short-range steps per outer step */
        int M = mode;
        double dt_in = dt / (double)M;
        double half_dt = 0.5 * dt, half_in = 0.5 * dt_in;
        lj_grad_long_and_build_short_list(q, g, dim, ctx);
        for (int s = 0; s < n_steps; ++s) {
            for (size_t i = 0; i < dim; ++i) p[i] -= half_dt * g[i];
            for (int m = 0; m < M; ++m) {
                for (size_t i = 0; i < dim; ++i) q[i] += half_in * p[i];
                lj_grad_short_cached(q, g2, dim, ctx);
                for (size_t i = 0; i < dim; ++i) p[i] -= dt_in * g2[i];
                for (size_t i = 0; i < dim; ++i) q[i] += half_in * p[i];
            }
            lj_grad_long_and_build_short_list(q, g, dim, ctx);
            for (size_t i = 0; i < dim; ++i) p[i] -= half_dt * g[i];
        }
    }
    double elapsed_ms = now_ms() - t0;
    long long f_calls = ctx->force_calls, fg_calls = ctx->fg_calls, sh_calls = ctx->short_calls;

    /* Pass 2: Diagnostics (energy + g(r)) */
    memcpy(q, q0, dim * sizeof(double));
    memcpy(p, p0, dim * sizeof(double));
    memset(rdf_cur, 0, (size_t)n_bins * sizeof(double));
    int diag_every = n_steps / 100;
    if (diag_every < 1) diag_every = 1;
    int n_diag = 0, blown = 0;
    double max_dE = 0.0, sum_dE2 = 0.0;

    if (mode == 1) lj_grad_v(q, g, dim, ctx);
    if (mode >= 2) lj_grad_long_and_build_short_list(q, g, dim, ctx);

    for (int s = 1; s <= n_steps; ++s) {
        if (mode == 0) {
            eml_symplectic_step(q, p, g, dim, dt, 1.0, lj_grad_v, ctx, sc);
        } else if (mode == 1) {
            double c1 = dt / 6.0, c2 = 2.0 * dt / 3.0, cfg = -(dt * dt * dt) / 72.0, hd = 0.5 * dt;
            for (size_t i = 0; i < dim; ++i) p[i] -= c1 * g[i];
            for (size_t i = 0; i < dim; ++i) q[i] += hd * p[i];
            lj_grad_and_fg(q, g2, fg, dim, ctx);
            for (size_t i = 0; i < dim; ++i) p[i] -= c2 * g2[i] + cfg * fg[i];
            for (size_t i = 0; i < dim; ++i) q[i] += hd * p[i];
            lj_grad_v(q, g, dim, ctx);
            for (size_t i = 0; i < dim; ++i) p[i] -= c1 * g[i];
        } else {
            int M = mode;
            double dt_in = dt / (double)M, half_dt = 0.5 * dt, half_in = 0.5 * dt_in;
            for (size_t i = 0; i < dim; ++i) p[i] -= half_dt * g[i];
            for (int m = 0; m < M; ++m) {
                for (size_t i = 0; i < dim; ++i) q[i] += half_in * p[i];
                lj_grad_short_cached(q, g2, dim, ctx);
                for (size_t i = 0; i < dim; ++i) p[i] -= dt_in * g2[i];
                for (size_t i = 0; i < dim; ++i) q[i] += half_in * p[i];
            }
            lj_grad_long_and_build_short_list(q, g, dim, ctx);
            for (size_t i = 0; i < dim; ++i) p[i] -= half_dt * g[i];
        }

        if (s % diag_every == 0) {
            double E = total_energy(q, p, g2, ctx);
            if (!isfinite(E) || fabs(E - E0) > 1e4) { blown = 1; break; }
            double dE = fabs(E - E0);
            if (dE > max_dE) max_dE = dE;
            sum_dE2 += (E - E0) * (E - E0);
            accum_rdf(q, N, ctx->L, ctx->inv_L, n_bins, r_max, rdf_cur);
            n_diag++;
        }
    }

    if (blown || n_diag == 0) {
        printf("ROW scheme=%s steps=%d dt=%.6f full_forces=%lld fg_passes=%lld short_passes=%lld time_ms=%.3f rel_rms_dE=nan rel_max_dE=nan rdf_l2=nan blown=1\n",
               name, n_steps, dt, f_calls, fg_calls, sh_calls, elapsed_ms);
        return;
    }
    normalize_rdf(rdf_cur, n_bins, r_max, N, ctx->L, n_diag);
    double l2 = 0.0;
    for (int b = 0; b < n_bins; ++b) { double d = rdf_cur[b] - rdf_ref[b]; l2 += d * d; }
    l2 = sqrt(l2 / n_bins);
    printf("ROW scheme=%s steps=%d dt=%.6f full_forces=%lld fg_passes=%lld short_passes=%lld time_ms=%.3f rel_rms_dE=%.6e rel_max_dE=%.6e rdf_l2=%.6f blown=0\n",
           name, n_steps, dt, f_calls, fg_calls, sh_calls, elapsed_ms,
           sqrt(sum_dE2 / n_diag) / fabs(E0), max_dE / fabs(E0), l2);
}

int main(void) {
    int N = 108;
    double rho = 0.8442;
    double L = cbrt((double)N / rho);
    lj_ctx_t ctx;
    memset(&ctx, 0, sizeof(ctx));
    ctx.n_atoms = N; ctx.L = L; ctx.inv_L = 1.0 / L;
    ctx.ron2 = 2.0 * 2.0; ctx.rc2 = 2.5 * 2.5;
    ctx.inv_span = 1.0 / (ctx.rc2 - ctx.ron2);
    ctx.rs_on2 = 1.25 * 1.25; ctx.rs_off2 = 1.55 * 1.55;
    ctx.inv_s_span = 1.0 / (ctx.rs_off2 - ctx.rs_on2);

    size_t dim = (size_t)(3 * N);
    double *q0 = (double *)malloc(dim * sizeof(double));
    double *p0 = (double *)malloc(dim * sizeof(double));
    double *q  = (double *)malloc(dim * sizeof(double));
    double *p  = (double *)malloc(dim * sizeof(double));
    double *g  = (double *)malloc(dim * sizeof(double));
    double *g2 = (double *)malloc(dim * sizeof(double));
    double *fg = (double *)malloc(dim * sizeof(double));

    init_fcc_and_equilibrate(q0, p0, g, &ctx, 0.85);
    double E0 = total_energy(q0, p0, g, &ctx);
    double T0 = 2.0 * kinetic_energy(p0, N) / (3.0 * (N - 1));

    double T_sim = 10.0;
    int n_bins = 100;
    double r_max = 0.5 * L;
    double *rdf_ref = (double *)calloc((size_t)n_bins, sizeof(double));
    double *rdf_cur = (double *)calloc((size_t)n_bins, sizeof(double));

    memcpy(q, q0, dim * sizeof(double));
    memcpy(p, p0, dim * sizeof(double));
    int ref_steps = 10000;
    for (int s = 1; s <= ref_steps; ++s) {
        eml_symplectic_step(q, p, g, dim, T_sim / ref_steps, 1.0, lj_grad_v, &ctx, &BASE_VERLET);
        if (s % 100 == 0) accum_rdf(q, N, L, ctx.inv_L, n_bins, r_max, rdf_ref);
    }
    normalize_rdf(rdf_ref, n_bins, r_max, N, L, 100);
    printf("META N=%d rho=%.4f L=%.6f T0=%.6f E0=%.6f T_sim=%.2f\n", N, rho, L, T0, E0, T_sim);

    /* Fine geometric step ladder (12% spacing!) so there are NO coarse ladder-boundary artifacts */
    int std_steps[] = {300, 350, 400, 460, 530, 610, 700, 800, 920, 1060, 1220, 1400, 1600, 1850, 2150, 2500, 3000, 4000, 6000, 8000};
    int n_ladder = (int)(sizeof(std_steps) / sizeof(std_steps[0]));

    const eml_splitting_scheme_t *std_schemes[] = {&BASE_VERLET, &BASE_SUZUKI4, &BASE_PEFRL, &EML_SCHEME_4S, &EML_SCHEME_5S};
    for (int si = 0; si < 5; ++si) {
        for (int ki = 0; ki < n_ladder; ++ki) {
            int ns = std_steps[ki];
            long long tf = (long long)ns * std_schemes[si]->stages;
            if (tf > 8000) continue;
            if (std_schemes[si]->order == 2 && ns < 1200) continue;
            if (std_schemes[si]->order == 4 && ns < 350) continue;
            run_one_method(std_schemes[si]->name, 0, std_schemes[si], q0, p0, q, p, g, g2, fg, &ctx, T_sim, ns, E0, rdf_ref, rdf_cur, n_bins, r_max);
        }
    }

    /* FG-4A (Chin 1997 / Takahashi-Imada-4, FSAL, 2 full forces + 1 cached H*g per step) */
    for (int ki = 0; ki < n_ladder; ++ki) {
        int ns = std_steps[ki];
        if (ns * 2 > 5000) continue;
        run_one_method("FG-4A", 1, NULL, q0, p0, q, p, g, g2, fg, &ctx, T_sim, ns, E0, rdf_ref, rdf_cur, n_bins, r_max);
    }

    /* r-RESPA-Verlet (M = 2, 3, 4 inner short-range steps per outer long-range step) */
    const char *respa_names[] = {"r-RESPA-M2", "r-RESPA-M3", "r-RESPA-M4"};
    for (int mi = 0; mi < 3; ++mi) {
        int M = mi + 2;
        for (int ki = 0; ki < n_ladder; ++ki) {
            int ns = std_steps[ki];
            if (ns < 400 || ns > 3000) continue;
            run_one_method(respa_names[mi], M, NULL, q0, p0, q, p, g, g2, fg, &ctx, T_sim, ns, E0, rdf_ref, rdf_cur, n_bins, r_max);
        }
    }

    free(q0); free(p0); free(q); free(p); free(g); free(g2); free(fg); free(rdf_ref); free(rdf_cur);
    return 0;
}
'''


def main() -> None:
    t0 = time.time()
    gcc = shutil.which("gcc")
    assert gcc, "gcc required"
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "argon_fg_respa.c"
        exe = Path(td) / "argon_fg_respa"
        src.write_text(C_SOURCE)
        subprocess.run(
            [gcc, "-O3", "-march=native", "-std=c99", f"-I{HEADER_PATH.parent}", str(src), "-lm", "-o", str(exe)],
            check=True,
        )
        proc = subprocess.run([str(exe)], capture_output=True, text=True, check=True)

    meta: dict[str, Any] = {}
    rows: list[dict[str, Any]] = []
    for ln in proc.stdout.strip().splitlines():
        parts = ln.split()
        if parts[0] == "META":
            for tok in parts[1:]:
                k, v = tok.split("=", 1)
                meta[k] = float(v) if "." in v else int(v)
        elif parts[0] == "ROW":
            r: dict[str, Any] = {}
            for tok in parts[1:]:
                k, v = tok.split("=", 1)
                if k == "scheme":
                    r[k] = v
                elif k in ("steps", "full_forces", "fg_passes", "short_passes", "blown"):
                    r[k] = int(v)
                else:
                    r[k] = None if v == "nan" else float(v)
            rows.append(r)

    baselines = {"VERLET", "SUZUKI-4", "PEFRL"}
    print(f"=== Exp 23: Force-Gradient (FG-4A) & r-RESPA on 3D Liquid Argon (N={meta['N']}, rho*={meta['rho']}, T*={meta['T0']:.3f}, T_sim={meta['T_sim']}) ===")
    analysis: dict[str, Any] = {}
    for tol in (1e-4, 1e-5, 1e-6):
        best: dict[str, dict[str, Any]] = {}
        for r in rows:
            if r["blown"] or r["rel_rms_dE"] is None:
                continue
            if r["rel_rms_dE"] <= tol and r["rdf_l2"] <= 0.05:
                sc = r["scheme"]
                if sc not in best or r["time_ms"] < best[sc]["time_ms"]:
                    best[sc] = r
        ordered = sorted(best.values(), key=lambda x: x["time_ms"])
        base_best = min([x for x in ordered if x["scheme"] in baselines], key=lambda x: x["time_ms"])
        overall_best = ordered[0]
        f_sav = round(100.0 * (base_best["full_forces"] - overall_best["full_forces"]) / base_best["full_forces"], 2)
        t_sav = round(100.0 * (base_best["time_ms"] - overall_best["time_ms"]) / base_best["time_ms"], 2)
        print(f"\n--- Target rel_rms_dE <= {tol:.0e} (fine 12% step ladder, ranked by real C99 wall-clock runtime) ---")
        for x in ordered:
            print(
                f"  {x['scheme']:12s} | time={x['time_ms']:6.1f} ms | full_forces={x['full_forces']:5d} "
                f"(fg={x['fg_passes']:4d}, short={x['short_passes']:4d}) | rms_dE={x['rel_rms_dE']:.2e} | max_dE={x['rel_max_dE']:.2e} | rdf_L2={x['rdf_l2']:.4f}"
            )
        print(
            f"  ==> Winner: {overall_best['scheme']} vs Best Baseline {base_best['scheme']}: "
            f"Full-force saving={f_sav:+.2f}% | Wall-clock saving={t_sav:+.2f}% | Beats 20% target={f_sav >= 20.0 and t_sav >= 20.0}"
        )
        analysis[f"rel_rms_dE<={tol:.0e}"] = {
            "winner": overall_best["scheme"],
            "best_baseline": base_best["scheme"],
            "full_force_saving_pct": f_sav,
            "wall_clock_saving_pct": t_sav,
            "beats_20pct_both": (f_sav >= 20.0 and t_sav >= 20.0),
            "ranked": ordered,
        }

    out_p = ROOT / "experiments" / "exp23_argon_fg_respa_summary.json"
    out_p.write_text(json.dumps({"meta": meta, "analysis": analysis, "rows": rows, "seconds": round(time.time() - t0, 3)}, indent=2) + "\n")
    print(f"\nSaved {out_p} in {round(time.time() - t0, 2)}s")


if __name__ == "__main__":
    main()
