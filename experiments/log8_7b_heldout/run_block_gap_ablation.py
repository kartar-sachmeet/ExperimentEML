"""Direction A: Exact-Integer Block vs Float-Hook Accuracy Gap Ablation & Confirmation.

Implements docs/research/EXACT_BLOCK_GAP_ABLATION_PREREGISTRATION.md (post-t140 audit):
  - AblatedBlock(s.Block) toggles each of the 6 integer-vs-float components independently
    through ONE general forward path (no pure-center8 shortcut, verified bit-for-bit against
    s.Block("center8") on Qwen2 and Llama):
      1) norm_mode     : "int_3round" | "int_wide_1round" | "float"
      2) swiglu_mode   : "int" | "float"
      3) lm_head_mode  : "int" | "float"
      4) attn_p_mode   : "int" | "float"
      5) dots_mode     : "int_q14" | "float_dequant"
      6) residual_mode : "int_q20" | "float"
  - Strict data hygiene & power:
      * Phase 1 (--phase diagnose) splits calibration_v1 (128 docs) into strictly disjoint
        cal_fit (cal[0::2], 64 docs: 32 wiki / 24 math / 8 code) for SmoothQuant (alpha=0.5),
        cal_eval_32 (cal[1::4], 32 docs: 16 wiki / 12 math / 4 code) for unsmoothed arms, and
        cal_eval_64 (cal[1::2], all 64 odd docs: 32 wiki / 24 math / 8 code) for smoothed arms.
      * Unsmoothed arms are judged ONLY against (center8_exact - hooks_equiv); smoothed arms
        are judged ONLY against (smooth_center8_exact - smooth_hooks_equiv).
      * Diagnostic *_float locators are reported separately from buildable integer hardware
        candidates (c8_norm_wide / smooth_c8_norm_wide).
      * Never touches fresh_v2; fresh_v3 is frozen and SHA-256 hashed BEFORE Phase 1.
  - Shared HostWeightCache per weight state (base vs smoothed), cleared on every weight
    transition so weights are encoded once per state (never re-encoded per arm) and a
    smoothed arm can NEVER read stale base codes.
  - Remaining-arms-only 1-arm timing guard (--max-projected-seconds): times the first
    exact-integer Block arm per model and projects ONLY remaining weighted arms across
    the current and future models (halting cleanly with exit code 3 if over cap).
  - Supports --download-only and --local-files-only for zero-leak offline evaluation.

DOES NOT launch any cloud GPU by itself; see launch_block_gap_runpod.py.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import math
import os
import signal
import time
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import torch
from torch.nn import functional as F

from experiments.eml_lm_scaling import r1_full_block_log8 as s
from . import backend, compare_baselines as cb, corpus, eval_7b, qat_log8

CORPUS_DIR = Path(__file__).resolve().parent / "corpus"


class TimingGuardExceeded(RuntimeError):
    """Raised when the batch-level or 1-arm timing guard projects runtime above the approved cap."""


class BatchHardTimeout(BaseException):
    """Raised via SIGALRM if batch 1 stalls.

    Derived from BaseException (NOT Exception) so backend.TorchDots's `except Exception`
    fallback can NEVER swallow it. Note: Python signal handlers execute between bytecodes
    and cannot interrupt a single blocking native C/CUDA call; the launcher timeout and
    pod-scoped watchdog remain the true external backstops.
    """


class CudaCompileFallbackError(RuntimeError):
    """Raised immediately if compiled TorchDots fails on CUDA (silent eager fallback disabled)."""


@contextmanager
def _alarm_timeout(seconds: int | None):
    """Enforce a POSIX SIGALRM wall-clock timeout around a batch call (runs between Python bytecodes)."""
    if not seconds or seconds <= 0 or not hasattr(signal, "SIGALRM"):
        yield
        return

    def _handler(_signum, _frame):
        raise BatchHardTimeout(f"Batch call exceeded SIGALRM timeout ({seconds}s)")

    prev = signal.signal(signal.SIGALRM, _handler)
    signal.alarm(int(seconds))
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, prev)


class StrictCompiledTorchDots(backend.TorchDots):
    """TorchDots subclass that NEVER falls back silently to eager _log8_chunk on CUDA.

    Any failure inside self.chunk(*args) raises immediately instead of swapping self.chunk
    to eager _log8_chunk.
    """

    def __call__(self, x, w, mode):
        if mode != "Log8" or self.chunk is backend._log8_chunk:
            return super().__call__(x, w, mode)
        packed = isinstance(w, backend.q.PackedWeights)
        if packed:
            if w.mode != mode:
                raise ValueError("packed weight format mismatch")
            w = w.codes
        if x.dtype != torch.uint8 or w.dtype != torch.uint8 or x.ndim != 2 or w.ndim != 2:
            raise ValueError("expected byte matrices")
        m, k = x.shape
        n = len(w)
        if k != w.size(1) or max(m, n, k) >= 2**31:
            raise ValueError("projection block shape")
        if not (m and n and k):
            return torch.zeros(m, n, dtype=torch.int32, device=x.device)
        ax = ((x.int() - 1) & 127) + (x.int() & 128) * 2
        aw = (w.int() & 127 if packed else (w.int() - 1) & 127) + (w.int() & 128) * 2
        table = self.table if self.table.device == x.device else self.table.to(x.device)
        out = torch.zeros(m, n, dtype=torch.int64, device=x.device)
        kc = min(k, 4096)
        mc = min(m, max(1, self.elements // kc))
        nc = min(n, max(1, self.elements // (mc * kc)))
        for i in range(0, m, mc):
            for j in range(0, n, nc):
                for t in range(0, k, kc):
                    args = (ax[i : i + mc, t : t + kc], aw[j : j + nc, t : t + kc], table)
                    try:
                        part = self.chunk(*args)
                    except Exception as exc:
                        raise CudaCompileFallbackError(
                            f"FATAL: compiled TorchDots chunk failed (silent eager fallback disabled): {exc}"
                        ) from exc
                    out[i : i + mc, j : j + nc] += part
        return backend.wrap32(out)


@contextmanager
def strict_device_backend(device, compile: bool = True, elements: int | None = None):
    """Drop-in replacement for backend.device_backend that disables silent CUDA eager fallback."""
    from unittest.mock import patch

    with patch.object(backend, "TorchDots", StrictCompiledTorchDots):
        with backend.device_backend(device, compile=compile, elements=elements) as dots:
            yield dots


def _assert_cuda_compiled_no_fallback(dots) -> None:
    """Defense-in-depth check that CUDA TorchDots is not using eager _log8_chunk."""
    if getattr(dots, "device", None) is not None and dots.device.type == "cuda":
        if getattr(dots, "chunk", None) is backend._log8_chunk:
            raise CudaCompileFallbackError(
                "FATAL: TorchDots on CUDA fell back to eager _log8_chunk instead of torch.compile/Triton!"
            )


def run_dots_micro_probe(device: str, out_path: Path | None = None) -> dict[str, Any]:
    """10-minute-capped micro-probe (ZERO model download, ZERO HF token):
      1. Proves bit-exact torch.equal parity between C++, eager TorchDots, and compiled TorchDots.
      2. Benchmarks eager vs compiled TorchDots on real Qwen2.5-7B projection shapes (508 tokens = 4 docs x 127).
      3. Projects steady-state dot-kernel seconds per 32-doc Qwen2.5-7B arm (~3.09e13 lookups).
    """
    dev = torch.device(device)
    t0 = time.perf_counter()

    # 1. Exact bit-for-bit parity on small slice (C++ vs eager vs compiled)
    torch.manual_seed(0)
    x_sm = torch.randint(0, 256, (64, 256), dtype=torch.uint8)
    w_sm = torch.randint(0, 256, (128, 256), dtype=torch.uint8)
    cpp_dots = s.q.kernel()
    ref_cpp = cpp_dots(x_sm, s.q.pack_weights(w_sm, "Log8"), "Log8")

    eager_dots = backend.TorchDots(dev, compile=False)
    out_eager = eager_dots(x_sm.to(dev), backend.pack_weights(w_sm.to(dev), "Log8"), "Log8").cpu()
    eager_matches_cpp = bool(torch.equal(out_eager, ref_cpp))

    use_compile = dev.type == "cuda"
    comp_dots = StrictCompiledTorchDots(dev, compile=use_compile)
    out_comp = comp_dots(x_sm.to(dev), backend.pack_weights(w_sm.to(dev), "Log8"), "Log8").cpu()
    if use_compile:
        _assert_cuda_compiled_no_fallback(comp_dots)
    comp_matches_cpp = bool(torch.equal(out_comp, ref_cpp))
    comp_matches_eager = bool(torch.equal(out_comp, out_eager))
    if not (eager_matches_cpp and comp_matches_cpp and comp_matches_eager):
        raise RuntimeError(
            f"Dot parity FAILED: eager==cpp:{eager_matches_cpp}, comp==cpp:{comp_matches_cpp}, comp==eager:{comp_matches_eager}"
        )

    # 2. Benchmark real Qwen2.5-7B shapes (508 tokens = 4 docs x 127, 1024-row blocks)
    # On CPU smoke, use scaled-down shapes so CPU unit test finishes in <1s.
    if dev.type == "cuda":
        m_tok = 508
        shapes = [
            ("q_o_proj_3584x3584", 3584, 3584, 1024),
            ("gate_up_3584x18944_1blk", 3584, 1024, 1024),
            ("down_18944x3584_1blk", 18944, 1024, 1024),
            ("lm_head_3584x152064_4blks", 3584, 4096, 1024),
        ]
    else:
        m_tok = 32
        shapes = [("cpu_smoke_128x128", 128, 128, 64)]

    def sync():
        if dev.type == "cuda":
            torch.cuda.synchronize(dev)

    bench_rows: list[dict[str, Any]] = []
    for label, k_in, n_out, blk in shapes:
        x = torch.randint(0, 256, (m_tok, k_in), dtype=torch.uint8, device=dev)
        w_blocks = [
            backend.pack_weights(torch.randint(0, 256, (min(blk, n_out - st), k_in), dtype=torch.uint8, device=dev), "Log8")
            for st in range(0, n_out, blk)
        ]
        lookups = int(m_tok * k_in * n_out)

        # Warm-up + time eager (1 call)
        sync()
        te0 = time.perf_counter()
        for wb in w_blocks:
            _ = eager_dots(x, wb, "Log8")
        sync()
        t_eager = time.perf_counter() - te0

        # Warm-up compile (1 call), assert no fallback, then time steady-state (1 call)
        sync()
        tw0 = time.perf_counter()
        for wb in w_blocks:
            _ = comp_dots(x, wb, "Log8")
        sync()
        t_comp_warmup = time.perf_counter() - tw0
        if use_compile:
            _assert_cuda_compiled_no_fallback(comp_dots)

        sync()
        tc0 = time.perf_counter()
        for wb in w_blocks:
            _ = comp_dots(x, wb, "Log8")
        sync()
        t_comp = time.perf_counter() - tc0
        if use_compile:
            _assert_cuda_compiled_no_fallback(comp_dots)

        # Project 32-doc Qwen2.5-7B arm: 7.615e9 linear weights x 4,064 tokens = 3.095e13 lookups
        qwen_32doc_lookups = 7.615e9 * (32 * 127)
        proj_eager_s = (t_eager / lookups) * qwen_32doc_lookups
        proj_comp_s = (t_comp / lookups) * qwen_32doc_lookups
        bench_rows.append({
            "shape": label,
            "m_tokens": m_tok,
            "k_in": k_in,
            "n_out": n_out,
            "lookups": lookups,
            "eager_s": round(t_eager, 4),
            "compiled_warmup_s": round(t_comp_warmup, 4),
            "compiled_steady_s": round(t_comp, 4),
            "speedup_x": round(t_eager / max(t_comp, 1e-9), 2),
            "sec_per_1e12_lookups_eager": round(t_eager / (lookups / 1e12), 4),
            "sec_per_1e12_lookups_compiled": round(t_comp / (lookups / 1e12), 4),
            "projected_32doc_dot_only_eager_s": round(proj_eager_s, 1),
            "projected_32doc_dot_only_compiled_s": round(proj_comp_s, 1),
        })

    # Conservative projection = max steady-state rate across real shapes (dot-kernel only; add ~30% margin for norms/attn/host)
    worst_comp_32doc = max(r["projected_32doc_dot_only_compiled_s"] for r in bench_rows)
    report = {
        "mode": "dots_micro_probe",
        "device": str(dev),
        "gpu_name": torch.cuda.get_device_name(dev) if dev.type == "cuda" else "cpu",
        "compiled_requested": use_compile,
        "parity": {
            "eager_equals_cpp": eager_matches_cpp,
            "compiled_equals_cpp": comp_matches_cpp,
            "compiled_equals_eager": comp_matches_eager,
        },
        "benchmarks": bench_rows,
        "worst_projected_32doc_dot_only_compiled_s": round(worst_comp_32doc, 1),
        "projected_32doc_with_30pct_overhead_s": round(worst_comp_32doc * 1.30, 1),
        "fits_3min_per_arm_threshold": bool(worst_comp_32doc * 1.30 <= 180.0),
        "elapsed_s": round(time.perf_counter() - t0, 2),
    }
    print(json.dumps(report, indent=2), flush=True)
    if out_path is not None:
        _atomic_write_json(out_path, report)
    return report


@dataclass(frozen=True)
class AblationConfig:
    name: str
    norm_mode: str = "int_3round"       # "int_3round" | "int_wide_1round" | "float"
    swiglu_mode: str = "int"            # "int" | "float"
    lm_head_mode: str = "int"           # "int" | "float"
    attn_p_mode: str = "int"            # "int" | "float"
    dots_mode: str = "int_q14"          # "int_q14" | "float_dequant"
    residual_mode: str = "int_q20"      # "int_q20" | "float"
    smooth_alpha: float = 0.0           # 0.0 or 0.5 (fit strictly on cal_fit)
    kind: str = "ablated"               # "bf16" | "ablated"
    is_buildable_fix: bool = False      # True ONLY for buildable integer hardware candidates
    eval_split: str = "cal_eval_32"     # "cal_eval_32" | "cal_eval_64"

    @property
    def uses_int_dots(self) -> bool:
        return self.kind == "ablated" and self.dots_mode == "int_q14"

    @property
    def doc_weight(self) -> float:
        return 2.0 if self.eval_split == "cal_eval_64" else 1.0


# Ordered to group base (alpha=0.0) arms together, then smoothed (alpha=0.5) arms together,
# so HostWeightCache encodes base weights ONCE and smoothed weights ONCE per model.
# Note: c8_res_float dropped as an expected null (float32 holds small Q20 values exactly).
QWEN_DIAGNOSE_ARMS: tuple[AblationConfig, ...] = (
    # Reference on all 64 odd docs (32-doc slice cal_eval_64[0::2] == cal_eval_32)
    AblationConfig("BF16", kind="bf16", eval_split="cal_eval_64"),
    # --- Base weights (alpha=0.0), scored on cal_eval_32 (32 balanced odd docs) ---
    AblationConfig("center8_exact"),
    AblationConfig("c8_norm_wide", norm_mode="int_wide_1round", is_buildable_fix=True),
    AblationConfig("c8_norm_float", norm_mode="float"),
    AblationConfig("c8_swiglu_float", swiglu_mode="float"),
    AblationConfig("c8_lm_head_float", lm_head_mode="float"),
    AblationConfig("c8_attn_p_float", attn_p_mode="float"),
    AblationConfig("c8_dots_float", dots_mode="float_dequant"),
    # Reverse direction (add-one-in from float-hook equivalent, alpha=0.0)
    AblationConfig(
        "hooks_equiv",
        norm_mode="float", swiglu_mode="float", lm_head_mode="float",
        attn_p_mode="float", dots_mode="float_dequant", residual_mode="float",
    ),
    AblationConfig(
        "add_norm_int",
        norm_mode="int_3round", swiglu_mode="float", lm_head_mode="float",
        attn_p_mode="float", dots_mode="float_dequant", residual_mode="float",
    ),
    AblationConfig(
        "add_swiglu_int",
        norm_mode="float", swiglu_mode="int", lm_head_mode="float",
        attn_p_mode="float", dots_mode="float_dequant", residual_mode="float",
    ),
    AblationConfig(
        "add_lm_head_int",
        norm_mode="float", swiglu_mode="float", lm_head_mode="int",
        attn_p_mode="float", dots_mode="float_dequant", residual_mode="float",
    ),
    AblationConfig(
        "add_attn_p_int",
        norm_mode="float", swiglu_mode="float", lm_head_mode="float",
        attn_p_mode="int", dots_mode="float_dequant", residual_mode="float",
    ),
    AblationConfig(
        "add_dots_int",
        norm_mode="float", swiglu_mode="float", lm_head_mode="float",
        attn_p_mode="float", dots_mode="int_q14", residual_mode="float",
    ),
    # --- Smoothed weights (alpha=0.5 fit strictly on cal_fit), scored on ALL 64 odd docs ---
    AblationConfig("smooth_center8_exact", smooth_alpha=0.5, eval_split="cal_eval_64"),
    AblationConfig(
        "smooth_c8_norm_wide", norm_mode="int_wide_1round", smooth_alpha=0.5,
        is_buildable_fix=True, eval_split="cal_eval_64",
    ),
    AblationConfig("smooth_c8_norm_float", norm_mode="float", smooth_alpha=0.5, eval_split="cal_eval_64"),
    AblationConfig("smooth_c8_swiglu_float", swiglu_mode="float", smooth_alpha=0.5, eval_split="cal_eval_64"),
    AblationConfig("smooth_c8_lm_head_float", lm_head_mode="float", smooth_alpha=0.5, eval_split="cal_eval_64"),
    AblationConfig("smooth_c8_attn_p_float", attn_p_mode="float", smooth_alpha=0.5, eval_split="cal_eval_64"),
    AblationConfig("smooth_c8_dots_float", dots_mode="float_dequant", smooth_alpha=0.5, eval_split="cal_eval_64"),
    AblationConfig(
        "smooth_hooks_equiv",
        norm_mode="float", swiglu_mode="float", lm_head_mode="float",
        attn_p_mode="float", dots_mode="float_dequant", residual_mode="float",
        smooth_alpha=0.5, eval_split="cal_eval_64",
    ),
)

LLAMA_DIAGNOSE_ARMS: tuple[AblationConfig, ...] = (
    AblationConfig("BF16", kind="bf16", eval_split="cal_eval_64"),
    AblationConfig("center8_exact"),
    AblationConfig("c8_norm_wide", norm_mode="int_wide_1round", is_buildable_fix=True),
    AblationConfig("c8_norm_float", norm_mode="float"),
    AblationConfig("c8_lm_head_float", lm_head_mode="float"),
    AblationConfig(
        "hooks_equiv",
        norm_mode="float", swiglu_mode="float", lm_head_mode="float",
        attn_p_mode="float", dots_mode="float_dequant", residual_mode="float",
    ),
)

ARMS_BY_NAME: dict[str, AblationConfig] = {
    a.name: a for a in (*QWEN_DIAGNOSE_ARMS, *LLAMA_DIAGNOSE_ARMS)
}


def _atomic_write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n")
    os.replace(tmp, path)


def host_ram_gib_available() -> float | None:
    """Read MemAvailable in GiB from /proc/meminfo (Linux)."""
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemAvailable:"):
                kb = int(line.split()[1])
                return round(kb / (1024.0 * 1024.0), 2)
    except OSError:
        return None
    return None


def load_v3_split() -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Load and SHA-256 verify frozen fresh_v3 confirmation split."""
    m_path = CORPUS_DIR / "manifest_v3.json"
    f_path = CORPUS_DIR / "fresh_v3.jsonl"
    manifest = json.loads(m_path.read_text())
    actual_sha = hashlib.sha256(f_path.read_bytes()).hexdigest()
    expected_sha = manifest["files"]["fresh_v3.jsonl"]
    if actual_sha != expected_sha:
        raise ValueError(f"fresh_v3.jsonl SHA mismatch: {actual_sha} != {expected_sha}")
    docs = [json.loads(l) for l in f_path.read_text().splitlines() if l.strip()]
    return manifest, docs


