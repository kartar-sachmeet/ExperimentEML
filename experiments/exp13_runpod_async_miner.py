"""Exp 13: Async GPU-Producer / Multi-CPU-Verifier Discovery Runner (1h RTX 4090).

Runs batched CUDA complex128 layer enumeration + GPU neural proposals without
blocking on CPU-bound Judge/Arb/Ruler verification. Streams verified identities
to ``identities_stream.jsonl`` and live progress to ``heartbeat.json``.

    .venv/bin/python experiments/exp13_runpod_async_miner.py --duration-s 3600 --device auto --out-dir /outputs
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml.gpu_async_miner import run_async_discovery  # noqa: E402


def main():
    p = argparse.ArgumentParser(description="Exp 13: Async GPU Identity & Mod-2pi Miner")
    p.add_argument("--duration-s", type=float, default=3600.0)
    p.add_argument("--device", default="auto", choices=("auto", "cpu", "cuda"))
    p.add_argument("--workers", type=int, default=0, help="0 = auto (cpus - 2)")
    p.add_argument("--out-dir", default=str(Path(__file__).resolve().parent / "exp13_out"))
    p.add_argument("--no-ruler", action="store_true")
    p.add_argument("--no-neural", action="store_true")
    p.add_argument("--auto-stop-pod", action="store_true",
                   help="Stop RUNPOD_POD_ID via RUNPOD_API_KEY when finished")
    args = p.parse_args()

    try:
        summary = run_async_discovery(
            duration_s=args.duration_s,
            device=args.device,
            workers=args.workers or None,
            out_dir=args.out_dir,
            check_ruler=not args.no_ruler,
            enable_neural=not args.no_neural,
        )
        print(
            f"=== Finished in {summary['elapsed_s']}s | verified={summary['counts']['verified']} "
            f"(Arb108={summary['counts']['arb_passed']}) | mod2pi={len(summary['mod2pi_identities'])} ===",
            flush=True,
        )
    finally:
        if args.auto_stop_pod and os.environ.get("RUNPOD_API_KEY") and os.environ.get("RUNPOD_POD_ID"):
            from scripts.runpod_manager import stop_pod
            pod_id = os.environ["RUNPOD_POD_ID"]
            try:
                stop_pod(pod_id, os.environ["RUNPOD_API_KEY"])
                print(f"Stopped RunPod pod {pod_id}.", flush=True)
            except Exception as exc:
                print(f"Warning: failed to self-stop pod {pod_id}: {exc}", flush=True)


if __name__ == "__main__":
    main()
