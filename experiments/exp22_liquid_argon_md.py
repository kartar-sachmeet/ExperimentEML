"""Experiment 22: 3D Liquid Argon NVE Molecular Dynamics Benchmark.

Tests whether EML-family high-order symplectic integrators (EML-4S, EML-RKN-4S,
EML-5S, EML-6S, EML-O6-9S) reduce force evaluations (>= 20% target) and real
wall-clock runtime on the same machine while preserving both:
  1. Energy conservation (relative RMS and max |Delta E| / |E_0|), and
  2. Liquid structure (Radial Distribution Function g(r) vs ultra-fine reference).

System:
  - N = 256 Argon atoms (4x4x4 FCC melted & equilibrated to liquid state)
  - Reduced Lennard-Jones units (eps=1, sigma=1, m=1): rho* = 0.8442, T* ~ 0.85
  - Simulation duration: T_sim = 10.0 reduced time units (~21.6 ps liquid Argon)
  - Tested in BOTH:
      (A) C^4-smooth tapered LJ (r_on=2.0, r_c=2.5, degree-9 switch in r^2)
      (B) Standard C^1 shifted-force LJ (r_c=2.5)
  - Compiled in C99 (-O3 -march=native) using EML-based Products/eml-integrators/eml_integrators.h.

Baselines included (all serious textbook/literature integrators):
  - VERLET (2nd-order, 1 force eval/step)
  - YOSHIDA-4 (4th-order, 3 force evals/step)
  - PEFRL (Omelyan 2002, 4th-order, 4 force evals/step)
  - SUZUKI-4 (4th-order, 5 force evals/step)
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

static const double YOSHIDA4_A[4] = {
    0.6756035959798288, -0.1756035959798288, -0.1756035959798288, 0.6756035959798288
};
static const double YOSHIDA4_B[3] = {
    1.3512071919596578, -1.7024143839193153, 1.3512071919596578
};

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

static const eml_splitting_scheme_t BASE_VERLET   = {"VERLET",    2, 1, VERLET_A,   VERLET_B};
static const eml_splitting_scheme_t BASE_YOSHIDA4 = {"YOSHIDA-4", 4, 3, YOSHIDA4_A, YOSHIDA4_B};
static const eml_splitting_scheme_t BASE_PEFRL    = {"PEFRL",     4, 4, PEFRL_A,    PEFRL_B};
static const eml_splitting_scheme_t BASE_SUZUKI4  = {"SUZUKI-4",  4, 5, SUZUKI4_A,  SUZUKI4_B};

typedef struct {
    int n_atoms;
    double L;
    double inv_L;
    double rc;
    double rc2;
    double ron2;
    double inv_span;
    int smooth_c4; /* 1 = C^4 degree-9 tapered LJ, 0 = C^1 shifted-force LJ */
    double v_rc;
    double dv_rc;
    double last_pe;
    long long force_calls;
} lj_ctx_t;

static inline double wrap_delta(double d, double L, double inv_L) {
    return d - L * round(d * inv_L);
}

static void lj_grad_v(const double *q, double *grad, size_t dim, void *vctx) {
    lj_ctx_t *ctx = (lj_ctx_t *)vctx;
    int N = ctx->n_atoms;
    double L = ctx->L;
    double inv_L = ctx->inv_L;
    double rc2 = ctx->rc2;
    double ron2 = ctx->ron2;
    double inv_span = ctx->inv_span;
    int smooth_c4 = ctx->smooth_c4;
    double rc = ctx->rc;
    double v_rc = ctx->v_rc;
    double dv_rc = ctx->dv_rc;

    memset(grad, 0, dim * sizeof(double));
    double pe = 0.0;

    for (int i = 0; i < N - 1; ++i) {
        double xi = q[3 * i + 0];
        double yi = q[3 * i + 1];
        double zi = q[3 * i + 2];
        double gxi = grad[3 * i + 0];
        double gyi = grad[3 * i + 1];
        double gzi = grad[3 * i + 2];

        for (int j = i + 1; j < N; ++j) {
            double dx = wrap_delta(xi - q[3 * j + 0], L, inv_L);
            double dy = wrap_delta(yi - q[3 * j + 1], L, inv_L);
            double dz = wrap_delta(zi - q[3 * j + 2], L, inv_L);
            double r2 = dx * dx + dy * dy + dz * dz;
            if (r2 >= rc2) continue;

            double inv_r2 = 1.0 / r2;
            double inv_r6 = inv_r2 * inv_r2 * inv_r2;
            double inv_r12 = inv_r6 * inv_r6;
            double v_lj = 4.0 * (inv_r12 - inv_r6);
            /* dV_lj / d(r^2) = -24 * inv_r2 * (2*inv_r12 - inv_r6) / 2 = -12 * inv_r2 * (2*inv_r12 - inv_r6) */
            double dv_dr2 = -12.0 * inv_r2 * (2.0 * inv_r12 - inv_r6);

            double pair_v, coeff; /* grad_i V = coeff * (r_i - r_j), so coeff = 2 * dV/d(r^2) */
            if (smooth_c4) {
                if (r2 <= ron2) {
                    pair_v = v_lj;
                    coeff = 2.0 * dv_dr2;
                } else {
                    double u = (r2 - ron2) * inv_span;
                    double u2 = u * u;
                    double u4 = u2 * u2;
                    double u5 = u4 * u;
                    /* S(u) = 1 - 126 u^5 + 420 u^6 - 540 u^7 + 315 u^8 - 70 u^9 (C^4 at 0 and 1) */
                    double S = 1.0 + u5 * (-126.0 + u * (420.0 + u * (-540.0 + u * (315.0 - 70.0 * u))));
                    double dS_du = u4 * (-630.0 + u * (2520.0 + u * (-3780.0 + u * (2520.0 - 630.0 * u))));
                    double dS_dr2 = dS_du * inv_span;
                    pair_v = v_lj * S;
                    coeff = 2.0 * (dv_dr2 * S + v_lj * dS_dr2);
                }
            } else {
                /* Standard C^1 shifted-force LJ: V_sf(r) = V(r) - V(rc) - (r - rc) V'(rc) */
                double r = sqrt(r2);
                pair_v = v_lj - v_rc - (r - rc) * dv_rc;
                /* dV_sf/dr = 2*r*dv_dr2 - dv_rc -> (1/r) dV_sf/dr = 2*dv_dr2 - dv_rc / r */
                coeff = 2.0 * dv_dr2 - dv_rc / r;
            }

            pe += pair_v;
            double gx = coeff * dx;
            double gy = coeff * dy;
            double gz = coeff * dz;
            gxi += gx;
            gyi += gy;
            gzi += gz;
            grad[3 * j + 0] -= gx;
            grad[3 * j + 1] -= gy;
            grad[3 * j + 2] -= gz;
        }
        grad[3 * i + 0] = gxi;
        grad[3 * i + 1] = gyi;
        grad[3 * i + 2] = gzi;
    }
    ctx->last_pe = pe;
    ctx->force_calls += 1;
}

static double kinetic_energy(const double *p, int N) {
    double ke = 0.0;
    for (int i = 0; i < 3 * N; ++i) ke += p[i] * p[i];
    return 0.5 * ke;
}

static double total_energy(const double *q, const double *p, double *grad_buf, lj_ctx_t *ctx) {
    long long saved = ctx->force_calls;
    lj_grad_v(q, grad_buf, (size_t)(3 * ctx->n_atoms), ctx);
    ctx->force_calls = saved; /* do not count diagnostic energy eval against integrator cost */
    return kinetic_energy(p, ctx->n_atoms) + ctx->last_pe;
}

static void accum_rdf(const double *q, int N, double L, double inv_L, int n_bins, double r_max, double *hist) {
    double dr = r_max / n_bins;
    for (int i = 0; i < N - 1; ++i) {
        double xi = q[3 * i + 0], yi = q[3 * i + 1], zi = q[3 * i + 2];
        for (int j = i + 1; j < N; ++j) {
            double dx = wrap_delta(xi - q[3 * j + 0], L, inv_L);
            double dy = wrap_delta(yi - q[3 * j + 1], L, inv_L);
            double dz = wrap_delta(zi - q[3 * j + 2], L, inv_L);
            double r = sqrt(dx * dx + dy * dy + dz * dz);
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
        double r1 = b * dr;
        double r2 = (b + 1) * dr;
        double shell_vol = (4.0 / 3.0) * pi * (r2 * r2 * r2 - r1 * r1 * r1);
        double ideal = shell_vol * rho * (double)N * (double)n_samples;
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
    double u1 = rand_uniform() + 1e-15;
    double u2 = rand_uniform();
    return sqrt(-2.0 * log(u1)) * cos(6.28318530717958647692 * u2);
}

static void init_fcc_and_equilibrate(double *q, double *p, double *grad, lj_ctx_t *ctx, double target_T) {
    int nc = 3; /* 4*3^3 = 108 atoms (classic Frenkel-Smit liquid argon box, L=5.039 > 2*rc=5.0) */
    double a = ctx->L / nc;
    double basis[4][3] = {{0,0,0}, {0.5,0.5,0}, {0.5,0,0.5}, {0,0.5,0.5}};
    int idx = 0;
    for (int ix = 0; ix < nc; ++ix)
        for (int iy = 0; iy < nc; ++iy)
            for (int iz = 0; iz < nc; ++iz)
                for (int b = 0; b < 4; ++b) {
                    q[3 * idx + 0] = (ix + basis[b][0]) * a;
                    q[3 * idx + 1] = (iy + basis[b][1]) * a;
                    q[3 * idx + 2] = (iz + basis[b][2]) * a;
                    idx++;
                }
    int N = ctx->n_atoms;
    double cm[3] = {0, 0, 0};
    for (int i = 0; i < N; ++i) {
        for (int d = 0; d < 3; ++d) {
            p[3 * i + d] = rand_normal();
            cm[d] += p[3 * i + d];
        }
    }
    for (int i = 0; i < N; ++i)
        for (int d = 0; d < 3; ++d) p[3 * i + d] -= cm[d] / N;

    /* Melt & equilibrate at target_T using Velocity Verlet dt=0.002 */
    for (int step = 0; step < 2000; ++step) {
        eml_symplectic_step(q, p, grad, (size_t)(3 * N), 0.002, 1.0, lj_grad_v, ctx, &BASE_VERLET);
        if (step % 20 == 0) {
            double T_cur = 2.0 * kinetic_energy(p, N) / (3.0 * (N - 1));
            double sc = sqrt(target_T / T_cur);
            for (int i = 0; i < 3 * N; ++i) p[i] *= sc;
        }
    }
    /* NVE settle for 1000 steps */
    for (int step = 0; step < 1000; ++step) {
        eml_symplectic_step(q, p, grad, (size_t)(3 * N), 0.002, 1.0, lj_grad_v, ctx, &BASE_VERLET);
    }
    /* Wrap positions into [0, L) */
    for (int i = 0; i < 3 * N; ++i) {
        q[i] = fmod(q[i], ctx->L);
        if (q[i] < 0.0) q[i] += ctx->L;
    }
    ctx->force_calls = 0;
}

static double now_ms(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec * 1000.0 + ts.tv_nsec * 1e-6;
}

int main(int argc, char **argv) {
    int smooth_c4 = (argc > 1) ? atoi(argv[1]) : 1;
    int N = 108;
    double rho = 0.8442;
    double L = cbrt((double)N / rho);
    double rc = 2.5;
    double ron = 2.0;
    double inv_rc2 = 1.0 / (rc * rc);
    double inv_rc6 = inv_rc2 * inv_rc2 * inv_rc2;
    double inv_rc12 = inv_rc6 * inv_rc6;

    lj_ctx_t ctx;
    ctx.n_atoms = N;
    ctx.L = L;
    ctx.inv_L = 1.0 / L;
    ctx.rc = rc;
    ctx.rc2 = rc * rc;
    ctx.ron2 = ron * ron;
    ctx.inv_span = 1.0 / (rc * rc - ron * ron);
    ctx.smooth_c4 = smooth_c4;
    ctx.v_rc = 4.0 * (inv_rc12 - inv_rc6);
    ctx.dv_rc = -24.0 * (2.0 * inv_rc12 - inv_rc6) / rc;
    ctx.force_calls = 0;

    size_t dim = (size_t)(3 * N);
    double *q0 = (double *)malloc(dim * sizeof(double));
    double *p0 = (double *)malloc(dim * sizeof(double));
    double *q  = (double *)malloc(dim * sizeof(double));
    double *p  = (double *)malloc(dim * sizeof(double));
    double *g  = (double *)malloc(dim * sizeof(double));

    init_fcc_and_equilibrate(q0, p0, g, &ctx, 0.85);
    double E0 = total_energy(q0, p0, g, &ctx);
    double T0 = 2.0 * kinetic_energy(p0, N) / (3.0 * (N - 1));

    double T_sim = 10.0;
    int n_bins = 100;
    double r_max = 0.5 * L;
    double *rdf_ref = (double *)calloc((size_t)n_bins, sizeof(double));
    double *rdf_cur = (double *)calloc((size_t)n_bins, sizeof(double));

    /* Ultra-fine reference run: VERLET at dt=0.001 (10,000 steps) */
    memcpy(q, q0, dim * sizeof(double));
    memcpy(p, p0, dim * sizeof(double));
    int ref_steps = 10000;
    int ref_sample_every = 100; /* 100 snapshots */
    int ref_samples = 0;
    for (int s = 1; s <= ref_steps; ++s) {
        eml_symplectic_step(q, p, g, dim, T_sim / ref_steps, 1.0, lj_grad_v, &ctx, &BASE_VERLET);
        if (s % ref_sample_every == 0) {
            accum_rdf(q, N, L, ctx.inv_L, n_bins, r_max, rdf_ref);
            ref_samples++;
        }
    }
    normalize_rdf(rdf_ref, n_bins, r_max, N, L, ref_samples);
    double rdf_peak_val = 0.0, rdf_peak_r = 0.0;
    for (int b = 0; b < n_bins; ++b) {
        if (rdf_ref[b] > rdf_peak_val) {
            rdf_peak_val = rdf_ref[b];
            rdf_peak_r = (b + 0.5) * (r_max / n_bins);
        }
    }

    printf("META smooth_c4=%d N=%d rho=%.4f L=%.6f T0=%.6f E0=%.6f T_sim=%.2f rdf_peak_r=%.4f rdf_peak_g=%.4f\n",
           smooth_c4, N, rho, L, T0, E0, T_sim, rdf_peak_r, rdf_peak_val);

    const eml_splitting_scheme_t *schemes[] = {
        &BASE_VERLET,
        &BASE_YOSHIDA4,
        &BASE_PEFRL,
        &BASE_SUZUKI4,
        &EML_SCHEME_4S,
        &EML_SCHEME_RKN_4S,
        &EML_SCHEME_5S,
        &EML_SCHEME_6S,
        &EML_SCHEME_O6_9S,
    };
    int n_schemes = (int)(sizeof(schemes) / sizeof(schemes[0]));

    /* Step-count ladder covering dt from ~0.00125 to ~0.05 */
    int step_counts[] = {200, 250, 320, 400, 500, 625, 800, 1000, 1250, 1600, 2000, 2500, 3200, 4000, 5000, 8000};
    int n_steps_list = (int)(sizeof(step_counts) / sizeof(step_counts[0]));

    for (int si = 0; si < n_schemes; ++si) {
        const eml_splitting_scheme_t *sc = schemes[si];
        for (int ki = 0; ki < n_steps_list; ++ki) {
            int n_steps = step_counts[ki];
            long long total_forces = (long long)n_steps * (long long)sc->stages;
            /* Cap at 8,000 force evals */
            if (total_forces > 8000) continue;
            if (sc->order == 2 && n_steps < 500) continue;

            double dt = T_sim / (double)n_steps;
            memcpy(q, q0, dim * sizeof(double));
            memcpy(p, p0, dim * sizeof(double));
            memset(rdf_cur, 0, (size_t)n_bins * sizeof(double));
            ctx.force_calls = 0;

            int diag_every = n_steps / 100;
            if (diag_every < 1) diag_every = 1;
            int n_diag = 0;
            double max_dE = 0.0, sum_dE2 = 0.0;
            int blown = 0;

            /* Time PURE integration (no diagnostics inside timing loop!) */
            double t0 = now_ms();
            for (int s = 1; s <= n_steps; ++s) {
                eml_symplectic_step(q, p, g, dim, dt, 1.0, lj_grad_v, &ctx, sc);
            }
            double elapsed_ms = now_ms() - t0;

            /* Second pass for exact energy trace + g(r) diagnostics (same trajectory) */
            memcpy(q, q0, dim * sizeof(double));
            memcpy(p, p0, dim * sizeof(double));
            long long measured_forces = ctx.force_calls;
            for (int s = 1; s <= n_steps; ++s) {
                eml_symplectic_step(q, p, g, dim, dt, 1.0, lj_grad_v, &ctx, sc);
                if (s % diag_every == 0) {
                    double E = total_energy(q, p, g, &ctx);
                    if (!isfinite(E) || fabs(E - E0) > 1e4) {
                        blown = 1;
                        break;
                    }
                    double dE = fabs(E - E0);
                    if (dE > max_dE) max_dE = dE;
                    sum_dE2 += (E - E0) * (E - E0);
                    accum_rdf(q, N, L, ctx.inv_L, n_bins, r_max, rdf_cur);
                    n_diag++;
                }
            }

            if (blown || n_diag == 0) {
                printf("ROW scheme=%s order=%d stages=%d steps=%d dt=%.6f force_evals=%lld time_ms=%.3f rel_rms_dE=nan rel_max_dE=nan rdf_l2=nan rdf_linf=nan blown=1\n",
                       sc->name, sc->order, sc->stages, n_steps, dt, measured_forces, elapsed_ms);
                continue;
            }
            normalize_rdf(rdf_cur, n_bins, r_max, N, L, n_diag);
            double l2 = 0.0, linf = 0.0;
            for (int b = 0; b < n_bins; ++b) {
                double diff = fabs(rdf_cur[b] - rdf_ref[b]);
                l2 += diff * diff;
                if (diff > linf) linf = diff;
            }
            l2 = sqrt(l2 / n_bins);
            double rel_rms = sqrt(sum_dE2 / n_diag) / fabs(E0);
            double rel_max = max_dE / fabs(E0);

            printf("ROW scheme=%s order=%d stages=%d steps=%d dt=%.6f force_evals=%lld time_ms=%.3f rel_rms_dE=%.6e rel_max_dE=%.6e rdf_l2=%.6f rdf_linf=%.6f blown=0\n",
                   sc->name, sc->order, sc->stages, n_steps, dt, measured_forces, elapsed_ms, rel_rms, rel_max, l2, linf);
        }
    }

    free(q0); free(p0); free(q); free(p); free(g); free(rdf_ref); free(rdf_cur);
    return 0;
}
'''


def _parse_output(stdout: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    meta: dict[str, Any] = {}
    rows: list[dict[str, Any]] = []
    for ln in stdout.strip().splitlines():
        parts = ln.split()
        if not parts:
            continue
        if parts[0] == "META":
            for tok in parts[1:]:
                k, v = tok.split("=", 1)
                meta[k] = float(v) if "." in v else int(v)
        elif parts[0] == "ROW":
            row: dict[str, Any] = {}
            for tok in parts[1:]:
                k, v = tok.split("=", 1)
                if k == "scheme":
                    row[k] = v
                elif k in ("order", "stages", "steps", "force_evals", "blown"):
                    row[k] = int(v)
                else:
                    row[k] = None if v == "nan" else float(v)
            rows.append(row)
    return meta, rows


def _analyze_targets(rows: list[dict[str, Any]], targets: tuple[float, ...] = (1e-4, 1e-5, 1e-6)) -> dict[str, Any]:
    baselines = {"VERLET", "YOSHIDA-4", "PEFRL", "SUZUKI-4"}
    eml_set = {"EML-4S", "EML-RKN-4S", "EML-5S", "EML-6S", "EML-O6-9S"}
    out: dict[str, Any] = {}

    for tol in targets:
        best_per_scheme: dict[str, dict[str, Any]] = {}
        for r in rows:
            if r["blown"] or r["rel_rms_dE"] is None:
                continue
            if r["rel_rms_dE"] <= tol and r["rdf_l2"] <= 0.05:
                sc = r["scheme"]
                if sc not in best_per_scheme or r["force_evals"] < best_per_scheme[sc]["force_evals"]:
                    best_per_scheme[sc] = r

        base_cands = [v for k, v in best_per_scheme.items() if k in baselines]
        eml_cands = [v for k, v in best_per_scheme.items() if k in eml_set]
        best_base = min(base_cands, key=lambda x: x["force_evals"]) if base_cands else None
        best_eml = min(eml_cands, key=lambda x: x["force_evals"]) if eml_cands else None

        force_saving_pct = None
        time_saving_pct = None
        meets_20pct_criterion = False
        if best_base and best_eml:
            force_saving_pct = round(100.0 * (best_base["force_evals"] - best_eml["force_evals"]) / best_base["force_evals"], 2)
            time_saving_pct = round(100.0 * (best_base["time_ms"] - best_eml["time_ms"]) / best_base["time_ms"], 2)
            meets_20pct_criterion = (force_saving_pct >= 20.0) and (best_eml["time_ms"] < best_base["time_ms"])

        out[f"rel_rms_dE<={tol:.0e}"] = {
            "best_per_scheme": {
                k: {
                    "dt": v["dt"],
                    "force_evals": v["force_evals"],
                    "time_ms": v["time_ms"],
                    "rel_rms_dE": v["rel_rms_dE"],
                    "rel_max_dE": v["rel_max_dE"],
                    "rdf_l2": v["rdf_l2"],
                }
                for k, v in sorted(best_per_scheme.items(), key=lambda kv: kv[1]["force_evals"])
            },
            "best_baseline": best_base["scheme"] if best_base else None,
            "best_baseline_forces": best_base["force_evals"] if best_base else None,
            "best_baseline_ms": best_base["time_ms"] if best_base else None,
            "best_eml": best_eml["scheme"] if best_eml else None,
            "best_eml_forces": best_eml["force_evals"] if best_eml else None,
            "best_eml_ms": best_eml["time_ms"] if best_eml else None,
            "force_saving_pct_vs_best_baseline": force_saving_pct,
            "runtime_saving_pct_vs_best_baseline": time_saving_pct,
            "meets_20pct_force_and_runtime_criterion": meets_20pct_criterion,
        }
    return out


def main() -> None:
    t0 = time.time()
    gcc = shutil.which("gcc")
    assert gcc, "gcc is required to run exp22_liquid_argon_md.py"

    results: dict[str, Any] = {"experiment": "exp22_liquid_argon_md", "regimes": {}}
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "argon_md.c"
        exe = Path(td) / "argon_md"
        src.write_text(C_SOURCE)
        subprocess.run(
            [gcc, "-O3", "-march=native", "-std=c99", f"-I{HEADER_PATH.parent}", str(src), "-lm", "-o", str(exe)],
            check=True,
        )

        for label, flag in [("smooth_c4_lj", "1"), ("shifted_force_c1_lj", "0")]:
            print(f"\n=== Running 3D Liquid Argon (N=108, T_sim=10.0) [{label}] ===", flush=True)
            proc = subprocess.run([str(exe), flag], capture_output=True, text=True, check=True)
            meta, rows = _parse_output(proc.stdout)
            analysis = _analyze_targets(rows)
            results["regimes"][label] = {"meta": meta, "analysis": analysis, "rows": rows}
            print(f"  State: N={meta['N']}, rho*={meta['rho']}, T*={meta['T0']:.3f}, E0={meta['E0']:.2f}, g(r) peak={meta['rdf_peak_g']:.2f} @ r={meta['rdf_peak_r']:.3f}", flush=True)
            for tol_k, info in analysis.items():
                print(f"  Target {tol_k}:", flush=True)
                for sc, vals in info["best_per_scheme"].items():
                    print(f"    {sc:12s} | forces={vals['force_evals']:5d} | time={vals['time_ms']:7.1f} ms | rms_dE={vals['rel_rms_dE']:.2e} | max_dE={vals['rel_max_dE']:.2e} | rdf_L2={vals['rdf_l2']:.4f}", flush=True)
                print(
                    f"    => Best Baseline: {info['best_baseline']} ({info['best_baseline_forces']} forces, {info['best_baseline_ms']} ms) | "
                    f"Best EML: {info['best_eml']} ({info['best_eml_forces']} forces, {info['best_eml_ms']} ms) | "
                    f"Force saving={info['force_saving_pct_vs_best_baseline']}% | Runtime saving={info['runtime_saving_pct_vs_best_baseline']}% | "
                    f"20% target met={info['meets_20pct_force_and_runtime_criterion']}",
                    flush=True,
                )

    results["seconds"] = round(time.time() - t0, 3)
    out_p = ROOT / "experiments" / "exp22_liquid_argon_md_summary.json"
    out_p.write_text(json.dumps(results, indent=2) + "\n")
    print(f"\nSaved {out_p} in {results['seconds']}s")


if __name__ == "__main__":
    main()
