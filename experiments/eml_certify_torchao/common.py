"""Shared oracle, baseline, and upstream-verification helpers for the torchao audit."""

from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable

import flint
import torch
from flint import arb

UPSTREAM_REPO = "https://github.com/pytorch/ao"
UPSTREAM_SHA = "3e2683f61744f8de603b58414ce5ef837eb593d9"
UPSTREAM_PATH = Path("/tmp/torchao_audit")
FROZEN_SEEDS = list(range(20))
ARB_DPS = 80  # > 256 bits of precision

flint.ctx.dps = ARB_DPS


def verify_upstream_checkout() -> dict[str, Any]:
    """Verify /tmp/torchao_audit is present at the exact pinned SHA and imported directly."""
    import torchao

    sha = subprocess.check_output(
        ["git", "-C", str(UPSTREAM_PATH), "rev-parse", "HEAD"],
        text=True,
    ).strip()
    assert sha == UPSTREAM_SHA, f"Expected torchao SHA {UPSTREAM_SHA}, got {sha}"
    ao_file = Path(torchao.__file__).resolve()
    assert str(ao_file).startswith(str(UPSTREAM_PATH.resolve())), (
        f"torchao imported from {ao_file}, expected inside {UPSTREAM_PATH}"
    )
    return {
        "repo": UPSTREAM_REPO,
        "sha": sha,
        "path": str(UPSTREAM_PATH),
        "imported_from": str(ao_file),
    }


def environment_info() -> dict[str, Any]:
    return {
        "python": sys.version.split()[0],
        "torch": torch.__version__,
        "python_flint": flint.__version__,
        "arb_dps": ARB_DPS,
        "gpu": None,
        "execution_mode": "CPU PyTorch (direct literal upstream torchao, zero shims)",
    }


def run_20seed_random_baseline(
    check_fn: Callable[[int], bool],
    seeds: list[int] | None = None,
) -> dict[str, Any]:
    """Run a 20-seed randn baseline; check_fn(seed) returns True if the defect triggers."""
    use_seeds = FROZEN_SEEDS if seeds is None else seeds
    flagging = 0
    for seed in use_seeds:
        if check_fn(seed):
            flagging += 1
    return {
        "seeds_flagging": flagging,
        "of": len(use_seeds),
        "detected": flagging >= (len(use_seeds) // 2),
    }


def arb_exact_from_float(x: float) -> arb:
    """Construct an exact 256-bit Arb ball for a finite binary float."""
    assert math.isfinite(x), f"Expected finite float, got {x}"
    if x == 0.0:
        return arb(0)
    m, e = math.frexp(x)
    # x = m * 2^e with m in [0.5, 1), exact integer mantissa = int(m * 2^53)
    mi = int(math.ldexp(m, 53))
    return arb(mi) * (arb(2) ** (e - 53))


def arb_affine_qparams(
    min_val: float,
    max_val: float,
    qmin: int,
    qmax: int,
    mapping: str,
    preserve_zero: bool = True,
) -> tuple[arb, int]:
    """256-bit Arb reference for affine quantization parameters."""
    lo = arb_exact_from_float(min_val)
    hi = arb_exact_from_float(max_val)
    if preserve_zero:
        lo = lo if lo < arb(0) else arb(0)
        hi = hi if hi > arb(0) else arb(0)
    if mapping == "SYMMETRIC":
        amax = -lo if -lo > hi else hi
        scale = amax / (arb(qmax - qmin) / arb(2))
        zp = (qmax + qmin + 1) // 2
        return scale, zp
    if mapping == "SYMMETRIC_NO_CLIPPING_ERR":
        zp = (qmax + qmin + 1) // 2
        smin = lo / arb(qmin - zp) if (qmin - zp) != 0 else arb(0)
        smax = hi / arb(qmax - zp) if (qmax - zp) != 0 else arb(0)
        scale = smin if smin > smax else smax
        return scale, zp
    assert mapping == "ASYMMETRIC"
    scale = (hi - lo) / arb(qmax - qmin)
    if scale == arb(0):
        return arb(0), qmin
    # Round-to-nearest-even for zero_point
    zp_real = arb(qmin) - (lo / scale)
    zp_f = float(zp_real)
    zp_i = max(qmin, min(qmax, round(zp_f)))
    return scale, zp_i


def f64_affine_qparams(
    min_val: float,
    max_val: float,
    qmin: int,
    qmax: int,
    mapping: str,
    preserve_zero: bool = True,
) -> tuple[float, int]:
    """float64 reference for affine quantization parameters."""
    lo = min(min_val, 0.0) if preserve_zero else min_val
    hi = max(max_val, 0.0) if preserve_zero else max_val
    if mapping == "SYMMETRIC":
        amax = max(-lo, hi)
        scale = amax / ((qmax - qmin) / 2.0)
        zp = (qmax + qmin + 1) // 2
        return scale, zp
    if mapping == "SYMMETRIC_NO_CLIPPING_ERR":
        zp = (qmax + qmin + 1) // 2
        smin = lo / float(qmin - zp)
        smax = hi / float(qmax - zp)
        return max(smin, smax), zp
    assert mapping == "ASYMMETRIC"
    scale = (hi - lo) / float(qmax - qmin)
    if scale == 0.0:
        return 0.0, qmin
    zp = max(qmin, min(qmax, round(qmin - lo / scale)))
    return scale, zp
