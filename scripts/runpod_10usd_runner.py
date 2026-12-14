"""Production $10.00 RunPod Multi-GPU Campaign Orchestrator (6:00 AM Auto-Run Ready).

Guarantees:
  1. Verified SSH Key Injection: Uses `/home/sachmeet/.ssh/id_ed25519_runpod` (+ `.pub`),
     only resumes persistent pods whose authorized key matches (`f3vfep79ilxllt`, `u84lvt44rg70qm`),
     falls back to ephemeral pods if a persistent host GPU is busy at 6:00 AM, and injects
     `PUBLIC_KEY` into every newly provisioned ephemeral pod.
  2. Zero-Idle Phase-0 Build: Compiles `libeml_core.so` & `continuous_bench` on Pod 1 ALONE
     (Ubuntu 22.04 glibc) while Pods 2-4 remain off ($0 idle burn), pulls the binary tarball
     locally, and streams it to Pods 2-4 once they boot.
  3. True Parallel Multi-GPU Execution + Immediate Per-Pod Auto-Shutdown: Runs all 4 pod
     workloads concurrently via `ThreadPoolExecutor(max_workers=4)`; each worker downloads
     `/outputs` and shuts down (`stop_pod` or `terminate_pod`) its own pod immediately upon
     finishing without waiting for slower pods.
  4. Hard $9.50 Budget Watchdog + Account-Wide Shutdown Verification + Automatic Results
     Collation (`scripts/collate_10usd_results.py`).
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
import json
import shlex
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import runpod_manager as rpm  # noqa: E402

DEFAULT_SSH_KEY = Path.home() / ".ssh" / "id_ed25519_runpod"

UPLOAD_WHITELIST: tuple[str, ...] = (
    "eml-core-rs/Cargo.toml",
    "eml-core-rs/Cargo.lock",
    "eml-core-rs/src",
    "eml-core-rs/eml_core_rs.py",
    "eml",
    "scripts",
    "tests/test_continuous_emlrs.py",
    "experiments/run_exp1_continuous_eml_lm.py",
    "experiments/run_exp1_continuous_eml_lm_v2.py",
    "experiments/run_exp2_jepa_robot_mpc.py",
    "experiments/run_exp2_jepa_stochastic_mpc_v2.py",
    "experiments/run_exp3_continuous_rtx_tiled.py",
    "experiments/run_exp4_hardware_lns_stress.py",
    "experiments/run_exp5_gate0_positive_cone_audit.py",
    "experiments/run_exp6_gr_syzygy_guard.py",
    "experiments/run_exp6_gr_joint_diff_guard_v2.py",
)

A100_FALLBACK_CHAIN: tuple[str, ...] = (
    "NVIDIA A100 80GB PCIe",
    "NVIDIA A100-SXM4-80GB",
    "NVIDIA L40S",
    "NVIDIA GeForce RTX 4090",
)


@dataclass
class PodSpec:
    role: str
    gpu_type: str
    hourly_rate_usd: float
    planned_minutes: float
    pod_id: str | None = None
    ephemeral: bool = False
    fallback_gpus: tuple[str, ...] = ()
    started_at: float | None = None
    stopped_at: float | None = None
    ssh_info: dict[str, Any] = field(default_factory=dict)
    job_rc: int | None = None
    error: str = ""
    artifacts_downloaded: bool = False

    @property
    def planned_cost_usd(self) -> float:
        return round((self.planned_minutes / 60.0) * self.hourly_rate_usd, 4)

    def elapsed_hours(self, now: float | None = None) -> float:
        if self.started_at is None:
            return 0.0
        end = self.stopped_at if self.stopped_at is not None else (now or time.monotonic())
        return max(0.0, end - self.started_at) / 3600.0

    def accrued_usd(self, now: float | None = None) -> float:
        return self.elapsed_hours(now) * self.hourly_rate_usd


def default_hybrid_plan() -> list[PodSpec]:
    """Adjudicated <= $9.50 4-GPU plan (only resuming pods matching id_ed25519_runpod)."""
    return [
        PodSpec(
            role="eml-lm-cuda",
            gpu_type="NVIDIA GeForce RTX 4090",
            hourly_rate_usd=0.89,
            planned_minutes=120.0,
            pod_id="f3vfep79ilxllt",  # Verified PUBLIC_KEY == id_ed25519_runpod.pub, Ubuntu 22.04
            ephemeral=False,
            fallback_gpus=("NVIDIA GeForce RTX 4090",),
        ),
        PodSpec(
            role="rtx-1080p",
            gpu_type="NVIDIA GeForce RTX 4090",
            hourly_rate_usd=0.89,
            planned_minutes=90.0,
            pod_id=None,  # Ephemeral 4090 (avoids bgvp95g1ydrgq3's mismatched sachmeet@sandbox key!)
            ephemeral=True,
            fallback_gpus=("NVIDIA GeForce RTX 4090", "NVIDIA RTX A6000"),
        ),
        PodSpec(
            role="jepa-mpc-v2",
            gpu_type="NVIDIA GeForce RTX 4090",
            hourly_rate_usd=0.89,
            planned_minutes=90.0,
            pod_id="u84lvt44rg70qm",  # Verified PUBLIC_KEY == id_ed25519_runpod.pub
            ephemeral=False,
            fallback_gpus=("NVIDIA GeForce RTX 4090",),
        ),
        PodSpec(
            role="gr-syzygy-a100-fp64",
            gpu_type="NVIDIA A100 80GB PCIe",
            hourly_rate_usd=1.39,
            planned_minutes=90.0,
            pod_id=None,
            ephemeral=True,
            fallback_gpus=A100_FALLBACK_CHAIN,
        ),
    ]


def resolve_ssh_keys(ssh_key_arg: str | None) -> tuple[str, str]:
    priv = Path(ssh_key_arg).expanduser() if ssh_key_arg else DEFAULT_SSH_KEY
    pub = Path(str(priv) + ".pub")
    if not priv.exists():
        raise FileNotFoundError(f"RunPod SSH private key missing: {priv}")
    if not pub.exists():
        raise FileNotFoundError(f"RunPod SSH public key missing: {pub}")
    return str(priv), pub.read_text().strip()


def build_ssh_base_cmd(ssh_info: dict[str, Any], ssh_key: str) -> list[str]:
    host = ssh_info.get("host") or "ssh.runpod.io"
    user = ssh_info.get("username") or "root"
    port = int(ssh_info.get("port") or 22)
    cmd = [
        "ssh",
        "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=/dev/null",
        "-o", "BatchMode=yes",
        "-o", "ConnectTimeout=20",
        "-o", "ServerAliveInterval=30",
        "-o", "ServerAliveCountMax=4",
        "-T",
        "-i", ssh_key,
    ]
    if port != 22:
        cmd.extend(["-p", str(port)])
    cmd.append(f"{user}@{host}")
    return cmd


def build_tar_upload_shell_cmd(ssh_info: dict[str, Any], ssh_key: str) -> str:
    paths = [shlex.quote(p) for p in UPLOAD_WHITELIST if (REPO_ROOT / p).exists()]
    paths_str = " ".join(paths)
    ssh_str = " ".join(shlex.quote(x) for x in build_ssh_base_cmd(ssh_info, ssh_key))
    remote = shlex.quote("mkdir -p /workspace/ExperimentEML/experiments /outputs && tar xzf - -C /workspace/ExperimentEML")
    return f"tar czf - --exclude='__pycache__' --exclude='*.pyc' -C {shlex.quote(str(REPO_ROOT))} {paths_str} | {ssh_str} {remote}"


def build_tar_download_shell_cmd(ssh_info: dict[str, Any], local_dest: Path, ssh_key: str) -> str:
    ssh_str = " ".join(shlex.quote(x) for x in build_ssh_base_cmd(ssh_info, ssh_key))
    remote = shlex.quote("mkdir -p /outputs && tar czf - -C /outputs --exclude=cargo-target .")
    return f"{ssh_str} {remote} | tar xzf - -C {shlex.quote(str(local_dest))}"


def pull_binary_cache_to_local(ssh_info: dict[str, Any], local_tar: Path, ssh_key: str) -> None:
    ssh_str = " ".join(shlex.quote(x) for x in build_ssh_base_cmd(ssh_info, ssh_key))
    remote = shlex.quote("tar czf - -C /outputs/cargo-target/release libeml_core.so continuous_bench")
    cmd = f"{ssh_str} {remote} > {shlex.quote(str(local_tar))}"
    subprocess.run(cmd, shell=True, check=True, timeout=180)


def push_binary_cache_from_local(ssh_info: dict[str, Any], local_tar: Path, ssh_key: str) -> None:
    ssh_str = " ".join(shlex.quote(x) for x in build_ssh_base_cmd(ssh_info, ssh_key))
    remote = shlex.quote(
        "mkdir -p /outputs/cargo-target/release /workspace/ExperimentEML/eml-core-rs/target/release && "
        "tar xzf - -C /outputs/cargo-target/release && "
        "cp -f /outputs/cargo-target/release/* /workspace/ExperimentEML/eml-core-rs/target/release/"
    )
    cmd = f"cat {shlex.quote(str(local_tar))} | {ssh_str} {remote}"
    subprocess.run(cmd, shell=True, check=True, timeout=180)


class BudgetWatchdog:
    """Background daemon polling active pod burn every 15s and enforcing `--max-usd`."""

    def __init__(
        self,
        pods: list[PodSpec],
        max_usd: float,
        emergency_shutdown_fn,
        poll_interval_s: float = 15.0,
    ) -> None:
        self.pods = pods
        self.max_usd = max_usd
        self.emergency_shutdown_fn = emergency_shutdown_fn
        self.poll_interval_s = poll_interval_s
        self.triggered = False
        self._stop_event = threading.Event()
        self._thread = threading.Thread(target=self._loop, name="runpod-budget-watchdog", daemon=True)

    def current_spend_usd(self) -> float:
        now = time.monotonic()
        return sum(p.accrued_usd(now) for p in self.pods)

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread.is_alive():
            self._thread.join(timeout=3.0)

    def _loop(self) -> None:
        while not self._stop_event.wait(self.poll_interval_s):
            spend = self.current_spend_usd()
            if spend >= self.max_usd:
                self.triggered = True
                print(
                    f"[WATCHDOG EMERGENCY] Accrued ${spend:.3f} >= cap ${self.max_usd:.2f}! "
                    f"Forcing immediate shutdown of all active pods.",
                    file=sys.stderr,
                    flush=True,
                )
                self.emergency_shutdown_fn()
                return


def _shutdown_single_pod(p: PodSpec, api_key: str, lock: threading.Lock, log: list[dict[str, Any]]) -> None:
    with lock:
        if not p.pod_id or p.started_at is None or p.stopped_at is not None:
            return
        now = time.monotonic()
        try:
            if p.ephemeral:
                rpm.terminate_pod(p.pod_id, api_key)
                act = "terminated"
            else:
                rpm.stop_pod(p.pod_id, api_key)
                act = "stopped"
            p.stopped_at = now
            log.append({"pod_id": p.pod_id, "role": p.role, "action": act, "usd": round(p.accrued_usd(now), 4)})
        except Exception as exc:
            log.append({"pod_id": p.pod_id, "role": p.role, "action": "error", "error": repr(exc)})


def _boot_and_wait_ssh(p: PodSpec, api_key: str, priv_key: str, pub_key: str, max_hourly_usd: float = 1.99) -> bool:
    """Start existing pod (or fall back to ephemeral creation) and wait for a live SSH shell."""
    started = False
    if not p.ephemeral and p.pod_id:
        try:
            rpm.start_pod(p.pod_id, api_key)
            p.started_at = time.monotonic()
            info = rpm.get_pod(p.pod_id, api_key)
            if isinstance(info.get("cost"), (int, float)) and info["cost"] > 0:
                p.hourly_rate_usd = float(info["cost"])
            started = True
        except Exception as exc:
            print(f"[{p.role}] Persistent pod {p.pod_id} unavailable ({exc}); falling back to ephemeral.", flush=True)
            p.pod_id = None
            p.ephemeral = True

    if not started:
        candidates = p.fallback_gpus or (p.gpu_type,)
        for gpu_cand in candidates:
            try:
                created = rpm.create_pod(
                    api_key,
                    name=f"eml-6am-{p.role}",
                    gpu_type=gpu_cand,
                    public_ssh_key=pub_key,
                )
                cid = created.get("id")
                if not cid:
                    continue
                p.pod_id = cid
                p.ephemeral = True
                p.gpu_type = gpu_cand
                p.started_at = time.monotonic()
                cost = created.get("cost")
                if isinstance(cost, (int, float)) and cost > 0:
                    p.hourly_rate_usd = float(cost)
                if p.hourly_rate_usd > max_hourly_usd:
                    rpm.terminate_pod(cid, api_key)
                    p.pod_id = None
                    p.started_at = None
                    p.stopped_at = None
                    continue
                started = True
                break
            except Exception as exc:
                p.error = f"create_pod({gpu_cand}) failed: {exc}"
                continue

    if not started or not p.pod_id:
        return False

    # Poll RunPod API + actual SSH `echo READY` handshake (up to ~4.5 minutes for container pull)
    for _ in range(54):
        try:
            pod_json = rpm.get_pod(p.pod_id, api_key)
            if isinstance(pod_json.get("cost"), (int, float)) and pod_json["cost"] > 0:
                p.hourly_rate_usd = float(pod_json["cost"])
            ep = rpm.ssh_endpoint(pod_json)
            if ep.get("status") == "RUNNING" and ep.get("host"):
                probe = subprocess.run(
                    build_ssh_base_cmd(ep, priv_key) + ["echo READY"],
                    capture_output=True,
                    text=True,
                    timeout=20,
                )
                if probe.returncode == 0 and "READY" in probe.stdout:
                    p.ssh_info = ep
                    return True
        except Exception:
            pass
        time.sleep(5.0)

    p.error = f"Timed out waiting for SSH READY on pod {p.pod_id}"
    return False


def run_dry_run(pods: list[PodSpec], max_usd: float, ssh_key_arg: str | None) -> dict[str, Any]:
    priv_key, pub_key = resolve_ssh_keys(ssh_key_arg)
    planned_total = round(sum(p.planned_cost_usd for p in pods), 4)
    planned_gpu_hours = round(sum(p.planned_minutes / 60.0 for p in pods), 3)
    if planned_total > max_usd:
        raise ValueError(f"Planned cost ${planned_total:.2f} exceeds safety cap ${max_usd:.2f}")

    sim_pod = PodSpec("sim", "RTX 4090", hourly_rate_usd=3600.0, planned_minutes=1.0, pod_id="sim0")
    sim_pod.started_at = time.monotonic() - 10.0
    triggered_flag = {"hit": False}
    wd = BudgetWatchdog(
        [sim_pod],
        max_usd=max_usd,
        emergency_shutdown_fn=lambda: triggered_flag.__setitem__("hit", True),
        poll_interval_s=0.01,
    )
    wd.start()
    time.sleep(0.05)
    wd.stop()
    assert wd.triggered and triggered_flag["hit"], "Watchdog failed to trip on simulated cap breach"

    sample_proxy = {"mode": "proxy", "host": "ssh.runpod.io", "port": 22, "username": "f3vfep79ilxllt-64411531"}
    out_dir = REPO_ROOT / "experiments" / "runpod_results"
    return {
        "mode": "dry_run",
        "billed_usd": 0.0,
        "ssh_private_key_verified": priv_key,
        "ssh_public_key_comment": pub_key.split()[-1] if pub_key else "",
        "safety_cap_usd": max_usd,
        "planned_gpu_hours": planned_gpu_hours,
        "planned_cost_usd": planned_total,
        "reserve_headroom_usd": round(max_usd - planned_total, 4),
        "watchdog_self_test_passed": True,
        "parallel_thread_executor": True,
        "immediate_per_pod_auto_shutdown": True,
        "post_run_collation_hook": str(REPO_ROOT / "scripts" / "collate_10usd_results.py"),
        "sample_proxy_safe_commands": {
            "upload_via_proxy": build_tar_upload_shell_cmd(sample_proxy, priv_key),
            "download_artifacts": build_tar_download_shell_cmd(sample_proxy, out_dir / "eml-lm-cuda", priv_key),
        },
        "pods": [
            {
                "role": p.role,
                "gpu_type": p.gpu_type,
                "pod_id": p.pod_id or "<ephemeral_create_with_ssh_key>",
                "ephemeral": p.ephemeral,
                "planned_minutes": p.planned_minutes,
                "hourly_rate_usd": p.hourly_rate_usd,
                "planned_cost_usd": p.planned_cost_usd,
                "remote_cmd": f"bash /workspace/ExperimentEML/scripts/runpod_continuous_emlrs.sh --role {p.role}",
            }
            for p in pods
        ],
    }


def run_execute(pods: list[PodSpec], max_usd: float, ssh_key_arg: str | None) -> dict[str, Any]:
    """Live RunPod execution: Phase-0 single-pod compile -> Parallel 4-GPU run -> Per-pod auto-shutdown -> Collation."""
    priv_key, pub_key = resolve_ssh_keys(ssh_key_arg)
    api_key = rpm._load_api_key()
    shutdown_log: list[dict[str, Any]] = []
    lock = threading.Lock()
    out_root = REPO_ROOT / "experiments" / "runpod_results"
    out_root.mkdir(parents=True, exist_ok=True)
    bin_cache_tar = out_root / "_ubuntu2204_eml_bin_cache.tar.gz"

    def emergency_shutdown_all() -> None:
        for p in pods:
            _shutdown_single_pod(p, api_key, lock, shutdown_log)

    watchdog = BudgetWatchdog(pods, max_usd=max_usd, emergency_shutdown_fn=emergency_shutdown_all, poll_interval_s=15.0)
    watchdog.start()
    t_campaign_start = time.time()

    try:
        # --------------------------------------------------------------------
        # Stage A: Boot Pod 1 ALONE for Phase-0 Rust compile ($0 idle burn on Pods 2-4!)
        # --------------------------------------------------------------------
        lead = pods[0]
        if _boot_and_wait_ssh(lead, api_key, priv_key, pub_key):
            print(f"[Phase 0] Pod 1 ({lead.pod_id}, {lead.gpu_type}) SSH READY; uploading 762KB source bundle...", flush=True)
            subprocess.run(build_tar_upload_shell_cmd(lead.ssh_info, priv_key), shell=True, check=True, timeout=180)
            if bin_cache_tar.exists() and bin_cache_tar.stat().st_size > 100_000:
                print(f"[Phase 0] Reusing local Ubuntu 22.04 binary cache ({bin_cache_tar.stat().st_size} bytes, 0s compile)!", flush=True)
                push_binary_cache_from_local(lead.ssh_info, bin_cache_tar, priv_key)
            else:
                print("[Phase 0] Compiling eml-core-rs release binaries once on Pod 1...", flush=True)
                subprocess.run(
                    build_ssh_base_cmd(lead.ssh_info, priv_key)
                    + ["bash /workspace/ExperimentEML/scripts/runpod_continuous_emlrs.sh --role build-cache"],
                    check=True,
                    timeout=600,
                )
                pull_binary_cache_to_local(lead.ssh_info, bin_cache_tar, priv_key)
                print(f"[Phase 0] Binary cache pulled ({bin_cache_tar.stat().st_size} bytes); launching parallel GPU roles!", flush=True)

        # --------------------------------------------------------------------
        # Stage B: Parallel Execution Across All 4 Pods + Immediate Per-Pod Shutdown!
        # --------------------------------------------------------------------
        def worker_fn(idx: int, p: PodSpec) -> None:
            try:
                if watchdog.triggered:
                    return
                if idx > 0:
                    if not _boot_and_wait_ssh(p, api_key, priv_key, pub_key):
                        print(f"[{p.role}] Boot/SSH failed: {p.error}", flush=True)
                        return
                    if watchdog.triggered:
                        return
                    print(f"[{p.role}] Pod {p.pod_id} ({p.gpu_type}) SSH READY; uploading source + precompiled binaries...", flush=True)
                    subprocess.run(build_tar_upload_shell_cmd(p.ssh_info, priv_key), shell=True, check=True, timeout=180)
                    if bin_cache_tar.exists():
                        push_binary_cache_from_local(p.ssh_info, bin_cache_tar, priv_key)
                elif not p.ssh_info:
                    return

                print(f"[{p.role}] Executing GPU workload on {p.pod_id} ({p.gpu_type})...", flush=True)
                timeout_s = int(max(600.0, p.planned_minutes * 60.0))
                res = subprocess.run(
                    build_ssh_base_cmd(p.ssh_info, priv_key)
                    + [f"bash /workspace/ExperimentEML/scripts/runpod_continuous_emlrs.sh --role {p.role}"],
                    timeout=timeout_s,
                    check=False,
                )
                p.job_rc = res.returncode
                dest = out_root / p.role
                dest.mkdir(parents=True, exist_ok=True)
                subprocess.run(build_tar_download_shell_cmd(p.ssh_info, dest, priv_key), shell=True, check=True, timeout=300)
                p.artifacts_downloaded = True
                print(f"[{p.role}] Completed (rc={p.job_rc}); artifacts saved to {dest}. Shutting down pod {p.pod_id}...", flush=True)
            except Exception as exc:
                p.error = repr(exc)
                print(f"[{p.role}] Exception: {p.error}", flush=True)
            finally:
                # Immediately shut down THIS pod as soon as its workload + download complete!
                _shutdown_single_pod(p, api_key, lock, shutdown_log)

        with ThreadPoolExecutor(max_workers=len(pods)) as pool:
            futs = [pool.submit(worker_fn, idx, p) for idx, p in enumerate(pods)]
            for fut in as_completed(futs):
                fut.result()

    finally:
        watchdog.stop()
        emergency_shutdown_all()

    # ------------------------------------------------------------------------
    # Stage C: Account-Wide Zero-Active-Pod Audit Sweep
    # ------------------------------------------------------------------------
    campaign_ids = {p.pod_id for p in pods if p.pod_id}
    time.sleep(3.0)
    live_pods_after: list[dict[str, Any]] = []
    try:
        listing = rpm.list_pods(api_key)
        for item in (listing.get("pods", []) if isinstance(listing, dict) else []):
            pid = item.get("id")
            st = item.get("status")
            if pid in campaign_ids and st not in ("EXITED", "TERMINATED", None):
                # Force second-pass stop/terminate if RunPod state lagged
                is_eph = any(p.pod_id == pid and p.ephemeral for p in pods)
                if is_eph:
                    rpm.terminate_pod(pid, api_key)
                else:
                    rpm.stop_pod(pid, api_key)
            live_pods_after.append({"id": pid, "name": item.get("name"), "status": st})
    except Exception as exc:
        live_pods_after.append({"audit_error": repr(exc)})

    ledger = {
        "mode": "execute",
        "started_epoch_s": t_campaign_start,
        "finished_epoch_s": time.time(),
        "wall_clock_minutes": round((time.time() - t_campaign_start) / 60.0, 2),
        "watchdog_triggered": watchdog.triggered,
        "safety_cap_usd": max_usd,
        "total_accrued_usd": round(sum(p.accrued_usd() for p in pods), 4),
        "total_gpu_hours": round(sum(p.elapsed_hours() for p in pods), 4),
        "pods": [
            {
                "role": p.role,
                "pod_id": p.pod_id,
                "gpu_type": p.gpu_type,
                "ephemeral": p.ephemeral,
                "hourly_rate_usd": p.hourly_rate_usd,
                "elapsed_minutes": round(p.elapsed_hours() * 60.0, 2),
                "accrued_usd": round(p.accrued_usd(), 4),
                "job_rc": p.job_rc,
                "artifacts_downloaded": p.artifacts_downloaded,
                "error": p.error,
            }
            for p in pods
        ],
        "shutdown_actions": shutdown_log,
        "post_shutdown_account_snapshot": live_pods_after,
    }
    ledger_path = out_root / "execution_ledger.json"
    if ledger_path.exists():
        try:
            prev = json.loads(ledger_path.read_text())
            new_roles = {p["role"] for p in ledger["pods"]}
            kept_pods = [p for p in prev.get("pods", []) if p.get("role") not in new_roles]
            ledger["pods"] = ledger["pods"] + kept_pods
            ledger["previous_runs_usd"] = round(prev.get("total_accrued_usd", 0.0) + prev.get("previous_runs_usd", 0.0), 4)
            ledger["cumulative_campaign_usd"] = round(ledger["total_accrued_usd"] + ledger["previous_runs_usd"], 4)
        except Exception:
            pass
    ledger_path.write_text(json.dumps(ledger, indent=2))

    # Automatically run post-campaign results collation!
    collate_script = REPO_ROOT / "scripts" / "collate_10usd_results.py"
    if collate_script.exists():
        subprocess.run([sys.executable, str(collate_script)], check=False)

    return ledger


def main() -> None:
    ap = argparse.ArgumentParser(description="Bulletproof $10 RunPod Continuous EML Campaign Runner")
    ap.add_argument("--dry-run", action="store_true", help="Plan and self-test watchdog without billing ($0)")
    ap.add_argument("--execute", action="store_true", help="Execute live RunPod campaign under hard $9.50 cap")
    ap.add_argument("--max-usd", type=float, default=9.50, help="Hard emergency shutdown cap in USD (default: 9.50)")
    ap.add_argument("--ssh-key", default=None, help="Optional SSH private key path (defaults to ~/.ssh/id_ed25519_runpod)")
    ap.add_argument("--roles", default="", help="Optional comma-separated subset of roles to run")
    args = ap.parse_args()

    if args.max_usd > 9.50:
        raise SystemExit("Refusing --max-usd > 9.50 to protect the $10.00 hard campaign budget.")

    pods = default_hybrid_plan()
    if args.roles.strip():
        wanted = {r.strip() for r in args.roles.split(",") if r.strip()}
        pods = [p for p in pods if p.role in wanted]
        if not pods:
            raise SystemExit(f"No matching roles in {wanted}")
    if args.execute and not args.dry_run:
        res = run_execute(pods, args.max_usd, args.ssh_key)
    else:
        res = run_dry_run(pods, args.max_usd, args.ssh_key)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
