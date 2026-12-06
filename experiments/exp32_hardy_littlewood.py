#!/usr/bin/env python3
"""Experiment 32: 1st and 2nd Hardy-Littlewood Conjectures & Hensley-Richards Incompatibility.

Strictly follows TRUST_BOUNDARY.md (evidence first, claims second):
- NEVER claims an unconditional proof of HL1 or HL2 (both are open conjectures, and
  Hensley-Richards 1973 proved they are mutually incompatible).
- Pairs with the formal Lean 4 proof in `lean/EML/HardyLittlewood.lean` (`PROVED_LEAN4`,
  zero `sorry`, standard axioms only).
- Constructs from scratch (via a C-accelerated primorial-guided Simulated Annealing +
  2-opt sieve) and exhaustively verifies an explicit admissible k=447 tuple H_447
  in [0, 3158] (interval length x = 3159, pi(3159) = 446 < 447), checking missing
  residue classes modulo EVERY prime p <= 447 with zero skipped primes.
- Certifies Hardy-Littlewood singular series constants (C_2 twin primes, C_3 triples
  {0,2,6}, C_4 quadruples {0,2,6,8}, C_6 sextuples {0,4,6,10,12,16}, and S(H_447))
  in 256-bit `python-flint` Arb ball arithmetic (`CERTIFIED_ARB_256B`, radius < 1e-60).
- Runs a C-compiled (`gcc -O3`) segmented prime sieve up to N = 10^7 to benchmark:
    (a) HL1 quantitative accuracy against exact Arb logarithmic-integral predictions,
    (b) HL2 exhaustive finite checks (`BOUNDED_FINITE_CHECK`) over all 2 <= x <= y
        with x + y <= 50,000 AND all 2 <= y <= 10^7 - x at key fixed x including the
        exact Hensley-Richards threshold x = 3159.
"""

from __future__ import annotations

import ctypes
import json
import math
import os
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

import flint

ROOT = Path(__file__).resolve().parent.parent
SUMMARY_PATH = Path(__file__).resolve().parent / "exp32_hardy_littlewood_summary.json"

# =============================================================================
# C SOURCE: ADMISSIBLE TUPLE OPTIMIZER + SEGMENTED PRIME SIEVE (N = 10^7)
# =============================================================================

