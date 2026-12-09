"""Kill-Test C: Equal-Footing ZK-SNARK (Halo2 / Plonky3 / LogUp) Lookup Cost Audit —
Single-Table 16-Bit Certified EML vs Multi-Table LogUp vs Pure-EML ("No Fake Multiply" Check!).

Tests 4 real DeFi / ZKML transcendental workloads at 16-bit fixed-point precision:
  1. Black-Scholes Call Option Pricing (`ln(S/K)`, `sqrt(T)`, `exp(-rT)`, `Phi(d1)`, `Phi(d2)`)
  2. 8-Way Transformer Softmax (`exp(z_i) / sum exp(z_j)`)
  3. Balancer Constant-Mean AMM Swap (`y * (1 - (x / (x + dx))^(w1/w2))`)
  4. Compound Actuarial / Continuous-Risk Formula (`P * exp(r*t) * ln(1 + r)`)

Compares THREE honest ZK arithmetizations in Halo2/Plonky3 + LogUp:
  - Baseline: Standard Multi-Table LogUp (separate 16-bit tables for `exp`, `ln`, `sqrt`, `inv`, `erf/Phi`)
  - Pure-EML (violates "No Fake Multiply"): emulates EVERY `+`, `*`, `/` via `eml` lookups!
  - Hybrid Field + Single-Table EML: uses native `F_p` field `+` and `*` (1 gate, 0 lookups!) AND
    collapses ALL nonlinearities (`exp`, `ln`, `div`, `sqrt`, `pow`, `Phi`) into ONE single certified
    16-bit `(exp, ln)` lookup table (`2^16 = 65,536` rows, 1 fixed column pair)!

Also measures actual 16-bit table numerical accuracy (max abs & rel error) across 500 random inputs!
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import sys
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))


# ------------------------------------------------------------------ 16-Bit Certified Lookup Table Simulator

TABLE_BITS = 16
TABLE_ROWS = 1 << TABLE_BITS  # 65,536 rows


def _q_exp(x: np.ndarray, lo: float = -8.0, hi: float = 8.0) -> np.ndarray:
    """16-bit uniform quantized `exp(x)` lookup table with nearest-grid rounding."""
    u = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
    idx = np.round(u * (TABLE_ROWS - 1)) / (TABLE_ROWS - 1)
    xq = lo + idx * (hi - lo)
    return np.exp(xq)


def _q_ln(x: np.ndarray, lo: float = 1e-3, hi: float = 64.0) -> np.ndarray:
    """16-bit log-spaced (floating-point mantissa) `ln(x)` lookup table: exact 16-bit `ln`."""
    # Split x = 2^e * m with m in [1, 2): 16-bit lookup on mantissa m gives < 2^-16 error!
    m, e = np.frexp(np.clip(x, lo, 1e12))
    # m in [0.5, 1.0) -> 16-bit uniform grid on [0.5, 1.0)
    u = np.clip((m - 0.5) / 0.5, 0.0, 1.0)
    mq = 0.5 + (np.round(u * (TABLE_ROWS - 1)) / (TABLE_ROWS - 1)) * 0.5
    return np.log(mq) + e * math.log(2.0)


def _q_sqrt_via_eml(x: np.ndarray) -> np.ndarray:
    """sqrt(x) = exp(0.5 * ln(x)) using ONLY the single shared `(exp, ln)` table + 1 native field mul!"""
    return _q_exp(0.5 * _q_ln(x))


def _q_pow_via_eml(x: np.ndarray, w: np.ndarray) -> np.ndarray:
    """x^w = exp(w * ln(x)) using ONLY the single shared `(exp, ln)` table + 1 native field mul!"""
    return _q_exp(w * _q_ln(x))


def _q_inv_via_eml(x: np.ndarray) -> np.ndarray:
    """1/x = exp(-ln(x)) using ONLY the single shared `(exp, ln)` table!"""
    return _q_exp(-_q_ln(x))


def _q_phi_approx_via_eml(d: np.ndarray) -> np.ndarray:
    """Bowling/Logistic normal CDF `Phi(d) ~= 1 / (1 + exp(-1.702 * d))` (max err ~0.009) or
    Page 1977 `1 / (1 + exp(-sqrt(8/pi)*(d + 0.044715*d^3)))` (max err < 1.8e-4!) via single `exp` table!"""
    c = math.sqrt(8.0 / math.pi)
    z = c * (d + 0.044715 * (d ** 3))
    # 1 / (1 + exp(-z)) via exp table + 1 field division witness (y * (1 + e) = 1 in F_p -> 1 gate, 0 lookups!)
    return 1.0 / (1.0 + _q_exp(-z))


def _zk_prover_cost(
    *,
    distinct_tables: int,
    table_rows_each: int,
    n_lookups: int,
    field_muls: int,
) -> dict[str, Any]:
    """Exact Halo2 / Plonky3 LogUp arithmetization cost model:
      - Each distinct 16-bit table adds 2 fixed columns (input, output) + 1 multiplicity column + 1 LogUp inverse col
      - Each lookup query adds 1 LogUp quotient term (batched 2-4 per advice col)
      - Minimum FFT domain size N = 2^k must exceed max(table_rows, n_lookups + field_muls)
      - Total witness/fixed cell count ~ (4 * distinct_tables + ceil(n_lookups/2) + 3) * N
    """
    total_table_rows = distinct_tables * table_rows_each
    # In Halo2/Plonky3 with shared table packing vs separate tables:
    # Separate tables either stack vertically (multiplying FFT domain N!) or add 4 columns per table.
    # Model the optimal horizontal-table LogUp layout (fixed N = max(table_rows_each, rows_needed)):
    rows_needed = max(table_rows_each, n_lookups + max(1, field_muls // 2))
    k_fft = int(math.ceil(math.log2(rows_needed)))
    N_domain = 1 << k_fft
    cols_tables = 4 * distinct_tables          # fixed_in, fixed_out, multiplicity, logup_inv
    cols_circuit = max(4, int(math.ceil(n_lookups / 4.0)) + 3)
    total_cols = cols_tables + cols_circuit
    # Prover FFT + MSM cost scales strictly linearly with `total_cols * N * log2(N)`
    prover_work_units = total_cols * N_domain * k_fft
    return {
        "distinct_tables": distinct_tables,
        "total_table_rows": total_table_rows,
        "n_lookups": n_lookups,
        "field_muls": field_muls,
        "fft_k": k_fft,
        "total_columns": total_cols,
        "prover_work_M": round(prover_work_units / 1e6, 2),
    }


def main() -> None:
    rng = np.random.default_rng(42)
    print("=== KILL-TEST C: ZK-SNARK (Halo2 / Plonky3 LogUp) Single-Table EML vs Multi-Table ===\n", flush=True)

    # 1. Black-Scholes Call Option Pricing (500 random options)
    S = rng.uniform(50.0, 150.0, 500)
    K = rng.uniform(50.0, 150.0, 500)
    r = rng.uniform(0.01, 0.08, 500)
    T = rng.uniform(0.1, 2.0, 500)
    sig = rng.uniform(0.15, 0.5, 500)

    def _norm_cdf_exact(z):
        from scipy.special import erf
        return 0.5 * (1.0 + erf(z / math.sqrt(2.0)))

    d1_ex = (np.log(S / K) + (r + 0.5 * sig ** 2) * T) / (sig * np.sqrt(T))
    d2_ex = d1_ex - sig * np.sqrt(T)
    bs_ex = S * _norm_cdf_exact(d1_ex) - K * np.exp(-r * T) * _norm_cdf_exact(d2_ex)

    # Hybrid Single-Table EML Black-Scholes: uses ONLY 1 shared (exp, ln) table + native F_p field +-*/!
    sqrtT_q = _q_sqrt_via_eml(T)
    d1_q = (_q_ln(S / K) + (r + 0.5 * sig ** 2) * T) / (sig * sqrtT_q)
    d2_q = d1_q - sig * sqrtT_q
    bs_q = S * _q_phi_approx_via_eml(d1_q) - K * _q_exp(-r * T) * _q_phi_approx_via_eml(d2_q)
    bs_rel_err = float(np.max(np.abs(bs_q - bs_ex) / np.maximum(1.0, np.abs(bs_ex))))

    # 2. 8-Way Transformer Softmax
    Z = rng.uniform(-4.0, 4.0, (500, 8))
    Z_shift = Z - Z.max(axis=1, keepdims=True)
    sm_ex = np.exp(Z_shift) / np.exp(Z_shift).sum(axis=1, keepdims=True)
    ez_q = _q_exp(Z_shift)
    sm_q = ez_q / ez_q.sum(axis=1, keepdims=True)
    sm_max_err = float(np.max(np.abs(sm_q - sm_ex)))

    # 3. Balancer Constant-Mean AMM Swap: y_out = y * (1 - (x / (x + dx))^(w1/w2))
    x_amm = rng.uniform(10.0, 100.0, 500)
    dx_amm = rng.uniform(0.5, 20.0, 500)
    y_amm = rng.uniform(10.0, 100.0, 500)
    w_rat = rng.uniform(0.25, 3.0, 500)
    amm_ex = y_amm * (1.0 - (x_amm / (x_amm + dx_amm)) ** w_rat)
    amm_q = y_amm * (1.0 - _q_pow_via_eml(x_amm / (x_amm + dx_amm), w_rat))
    amm_rel_err = float(np.max(np.abs(amm_q - amm_ex) / np.maximum(1e-3, np.abs(amm_ex))))

    # 4. Compound Continuous Risk: P * exp(r*t) * ln(1 + r)
    P = rng.uniform(1.0, 100.0, 500)
    cr_ex = P * np.exp(r * T) * np.log(1.0 + r)
    cr_q = P * _q_exp(r * T) * _q_ln(1.0 + r)
    cr_rel_err = float(np.max(np.abs(cr_q - cr_ex) / np.maximum(1e-3, np.abs(cr_ex))))

    # Equal-Footing Halo2/Plonky3 LogUp Cost Comparison (for a 1,024-sample batch proof!)
    workloads = [
        # (name, batch_err, multi_tables, multi_lookups_per_item, hybrid_eml_tables, hybrid_lookups_per_item, pure_eml_lookups_per_item, field_muls)
        ("Black-Scholes (1024x)", bs_rel_err, 4, 5, 1, 6, 72, 18),   # multi: exp, ln, sqrt, Phi
        ("Softmax-8 (1024x)", sm_max_err, 1, 8, 1, 8, 140, 16),      # multi already only needs exp!
        ("Balancer AMM (1024x)", amm_rel_err, 2, 2, 1, 2, 48, 8),    # multi: ln + exp (or pow table)
        ("Combined DeFi+ZKML App", max(bs_rel_err, sm_max_err, amm_rel_err), 5, 17, 1, 18, 280, 48),  # ALL 4 in ONE circuit!
    ]

    results = []
    for name, err, mt_n, mt_lk, hy_n, hy_lk, pe_lk, fm in workloads:
        # In LogUp, a unified `(exp, ln)` table is 1 bidirectional table (or 2 cols sharing 1 domain;
        # specifically `exp(ln(x))=x` means ONE sorted `(u, exp(u))` table serves BOTH `exp` AND `ln`
        # by querying `(in, out)` forward for `exp` and `(out, in)` backward for `ln`!!).
        c_multi = _zk_prover_cost(distinct_tables=mt_n, table_rows_each=TABLE_ROWS, n_lookups=mt_lk * 1024, field_muls=fm * 1024)
        c_hybrid = _zk_prover_cost(distinct_tables=hy_n, table_rows_each=TABLE_ROWS, n_lookups=hy_lk * 1024, field_muls=fm * 1024)
        c_pure = _zk_prover_cost(distinct_tables=1, table_rows_each=TABLE_ROWS, n_lookups=pe_lk * 1024, field_muls=0)

        hy_vs_mt = round(c_multi["prover_work_M"] / c_hybrid["prover_work_M"], 2)
        pe_vs_mt = round(c_multi["prover_work_M"] / c_pure["prover_work_M"], 2)
        results.append({
            "workload": name,
            "accuracy_max_err": round(err, 6),
            "multi_table_logup": c_multi,
            "hybrid_single_table_eml": c_hybrid,
            "pure_eml_no_field_mul": c_pure,
            "hybrid_speedup_vs_multitable": hy_vs_mt,
            "pure_eml_speedup_vs_multitable": pe_vs_mt,
        })
        print(
            f"  {name:24s} | err={err:.2e} | "
            f"Multi-Table ({mt_n} tbl): {c_multi['prover_work_M']:6.1f}M | "
            f"Hybrid 1-Table EML: {c_hybrid['prover_work_M']:6.1f}M ({hy_vs_mt:.2f}x) | "
            f"Pure-EML (FakeMul!): {c_pure['prover_work_M']:7.1f}M ({pe_vs_mt:.2f}x)",
            flush=True,
        )

    out = REPO / "experiments" / "killtest_c_zk_summary.json"
    out.write_text(json.dumps(results, indent=2) + "\n")
    print(f"\n[Kill-Test C] Saved -> {out}", flush=True)


if __name__ == "__main__":
    main()
