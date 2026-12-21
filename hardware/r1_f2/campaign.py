"""Run only the R1 out-of-context build on a short-lived standard EC2 host."""

import argparse
import ipaddress
import os
import subprocess
import tarfile
import time
from pathlib import Path
from urllib.request import urlopen

from scripts.aws_fpga_f2_runner import FPGA_DEV_AMI_US_EAST_1, execute_ec2_campaign


def bundle(out):
    lines = subprocess.check_output(
        ["hardware/r1_system/build.sh", str(out), "f2-list"],
        env=dict(os.environ, R1_BANKS="2", R1_SHARED="1", R1_PAGED="1"),
        text=True,
    )
    manifest = out / "sources.txt"
    manifest.write_text(lines)
    files = [x for x in lines.splitlines() if not x.startswith("-D")]
    files += [
        "hardware/qwen_fixed/exp.hex",
        "hardware/qwen_fixed/log.hex",
        "hardware/qwen_hbm/exp36.hex",
        "hardware/qwen_stream/mantissa.hex",
        "hardware/r1_f2/vendor.sh",
        "hardware/r1_f2/route.tcl",
    ]
    archive = out / "rtl.tar.gz"
    with tarfile.open(archive, "w:gz") as tar:
        tar.add(manifest, "sources.txt")
        for name in files:
            if not Path(name).is_file() or not name.startswith("hardware/"):
                raise ValueError(name)
            tar.add(name, recursive=False)
    return archive


def work(out):
    def run(instance, address, key):
        print("Instance", instance, flush=True)
        ipaddress.IPv4Address(address)
        host = "rocky@" + address
        opts = [
            "-i",
            str(key),
            "-o",
            "IdentitiesOnly=yes",
            "-o",
            "BatchMode=yes",
            "-o",
            "StrictHostKeyChecking=accept-new",
            "-o",
            "ConnectTimeout=8",
            "-o",
            "UserKnownHostsFile=" + str(out / "known_hosts"),
            "-o",
            "ServerAliveInterval=20",
            "-o",
            "ServerAliveCountMax=6",
        ]
        ssh = ["ssh", *opts, host]
        for _ in range(45):
            if subprocess.run([*ssh, "true"], check=False).returncode == 0:
                break
            time.sleep(5)
        else:
            raise RuntimeError("SSH unavailable")
        subprocess.run(
            [
                *ssh,
                "sudo cloud-init status --wait; sudo test -s /run/systemd/shutdown/scheduled || sudo shutdown -h +115; sudo test -s /run/systemd/shutdown/scheduled",
            ],
            check=True,
        )
        print("Automatic shutdown verified", flush=True)
        for attempt in range(1, 6):
            folder = out / str(attempt)
            folder.mkdir()
            archive = bundle(folder)
            with archive.open("rb") as stream:
                subprocess.run(
                    [*ssh, f"mkdir run{attempt} && cd run{attempt} && tar xzf -"],
                    stdin=stream,
                    check=True,
                )
            print("Build", attempt, flush=True)
            with (folder / "vendor.log").open("w") as log:
                result = subprocess.run(
                    [*ssh, f"cd run{attempt} && bash -l hardware/r1_f2/vendor.sh"],
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    check=False,
                )
            with (folder / "results.tgz").open("wb") as evidence:
                subprocess.run(
                    [*ssh, f"cd run{attempt} && tar czf - reports vivado.log"],
                    stdout=evidence,
                    check=result.returncode == 0,
                )
            print("Build exit", result.returncode, flush=True)
            if not result.returncode:
                return {"attempt": attempt, "success": True}
            # Brief supervised recovery window. No retry without a local signal.
            for _ in range(120):
                if (folder / "retry").exists() or (out / "finish").exists():
                    break
                time.sleep(3)
            if not (folder / "retry").exists() or (out / "finish").exists():
                break
        return {"attempt": attempt, "success": False}

    return run


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scratch", type=Path)
    parser.add_argument("--launch", action="store_true")
    args = parser.parse_args()
    out = args.scratch.resolve()
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    bundle(out)
    if not args.launch:
        return
    import boto3

    with urlopen("https://checkip.amazonaws.com", timeout=10) as request:
        caller = ipaddress.IPv4Address(request.read().decode().strip())
    report = execute_ec2_campaign(
        boto3.Session(region_name="us-east-1"),
        mode="r1-ooc",
        ami_id=FPGA_DEV_AMI_US_EAST_1,
        instance_type="r7i.4xlarge",
        max_usd=20,
        max_minutes=120,
        remote_work_fn=work(out),
        report_out=out / "campaign.json",
        ssh_cidr=f"{caller}/32",
    )
    if not report["remote_result"].get("success"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