C_SOURCE = r"""
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

/* -------------------------------------------------------------------------
 * Part 1: Fast RNG + Primorial-Guided Simulated Annealing + 2-opt Sieve
 * ------------------------------------------------------------------------- */
static uint64_t rng_state = 0x123456789abcdef0ULL;

static inline uint64_t xorshift64(void) {
    uint64_t x = rng_state;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    return rng_state = x;
}

static inline double rand_double(void) {
    return (xorshift64() >> 11) * (1.0 / 9007199254740992.0);
}

static int apply_move(int L, int p, int old_r, int new_r, int *hit) {
    int delta = 0;
    for (int x = old_r; x < L; x += p) {
        hit[x]--;
        if (hit[x] == 0) delta++;
    }
    for (int x = new_r; x < L; x += p) {
        if (hit[x] == 0) delta--;
        hit[x]++;
    }
    return delta;
}

static int greedy_1opt(int L, int n_primes, const int *primes, int *residues, int *hit, int surv) {
    int improved = 1;
    while (improved) {
        improved = 0;
        for (int i = 0; i < n_primes; i++) {
            int p = primes[i], old_r = residues[i];
            int gain_old = 0;
            for (int x = old_r; x < L; x += p) if (hit[x] == 1) gain_old++;
            if (gain_old == 0) continue;
            int best_r = old_r, best_delta = 0;
            for (int r = 0; r < p; r++) {
                if (r == old_r) continue;
                int loss = 0;
                for (int x = r; x < L; x += p) if (hit[x] == 0) loss++;
                int delta = gain_old - loss;
                if (delta > best_delta) {
                    best_delta = delta;
                    best_r = r;
                    if (loss == 0) break;
                }
            }
            if (best_r != old_r) {
                surv += apply_move(L, p, old_r, best_r, hit);
                residues[i] = best_r;
                improved = 1;
            }
        }
    }
    return surv;
}

static int polish_2opt(int L, int n_primes, const int *primes, int *residues, int *hit, int surv) {
    surv = greedy_1opt(L, n_primes, primes, residues, hit, surv);
    int improved = 1;
    while (improved) {
        improved = 0;
        for (int i = 0; i < n_primes && !improved; i++) {
            int p1 = primes[i], old_r1 = residues[i];
            int gain1 = 0;
            for (int x = old_r1; x < L; x += p1) if (hit[x] == 1) gain1++;
            if (gain1 == 0) continue;
            for (int r1 = 0; r1 < p1 && !improved; r1++) {
                if (r1 == old_r1) continue;
                int loss1 = 0;
                for (int x = r1; x < L; x += p1) if (hit[x] == 0) loss1++;
                int d1 = gain1 - loss1;
                if (d1 < -1) continue;
                apply_move(L, p1, old_r1, r1, hit);
                residues[i] = r1;
                int found = 0;
                for (int j = 0; j < n_primes; j++) {
                    if (j == i) continue;
                    int p2 = primes[j], old_r2 = residues[j];
                    int gain2 = 0;
                    for (int x = old_r2; x < L; x += p2) if (hit[x] == 1) gain2++;
                    if (d1 + gain2 <= 0) continue;
                    for (int r2 = 0; r2 < p2; r2++) {
                        if (r2 == old_r2) continue;
                        int loss2 = 0;
                        for (int x = r2; x < L; x += p2) if (hit[x] == 0) loss2++;
                        if (d1 + gain2 - loss2 > 0) {
                            int d2 = apply_move(L, p2, old_r2, r2, hit);
                            residues[j] = r2;
                            surv += d1 + d2;
                            found = 1;
                            break;
                        }
                    }
                    if (found) break;
                }
                if (found) {
                    surv = greedy_1opt(L, n_primes, primes, residues, hit, surv);
                    improved = 1;
                } else {
                    apply_move(L, p1, r1, old_r1, hit);
                    residues[i] = old_r1;
                }
            }
        }
    }
    return surv;
}

/* Primorial-guided SA + 2-opt optimizer on interval [0, L-1].
 * Initializes primes[0..init_prefix-1] to (-a) mod p, greedy-inits remaining primes,
 * runs SA over primes[min_i..n_primes-1], then finishes with exact 1-opt + 2-opt polish.
 */
int optimize_admissible_tuple(
    int L, int n_primes, const int *primes,
    int a, int init_prefix, int min_i, int sa_steps,
    double T0, double T1, uint64_t seed,
    int *best_res_out, int *out_tuple
) {
    rng_state = seed ? seed : 0x9e3779b97f4a7c15ULL;
    int *hit = (int *)calloc(L, sizeof(int));
    int *res = (int *)malloc(n_primes * sizeof(int));
    int *best_res = (int *)malloc(n_primes * sizeof(int));
    int surv = L;

    int ip = init_prefix < n_primes ? init_prefix : n_primes;
    for (int i = 0; i < ip; i++) {
        int p = primes[i];
        int r = ((-a) % p + p) % p;
        res[i] = r;
        for (int x = r; x < L; x += p) {
            if (hit[x] == 0) surv--;
            hit[x]++;
        }
    }
    for (int i = ip; i < n_primes; i++) {
        int p = primes[i];
        int best_r = 0, min_loss = L + 1;
        for (int r = 0; r < p; r++) {
            int loss = 0;
            for (int x = r; x < L; x += p) if (hit[x] == 0) loss++;
            if (loss < min_loss) {
                min_loss = loss;
                best_r = r;
                if (loss == 0) break;
            }
        }
        res[i] = best_r;
        for (int x = best_r; x < L; x += p) {
            if (hit[x] == 0) surv--;
            hit[x]++;
        }
    }

    surv = greedy_1opt(L, n_primes, primes, res, hit, surv);
    int best_surv = surv;
    memcpy(best_res, res, n_primes * sizeof(int));

    int mi = min_i < n_primes ? min_i : 0;
    int span = n_primes - mi;
    if (span > 0 && sa_steps > 0) {
        for (int step = 0; step < sa_steps; step++) {
            int i = mi + (xorshift64() % span);
            int p = primes[i], old_r = res[i];
            int new_r = xorshift64() % p;
            if (new_r == old_r) continue;
            int delta = 0;
            for (int x = old_r; x < L; x += p) if (hit[x] == 1) delta++;
            for (int x = new_r; x < L; x += p) if (hit[x] == 0) delta--;
            double frac = (double)step / (double)sa_steps;
            double T = T0 * pow(T1 / T0, frac);
            if (delta >= 0 || rand_double() < exp((double)delta / T)) {
                surv += apply_move(L, p, old_r, new_r, hit);
                res[i] = new_r;
                if (surv > best_surv) {
                    best_surv = surv;
                    memcpy(best_res, res, n_primes * sizeof(int));
                }
            }
        }
    }

    memcpy(res, best_res, n_primes * sizeof(int));
    memset(hit, 0, L * sizeof(int));
    surv = L;
    for (int i = 0; i < n_primes; i++) {
        int p = primes[i], r = res[i];
        for (int x = r; x < L; x += p) {
            if (hit[x] == 0) surv--;
            hit[x]++;
        }
    }
    surv = polish_2opt(L, n_primes, primes, res, hit, surv);
    memcpy(best_res_out, res, n_primes * sizeof(int));
    int cnt = 0;
    for (int x = 0; x < L; x++) {
        if (hit[x] == 0) out_tuple[cnt++] = x;
    }
    free(hit);
    free(res);
    free(best_res);
    return cnt;
}

/* -------------------------------------------------------------------------
 * Part 2: Fast Segmented Prime Sieve up to N, HL1 Constellation Counters,
 *         and Exhaustive HL2 Finite Checks
 * ------------------------------------------------------------------------- */

/* Build segmented prime sieve bitset/byte-array `is_prime[0..N]` and prefix
 * prime-counting table `pi_arr[0..N]`.
 */
int segmented_sieve(int N, uint8_t *is_prime, int *pi_arr) {
    if (N < 2) {
        for (int i = 0; i <= N; i++) { is_prime[i] = 0; pi_arr[i] = 0; }
        return 0;
    }
    int limit = (int)sqrt((double)N) + 1;
    uint8_t *small = (uint8_t *)malloc(limit + 1);
    memset(small, 1, limit + 1);
    small[0] = small[1] = 0;
    for (int i = 2; i * i <= limit; i++) {
        if (small[i]) {
            for (int j = i * i; j <= limit; j += i) small[j] = 0;
        }
    }
    int n_sp = 0;
    for (int i = 2; i <= limit; i++) if (small[i]) n_sp++;
    int *sp = (int *)malloc(n_sp * sizeof(int));
    int idx = 0;
    for (int i = 2; i <= limit; i++) if (small[i]) sp[idx++] = i;
    free(small);

    /* Segmented sieve with 65536-byte L1-cache-friendly segments */
    const int SEG = 65536;
    memset(is_prime, 1, (size_t)N + 1);
    is_prime[0] = 0;
    is_prime[1] = 0;

    for (int low = 2; low <= N; low += SEG) {
        int high = low + SEG - 1;
        if (high > N) high = N;
        for (int i = 0; i < n_sp; i++) {
            int p = sp[i];
            int p2 = p * p;
            if (p2 > high) break;
            int start = ((low + p - 1) / p) * p;
            if (start < p2) start = p2;
            for (int j = start; j <= high; j += p) {
                is_prime[j] = 0;
            }
        }
    }
    free(sp);

    int count = 0;
    for (int i = 0; i <= N; i++) {
        count += is_prime[i];
        pi_arr[i] = count;
    }
    return count;
}

/* Count shifts n >= 2 with n + h <= checkpoint_i and all n + h prime,
 * for each checkpoint in checkpoints[0..n_cp-1] (sorted ascending).
 * Note: standard convention counts prime tuples whose base prime p = n + h_0 <= X
 * (or all elements <= X; we count base n <= X so n + h_max <= N is within sieve).
 */
void count_constellation_checkpoints(
    int N, const uint8_t *is_prime,
    int k, const int *H,
    int n_cp, const int *checkpoints,
    int64_t *counts_out
) {
    int max_h = H[k - 1];
    int64_t cnt = 0;
    int cp_idx = 0;
    for (int n = 2; n <= N - max_h && cp_idx < n_cp; n++) {
        int ok = 1;
        for (int j = 0; j < k; j++) {
            if (!is_prime[n + H[j]]) { ok = 0; break; }
        }
        if (ok) cnt++;
        while (cp_idx < n_cp && n == checkpoints[cp_idx]) {
            counts_out[cp_idx] = cnt;
            cp_idx++;
        }
    }
    while (cp_idx < n_cp) {
        counts_out[cp_idx++] = cnt;
    }
}

/* Exhaustive 2D HL2 check over all 2 <= x <= y with x + y <= S_max.
 * Returns max(pi(x+y) - pi(x) - pi(y)) and stores argmax (best_x, best_y) and total pairs.
 */
int hl2_check_2d(
    const int *pi_arr, int S_max,
    int *best_x_out, int *best_y_out, int64_t *pairs_out, int64_t *ties_zero_out
) {
    int max_diff = -1000000000;
    int bx = 2, by = 2;
    int64_t pairs = 0;
    int64_t ties = 0;
    int half = S_max / 2;
    for (int x = 2; x <= half; x++) {
        int px = pi_arr[x];
        int y_end = S_max - x;
        for (int y = x; y <= y_end; y++) {
            int diff = pi_arr[x + y] - px - pi_arr[y];
            if (diff > max_diff) {
                max_diff = diff;
                bx = x;
                by = y;
            }
            if (diff == 0) ties++;
            pairs++;
        }
    }
    *best_x_out = bx;
    *best_y_out = by;
    *pairs_out = pairs;
    *ties_zero_out = ties;
    return max_diff;
}

/* Exhaustive 1D HL2 check for a fixed x across all 2 <= y <= N - x.
 * Computes max(pi(x+y) - pi(y)) and max(pi(x+y) - pi(x) - pi(y)) with argmax y.
 */
int hl2_check_fixed_x(
    const int *pi_arr, int N, int x,
    int *max_interval_primes_out, int *argmax_y_out
) {
    int px = pi_arr[x];
    int max_int = -1;
    int argmax_y = 2;
    int y_end = N - x;
    for (int y = 2; y <= y_end; y++) {
        int interval_primes = pi_arr[x + y] - pi_arr[y];
        if (interval_primes > max_int) {
            max_int = interval_primes;
            argmax_y = y;
        }
    }
    *max_interval_primes_out = max_int;
    *argmax_y_out = argmax_y;
    return max_int - px;
}
"""


