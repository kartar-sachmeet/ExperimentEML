"""Tests for eml.gpu_async_miner (vectorized splitmix64 hashing + async producer/verifier)."""
from __future__ import annotations

import json
import numpy as np
import torch

from eml.gpu_async_miner import AsyncGpuMiner, run_async_discovery, torch_value_keys
from eml.keys import value_keys


def test_torch_value_keys_matches_numpy_reference():
    rng = np.random.default_rng(123)
    arr = rng.uniform(-3.0, 3.0, (16, 6)) + 1j * rng.uniform(-3.0, 3.0, (16, 6))
    arr[0] = arr[5]  # exact collision pair
    np_k = value_keys(arr, bits=28)
    th_k = torch_value_keys(torch.as_tensor(arr, dtype=torch.complex128), bits=28).numpy()
    assert np_k.shape == th_k.shape == (16,)
    assert th_k[0] == th_k[5]
    assert np.array_equal(np_k, th_k)


def test_async_gpu_miner_produces_stream_and_heartbeat(tmp_path):
    summary = run_async_discovery(
        duration_s=5.0,
        device="cpu",
        workers=2,
        out_dir=tmp_path,
        check_ruler=False,
        enable_neural=False,
        heartbeat_interval_s=1.0,
    )
    assert summary["status"] == "completed"
    assert summary["terms_evaluated"] >= 50
    assert summary["counts"]["verified"] >= 1
    assert summary["counts"]["arb_passed"] >= 1
    assert len(summary["mod2pi_identities"]) >= 1
    assert (tmp_path / "heartbeat.json").exists()
    assert (tmp_path / "identities_stream.jsonl").exists()
    hb = json.loads((tmp_path / "heartbeat.json").read_text())
    assert hb["status"] == "completed"
    assert hb["counts"]["verified"] == summary["counts"]["verified"]
