"""Mint a permanent Zenodo DOI for an ExperimentEML GitHub release via the Zenodo REST API.

Usage:
  1. Option A (Recommended, 1-click GitHub hook):
     Visit https://zenodo.org/account/settings/github/, toggle ON `kartar-sachmeet/ExperimentEML`,
     and publish a GitHub release (e.g., v1.0.1). Zenodo auto-mints a DOI using `.zenodo.json`.
  2. Option B (Direct API upload with ZENODO_TOKEN):
     export ZENODO_TOKEN="<your personal access token from zenodo.org/account/settings/applications>"
     python scripts/mint_zenodo_doi.py --tag v1.0.0 --publish
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _api(method: str, url: str, token: str, data: bytes | None = None, content_type: str = "application/json") -> dict:
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    if data is not None:
        req.add_header("Content-Type", content_type)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Mint a Zenodo DOI for ExperimentEML")
    parser.add_argument("--tag", default="v1.0.0", help="Release tag name")
    parser.add_argument("--sandbox", action="store_true", help="Use sandbox.zenodo.org for dry-run")
    parser.add_argument("--publish", action="store_true", help="Actually publish & mint permanent DOI (default: draft only)")
    args = parser.parse_args()

    token = os.environ.get("ZENODO_TOKEN", "").strip()
    if not token:
        raise SystemExit(
            "ZENODO_TOKEN is not set.\n"
            "Either:\n"
            "  1. Toggle ON sachmeetsb/ExperimentEML at https://zenodo.org/account/settings/github/ and cut a GitHub release, OR\n"
            "  2. Create a token at https://zenodo.org/account/settings/applications/tokens/new/ (scopes: deposit:write, deposit:actions)\n"
            "     and re-run: ZENODO_TOKEN=... python scripts/mint_zenodo_doi.py --tag v1.0.0 --publish"
        )

    base = "https://sandbox.zenodo.org/api" if args.sandbox else "https://zenodo.org/api"
    meta = json.loads((ROOT / ".zenodo.json").read_text())
    meta["version"] = args.tag.lstrip("v")

    print(f"Creating Zenodo deposition on {base}...")
    dep = _api("POST", f"{base}/deposit/depositions", token, data=json.dumps({"metadata": meta}).encode("utf-8"))
    dep_id = dep["id"]
    bucket_url = dep["links"]["bucket"]
    print(f"  Deposition ID: {dep_id}")

    with tempfile.TemporaryDirectory() as td:
        tarball = Path(td) / f"ExperimentEML-{args.tag}.tar.gz"
        subprocess.run(
            [
                "tar",
                "--exclude=.git", "--exclude=.venv", "--exclude=.env",
                "--exclude=registry.db", "--exclude=registry.db-shm", "--exclude=registry.db-wal",
                "--exclude=__pycache__", "--exclude=lean/.lake", "--exclude=corpus",
                "--exclude=experiments/exp13_runpod_outputs",
                "--exclude=generated_hw/verify_kernels",
                "-czf", str(tarball), "-C", str(ROOT), ".",
            ],
            check=True,
        )
        print(f"  Uploading {tarball.name} ({tarball.stat().st_size / 1048576:.2f} MiB)...")
        _api("PUT", f"{bucket_url}/{tarball.name}", token, data=tarball.read_bytes(), content_type="application/octet-stream")

    if args.publish:
        pub = _api("POST", f"{base}/deposit/depositions/{dep_id}/actions/publish", token)
        print(f"PUBLISHED! Permanent DOI: {pub['doi']} | URL: {pub['links']['record_html']}")
    else:
        print(f"Draft created! Inspect at: {dep['links']['html']} (re-run with --publish to mint permanent DOI)")


if __name__ == "__main__":
    main()
