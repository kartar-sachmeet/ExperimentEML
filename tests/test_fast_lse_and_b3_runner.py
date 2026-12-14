"""Pytest suite for Flash-LSE Signed4/Tropical kernels, EML gate accounting, and B3 RunPod runner."""
from __future__ import annotations

import json
import math
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import pytest
import torch

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from experiments.eml_lm_scaling.fast_lse_kernel import (
    FastSigned4Linear,
    benchmark_peak_memory,
    flash_signed4,
    flash_tropical_content_score,
    signed4_reference,
    tropical_content_reference,
)
from experiments.eml_lm_scaling.eml_gate_accounting import (
    EmlLmConfig,
    PureEmlDagSlice,
    analyze_eml_lm,
    measure_primitive_gate_costs,
    scaling_ladder_presets,
    signed4_forward_eml_gates,
)
import runpod_b3_scaling_campaign as b3


# ---------------------------------------------------------------------------
# 1. Flash-LSE Signed4 & Tropical Content Kernel Tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("dtype,tol", [(torch.float32, 1e-6), (torch.float64, 1e-12)])
def test_flash_signed4_forward_and_backward_match_reference(dtype, tol):
    gen = torch.Generator().manual_seed(42)
    B, T, D_in, D_out = 2, 7, 19, 13
    x_ref = torch.randn(B, T, D_in, dtype=dtype, generator=gen, requires_grad=True)
    A_ref = (torch.randn(D_out, D_in, dtype=dtype, generator=gen) * 0.4).requires_grad_(True)
    B_ref = (torch.randn(D_out, D_in, dtype=dtype, generator=gen) * 0.4).requires_grad_(True)
    C_ref = (torch.randn(D_out, D_in, dtype=dtype, generator=gen) * 0.4).requires_grad_(True)
    D_ref = (torch.randn(D_out, D_in, dtype=dtype, generator=gen) * 0.4).requires_grad_(True)
    b_ref = torch.randn(D_out, dtype=dtype, generator=gen, requires_grad=True)

    x_fl = x_ref.detach().clone().requires_grad_(True)
    A_fl = A_ref.detach().clone().requires_grad_(True)
    B_fl = B_ref.detach().clone().requires_grad_(True)
    C_fl = C_ref.detach().clone().requires_grad_(True)
    D_fl = D_ref.detach().clone().requires_grad_(True)
    b_fl = b_ref.detach().clone().requires_grad_(True)

    y_ref = signed4_reference(x_ref, A_ref, B_ref, C_ref, D_ref, b_ref)
    y_fl = flash_signed4(x_fl, A_fl, B_fl, C_fl, D_fl, b_fl, n_tile=5, o_tile=4, i_tile=6)

    assert torch.max(torch.abs(y_fl - y_ref)).item() < tol

    grad_out = torch.randn_like(y_ref)
    y_ref.backward(grad_out)
    y_fl.backward(grad_out)

    for g_fl, g_ref in (
        (x_fl.grad, x_ref.grad),
        (A_fl.grad, A_ref.grad),
        (B_fl.grad, B_ref.grad),
        (C_fl.grad, C_ref.grad),
        (D_fl.grad, D_ref.grad),
        (b_fl.grad, b_ref.grad),
    ):
        assert g_fl is not None and g_ref is not None
        assert torch.max(torch.abs(g_fl - g_ref)).item() < tol


def test_flash_signed4_autograd_gradcheck_float64():
    torch.manual_seed(7)
    x = torch.randn(4, 5, dtype=torch.float64, requires_grad=True)
    A = (torch.randn(3, 5, dtype=torch.float64) * 0.3).requires_grad_(True)
    B = (torch.randn(3, 5, dtype=torch.float64) * 0.3).requires_grad_(True)
    C = (torch.randn(3, 5, dtype=torch.float64) * 0.3).requires_grad_(True)
    D = (torch.randn(3, 5, dtype=torch.float64) * 0.3).requires_grad_(True)
    bias = torch.randn(3, dtype=torch.float64, requires_grad=True)

    ok = torch.autograd.gradcheck(
        lambda x_, A_, B_, C_, D_, b_: flash_signed4(x_, A_, B_, C_, D_, b_, n_tile=2, o_tile=2, i_tile=3),
        (x, A, B, C, D, bias),
        eps=1e-6,
        atol=1e-8,
        rtol=1e-7,
    )
    assert ok is True