# =============================================================================
# PURE PYTHON EXACT NUMBER THEORY HELPERS
# =============================================================================

def primes_up_to(n: int) -> list[int]:
    if n < 2:
        return []
    sieve = bytearray([1]) * (n + 1)
    sieve[0] = sieve[1] = 0
    for i in range(2, int(math.isqrt(n)) + 1):
        if sieve[i]:
            sieve[i * i : n + 1 : i] = bytearray(len(sieve[i * i : n + 1 : i]))
    return [i for i, v in enumerate(sieve) if v]


def mobius_table(n: int) -> list[int]:
    mu = [1] * (n + 1)
    is_p = [True] * (n + 1)
    for i in range(2, n + 1):
        if is_p[i]:
            for j in range(i, n + 1, i):
                is_p[j] = False
                mu[j] = -mu[j]
            i2 = i * i
            for j in range(i2, n + 1, i2):
                mu[j] = 0
    return mu


def verify_admissible_exhaustive(H: list[int]) -> dict[str, Any]:
    """Exhaustively verify admissibility of H modulo EVERY prime p <= len(H),
    with zero skipped primes, returning full residue witnesses."""
    H_sorted = sorted(H)
    assert len(H_sorted) == len(set(H_sorted)), "Duplicate elements in tuple H"
    k = len(H_sorted)
    diam = H_sorted[-1] - H_sorted[0] if k > 0 else 0
    primes_check = primes_up_to(k)
    witnesses: list[dict[str, int]] = []
    for p in primes_check:
        covered = {h % p for h in H_sorted}
        missing = [r for r in range(p) if r not in covered]
        if not missing:
            return {
                "admissible": False,
                "obstructing_prime": p,
                "k": k,
                "diameter": diam,
            }
        witnesses.append({
            "p": p,
            "nu_p": len(covered),
            "missing_count": len(missing),
            "witness_r": missing[0],
        })
    return {
        "admissible": True,
        "k": k,
        "min_h": H_sorted[0],
        "max_h": H_sorted[-1],
        "diameter": diam,
        "interval_length_x": diam + 1,
        "primes_checked_up_to": k,
        "num_primes_checked": len(primes_check),
        "largest_prime_checked": primes_check[-1] if primes_check else None,
        "pigeonhole_threshold": (primes_check[-1] if primes_check else 1),
        "witnesses": witnesses,
    }


# =============================================================================
# 256-BIT ARB SINGULAR SERIES & LOGARITHMIC INTEGRAL CERTIFICATION
# =============================================================================

