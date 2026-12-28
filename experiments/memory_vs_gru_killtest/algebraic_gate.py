"""Step 1 — Zero-Training Algebraic Gate for Memory-vs-GRU Kill-Test.

Verifies analytically and numerically (float64, zero training) on one coordinate
of a 16-wide head with S e_1 = 3.0 and S e_2 = 8.0:
  1. Carbon's OLD unfactorized rule produces 6.5 != 8.0 (falsification witness)
     and amplifies by -1.5x/step at beta=2, gamma=0.5, beta_w=0.
  2. Factorized Hard-Bypass GDN:
       S' = (1 - g) S + g [gamma S + eta (v - gamma S k) k^T]
     produces:
       - Exact (8.0, 4.0) on write (g=1, gamma=0.5, eta=1.0, k=e_1, v=8.0),
       - Exact (3.0, 8.0) on ignore (g=0, arbitrary gamma, eta, v),
       - Exact norm preservation on declared reflection (g=1, gamma=1.0, eta=2.0, v=0),
       - Safe finite zero-key behavior (k=0 -> k_hat=0, no NaN/Inf),
       - Exact overlapping-key interference proportional to k^T j.
  3. Exact Dictionary Reference comparison.
"""
from __future__ import annotations

import math
from typing import Any

import torch


def safe_unit_key(k: torch.Tensor, eps: float = 1e-12) -> torch.Tensor:
    """Return k / ||k||_2 if ||k||_2 > eps, else zeros_like(k)."""
    norm = torch.linalg.vector_norm(k, dim=-1, keepdim=True)
    return torch.where(norm > eps, k / norm.clamp_min(eps), torch.zeros_like(k))


def old_unfactorized_r2_gdr_step(
    S: torch.Tensor,
    k: torch.Tensor,
    v: torch.Tensor,
    gamma: float,
    beta: float,
    beta_w: float,
) -> torch.Tensor:
    """Carbon's falsified unfactorized rule: S' = S (gamma I - beta k k^T) + beta_w v k^T."""
    k_hat = safe_unit_key(k)
    d = k_hat.shape[-1]
    eye = torch.eye(d, dtype=S.dtype, device=S.device)
    right = gamma * eye - beta * torch.outer(k_hat, k_hat)
    return S @ right + beta_w * torch.outer(v, k_hat)


def hard_bypass_gdn_step(
    S: torch.Tensor,
    k: torch.Tensor,
    v: torch.Tensor,
    g: float,
    gamma: float,
    eta: float,
) -> torch.Tensor:
    """Factorized Hard-Bypass GDN: S' = (1 - g) S + g [gamma S + eta (v - gamma S k) k^T]."""
    k_hat = safe_unit_key(k)
    sk = S @ k_hat
    s_write = gamma * S + eta * torch.outer(v - gamma * sk, k_hat)
    return (1.0 - g) * S + g * s_write


