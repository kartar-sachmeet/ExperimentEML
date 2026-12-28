"""Audited RunPod launcher for Direction A (Exact-Integer Block Gap Ablation, Phase 1).

Delegates directly to launch_centered_fp8_runpod.py's audited security & billing engine:
  - Dry-run default (--confirm-spend required).
  - Account RUNPOD_API_KEY NEVER sent over SSH (pod-scoped watchdog + selftest).
  - Transient HF_TOKEN deleted immediately after --download-only before offline eval.
  - Pre-launch & post-create hourly price cap, 2-second CUDA_OK preflight, 1-arm timing
    guard (--max-projected-seconds), partial-output scp, and verified termination in finally:.
"""
from __future__ import annotations

import argparse
import shlex
from contextlib import ExitStack
from pathlib import Path
from unittest import mock

from . import launch_centered_fp8_runpod as base

REMOTE_OUT = "/workspace/block_gap_ablation.json"
EXPLICIT_BUNDLE_FILES: tuple[str, ...] = base.EXPLICIT_BUNDLE_FILES + (
    "experiments/eml_lm_scaling/qwen_integer.cc",
    "experiments/eml_lm_scaling/r1_q14_kernel.cpp",
    "experiments/log8_7b_heldout/run_block_gap_ablation.py",
    "experiments/log8_7b_heldout/run_llama_wa_diagnosis.py",
    "experiments/log8_7b_heldout/corpus/fresh_v3.jsonl",
    "experiments/log8_7b_heldout/corpus/manifest_v3.json",
)


def create_upload_bundle(repo_root: Path, out_tar_gz: Path) -> dict[str, int]:
    """Build explicit minimal tar.gz bundle for Direction A."""
    with mock.patch.object(base, "EXPLICIT_BUNDLE_FILES", EXPLICIT_BUNDLE_FILES):
        return base.create_upload_bundle(repo_root, out_tar_gz)


def build_prefetch_command(models: list[str]) -> str:
    cmd = [
        "python3", "-u", "-m", "experiments.log8_7b_heldout.run_block_gap_ablation",
        "--models", *models,
        "--download-only",
    ]
    return " ".join(shlex.quote(c) for c in cmd)


def build_remote_command(models: list[str], max_projected_seconds: int, phase: str = "diagnose") -> str:
    if phase == "wa_diag":
        cmd = [
            "python3", "-u", "-m", "experiments.log8_7b_heldout.run_llama_wa_diagnosis",
            "--models", *models,
            "--device", "cuda",
            "--local-files-only",
            "--max-projected-seconds", str(max_projected_seconds),
            "--out", REMOTE_OUT,
        ]
        return " ".join(shlex.quote(c) for c in cmd)
    cmd = [
        "python3", "-u", "-m", "experiments.log8_7b_heldout.run_block_gap_ablation",
        "--phase", phase,
        "--models", *models,
        "--device", "cuda",
        "--local-files-only",
        "--max-projected-seconds", str(max_projected_seconds),
        "--out", REMOTE_OUT,
    ]
    return " ".join(shlex.quote(c) for c in cmd)


def build_probe_command() -> str:
    return (
        "python3 -u -m experiments.log8_7b_heldout.run_block_gap_ablation "
        f"--probe-dots --device cuda --out {shlex.quote(REMOTE_OUT)}"
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="RunPod REST v2 launcher for Direction A Exact-Integer Block Gap Ablation")
    ap.add_argument("--phase", choices=("diagnose", "option_a", "wa_diag"), default="diagnose")
    ap.add_argument("--probe-dots", action="store_true", help="Run zero-download, zero-HF-token dot-kernel micro-probe (10-min cap).")
    ap.add_argument("--models", nargs="+", default=None)
    ap.add_argument("--gpu-id", default="NVIDIA A40")
    ap.add_argument("--cloud-type", choices=("SECURE", "COMMUNITY"), default="SECURE")
    ap.add_argument("--local-out", type=Path, default=None)
    ap.add_argument("--max-runtime-seconds", type=int, default=None)
    ap.add_argument("--max-hourly-usd", type=float, default=0.60)
    ap.add_argument("--ssh-key", type=Path, default=None)
    ap.add_argument("--confirm-spend", action="store_true")
    args = ap.parse_args(argv)

    if args.models is None:
        args.models = ["llama3.1-8b", "qwen2.5-7b"] if args.phase == "wa_diag" else ["qwen2.5-7b", "llama3.1-8b"]
    if args.max_runtime_seconds is None:
        if args.probe_dots:
            args.max_runtime_seconds = 600
        elif args.phase == "wa_diag":
            args.max_runtime_seconds = 1800
        elif args.phase == "option_a":
            args.max_runtime_seconds = 3600
        else:
            args.max_runtime_seconds = 7200
    if args.local_out is None:
        if args.probe_dots:
            args.local_out = Path("docs/research/EXACT_BLOCK_DOTS_PROBE.json")
        elif args.phase == "wa_diag":
            args.local_out = Path("docs/research/LLAMA_WA_DIAGNOSIS.json")
        elif args.phase == "option_a":
            args.local_out = Path("docs/research/OPTION_A_LM_HEAD_SMOOTH.json")
        else:
            args.local_out = Path("docs/research/EXACT_BLOCK_GAP_ABLATION.json")

    max_proj = int(args.max_runtime_seconds * 0.85)
    fwd_argv = [
        "--models", *args.models,
        "--gpu-id", args.gpu_id,
        "--cloud-type", args.cloud_type,
        "--local-out", str(args.local_out),
        "--max-runtime-seconds", str(args.max_runtime_seconds),
        "--max-hourly-usd", str(args.max_hourly_usd),
    ]
    if args.ssh_key is not None:
        fwd_argv.extend(["--ssh-key", str(args.ssh_key)])
    if args.confirm_spend:
        fwd_argv.append("--confirm-spend")

    with ExitStack() as stack:
        stack.enter_context(mock.patch.object(base, "EXPLICIT_BUNDLE_FILES", EXPLICIT_BUNDLE_FILES))
        stack.enter_context(mock.patch.object(base, "REMOTE_OUT", REMOTE_OUT))
        if args.probe_dots:
            # Zero model download & zero HF token needed for micro-probe!
            stack.enter_context(mock.patch.dict("os.environ", {"HF_TOKEN": "unused_probe_no_download"}, clear=False))
            stack.enter_context(mock.patch.object(base, "build_prefetch_command", lambda _m: "true"))
            stack.enter_context(mock.patch.object(base, "build_pinned_pip_command", lambda: "true"))
            stack.enter_context(mock.patch.object(base, "build_remote_command", lambda _m, _i, _b: build_probe_command()))
        else:
            stack.enter_context(mock.patch.object(base, "build_prefetch_command", build_prefetch_command))
            stack.enter_context(
                mock.patch.object(
                    base,
                    "build_remote_command",
                    lambda models, _inc, _bs: build_remote_command(models, max_proj, phase=args.phase),
                )
            )
        return base.main(fwd_argv)


if __name__ == "__main__":
    raise SystemExit(main())