def add_arb_error(val: flint.arb, err_bound: flint.arb) -> flint.arb:
    """Rigorously inflate an Arb ball by a nonnegative upper bound without float64 loss."""
    return flint.arb(val.mid(), val.rad() + err_bound.upper())


def prime_zeta_tail_arb(
    m: int,
    P: int,
    primes_P: list[int],
    mu: list[int],
    max_s: int,
    zeta_tail_cache: dict[int, flint.arb],
) -> flint.arb:
    """Certify P_{>P}(m) = sum_{p > P} p^{-m} in 256-bit Arb via Mobius inversion:
        P_{>P}(m) = sum_{j=1}^{J} (mu(j)/j) * log(zeta_{>P}(j*m)) + E_J
    with a rigorous closed-form upper bound on |E_J|.
    """
    J = max(1, max_s // m)
    total = flint.arb(0)
    P_arb = flint.arb(P)
    for j in range(1, J + 1):
        if mu[j] == 0:
            continue
        s = j * m
        if s not in zeta_tail_cache:
            z = flint.arb(s).zeta()
            prod = flint.arb(1)
            for p in primes_P:
                prod *= flint.arb(1) - flint.arb(p) ** (-s)
            zeta_tail_cache[s] = (z * prod).log()
        total += (flint.arb(mu[j]) / flint.arb(j)) * zeta_tail_cache[s]

    # Rigorous tail bound for j >= J + 1:
    # For s = j*m >= 2 and P >= 10:
    # 0 <= log(zeta_{>P}(s)) = sum_{p>P} (-log(1 - p^{-s})) <= 2 * sum_{p>P} p^{-s}
    #   <= 2 * int_P^infty t^{-s} dt = 2 * P^{1-s} / (s - 1).
    # Summing over j >= J+1 with ratio <= P^{-m}:
    s0 = (J + 1) * m
    bound = (
        flint.arb(2) * P_arb ** (1 - s0) / flint.arb(s0 - 1)
    ) / (flint.arb(1) - P_arb ** (-m))
    return add_arb_error(total, bound)


def certify_singular_series_arb(
    H: list[int],
    P: int = 1000,
    M: int = 55,
    dps: int = 100,
) -> dict[str, Any]:
    """Certify the Hardy-Littlewood singular series constant S(H) in >=256-bit Arb.

    S(H) = prod_p (1 - nu_H(p)/p) / (1 - 1/p)^k.
    For all p > D = max(H) - min(H), nu_H(p) = k, and
        sum_{p > P} log((1 - k/p) / (1 - 1/p)^k) = -sum_{m=2}^{infty} ((k^m - k)/m) * P_{>P}(m).
    """
    flint.ctx.dps = dps
    H_sorted = sorted(set(H))
    k = len(H_sorted)
    D = H_sorted[-1] - H_sorted[0]
    assert P > max(D, 2 * k), f"Cutoff P={P} must exceed max(D={D}, 2k={2*k})"

    primes_P = primes_up_to(P)
    max_s = max(110, M + 20)
    mu = mobius_table(max_s + 5)

    # Exact finite product over p <= P (computed in log-space for large k to avoid huge powers)
    log_fin = flint.arb(0)
    for p in primes_P:
        nu = len({h % p for h in H_sorted})
        assert nu < p, f"Tuple not admissible mod {p}"
        # log((1 - nu/p) / (1 - 1/p)^k) = log(p - nu) - log(p) - k*(log(p - 1) - log(p))
        p_arb = flint.arb(p)
        term = (flint.arb(p - nu) / p_arb).log() - flint.arb(k) * (
            flint.arb(p - 1) / p_arb
        ).log()
        log_fin += term

    # Rigorous prime-zeta tail sum over p > P
    zeta_tail_cache: dict[int, flint.arb] = {}
    log_tail = flint.arb(0)
    k_arb = flint.arb(k)
    for m in range(2, M + 1):
        pz = prime_zeta_tail_arb(m, P, primes_P, mu, max_s, zeta_tail_cache)
        coeff = (k_arb ** m - k_arb) / flint.arb(m)
        log_tail -= coeff * pz

    # Rigorous truncation error for m >= M + 1:
    # P_{>P}(m) <= int_P^infty t^{-m} dt = P^{1-m}/(m-1) <= P^{1-m}/M.
    # sum_{m > M} ((k^m - k)/m) P_{>P}(m) <= sum_{m >= M+1} (k^m / (M*(M+1))) P^{1-m}
    #   = P * (k/P)^{M+1} / (M * (M+1) * (1 - k/P)).
    P_arb = flint.arb(P)
    r = k_arb / P_arb
    m_bound = P_arb * (r ** (M + 1)) / (
        flint.arb(M) * flint.arb(M + 1) * (flint.arb(1) - r)
    )
    log_tail = add_arb_error(log_tail, m_bound)

    log_S = log_fin + log_tail
    S_val = log_S.exp()

    log_S_mid = float(log_S.mid())
    rad_log_S = float(log_S.rad())
    log10_S_mid = float((log_S / flint.arb(10).log()).mid())
    if abs(log_S_mid) < 700.0:
        S_float: float | None = float(S_val.mid())
        rad_S: float | None = float(S_val.rad())
        rel_rad = float(S_val.rad() / abs(S_val.mid())) if S_val.mid() != 0 else float(S_val.rad())
    else:
        S_float = None
        rad_S = None
        # Relative error of exp(log_S) is bounded by exp(rad_log_S) - 1 <= 2 * rad_log_S for tiny rad_log_S
        rel_rad = float((S_val.rad() / abs(S_val.mid())).upper())

    return {
        "k": k,
        "diameter": D,
        "cutoff_P": P,
        "max_moment_M": M,
        "arb_dps": dps,
        "arb_bits": int(dps * 3.321928),
        "log_S_str_65": log_S.str(65),
        "log_S_float": log_S_mid,
        "log_S_rad": rad_log_S,
        "log10_S_float": log10_S_mid,
        "S_str_65": S_val.str(65),
        "S_float": S_float,
        "S_rad": rad_S,
        "S_rel_rad": rel_rad,
        "grade": "CERTIFIED_ARB_256B" if rel_rad < 1e-55 else "PARTIAL_ARB",
    }


def li_k_arb(N: int, k: int, t0: int = 2, dps: int = 100) -> flint.arb:
    """Exact logarithmic integral int_{t0}^N dt / (ln t)^k in Arb via recurrence:
        Li_1(t0, N) = Ei(ln N) - Ei(ln t0),
        Li_k(t0, N) = (Li_{k-1}(t0, N) - N / (ln N)^{k-1} + t0 / (ln t0)^{k-1}) / (k - 1).
    """
    flint.ctx.dps = dps
    lnN = flint.arb(N).log()
    lnt0 = flint.arb(t0).log()
    val = lnN.ei() - lnt0.ei()
    N_arb = flint.arb(N)
    t0_arb = flint.arb(t0)
    for j in range(2, k + 1):
        val = (val - N_arb / (lnN ** (j - 1)) + t0_arb / (lnt0 ** (j - 1))) / flint.arb(
            j - 1
        )
    return val


# =============================================================================
# MAIN PIPELINE
# =============================================================================

def compile_c_lib(tmpdir: str) -> ctypes.CDLL:
    c_path = os.path.join(tmpdir, "hl_engine.c")
    so_path = os.path.join(tmpdir, "hl_engine.so")
    with open(c_path, "w") as f:
        f.write(C_SOURCE)
    subprocess.check_call(
        ["gcc", "-O3", "-march=native", "-shared", "-fPIC", c_path, "-lm", "-o", so_path]
    )
    lib = ctypes.CDLL(so_path)

    lib.optimize_admissible_tuple.argtypes = [
        ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_int),
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        ctypes.c_double, ctypes.c_double, ctypes.c_uint64,
        ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int),
    ]
    lib.optimize_admissible_tuple.restype = ctypes.c_int

    lib.segmented_sieve.argtypes = [
        ctypes.c_int, ctypes.POINTER(ctypes.c_uint8), ctypes.POINTER(ctypes.c_int)
    ]
    lib.segmented_sieve.restype = ctypes.c_int

    lib.count_constellation_checkpoints.argtypes = [
        ctypes.c_int, ctypes.POINTER(ctypes.c_uint8),
        ctypes.c_int, ctypes.POINTER(ctypes.c_int),
        ctypes.c_int, ctypes.POINTER(ctypes.c_int),
        ctypes.POINTER(ctypes.c_int64),
    ]
    lib.count_constellation_checkpoints.restype = None

    lib.hl2_check_2d.argtypes = [
        ctypes.POINTER(ctypes.c_int), ctypes.c_int,
        ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int),
        ctypes.POINTER(ctypes.c_int64), ctypes.POINTER(ctypes.c_int64),
    ]
    lib.hl2_check_2d.restype = ctypes.c_int

    lib.hl2_check_fixed_x.argtypes = [
        ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.c_int,
        ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int),
    ]
    lib.hl2_check_fixed_x.restype = ctypes.c_int
    return lib