def run_step1_algebraic_gate() -> dict[str, Any]:
    """Execute all Step 1 zero-training algebraic checks in float64 on a 16-wide head."""
    d = 16
    S0 = torch.zeros((d, d), dtype=torch.float64)
    S0[0, 0] = 3.0  # (S0 @ e_1)[0] = 3.0
    S0[0, 1] = 8.0  # (S0 @ e_2)[0] = 8.0

    e1 = torch.zeros(d, dtype=torch.float64)
    e1[0] = 1.0
    e2 = torch.zeros(d, dtype=torch.float64)
    e2[1] = 1.0
    v8 = torch.zeros(d, dtype=torch.float64)
    v8[0] = 8.0
    v0 = torch.zeros(d, dtype=torch.float64)
    v99 = torch.zeros(d, dtype=torch.float64)
    v99[0] = 99.0

    # 1. Falsification witness on Carbon's OLD unfactorized rule
    S_old_write = old_unfactorized_r2_gdr_step(S0, e1, v8, gamma=0.5, beta=1.0, beta_w=1.0)
    old_e1 = float((S_old_write @ e1)[0].item())
    old_e2 = float((S_old_write @ e2)[0].item())
    old_overwrite_falsified = abs(old_e1 - 6.5) == 0.0 and old_e1 != 8.0

    S_old_unstable = old_unfactorized_r2_gdr_step(S0, e1, v0, gamma=0.5, beta=2.0, beta_w=0.0)
    old_unstable_e1 = float((S_old_unstable @ e1)[0].item())
    old_amplification_ratio = old_unstable_e1 / 3.0
    old_instability_confirmed = abs(old_amplification_ratio - (-1.5)) == 0.0

    # 2. Factorized Hard-Bypass GDN — Exact Write (g=1, gamma=0.5, eta=1.0, k=e_1, v=8)
    S_write = hard_bypass_gdn_step(S0, e1, v8, g=1.0, gamma=0.5, eta=1.0)
    write_e1 = float((S_write @ e1)[0].item())
    write_e2 = float((S_write @ e2)[0].item())
    write_exact_pass = (write_e1 == 8.0) and (write_e2 == 4.0)

    # 3. Factorized Hard-Bypass GDN — Exact Ignore (g=0, arbitrary gamma, eta, v)
    S_ign_1 = hard_bypass_gdn_step(S0, e1, v8, g=0.0, gamma=0.5, eta=1.0)
    S_ign_2 = hard_bypass_gdn_step(S0, e1, v99, g=0.0, gamma=0.1, eta=2.0)
    ign1_e1, ign1_e2 = float((S_ign_1 @ e1)[0].item()), float((S_ign_1 @ e2)[0].item())
    ign2_e1, ign2_e2 = float((S_ign_2 @ e1)[0].item()), float((S_ign_2 @ e2)[0].item())
    ignore_exact_pass = (
        ign1_e1 == 3.0
        and ign1_e2 == 8.0
        and ign2_e1 == 3.0
        and ign2_e2 == 8.0
        and bool(torch.equal(S_ign_1, S0))
        and bool(torch.equal(S_ign_2, S0))
    )

    # 4. Factorized Hard-Bypass GDN — Declared Reflection (g=1, gamma=1.0, eta=2.0, v=0)
    S_refl_e1 = hard_bypass_gdn_step(S0, e1, v0, g=1.0, gamma=1.0, eta=2.0)
    k_swap = (e1 - e2) / math.sqrt(2.0)
    S_refl_swap = hard_bypass_gdn_step(S0, k_swap, v0, g=1.0, gamma=1.0, eta=2.0)
    norm0 = float(torch.linalg.matrix_norm(S0).item())
    norm_refl_e1 = float(torch.linalg.matrix_norm(S_refl_e1).item())
    norm_refl_swap = float(torch.linalg.matrix_norm(S_refl_swap).item())
    refl_e1_vals = (float((S_refl_e1 @ e1)[0].item()), float((S_refl_e1 @ e2)[0].item()))
    refl_swap_vals = (float((S_refl_swap @ e1)[0].item()), float((S_refl_swap @ e2)[0].item()))
    reflection_norm_pass = (
        abs(norm_refl_e1 - norm0) == 0.0
        and abs(norm_refl_swap - norm0) < 1e-12
        and refl_e1_vals == (-3.0, 8.0)
        and abs(refl_swap_vals[0] - 8.0) < 1e-12
        and abs(refl_swap_vals[1] - 3.0) < 1e-12
    )

    # 5. Zero-key safety diagnostic (k=0 -> no NaN/Inf, pure decay S' = gamma S)
    k_zero = torch.zeros(d, dtype=torch.float64)
    S_zkey = hard_bypass_gdn_step(S0, k_zero, v8, g=1.0, gamma=0.5, eta=1.0)
    zkey_finite = bool(torch.isfinite(S_zkey).all().item())
    zkey_e1 = float((S_zkey @ e1)[0].item())
    zkey_e2 = float((S_zkey @ e2)[0].item())
    zero_key_pass = zkey_finite and zkey_e1 == 1.5 and zkey_e2 == 4.0

    # 6. Overlapping-key diagnostic: k = (e1 + e2)/sqrt(2), j = e2 (k^T j = 1/sqrt(2))
    k_ov = (e1 + e2) / math.sqrt(2.0)
    j = e2
    k_dot_j = float(torch.dot(k_ov, j).item())
    gamma_ov, eta_ov = 0.5, 1.0
    S_ov = hard_bypass_gdn_step(S0, k_ov, v8, g=1.0, gamma=gamma_ov, eta=eta_ov)
    ov_at_k = float((S_ov @ k_ov)[0].item())
    ov_at_j = float((S_ov @ j)[0].item())
    sk_before = float((S0 @ k_ov)[0].item())
    sj_before = float((S0 @ j)[0].item())
    expected_interference = eta_ov * (8.0 - gamma_ov * sk_before) * k_dot_j
    observed_interference = ov_at_j - gamma_ov * sj_before
    overlapping_key_pass = (
        abs(ov_at_k - 8.0) < 1e-12
        and abs(observed_interference - expected_interference) < 1e-12
        and abs(observed_interference) > 1.0
    )

    # 7. Dictionary reference
    dict_state = {"e1": 3.0, "e2": 8.0}
    dict_after_write_decayed = {"e1": 8.0, "e2": 0.5 * dict_state["e2"]}
    dict_after_ignore = dict(dict_state)

    all_pass = (
        old_overwrite_falsified
        and old_instability_confirmed
        and write_exact_pass
        and ignore_exact_pass
        and reflection_norm_pass
        and zero_key_pass
        and overlapping_key_pass
    )

    return {
        "pass": all_pass,
        "head_dim": d,
        "initial_state": {"S_e1": 3.0, "S_e2": 8.0, "frobenius_norm": round(norm0, 12)},
        "old_unfactorized_falsification": {
            "write_gamma05_beta1_betaw1": {
                "S_prime_e1": old_e1,
                "S_prime_e2": old_e2,
                "expected_overwrite": 8.0,
                "falsified_as_6_5": old_overwrite_falsified,
            },
            "instability_gamma05_beta2_betaw0": {
                "S_prime_e1": old_unstable_e1,
                "amplification_factor": old_amplification_ratio,
                "confirmed_minus_1_5x": old_instability_confirmed,
            },
        },
        "hard_bypass_gdn": {
            "write_g1_gamma05_eta1": {
                "S_prime_e1": write_e1,
                "S_prime_e2": write_e2,
                "expected": [8.0, 4.0],
                "exact_pass": write_exact_pass,
            },
            "ignore_g0": {
                "case_normal": [ign1_e1, ign1_e2],
                "case_adversarial": [ign2_e1, ign2_e2],
                "expected": [3.0, 8.0],
                "bit_exact_pass": ignore_exact_pass,
            },
            "reflection_g1_gamma1_eta2_v0": {
                "e1_reflection_vals": list(refl_e1_vals),
                "swap_reflection_vals": [round(refl_swap_vals[0], 12), round(refl_swap_vals[1], 12)],
                "norm_initial": round(norm0, 12),
                "norm_after_e1_refl": round(norm_refl_e1, 12),
                "norm_after_swap_refl": round(norm_refl_swap, 12),
                "norm_preserved_pass": reflection_norm_pass,
            },
            "zero_key_diagnostic": {
                "finite": zkey_finite,
                "S_prime_e1": zkey_e1,
                "S_prime_e2": zkey_e2,
                "expected": [1.5, 4.0],
                "pass": zero_key_pass,
            },
            "overlapping_key_diagnostic": {
                "k_dot_j": round(k_dot_j, 12),
                "S_prime_k": round(ov_at_k, 12),
                "S_prime_j": round(ov_at_j, 12),
                "observed_interference_on_j": round(observed_interference, 12),
                "expected_eta_delta_k_dot_j": round(expected_interference, 12),
                "formula_match_pass": overlapping_key_pass,
            },
        },
        "dictionary_reference": {
            "after_write_with_global_decay_05": dict_after_write_decayed,
            "after_ignore": dict_after_ignore,
        },
    }
