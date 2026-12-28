"""Regression tests for experiments/r2_log4/eval_7b_log4.py codebooks.

Locks in the ascending-order invariant required by torch.bucketize across
LOG4_OPT_VALS, LOG4_STEP4_VALS, FP4_E2M1_VALS, and NF4_LEVELS, and verifies
bit-exact equivalence against brute-force argmin quantization so the sort-order
bug quarantined on 25 December 2026 can never silently recur.
"""
from __future__ import annotations

import pytest
import torch

from experiments.r2_log4 import eval_7b_log4 as m


def _bruteforce_sym_grouped(w: torch.Tensor, g: int, vals: list[float]) -> torch.Tensor:
    N, K = w.shape
    wf = w.detach().float()
    cb = torch.tensor(vals, dtype=torch.float32, device=wf.device)
    if K % g == 0:
        wg = wf.view(N, K // g, g)
        pk = wg.abs().amax(dim=-1, keepdim=True).clamp_min(1e-12)
        an = (wg / pk).abs()
        idx = (an.unsqueeze(-1) - cb).abs().argmin(dim=-1)
        return (torch.sign(wg) * cb[idx] * pk).view(N, K)
    pk = wf.abs().amax(dim=-1, keepdim=True).clamp_min(1e-12)
    an = (wf / pk).abs()
    idx = (an.unsqueeze(-1) - cb).abs().argmin(dim=-1)
    return torch.sign(wf) * cb[idx] * pk


def _bruteforce_nf4_grouped(w: torch.Tensor, g: int) -> torch.Tensor:
    N, K = w.shape
    wf = w.detach().float()
    cb = torch.tensor(m.NF4_LEVELS, dtype=torch.float32, device=wf.device)
    if K % g == 0:
        wg = wf.view(N, K // g, g)
        pk = wg.abs().amax(dim=-1, keepdim=True).clamp_min(1e-12)
        vn = wg / pk
        idx = (vn.unsqueeze(-1) - cb).abs().argmin(dim=-1)
        return (cb[idx] * pk).view(N, K)
    pk = wf.abs().amax(dim=-1, keepdim=True).clamp_min(1e-12)
    idx = ((wf / pk).unsqueeze(-1) - cb).abs().argmin(dim=-1)
    return cb[idx] * pk


@pytest.mark.parametrize(
    "name,vals",
    [
        ("log4_opt", m.LOG4_OPT_VALS),
        ("log4_step4", m.LOG4_STEP4_VALS),
        ("fp4", m.FP4_E2M1_VALS),
        ("nf4", m.NF4_LEVELS),
    ],
)
def test_codebooks_strictly_ascending(name: str, vals: list[float]) -> None:
    assert len(vals) >= 8, f"{name} unexpectedly short"
    assert all(vals[i] < vals[i + 1] for i in range(len(vals) - 1)), (
        f"{name} must be strictly ascending for torch.bucketize: {vals}"
    )


@pytest.mark.parametrize("g", [32, 64, 48])
@pytest.mark.parametrize(
    "name,vals",
    [
        ("log4_opt", m.LOG4_OPT_VALS),
        ("log4_step4", m.LOG4_STEP4_VALS),
        ("fp4", m.FP4_E2M1_VALS),
    ],
)
def test_sym_codebook_matches_bruteforce_argmin(name: str, vals: list[float], g: int) -> None:
    gen = torch.Generator().manual_seed(1234 + g)
    w = torch.randn(16, 128, generator=gen)
    # Include exact zeros and exact codebook values
    w[0, :8] = 0.0
    w[1, :len(vals)] = torch.tensor(vals)
    w[2, :len(vals)] = -torch.tensor(vals)

    got = m.quant_w4_sym_codebook_grouped(w, g, name, vals)
    ref = _bruteforce_sym_grouped(w, g, vals)
    max_diff = float((got - ref).abs().max())
    assert max_diff == 0.0, f"{name} g={g} differed from brute-force argmin by {max_diff}"


@pytest.mark.parametrize("g", [32, 64, 48])
def test_nf4_matches_bruteforce_argmin(g: int) -> None:
    gen = torch.Generator().manual_seed(5678 + g)
    w = torch.randn(16, 128, generator=gen)
    w[0, :8] = 0.0
    got = m.quant_w4_nf4_grouped(w, g)
    ref = _bruteforce_nf4_grouped(w, g)
    max_diff = float((got - ref).abs().max())
    assert max_diff == 0.0, f"nf4 g={g} differed from brute-force argmin by {max_diff}"


def test_unsorted_codebook_fails_closed() -> None:
    w = torch.randn(4, 32)
    unsorted = [0.0, 1.0, 0.5, 0.25, 0.125, 0.0625, 0.03125, 0.015625]
    with pytest.raises(ValueError, match="sorted ascending"):
        m.quant_w4_sym_codebook_grouped(w, 32, "bad_unsorted_test", unsorted)
