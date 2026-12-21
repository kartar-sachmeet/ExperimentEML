"""Mocked boto3 pytest suite for scripts/aws_fpga_f2_runner.py ($0 AWS spend)."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from unittest.mock import MagicMock

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import aws_fpga_f2_runner as runner  # noqa: E402
from aws_fpga_f2_runner import ClientError  # noqa: E402


def _make_client_error(code: str, message: str = "mock error") -> ClientError:
    return ClientError({"Error": {"Code": code, "Message": message}}, "MockOp")


def _mock_session(ec2_client: MagicMock, sq_client: MagicMock | None = None, s3_client: MagicMock | None = None) -> MagicMock:
    sess = MagicMock()
    sess.region_name = "us-east-1"

    def _client(name: str):
        if name == "ec2":
            return ec2_client
        if name == "service-quotas":
            return sq_client or MagicMock()
        if name == "s3":
            return s3_client or MagicMock()
        raise ValueError(name)

    sess.client.side_effect = _client
    return sess


def test_preflight_detects_opt_in_required_and_zero_f2_quota() -> None:
    ec2 = MagicMock()
    ec2.describe_images.return_value = {
        "Images": [{"ImageId": runner.FPGA_DEV_AMI_US_EAST_1, "Name": "FPGA Developer AMI 1.19.5"}]
    }
    ec2.run_instances.side_effect = _make_client_error("OptInRequired", "Accept Marketplace terms")

    sq = MagicMock()

    def _get_quota(ServiceCode: str, QuotaCode: str):
        val = 0.0 if QuotaCode == runner.QUOTA_F_INSTANCES else 8.0
        return {"Quota": {"QuotaCode": QuotaCode, "Value": val}}

    sq.get_service_quota.side_effect = _get_quota

    rep = runner.run_preflight(_mock_session(ec2, sq), request_f2_quota=False)
    assert rep["quotas"]["f_instances_vcpu"] == 0.0
    assert rep["quotas"]["f2_6xlarge_ready"] is False
    assert rep["quotas"]["standard_instances_vcpu"] == 8.0
    assert rep["quotas"]["vivado_build_8vcpu_ready"] is True
    assert rep["fpga_developer_ami"]["opt_in_required"] is True
    assert rep["fpga_developer_ami"]["marketplace_accept_url"] == runner.FPGA_DEV_MARKETPLACE_URL


def test_request_f2_quota_is_idempotent() -> None:
    sq = MagicMock()
    paginator = MagicMock()
    paginator.paginate.return_value = [
        {"RequestedQuotas": [{"Id": "req-existing-1", "Status": "PENDING", "DesiredValue": 24.0}]}
    ]
    sq.get_paginator.return_value = paginator

    res_dup = runner.request_f2_quota_idempotent(sq, desired_value=24.0)
    assert res_dup["requested"] is False
    assert res_dup["status"] == "already_exists"
    sq.request_service_quota_increase.assert_not_called()

    # Now with empty history -> submits once
    paginator.paginate.return_value = [{"RequestedQuotas": []}]
    sq.request_service_quota_increase.return_value = {
        "RequestedQuota": {"Id": "req-new-24", "Status": "PENDING"}
    }
    res_new = runner.request_f2_quota_idempotent(sq, desired_value=24.0)
    assert res_new["requested"] is True
    assert res_new["request_id"] == "req-new-24"
    sq.request_service_quota_increase.assert_called_once_with(
        ServiceCode="ec2", QuotaCode=runner.QUOTA_F_INSTANCES, DesiredValue=24.0
    )


def test_finally_terminates_instance_and_cleans_up_on_remote_exception(tmp_path: Path) -> None:
    ec2 = MagicMock()
    ec2.create_security_group.return_value = {"GroupId": "sg-ephemeral-123"}
    ec2.run_instances.return_value = {"Instances": [{"InstanceId": "i-deadbeef01"}]}
    ec2.describe_instances.return_value = {
        "Reservations": [{"Instances": [{"InstanceId": "i-deadbeef01", "PublicIpAddress": "198.51.100.7"}]}]
    }
    waiter = MagicMock()
    ec2.get_waiter.return_value = waiter

    report_path = tmp_path / "aws_f2_collated_report.json"

    def _boom(inst_id: str, pub_ip: str) -> dict:
        raise RuntimeError(f"Simulated Vivado/SSH failure on {inst_id} ({pub_ip})")

    with pytest.raises(RuntimeError, match="Simulated Vivado/SSH failure"):
        runner.execute_ec2_campaign(
            _mock_session(ec2),
            mode="vivado-build",
            ami_id=runner.FPGA_DEV_AMI_US_EAST_1,
            instance_type="c7i.2xlarge",
            max_usd=8.0,
            max_minutes=75.0,
            remote_work_fn=_boom,
            report_out=report_path,
            poll_interval_s=10.0,
        )

    ec2.terminate_instances.assert_called_once_with(InstanceIds=["i-deadbeef01"])
    ec2.delete_security_group.assert_called_once_with(GroupId="sg-ephemeral-123")
    ec2.delete_key_pair.assert_called_once()
    collated = json.loads(report_path.read_text(encoding="utf-8"))
    assert collated["all_instances_terminated"] is True
    assert "i-deadbeef01" in collated["terminated_instance_ids"]
    assert "Simulated Vivado/SSH failure" in collated["error"]


def test_budget_watchdog_aborts_and_terminates_on_cap_breach(tmp_path: Path) -> None:
    ec2 = MagicMock()
    ec2.create_security_group.return_value = {"GroupId": "sg-wd-99"}
    ec2.run_instances.return_value = {"Instances": [{"InstanceId": "i-watchdog01"}]}
    ec2.describe_instances.return_value = {
        "Reservations": [{"Instances": [{"InstanceId": "i-watchdog01", "PublicIpAddress": "198.51.100.9"}]}]
    }
    ec2.get_waiter.return_value = MagicMock()

    report_path = tmp_path / "watchdog_report.json"

    def _slow_work(inst_id: str, pub_ip: str) -> dict:
        time.sleep(0.08)
        return {"inst": inst_id}

    res = runner.execute_ec2_campaign(
        _mock_session(ec2),
        mode="f2-hardware",
        ami_id=runner.FPGA_DEV_AMI_US_EAST_1,
        instance_type="f2.6xlarge",
        max_usd=0.000001,  # Tiny cap so watchdog trips immediately
        max_minutes=75.0,
        remote_work_fn=_slow_work,
        report_out=report_path,
        poll_interval_s=0.01,
    )
    assert res["watchdog_triggered"] is True
    assert "budget_cap_reached" in res["watchdog_reason"]
    assert res["all_instances_terminated"] is True
    ec2.terminate_instances.assert_called_once_with(InstanceIds=["i-watchdog01"])


def test_dry_run_zero_cost_and_managed_s3_create_afi(tmp_path: Path) -> None:
    dry = runner.run_dry_run("us-east-1", "vivado-build", max_usd=8.0, max_minutes=75.0)
    assert dry["billed_usd"] == 0.0
    assert dry["within_cap"] is True
    assert dry["watchdog_self_test_passed"] is True

    dcp = tmp_path / "cl_eml_vu47p.tar"
    dcp.write_bytes(b"mock-dcp-tarball")
    s3 = MagicMock()
    ec2 = MagicMock()
    ec2.create_fpga_image.return_value = {
        "FpgaImageId": "afi-0123456789abcdef0",
        "FpgaImageGlobalId": "agfi-0123456789abcdef0",
    }
    res = runner.upload_dcp_and_create_afi(
        _mock_session(ec2, s3_client=s3),
        bucket="eml-fpga-artifacts",
        dcp_tarball=dcp,
        s3_key="dcp/cl_eml_vu47p.tar",
    )
    s3.upload_file.assert_called_once_with(str(dcp), "eml-fpga-artifacts", "dcp/cl_eml_vu47p.tar")
    assert res["fpga_image_id"] == "afi-0123456789abcdef0"


def test_imdsv2_required_and_cidr_32_ssh_ingress_and_bundle_tarball(tmp_path: Path) -> None:
    ec2 = MagicMock()
    ec2.create_key_pair.return_value = {"KeyMaterial": "-----BEGIN RSA PRIVATE KEY-----\nmock\n"}
    ec2.create_security_group.return_value = {"GroupId": "sg-imdsv2-01"}
    ec2.run_instances.return_value = {"Instances": [{"InstanceId": "i-imdsv2-01"}]}
    ec2.describe_instances.return_value = {
        "Reservations": [{"Instances": [{"InstanceId": "i-imdsv2-01", "PublicIpAddress": "203.0.113.42"}]}]
    }
    ec2.get_waiter.return_value = MagicMock()

    seen_key = {"exists": False}

    def _check_key(inst_id: str, pub_ip: str, key_file: Path) -> dict:
        seen_key["exists"] = key_file.exists() and (key_file.stat().st_mode & 0o777) == 0o600
        return {"ok": True}

    res = runner.execute_ec2_campaign(
        _mock_session(ec2),
        mode="vivado-build",
        ami_id=runner.FPGA_DEV_AMI_US_EAST_1,
        instance_type="c7i.2xlarge",
        max_usd=8.0,
        max_minutes=60.0,
        remote_work_fn=_check_key,
        ssh_cidr="203.0.113.5/32",
    )
    assert seen_key["exists"] is True
    assert res["all_instances_terminated"] is True

    # Verify IMDSv2 required on run_instances
    run_kwargs = ec2.run_instances.call_args.kwargs
    assert run_kwargs["MetadataOptions"]["HttpTokens"] == "required"
    assert run_kwargs["InstanceInitiatedShutdownBehavior"] == "terminate"

    # Verify /32 least-privilege SSH ingress rule
    sg_kwargs = ec2.authorize_security_group_ingress.call_args.kwargs
    assert sg_kwargs["GroupId"] == "sg-imdsv2-01"
    assert sg_kwargs["IpPermissions"][0]["IpRanges"][0]["CidrIp"] == "203.0.113.5/32"

    # Verify compact bundle tarball builds cleanly under 5 MB and includes both eml_fpga v2 and eml_training
    tar_out = runner.create_fpga_bundle_tarball(tmp_path / "bundle.tar.gz")
    assert tar_out.exists()
    assert 10_000 < tar_out.stat().st_size < 5_000_000
    import tarfile
    with tarfile.open(tar_out, "r:gz") as tf:
        names = set(tf.getnames())
    assert "hardware/eml_fpga/aws_f2_v2/run_remote_aws_f2_v2.sh" in names
    assert "hardware/eml_fpga/aws_f2_v2/build_vu47p_b1_b2_and_trapfree_vivado.tcl" in names
    assert "hardware/eml_fpga/aws_f2_v2/tb_fused_lane_saif_xsim.v" in names
    assert "hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v" in names
    assert "hardware/eml_training/integrated_b1_b2/eml_hbm2_b1_b2_trainer_top.v" in names


def test_quota_free_vivado_v2_signoff_and_spot_f1_f2_routing(tmp_path: Path) -> None:
    # 1. Quota-free vivado-v2-signoff dry-run uses r7i.2xlarge (Standard 8-vCPU quota, 0 F2 quota required)
    dry_v2 = runner.run_dry_run("us-east-1", "vivado-v2-signoff", max_usd=2.0, max_minutes=60.0)
    assert dry_v2["instance_type"] == "r7i.2xlarge"
    assert dry_v2["f2_quota_required"] is False
    assert dry_v2["within_cap"] is True

    # 2. Spot F1 (8 vCPU) routing passes Spot InstanceMarketOptions without On-Demand F quota
    ec2 = MagicMock()
    ec2.describe_images.return_value = {
        "Images": [{"ImageId": runner.FPGA_DEV_AMI_US_EAST_1, "Name": "FPGA Developer AMI 1.19.5"}]
    }
    ec2.create_key_pair.return_value = {"KeyMaterial": "mock"}
    ec2.create_security_group.return_value = {"GroupId": "sg-spot-01"}
    ec2.run_instances.return_value = {"Instances": [{"InstanceId": "i-spotf101"}]}
    ec2.describe_instances.return_value = {
        "Reservations": [{"Instances": [{"InstanceId": "i-spotf101", "PublicIpAddress": "198.51.100.55"}]}]
    }
    ec2.get_waiter.return_value = MagicMock()

    sq = MagicMock()

    def _get_quota(ServiceCode: str, QuotaCode: str):
        mapping = {
            runner.QUOTA_F_INSTANCES: 0.0,
            runner.QUOTA_F_SPOT_INSTANCES: 8.0,
            runner.QUOTA_STANDARD_INSTANCES: 8.0,
        }
        return {"Quota": {"QuotaCode": QuotaCode, "Value": mapping[QuotaCode]}}

    sq.get_service_quota.side_effect = _get_quota
    sess = _mock_session(ec2, sq)

    pre = runner.run_preflight(sess)
    assert pre["quotas"]["f2_6xlarge_ready"] is False
    assert pre["quotas"]["f1_spot_8vcpu_ready"] is True
    assert pre["quotas"]["vivado_v2_signoff_zero_f2_quota_ready"] is True

    res_spot = runner.execute_ec2_campaign(
        sess,
        mode="f2-hardware",
        ami_id=runner.FPGA_DEV_AMI_US_EAST_1,
        instance_type="f1.2xlarge",
        max_usd=3.0,
        max_minutes=30.0,
        remote_work_fn=lambda inst, ip, kf: {"spot_ok": True},
        report_out=tmp_path / "spot_report.json",
        use_spot=True,
    )
    assert res_spot["all_instances_terminated"] is True
    run_kwargs = ec2.run_instances.call_args.kwargs
    assert run_kwargs["InstanceMarketOptions"]["MarketType"] == "spot"
    assert run_kwargs["InstanceType"] == "f1.2xlarge"
