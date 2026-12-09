"""Baseline 1 — Maintainer Status Quo (`upstream_tests` + `random_20seed` Comparator, Commit A2 Amended).

Commit A2 Fixes (GPT Blocker #6 + Claude D3):
  - `upstream_test_fn=None` records `upstream_status = "NOT_RUN"` (NEVER `"MISSED"`!).
  - Exceptions in `upstream_test_fn` record `upstream_status = "CRASH"` (NEVER `"MISSED"`!).
  - `random_20seed` draws strictly from `torch.randn(..., sigma=1.0)` (standard PyTorch/Triton
    test distribution) regardless of domain — mapped via `sigmoid(randn)` ONLY when a contract's
    domain is strictly open `(0, 1)` like `logit`.
  - Full support for two-input (`act(a) * b`) kernels and separate `input_dtype`/`output_dtype`.
"""
from __future__ import annotations

import json
from pathlib import Path
import time
from typing import Any, Callable

import sympy as sp
import torch

from kernel_adapter import (
    KernelContract,
    X_SYM,
    _cast_f64_to_spec,
    _compile_torch_f64_fn,
    parse_contract_expr,
)

SEEDS_CFG = json.loads((Path(__file__).resolve().parent / "seeds.json").read_text())
FROZEN_20_SEEDS: list[int] = list(SEEDS_CFG["baseline1b_random_20_seeds"])
SAMPLES_PER_SEED: int = int(SEEDS_CFG["baseline1b_samples_per_seed"])
DETECT_THRESHOLD: int = int(SEEDS_CFG["baseline1b_detection_threshold_seeds"])


def _sample_random_randn_sigma1(contract: KernelContract, seed: int, device: str) -> torch.Tensor:
    """Draw `10,000` samples from `randn(sigma = 1.0)` (D3)."""
    in_spec = contract.in_spec
    g = torch.Generator(device="cpu").manual_seed(seed)
    x_f32 = torch.randn(SAMPLES_PER_SEED, generator=g, dtype=torch.float32)  # sigma = 1.0!
    if contract.domain is not None:
        lo, hi = contract.domain
        if lo >= 0.0 and hi <= 1.0:
            # Map smoothly into (lo, hi) for probability-domain ops like logit
            lo_s = lo + (1e-4 if contract.domain_open_lo else 0.0)
            hi_s = hi - (1e-4 if contract.domain_open_hi else 0.0)
            x_f32 = lo_s + (hi_s - lo_s) * torch.sigmoid(x_f32)
        else:
            x_f32 = torch.clamp(x_f32, lo, hi)
    return x_f32.to(in_spec.torch_dtype).to(device)