def test_flash_tropical_content_score_exact_and_gradcheck():
    torch.manual_seed(11)
    q = torch.randn(2, 2, 5, 4, dtype=torch.float64, requires_grad=True)
    k = torch.randn(2, 2, 5, 4, dtype=torch.float64, requires_grad=True)

    ref = tropical_content_reference(q, k)
    fl = flash_tropical_content_score(q, k, q_tile=2, k_tile=3)
    assert torch.max(torch.abs(fl - ref)).item() < 1e-12

    ok = torch.autograd.gradcheck(
        lambda q_, k_: flash_tropical_content_score(q_, k_, q_tile=2, k_tile=3),
        (q, k),
        eps=1e-6,
        atol=1e-8,
        rtol=1e-7,
    )
    assert ok is True


def test_fast_signed4_linear_module():
    torch.manual_seed(3)
    layer = FastSigned4Linear(16, 12, n_tile=4, o_tile=4, i_tile=8)
    x = torch.randn(2, 6, 16, requires_grad=True)
    y = layer(x)
    assert y.shape == (2, 6, 12)
    y.sum().backward()
    assert x.grad is not None and torch.all(torch.isfinite(x.grad))
    for p in layer.parameters():
        assert p.grad is not None and torch.all(torch.isfinite(p.grad))


def test_flash_signed4_peak_memory_reduction_gt_15x():
    stats = benchmark_peak_memory(N=512, D_in=512, D_out=512, dtype=torch.float32, n_tile=32, o_tile=32, i_tile=64)
    assert stats["peak_memory_reduction_x"] > 15.0
    assert stats["analytical_reduction_x"] > 15.0


# ---------------------------------------------------------------------------
# 2. Pure-EML Gate Accounting & Gate-0 Audit Tests
# ---------------------------------------------------------------------------


def test_pure_eml_dag_slice_matches_symbolic_gate_count_and_gate0_safe():
    prim = measure_primitive_gate_costs()
    d_in, d_out = 3, 2
    dag = PureEmlDagSlice()
    outs, compiled_gates = dag.signed4_slice(d_in, d_out)
    assert len(outs) == d_out

    symbolic_gates = signed4_forward_eml_gates(d_in, d_out, prim)
    # Compiled DAG hash-conses shared subexpressions (e.g., ln_pos(eml(x_i, anchor_c))) across outputs
    assert compiled_gates <= symbolic_gates
    assert compiled_gates >= int(0.75 * symbolic_gates)

    # Gate-0 audit on realistic bounded inputs
    n_vars = d_in + d_out * (4 * d_in + 1)
    var_vals = [0.25 * ((i % 5) - 2) for i in range(n_vars)]
    audit = dag.audit_gate0_eval(var_vals)
    assert audit["gate0_safe"] is True
    assert audit["gate0_violations"] == 0
    assert audit["min_log_arg"] > 0.0


def test_eml_gate_accounting_scaling_ladder_25k_to_1b():
    presets = scaling_ladder_presets()
    reports = [analyze_eml_lm(cfg) for cfg in presets]
    params = [r["total_params"] for r in reports]
    assert params == sorted(params)
    assert params[0] < 50_000
    assert params[-1] > 500_000_000

    # At 100M scale, Flash-LSE must slash activation tape by > 50x vs naive 3D broadcast
    rep_100m = next(r for r in reports if r["config"]["name"] == "eml-100m")
    assert rep_100m["activation_memory_reduction_x"] > 50.0
    assert rep_100m["fwd_eml_gates_per_token"] > 0
    assert rep_100m["b1_adjoint_ops_per_token"] > 0
    assert rep_100m["b1_shift_adamw_ops_per_step"] == 6 * rep_100m["total_params"]
    assert rep_100m["hbm2_roofline_ms_per_step"] > 0.0


# ---------------------------------------------------------------------------
# 3. Multi-GPU RunPod B3 Scaling Campaign Orchestrator Tests (Mocked, $0)
# ---------------------------------------------------------------------------


