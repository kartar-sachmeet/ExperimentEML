"""RunPod REST API v2 lifecycle manager for EML GPU discovery runs (create/status/stop/terminate).

Reads ``RUNPOD_API_KEY`` from the environment or ``.env`` (never printed or logged).
"""
from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

REST_V2_URL = "https://api.runpod.io/v2"
DEFAULT_IMAGE = "runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04"
DEFAULT_GPU = "NVIDIA GeForce RTX 4090"


def _load_api_key() -> str:
    key = os.environ.get("RUNPOD_API_KEY", "").strip()
    if key:
        return key
    env_file = Path(__file__).resolve().parent.parent / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            s = line.strip()
            if s.startswith("RUNPOD_API_KEY="):
                val = s.split("=", 1)[1].strip().strip('"').strip("'")
                if val:
                    return val
    raise SystemExit("RUNPOD_API_KEY not found in env or .env")


def _rest(method: str, path: str, api_key: str, body: dict[str, Any] | None = None) -> Any:
    url = f"{REST_V2_URL}{path}"
    data = json.dumps(body).encode() if body is not None else None
    headers = {
        "Authorization": f"Bearer {api_key}",
        "User-Agent": "runpod-python/1.7",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode(errors="replace")
            return json.loads(raw) if raw.strip() else {"status": resp.status}
    except urllib.error.HTTPError as exc:
        msg = exc.read().decode(errors="replace")
        raise RuntimeError(f"RunPod REST v2 {method} {path} HTTP {exc.code}: {msg}") from None


def list_pods(api_key: str) -> Any:
    return _rest("GET", "/pods", api_key)


def get_pod(pod_id: str, api_key: str) -> dict[str, Any]:
    return _rest("GET", f"/pods/{pod_id}", api_key)


def create_pod(
    api_key: str,
    *,
    name: str = "eml-rtx4090-discovery",
    gpu_type: str = DEFAULT_GPU,
    image: str = DEFAULT_IMAGE,
    public_ssh_key: str = "",
    disk_gb: int = 40,
    volume_gb: int = 20,
    cloud_type: str = "ALL",
) -> dict[str, Any]:
    env_map: dict[str, str] = {"OUT_DIR": "/outputs"}
    if public_ssh_key:
        env_map["PUBLIC_KEY"] = public_ssh_key.strip()
    payload: dict[str, Any] = {
        "name": name,
        "image": image,
        "gpu": {"id": gpu_type, "count": 1},
        "disk": disk_gb,
        "mounts": {"persistent": {"path": "/outputs", "size": volume_gb}},
        "ports": ["22/tcp"],
        "env": env_map,
    }
    if cloud_type != "ALL":
        payload["cloud"] = cloud_type
    return _rest("POST", "/pods", api_key, payload)


def start_pod(pod_id: str, api_key: str) -> Any:
    return _rest("POST", f"/pods/{pod_id}/action", api_key, {"action": "start"})


def stop_pod(pod_id: str, api_key: str) -> Any:
    return _rest("POST", f"/pods/{pod_id}/action", api_key, {"action": "stop"})


def terminate_pod(pod_id: str, api_key: str) -> Any:
    return _rest("POST", f"/pods/{pod_id}/action", api_key, {"action": "terminate"})


def ssh_endpoint(pod: dict[str, Any]) -> dict[str, Any]:
    ssh = pod.get("ssh") or {}
    direct = ssh.get("direct")
    proxy = ssh.get("proxy")
    if isinstance(direct, dict) and direct.get("host") and direct.get("port"):
        return {
            "mode": "direct",
            "host": direct["host"],
            "port": int(direct["port"]),
            "username": direct.get("username", "root"),
            "status": pod.get("status"),
        }
    if isinstance(proxy, dict) and proxy.get("host") and proxy.get("username"):
        return {
            "mode": "proxy",
            "host": proxy["host"],
            "port": int(proxy.get("port") or 22),
            "username": proxy["username"],
            "status": pod.get("status"),
        }
    return {"mode": None, "host": None, "port": None, "status": pod.get("status"), "ssh": ssh}


def main() -> None:
    p = argparse.ArgumentParser(description="RunPod RTX 4090 REST v2 lifecycle manager")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list")
    c = sub.add_parser("create")
    c.add_argument("--name", default="eml-rtx4090-discovery")
    c.add_argument("--gpu", default=DEFAULT_GPU)
    c.add_argument("--cloud", default="ALL", choices=("ALL", "COMMUNITY", "SECURE"))
    c.add_argument("--ssh-pub-file", default="")

    for cmd_name in ("status", "ssh-info", "start", "stop", "terminate"):
        sp = sub.add_parser(cmd_name)
        sp.add_argument("pod_id")

    args = p.parse_args()
    api_key = _load_api_key()

    if args.cmd == "list":
        print(json.dumps(list_pods(api_key), indent=2))
    elif args.cmd == "create":
        pub = open(args.ssh_pub_file).read().strip() if args.ssh_pub_file else ""
        print(json.dumps(create_pod(api_key, name=args.name, gpu_type=args.gpu, cloud_type=args.cloud, public_ssh_key=pub), indent=2))
    elif args.cmd == "status":
        print(json.dumps(get_pod(args.pod_id, api_key), indent=2))
    elif args.cmd == "ssh-info":
        print(json.dumps(ssh_endpoint(get_pod(args.pod_id, api_key)), indent=2))
    elif args.cmd == "start":
        print(json.dumps(start_pod(args.pod_id, api_key), indent=2))
    elif args.cmd == "stop":
        print(json.dumps(stop_pod(args.pod_id, api_key), indent=2))
    elif args.cmd == "terminate":
        print(json.dumps(terminate_pod(args.pod_id, api_key), indent=2))


if __name__ == "__main__":
    main()