def run_baseline1_random_20seed(
    kernel_fn: Callable[..., torch.Tensor],
    contract: KernelContract,
    *,
    device: str = "cpu",
    bwd_kernel_fn: Callable[..., torch.Tensor] | None = None,
) -> dict[str, Any]:
    """Run `torch.testing.assert_close` over all 20 frozen seeds (`randn(sigma=1.0)`)."""
    t0 = time.perf_counter()
    in_spec = contract.in_spec
    out_spec = contract.out_spec
    expr = parse_contract_expr(contract.expr_str)
    ref_fn = _compile_torch_f64_fn(expr)

    bwd_ref_fn = None
    if contract.check_backward:
        bwd_expr = parse_contract_expr(contract.bwd_expr_str) if contract.bwd_expr_str else sp.diff(expr, X_SYM)
        bwd_ref_fn = _compile_torch_f64_fn(bwd_expr)

    seeds_failed = 0
    per_seed: list[bool] = []
    for seed in FROZEN_20_SEEDS:
        a = _sample_random_randn_sigma1(contract, seed, device=device)
        g_b = torch.Generator(device="cpu").manual_seed(seed + 100000)
        b = torch.randn(SAMPLES_PER_SEED, generator=g_b, dtype=torch.float32).to(in_spec.torch_dtype).to(device) if contract.is_two_input else None

        failed_this_seed = False
        try:
            with torch.no_grad():
                y = (kernel_fn(a, b) if contract.is_two_input else kernel_fn(a)).detach().to("cpu")
                ref = ref_fn(a.detach().to("cpu").to(torch.float64))
                if contract.is_two_input and b is not None:
                    ref = ref * b.detach().to("cpu").to(torch.float64)
                if contract.fixed_scale is not None:
                    ref = ref * float(contract.fixed_scale)
                ref_cast = _cast_f64_to_spec(ref, out_spec, contract.fp8_overflow_mode)
            torch.testing.assert_close(
                y.to(torch.float32), ref_cast.to(torch.float32),
                rtol=contract.rtol, atol=contract.atol, equal_nan=True,
            )
            if contract.check_backward and bwd_ref_fn is not None:
                g_t = torch.ones((SAMPLES_PER_SEED,), dtype=out_spec.torch_dtype, device=device)
                if bwd_kernel_fn is not None:
                    with torch.no_grad():
                        gx = (bwd_kernel_fn(a, b, g_t) if contract.is_two_input else bwd_kernel_fn(a, g_t)).detach().to("cpu")
                else:
                    ar = a.detach().clone().requires_grad_(True)
                    (kernel_fn(ar, b) if contract.is_two_input else kernel_fn(ar)).backward(g_t)
                    gx = ar.grad.detach().to("cpu")
                ref_gx = bwd_ref_fn(a.detach().to("cpu").to(torch.float64))
                if contract.is_two_input and b is not None:
                    ref_gx = ref_gx * b.detach().to("cpu").to(torch.float64)
                ref_gx_cast = _cast_f64_to_spec(ref_gx, in_spec, contract.fp8_overflow_mode)
                torch.testing.assert_close(
                    gx.to(torch.float32), ref_gx_cast.to(torch.float32),
                    rtol=contract.bwd_rtol or contract.rtol,
                    atol=contract.bwd_atol or contract.atol,
                    equal_nan=True,
                )
        except Exception:
            failed_this_seed = True

        per_seed.append(failed_this_seed)
        if failed_this_seed:
            seeds_failed += 1

    return {
        "baseline": "baseline1b_random_20seed_randn1",
        "contract": contract.name,
        "input_dtype": contract.input_dtype,
        "output_dtype": out_spec.name,
        "seeds_failed": seeds_failed,
        "seeds_passed": len(FROZEN_20_SEEDS) - seeds_failed,
        "per_seed_failed": per_seed,
        "verdict_at_10_of_20": "FAIL" if seeds_failed >= DETECT_THRESHOLD else "PASS",
        "wall_s": round(time.perf_counter() - t0, 3),
    }


def evaluate_pair_baseline1(
    bad_fn: Callable[..., torch.Tensor],
    good_fn: Callable[..., torch.Tensor],
    contract: KernelContract,
    *,
    device: str = "cpu",
    upstream_test_fn: Callable[[Callable[..., torch.Tensor]], bool] | None = None,
) -> dict[str, Any]:
    """Evaluate a (bad, good) pair under Baseline 1a (upstream tests) and 1b (20 seeds randn(1)).
    CRITICAL COMMIT A2 FIX: `upstream_test_fn=None` returns `upstream_status="NOT_RUN"` (NEVER `"MISSED"`!).
    """
    r_bad = run_baseline1_random_20seed(bad_fn, contract, device=device)
    r_good = run_baseline1_random_20seed(good_fn, contract, device=device)
    pair_seeds_caught = sum(
        1 for fb, fg in zip(r_bad["per_seed_failed"], r_good["per_seed_failed"]) if fb and not fg
    )

    if upstream_test_fn is None:
        upstream_status = "NOT_RUN"
    else:
        try:
            bad_ok = bool(upstream_test_fn(bad_fn))
            good_ok = bool(upstream_test_fn(good_fn))
            if bad_ok and good_ok:
                upstream_status = "MISSED"
            elif (not bad_ok) and good_ok:
                upstream_status = "CAUGHT"
            else:
                upstream_status = "CRASH"
        except Exception:
            upstream_status = "CRASH"

    missed_by_b1 = (upstream_status == "MISSED") and (pair_seeds_caught < DETECT_THRESHOLD)
    return {
        "b1_upstream_status": upstream_status,
        "random_20seed_pair_detections": pair_seeds_caught,
        "random_20seed_detected": pair_seeds_caught >= DETECT_THRESHOLD,
        "missed_by_baseline1": missed_by_b1,
        "bad": r_bad,
        "good": r_good,
    }