def test_b3_runner_dry_run_cli_and_budget_cap():
    proc = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "runpod_b3_scaling_campaign.py"), "--dry-run", "--max-usd", "8.00"],
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(proc.stdout)
    assert data["mode"] == "dry_run"
    assert data["billed_usd"] == 0.0
    assert data["planned_cost_usd"] <= 8.00
    assert data["watchdog_self_test_passed"] is True
    assert data["parallel_thread_executor"] is True
    assert data["immediate_per_pod_auto_shutdown"] is True
    assert len(data["pods"]) == 4
    assert any(p["pod_id"] == "f3vfep79ilxllt" for p in data["pods"])
    assert any(p["pod_id"] == "u84lvt44rg70qm" for p in data["pods"])


def test_b3_runner_mocked_parallel_lifecycle_and_zero_leak_shutdown(tmp_path: Path):
    """Mocked RunPod lifecycle verifies PUBLIC_KEY injection, error safety, and 0 active pods after exit."""
    priv = tmp_path / "id_ed25519_mock"
    pub = tmp_path / "id_ed25519_mock.pub"
    priv.write_text("MOCK_PRIVATE_KEY\n", encoding="utf-8")
    pub.write_text("ssh-ed25519 AAAAC3NzaC1lZDI1NTE5MOCK test@eml\n", encoding="utf-8")

    started_ids = []
    created_calls = []
    stopped_ids = []
    terminated_ids = []

    class MockRpm:
        @staticmethod
        def _load_api_key():
            return "MOCK_API_KEY"

        @staticmethod
        def start_pod(pid, api_key):
            started_ids.append(pid)
            return {"id": pid}

        @staticmethod
        def create_pod(api_key, *, name, gpu_type, public_ssh_key):
            cid = f"eph-{len(created_calls) + 1}"
            created_calls.append({"id": cid, "name": name, "gpu_type": gpu_type, "public_ssh_key": public_ssh_key})
            return {"id": cid, "cost": 1.10}

        @staticmethod
        def get_pod(pid, api_key):
            return {"id": pid, "cost": 0.89, "desiredStatus": "RUNNING", "runtime": {"ports": []}}

        @staticmethod
        def ssh_endpoint(pod_json):
            return {"status": "RUNNING", "host": "ssh.runpod.io", "port": 22, "username": f"{pod_json['id']}-u"}

        @staticmethod
        def stop_pod(pid, api_key):
            stopped_ids.append(pid)
            return {"id": pid, "status": "EXITED"}

        @staticmethod
        def terminate_pod(pid, api_key):
            terminated_ids.append(pid)
            return {"id": pid, "status": "TERMINATED"}

        @staticmethod
        def list_pods(api_key):
            return {
                "pods": [
                    {"id": "f3vfep79ilxllt", "name": "persist-1", "status": "EXITED"},
                    {"id": "eph-1", "name": "eph-1", "status": "TERMINATED"},
                ]
            }

    def mock_runner(cmd, **kwargs):
        cmd_str = cmd if isinstance(cmd, str) else " ".join(cmd)
        if "echo READY" in cmd_str:
            return SimpleNamespace(returncode=0, stdout="READY\n", stderr="")
        if "b3-large-50m" in cmd_str and "run_scaling_sweep" in cmd_str:
            raise RuntimeError("Simulated mid-training GPU OOM")
        return SimpleNamespace(returncode=0, stdout="OK\n", stderr="")

    pods = [
        b3.ScalingPodSpec("b3-small-1m-5m", ("1m",), "NVIDIA GeForce RTX 4090", 0.89, 30.0, pod_id="f3vfep79ilxllt", ephemeral=False),
        b3.ScalingPodSpec("b3-large-50m", ("50m",), "NVIDIA L40S", 1.14, 30.0, pod_id=None, ephemeral=True, fallback_gpus=("NVIDIA L40S",)),
    ]

    ledger = b3.run_execute(
        pods,
        max_usd=8.00,
        ssh_key_arg=str(priv),
        results_dir=tmp_path / "results",
        rpm_mod=MockRpm,
        runner=mock_runner,
        poll_sleep_s=0.0,
        audit_sleep_s=0.0,
    )

    assert "f3vfep79ilxllt" in started_ids
    assert len(created_calls) == 1
    assert "ssh-ed25519" in created_calls[0]["public_ssh_key"]
    assert "f3vfep79ilxllt" in stopped_ids
    assert "eph-1" in terminated_ids
    assert ledger["mode"] == "execute"
    assert (tmp_path / "results" / "b3_execution_ledger.json").exists()


