#!/usr/bin/env python3
"""Auditable RunPod REST API v2 launcher for the Centered FP8-E4M3 Control.

Uses RunPod REST API v2 (https://api.runpod.io/v2, matching scripts/runpod_manager.py) for
pod lifecycle and public unauthenticated GraphQL (https://api.runpod.io/graphql) for live
pre-launch GPU stock/price verification.

Security, safety & cost controls (per docs/research/CENTERED_FP8_PREREGISTRATION.md §6–§7):
  - Refuses to create any paid pod unless --confirm-spend is explicitly passed.
  - Defaults to SECURE cloud (`--cloud-type SECURE`); `--cloud-type COMMUNITY` requires
    explicit opt-in. Enforces live pre-launch price <= `--max-hourly-usd` (default $3.20/hr)
    and verifies returned `costPerHr` (when populated) <= cap, terminating immediately if over.
  - NEVER transmits the local account `RUNPOD_API_KEY` over SSH or writes it onto the pod.
    The on-pod self-terminate watchdog strictly reads RunPod's container-injected pod-scoped
    `RUNPOD_API_KEY` / `RUNPOD_POD_ID` (from `os.environ` or `/proc/1/environ`) and invokes
    `runpodctl pod delete` / `remove pod` + REST v2 terminate + GraphQL fallback at deadline.
    If the pod-scoped key is absent or fails `--selftest`, stops immediately without falling
    back to the account key.
  - Transient `HF_TOKEN` prefetches pinned snapshots (`--download-only`), then is immediately
    deleted (`rm -f /workspace/.hf_env && unset HF_TOKEN`) before offline evaluation
    (`HF_HUB_OFFLINE=1 --local-files-only`).
  - Defaults to `--skip-gsm8k` (primary fresh_v2 + Step 0 only) with 1.0h (3600s) hard cap.
  - Explicit minimal upload bundle (40 files, ~1.96 MB raw / ~678 KB compressed).
  - Pinned pip versions matching the LOG8_7B_GAPS_QWEN.json run (`torch` constrained).
  - Pulls checkpointed JSON via `scp` even on failure and guarantees verified pod termination
    in `finally:`.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import shlex
import subprocess
import tarfile
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

RUNPOD_GQL_PUBLIC = "https://api.runpod.io/graphql"
RUNPOD_REST_V2 = "https://api.runpod.io/v2"
DEFAULT_GPU_ID = "NVIDIA H100 80GB HBM3"
ALLOWED_GPU_IDS = (
    "NVIDIA H100 80GB HBM3",
    "NVIDIA H100 PCIe",
    "NVIDIA H100 NVL",
    "NVIDIA A100-SXM4-80GB",
    "NVIDIA A100 80GB PCIe",
    "NVIDIA A40",
    "NVIDIA L40S",
)
DEFAULT_MAX_HOURLY_USD = 3.20
ABSOLUTE_MAX_HOURLY_USD = 5.00
DEFAULT_MAX_RUNTIME_NLL_ONLY_S = 3600  # 1.0h hard cap for --skip-gsm8k
MAX_RUNTIME_HARD_CAP_S = 7200          # 2.0h absolute cap
DEFAULT_IMAGE = "runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04"
REMOTE_OUT = "/workspace/centered_fp8_control.json"

# Exact package pins matching the H100 run that produced docs/research/LOG8_7B_GAPS_QWEN.json
PINNED_PIP_PACKAGES: tuple[str, ...] = (
    "transformers==4.57.3",
    "accelerate==1.1.1",
    "scipy==1.14.1",
    "safetensors==0.4.5",
    "huggingface-hub>=0.34.0,<1.0",
    "sentencepiece==0.2.0",
    "protobuf==5.29.2",
)

# Explicit minimal upload file list (all transitive imports + ROMs + frozen v1/v2 corpus).
EXPLICIT_BUNDLE_FILES: tuple[str, ...] = (
    "experiments/log8_7b_heldout/__init__.py",
    "experiments/log8_7b_heldout/backend.py",
    "experiments/log8_7b_heldout/compare_baselines.py",
    "experiments/log8_7b_heldout/corpus.py",
    "experiments/log8_7b_heldout/eval_7b.py",
    "experiments/log8_7b_heldout/gate.py",
    "experiments/log8_7b_heldout/qat_log8.py",
    "experiments/log8_7b_heldout/run_centered_fp8_control.py",
    "experiments/log8_7b_heldout/run_gaps_gpu.py",
    "experiments/log8_7b_heldout/selective_k2.py",
    "experiments/log8_7b_heldout/tiny.py",
    "experiments/log8_7b_heldout/corpus/manifest.json",
    "experiments/log8_7b_heldout/corpus/manifest_v2.json",
    "experiments/log8_7b_heldout/corpus/heldout_v1.jsonl",
    "experiments/log8_7b_heldout/corpus/calibration_v1.jsonl",
    "experiments/log8_7b_heldout/corpus/fresh_v2.jsonl",
    "experiments/log8_7b_heldout/corpus/gsm8k_300_v2.jsonl",
    "experiments/log8_7b_heldout/corpus/gsm8k_diag_25.jsonl",
    "experiments/eml_lm_scaling/__init__.py",
    "experiments/eml_lm_scaling/deepseek_r1.py",
    "experiments/eml_lm_scaling/qwen_compact.py",
    "experiments/eml_lm_scaling/qwen_equivalence.py",
    "experiments/eml_lm_scaling/qwen_integer.py",
    "experiments/eml_lm_scaling/qwen_prepacked.py",
    "experiments/eml_lm_scaling/qwen_prepacked_format.py",
    "experiments/eml_lm_scaling/qwen_sequences.py",
    "experiments/eml_lm_scaling/r1_full_block_log8.py",
    "experiments/eml_lm_scaling/r1_log_expanded.py",
    "experiments/eml_lm_scaling/r1_log_quality.py",
    "experiments/eml_lm_scaling/r1_q14_kernel.cpp",
    "experiments/eml_lm_scaling/r1_q14_model.py",
    "experiments/eml_lm_scaling/r1_q14_multi_model.py",
    "experiments/eml_lm_scaling/r1_q14_report.py",
    "hardware/qwen_hbm/exp36.hex",
    "hardware/qwen_fixed/exp.hex",
    "hardware/qwen_fixed/log.hex",
    "hardware/r1_local/accuracy.py",
    "hardware/r1_training/bench.py",
    "hardware/r1_training/kernel.cpp",
    "hardware/r2_tile/system_energy.py",
)


def create_upload_bundle(repo_root: Path, dest_tar_gz: Path) -> dict[str, Any]:
    """Pack EXPLICIT_BUNDLE_FILES into dest_tar_gz and return exact size/count stats."""
    dest_tar_gz.parent.mkdir(parents=True, exist_ok=True)
    missing = [rel for rel in EXPLICIT_BUNDLE_FILES if not (repo_root / rel).is_file()]
    if missing:
        raise FileNotFoundError(f"Missing required bundle files: {missing}")
    raw_bytes = 0
    with tarfile.open(dest_tar_gz, "w:gz") as tf:
        for rel in EXPLICIT_BUNDLE_FILES:
            full = repo_root / rel
            raw_bytes += full.stat().st_size
            tf.add(full, arcname=rel)
    return {
        "file_count": len(EXPLICIT_BUNDLE_FILES),
        "raw_bytes": raw_bytes,
        "gz_bytes": dest_tar_gz.stat().st_size,
        "bundle_path": str(dest_tar_gz),
    }


def create_upload_bundle_bytes(repo_root: Path) -> tuple[bytes, dict[str, Any]]:
    """Build EXPLICIT_BUNDLE_FILES tar.gz directly in memory (zero /tmp or /home writes)."""
    missing = [rel for rel in EXPLICIT_BUNDLE_FILES if not (repo_root / rel).is_file()]
    if missing:
        raise FileNotFoundError(f"Missing required bundle files: {missing}")
    buf = io.BytesIO()
    raw_bytes = 0
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        for rel in EXPLICIT_BUNDLE_FILES:
            full = repo_root / rel
            raw_bytes += full.stat().st_size
            tf.add(full, arcname=rel)
    data = buf.getvalue()
    return data, {
        "file_count": len(EXPLICIT_BUNDLE_FILES),
        "raw_bytes": raw_bytes,
        "gz_bytes": len(data),
    }


def watchdog_script_source() -> str:
    """Container-safe self-terminate watchdog using ONLY RunPod's pod-scoped environment.

    NEVER reads an account key file. Reads `RUNPOD_API_KEY` and `RUNPOD_POD_ID` strictly
    from `os.environ` or `/proc/1/environ` (where RunPod injects the pod-scoped credentials).
    At deadline, invokes `runpodctl pod delete` / `runpodctl remove pod`, then REST v2
    `POST /v2/pods/{id}/action {"action": "terminate"}`, then GraphQL `podTerminate`
    using strictly the pod-scoped key. Fails closed in `--selftest` if pod-scoped credentials
    are missing or cannot authenticate this pod.
    """
    return '''#!/usr/bin/env python3
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request

RUNPOD_GQL = "https://api.runpod.io/graphql"
RUNPOD_REST_V2 = "https://api.runpod.io/v2"


def read_pid1_env(proc_env_path: str = "/proc/1/environ") -> dict:
    env = dict(os.environ)
    if env.get("RUNPOD_API_KEY") and env.get("RUNPOD_POD_ID"):
        return env
    try:
        with open(proc_env_path, "rb") as fh:
            raw = fh.read()
        for entry in raw.split(b"\\x00"):
            if b"=" in entry:
                k, v = entry.decode("utf-8", errors="replace").split("=", 1)
                if k and k not in env:
                    env[k] = v
    except OSError:
        pass
    return env


def rest_v2(method: str, path: str, api_key: str, body=None, timeout: int = 20):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Authorization": f"Bearer {api_key}", "User-Agent": "runpod-python/1.7"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(f"{RUNPOD_REST_V2}{path}", data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
        return json.loads(raw) if raw.strip() else {"status": resp.status}


def gql(api_key: str, query: str, variables: dict, timeout: int = 20) -> dict:
    body = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        f"{RUNPOD_GQL}?api_key={api_key}",
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "runpod-python/1.7",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    return data["data"]


def load_pod_scoped_creds(expected_pod_id: str, proc_env_path: str = "/proc/1/environ") -> tuple[str, str]:
    env = read_pid1_env(proc_env_path)
    pod_key = env.get("RUNPOD_API_KEY", "").strip()
    pod_id = env.get("RUNPOD_POD_ID", "").strip()
    if not pod_key:
        raise RuntimeError(
            "Pod-scoped RUNPOD_API_KEY is missing from environment and /proc/1/environ; "
            "refusing to run without pod-scoped self-terminate (never falls back to account key)."
        )
    if pod_id and pod_id != expected_pod_id:
        raise RuntimeError(f"RUNPOD_POD_ID mismatch: env={pod_id} != expected={expected_pod_id}")
    return pod_key, (pod_id or expected_pod_id)


def self_terminate_pod(pod_key: str, pod_id: str) -> bool:
    env = dict(os.environ)
    env["RUNPOD_API_KEY"] = pod_key
    env["RUNPOD_POD_ID"] = pod_id
    ctl = shutil.which("runpodctl")
    if ctl:
        for cmd in ([ctl, "pod", "delete", pod_id], [ctl, "remove", "pod", pod_id]):
            try:
                res = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=30)
                if res.returncode == 0:
                    return True
            except Exception:
                pass
    for attempt in range(1, 6):
        try:
            rest_v2("POST", f"/pods/{pod_id}/action", pod_key, {"action": "terminate"})
            return True
        except Exception:
            pass
        try:
            gql(pod_key, "mutation($id: String!) { podTerminate(input: { podId: $id }) }", {"id": pod_id})
            return True
        except Exception as exc:
            sys.stderr.write(f"[watchdog] podTerminate attempt {attempt} failed: {exc}\\n")
            sys.stderr.flush()
            time.sleep(3.0 * attempt)
    return False


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    mode = args[0]
    expected_pod_id = args[1]
    proc_env_path = os.environ.get("WATCHDOG_PROC1_ENV", "/proc/1/environ")
    pod_key, pod_id = load_pod_scoped_creds(expected_pod_id, proc_env_path)

    if mode == "--selftest":
        ctl = shutil.which("runpodctl")
        verified_via = None
        pod_obj = None
        # Try REST v2 first, then GraphQL, then runpodctl
        try:
            pod_obj = rest_v2("GET", f"/pods/{pod_id}", pod_key)
            if isinstance(pod_obj, dict) and pod_obj.get("id") == pod_id:
                verified_via = "rest_v2"
        except Exception:
            pass
        if verified_via is None:
            try:
                res = gql(
                    pod_key,
                    "query($id: String!) { pod(input: { podId: $id }) { id desiredStatus costPerHr } }",
                    {"id": pod_id},
                )
                pod_obj = res.get("pod") or {}
                if pod_obj.get("id") == pod_id:
                    verified_via = "graphql"
            except Exception:
                pass
        if verified_via is None and ctl:
            env = dict(os.environ)
            env["RUNPOD_API_KEY"] = pod_key
            env["RUNPOD_POD_ID"] = pod_id
            for cmd in ([ctl, "get", "pod", pod_id], [ctl, "pod", "get", pod_id]):
                try:
                    r = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=20)
                    if r.returncode == 0 and pod_id in (r.stdout or ""):
                        verified_via = "runpodctl"
                        pod_obj = {"id": pod_id}
                        break
                except Exception:
                    pass
        if verified_via is None:
            raise RuntimeError(f"Pod-scoped selftest failed: could not verify pod {pod_id} via REST v2, GraphQL, or runpodctl.")
        print(json.dumps({
            "selftest": "OK",
            "verified_via": verified_via,
            "pod_scoped_key_present": True,
            "runpodctl": ctl,
            "pod": pod_obj,
        }), flush=True)
        return 0

    if mode == "--arm":
        timeout_s = float(args[2])
        pid_file = args[3]
        deadline = time.time() + timeout_s
        with open(pid_file, "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"pid": os.getpid(), "pod_id": pod_id, "deadline_epoch": deadline}) + "\\n")
        while True:
            rem = deadline - time.time()
            if rem <= 0:
                break
            time.sleep(min(rem, 15.0))
        return 0 if self_terminate_pod(pod_key, pod_id) else 2

    raise ValueError(f"Unknown mode: {mode}")


if __name__ == "__main__":
    raise SystemExit(main())
'''


def _public_gql(query: str, variables: dict[str, Any] | None = None, timeout: int = 30) -> dict[str, Any]:
    """Unauthenticated public RunPod GraphQL query (live GPU stock & prices only)."""
    body = json.dumps({"query": query, "variables": variables or {}}).encode("utf-8")
    req = urllib.request.Request(
        RUNPOD_GQL_PUBLIC,
        data=body,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "runpod-python/1.7",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"RunPod GraphQL error: {data['errors']}")
    return data["data"]


def _rest_v2(method: str, path: str, api_key: str, body: dict[str, Any] | None = None, timeout: int = 30) -> Any:
    """Authenticated RunPod REST API v2 request (matches scripts/runpod_manager.py)."""
    url = f"{RUNPOD_REST_V2}{path}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {
        "Authorization": f"Bearer {api_key}",
        "User-Agent": "runpod-python/1.7",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return json.loads(raw) if raw.strip() else {"status": resp.status}
    except urllib.error.HTTPError as exc:
        msg = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"RunPod REST v2 {method} {path} HTTP {exc.code}: {msg}") from None


def list_pods(api_key: str) -> list[dict[str, Any]]:
    data = _rest_v2("GET", "/pods", api_key)
    if isinstance(data, dict) and "pods" in data:
        return list(data["pods"])
    return list(data) if isinstance(data, list) else []


def get_pod(api_key: str, pod_id: str) -> dict[str, Any]:
    return dict(_rest_v2("GET", f"/pods/{pod_id}", api_key))


def create_pod_v2(
    api_key: str,
    *,
    name: str,
    gpu_id: str,
    cloud_type: str,
    image: str,
    public_ssh_key: str = "",
    disk_gb: int = 120,
    volume_gb: int = 20,
) -> dict[str, Any]:
    env_map: dict[str, str] = {"OUT_DIR": "/outputs"}
    if public_ssh_key:
        env_map["PUBLIC_KEY"] = public_ssh_key.strip()
    payload: dict[str, Any] = {
        "name": name,
        "image": image,
        "gpu": {"id": gpu_id, "count": 1},
        "disk": disk_gb,
        "mounts": {"persistent": {"path": "/outputs", "size": volume_gb}},
        "ports": ["22/tcp"],
        "env": env_map,
        "cloud": cloud_type,
    }
    return dict(_rest_v2("POST", "/pods", api_key, payload))


def extract_ssh_endpoint(pod: dict[str, Any]) -> tuple[str | None, int | None, str]:
    ssh = pod.get("ssh") or {}
    direct = ssh.get("direct")
    if isinstance(direct, dict) and direct.get("host") and direct.get("port"):
        return str(direct["host"]), int(direct["port"]), str(direct.get("username") or "root")
    # Also support runtime.ports format if returned
    ports = (pod.get("runtime") or {}).get("ports") or []
    for p in ports:
        if p.get("privatePort") == 22 and p.get("isIpPublic") and p.get("ip") and p.get("publicPort"):
            return str(p["ip"]), int(p["publicPort"]), "root"
    return None, None, "root"


def select_cloud_price_under_cap(gpu_info: dict[str, Any], cloud_type: str, max_hourly_usd: float) -> float:
    """Validate selected cloudType (SECURE or COMMUNITY) stock and price <= max_hourly_usd."""
    is_sec = cloud_type == "SECURE"
    avail_key = "secureCloud" if is_sec else "communityCloud"
    price_key = "securePrice" if is_sec else "communityPrice"
    if not gpu_info.get(avail_key, True):
        raise RuntimeError(f"GPU {gpu_info.get('id')} is not available on {cloud_type} cloud; stopping.")
    base_p = gpu_info.get(price_key)
    lp = (gpu_info.get("lowestPrice") or {}).get("uninterruptablePrice")
    stock = (gpu_info.get("lowestPrice") or {}).get("stockStatus")
    if base_p is None or float(base_p) <= 0.0:
        raise RuntimeError(f"GPU {gpu_info.get('id')} has no {cloud_type} cloud price; stopping.")
    price = float(lp) if (lp is not None and float(lp) > 0.0) else float(base_p)
    if price > max_hourly_usd:
        raise RuntimeError(
            f"GPU {gpu_info.get('id')} {cloud_type} price ${price:.2f}/hr exceeds cap ${max_hourly_usd:.2f}/hr; stopping."
        )
    if lp is None or stock is None or str(stock).lower() in ("none", "out", "unavailable", ""):
        raise RuntimeError(
            f"GPU {gpu_info.get('id')} {cloud_type} cloud has no available on-demand stock (lowestPrice={lp}, stock={stock}); stopping."
        )
    return price


def select_secure_price_under_cap(gpu_info: dict[str, Any], max_hourly_usd: float) -> float:
    """Strictly SECURE cloud helper."""
    return select_cloud_price_under_cap(gpu_info, "SECURE", max_hourly_usd)


def verify_created_cost_under_cap(pod_obj: dict[str, Any], max_hourly_usd: float, *, allow_null: bool = False) -> float | None:
    """Enforce hard post-creation cost check (REST v2 `cost` or GraphQL `costPerHr`)."""
    raw = pod_obj.get("costPerHr")
    if raw is None:
        raw = pod_obj.get("cost")
    if raw is None:
        if allow_null:
            return None
        raise RuntimeError(f"Pod {pod_obj.get('id')} returned missing cost/costPerHr; terminating immediately.")
    actual = float(raw)
    if actual <= 0.0 or actual > max_hourly_usd:
        raise RuntimeError(
            f"Pod {pod_obj.get('id')} allocated at ${actual:.2f}/hr > cap ${max_hourly_usd:.2f}/hr; "
            f"terminating immediately."
        )
    return actual


def terminate_pod_verified(api_key: str, pod_id: str, retries: int = 5) -> None:
    """Terminate pod_id via REST v2 with retries and verify it disappears from active pods."""
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            _rest_v2("POST", f"/pods/{pod_id}/action", api_key, {"action": "terminate"})
            time.sleep(3)
            active = [p for p in list_pods(api_key) if p.get("id") == pod_id and str(p.get("status", "")).upper() != "TERMINATED"]
            if not active:
                print(f"[teardown] Verified pod {pod_id} terminated (0 matching active pods).", flush=True)
                return
        except Exception as exc:
            last_err = exc
            print(f"[teardown] Attempt {attempt}/{retries} failed: {exc}", flush=True)
            time.sleep(3 * attempt)
    raise RuntimeError(f"CRITICAL: Failed to verify termination of pod {pod_id}: {last_err}")


def build_prefetch_command(models: list[str]) -> str:
    cmd = [
        "python3", "-u", "-m", "experiments.log8_7b_heldout.run_centered_fp8_control",
        "--models", *models,
        "--download-only",
    ]
    return " ".join(shlex.quote(c) for c in cmd)


def build_remote_command(models: list[str], include_gsm8k: bool, gsm8k_batch: int) -> str:
    cmd = [
        "python3", "-u", "-m", "experiments.log8_7b_heldout.run_centered_fp8_control",
        "--models", *models,
        "--device", "cuda",
        "--gsm8k-batch", str(gsm8k_batch),
        "--local-files-only",
        "--out", REMOTE_OUT,
    ]
    if not include_gsm8k:
        cmd.append("--skip-gsm8k")
    return " ".join(shlex.quote(c) for c in cmd)


def build_pinned_pip_command() -> str:
    pkgs = " ".join(shlex.quote(p) for p in PINNED_PIP_PACKAGES)
    return (
        "python3 -c 'import torch; print(\"torch==\" + torch.__version__.split(\"+\")[0])' > /tmp/torch_pin.txt; "
        "pip uninstall -y -q torchvision torchaudio || true; "
        f"pip install -q --no-input -c /tmp/torch_pin.txt {pkgs}"
    )


def validate_plan(args: argparse.Namespace) -> dict[str, Any]:
    if args.gpu_id not in ALLOWED_GPU_IDS:
        raise ValueError(f"--gpu-id {args.gpu_id!r} not in allowed list {ALLOWED_GPU_IDS}")
    if args.max_runtime_seconds > MAX_RUNTIME_HARD_CAP_S:
        raise ValueError(
            f"--max-runtime-seconds {args.max_runtime_seconds} exceeds hard cap {MAX_RUNTIME_HARD_CAP_S}"
        )
    if args.max_hourly_usd > ABSOLUTE_MAX_HOURLY_USD:
        raise ValueError(
            f"--max-hourly-usd {args.max_hourly_usd} exceeds absolute cap {ABSOLUTE_MAX_HOURLY_USD}"
        )
    return {
        "api_mode": "runpod_rest_v2",
        "cloud_type": args.cloud_type,
        "community_cloud_allowed": args.cloud_type == "COMMUNITY",
        "gpu_id": args.gpu_id,
        "max_hourly_usd": args.max_hourly_usd,
        "max_runtime_seconds": args.max_runtime_seconds,
        "account_key_sent_to_pod": False,
        "on_pod_self_terminate": "pod_scoped_runpod_api_key_and_runpodctl_with_selftest",
        "hf_token_deleted_before_eval": True,
        "estimated_max_usd": round(args.max_hourly_usd * (args.max_runtime_seconds / 3600.0), 2),
        "models": list(args.models),
        "include_gsm8k": bool(args.include_gsm8k),
        "skip_gsm8k": not bool(args.include_gsm8k),
        "gsm8k_batch": int(args.gsm8k_batch),
        "pinned_pip_packages": list(PINNED_PIP_PACKAGES),
        "bundle_file_count": len(EXPLICIT_BUNDLE_FILES),
        "prefetch_cmd": build_prefetch_command(args.models),
        "remote_cmd": build_remote_command(args.models, args.include_gsm8k, args.gsm8k_batch),
        "local_out": str(args.local_out),
        "confirm_spend": bool(args.confirm_spend),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="RunPod REST v2 launcher for Centered FP8-E4M3 Control")
    ap.add_argument("--models", nargs="+", default=["qwen2.5-7b", "llama3.1-8b"])
    ap.add_argument("--gpu-id", default=DEFAULT_GPU_ID)
    ap.add_argument("--cloud-type", choices=("SECURE", "COMMUNITY"), default="SECURE")
    ap.add_argument(
        "--include-gsm8k",
        action="store_true",
        help="Also run secondary gsm8k_300_v2 after both models finish fresh_v2 (default: --skip-gsm8k).",
    )
    ap.add_argument("--gsm8k-batch", type=int, default=16)
    ap.add_argument("--local-out", type=Path, default=Path("docs/research/CENTERED_FP8_CONTROL.json"))
    ap.add_argument("--max-runtime-seconds", type=int, default=None)
    ap.add_argument("--max-hourly-usd", type=float, default=DEFAULT_MAX_HOURLY_USD)
    ap.add_argument("--ssh-key", type=Path, default=None, help="Private SSH key path (auto-detects ~/.ssh/id_ed25519_runpod)")
    ap.add_argument("--confirm-spend", action="store_true", help="Explicitly authorize paid pod creation")
    args = ap.parse_args(argv)

    if args.max_runtime_seconds is None:
        args.max_runtime_seconds = MAX_RUNTIME_HARD_CAP_S if args.include_gsm8k else DEFAULT_MAX_RUNTIME_NLL_ONLY_S

    plan = validate_plan(args)
    print(json.dumps(plan, indent=2), flush=True)

    if not args.confirm_spend:
        print("DRY RUN ONLY: pass --confirm-spend after explicit founder approval to launch.", flush=True)
        return 0

    api_key = os.environ.get("RUNPOD_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("RUNPOD_API_KEY is not set locally (never transmitted to the pod).")
    hf_token = os.environ.get("HF_TOKEN", "").strip()
    if not hf_token:
        raise RuntimeError("HF_TOKEN is not set (use a read-only/OAuth HF token; deleted on pod right after model download).")

    # Build explicit minimal bundle in memory BEFORE creating any paid pod
    repo_root = Path(__file__).resolve().parents[2]
    bundle_bytes, bundle_stats = create_upload_bundle_bytes(repo_root)
    print(f"[preflight] Minimal upload bundle ready: {bundle_stats}", flush=True)

    # Check live price & stock via public unauthenticated GraphQL before spending
    is_sec = args.cloud_type == "SECURE"
    gpu_q = _public_gql(
        """query($gid: String!, $sec: Boolean!) { gpuTypes(input: { id: $gid }) {
            id displayName securePrice communityPrice secureCloud communityCloud
            lowestPrice(input: { gpuCount: 1, secureCloud: $sec }) { uninterruptablePrice stockStatus }
        } }""",
        {"gid": args.gpu_id, "sec": is_sec},
    )
    gpus = gpu_q.get("gpuTypes") or []
    if not gpus:
        raise RuntimeError(f"GPU {args.gpu_id!r} unavailable on RunPod; stopping.")
    expected_price = select_cloud_price_under_cap(gpus[0], args.cloud_type, args.max_hourly_usd)
    print(
        f"[preflight] Verified {args.cloud_type} cloud {args.gpu_id} at ~${expected_price:.2f}/hr <= ${args.max_hourly_usd:.2f}/hr",
        flush=True,
    )

    pod_id: str | None = None
    pod_name = f"eml-centered-fp8-{int(time.time())}"
    t_start = time.monotonic()

    ssh_key = args.ssh_key
    if ssh_key is None:
        default_k = Path.home() / ".ssh" / "id_ed25519_runpod"
        if default_k.is_file():
            ssh_key = default_k
    pub_key_str = ""
    if ssh_key is not None:
        pub_path = ssh_key.with_suffix(ssh_key.suffix + ".pub")
        if pub_path.is_file():
            pub_key_str = pub_path.read_text().strip()

    try:
        try:
            created_pod = create_pod_v2(
                api_key,
                name=pod_name,
                gpu_id=args.gpu_id,
                cloud_type=args.cloud_type,
                image=DEFAULT_IMAGE,
                public_ssh_key=pub_key_str,
                disk_gb=120,
                volume_gb=20,
            )
            pod_id = created_pod["id"]
        except Exception:
            for p in list_pods(api_key):
                if p.get("name") == pod_name:
                    pod_id = p["id"]
                    break
            raise

        actual_cost = verify_created_cost_under_cap(created_pod, args.max_hourly_usd, allow_null=True)
        print(
            f"[launch] Created {args.cloud_type} pod {pod_id} ({pod_name}) "
            f"(costPerHr={actual_cost if actual_cost is not None else 'pending'})",
            flush=True,
        )

        # Wait for direct SSH endpoint and verify costPerHr once populated
        host, port, user = None, None, "root"
        while time.monotonic() - t_start < 600:
            info = get_pod(api_key, pod_id)
            checked_cost = verify_created_cost_under_cap(info, args.max_hourly_usd, allow_null=True)
            if checked_cost is not None and actual_cost is None:
                actual_cost = checked_cost
                print(f"[launch] Verified live pod {pod_id} costPerHr=${actual_cost:.2f}/hr <= ${args.max_hourly_usd:.2f}/hr", flush=True)
            host, port, user = extract_ssh_endpoint(info)
            if host and port:
                break
            time.sleep(5)
        if not host or not port:
            raise TimeoutError(f"Pod {pod_id} did not expose direct SSH within 600s.")

        ssh_opts = [
            "-o", "StrictHostKeyChecking=accept-new",
            "-o", "BatchMode=yes",
            "-o", "ConnectTimeout=15",
            "-o", "ServerAliveInterval=30",
            "-o", "ServerAliveCountMax=6",
            "-p", str(port),
        ]
        scp_opts = [
            "-o", "StrictHostKeyChecking=accept-new",
            "-o", "BatchMode=yes",
            "-o", "ConnectTimeout=15",
            "-P", str(port),
        ]
        if ssh_key is not None:
            ssh_opts = ["-i", str(ssh_key), *ssh_opts]
            scp_opts = ["-i", str(ssh_key), *scp_opts]
        target = f"{user}@{host}"

        # Wait for sshd to accept logins
        ssh_ready = False
        for _ in range(24):
            probe = subprocess.run(["ssh", *ssh_opts, target, "mkdir -p /workspace/repo"], check=False)
            if probe.returncode == 0:
                ssh_ready = True
                break
            time.sleep(5)
        if not ssh_ready:
            raise TimeoutError(f"SSH login to {target}:{port} did not succeed within 120s.")

        # 2-second CUDA sanity preflight BEFORE pip install / 30 GB model download (catches Error 802 hosts immediately!)
        cuda_chk = subprocess.run(
            [
                "ssh", *ssh_opts, target,
                "python3 -c 'import torch; assert torch.cuda.is_available() and torch.cuda.device_count() >= 1; "
                "x = torch.ones(4, device=\"cuda\"); print(\"CUDA_OK\", torch.cuda.get_device_name(0), x.sum().item())'",
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=60,
        )
        print(f"[preflight] Remote GPU verified: {cuda_chk.stdout.strip()}", flush=True)

        # SECURITY: NEVER send account RUNPOD_API_KEY to the pod!
        subprocess.run(
            ["ssh", *ssh_opts, target, "umask 077 && cat > /workspace/.watchdog.py && chmod 700 /workspace/.watchdog.py"],
            input=watchdog_script_source(),
            text=True,
            check=True,
        )
        selftest_res = subprocess.run(
            ["ssh", *ssh_opts, target, f"python3 /workspace/.watchdog.py --selftest {shlex.quote(pod_id)}"],
            capture_output=True,
            text=True,
            check=True,
        )
        print(f"[watchdog] Pod-scoped self-terminate selftest PASSED: {selftest_res.stdout.strip()}", flush=True)

        arm_cmd = (
            f"nohup python3 /workspace/.watchdog.py --arm {shlex.quote(pod_id)} "
            f"{int(args.max_runtime_seconds)} /workspace/.watchdog.pid >/workspace/.watchdog.log 2>&1 </dev/null & "
            f"sleep 1; test -s /workspace/.watchdog.pid && "
            f"WPID=$(python3 -c 'import json; print(json.load(open(\"/workspace/.watchdog.pid\"))[\"pid\"])') && "
            f"kill -0 \"$WPID\" && cat /workspace/.watchdog.pid"
        )
        arm_res = subprocess.run(["ssh", *ssh_opts, target, arm_cmd], capture_output=True, text=True, check=True)
        print(f"[watchdog] Armed and verified live on pod: {arm_res.stdout.strip()}", flush=True)

        # Upload minimal code+corpus bundle (~678 KB compressed)
        subprocess.run(
            ["ssh", *ssh_opts, target, "tar -xzf - -C /workspace/repo"],
            input=bundle_bytes,
            check=True,
        )

        # Write transient HF_TOKEN, prefetch models, DELETE token immediately, then eval OFFLINE!
        subprocess.run(
            ["ssh", *ssh_opts, target, "umask 077 && cat > /workspace/.hf_env"],
            input=f"export HF_TOKEN={shlex.quote(hf_token)}\n",
            text=True,
            check=True,
        )

        rem = max(60, int(args.max_runtime_seconds - (time.monotonic() - t_start)))
        remote_script = (
            "set -euo pipefail; "
            "trap 'rm -f /workspace/.hf_env' EXIT; "
            "export PYTHONPATH=/workspace/repo HF_HOME=/workspace/hf TOKENIZERS_PARALLELISM=false; "
            f"{build_pinned_pip_command()}; "
            "cd /workspace/repo; "
            f"(source /workspace/.hf_env && {plan['prefetch_cmd']}); "
            "rm -f /workspace/.hf_env && unset HF_TOKEN; "
            f"HF_HUB_OFFLINE=1 {plan['remote_cmd']}"
        )
        try:
            subprocess.run(["ssh", *ssh_opts, target, remote_script], check=True, timeout=rem)
        finally:
            args.local_out.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["scp", *scp_opts, f"{target}:{REMOTE_OUT}", str(args.local_out)], check=False)
    finally:
        if pod_id is not None:
            terminate_pod_verified(api_key, pod_id)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
