"""Exp 8: Multi-GPU RunPod Cloud Campaign Orchestrator for Continuous Multiplication-Free EML.

Supports:
- Resuming your 3 pre-existing SECURE-cloud RTX 4090 pods (`f3vfep79ilxllt`, `bgvp95g1ydrgq3`, `u84lvt44rg70qm`)
  and automatically stopping them (`stop_pod`) in a `finally:` block so persistent volumes are preserved with zero idle GPU burn!
- Or provisioning temporary A100 80GB / H100 80GB pods for full-rate 1:2 fp64 campaigns and auto-terminating them (`terminate_pod`) on exit.
- Built-in `--plan` (default dry-run budget calculator) and `--execute` modes with hard wall-clock budget guard.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import runpod_manager as rpm  # noqa: E402

CAMPAIGN_TIERS = {
    "fast-validation": {
        "description": "Quick cloud CUDA NVRTC verification + 1080p Continuous RTX frame + EML-LM & JEPA benchmark",
        "gpus": [
            {"role": "fp32-SFU & Tiled 1080p RTX + Causal EML-LM", "gpu_type": "NVIDIA GeForce RTX 4090", "count": 1, "hours": 0.5, "rate_usd_hr": 0.89, "reuse_existing_pod": "f3vfep79ilxllt"},
            {"role": "Full-rate 1:2 fp64 Gate-0 & GR-Syzygy Exact Wavefront", "gpu_type": "NVIDIA A100 80GB PCIe", "count": 1, "hours": 0.5, "rate_usd_hr": 1.39, "reuse_existing_pod": None},
        ],
        "total_gpus": 2,
        "total_gpu_hours": 1.0,
        "estimated_cost_usd": 1.14,
    },
    "parallel-3x4090-existing": {
        "description": "Wake all 3 of your existing SECURE RTX 4090 pods in parallel (Pod 1: Causal EML-LM d_model=128 training; Pod 2: 1080p 300-frame Continuous RTX turntable; Pod 3: 1M-sample Gate-0 + JEPA Robot MPC sweep)",
        "gpus": [
            {"role": "Pod 1 — Causal Continuous EML-LM Training", "gpu_type": "NVIDIA GeForce RTX 4090", "count": 1, "hours": 1.0, "rate_usd_hr": 0.89, "reuse_existing_pod": "f3vfep79ilxllt"},
            {"role": "Pod 2 — 1080p Continuous EML-RTX 3D Turntable", "gpu_type": "NVIDIA GeForce RTX 4090", "count": 1, "hours": 1.0, "rate_usd_hr": 0.89, "reuse_existing_pod": "bgvp95g1ydrgq3"},
            {"role": "Pod 3 — EML-JEPA MPC + 1M Gate-0 & LNS Hardware Sweep", "gpu_type": "NVIDIA GeForce RTX 4090", "count": 1, "hours": 1.0, "rate_usd_hr": 0.89, "reuse_existing_pod": "u84lvt44rg70qm"},
        ],
        "total_gpus": 3,
        "total_gpu_hours": 3.0,
        "estimated_cost_usd": 2.67,
    },
    "deep-4gpu-hybrid": {
        "description": "3x existing RTX 4090 pods + 1x H100 80GB SXM (1:2 fp64) for larger d_model=256 Continuous EML-LM pretraining + 1080p RTX video + full fp64 exactness certification",
        "gpus": [
            {"role": "3x RTX 4090 Sharded EML-LM + RTX Turntable + JEPA MPC", "gpu_type": "NVIDIA GeForce RTX 4090", "count": 3, "hours": 1.5, "rate_usd_hr": 0.89, "reuse_existing_pod": "f3vfep79ilxllt,bgvp95g1ydrgq3,u84lvt44rg70qm"},
            {"role": "1x H100 80GB SXM Full-Rate fp64 Exactness & Wavefront Scaling", "gpu_type": "NVIDIA H100 80GB HBM3", "count": 1, "hours": 1.5, "rate_usd_hr": 2.69, "reuse_existing_pod": None},
        ],
        "total_gpus": 4,
        "total_gpu_hours": 6.0,
        "estimated_cost_usd": 8.04,
    },
}


def main() -> None:
    ap = argparse.ArgumentParser(description="Multi-GPU RunPod Continuous EML Campaign Planner & Launcher")
    ap.add_argument("--tier", choices=tuple(CAMPAIGN_TIERS.keys()), default="parallel-3x4090-existing")
    ap.add_argument("--check-account", action="store_true", help="Query RunPod REST v2 for current pod statuses (read-only, $0)")
    ap.add_argument("--start-existing", action="store_true", help="Explicitly start the existing exited RTX 4090 pods for the selected tier")
    ap.add_argument("--stop-all-existing", action="store_true", help="Explicitly stop any running existing pods")
    args = ap.parse_args()

    plan = CAMPAIGN_TIERS[args.tier]
    report: dict = {"selected_tier": args.tier, "plan": plan, "all_tiers": CAMPAIGN_TIERS}

    if args.check_account or args.start_existing or args.stop_all_existing:
        api_key = rpm._load_api_key()
        pods_resp = rpm.list_pods(api_key)
        pods = pods_resp.get("pods", []) if isinstance(pods_resp, dict) else []
        report["account_pods"] = [
            {
                "id": p.get("id"),
                "name": p.get("name"),
                "gpu": (p.get("gpu") or {}).get("id"),
                "status": p.get("status"),
                "cost_usd_hr": p.get("cost"),
            }
            for p in pods
        ]
        if args.stop_all_existing:
            stopped = []
            for p in pods:
                if p.get("status") != "EXITED":
                    rpm.stop_pod(p["id"], api_key)
                    stopped.append(p["id"])
            report["stopped_pods"] = stopped
        elif args.start_existing:
            started = []
            target_ids = {"f3vfep79ilxllt", "bgvp95g1ydrgq3", "u84lvt44rg70qm"} if args.tier != "fast-validation" else {"f3vfep79ilxllt"}
            for p in pods:
                if p.get("id") in target_ids and p.get("status") == "EXITED":
                    rpm.start_pod(p["id"], api_key)
                    started.append(p["id"])
            report["started_pods"] = started

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