def test_b3_power_law_collation(tmp_path: Path):
    # Synthetic exact power law L(N) = 10 * N^(-0.15)
    for n in (1_000_000, 10_000_000, 100_000_000):
        loss = 10.0 * (n ** -0.15)
        (tmp_path / f"scale_{n}.json").write_text(
            json.dumps({"total_params": n, "val_loss": loss}), encoding="utf-8"
        )
    summary = b3.collate_b3_results(tmp_path)
    assert summary["n_records"] == 3
    assert summary["power_law_fit"] is not None
    assert abs(summary["power_law_fit"]["alpha_exponent"] - 0.15) < 1e-4


def test_upload_whitelist_includes_b1_hex_roms_and_all_exist():
    for hex_name in ("log.hex", "exp.hex", "bias1.hex", "bias2.hex"):
        rel = f"hardware/eml_training/b1_gpt_barrel_backward/{hex_name}"
        assert rel in b3.UPLOAD_WHITELIST
        assert (REPO_ROOT / rel).is_file()


def test_run_scaling_sweep_cli_end_to_end_local_cpu(tmp_path: Path):
    """Execute the exact run_scaling_sweep CLI entrypoint used by RunPod workers locally on CPU."""
    out_shard = tmp_path / "shard_local.json"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "experiments.eml_lm_scaling.run_scaling_sweep",
            "--output",
            str(out_shard),
            "--micro",
            "--rungs",
            "0",
            "1",
            "--architectures",
            "PureEMLLM",
            "PureEMLLM_ShiftAdamW",
            "--budgets",
            "64",
            "--batch",
            "2",
            "--context",
            "16",
            "--val-tokens",
            "32",
            "--math-docs",
            "64",
            "--bootstrap",
            "4",
            "--device",
            "cpu",
        ],
        cwd=str(REPO_ROOT),
        check=True,
        capture_output=True,
        text=True,
    )
    assert out_shard.is_file()
    summary = b3.collate_b3_results(tmp_path)
    assert summary["n_records"] == 4


def test_shift_adamw_1m_params_speed_and_torch_parity():
    """Verify fused C99 ShiftAdamW matches vectorized torch path bit-for-bit and runs fast on 1M params."""
    import time
    from experiments.eml_lm_scaling.optimizer import HardwareOptimizerEmulation

    gen = torch.Generator().manual_seed(123)
    w0 = torch.randn(4096, dtype=torch.float32, generator=gen)
    g0 = torch.randn(4096, dtype=torch.float32, generator=gen)
    m0 = torch.zeros_like(w0)
    v0 = torch.zeros_like(w0)
    cfg = dict(lr=2**-10, k_wd=17, eps=2**-24)

    w_c, m_c, v_c = HardwareOptimizerEmulation.update(w0, g0, m0, v0, 5, cfg)
    w_t, m_t, v_t = HardwareOptimizerEmulation._update_torch(w0, g0, m0, v0, 5, cfg)
    assert torch.equal(w_c.view(torch.int32), w_t.view(torch.int32))
    assert torch.equal(m_c.view(torch.int32), m_t.view(torch.int32))
    assert torch.equal(v_c.view(torch.int32), v_t.view(torch.int32))

    # Speed test on 1,000,000 parameters
    p = torch.randn(1_000_000, dtype=torch.float32, requires_grad=True)
    p.grad = torch.randn(1_000_000, dtype=torch.float32)
    opt = HardwareOptimizerEmulation([p], lr=2**-10)
    opt.step()  # warmup
    t0 = time.perf_counter()
    for _ in range(5):
        opt.step()
    ms_per_step = (time.perf_counter() - t0) / 5.0 * 1000.0
    assert ms_per_step < 50.0, f"ShiftAdamW 1M-param step too slow: {ms_per_step:.2f} ms"