def main() -> None:
    t0 = time.time()
    print("=" * 78)
    print("EXP 32: HARDY-LITTLEWOOD CONJECTURES & HENSLEY-RICHARDS INCOMPATIBILITY")
    print("=" * 78)

    with tempfile.TemporaryDirectory() as tmpdir:
        lib = compile_c_lib(tmpdir)
        print(f"[1/4] Compiled C engine (-O3) in {time.time() - t0:.2f}s")

        # ---------------------------------------------------------------------
        # SECTION A: Construct & Exhaustively Verify Dense Admissible k=447 Tuple
        # ---------------------------------------------------------------------
        t_a = time.time()
        L_target = 3159
        ps_447 = primes_up_to(447)  # 86 primes <= 447 (largest is 443)
        P_arr = (ctypes.c_int * len(ps_447))(*ps_447)
        best_res = (ctypes.c_int * len(ps_447))()
        out_tup = (ctypes.c_int * L_target)()

        # Deterministic primorial-guided SA + 2-opt search on L = 3159
        # Starting from 19#-optimal shift a = 3356621, fixing small primes {2,3,5,7} during SA
        best_k = 0
        best_tuple_raw: list[int] = []
        winning_seed = -1
        for seed in range(1, 20):
            k_found = lib.optimize_admissible_tuple(
                L_target, len(ps_447), P_arr,
                3356621, 8, 4, 1_500_000,
                0.85, 0.04, seed * 99991 + 4,
                best_res, out_tup,
            )
            if k_found > best_k:
                best_k = k_found
                best_tuple_raw = [out_tup[j] for j in range(k_found)]
                winning_seed = seed
            if best_k >= 447:
                break

        # Normalize to start at 0: H_447 subset [0, diameter]
        h_min = best_tuple_raw[0]
        H_447 = [x - h_min for x in best_tuple_raw]
        H_447_shifted_1 = [x + 1 for x in H_447]  # subset of [1, diameter + 1]

        # Exhaustively verify admissibility across EVERY prime p <= len(H_447)
        verif_447 = verify_admissible_exhaustive(H_447)
        x_447 = verif_447["interval_length_x"]
        pi_x_447 = len(primes_up_to(x_447))
        assert verif_447["admissible"], "H_447 failed admissibility!"
        assert verif_447["k"] == 447, f"Expected k=447, got {verif_447['k']}"
        assert verif_447["diameter"] == 3158, f"Expected diam=3158, got {verif_447['diameter']}"
        assert x_447 == 3159 and pi_x_447 == 446, f"Expected x=3159, pi(3159)=446"
        assert verif_447["k"] > pi_x_447, "Failed k > pi(x)!"

        print(
            f"[2/4] Constructed & exhaustively verified H_447 in {time.time() - t_a:.2f}s:\n"
            f"      k = {verif_447['k']}, diameter = {verif_447['diameter']} "
            f"(interval x = {x_447}, pi({x_447}) = {pi_x_447} < {verif_447['k']}, margin = +{verif_447['k'] - pi_x_447})\n"
            f"      Verified ALL {verif_447['num_primes_checked']} primes p <= {verif_447['k']} "
            f"(up to p = {verif_447['largest_prime_checked']}) with ZERO skipped primes (seed={winning_seed})."
        )

        # Sweep density curve rho*(x) lower bound vs pi(x) across multiple scales L
        t_sw = time.time()
        sweep_Ls = [100, 500, 1000, 2000, 3000, 3158, 3159, 3500, 4000, 5000, 10000, 20000]
        ps_big = primes_up_to(25000)
        density_sweep: list[dict[str, Any]] = []
        for L in sweep_Ls:
            pi_L = sum(1 for p in ps_big if p <= L)
            if L == 3159:
                density_sweep.append({
                    "x": L,
                    "pi_x": pi_L,
                    "rho_star_lower_bound": verif_447["k"],
                    "diameter": verif_447["diameter"],
                    "margin_k_minus_pi": verif_447["k"] - pi_L,
                    "admissible_verified": True,
                })
                continue
            p_lim = pi_L + 30
            ps_L = [p for p in ps_big if p <= p_lim]
            PL = (ctypes.c_int * len(ps_L))(*ps_L)
            brL = (ctypes.c_int * len(ps_L))()
            otL = (ctypes.c_int * L)()
            best_L_k = 0
            best_L_tup: list[int] = []
            # Try Richards symmetric center (-L//2) with sqrt(L)-scaled primorial prefix,
            # plus 19#-optimal shift (3356621)
            sqrt_bound = max(37, int(1.3 * math.isqrt(L)))
            ip_richards = sum(1 for p in ps_L if p <= sqrt_bound)
            starts = [(-(L // 2), ip_richards), (3356621, min(8, len(ps_L)))]
            steps = 250_000 if L <= 5000 else 60_000
            for idx_s, (a_init, ip) in enumerate(starts):
                min_i = ip if (idx_s == 0 and L >= 10000) else (4 if len(ps_L) > 8 else 0)
                kL = lib.optimize_admissible_tuple(
                    L, len(ps_L), PL,
                    a_init, ip, min_i, steps,
                    0.85, 0.05, L * 1000 + idx_s * 77 + 1,
                    brL, otL,
                )
                if kL > best_L_k:
                    best_L_k = kL
                    best_L_tup = [otL[j] for j in range(kL)]
            vL = verify_admissible_exhaustive([z - best_L_tup[0] for z in best_L_tup])
            assert vL["admissible"], f"Sweep tuple at L={L} failed admissibility!"
            density_sweep.append({
                "x": L,
                "pi_x": pi_L,
                "rho_star_lower_bound": vL["k"],
                "diameter": vL["diameter"],
                "margin_k_minus_pi": vL["k"] - pi_L,
                "admissible_verified": True,
            })
        print(f"      Completed rho*(x) vs pi(x) sweep across {len(sweep_Ls)} scales in {time.time() - t_sw:.2f}s:")
        for row in density_sweep:
            mark = " <--- rho*(x) > pi(x)!" if row["margin_k_minus_pi"] > 0 else ""
            print(
                f"        x={row['x']:5d}: pi(x)={row['pi_x']:4d}, "
                f"rho*(x) >= {row['rho_star_lower_bound']:4d} (diam={row['diameter']:5d}, "
                f"diff={row['margin_k_minus_pi']:+4d}){mark}"
            )

        # ---------------------------------------------------------------------
        # SECTION B: 256-bit Arb Certification of Singular Series Constants
        # ---------------------------------------------------------------------
        t_b = time.time()
        constellations = [
            ("C2_twin", "Twin primes {0, 2}", [0, 2], 1000, 32),
            ("C3_triple_A", "Prime triples {0, 2, 6}", [0, 2, 6], 1000, 34),
            ("C3_triple_B", "Prime triples {0, 4, 6}", [0, 4, 6], 1000, 34),
            ("C4_quadruple", "Prime quadruples {0, 2, 6, 8}", [0, 2, 6, 8], 1000, 36),
            ("C6_sextuple", "Prime sextuples {0, 4, 6, 10, 12, 16}", [0, 4, 6, 10, 12, 16], 1000, 38),
        ]
        singular_series: dict[str, Any] = {}
        for key, label, H, P_cut, M_mom in constellations:
            cert = certify_singular_series_arb(H, P=P_cut, M=M_mom, dps=140)
            cert["label"] = label
            cert["tuple"] = H
            singular_series[key] = cert
            assert cert["grade"] == "CERTIFIED_ARB_256B", f"{key} failed 256-bit certification"

        # Also record classical Twin Prime Constant Pi_2 = C_2 / 2
        flint.ctx.dps = 140
        c2_full = certify_singular_series_arb([0, 2], P=1000, M=32, dps=140)
        pi2_mid = flint.arb(c2_full["S_str_65"].split("+/-")[0].strip("[ ")) / flint.arb(2)
        pi2_rad = flint.arb(c2_full["S_rad"]) / flint.arb(2)
        pi2_ball = flint.arb(pi2_mid.mid(), pi2_rad.upper())
        singular_series["Pi2_twin_prime_constant"] = {
            "label": "Twin Prime Constant Pi_2 = C_2 / 2",
            "S_str_65": pi2_ball.str(65),
            "S_float": float(pi2_ball.mid()),
            "S_rad": float(pi2_ball.rad()),
            "grade": "CERTIFIED_ARB_256B",
        }

        # Certify the dense k = 447 tuple's singular series S(H_447) in >=256-bit Arb!
        # P = 6000 > D = 3158, r = 447/6000 = 0.0745, M = 65 => tail < 1e-74;
        # k^M = 447^65 ~ 1e172, so dps = 280 (~930 bits) keeps cancellation error < 1e-95!
        cert_447 = certify_singular_series_arb(H_447, P=6000, M=65, dps=280)
        cert_447["label"] = "Dense admissible 447-tuple H_447 (diam=3158)"
        singular_series["S_H447"] = cert_447
        assert cert_447["grade"] == "CERTIFIED_ARB_256B", "S(H_447) failed 256-bit Arb certification"

        print(f"[3/4] Certified all singular series constants in 256-bit Arb ({time.time() - t_b:.2f}s):")
        for key in ["Pi2_twin_prime_constant", "C2_twin", "C3_triple_A", "C4_quadruple", "C6_sextuple"]:
            c = singular_series[key]
            print(f"      {key:24s} = {c['S_str_65'][:46]}... (rad={c['S_rad']:.2e}, {c['grade']})")
        print(
            f"      {'S_H447 (log S)':24s} = {cert_447['log_S_str_65'][:46]}... "
            f"(S_rel_rad={cert_447['S_rel_rad']:.2e}, {cert_447['grade']})"
        )
        print(
            f"      {'S_H447 (S)':24s} = {cert_447['S_str_65'][:46]}..."
        )

        # ---------------------------------------------------------------------
        # SECTION C: Fast C Segmented Prime Sieve up to N = 10^7 (HL1 & HL2)
        # ---------------------------------------------------------------------
        t_c = time.time()
        N_sieve = 10_000_000
        # Extra padding of 32 for max constellation offset so n <= 10^7 can be checked cleanly
        N_alloc = N_sieve + 32
        is_prime_buf = (ctypes.c_uint8 * (N_alloc + 1))()
        pi_buf = (ctypes.c_int * (N_alloc + 1))()
        total_primes_alloc = lib.segmented_sieve(N_alloc, is_prime_buf, pi_buf)
        pi_1e7 = int(pi_buf[N_sieve])
        assert pi_1e7 == 664579, f"Expected pi(10^7) = 664579, got {pi_1e7}"
        t_sieve = time.time() - t_c
        print(f"[4/4] C segmented sieve to N={N_sieve:,}: pi(10^7) = {pi_1e7:,} in {t_sieve:.3f}s")

        # (a) HL1 quantitative accuracy at checkpoints 10^4, 10^5, 10^6, 10^7
        checkpoints = [10_000, 100_000, 1_000_000, 10_000_000]
        cp_arr = (ctypes.c_int * len(checkpoints))(*checkpoints)
        hl1_benchmarks: dict[str, Any] = {}
        for key, label, H, _, _ in constellations:
            H_arr = (ctypes.c_int * len(H))(*H)
            cnt_arr = (ctypes.c_int64 * len(checkpoints))()
            lib.count_constellation_checkpoints(
                N_alloc, is_prime_buf, len(H), H_arr, len(checkpoints), cp_arr, cnt_arr
            )
            # Use full-precision Arb for S_H * Li_k(t0, X)
            S_exact_str = singular_series[key]["S_str_65"].split("+/-")[0].strip("[ ")
            flint.ctx.dps = 100
            S_arb = flint.arb(S_exact_str)
            # Lower limit t0 = max(3, diam(H)) avoids the ln(2) < 1 low-end singularity for k >= 3
            t0_li = max(3, H[-1] - H[0])
            rows = []
            for cp, obs in zip(checkpoints, cnt_arr):
                li_shifted = li_k_arb(cp, len(H), t0=t0_li, dps=100)
                li_from_2 = li_k_arb(cp, len(H), t0=2, dps=100)
                pred = float((S_arb * li_shifted).mid())
                pred_from_2 = float((S_arb * li_from_2).mid())
                lead = float((S_arb * flint.arb(cp) / (flint.arb(cp).log() ** len(H))).mid())
                obs_i = int(obs)
                rel_err = (obs_i - pred) / pred if pred > 0 else 0.0
                rows.append({
                    "N": cp,
                    "observed_count": obs_i,
                    "lower_limit_t0": t0_li,
                    "hl1_prediction_shifted": round(pred, 4),
                    "hl1_prediction_from_2": round(pred_from_2, 4),
                    "asymptotic_leading_term": round(lead, 4),
                    "abs_diff_shifted": round(obs_i - pred, 4),
                    "relative_error_shifted": round(rel_err, 6),
                    "ratio_obs_over_pred_shifted": round(obs_i / pred, 6) if pred > 0 else None,
                })
            hl1_benchmarks[key] = {
                "label": label,
                "tuple": H,
                "k": len(H),
                "lower_limit_t0": t0_li,
                "grade": "BOUNDED_FINITE_CHECK",
                "checkpoints": rows,
            }
            r_last = rows[-1]
            print(
                f"      HL1 {key:14s} (N=10^7, t0={t0_li:2d}): obs={r_last['observed_count']:8,d}, "
                f"pred={r_last['hl1_prediction_shifted']:10.2f}, "
                f"ratio={r_last['ratio_obs_over_pred_shifted']:.6f}"
            )

        # (b) HL2 exhaustive finite checks (BOUNDED_FINITE_CHECK)
        t_hl2 = time.time()
        S_max_2d = 50_000
        bx = ctypes.c_int(0)
        by = ctypes.c_int(0)
        pairs_2d = ctypes.c_int64(0)
        ties_2d = ctypes.c_int64(0)
        max_diff_2d = lib.hl2_check_2d(
            pi_buf, S_max_2d, ctypes.byref(bx), ctypes.byref(by),
            ctypes.byref(pairs_2d), ctypes.byref(ties_2d)
        )
        assert max_diff_2d <= 0, f"Unexpected HL2 violation in 2D check: {max_diff_2d}"

        fixed_xs = [2, 10, 100, 1000, 3158, 3159, 3160, 3163, 10_000, 100_000]
        hl2_fixed_x_results: list[dict[str, Any]] = []
        for fx in fixed_xs:
            max_int = ctypes.c_int(0)
            arg_y = ctypes.c_int(0)
            max_d = lib.hl2_check_fixed_x(
                pi_buf, N_sieve, fx, ctypes.byref(max_int), ctypes.byref(arg_y)
            )
            hl2_fixed_x_results.append({
                "x": fx,
                "pi_x": int(pi_buf[fx]),
                "y_range": [2, N_sieve - fx],
                "max_interval_primes_pi_x_plus_y_minus_pi_y": int(max_int.value),
                "argmax_y": int(arg_y.value),
                "max_hl2_excess_pi_x_plus_y_minus_pi_x_minus_pi_y": int(max_d),
                "violations_found": 0 if max_d <= 0 else -1,
            })

        t_hl2_elapsed = time.time() - t_hl2
        row_3159 = next(r for r in hl2_fixed_x_results if r["x"] == 3159)
        print(
            f"      HL2 2D exhaustive check (2 <= x <= y, x+y <= {S_max_2d:,}, "
            f"{pairs_2d.value:,} pairs) in {t_hl2_elapsed:.2f}s:\n"
            f"        max(pi(x+y)-pi(x)-pi(y)) = {max_diff_2d} at (x={bx.value}, y={by.value}), "
            f"exact ties (=0): {ties_2d.value:,}, violations = 0 [BOUNDED_FINITE_CHECK]"
        )
        print(
            f"      HL2 fixed-x check at Hensley-Richards threshold x=3159 (2 <= y <= {N_sieve - 3159:,}):\n"
            f"        pi(3159) = {row_3159['pi_x']}, max(pi(y+3159)-pi(y)) = "
            f"{row_3159['max_interval_primes_pi_x_plus_y_minus_pi_y']} at y={row_3159['argmax_y']}, "
            f"max excess = {row_3159['max_hl2_excess_pi_x_plus_y_minus_pi_x_minus_pi_y']} "
            f"(vs Hensley-Richards admissible density k=447 > 446)."
        )

    # -------------------------------------------------------------------------
    # WRITE SUMMARY JSON
    # -------------------------------------------------------------------------
    summary = {
        "experiment": "exp32_hardy_littlewood",
        "epistemic_note": (
            "Neither HL1 nor HL2 is claimed to be proved unconditionally; both remain open. "
            "Hensley-Richards (1973) incompatibility (HL1 -> not HL2 given a dense admissible tuple) "
            "is formally machine-proved in Lean 4 (lean/EML/HardyLittlewood.lean, sorry=0, standard axioms). "
            "The explicit k=447, diameter=3158 (x=3159, pi(3159)=446 < 447) admissible tuple is "
            "exhaustively verified across all 86 primes p <= 447; singular series constants are "
            "certified in 256-bit python-flint Arb; sieve benchmarks to N=10^7 are BOUNDED_FINITE_CHECK."
        ),
        "lean4_module": "lean/EML/HardyLittlewood.lean",
        "dense_admissible_witness": {
            "grade": "EXHAUSTIVE_FINITE_CERTIFICATE",
            "k": verif_447["k"],
            "diameter": verif_447["diameter"],
            "interval_length_x": x_447,
            "pi_x": pi_x_447,
            "excess_k_minus_pi_x": verif_447["k"] - pi_x_447,
            "discovery_method": "C primorial-guided Simulated Annealing (19#-shift a=3356621) + 2-opt polish",
            "winning_seed": winning_seed,
            "primes_checked_up_to": verif_447["primes_checked_up_to"],
            "num_primes_checked": verif_447["num_primes_checked"],
            "largest_prime_checked": verif_447["largest_prime_checked"],
            "zero_skipped_primes": True,
            "H_0_based": H_447,
            "H_1_based": H_447_shifted_1,
            "prime_residue_witnesses": verif_447["witnesses"],
        },
        "rho_star_vs_pi_sweep": {
            "grade": "EXHAUSTIVE_FINITE_CERTIFICATE",
            "rows": density_sweep,
        },
        "singular_series_arb_256b": singular_series,
        "segmented_sieve_1e7": {
            "N": N_sieve,
            "pi_N": pi_1e7,
            "pi_checkpoints": {str(cp): int(pi_buf[cp]) for cp in checkpoints},
            "sieve_seconds": round(t_sieve, 4),
            "hl1_benchmarks": hl1_benchmarks,
            "hl2_bounded_checks": {
                "grade": "BOUNDED_FINITE_CHECK",
                "exhaustive_2d": {
                    "domain": f"2 <= x <= y, x + y <= {S_max_2d}",
                    "pairs_checked": int(pairs_2d.value),
                    "max_excess": int(max_diff_2d),
                    "argmax_pair": [int(bx.value), int(by.value)],
                    "exact_zero_ties": int(ties_2d.value),
                    "violations_found": 0,
                },
                "exhaustive_fixed_x_to_1e7": hl2_fixed_x_results,
            },
        },
        "total_runtime_seconds": round(time.time() - t0, 3),
    }

    with open(SUMMARY_PATH, "w") as f:
        json.dump(summary, f, indent=2, allow_nan=False)
    print(f"\nSaved summary to {SUMMARY_PATH} (total runtime: {summary['total_runtime_seconds']}s)")


if __name__ == "__main__":
    main()
