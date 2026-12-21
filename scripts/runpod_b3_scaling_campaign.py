"""Production Multi-GPU RunPod Orchestrator for Track B3 EML-LM Scaling-Law Campaign.

Modeled on ``scripts/runpod_10usd_runner.py`` with strict budget and zero-leak
guarantees:
  1. Verified SSH Key Injection: Uses ``/home/sachmeet/.ssh/id_ed25519_runpod``
     (and ``.pub``), resumes verified persistent pods (``f3vfep79ilxllt``,
     ``u84lvt44rg70qm``), and injects ``PUBLIC_KEY`` into every newly created
     ephemeral pod (RTX 4090 / L40S / A100 fallback chain).
  2. Parallel Multi-Pod Sharding: Shards the B3 EML-LM scaling ladder (1M ->
     100M+ parameters) across up to 4 concurrent GPU workers via
     ``ThreadPoolExecutor``.
  3. Hard ``--max-usd`` Budget Watchdog (default $8.00) + Immediate Per-Pod
     Auto-Shutdown in ``finally:`` + Account-Wide Zero-Active-Pod Audit Sweep.
  4. Automatic Result Streaming & Power-Law Collation into
     ``experiments/eml_lm_scaling/results/``.

Defaults to ``--dry-run`` ($0.00 billed). Pass ``--execute`` only when ready
to launch live RunPod GPU pods.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
import json
import math
from pathlib import Path
import shlex
import subprocess
import sys
import threading
import time
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import runpod_manager as rpm  # noqa: E402

DEFAULT_SSH_KEY = Path.home() / ".ssh" / "id_ed25519_runpod"
RESULTS_DIR = REPO_ROOT / "experiments" / "eml_lm_scaling" / "results"

UPLOAD_WHITELIST: Tuple[str, ...] = (
    "experiments/eml_lm_scaling",
    "experiments/run_exp1_continuous_eml_lm_v2.py",
    "eml",
    "scripts/runpod_b3_scaling_campaign.py",
    "hardware/eml_training/b1_gpt_barrel_backward/log.hex",
    "hardware/eml_training/b1_gpt_barrel_backward/exp.hex",
    "hardware/eml_training/b1_gpt_barrel_backward/bias1.hex",
    "hardware/eml_training/b1_gpt_barrel_backward/bias2.hex",
    "README.md",
    "TRUST_BOUNDARY.md",
)

LARGE_GPU_FALLBACK_CHAIN: Tuple[str, ...] = (
    "NVIDIA A100 80GB PCIe",
    "NVIDIA A100-SXM4-80GB",
    "NVIDIA L40S",
    "NVIDIA GeForce RTX 4090",
)

MID_GPU_FALLBACK_CHAIN: Tuple[str, ...] = (
    "NVIDIA GeForce RTX 4090",
    "NVIDIA L40S",
    "NVIDIA RTX A6000",
)


@dataclass
class ScalingPodSpec:
    role: str
    scales: Tuple[str, ...]
    gpu_type: str
    hourly_rate_usd: float
    planned_minutes: float
    rungs: Tuple[int, ...] = (0,)
    seeds: Tuple[int, ...] = (7, 31, 59)
    budgets: Tuple[int, ...] = (65536, 131072, 262144, 524288)
    architectures: Tuple[str, ...] = ()
    batch: int = 16
    context: int = 128
    val_tokens: int = 16384
    lr: float = 2**-10
    lr_eml: float = 2**-5
    grad_clip: float = 1.0
    corpus_npz: str = "experiments/eml_lm_scaling/b3_corpus_ctx128.npz"
    source: str = "local"
    pod_id: Optional[str] = None
    ephemeral: bool = False
    fallback_gpus: Tuple[str, ...] = ()
    started_at: Optional[float] = None
    stopped_at: Optional[float] = None
    ssh_info: Dict[str, Any] = field(default_factory=dict)
    job_rc: Optional[int] = None
    error: str = ""
    artifacts_downloaded: bool = False
    custom_remote_cmd: str = ""

    @property
    def planned_cost_usd(self) -> float:
        return round((self.planned_minutes / 60.0) * self.hourly_rate_usd, 4)

    def elapsed_hours(self, now: Optional[float] = None) -> float:
        if self.started_at is None:
            return 0.0
        end = self.stopped_at if self.stopped_at is not None else (now if now is not None else time.monotonic())
        return max(0.0, end - self.started_at) / 3600.0

    def accrued_usd(self, now: Optional[float] = None) -> float:
        return self.elapsed_hours(now) * self.hourly_rate_usd

    def remote_command(self, device: str = "cuda", out_root: str = "/tmp/b3_out") -> str:
        role_dir = f"{out_root}/{self.role}"
        if self.custom_remote_cmd:
            return (
                "export PATH=/usr/local/cuda/bin:$PATH PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True && "
                f"rm -rf {shlex.quote(role_dir)} && mkdir -p {shlex.quote(role_dir)} && "
                "((python3 -c 'import scipy, datasets' 2>/dev/null && command -v ninja >/dev/null 2>&1) || pip install -q scipy datasets ninja) && "
                "cd /workspace/ExperimentEML && "
                f"{self.custom_remote_cmd.format(role_dir=shlex.quote(role_dir), device=shlex.quote(device))}"
            )
        rungs_str = " ".join(str(r) for r in self.rungs)
        seeds_str = " ".join(str(s) for s in self.seeds)
        budgets_str = " ".join(str(b) for b in self.budgets)
        role_dir = f"{out_root}/{self.role}"
        out_json = f"{role_dir}/shard_{self.role}.json"
        corpus_arg = f"--corpus-npz {shlex.quote(self.corpus_npz)} " if self.corpus_npz else ""
        arch_arg = (
            "--architectures " + " ".join(shlex.quote(a) for a in self.architectures) + " "
            if self.architectures
            else ""
        )
        return (
            f"rm -rf {shlex.quote(role_dir)} && mkdir -p {shlex.quote(role_dir)} && "
            "(python3 -c 'import scipy' 2>/dev/null || pip install -q scipy) && "
            "cd /workspace/ExperimentEML && "
            "python3 -m experiments.eml_lm_scaling.run_scaling_sweep "
            f"--output {shlex.quote(out_json)} "
            f"{corpus_arg}"
            f"{arch_arg}"
            f"--rungs {rungs_str} "
            f"--seeds {seeds_str} "
            f"--budgets {budgets_str} "
            f"--batch {self.batch} "
            f"--context {self.context} "
            f"--val-tokens {self.val_tokens} "
            f"--lr {self.lr} "
            f"--lr-eml {self.lr_eml} "
            f"--grad-clip {self.grad_clip} "
            f"--source {shlex.quote(self.source)} "
            f"--device {shlex.quote(device)}"
        )


def default_b3_scaling_plan() -> List[ScalingPodSpec]:
    """Default 4-GPU parallel B3 scaling-law plan (252 checkpoints across 25K..100M, strictly < $8.00)."""
    return [
        ScalingPodSpec(
            role="b3-small-25k-6.4m",
            scales=("25k", "100k", "400k", "1.6m", "6.4m"),
            rungs=(0, 1, 2, 3, 4),
            seeds=(7, 31, 59),
            gpu_type="NVIDIA GeForce RTX 4090",
            hourly_rate_usd=0.89,
            planned_minutes=90.0,
            pod_id="f3vfep79ilxllt",
            ephemeral=False,
            fallback_gpus=MID_GPU_FALLBACK_CHAIN,
        ),
        ScalingPodSpec(
            role="b3-large-25m",
            scales=("25m",),
            rungs=(5,),
            seeds=(7, 31, 59),
            gpu_type="NVIDIA GeForce RTX 4090",
            hourly_rate_usd=0.89,
            planned_minutes=90.0,
            pod_id="u84lvt44rg70qm",
            ephemeral=False,
            fallback_gpus=MID_GPU_FALLBACK_CHAIN,
        ),
        ScalingPodSpec(
            role="b3-xl-100m-s7-s31",
            scales=("100m",),
            rungs=(6,),
            seeds=(7, 31),
            gpu_type="NVIDIA L40S",
            hourly_rate_usd=1.14,
            planned_minutes=90.0,
            pod_id=None,
            ephemeral=True,
            fallback_gpus=("NVIDIA L40S", "NVIDIA GeForce RTX 4090", "NVIDIA A100 80GB PCIe"),
        ),
        ScalingPodSpec(
            role="b3-xl-100m-s59",
            scales=("100m",),
            rungs=(6,),
            seeds=(59,),
            gpu_type="NVIDIA A100 80GB PCIe",
            hourly_rate_usd=1.39,
            planned_minutes=90.0,
            pod_id=None,
            ephemeral=True,
            fallback_gpus=LARGE_GPU_FALLBACK_CHAIN,
        ),
    ]


def campaign2_logmup_scaling_plan() -> List[ScalingPodSpec]:
    """Balanced 5-role Campaign-II LogMuP Chinchilla scaling-law plan (252 checkpoints, 25K..100M, D up to 1,048,576)."""
    c2_archs = ("StandardTransformerLM_MuP", "LogMuP_PureEML_LM", "LogMuP_PureEML_LM_ShiftAdamW")
    c2_budgets = (131072, 262144, 524288, 1048576)
    fast_chain = ("NVIDIA GeForce RTX 4090", "NVIDIA L40S", "NVIDIA RTX A6000")
    return [
        ScalingPodSpec(
            role="c2-small-25k-400k",
            scales=("25k", "100k", "400k"),
            rungs=(0, 1, 2),
            seeds=(7, 31, 59),
            budgets=c2_budgets,
            architectures=c2_archs,
            gpu_type="NVIDIA GeForce RTX 4090",
            hourly_rate_usd=0.89,
            planned_minutes=60.0,
            pod_id=None,
            ephemeral=True,
            fallback_gpus=fast_chain,
        ),
        ScalingPodSpec(
            role="c2-mid-1.6m-6.4m",
            scales=("1.6m", "6.4m"),
            rungs=(3, 4),
            seeds=(7, 31, 59),
            budgets=c2_budgets,
            architectures=c2_archs,
            gpu_type="NVIDIA GeForce RTX 4090",
            hourly_rate_usd=0.89,
            planned_minutes=60.0,
            pod_id=None,
            ephemeral=True,
            fallback_gpus=fast_chain,
        ),
        ScalingPodSpec(
            role="c2-large-25m",
            scales=("25m",),
            rungs=(5,),
            seeds=(7, 31, 59),
            budgets=c2_budgets,
            architectures=c2_archs,
            gpu_type="NVIDIA L40S",
            hourly_rate_usd=1.09,
            planned_minutes=60.0,
            pod_id=None,
            ephemeral=True,
            fallback_gpus=fast_chain,
        ),
        ScalingPodSpec(
            role="c2-xl-100m-s7-s31",
            scales=("100m",),
            rungs=(6,),
            seeds=(7, 31),
            budgets=c2_budgets,
            architectures=c2_archs,
            gpu_type="NVIDIA L40S",
            hourly_rate_usd=1.09,
            planned_minutes=60.0,
            pod_id=None,
            ephemeral=True,
            fallback_gpus=fast_chain,
        ),
        ScalingPodSpec(
            role="c2-xl-100m-s59",
            scales=("100m",),
            rungs=(6,),
            seeds=(59,),
            budgets=c2_budgets,
            architectures=c2_archs,
            gpu_type="NVIDIA L40S",
            hourly_rate_usd=1.09,
            planned_minutes=60.0,
            pod_id=None,
            ephemeral=True,
            fallback_gpus=fast_chain,
        ),
    ]


def campaign3_100m_tokens_assistant_plan() -> List[ScalingPodSpec]:
    """Campaign-III 4-GPU parallel plan: 100M params on 100.7M tokens + per-rung LR-swept dense control + Assistant SFT."""
    fast_chain = ("NVIDIA GeForce RTX 4090", "NVIDIA L40S", "NVIDIA A100 80GB PCIe", "NVIDIA RTX A6000")
    c3_budgets = (1_048_576, 4_194_304, 16_777_216, 50_331_648, 100_663_296)
    b_str = " ".join(str(b) for b in c3_budgets)
    b_25m_str = "1048576 4194304 16777216 50331648"
    return [
        ScalingPodSpec(
            role="c3-100m-shiftadamw-assistant",
            scales=("100m",),
            rungs=(6,),
            seeds=(31,),
            budgets=c3_budgets,
            architectures=("LogMuP_PureEML_LM_ShiftAdamW",),
            batch=32,
            gpu_type="NVIDIA GeForce RTX 4090",
            hourly_rate_usd=0.89,
            planned_minutes=120.0,
            ephemeral=True,
            fallback_gpus=("NVIDIA GeForce RTX 4090", "NVIDIA L40S", "NVIDIA A100 80GB PCIe", "NVIDIA A100-SXM4-80GB"),
            custom_remote_cmd=(
                "python3 -m experiments.eml_lm_scaling.assistant_and_100m_campaign "
                "--mode full-100m --device {device} --output-dir {role_dir} "
                "--rung 6 --seed 31 --architecture LogMuP_PureEML_LM_ShiftAdamW "
                f"--budgets {b_str} --batch 32 --run-assistant-sft --sft-steps 2400"
            ),
        ),
        ScalingPodSpec(
            role="c3-100m-logmup-ieee",
            scales=("100m",),
            rungs=(6,),
            seeds=(31,),
            budgets=c3_budgets,
            architectures=("LogMuP_PureEML_LM",),
            batch=32,
            gpu_type="NVIDIA GeForce RTX 4090",
            hourly_rate_usd=0.89,
            planned_minutes=100.0,
            ephemeral=True,
            fallback_gpus=("NVIDIA GeForce RTX 4090", "NVIDIA L40S", "NVIDIA A100 80GB PCIe", "NVIDIA A100-SXM4-80GB"),
            custom_remote_cmd=(
                "python3 -m experiments.eml_lm_scaling.assistant_and_100m_campaign "
                "--mode full-100m --device {device} --output-dir {role_dir} "
                "--rung 6 --seed 31 --architecture LogMuP_PureEML_LM "
                f"--budgets {b_str} --batch 32"
            ),
        ),
        ScalingPodSpec(
            role="c3-100m-tuned-dense-control",
            scales=("100m",),
            rungs=(6,),
            seeds=(31,),
            budgets=c3_budgets,
            architectures=("StandardTransformerLM",),
            batch=64,
            gpu_type="NVIDIA GeForce RTX 4090",
            hourly_rate_usd=0.89,
            planned_minutes=110.0,
            ephemeral=True,
            fallback_gpus=fast_chain,
            custom_remote_cmd=(
                "python3 -m experiments.eml_lm_scaling.assistant_and_100m_campaign "
                "--mode full-100m --device {device} --output-dir {role_dir} "
                "--rung 6 --seed 31 --architecture StandardTransformerLM "
                f"--budgets {b_str} --batch 64 --run-lr-sweep --calibration-tokens 2097152"
            ),
        ),
        ScalingPodSpec(
            role="c3-25m-crossover-bridge",
            scales=("25m",),
            rungs=(5,),
            seeds=(31,),
            budgets=(1_048_576, 4_194_304, 16_777_216, 50_331_648),
            architectures=("LogMuP_PureEML_LM_ShiftAdamW", "StandardTransformerLM"),
            batch=64,
            gpu_type="NVIDIA GeForce RTX 4090",
            hourly_rate_usd=0.89,
            planned_minutes=100.0,
            ephemeral=True,
            fallback_gpus=fast_chain,
            custom_remote_cmd=(
                "python3 -m experiments.eml_lm_scaling.assistant_and_100m_campaign "
                "--mode full-100m --device {device} --output-dir {role_dir} "
                "--rung 5 --seed 31 --architecture StandardTransformerLM "
                f"--budgets {b_25m_str} --batch 64 --run-lr-sweep --calibration-tokens 2097152 && "
                "python3 -m experiments.eml_lm_scaling.assistant_and_100m_campaign "
                "--mode full-100m --device {device} --output-dir {role_dir} "
                "--rung 5 --seed 31 --architecture LogMuP_PureEML_LM_ShiftAdamW "
                f"--budgets {b_25m_str} --batch 64"
            ),
        ),
    ]


def resolve_ssh_keys(ssh_key_arg: Optional[str]) -> Tuple[str, str]:
    priv = Path(ssh_key_arg).expanduser() if ssh_key_arg else DEFAULT_SSH_KEY
    pub = Path(str(priv) + ".pub")
    if not priv.exists():
        raise FileNotFoundError(f"RunPod SSH private key missing: {priv}")
    if not pub.exists():
        raise FileNotFoundError(f"RunPod SSH public key missing: {pub}")
    return str(priv), pub.read_text(encoding="utf-8").strip()


def build_ssh_base_cmd(ssh_info: Dict[str, Any], ssh_key: str) -> List[str]:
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


def build_tar_upload_shell_cmd(ssh_info: Dict[str, Any], ssh_key: str) -> str:
    paths = [shlex.quote(p) for p in UPLOAD_WHITELIST if (REPO_ROOT / p).exists()]
    paths_str = " ".join(paths)
    ssh_str = " ".join(shlex.quote(x) for x in build_ssh_base_cmd(ssh_info, ssh_key))
    remote = shlex.quote("mkdir -p /workspace/ExperimentEML /outputs && tar xzf - -C /workspace/ExperimentEML")
    return f"tar czf - --exclude='__pycache__' --exclude='*.pyc' --exclude='results*' -C {shlex.quote(str(REPO_ROOT))} {paths_str} | {ssh_str} {remote}"


def build_tar_download_shell_cmd(ssh_info: Dict[str, Any], local_dest: Path, ssh_key: str, remote_dir: str = "/tmp/b3_out") -> str:
    ssh_str = " ".join(shlex.quote(x) for x in build_ssh_base_cmd(ssh_info, ssh_key))
    remote = shlex.quote(f"mkdir -p {shlex.quote(remote_dir)} && tar czf - -C {shlex.quote(remote_dir)} .")
    return f"{ssh_str} {remote} | tar xzf - -C {shlex.quote(str(local_dest))}"


class BudgetWatchdog:
    """Background daemon polling active pod spend and triggering emergency shutdown at max_usd."""

    def __init__(
        self,
        pods: Sequence[ScalingPodSpec],
        max_usd: float,
        emergency_shutdown_fn: Callable[[], None],
        poll_interval_s: float = 15.0,
    ) -> None:
        self.pods = list(pods)
        self.max_usd = float(max_usd)
        self.emergency_shutdown_fn = emergency_shutdown_fn
        self.poll_interval_s = float(poll_interval_s)
        self.triggered = False
        self._stop_event = threading.Event()
        self._thread = threading.Thread(target=self._loop, name="b3-budget-watchdog", daemon=True)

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
                    f"[WATCHDOG EMERGENCY] Accrued ${spend:.3f} >= cap ${self.max_usd:.2f}. "
                    "Forcing immediate shutdown of all active pods.",
                    file=sys.stderr,
                    flush=True,
                )
                self.emergency_shutdown_fn()
                return


def shutdown_single_pod(
    p: ScalingPodSpec,
    api_key: str,
    lock: threading.Lock,
    log: List[Dict[str, Any]],
    *,
    rpm_mod: Any = rpm,
) -> None:
    with lock:
        if not p.pod_id or p.started_at is None or p.stopped_at is not None:
            return
        now = time.monotonic()
        try:
            if p.ephemeral:
                rpm_mod.terminate_pod(p.pod_id, api_key)
                act = "terminated"
            else:
                rpm_mod.stop_pod(p.pod_id, api_key)
                act = "stopped"
            p.stopped_at = now
            log.append({"pod_id": p.pod_id, "role": p.role, "action": act, "usd": round(p.accrued_usd(now), 4)})
        except Exception as exc:
            log.append({"pod_id": p.pod_id, "role": p.role, "action": "error", "error": repr(exc)})


def boot_and_wait_ssh(
    p: ScalingPodSpec,
    api_key: str,
    priv_key: str,
    pub_key: str,
    *,
    max_hourly_usd: float = 1.99,
    max_polls: int = 54,
    poll_sleep_s: float = 5.0,
    rpm_mod: Any = rpm,
    runner: Any = subprocess.run,
) -> bool:
    """Start persistent pod (or provision ephemeral pod with PUBLIC_KEY) and verify SSH READY."""
    started = False
    if p.ephemeral and p.pod_id:
        try:
            info = rpm_mod.get_pod(p.pod_id, api_key)
            if info.get("status") == "RUNNING":
                p.started_at = time.monotonic()
                if isinstance(info.get("cost"), (int, float)) and info["cost"] > 0:
                    p.hourly_rate_usd = float(info["cost"])
                started = True
            else:
                print(f"[{p.role}] Reusable ephemeral pod {p.pod_id} not RUNNING ({info.get('status')}); provisioning fresh.", flush=True)
                p.pod_id = None
        except Exception as exc:
            print(f"[{p.role}] Reusable ephemeral pod {p.pod_id} check failed ({exc}); provisioning fresh.", flush=True)
            p.pod_id = None
    elif not p.ephemeral and p.pod_id:
        try:
            rpm_mod.start_pod(p.pod_id, api_key)
            p.started_at = time.monotonic()
            info = rpm_mod.get_pod(p.pod_id, api_key)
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
                created = rpm_mod.create_pod(
                    api_key,
                    name=f"eml-b3-{p.role}",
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
                    rpm_mod.terminate_pod(cid, api_key)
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

    for _ in range(max_polls):
        try:
            pod_json = rpm_mod.get_pod(p.pod_id, api_key)
            if isinstance(pod_json.get("cost"), (int, float)) and pod_json["cost"] > 0:
                p.hourly_rate_usd = float(pod_json["cost"])
            ep = rpm_mod.ssh_endpoint(pod_json)
            if ep.get("status") == "RUNNING" and ep.get("host"):
                probe = runner(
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
        if poll_sleep_s > 0:
            time.sleep(poll_sleep_s)

    p.error = f"Timed out waiting for SSH READY on pod {p.pod_id}"
    return False


def collate_b3_results(results_dir: Path = RESULTS_DIR) -> Dict[str, Any]:
    """Collate per-scale JSON metrics under results_dir and fit a log-log scaling slope."""
    results_dir.mkdir(parents=True, exist_ok=True)
    records: List[Dict[str, Any]] = []
    for path in sorted(results_dir.rglob("*.json")):
        if path.name in ("b3_scaling_summary.json", "b3_execution_ledger.json"):
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(data, dict) and "observations" in data and isinstance(data["observations"], list):
            for obs in data["observations"]:
                if isinstance(obs, dict) and "N_total" in obs and "val_nll_nats" in obs:
                    records.append(
                        {
                            "total_params": obs["N_total"],
                            "val_loss": obs["val_nll_nats"],
                            "architecture": obs.get("architecture", "unknown"),
                            "D": obs.get("D", 0),
                        }
                    )
        elif isinstance(data, dict) and "total_params" in data and "val_loss" in data:
            records.append(data)

    records.sort(key=lambda r: float(r["total_params"]))
    scaling_fit: Optional[Dict[str, float]] = None
    if len(records) >= 2:
        xs = [math.log(float(r["total_params"])) for r in records if float(r["val_loss"]) > 0]
        ys = [math.log(float(r["val_loss"])) for r in records if float(r["val_loss"]) > 0]
        if len(xs) >= 2:
            mx = sum(xs) / len(xs)
            my = sum(ys) / len(ys)
            denom = sum((x - mx) ** 2 for x in xs)
            if denom > 0:
                slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / denom
                intercept = my - slope * mx
                scaling_fit = {
                    "alpha_exponent": round(-slope, 5),
                    "prefactor": round(math.exp(intercept), 5),
                    "n_points": len(xs),
                }

    summary = {
        "results_dir": str(results_dir),
        "n_records": len(records),
        "records": records,
        "power_law_fit": scaling_fit,
    }
    (results_dir / "b3_scaling_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def run_dry_run(pods: Sequence[ScalingPodSpec], max_usd: float, ssh_key_arg: Optional[str]) -> Dict[str, Any]:
    """Verify SSH key, budget cap, watchdog trip, and proxy-safe commands at $0.00 billed."""
    priv_key, pub_key = resolve_ssh_keys(ssh_key_arg)
    planned_total = round(sum(p.planned_cost_usd for p in pods), 4)
    planned_gpu_hours = round(sum(p.planned_minutes / 60.0 for p in pods), 3)
    if planned_total > max_usd:
        raise ValueError(f"Planned cost ${planned_total:.2f} exceeds safety cap ${max_usd:.2f}")

    sim_pod = ScalingPodSpec("sim", ("1m",), "NVIDIA GeForce RTX 4090", hourly_rate_usd=3600.0, planned_minutes=1.0, pod_id="sim0")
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
    if not (wd.triggered and triggered_flag["hit"]):
        raise RuntimeError("Watchdog self-test failed to trip on simulated cap breach")

    sample_proxy = {"mode": "proxy", "host": "ssh.runpod.io", "port": 22, "username": "f3vfep79ilxllt-proxy"}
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
        "results_dir": str(RESULTS_DIR),
        "sample_proxy_safe_commands": {
            "upload_via_proxy": build_tar_upload_shell_cmd(sample_proxy, priv_key),
            "download_artifacts": build_tar_download_shell_cmd(sample_proxy, RESULTS_DIR / "b3-small-1m-5m", priv_key),
        },
        "pods": [
            {
                "role": p.role,
                "scales": list(p.scales),
                "gpu_type": p.gpu_type,
                "pod_id": p.pod_id or "<ephemeral_create_with_ssh_key>",
                "ephemeral": p.ephemeral,
                "planned_minutes": p.planned_minutes,
                "hourly_rate_usd": p.hourly_rate_usd,
                "planned_cost_usd": p.planned_cost_usd,
                "remote_cmd": p.remote_command(),
            }
            for p in pods
        ],
    }


def run_execute(
    pods: Sequence[ScalingPodSpec],
    max_usd: float,
    ssh_key_arg: Optional[str],
    *,
    results_dir: Path = RESULTS_DIR,
    rpm_mod: Any = rpm,
    runner: Any = subprocess.run,
    poll_sleep_s: float = 5.0,
    audit_sleep_s: float = 3.0,
) -> Dict[str, Any]:
    """Execute live parallel multi-GPU B3 scaling campaign with strict zero-leak shutdown."""
    priv_key, pub_key = resolve_ssh_keys(ssh_key_arg)
    api_key = rpm_mod._load_api_key()
    shutdown_log: List[Dict[str, Any]] = []
    lock = threading.Lock()
    results_dir.mkdir(parents=True, exist_ok=True)
    pod_list = list(pods)

    def emergency_shutdown_all() -> None:
        for p in pod_list:
            shutdown_single_pod(p, api_key, lock, shutdown_log, rpm_mod=rpm_mod)

    watchdog = BudgetWatchdog(pod_list, max_usd=max_usd, emergency_shutdown_fn=emergency_shutdown_all, poll_interval_s=15.0)
    watchdog.start()
    t_start = time.time()

    try:
        def worker_fn(p: ScalingPodSpec) -> None:
            try:
                if watchdog.triggered:
                    return
                if not boot_and_wait_ssh(
                    p,
                    api_key,
                    priv_key,
                    pub_key,
                    poll_sleep_s=poll_sleep_s,
                    rpm_mod=rpm_mod,
                    runner=runner,
                ):
                    return
                if watchdog.triggered:
                    return
                runner(build_tar_upload_shell_cmd(p.ssh_info, priv_key), shell=True, check=True, timeout=180)
                timeout_s = int(max(600.0, p.planned_minutes * 60.0))
                res = runner(
                    build_ssh_base_cmd(p.ssh_info, priv_key) + [p.remote_command()],
                    timeout=timeout_s,
                    check=False,
                )
                p.job_rc = res.returncode
                dest = results_dir / p.role
                dest.mkdir(parents=True, exist_ok=True)
                runner(build_tar_download_shell_cmd(p.ssh_info, dest, priv_key, remote_dir=f"/tmp/b3_out/{p.role}"), shell=True, check=True, timeout=900)
                p.artifacts_downloaded = True
            except Exception as exc:
                p.error = repr(exc)
            finally:
                shutdown_single_pod(p, api_key, lock, shutdown_log, rpm_mod=rpm_mod)

        with ThreadPoolExecutor(max_workers=max(1, len(pod_list))) as pool:
            futs = [pool.submit(worker_fn, p) for p in pod_list]
            for fut in as_completed(futs):
                fut.result()
    finally:
        watchdog.stop()
        emergency_shutdown_all()

    # Account-wide zero-active-pod audit sweep
    campaign_ids = {p.pod_id for p in pod_list if p.pod_id}
    if audit_sleep_s > 0:
        time.sleep(audit_sleep_s)
    live_pods_after: List[Dict[str, Any]] = []
    try:
        listing = rpm_mod.list_pods(api_key)
        for item in (listing.get("pods", []) if isinstance(listing, dict) else []):
            pid = item.get("id")
            st = item.get("status")
            if pid in campaign_ids and st not in ("EXITED", "TERMINATED", None):
                is_eph = any(p.pod_id == pid and p.ephemeral for p in pod_list)
                if is_eph:
                    rpm_mod.terminate_pod(pid, api_key)
                else:
                    rpm_mod.stop_pod(pid, api_key)
            live_pods_after.append({"id": pid, "name": item.get("name"), "status": st})
    except Exception as exc:
        live_pods_after.append({"audit_error": repr(exc)})

    summary = collate_b3_results(results_dir)
    ledger = {
        "mode": "execute",
        "started_epoch_s": t_start,
        "finished_epoch_s": time.time(),
        "wall_clock_minutes": round((time.time() - t_start) / 60.0, 2),
        "watchdog_triggered": watchdog.triggered,
        "safety_cap_usd": max_usd,
        "total_accrued_usd": round(sum(p.accrued_usd() for p in pod_list), 4),
        "total_gpu_hours": round(sum(p.elapsed_hours() for p in pod_list), 4),
        "pods": [
            {
                "role": p.role,
                "scales": list(p.scales),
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
            for p in pod_list
        ],
        "shutdown_actions": shutdown_log,
        "post_shutdown_account_snapshot": live_pods_after,
        "collated_summary": summary,
    }
    (results_dir / "b3_execution_ledger.json").write_text(json.dumps(ledger, indent=2) + "\n", encoding="utf-8")
    return ledger


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Track B3 Multi-GPU RunPod EML-LM Scaling-Law Campaign Orchestrator")
    ap.add_argument("--dry-run", action="store_true", help="Plan and self-test watchdog without billing ($0)")
    ap.add_argument("--execute", action="store_true", help="Execute live RunPod campaign under --max-usd cap")
    ap.add_argument("--max-usd", type=float, default=8.00, help="Hard emergency shutdown cap in USD (default: 8.00)")
    ap.add_argument("--ssh-key", default=None, help="SSH private key path (default: ~/.ssh/id_ed25519_runpod)")
    ap.add_argument("--roles", default="", help="Optional comma-separated subset of roles to run")
    ap.add_argument("--campaign2-logmup", action="store_true", help="Run Campaign-II LogMuP 25K..100M Chinchilla sweep")
    ap.add_argument(
        "--campaign3-100m-assistant",
        action="store_true",
        help="Run Campaign-III 100M-param / 100.7M-token + per-rung dense LR sweep + Assistant SFT",
    )
    ap.add_argument("--results-dir", type=Path, default=None, help="Optional results directory override")
    ap.add_argument("--reuse-pod-id", default="", help="Optional running ephemeral pod ID to adopt for single-role execution")
    args = ap.parse_args(argv)

    if args.max_usd > 10.00:
        raise SystemExit("Refusing --max-usd > 10.00 to protect campaign budget.")

    if args.campaign3_100m_assistant:
        pods = campaign3_100m_tokens_assistant_plan()
        default_res_dir = REPO_ROOT / "experiments" / "eml_lm_scaling" / "results_campaign3_100m_assistant"
    elif args.campaign2_logmup:
        pods = campaign2_logmup_scaling_plan()
        default_res_dir = REPO_ROOT / "experiments" / "eml_lm_scaling" / "results_campaign2_logmup"
    else:
        pods = default_b3_scaling_plan()
        default_res_dir = RESULTS_DIR
    res_dir = args.results_dir or default_res_dir
    if args.roles.strip():
        wanted = {r.strip() for r in args.roles.split(",") if r.strip()}
        pods = [p for p in pods if p.role in wanted]
        if not pods:
            raise SystemExit(f"No matching roles in {wanted}")
    if args.reuse_pod_id.strip():
        if len(pods) != 1:
            raise SystemExit("--reuse-pod-id requires selecting exactly 1 role via --roles")
        pods[0].pod_id = args.reuse_pod_id.strip()
        pods[0].ephemeral = True

    if args.execute and not args.dry_run:
        res = run_execute(pods, args.max_usd, args.ssh_key, results_dir=res_dir)
    else:
        res = run_dry_run(pods, args.max_usd, args.ssh_key)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
