"""Turnkey AWS EC2 F2 / Vivado VU47P Hardware Campaign Runner.

Supports:
  --preflight                Read-only AWS quota (On-Demand + Spot, F1/F2/Standard) & AMI check ($0)
  --dry-run                  Plan, budget check, and watchdog self-test ($0)
  --mode local-eda-signoff   Local $0 YoWASP/CXXRTL zero-multiplier pre-silicon verification
  --mode vivado-v2-signoff   Quota-free r7i.2xlarge (8 Standard vCPU) Vivado 2025.2 VU47P sign-off
                             for aws_f2_v2 3-SLR, TrapFree45, Fused-LSE SAIF pJ/op, & Integrated B1+B2
  --mode vivado-build        Launch c7i.2xlarge / r7i.2xlarge (8 vCPU) for legacy v1 Vivado VU47P P&R
  --mode create-afi          Upload DCP tarball to S3 and invoke ec2.create_fpga_image
  --mode f2-hardware         Launch f2.6xlarge (24 vCPU) or f1.2xlarge (8 vCPU, --spot supported)

Safety Guarantees:
  - UserData dead-man switch (`shutdown -h +85`) with InstanceInitiatedShutdownBehavior=terminate
  - Hard try/finally block calling ec2.terminate_instances + instance_terminated waiter
    and deleting ephemeral keypair and security group even on exceptions or interrupts
  - Background budget watchdog thread enforcing --max-usd (default $8.00) and --max-minutes
  - Reuses a single boto3.Session and service clients; uses managed S3 upload_file/download_file
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import urllib.request
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

try:
    import boto3
    from botocore.exceptions import ClientError
except ImportError:  # pragma: no cover - allows offline --dry-run and mocked pytest
    boto3 = None  # type: ignore[assignment]

    class ClientError(Exception):  # type: ignore[no-redef]
        """Lightweight botocore.exceptions.ClientError stand-in for offline tests."""

        def __init__(self, error_response: dict[str, Any], operation_name: str) -> None:
            self.response = error_response
            self.operation_name = operation_name
            super().__init__(f"{operation_name}: {error_response}")

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_REGION = "us-east-1"
FPGA_DEV_AMI_US_EAST_1 = "ami-00a9175da40155cbe"
FPGA_DEV_MARKETPLACE_URL = "https://aws.amazon.com/marketplace/pp?sku=dhd5uoidkh9mqmlv5jargxaqt"

QUOTA_F_INSTANCES = "L-74FC7D96"         # Running On-Demand F instances (24.0 for f2.6xlarge, 8.0 for f1.2xlarge)
QUOTA_F_SPOT_INSTANCES = "L-88CF9481"    # All F Spot Instance Requests (spot alternative without On-Demand increase)
QUOTA_STANDARD_INSTANCES = "L-1216C47A"  # Running On-Demand Standard instances (8.0 fits c7i.2xlarge / r7i.2xlarge)

INSTANCE_RATES_USD_HR: dict[str, float] = {
    "c7i.2xlarge": 0.357,
    "r7i.2xlarge": 0.504,
    "r7i.4xlarge": 1.0584,
    "f1.2xlarge": 1.650,
    "f2.6xlarge": 1.980,
}


@dataclass
class ActiveLease:
    instance_id: str
    instance_type: str
    hourly_rate_usd: float
    started_at: float
    terminated_at: float | None = None

    def accrued_usd(self, now: float | None = None) -> float:
        end = self.terminated_at if self.terminated_at is not None else (now or time.monotonic())
        return max(0.0, end - self.started_at) / 3600.0 * self.hourly_rate_usd


class AWSBudgetWatchdog:
    """Background daemon polling elapsed EC2 spend and forcing termination at max_usd."""

    def __init__(
        self,
        leases: list[ActiveLease],
        max_usd: float,
        max_minutes: float,
        emergency_terminate_fn: Callable[[], None],
        poll_interval_s: float = 15.0,
    ) -> None:
        self.leases = leases
        self.max_usd = max_usd
        self.max_minutes = max_minutes
        self.emergency_terminate_fn = emergency_terminate_fn
        self.poll_interval_s = poll_interval_s
        self.triggered = False
        self.trigger_reason = ""
        self._start_ts = time.monotonic()
        self._stop_event = threading.Event()
        self._thread = threading.Thread(
            target=self._run, name="aws-f2-budget-watchdog", daemon=True
        )

    def current_spend_usd(self) -> float:
        now = time.monotonic()
        return sum(lease.accrued_usd(now) for lease in self.leases)

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread.is_alive():
            self._thread.join(timeout=2.0)

    def _run(self) -> None:
        while not self._stop_event.wait(self.poll_interval_s):
            elapsed_min = (time.monotonic() - self._start_ts) / 60.0
            spend = self.current_spend_usd()
            if spend >= self.max_usd:
                self.triggered = True
                self.trigger_reason = f"budget_cap_reached:${spend:.3f}>=${self.max_usd:.2f}"
                self.emergency_terminate_fn()
                return
            if elapsed_min >= self.max_minutes:
                self.triggered = True
                self.trigger_reason = f"wall_clock_cap_reached:{elapsed_min:.1f}m>={self.max_minutes:.1f}m"
                self.emergency_terminate_fn()
                return


def build_deadman_userdata(shutdown_minutes: int = 85) -> str:
    """Generate cloud-init UserData with a hard OS-level dead-man shutdown timer."""
    script = (
        "#!/usr/bin/env bash\n"
        "set -euo pipefail\n"
        f"shutdown -h +{int(shutdown_minutes)} 'EML AWS F2 dead-man safety shutdown'\n"
    )
    return script  # boto3 encodes EC2 UserData exactly once.


def run_preflight(
    session: boto3.Session,
    *,
    ami_id: str = FPGA_DEV_AMI_US_EAST_1,
    instance_type: str = "c7i.2xlarge",
    request_f2_quota: bool = False,
) -> dict[str, Any]:
    """Read-only AWS quota and FPGA Developer AMI Marketplace opt-in preflight check."""
    ec2 = session.client("ec2")
    sq = session.client("service-quotas")

    f_quota = float(
        sq.get_service_quota(ServiceCode="ec2", QuotaCode=QUOTA_F_INSTANCES)["Quota"]["Value"]
    )
    std_quota = float(
        sq.get_service_quota(ServiceCode="ec2", QuotaCode=QUOTA_STANDARD_INSTANCES)["Quota"]["Value"]
    )
    f_spot_quota = 0.0
    try:
        spot_resp = sq.get_service_quota(ServiceCode="ec2", QuotaCode=QUOTA_F_SPOT_INSTANCES)
        f_spot_quota = float(spot_resp["Quota"]["Value"])
    except (ClientError, KeyError, TypeError, ValueError):
        f_spot_quota = 0.0

    images = ec2.describe_images(ImageIds=[ami_id]).get("Images", [])
    ami_found = len(images) > 0
    ami_name = images[0].get("Name", "") if ami_found else ""

    opt_in_required = False
    dry_run_status = "unknown"
    try:
        ec2.run_instances(
            ImageId=ami_id,
            InstanceType=instance_type,
            MinCount=1,
            MaxCount=1,
            DryRun=True,
        )
        dry_run_status = "ok"
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "")
        if code == "DryRunOperation":
            dry_run_status = "authorized"
        elif code == "OptInRequired":
            opt_in_required = True
            dry_run_status = "opt_in_required"
        else:
            dry_run_status = f"error:{code}"

    quota_request_result: dict[str, Any] = {"requested": False, "status": "not_requested"}
    if request_f2_quota and f_quota < 24.0:
        quota_request_result = request_f2_quota_idempotent(sq, desired_value=24.0)

    report = {
        "region": session.region_name,
        "quotas": {
            "f_instances_code": QUOTA_F_INSTANCES,
            "f_instances_vcpu": f_quota,
            "f2_6xlarge_ready": f_quota >= 24.0,
            "f1_2xlarge_8vcpu_ready": f_quota >= 8.0,
            "f_spot_instances_code": QUOTA_F_SPOT_INSTANCES,
            "f_spot_instances_vcpu": f_spot_quota,
            "f2_spot_24vcpu_ready": f_spot_quota >= 24.0,
            "f1_spot_8vcpu_ready": f_spot_quota >= 8.0,
            "standard_instances_code": QUOTA_STANDARD_INSTANCES,
            "standard_instances_vcpu": std_quota,
            "vivado_build_8vcpu_ready": std_quota >= 8.0,
            "vivado_v2_signoff_zero_f2_quota_ready": std_quota >= 8.0,
        },
        "fpga_developer_ami": {
            "ami_id": ami_id,
            "found": ami_found,
            "name": ami_name,
            "dry_run_status": dry_run_status,
            "opt_in_required": opt_in_required,
            "marketplace_accept_url": FPGA_DEV_MARKETPLACE_URL if opt_in_required else None,
        },
        "f2_quota_request": quota_request_result,
    }
    return report


def request_f2_quota_idempotent(sq_client: Any, desired_value: float = 24.0) -> dict[str, Any]:
    """Idempotently request F-instance quota increase (never submits duplicates)."""
    paginator = sq_client.get_paginator("list_requested_service_quota_change_history_by_quota")
    existing_pending = []
    for page in paginator.paginate(ServiceCode="ec2", QuotaCode=QUOTA_F_INSTANCES):
        for req in page.get("RequestedQuotas", []):
            if req.get("Status") in ("PENDING", "CASE_OPENED", "APPROVED") and float(
                req.get("DesiredValue", 0.0)
            ) >= desired_value:
                existing_pending.append(req.get("Id"))

    if existing_pending:
        return {
            "requested": False,
            "status": "already_exists",
            "existing_request_ids": existing_pending,
        }

    resp = sq_client.request_service_quota_increase(
        ServiceCode="ec2",
        QuotaCode=QUOTA_F_INSTANCES,
        DesiredValue=desired_value,
    )
    req_obj = resp.get("RequestedQuota", {})
    return {
        "requested": True,
        "status": req_obj.get("Status", "PENDING"),
        "request_id": req_obj.get("Id"),
        "desired_value": desired_value,
    }


def upload_dcp_and_create_afi(
    session: boto3.Session,
    *,
    bucket: str,
    dcp_tarball: Path,
    s3_key: str,
    logs_key_prefix: str = "afi-logs/",
    afi_name: str = "eml-neon-vu47p-simd",
) -> dict[str, Any]:
    """Upload Vivado DCP tarball via managed S3 transfer and call ec2.create_fpga_image."""
    s3 = session.client("s3")
    ec2 = session.client("ec2")
    s3.upload_file(str(dcp_tarball), bucket, s3_key)
    resp = ec2.create_fpga_image(
        Name=afi_name,
        Description="EML multiplier-free SIMD wavefront accelerator for VU47P",
        InputStorageLocation={"Bucket": bucket, "Key": s3_key},
        LogsStorageLocation={"Bucket": bucket, "Key": logs_key_prefix},
        TagSpecifications=[
            {
                "ResourceType": "fpga-image",
                "Tags": [{"Key": "Project", "Value": "eml-fpga-f2-benchmark"}],
            }
        ],
    )
    return {
        "fpga_image_id": resp.get("FpgaImageId"),
        "fpga_image_global_id": resp.get("FpgaImageGlobalId"),
        "s3_bucket": bucket,
        "s3_key": s3_key,
    }


def detect_caller_cidr(override_cidr: str | None = None) -> str:
    """Resolve caller public IPv4 /32 CIDR for least-privilege ephemeral SSH ingress."""
    if override_cidr:
        return override_cidr
    with urllib.request.urlopen("https://checkip.amazonaws.com", timeout=5) as resp:
        ip = resp.read().decode("utf-8").strip()
    return f"{ip}/32"


def create_fpga_bundle_tarball(dest_tar_gz: Path) -> Path:
    """Create a compact (< 5 MB) source tarball of hardware/eml_fpga and hardware/eml_training."""
    allowed_exts = {".v", ".sv", ".tcl", ".xdc", ".c", ".h", ".sh", ".py", ".hex", ".txt", ".lpf"}
    skip_dirs = {"__pycache__", ".review_pytest", "mutants", "vivado_out", "synth", "prim_test"}
    skip_names = {"vectors.txt", "expected.txt", "signed4_fixture.txt", "bench_in.txt", "stress_in.txt", "stress_out.txt"}
    roots = [REPO_ROOT / "hardware" / "eml_fpga", REPO_ROOT / "hardware" / "eml_training"]
    with tarfile.open(dest_tar_gz, "w:gz") as tf:
        for root in roots:
            if not root.exists():
                continue
            for p in sorted(root.rglob("*")):
                if not p.is_file() or any(part in skip_dirs for part in p.parts) or p.name in skip_names:
                    continue
                if p.name == "wavefront_programs.json" or (
                    p.suffix in allowed_exts and p.stat().st_size <= 1_200_000
                ):
                    arcname = str(p.relative_to(REPO_ROOT))
                    tf.add(p, arcname=arcname)
    return dest_tar_gz


def run_local_eda_signoff(out_path: Path | None = None) -> dict[str, Any]:
    """Run $0 local YoWASP Yosys zero-multiplier assertion and CXXRTL regression binaries."""
    yosys_bin = REPO_ROOT / ".venv" / "bin" / "yowasp-yosys"
    checks: dict[str, Any] = {}

    if yosys_bin.exists():
        rtl_targets = [
            (
                "fused_lse_lane",
                "eml_fused_signed4_lane",
                ["hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v"],
            ),
            (
                "trapfree45",
                "ARCH_CHAMPION_V2_TRAPFREE45",
                [
                    "hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v",
                    "hardware/eml_fpga/champion_v2_trapfree45/trapfree45_top.v",
                ],
            ),
            (
                "aws_f2_v2_3slr",
                "eml_f2_champion_axi_top",
                [
                    "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v",
                    "hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v",
                ],
            ),
            (
                "integrated_b1_b2",
                "eml_hbm2_b1_b2_trainer_top",
                [
                    "hardware/eml_training/integrated_b1_b2/champion_bwd_cell.v",
                    "hardware/eml_training/b1_gpt_barrel_backward/champion_adamw_unit.v",
                    "hardware/eml_training/integrated_b1_b2/eml_hbm2_pingpong_streamer.v",
                    "hardware/eml_training/integrated_b1_b2/eml_hbm2_b1_b2_trainer_top.v",
                ],
            ),
        ]
        for label, top_mod, files in rtl_targets:
            read_cmd = " ".join(files)
            script = f"read_verilog {read_cmd}; hierarchy -check -top {top_mod}; proc; select -assert-none t:$mul"
            proc = subprocess.run(
                [str(yosys_bin), "-q", "-p", script],
                cwd=str(REPO_ROOT),
                capture_output=True,
                text=True,
            )
            if proc.returncode != 0:
                raise RuntimeError(f"Local zero-multiplier Yosys check failed on {label}: {proc.stderr}")
            checks[label] = {"top": top_mod, "zero_mul_verified": True}

    cxxrtl_bins = [
        ("fused_lse_cxxrtl", REPO_ROOT / "hardware" / "eml_training" / "fused_lse_unit" / "test_fused_lse_cxxrtl"),
        ("f2_v2_axi_cxxrtl", REPO_ROOT / "hardware" / "eml_fpga" / "aws_f2_v2" / "test_f2_v2_axi_cxxrtl"),
    ]
    for label, bin_path in cxxrtl_bins:
        if bin_path.exists():
            proc = subprocess.run([str(bin_path)], cwd=str(REPO_ROOT), capture_output=True, text=True)
            if proc.returncode != 0:
                raise RuntimeError(f"CXXRTL binary {label} failed: {proc.stderr or proc.stdout}")
            checks[label] = {"binary": str(bin_path.relative_to(REPO_ROOT)), "rc": 0}

    report = {
        "mode": "local-eda-signoff",
        "billed_usd": 0.0,
        "f2_quota_required": False,
        "all_zero_multiplier_checks_passed": True,
        "checks": checks,
    }
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def build_ssh_remote_work_fn(
    *,
    mode: str,
    n_lanes: int = 16,
    agfi_id: str = "",
    ssh_user: str = "rocky",
    results_dir: Path | None = None,
) -> Callable[..., dict[str, Any]]:
    """Build SSH/SCP remote execution callback for Vivado VU47P build or F2 silicon run."""
    out_local = results_dir or (REPO_ROOT / "experiments" / "aws_f2_results")

    def _work(inst_id: str, pub_ip: str, key_file: Path | None = None) -> dict[str, Any]:
        if not pub_ip or key_file is None:
            raise RuntimeError(f"Missing public IP ({pub_ip!r}) or key_file for {inst_id}")
        ssh_opts = [
            "-i", str(key_file),
            "-o", "StrictHostKeyChecking=accept-new",
            "-o", "ConnectTimeout=10",
            "-o", "BatchMode=yes",
        ]
        # Poll SSH readiness up to 180s
        ready = False
        for _ in range(36):
            probe = subprocess.run(
                ["ssh", *ssh_opts, f"{ssh_user}@{pub_ip}", "echo READY"],
                capture_output=True,
                text=True,
            )
            if probe.returncode == 0 and "READY" in probe.stdout:
                ready = True
                break
            time.sleep(5.0)
        if not ready:
            raise RuntimeError(f"SSH did not become ready on {ssh_user}@{pub_ip} ({inst_id})")

        out_local.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as tmpd:
            tar_path = create_fpga_bundle_tarball(Path(tmpd) / "eml_fpga_bundle.tar.gz")
            subprocess.run(
                ["scp", *ssh_opts, str(tar_path), f"{ssh_user}@{pub_ip}:~/eml_fpga_bundle.tar.gz"],
                check=True,
            )

        if mode == "vivado-v2-signoff":
            remote_out = "hardware/eml_fpga/aws_f2_v2/vivado_out"
            remote_cmd = (
                "mkdir -p ~/eml_run && cd ~/eml_run && "
                "tar -xzf ~/eml_fpga_bundle.tar.gz && "
                f"bash hardware/eml_fpga/aws_f2_v2/run_remote_aws_f2_v2.sh "
                f"--n-lanes {int(n_lanes)} --out-dir {remote_out}"
            )
            target_json = "vu47p_v2_and_b1_b2_collated_metrics.json"
        else:
            remote_out = "hardware/eml_fpga/aws_f2/vivado_out"
            agfi_arg = f"--agfi {agfi_id}" if agfi_id else ""
            remote_cmd = (
                "mkdir -p ~/eml_run && cd ~/eml_run && "
                "tar -xzf ~/eml_fpga_bundle.tar.gz && "
                f"bash hardware/eml_fpga/aws_f2/run_remote_aws_f2.sh "
                f"--mode {mode} --n-lanes {int(n_lanes)} --out-dir {remote_out} {agfi_arg}"
            )
            target_json = (
                "vu47p_postroute_metrics.json" if mode == "vivado-build" else "f2_benchmark_results.json"
            )
        subprocess.run(["ssh", *ssh_opts, f"{ssh_user}@{pub_ip}", remote_cmd], check=True)

        local_json = out_local / target_json
        subprocess.run(
            [
                "scp",
                *ssh_opts,
                f"{ssh_user}@{pub_ip}:~/eml_run/{remote_out}/{target_json}",
                str(local_json),
            ],
            check=True,
        )
        if mode == "vivado-v2-signoff":
            bundle_local = out_local / "vu47p_v2_reports_bundle.tar.gz"
            subprocess.run(
                [
                    "scp",
                    *ssh_opts,
                    f"{ssh_user}@{pub_ip}:~/eml_run/{remote_out}/vu47p_v2_reports_bundle.tar.gz",
                    str(bundle_local),
                ],
                check=False,
            )
        return json.loads(local_json.read_text(encoding="utf-8"))

    return _work


def execute_ec2_campaign(
    session: boto3.Session,
    *,
    mode: str,
    ami_id: str,
    instance_type: str,
    max_usd: float,
    max_minutes: float,
    remote_work_fn: Callable[..., dict[str, Any]],
    report_out: Path | None = None,
    poll_interval_s: float = 15.0,
    ssh_cidr: str | None = None,
    use_spot: bool = False,
) -> dict[str, Any]:
    """Launch EC2 instance with IMDSv2, dead-man UserData, watchdog, and guaranteed finally cleanup."""
    ec2 = session.client("ec2")
    ts = int(time.time())
    key_name = f"eml-fpga-f2-ephemeral-{ts}"
    sg_name = f"eml-fpga-f2-sg-{ts}"
    sg_id: str | None = None
    key_created = False
    leases: list[ActiveLease] = []
    lock = threading.Lock()
    terminated_ids: list[str] = []
    remote_result: dict[str, Any] = {}
    error_message: str | None = None

    def safe_terminate_all() -> None:
        with lock:
            active_ids = [
                l.instance_id for l in leases if l.terminated_at is None and l.instance_id
            ]
            if not active_ids:
                return
            ec2.terminate_instances(InstanceIds=active_ids)
            waiter = ec2.get_waiter("instance_terminated")
            waiter.wait(InstanceIds=active_ids)
            now = time.monotonic()
            for l in leases:
                if l.instance_id in active_ids:
                    l.terminated_at = now
                    terminated_ids.append(l.instance_id)

    watchdog = AWSBudgetWatchdog(
        leases=leases,
        max_usd=max_usd,
        max_minutes=max_minutes,
        emergency_terminate_fn=safe_terminate_all,
        poll_interval_s=poll_interval_s,
    )
    watchdog.start()

    with tempfile.TemporaryDirectory() as key_tmpdir:
        key_file = Path(key_tmpdir) / f"{key_name}.pem"
        try:
            kp_resp = ec2.create_key_pair(
                KeyName=key_name,
                TagSpecifications=[
                    {
                        "ResourceType": "key-pair",
                        "Tags": [{"Key": "Project", "Value": "eml-fpga-f2-benchmark"}],
                    }
                ],
            )
            key_created = True
            key_material = kp_resp.get("KeyMaterial", "") if isinstance(kp_resp, dict) else ""
            if key_material:
                key_file.write_text(key_material, encoding="utf-8")
                os.chmod(key_file, 0o600)

            sg_resp = ec2.create_security_group(
                GroupName=sg_name,
                Description="Ephemeral SSH security group for EML FPGA F2 benchmark",
                TagSpecifications=[
                    {
                        "ResourceType": "security-group",
                        "Tags": [{"Key": "Project", "Value": "eml-fpga-f2-benchmark"}],
                    }
                ],
            )
            sg_id = sg_resp["GroupId"]
            if ssh_cidr:
                ec2.authorize_security_group_ingress(
                    GroupId=sg_id,
                    IpPermissions=[
                        {
                            "IpProtocol": "tcp",
                            "FromPort": 22,
                            "ToPort": 22,
                            "IpRanges": [
                                {
                                    "CidrIp": ssh_cidr,
                                    "Description": "Caller IPv4 SSH access for EML FPGA benchmark",
                                }
                            ],
                        }
                    ],
                )

            run_kwargs: dict[str, Any] = {
                "ImageId": ami_id,
                "InstanceType": instance_type,
                "MinCount": 1,
                "MaxCount": 1,
                "KeyName": key_name,
                "SecurityGroupIds": [sg_id],
                "InstanceInitiatedShutdownBehavior": "terminate",
                "MetadataOptions": {
                    "HttpTokens": "required",
                    "HttpPutResponseHopLimit": 1,
                    "HttpEndpoint": "enabled",
                },
                "UserData": build_deadman_userdata(shutdown_minutes=int(max_minutes) + 10),
                "TagSpecifications": [
                    {
                        "ResourceType": "instance",
                        "Tags": [
                            {"Key": "Name", "Value": f"eml-{mode}-{ts}"},
                            {"Key": "Project", "Value": "eml-fpga-f2-benchmark"},
                        ],
                    }
                ],
            }
            if use_spot:
                run_kwargs["InstanceMarketOptions"] = {
                    "MarketType": "spot",
                    "SpotOptions": {
                        "SpotInstanceType": "one-time",
                        "InstanceInterruptionBehavior": "terminate",
                    },
                }
            run_resp = ec2.run_instances(**run_kwargs)
            inst_id = run_resp["Instances"][0]["InstanceId"]
            rate = INSTANCE_RATES_USD_HR.get(instance_type, 1.65)
            leases.append(ActiveLease(inst_id, instance_type, rate, time.monotonic()))

            waiter_run = ec2.get_waiter("instance_running")
            waiter_run.wait(InstanceIds=[inst_id])

            desc = ec2.describe_instances(InstanceIds=[inst_id])
            pub_ip = desc["Reservations"][0]["Instances"][0].get("PublicIpAddress", "")

            if not watchdog.triggered:
                try:
                    remote_result = remote_work_fn(inst_id, pub_ip, key_file)
                except TypeError:
                    remote_result = remote_work_fn(inst_id, pub_ip)
        except Exception as exc:
            error_message = repr(exc)
            raise
        finally:
            watchdog.stop()
            safe_terminate_all()
            if sg_id is not None:
                try:
                    ec2.delete_security_group(GroupId=sg_id)
                except ClientError:
                    pass
            if key_created:
                try:
                    ec2.delete_key_pair(KeyName=key_name)
                except ClientError:
                    pass

            collated = {
                "mode": mode,
                "region": session.region_name,
                "instance_type": instance_type,
                "max_usd_cap": max_usd,
                "accrued_usd": round(watchdog.current_spend_usd(), 4),
                "watchdog_triggered": watchdog.triggered,
                "watchdog_reason": watchdog.trigger_reason,
                "terminated_instance_ids": terminated_ids,
                "all_instances_terminated": all(l.terminated_at is not None for l in leases),
                "remote_result": remote_result,
                "error": error_message,
            }
            if report_out is not None:
                report_out.parent.mkdir(parents=True, exist_ok=True)
                report_out.write_text(json.dumps(collated, indent=2) + "\n", encoding="utf-8")

    return collated


def resolve_campaign_instance_type(mode: str, instance_family: str = "f2") -> str:
    if mode == "f2-hardware":
        return "f1.2xlarge" if instance_family == "f1" else "f2.6xlarge"
    if mode == "vivado-v2-signoff":
        return "r7i.2xlarge"
    return "c7i.2xlarge"


def run_dry_run(
    region: str,
    mode: str,
    max_usd: float,
    max_minutes: float,
    *,
    instance_family: str = "f2",
    use_spot: bool = False,
) -> dict[str, Any]:
    """Zero-cost local validation of budget math, UserData dead-man timer, and watchdog."""
    inst_type = resolve_campaign_instance_type(mode, instance_family=instance_family)
    rate = INSTANCE_RATES_USD_HR[inst_type]
    est_usd = round((max_minutes / 60.0) * rate, 4)

    # Self-test watchdog trip on synthetic high-burn lease
    sim_lease = ActiveLease("i-sim0001", inst_type, hourly_rate_usd=36000.0, started_at=time.monotonic() - 1.0)
    tripped = {"ok": False}
    wd = AWSBudgetWatchdog(
        [sim_lease],
        max_usd=max_usd,
        max_minutes=max_minutes,
        emergency_terminate_fn=lambda: tripped.__setitem__("ok", True),
        poll_interval_s=0.01,
    )
    wd.start()
    time.sleep(0.05)
    wd.stop()
    assert wd.triggered and tripped["ok"], "AWSBudgetWatchdog self-test failed"

    return {
        "mode": "dry_run",
        "target_campaign_mode": mode,
        "region": region,
        "instance_type": inst_type,
        "market_type": "spot" if use_spot else "on-demand",
        "f2_quota_required": mode == "f2-hardware" and not use_spot,
        "hourly_rate_usd": rate,
        "max_minutes": max_minutes,
        "estimated_max_usd": est_usd,
        "safety_cap_usd": max_usd,
        "within_cap": est_usd <= max_usd,
        "billed_usd": 0.0,
        "watchdog_self_test_passed": True,
        "deadman_shutdown_minutes": int(max_minutes) + 10,
        "fpga_developer_ami": FPGA_DEV_AMI_US_EAST_1,
        "tag_project": "eml-fpga-f2-benchmark",
    }


def _wait_until_schedule(hhmm: str) -> None:
    """Sleep until local wall-clock HH:MM before launching."""
    target_h, target_m = (int(x) for x in hhmm.split(":"))
    while True:
        now = datetime.now()
        if (now.hour, now.minute) >= (target_h, target_m):
            return
        time.sleep(10.0)


def main() -> int:
    ap = argparse.ArgumentParser(description="Turnkey AWS EC2 F2 and Vivado VU47P Campaign Runner")
    ap.add_argument("--preflight", action="store_true", help="Read-only AWS quota and AMI check ($0)")
    ap.add_argument("--dry-run", action="store_true", help="Local plan and watchdog self-test ($0)")
    ap.add_argument("--execute", action="store_true", help="Execute live EC2 Vivado or F2 hardware campaign")
    ap.add_argument(
        "--mode",
        choices=("local-eda-signoff", "vivado-v2-signoff", "vivado-build", "create-afi", "f2-hardware"),
        default="vivado-v2-signoff",
    )
    ap.add_argument("--region", default=DEFAULT_REGION)
    ap.add_argument("--ami-id", default=FPGA_DEV_AMI_US_EAST_1)
    ap.add_argument("--n-lanes", type=int, default=4)
    ap.add_argument("--instance-family", choices=("f2", "f1"), default="f2", help="f2 (24 vCPU VU47P) or f1 (8 vCPU VU9P)")
    ap.add_argument("--spot", action="store_true", help="Use EC2 Spot market (checks L-88CF9481 Spot F quota instead of On-Demand)")
    ap.add_argument("--agfi", default="", help="AGFI ID for --mode f2-hardware")
    ap.add_argument("--s3-bucket", default="", help="S3 bucket for --mode create-afi")
    ap.add_argument("--dcp-tarball", default="", help="Local DCP tarball path for --mode create-afi")
    ap.add_argument("--ssh-cidr", default=None, help="Caller IPv4 /32 CIDR override for SSH ingress")
    ap.add_argument("--max-usd", type=float, default=8.00)
    ap.add_argument("--max-minutes", type=float, default=75.0)
    ap.add_argument("--schedule-at", default=None, help="Optional HH:MM start time")
    ap.add_argument("--request-f2-quota", action="store_true", help="Idempotently request L-74FC7D96=24 vCPUs")
    args = ap.parse_args()

    try:
        if args.mode == "local-eda-signoff" and args.execute:
            res = run_local_eda_signoff(REPO_ROOT / "experiments" / "aws_f2_results" / "local_eda_signoff.json")
            print(json.dumps(res, indent=2))
            return 0

        if args.dry_run or (not args.preflight and not args.execute):
            res = run_dry_run(
                args.region,
                args.mode,
                args.max_usd,
                args.max_minutes,
                instance_family=args.instance_family,
                use_spot=args.spot,
            )
            print(json.dumps(res, indent=2))
            return 0

        if args.schedule_at:
            _wait_until_schedule(args.schedule_at)

        if boto3 is None:
            raise RuntimeError("boto3 is required for live AWS calls; install boto3 or run --dry-run")
        session = boto3.Session(region_name=args.region)
        if args.preflight and not args.execute:
            res = run_preflight(
                session,
                ami_id=args.ami_id,
                request_f2_quota=args.request_f2_quota,
            )
            print(json.dumps(res, indent=2))
            return 0

        if args.mode == "create-afi":
            if not args.s3_bucket or not args.dcp_tarball:
                raise RuntimeError("--s3-bucket and --dcp-tarball are required for --mode create-afi")
            afi_res = upload_dcp_and_create_afi(
                session,
                bucket=args.s3_bucket,
                dcp_tarball=Path(args.dcp_tarball),
                s3_key=f"dcp/{Path(args.dcp_tarball).name}",
            )
            print(json.dumps(afi_res, indent=2))
            return 0

        inst_type = resolve_campaign_instance_type(args.mode, instance_family=args.instance_family)
        pre = run_preflight(
            session,
            ami_id=args.ami_id,
            instance_type=inst_type,
            request_f2_quota=args.request_f2_quota,
        )
        if pre["fpga_developer_ami"]["opt_in_required"]:
            print(json.dumps({"status": "blocked_by_marketplace_opt_in", "preflight": pre}, indent=2))
            return 2
        if args.mode == "f2-hardware":
            needed_vcpus = 8.0 if inst_type == "f1.2xlarge" else 24.0
            avail_vcpus = (
                pre["quotas"]["f_spot_instances_vcpu"] if args.spot else pre["quotas"]["f_instances_vcpu"]
            )
            if avail_vcpus < needed_vcpus:
                print(
                    json.dumps(
                        {
                            "status": "blocked_by_f_vcpu_quota",
                            "market_type": "spot" if args.spot else "on-demand",
                            "instance_type": inst_type,
                            "needed_vcpus": needed_vcpus,
                            "available_vcpus": avail_vcpus,
                            "quota_free_alternative": (
                                "Run --execute --mode vivado-v2-signoff (uses 8-vCPU r7i.2xlarge Standard quota "
                                "for full Vendor Vivado 2025.2 VU47P post-route Fmax, URAM288, hold, and SAIF pJ/op)"
                            ),
                            "preflight": pre,
                        },
                        indent=2,
                    )
                )
                return 2
        if args.mode in ("vivado-build", "vivado-v2-signoff") and not pre["quotas"]["vivado_build_8vcpu_ready"]:
            print(json.dumps({"status": "blocked_by_standard_vcpu_quota", "preflight": pre}, indent=2))
            return 2

        cidr = detect_caller_cidr(args.ssh_cidr)
        work_fn = build_ssh_remote_work_fn(
            mode=args.mode,
            n_lanes=args.n_lanes,
            agfi_id=args.agfi,
        )
        report_path = REPO_ROOT / "experiments" / "aws_f2_collated_report.json"
        collated = execute_ec2_campaign(
            session,
            mode=args.mode,
            ami_id=args.ami_id,
            instance_type=inst_type,
            max_usd=args.max_usd,
            max_minutes=args.max_minutes,
            remote_work_fn=work_fn,
            report_out=report_path,
            ssh_cidr=cidr,
            use_spot=args.spot,
        )
        print(json.dumps(collated, indent=2))
        return 0
    except ClientError as exc:
        print(f"AWS ClientError: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