def split_calibration_v1(
    cal_raw: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Split calibration_v1 into strictly disjoint domain-stratified splits:
      - cal_fit     = cal[0::2] (64 docs: 32 wiki / 24 math / 8 code) for fitting SmoothQuant
      - cal_eval_64 = cal[1::2] (64 docs: 32 wiki / 24 math / 8 code) for smoothed arms
      - cal_eval_32 = cal[1::4] (32 docs: 16 wiki / 12 math / 4 code) = cal_eval_64[0::2] for unsmoothed arms
    """
    cal_fit = cal_raw[0::2]
    cal_eval_64 = cal_raw[1::2]
    cal_eval_32 = cal_eval_64[0::2] if len(cal_eval_64) >= 8 else cal_eval_64
    fit_ids = {d["id"] for d in cal_fit}
    eval64_ids = {d["id"] for d in cal_eval_64}
    eval32_ids = {d["id"] for d in cal_eval_32}
    if fit_ids & eval64_ids:
        raise ValueError(f"cal_fit and cal_eval_64 overlap on {len(fit_ids & eval64_ids)} docs!")
    if not eval32_ids.issubset(eval64_ids):
        raise ValueError("cal_eval_32 must be an exact subset of cal_eval_64")
    return cal_fit, cal_eval_32, cal_eval_64


def paired_bootstrap_ci(
    a: list[float] | np.ndarray,
    b: list[float] | np.ndarray,
    *,
    n_resamples: int = 10_000,
    seed: int = 20261225,
) -> dict[str, Any]:
    arr_a = np.asarray(a, dtype=np.float64)
    arr_b = np.asarray(b, dtype=np.float64)
    assert arr_a.shape == arr_b.shape and arr_a.ndim == 1 and arr_a.size > 0
    diff = arr_a - arr_b
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, diff.size, size=(n_resamples, diff.size))
    means = diff[idx].mean(axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return {
        "n": int(diff.size),
        "mean_a": float(arr_a.mean()),
        "mean_b": float(arr_b.mean()),
        "mean_diff": float(diff.mean()),
        "ci95": [float(lo), float(hi)],
    }


def _decode_log8_codes_q18(codes: torch.Tensor, peak: torch.Tensor) -> torch.Tensor:
    """Decode (uint8 Log8 codes, Q18 int64 peak) into exact FP32 values."""
    mag = (codes.long() & 127).float()
    scale = torch.exp2(peak.float() / float(s.ONE))
    val = torch.where(mag == 0, torch.zeros_like(mag), scale * torch.exp2(-(mag - 1.0) / 8.0))
    return torch.where(codes >= 128, -val, val)


def _to_float_tensor(x: torch.Tensor | tuple[torch.Tensor, torch.Tensor]) -> torch.Tensor:
    if isinstance(x, tuple):
        return _decode_log8_codes_q18(x[0], x[1])
    if x.dtype == torch.long:
        return x.float() / float(s.UNIT)
    return x.float()


def _to_fixed_tensor(x: torch.Tensor | tuple[torch.Tensor, torch.Tensor]) -> torch.Tensor:
    if isinstance(x, tuple):
        return s.fixed(_decode_log8_codes_q18(x[0], x[1]))
    return s.fixed(x)


class AblatedBlock(s.Block):
    """Exact subclass of r1_full_block_log8.Block with 6 independent component toggles.

    Always runs through the general forward path (no pure-center8 shortcut) so unit tests
    verify the actual ablation engine bit-for-bit against s.Block('center8').
    """

    def __init__(self, dots, cfg: AblationConfig, cache: dict, float_w_cache: dict | None = None):
        super().__init__(dots, "center8", cache)
        self.cfg = cfg
        self.float_w_cache = {} if float_w_cache is None else float_w_cache

    def _run_norm(self, layer, x, *, force_mode: str | None = None):
        mode = force_mode or self.cfg.norm_mode
        if mode == "int_3round":
            return super().norm(layer, _to_fixed_tensor(x))
        if mode == "int_wide_1round":
            # Exact existing Block.norm "wide" single-round Q18 path (zero extra bytes)
            xf = _to_fixed_tensor(x)
            width = xf.size(-1)
            centered = isinstance(layer, torch.nn.LayerNorm)
            if centered:
                xf = xf - (xf.sum(-1, keepdim=True) + width // 2) // width
            sh = ((self.log(xf.abs().amax(-1, keepdim=True), 0) >> 18) - 24).clamp_min(0)
            var = s.shift(xf, sh).square().sum(-1, keepdim=True) // width
            eps = layer.eps if centered else layer.variance_epsilon
            var += round(eps * s.UNIT**2) >> (2 * sh)
            rms = (self.log(var, 2 * s.F) >> 1) + sh * s.ONE
            g = s.fixed(layer.weight)
            logs = self.log(xf) + self.log(g) - rms
            neg = (xf < 0) ^ (g < 0)
            if not centered:
                return self.codes(logs, neg)
            y = s.exp2(logs) * (1 - 2 * neg.long()) + s.fixed(layer.bias)
            return self.encode(y)
        if mode == "float":
            xf = _to_float_tensor(x)
            w = layer.weight
            return layer(xf.to(w.dtype)).float()
        raise ValueError(f"Unknown norm_mode: {mode}")

    def _run_project(self, layer, x, *, force_float_unquant: bool = False):
        if force_float_unquant:
            self.calls.append(layer)
            xf = _to_float_tensor(x)
            w = layer.weight
            b = None if layer.bias is None else layer.bias.to(w.dtype)
            return F.linear(xf.to(w.dtype), w, b).float()

        if self.cfg.dots_mode == "int_q14":
            if isinstance(x, tuple):
                out = super().project(layer, x)
            else:
                out = super().project(layer, _to_fixed_tensor(x))
            return out if self.cfg.residual_mode == "int_q20" else (out.float() / float(s.UNIT))

        if self.cfg.dots_mode == "float_dequant":
            self.calls.append(layer)
            if isinstance(x, tuple):
                qx = _decode_log8_codes_q18(x[0], x[1])
            else:
                qx = qat_log8.log8_dequant(_to_float_tensor(x))
            wkey = id(layer)
            if wkey not in self.float_w_cache:
                self.float_w_cache[wkey] = qat_log8.log8_dequant(layer.weight.detach().float()).to(layer.weight.dtype)
            qw = self.float_w_cache[wkey].to(qx.device)
            b = None if layer.bias is None else layer.bias.to(qw.dtype)
            y = F.linear(qx.to(qw.dtype), qw, b).float()
            return s.fixed(y) if self.cfg.residual_mode == "int_q20" else y

        raise ValueError(f"Unknown dots_mode: {self.cfg.dots_mode}")

    def _run_nonlinearity(self, gate, up):
        if self.cfg.swiglu_mode == "int":
            return super().nonlinearity(_to_fixed_tensor(gate), None if up is None else _to_fixed_tensor(up))
        if self.cfg.swiglu_mode == "float":
            gf = _to_float_tensor(gate)
            uf = _to_float_tensor(up)
            return (F.silu(gf) * uf).float()
        raise ValueError(f"Unknown swiglu_mode: {self.cfg.swiglu_mode}")

    def _run_attention(self, query, key, value):
        if self.cfg.attn_p_mode == "int" and self.cfg.dots_mode == "int_q14":
            out = super().attention(_to_fixed_tensor(query), _to_fixed_tensor(key), _to_fixed_tensor(value))
            return out if self.cfg.residual_mode == "int_q20" else (out.float() / float(s.UNIT))

        qf = _to_float_tensor(query)
        kf = _to_float_tensor(key)
        vf = _to_float_tensor(value)
        kf = kf - kf[..., :1, :]

        scale_t = 1.0 / math.sqrt(qf.size(-1))
        mask = torch.ones(qf.size(-2), kf.size(-2), dtype=torch.bool, device=qf.device).triu(1)

        if self.cfg.dots_mode == "int_q14":
            a, pa = self.encode(s.fixed(qf))
            b, pb = self.encode(s.fixed(kf))
            temp = round(s.ONE * math.log2(qf.size(-1)) / 2)
            scores_i = s.drain(self.batched(a, b), pa + pb.transpose(-1, -2) - temp)
            scores_f = scores_i.float() / float(s.UNIT)
            v_c, pv = self.encode(s.fixed(vf))
            vq = _decode_log8_codes_q18(v_c, pv)
            p = scores_f.masked_fill(mask, -torch.inf).softmax(-1)
            res = p @ vq
            return s.fixed(res) if self.cfg.residual_mode == "int_q20" else res

        qq = qat_log8.log8_dequant(qf)
        qk = qat_log8.log8_dequant(kf)
        qv = qat_log8.log8_dequant(vf)
        scores_f = (qq @ qk.transpose(-1, -2)) * scale_t

        if self.cfg.attn_p_mode == "float":
            p = scores_f.masked_fill(mask, -torch.inf).softmax(-1)
            res = p @ qv
            return s.fixed(res) if self.cfg.residual_mode == "int_q20" else res

        # attn_p_mode == "int" with dots_mode == "float_dequant"
        logp = self.softmax(s.fixed(scores_f))
        v_c, pv = self.encode(s.fixed(vf))
        p_c, pp = self.codes(logp + pv.transpose(-1, -2), torch.zeros_like(logp, dtype=torch.bool))
        pq = _decode_log8_codes_q18(p_c, pp)
        vq_unit = _decode_log8_codes_q18(v_c, torch.zeros_like(pv))
        res = pq @ vq_unit
        return s.fixed(res) if self.cfg.residual_mode == "int_q20" else res

    def _run_residual(self, x):
        if self.cfg.residual_mode == "int_q20":
            return super().residual(_to_fixed_tensor(x))
        return _to_float_tensor(x)

    def forward(self, model, ids):
        body = model.model
        x_emb = model.get_input_embeddings()(ids).float()
        pos = torch.arange(x_emb.size(1), device=x_emb.device)[None]
        cos, sin = body.rotary_emb(x_emb, pos)
        cos, sin = cos[:, None], sin[:, None]

        use_int_res = self.cfg.residual_mode == "int_q20"
        if use_int_res:
            cos_r, sin_r = s.fixed(cos), s.fixed(sin)
            x = self._run_residual(s.fixed(x_emb))
        else:
            cos_r, sin_r = cos.float(), sin.float()
            x = x_emb

        def rotate(z):
            if use_int_res:
                zf = _to_fixed_tensor(z)
                r = zf[..., : cos_r.size(-1)]
                lo, hi = r.chunk(2, -1)
                y = (r * cos_r + torch.cat((-hi, lo), -1) * sin_r + (s.UNIT >> 1)) >> s.F
                return torch.cat((y, zf[..., cos_r.size(-1) :]), -1)
            zf = _to_float_tensor(z)
            r = zf[..., : cos_r.size(-1)]
            lo, hi = r.chunk(2, -1)
            y = r * cos_r + torch.cat((-hi, lo), -1) * sin_r
            return torch.cat((y, zf[..., cos_r.size(-1) :]), -1)

        d = model.config.hidden_size // model.config.num_attention_heads
        for layer in body.layers:
            norm = self._run_norm(layer.input_layernorm, x)
            att = layer.self_attn
            a, b, v = [
                self._run_project(p, norm).view(*x_emb.shape[:2], -1, d).transpose(1, 2)
                for p in (att.q_proj, att.k_proj, att.v_proj)
            ]
            groups = a.size(1) // b.size(1)
            a = rotate(a)
            b = rotate(b).repeat_interleave(groups, 1)
            v = v.repeat_interleave(groups, 1)
            context = self._run_attention(a, b, v)
            context = context.transpose(1, 2).reshape_as(x_emb)
            delta = self._run_project(att.o_proj, context)
            x = self._run_residual(
                (_to_fixed_tensor(x) + _to_fixed_tensor(delta))
                if use_int_res
                else (_to_float_tensor(x) + _to_float_tensor(delta))
            )

            u = self._run_norm(layer.post_attention_layernorm, x)
            mlp = layer.mlp
            gate = self._run_project(mlp.gate_proj, u)
            up = self._run_project(mlp.up_proj, u)
            h = self._run_nonlinearity(gate, up)
            down = self._run_project(mlp.down_proj, h)
            x = self._run_residual(
                (_to_fixed_tensor(x) + _to_fixed_tensor(down))
                if use_int_res
                else (_to_float_tensor(x) + _to_float_tensor(down))
            )

        if self.cfg.lm_head_mode == "float":
            final = self._run_norm(body.norm, x, force_mode="float")
            return self._run_project(model.get_output_embeddings(), final, force_float_unquant=True)

        final = self._run_norm(
            body.norm,
            x,
            force_mode="int_3round" if self.cfg.norm_mode == "float" else self.cfg.norm_mode,
        )
        if self.cfg.dots_mode == "float_dequant":
            logits_i = super().project(model.get_output_embeddings(), final)
            return logits_i.float() / float(s.UNIT)
        logits = self._run_project(model.get_output_embeddings(), final)
        return logits.float() / float(s.UNIT) if use_int_res else logits


@torch.inference_mode()
def eval_arm_doc_nlls(
    model,
    ids: torch.Tensor,
    cfg: AblationConfig,
    *,
    device: str,
    batch_size: int = 4,
    int_cache: backend.HostWeightCache | None = None,
    float_w_cache: dict[int, torch.Tensor] | None = None,
    shared_dots: Any = None,
    batch1_hard_timeout_s: int | None = None,
    max_steady_batch_s: float | None = None,
    batch2_budget: dict[str, float] | None = None,
    timing_out: dict[str, Any] | None = None,
    verbose_batches: bool = False,
) -> list[float]:
    """Evaluate per-document mean NLL for BF16 or an AblatedBlock config using shared per-state caches
    and a reused strict compiled TorchDots backend (never silently falling back to eager on CUDA)."""
    dev = torch.device(device)
    if cfg.kind == "bf16":
        runner = eval_7b.Runner(model, dev, backend_name="cpp" if dev.type == "cpu" else "torch")
        doc_nlls: list[float] = []
        for start in range(0, ids.size(0), batch_size):
            batch = ids[start : start + batch_size]
            rows = runner.bf16(batch)
            n_tok = batch.size(1) - 1
            doc_nlls.extend(float(r["loss"]) / n_tok for r in rows)
        return doc_nlls

    cache = backend.HostWeightCache(dev) if int_cache is None else int_cache
    fw_cache: dict[int, torch.Tensor] = {} if float_w_cache is None else float_w_cache
    all_layers = eval_7b.linear_layers(model)
    n_batches = (ids.size(0) + batch_size - 1) // batch_size
    batch_seconds: list[float] = []
    doc_nlls = []
    with ExitStack() as stack:
        if shared_dots is not None:
            dots = shared_dots
        elif dev.type == "cpu":
            dots = s.q.kernel()
        else:
            dots = stack.enter_context(strict_device_backend(dev, compile=True))
            stack.enter_context(backend.host_rotary(model))
        for bi, start in enumerate(range(0, ids.size(0), batch_size)):
            batch = ids[start : start + batch_size]
            tb0 = time.perf_counter()
            alarm_s = batch1_hard_timeout_s if bi == 0 else None
            with _alarm_timeout(alarm_s):
                blk = AblatedBlock(dots, cfg, cache, float_w_cache=fw_cache)
                logits = blk.forward(model, batch[:, :-1].to(dev)).float().cpu()
            if dev.type == "cuda" and cfg.uses_int_dots:
                _assert_cuda_compiled_no_fallback(dots)
            dtb = time.perf_counter() - tb0
            batch_seconds.append(dtb)
            if verbose_batches:
                tag = "warmup" if bi == 0 else "steady"
                print(
                    f"    [{cfg.name}] batch {bi + 1}/{n_batches} ({tag}): {dtb:.2f}s",
                    flush=True,
                )
            if bi == 1:
                if max_steady_batch_s is not None and dtb > max_steady_batch_s:
                    raise TimingGuardExceeded(
                        f"[{cfg.name}] Steady batch 2 took {dtb:.2f}s > max_steady_batch_s={max_steady_batch_s:.2f}s "
                        f"(projected steady arm ~{dtb * n_batches:.1f}s); halting early!"
                    )
                if batch2_budget is not None:
                    est_enc = max(0.0, batch_seconds[0] - dtb)
                    elapsed_now = time.perf_counter() - batch2_budget["t0_run"]
                    rem_batches_this_arm = max(0, n_batches - 2)
                    rem_weighted = batch2_budget["rem_weighted"]
                    rem_states = batch2_budget["rem_weight_states"]
                    headroom = batch2_budget.get("headroom", 1.25)
                    proj_b2 = (
                        elapsed_now
                        + dtb * (rem_batches_this_arm + rem_weighted * n_batches)
                        + est_enc * rem_states
                    )
                    if proj_b2 > batch2_budget["max_projected_seconds"] * headroom:
                        raise TimingGuardExceeded(
                            f"[{cfg.name}] Batch-2 steady guard tripped: steady_b2={dtb:.2f}s, "
                            f"est_encode={est_enc:.2f}s, proj_total={proj_b2:.1f}s > "
                            f"{batch2_budget['max_projected_seconds'] * headroom:.1f}s"
                        )
            if len(blk.calls) != len(all_layers) or set(blk.calls) != set(all_layers):
                raise RuntimeError(
                    f"Incomplete projection coverage in {cfg.name}: {len(blk.calls)} vs {len(all_layers)}"
                )
            targets = batch[:, 1:].cpu()
            tok_loss = F.cross_entropy(
                logits.reshape(-1, logits.size(-1)),
                targets.reshape(-1),
                reduction="none",
            ).reshape(targets.shape)
            doc_nlls.extend(tok_loss.mean(dim=-1).tolist())

    if timing_out is not None and batch_seconds:
        steady_batches = batch_seconds[1:] if len(batch_seconds) >= 2 else batch_seconds
        steady_mean = float(np.mean(steady_batches))
        est_enc_overhead = max(0.0, batch_seconds[0] - steady_mean) if len(batch_seconds) >= 2 else 0.0
        timing_out.clear()
        timing_out.update({
            "n_batches": n_batches,
            "batch_seconds": [round(x, 3) for x in batch_seconds],
            "warmup_batch_s": round(batch_seconds[0], 3),
            "steady_batch_mean_s": round(steady_mean, 3),
            "estimated_encode_overhead_s": round(est_enc_overhead, 3),
            "projected_steady_arm_s": round(steady_mean * n_batches, 3),
        })
    return doc_nlls


def _summarize_regime(
    *,
    regime_name: str,
    baseline_arm: str,
    floor_arm: str,
    candidate_arms: list[str],
    doc_nlls_by_arm: dict[str, list[float]],
    bf16_nlls: list[float],
) -> dict[str, Any]:
    """Summarize ONE weight regime strictly against its OWN (baseline - floor) gap, separating
    diagnostic *_float locators from buildable integer hardware candidates."""
    base_docs = doc_nlls_by_arm[baseline_arm]
    floor_docs = doc_nlls_by_arm[floor_arm]
    base_mean = float(np.mean(base_docs))
    floor_mean = float(np.mean(floor_docs))
    gap = base_mean - floor_mean

    diagnostic_locators: dict[str, Any] = {}
    buildable_candidates: dict[str, Any] = {}
    best_diag_arm, best_diag_frac = None, -1e9
    best_build_arm, best_build_frac, best_build_sig = None, -1e9, False

    for arm in candidate_arms:
        if arm not in doc_nlls_by_arm:
            continue
        docs = doc_nlls_by_arm[arm]
        ci_vs_base = paired_bootstrap_ci(docs, base_docs)
        ci_vs_bf16 = paired_bootstrap_ci(docs, bf16_nlls)
        rec_nats = base_mean - float(np.mean(docs))
        rec_frac = (rec_nats / gap) if abs(gap) > 1e-9 else 0.0
        lo, hi = ci_vs_base["ci95"]
        stat_status = "IMPROVED" if hi < 0.0 else ("WORSE" if lo > 0.0 else "UNRESOLVED")
        rec = {
            "n_docs": len(docs),
            "mean_nll": round(float(np.mean(docs)), 6),
            "delta_vs_bf16": round(ci_vs_bf16["mean_diff"], 6),
            "ci95_vs_bf16": [round(x, 6) for x in ci_vs_bf16["ci95"]],
            "nll_reduction_vs_baseline": round(rec_nats, 6),
            "ci95_vs_baseline": [round(x, 6) for x in ci_vs_base["ci95"]],
            "gap_recovery_fraction": round(rec_frac, 4),
            "status_vs_baseline": stat_status,
            "is_buildable_fix": bool(ARMS_BY_NAME[arm].is_buildable_fix),
        }
        if ARMS_BY_NAME[arm].is_buildable_fix:
            buildable_candidates[arm] = rec
            if rec_frac > best_build_frac:
                best_build_frac = rec_frac
                best_build_arm = arm
                best_build_sig = (stat_status == "IMPROVED")
        else:
            diagnostic_locators[arm] = rec
            if rec_frac > best_diag_frac:
                best_diag_frac = rec_frac
                best_diag_arm = arm

    buildable_passes = bool(best_build_arm is not None and best_build_frac >= 0.50 and best_build_sig)
    locator_passes = bool(best_diag_arm is not None and best_diag_frac >= 0.50)
    if buildable_passes:
        decision = "PHASE2_CONFIRM_BUILDABLE_FIX"
    elif locator_passes:
        decision = "DESIGN_INTEGER_FIX_BEFORE_PHASE2"
    else:
        decision = "STOP_NO_50PCT_LOCATOR"

    return {
        "regime": regime_name,
        "n_docs": len(base_docs),
        "baseline_arm": baseline_arm,
        "floor_arm": floor_arm,
        "baseline_nll": round(base_mean, 6),
        "floor_nll": round(floor_mean, 6),
        "block_minus_hooks_gap": round(gap, 6),
        "diagnostic_locators": diagnostic_locators,
        "buildable_candidates": buildable_candidates,
        "best_diagnostic_locator": best_diag_arm,
        "best_diagnostic_recovery_fraction": round(best_diag_frac, 4) if best_diag_arm else None,
        "best_buildable_candidate": best_build_arm,
        "best_buildable_recovery_fraction": round(best_build_frac, 4) if best_build_arm else None,
        "buildable_passes_50pct_gate": buildable_passes,
        "locator_passes_50pct_gate": locator_passes,
        "next_phase_decision": decision,
    }


def summarize_phase1_diagnosis(
    model_key: str,
    doc_nlls_by_arm: dict[str, list[float]],
) -> dict[str, Any]:
    """Strictly separate unsmoothed vs smoothed regimes and diagnostic locators vs buildable fixes."""
    bf16_64 = doc_nlls_by_arm["BF16"]
    bf16_32 = bf16_64[0::2] if len(bf16_64) >= 8 and len(doc_nlls_by_arm.get("center8_exact", bf16_64)) == len(bf16_64) // 2 else bf16_64

    vs_bf16: dict[str, Any] = {}
    for arm, docs in doc_nlls_by_arm.items():
        if arm == "BF16":
            continue
        ref = bf16_64 if len(docs) == len(bf16_64) else bf16_32
        vs_bf16[arm] = paired_bootstrap_ci(docs, ref)

    out: dict[str, Any] = {"vs_bf16": vs_bf16}

    if "center8_exact" in doc_nlls_by_arm and "hooks_equiv" in doc_nlls_by_arm:
        unsmoothed_cands = [
            a for a in doc_nlls_by_arm
            if a.startswith("c8_")
        ]
        out["unsmoothed_diagnosis"] = _summarize_regime(
            regime_name="unsmoothed_center8",
            baseline_arm="center8_exact",
            floor_arm="hooks_equiv",
            candidate_arms=unsmoothed_cands,
            doc_nlls_by_arm=doc_nlls_by_arm,
            bf16_nlls=bf16_32,
        )
        # Add-one-in reverse direction summary (strictly vs hooks_equiv)
        add_summary = {}
        hk_docs = doc_nlls_by_arm["hooks_equiv"]
        for arm in doc_nlls_by_arm:
            if arm.startswith("add_"):
                ci = paired_bootstrap_ci(doc_nlls_by_arm[arm], hk_docs)
                add_summary[arm] = {
                    "nll_added_vs_hooks": round(ci["mean_diff"], 6),
                    "ci95_vs_hooks": [round(x, 6) for x in ci["ci95"]],
                }
        if add_summary:
            out["add_one_in_vs_hooks"] = add_summary

    if "smooth_center8_exact" in doc_nlls_by_arm and "smooth_hooks_equiv" in doc_nlls_by_arm:
        smoothed_cands = [
            a for a in doc_nlls_by_arm
            if a.startswith("smooth_c8_")
        ]
        out["smoothed_diagnosis"] = _summarize_regime(
            regime_name="smoothed_alpha0.5_center8",
            baseline_arm="smooth_center8_exact",
            floor_arm="smooth_hooks_equiv",
            candidate_arms=smoothed_cands,
            doc_nlls_by_arm=doc_nlls_by_arm,
            bf16_nlls=bf16_64,
        )

    return out


def compute_remaining_weighted_int_arms(
    models: list[str],
    cur_model_idx: int,
    cur_arm_idx: int,
) -> float:
    """Count weighted exact-integer Block arms strictly REMAINING after (cur_model_idx, cur_arm_idx)."""
    rem = 0.0
    for mi in range(cur_model_idx, len(models)):
        arms = QWEN_DIAGNOSE_ARMS if "qwen" in models[mi] else LLAMA_DIAGNOSE_ARMS
        start_ai = (cur_arm_idx + 1) if mi == cur_model_idx else 0
        for ai in range(start_ai, len(arms)):
            if arms[ai].uses_int_dots:
                rem += arms[ai].doc_weight
    return rem


def count_remaining_weight_states(
    models: list[str],
    cur_model_idx: int,
    cur_arm_idx: int,
) -> int:
    """Count NEW (model_idx, is_smoothed) weight states using int dots strictly AFTER (cur_model_idx, cur_arm_idx).

    Each weight state incurs HostWeightCache CPU encoding ONCE, not once per arm.
    """
    cur_arms = QWEN_DIAGNOSE_ARMS if "qwen" in models[cur_model_idx] else LLAMA_DIAGNOSE_ARMS
    seen_states: set[tuple[int, bool]] = {
        (cur_model_idx, cur_arms[ai].smooth_alpha > 0.0)
        for ai in range(cur_arm_idx + 1)
        if cur_arms[ai].uses_int_dots
    }
    future_states: set[tuple[int, bool]] = set()
    for mi in range(cur_model_idx, len(models)):
        arms = QWEN_DIAGNOSE_ARMS if "qwen" in models[mi] else LLAMA_DIAGNOSE_ARMS
        start_ai = (cur_arm_idx + 1) if mi == cur_model_idx else 0
        for ai in range(start_ai, len(arms)):
            if arms[ai].uses_int_dots:
                st = (mi, arms[ai].smooth_alpha > 0.0)
                if st not in seen_states:
                    future_states.add(st)
    return len(future_states)


def project_remaining_runtime(
    *,
    elapsed_now: float,
    steady_arm_s: float,
    est_encode_overhead_s: float,
    rem_weighted_int_arms: float,
    rem_weight_states: int,
) -> float:
    """Project total runtime from steady-state batch speed + one encode overhead per remaining weight state."""
    return (
        elapsed_now
        + steady_arm_s * rem_weighted_int_arms
        + est_encode_overhead_s * rem_weight_states
    )


def run_phase1_diagnose(
    models: list[str],
    *,
    device: str,
    smoke: bool,
    local_files_only: bool,
    max_projected_seconds: float | None,
    batch1_hard_timeout_s: int | None = 360,
    max_steady_batch_s: float | None = None,
    out_path: Path,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    results: dict[str, Any] = {
        "preregistration": "docs/research/EXACT_BLOCK_GAP_ABLATION_PREREGISTRATION.md",
        "phase": "diagnose",
        "smoke": smoke,
        "device": device,
        "host_ram_gib_available_start": host_ram_gib_available(),
        "max_projected_seconds": max_projected_seconds,
        "stage_log": [],
        "models": {},
    }

    for mi, mk in enumerate(models):
        t_m = time.perf_counter()
        if smoke:
            from . import tiny
            fam = "llama" if "llama" in mk else "qwen2"
            model = tiny.model(fam, seed=0).to(device)
            tok = tiny.Tokenizer()
            info = {"model": f"tiny-{fam}", "revision": f"tiny-{fam}-seed0"}
            cal_raw = tiny.documents(n_per_domain=4, chars=120, seed=1)
            seq_len, cal_seq = 24, 24
        else:
            _, _, cal_raw = corpus.verify()
            model, tok, info = eval_7b.load_model(mk, local=local_files_only)
            model.to(device)
            seq_len, cal_seq = 128, 256

        cal_fit_raw, cal_eval_32_raw, cal_eval_64_raw = split_calibration_v1(cal_raw)
        cal_eval_32_docs, cal_eval_32_ids = corpus.openings(tok, cal_eval_32_raw, seq_len)
        cal_eval_64_docs, cal_eval_64_ids = corpus.openings(tok, cal_eval_64_raw, seq_len)
        cal_fit_ids = qat_log8.windows(tok, cal_fit_raw, cal_seq).to(device)
        cal_fit_batches = list(cal_fit_ids.split(4))

        arms = QWEN_DIAGNOSE_ARMS if "qwen" in mk else LLAMA_DIAGNOSE_ARMS
        model_rec: dict[str, Any] = {
            "model_key": mk,
            "model": info["model"],
            "revision": info["revision"],
            "host_ram_gib_available": host_ram_gib_available(),
            "n_cal_fit_docs": len(cal_fit_raw),
            "n_cal_eval_32_docs": len(cal_eval_32_docs),
            "n_cal_eval_64_docs": len(cal_eval_64_docs),
            "cal_fit_ids": [d["id"] for d in cal_fit_raw],
            "cal_eval_32_ids": [d["id"] for d in cal_eval_32_docs],
            "cal_eval_64_ids": [d["id"] for d in cal_eval_64_docs],
            "last_completed_stage": "loaded",
            "timing_guard": None,
            "arm_seconds": {},
            "arm_means": {},
            "arm_doc_nlls": {},
        }
        results["models"][mk] = model_rec

        def save_ckpt(stage: str) -> None:
            model_rec["last_completed_stage"] = stage
            model_rec["elapsed_s"] = round(time.perf_counter() - t_m, 2)
            results["elapsed_s"] = round(time.perf_counter() - t0, 2)
            results["stage_log"].append(f"{mk}:{stage}")
            _atomic_write_json(out_path, results)

        base_state = cb.clone_state(model)
        is_smoothed = False
        # ONE shared cache per weight state (base vs smoothed); cleared on every weight transition!
        int_cache = backend.HostWeightCache(torch.device(device))
        float_w_cache: dict[int, torch.Tensor] = {}

        def ensure_weights(alpha: float) -> None:
            nonlocal is_smoothed
            want = alpha > 0.0
            if want == is_smoothed:
                return
            int_cache.clear()
            float_w_cache.clear()
            cb.restore_state(model, base_state, device)
            if want:
                qat_log8.smooth_channels(model, cal_fit_batches, alpha=alpha)
            is_smoothed = want

        guard_checked = False
        dev_obj = torch.device(device)
        with ExitStack() as model_stack:
            if dev_obj.type == "cpu":
                shared_dots = s.q.kernel()
            else:
                # ONE strict compiled TorchDots reused across ALL arms of this model (no fallback, no re-compile!)
                shared_dots = model_stack.enter_context(strict_device_backend(dev_obj, compile=True))
                model_stack.enter_context(backend.host_rotary(model))

            for ai, arm in enumerate(arms):
                ensure_weights(arm.smooth_alpha)
                eval_ids = cal_eval_64_ids if arm.eval_split == "cal_eval_64" else cal_eval_32_ids
                rem_weighted = compute_remaining_weighted_int_arms(models, mi, ai)
                rem_states = count_remaining_weight_states(models, mi, ai)
                b2_budget = None
                if max_projected_seconds is not None and arm.name == "center8_exact" and not smoke:
                    b2_budget = {
                        "t0_run": t0,
                        "max_projected_seconds": float(max_projected_seconds),
                        "rem_weighted": float(rem_weighted),
                        "rem_weight_states": float(rem_states),
                        "headroom": 1.25,
                    }

                arm_timing: dict[str, Any] = {}
                t_arm = time.perf_counter()
                doc_nlls = eval_arm_doc_nlls(
                    model,
                    eval_ids,
                    arm,
                    device=device,
                    batch_size=4,
                    int_cache=int_cache,
                    float_w_cache=float_w_cache,
                    shared_dots=shared_dots,
                    batch1_hard_timeout_s=(batch1_hard_timeout_s if arm.uses_int_dots and not smoke else None),
                    max_steady_batch_s=max_steady_batch_s,
                    batch2_budget=b2_budget,
                    timing_out=arm_timing,
                    verbose_batches=(arm.uses_int_dots and not smoke),
                )
                dt = time.perf_counter() - t_arm
                mean_nll = float(np.mean(doc_nlls))
                model_rec["arm_seconds"][arm.name] = round(dt, 2)
                model_rec["arm_means"][arm.name] = round(mean_nll, 6)
                model_rec["arm_doc_nlls"][arm.name] = [round(float(x), 6) for x in doc_nlls]
                print(
                    f"[{mk}] {arm.name:26s} ({len(doc_nlls):2d} docs): mean_nll = {mean_nll:.6f} ({dt:.2f}s)",
                    flush=True,
                )
                save_ckpt(f"arm:{arm.name}")

                # Remaining-arms timing guard using steady batches (2 onward) + one encode per remaining weight state
                if arm.name == "center8_exact" and not guard_checked:
                    guard_checked = True
                    elapsed_now = time.perf_counter() - t0
                    steady_arm_s = float(arm_timing.get("projected_steady_arm_s", dt))
                    est_enc_s = float(arm_timing.get("estimated_encode_overhead_s", 0.0))
                    projected_total = project_remaining_runtime(
                        elapsed_now=elapsed_now,
                        steady_arm_s=steady_arm_s,
                        est_encode_overhead_s=est_enc_s,
                        rem_weighted_int_arms=rem_weighted,
                        rem_weight_states=rem_states,
                    )
                    guard_rec = {
                        "first_int_arm": arm.name,
                        "first_int_arm_total_seconds": round(dt, 2),
                        "warmup_batch1_seconds": arm_timing.get("warmup_batch_s"),
                        "steady_batch_mean_seconds": arm_timing.get("steady_batch_mean_s"),
                        "projected_steady_arm_seconds": round(steady_arm_s, 2),
                        "estimated_encode_overhead_seconds": round(est_enc_s, 2),
                        "remaining_weighted_int_arms": round(rem_weighted, 2),
                        "remaining_weight_states": int(rem_states),
                        "elapsed_before_guard_seconds": round(elapsed_now, 2),
                        "projected_total_seconds": round(projected_total, 2),
                        "max_projected_seconds": max_projected_seconds,
                        "passed": True if max_projected_seconds is None else (projected_total <= max_projected_seconds),
                    }
                    model_rec["timing_guard"] = guard_rec
                    save_ckpt("timing_guard")
                    if not guard_rec["passed"]:
                        raise TimingGuardExceeded(
                            f"[{mk}] 1-arm steady timing guard tripped: {guard_rec}"
                        )

        model_rec["summary"] = summarize_phase1_diagnosis(mk, model_rec["arm_doc_nlls"])
        save_ckpt("done")

        int_cache.clear()
        float_w_cache.clear()
        del model, base_state, int_cache, float_w_cache
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    results["elapsed_s"] = round(time.perf_counter() - t0, 2)
    _atomic_write_json(out_path, results)
    return results


EXPECTED_OPTION_A_MODELS = frozenset({"qwen2.5-7b", "llama3.1-8b"})
OPTION_A_HEAD_BF16_TOL = 0.003
OPTION_A_PHASE2_READY_UPPER = 0.020


def summarize_option_a(
    models_out: dict[str, Any],
    *,
    smoke: bool = False,
    expected_models: frozenset[str] = EXPECTED_OPTION_A_MODELS,
    required_n_docs: int = 64,
    head_bf16_tol: float = OPTION_A_HEAD_BF16_TOL,
    phase2_ready_upper: float = OPTION_A_PHASE2_READY_UPPER,
) -> dict[str, Any]:
    """Pre-registered Option A decision rule (post-t140 audit):
      - SMOKE_NON_DECISIONAL        : smoke run (never decisional)
      - INCOMPLETE_NON_DECISIONAL   : missing expected model key or wrong doc count (!= 64)
      - BF16_CHECK_FAILED           : untied check failed or head-only BF16 shift >= 0.003 nats
      - STOP_OPTION_A_REPORT_CURRENT: did not achieve resolved improvement (CI upper < 0) on BOTH models
      - IMPROVED_NOT_READY          : resolved improvement on BOTH, but option_a_vs_bf16 CI upper >= +0.020
                                      on at least one model (keep fresh_v3 locked)
      - ADVANCE_OPTION_A_TO_FRESH_V3: resolved improvement AND option_a_vs_bf16 CI upper < +0.020 on BOTH
    """
    per_model: dict[str, Any] = {}
    all_improved = True
    all_ready = True
    all_bf16_ok = True
    all_n_ok = True

    for mk, mrec in models_out.items():
        docs = mrec["arm_doc_nlls"]
        n_docs = len(docs["baseline_exact"])
        if n_docs != required_n_docs:
            all_n_ok = False
        base_bf16_docs = docs.get("baseline_bf16_check", docs["BF16"])
        ci_opt_vs_base = paired_bootstrap_ci(docs["option_a_head_smooth"], docs["baseline_exact"])
        ci_base_vs_bf16 = paired_bootstrap_ci(docs["baseline_exact"], docs["BF16"])
        ci_opt_vs_bf16 = paired_bootstrap_ci(docs["option_a_head_smooth"], docs["BF16"])
        ci_dec_reround = paired_bootstrap_ci(base_bf16_docs, docs["BF16"])
        ci_head_reround = paired_bootstrap_ci(docs["option_a_bf16_check"], base_bf16_docs)
        lo, hi = ci_opt_vs_base["ci95"]
        status = "IMPROVED" if hi < 0.0 else ("WORSE" if lo > 0.0 else "UNRESOLVED")
        head_bf16_ok = abs(ci_head_reround["mean_diff"]) < head_bf16_tol
        untied_ok = bool(mrec.get("untied_embeddings_verified", False))
        ready_ok = ci_opt_vs_bf16["ci95"][1] < phase2_ready_upper
        per_model[mk] = {
            "n_docs": n_docs,
            "decoder_smooth_alpha": mrec["decoder_smooth_alpha"],
            "head_smooth_alpha": mrec["head_smooth_alpha"],
            "untied_embeddings_verified": untied_ok,
            "decoder_bf16_reround_delta": round(ci_dec_reround["mean_diff"], 6),
            "head_only_bf16_delta": round(ci_head_reround["mean_diff"], 6),
            "head_only_bf16_tol": head_bf16_tol,
            "head_only_bf16_ok": head_bf16_ok,
            "baseline_vs_bf16": round(ci_base_vs_bf16["mean_diff"], 6),
            "baseline_vs_bf16_ci95": [round(x, 6) for x in ci_base_vs_bf16["ci95"]],
            "option_a_vs_bf16": round(ci_opt_vs_bf16["mean_diff"], 6),
            "option_a_vs_bf16_ci95": [round(x, 6) for x in ci_opt_vs_bf16["ci95"]],
            "phase2_ready_ci_upper_lt_0_020": ready_ok,
            "option_a_minus_baseline": round(ci_opt_vs_base["mean_diff"], 6),
            "option_a_minus_baseline_ci95": [round(x, 6) for x in ci_opt_vs_base["ci95"]],
            "status_vs_baseline": status,
        }
        if status != "IMPROVED":
            all_improved = False
        if not ready_ok:
            all_ready = False
        if not (head_bf16_ok and untied_ok):
            all_bf16_ok = False

    exact_keys_ok = set(models_out.keys()) == set(expected_models)
    if smoke:
        decision = "SMOKE_NON_DECISIONAL"
    elif not (exact_keys_ok and all_n_ok):
        decision = "INCOMPLETE_NON_DECISIONAL"
    elif not all_bf16_ok:
        decision = "BF16_CHECK_FAILED"
    elif not all_improved:
        decision = "STOP_OPTION_A_REPORT_CURRENT"
    elif not all_ready:
        decision = "IMPROVED_NOT_READY"
    else:
        decision = "ADVANCE_OPTION_A_TO_FRESH_V3"

    return {
        "per_model": per_model,
        "smoke": smoke,
        "exact_expected_models_present": exact_keys_ok,
        "all_models_have_required_n_docs": all_n_ok,
        "all_models_head_bf16_and_untied_ok": all_bf16_ok,
        "all_models_improved": all_improved,
        "all_models_phase2_ready": all_ready,
        "decision": decision,
    }


def run_option_a_lm_head_smooth(
    models: list[str],
    *,
    device: str,
    smoke: bool,
    local_files_only: bool,
    max_projected_seconds: float | None,
    batch1_hard_timeout_s: int | None = 360,
    max_steady_batch_s: float | None = None,
    out_path: Path,
) -> dict[str, Any]:
    """Option A: extend fixed SmoothQuant (alpha=0.5) to body.norm -> lm_head (0 extra bytes/RTL).

    Fits strictly on cal_fit (cal[0::2]) and scores on ALL 64 odd docs cal_eval_64 (cal[1::2])
    for both models against their matching unchanged baselines (Qwen decoder alpha=0.5,
    Llama decoder alpha=0.0). Never touches fresh_v3.
    """
    t0 = time.perf_counter()
    results: dict[str, Any] = {
        "preregistration": "docs/research/OPTION_A_LM_HEAD_SMOOTH_PREREGISTRATION.md",
        "phase": "option_a",
        "smoke": smoke,
        "device": device,
        "host_ram_gib_available_start": host_ram_gib_available(),
        "max_projected_seconds": max_projected_seconds,
        "stage_log": [],
        "models": {},
    }

    bf16_cfg = AblationConfig("BF16", kind="bf16", eval_split="cal_eval_64")
    c8_cfg = AblationConfig("center8_exact", eval_split="cal_eval_64")

    for mi, mk in enumerate(models):
        t_m = time.perf_counter()
        if smoke:
            from . import tiny
            fam = "llama" if "llama" in mk else "qwen2"
            model = tiny.model(fam, seed=0).to(device)
            model.config.tie_word_embeddings = False
            # Ensure untied storage on tiny test models just like real 7B/8B checkpoints
            with torch.no_grad():
                model.lm_head.weight = torch.nn.Parameter(model.lm_head.weight.detach().clone())
            tok = tiny.Tokenizer()
            info = {"model": f"tiny-{fam}", "revision": f"tiny-{fam}-seed0"}
            cal_raw = tiny.documents(n_per_domain=4, chars=120, seed=1)
            seq_len, cal_seq = 24, 24
        else:
            _, _, cal_raw = corpus.verify()
            model, tok, info = eval_7b.load_model(mk, local=local_files_only)
            model.to(device)
            seq_len, cal_seq = 128, 256

        emb = model.get_input_embeddings()
        head = model.get_output_embeddings()
        tie_flag = bool(getattr(model.config, "tie_word_embeddings", False))
        shared_ptr = bool(emb is not None and head is not None and head.weight.data_ptr() == emb.weight.data_ptr())
        untied_ok = (not tie_flag) and (not shared_ptr)
        if not untied_ok:
            raise RuntimeError(
                f"[{mk}] Option A requires untied embeddings (tie_word_embeddings={tie_flag}, shared_ptr={shared_ptr})"
            )

        dec_alpha = 0.5 if "qwen" in mk else 0.0
        head_alpha = 0.5
        cal_fit_raw, _cal_eval_32_raw, cal_eval_64_raw = split_calibration_v1(cal_raw)
        cal_eval_64_docs, cal_eval_64_ids = corpus.openings(tok, cal_eval_64_raw, seq_len)
        cal_fit_ids = qat_log8.windows(tok, cal_fit_raw, cal_seq).to(device)
        cal_fit_batches = list(cal_fit_ids.split(4))

        model_rec: dict[str, Any] = {
            "model_key": mk,
            "model": info["model"],
            "revision": info["revision"],
            "tie_word_embeddings": tie_flag,
            "shared_embed_head_ptr": shared_ptr,
            "untied_embeddings_verified": untied_ok,
            "decoder_smooth_alpha": dec_alpha,
            "head_smooth_alpha": head_alpha,
            "n_cal_fit_docs": len(cal_fit_raw),
            "n_cal_eval_64_docs": len(cal_eval_64_docs),
            "last_completed_stage": "loaded",
            "timing_guard": None,
            "arm_seconds": {},
            "arm_means": {},
            "arm_doc_nlls": {},
        }
        results["models"][mk] = model_rec

        def save_ckpt(stage: str) -> None:
            model_rec["last_completed_stage"] = stage
            model_rec["elapsed_s"] = round(time.perf_counter() - t_m, 2)
            results["elapsed_s"] = round(time.perf_counter() - t0, 2)
            results["stage_log"].append(f"{mk}:{stage}")
            _atomic_write_json(out_path, results)

        base_state = cb.clone_state(model)
        int_cache = backend.HostWeightCache(torch.device(device))
        dev_obj = torch.device(device)

        with ExitStack() as model_stack:
            if dev_obj.type == "cpu":
                shared_dots = s.q.kernel()
            else:
                shared_dots = model_stack.enter_context(strict_device_backend(dev_obj, compile=True))
                model_stack.enter_context(backend.host_rotary(model))

            # 1. BF16 baseline on cal_eval_64
            t_arm = time.perf_counter()
            bf16_nlls = eval_arm_doc_nlls(model, cal_eval_64_ids, bf16_cfg, device=device, batch_size=4)
            dt = time.perf_counter() - t_arm
            model_rec["arm_seconds"]["BF16"] = round(dt, 2)
            model_rec["arm_means"]["BF16"] = round(float(np.mean(bf16_nlls)), 6)
            model_rec["arm_doc_nlls"]["BF16"] = [round(float(x), 6) for x in bf16_nlls]
            print(f"[{mk}] BF16                       ({len(bf16_nlls):2d} docs): mean_nll = {np.mean(bf16_nlls):.6f} ({dt:.2f}s)", flush=True)
            save_ckpt("arm:BF16")

            # 2. Matching unchanged exact-integer baseline (decoder_alpha only, head_alpha=0.0)
            if dec_alpha > 0.0:
                qat_log8.smooth_channels(model, cal_fit_batches, alpha=dec_alpha)
                # Separate BF16 re-rounding of decoder smoothing from head smoothing (~8s on A40)
                t_arm = time.perf_counter()
                dec_bf16_chk = eval_arm_doc_nlls(model, cal_eval_64_ids, bf16_cfg, device=device, batch_size=4)
                dt = time.perf_counter() - t_arm
                model_rec["arm_seconds"]["baseline_bf16_check"] = round(dt, 2)
                model_rec["arm_means"]["baseline_bf16_check"] = round(float(np.mean(dec_bf16_chk)), 6)
                model_rec["arm_doc_nlls"]["baseline_bf16_check"] = [round(float(x), 6) for x in dec_bf16_chk]
                print(
                    f"[{mk}] baseline_bf16_check        ({len(dec_bf16_chk):2d} docs): mean_nll = {np.mean(dec_bf16_chk):.6f} ({dt:.2f}s)",
                    flush=True,
                )
                save_ckpt("arm:baseline_bf16_check")
            else:
                model_rec["arm_doc_nlls"]["baseline_bf16_check"] = list(model_rec["arm_doc_nlls"]["BF16"])
                model_rec["arm_means"]["baseline_bf16_check"] = model_rec["arm_means"]["BF16"]
            rem_64_arms = float(1 + 2 * (len(models) - 1 - mi))  # remaining 64-doc int arms after baseline_exact
            rem_states = int(1 + 2 * (len(models) - 1 - mi))     # each arm encodes its own weight state cleanly
            b2_budget = None
            if max_projected_seconds is not None and not smoke:
                b2_budget = {
                    "t0_run": t0,
                    "max_projected_seconds": float(max_projected_seconds),
                    "rem_weighted": rem_64_arms,
                    "rem_weight_states": float(rem_states),
                    "headroom": 1.25,
                }
            arm_timing: dict[str, Any] = {}
            t_arm = time.perf_counter()
            base_nlls = eval_arm_doc_nlls(
                model,
                cal_eval_64_ids,
                c8_cfg,
                device=device,
                batch_size=4,
                int_cache=int_cache,
                shared_dots=shared_dots,
                batch1_hard_timeout_s=(batch1_hard_timeout_s if not smoke else None),
                max_steady_batch_s=max_steady_batch_s,
                batch2_budget=b2_budget,
                timing_out=arm_timing,
                verbose_batches=(not smoke),
            )
            dt = time.perf_counter() - t_arm
            model_rec["arm_seconds"]["baseline_exact"] = round(dt, 2)
            model_rec["arm_means"]["baseline_exact"] = round(float(np.mean(base_nlls)), 6)
            model_rec["arm_doc_nlls"]["baseline_exact"] = [round(float(x), 6) for x in base_nlls]
            print(f"[{mk}] baseline_exact             ({len(base_nlls):2d} docs): mean_nll = {np.mean(base_nlls):.6f} ({dt:.2f}s)", flush=True)
            save_ckpt("arm:baseline_exact")

            # Steady-state remaining-arms timing guard
            elapsed_now = time.perf_counter() - t0
            steady_arm_s = float(arm_timing.get("projected_steady_arm_s", dt))
            est_enc_s = float(arm_timing.get("estimated_encode_overhead_s", 0.0))
            projected_total = project_remaining_runtime(
                elapsed_now=elapsed_now,
                steady_arm_s=steady_arm_s,
                est_encode_overhead_s=est_enc_s,
                rem_weighted_int_arms=rem_64_arms,
                rem_weight_states=rem_states,
            )
            guard_rec = {
                "first_int_arm": "baseline_exact",
                "first_int_arm_total_seconds": round(dt, 2),
                "projected_steady_arm_seconds": round(steady_arm_s, 2),
                "estimated_encode_overhead_seconds": round(est_enc_s, 2),
                "remaining_64doc_int_arms": rem_64_arms,
                "remaining_weight_states": rem_states,
                "elapsed_before_guard_seconds": round(elapsed_now, 2),
                "projected_total_seconds": round(projected_total, 2),
                "max_projected_seconds": max_projected_seconds,
                "passed": True if max_projected_seconds is None else (projected_total <= max_projected_seconds),
            }
            model_rec["timing_guard"] = guard_rec
            save_ckpt("timing_guard")
            if not guard_rec["passed"]:
                raise TimingGuardExceeded(f"[{mk}] Option A timing guard tripped: {guard_rec}")

            # 3. Option A: extend SmoothQuant (alpha=0.5) to body.norm -> lm_head (clear cache completely!)
            int_cache.clear()
            qat_log8.smooth_final_head(model, cal_fit_batches, alpha=head_alpha)

            # Live BF16 preservation check on the transformed checkpoint
            t_arm = time.perf_counter()
            bf16_chk = eval_arm_doc_nlls(model, cal_eval_64_ids, bf16_cfg, device=device, batch_size=4)
            dt = time.perf_counter() - t_arm
            model_rec["arm_seconds"]["option_a_bf16_check"] = round(dt, 2)
            model_rec["arm_means"]["option_a_bf16_check"] = round(float(np.mean(bf16_chk)), 6)
            model_rec["arm_doc_nlls"]["option_a_bf16_check"] = [round(float(x), 6) for x in bf16_chk]
            print(f"[{mk}] option_a_bf16_check        ({len(bf16_chk):2d} docs): mean_nll = {np.mean(bf16_chk):.6f} ({dt:.2f}s)", flush=True)
            save_ckpt("arm:option_a_bf16_check")

            t_arm = time.perf_counter()
            opt_nlls = eval_arm_doc_nlls(
                model,
                cal_eval_64_ids,
                c8_cfg,
                device=device,
                batch_size=4,
                int_cache=int_cache,
                shared_dots=shared_dots,
                batch1_hard_timeout_s=(batch1_hard_timeout_s if not smoke else None),
                max_steady_batch_s=max_steady_batch_s,
                verbose_batches=(not smoke),
            )
            dt = time.perf_counter() - t_arm
            model_rec["arm_seconds"]["option_a_head_smooth"] = round(dt, 2)
            model_rec["arm_means"]["option_a_head_smooth"] = round(float(np.mean(opt_nlls)), 6)
            model_rec["arm_doc_nlls"]["option_a_head_smooth"] = [round(float(x), 6) for x in opt_nlls]
            print(f"[{mk}] option_a_head_smooth       ({len(opt_nlls):2d} docs): mean_nll = {np.mean(opt_nlls):.6f} ({dt:.2f}s)", flush=True)
            save_ckpt("arm:option_a_head_smooth")

        save_ckpt("done")
        int_cache.clear()
        del model, base_state, int_cache
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    results["summary"] = summarize_option_a(results["models"], smoke=smoke)
    results["elapsed_s"] = round(time.perf_counter() - t0, 2)
    _atomic_write_json(out_path, results)
    return results


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--phase", choices=("diagnose", "option_a"), default="diagnose")
    p.add_argument("--models", nargs="+", default=["qwen2.5-7b", "llama3.1-8b"])
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    p.add_argument("--download-only", action="store_true", help="Prefetch pinned snapshots and exit.")
    p.add_argument("--probe-dots", action="store_true", help="Run zero-download dot-kernel micro-probe and exit.")
    p.add_argument("--local-files-only", action="store_true")
    p.add_argument("--max-projected-seconds", type=float, default=None)
    p.add_argument("--batch1-hard-timeout-seconds", type=int, default=360)
    p.add_argument("--max-steady-batch-seconds", type=float, default=None)
    p.add_argument("--out", type=Path, default=Path("docs/research/EXACT_BLOCK_GAP_ABLATION.json"))
    p.add_argument("--smoke", action="store_true")
    args = p.parse_args(argv)

    if args.probe_dots:
        run_dots_micro_probe(args.device, out_path=args.out)
        return 0

    if args.download_only:
        for mk in args.models:
            model, _tok, info = eval_7b.load_model(mk, local=False)
            print(f"[prefetch] Verified cached snapshot for {mk} ({info['model']}@{info['revision']})", flush=True)
            del model
            gc.collect()
        return 0

    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.set_float32_matmul_precision("highest")

    try:
        if args.phase == "option_a":
            run_option_a_lm_head_smooth(
                args.models,
                device=args.device,
                smoke=args.smoke,
                local_files_only=args.local_files_only,
                max_projected_seconds=args.max_projected_seconds,
                batch1_hard_timeout_s=args.batch1_hard_timeout_seconds,
                max_steady_batch_s=args.max_steady_batch_seconds,
                out_path=args.out,
            )
        else:
            run_phase1_diagnose(
                args.models,
                device=args.device,
                smoke=args.smoke,
                local_files_only=args.local_files_only,
                max_projected_seconds=args.max_projected_seconds,
                batch1_hard_timeout_s=args.batch1_hard_timeout_seconds,
                max_steady_batch_s=args.max_steady_batch_seconds,
                out_path=args.out,
            )
    except (TimingGuardExceeded, BatchHardTimeout) as exc:
        print(f"TIMING GUARD HALT: {exc}", flush=True)
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
