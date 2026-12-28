"""Matched Direct32-Log8 v2 simulation, traffic, profile and resource checks."""
import json
import os
from pathlib import Path
import shutil
import subprocess

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
RTL = ROOT / "hardware/r1_f2/log8"
REPORT = ROOT / "docs/research/R1_DIRECT32_LOG8_V2.json"


@pytest.mark.skipif(not shutil.which("iverilog") or not shutil.which("vvp"), reason="needs Icarus")
def test_pair_pipeline(tmp_path):
    binary = tmp_path / "pair"
    subprocess.run(["iverilog", "-g2012", "-DR1_LOG8_K2", "-s", "test_pair", "-o", binary,
                    "hardware/r1_local/pe.sv", RTL / "core.sv", RTL / "test_pair.sv"], check=True)
    assert "PASS K2 pipeline" in subprocess.check_output(["vvp", binary], text=True)


@pytest.mark.skipif(not shutil.which("iverilog") or not shutil.which("vvp"), reason="needs Icarus")
@pytest.mark.parametrize("flags", [[], ["-DR1_SCRATCH_L2"]])
def test_vector(tmp_path, flags):
    torch = pytest.importorskip("torch")
    from experiments.eml_lm_scaling.qwen_integer import Integer

    rng = np.random.default_rng(37)
    x = rng.integers(-2**36, 2**36, size=1536)
    w = rng.integers(-2**32, 2**32, size=1536)
    x[::7], w[::11] = 0, 0
    x[1:5] = [1, -1, 2**45, -(2**44)]
    for name, values in (("x", x), ("coeff", w)):
        np.savetxt(tmp_path / f"{name}.hex", values.view("uint64"), fmt="%016x")
    (tmp_path / "hardware").symlink_to(ROOT / "hardware")
    subprocess.run(["iverilog", "-g2012", *flags, "-s", "test_vector", "-o", tmp_path / "test",
                    "hardware/qwen_fixed/qf_pe.v", "hardware/qwen_stream/stream.sv",
                    RTL / "vector.sv", RTL / "test_vector.sv"], check=True)
    output = subprocess.check_output(["vvp", "test"], cwd=tmp_path, text=True).splitlines()
    assert output[-1] == "PASS vector"
    ref = Integer(1)
    x, w = torch.from_numpy(x), torch.from_numpy(w)
    norm = ref.rms(x[None], w)[0]
    peer = x.view(-1, 128).roll(64, 1)
    peer[:, :64].neg_()
    rot = ref.op(x.view(-1, 128), w[:128], 1) + ref.op(peer, w[128:256], 1)
    expected = torch.cat([norm, rot.flatten(), rot.flatten()[:256], torch.zeros_like(x)])
    np.testing.assert_array_equal(list(map(int, output[:-1])), expected.numpy())


@pytest.mark.skipif(not shutil.which("verilator"), reason="needs Verilator")
def test_batch(tmp_path):
    subprocess.run(["bash", RTL / "batch.sh", tmp_path], check=True)
    for n in (1, 4):
        rows = (tmp_path / f"b{n}.txt").read_text().splitlines()
        assert len(rows) == 4
        for i, line in enumerate(rows):
            d = 1536 if i < 2 else 8960
            clocks = [977, 1279, 5079, 6644][i]
            assert line == (f"batch {n} depth {d} stalls {i%2} clocks {clocks} "
                            f"beats {d+4} issues {d//2} dots {32*n}")


def test_build_selection(tmp_path):
    env = dict(os.environ, R1_BANKS="16", R1_PAGED="1", R1_SHARED="1", R1_SHORT="1",
               R1_VECTOR="1", R1_BUFFERED="0")
    for v1, v2 in (("0", "0"), ("1", "0"), ("1", "1"), ("0", "1")):
        result = subprocess.run(["hardware/r1_system/build.sh", tmp_path, "f2-list"],
                                env=dict(env, R1_LOG8=v1, R1_LOG8_V2=v2),
                                capture_output=True, text=True)
        if (v1, v2) == ("0", "1"):
            assert result.returncode == 2 and "requires Log8" in result.stderr
            continue
        result.check_returncode()
        files = result.stdout.splitlines()
        assert ("-DR1_LOG8" in files) == (v1 == "1")
        for item in ("-DR1_LOG8_K2", "-DR1_LOG8_V2", "hardware/r1_f2/log8/vector.sv"):
            assert (item in files) == (v2 == "1")


def test_replay_evidence():
    data = json.loads(REPORT.read_text())
    control = json.loads(REPORT.with_name(data["control"]).read_text())["direct32_log8"]
    system, atg = data["system"], data["atg"]
    assert system["trace_sha256"] == control["system"]["trace_sha256"]
    assert [step["token"] for step in system["steps"]] == atg["tokens"] == [692, 151649]
    for step, old in zip(system["steps"], control["system"]["steps"], strict=True):
        assert len(step["layers"]) == 28 and step["layers"] == old["layers"]
        assert step["logits"] == old["logits"]
    assert (system["kv_written"], system["kv_read"]) == (7168, 10752)
    for mode in ("system", "atg"):
        result = data[mode]
        assert result["port_beats"] == control[mode]["port_beats"]
        assert result["weight_beats"] == sum(result["port_beats"]) == 96672352
        assert 0 < result["cycles"] < control[mode]["cycles"]
    assert 0 < atg["fault_cycles"]["rom"] < atg["fault_cycles"]["weight"]
    for name, expected in (("v1", 30725720), ("v2", system["cycles"])):
        p = data["profiles"][name]
        op, state, buckets = p["opcode"], p["state"], p["buckets"]
        assert p["cycles"] == sum(op.values()) == sum(state.values()) == sum(buckets.values()) == expected
        assert state["18"] == 3226
        assert buckets["bank"] == state["18"] + state["19"]
        assert buckets["preload"] == state["14"]
        assert buckets["rms"] == op["NORM"] + op["POST"] + op["FINAL_NORM"]
        assert buckets["rope"] == op["ROTQ"] + op["ROTK"]
    v1, v2 = (data["profiles"][k]["buckets"] for k in ("v1", "v2"))
    assert v1["preload"] - v2["preload"] == 56 * (8960 + 9)
    for key in ("bank", "rms", "rope"):
        assert v2[key] < v1[key]


def test_bank_evidence():
    data = json.loads(REPORT.read_text())
    old = json.loads(REPORT.with_name(data["control"]).read_text())["direct32_log8"]
    assert data["projection_sha256"] == old["projection_sha256"]
    for job, base in zip(data["projections"], old["projections"], strict=True):
        for key in ("depth", "rows", "stalls", "ports", "beats"):
            assert job[key] == base[key]
        assert job["clocks"] < base["clocks"]
    assert len(data["batches"]) == 2
    for one, four in zip(*data["batches"], strict=True):
        assert one["issues"] * 2 == one["depth"] == one["beats"] - 4
        assert one["dots"] == 32 and four == dict(one, batch=4, dots=128)
    maps = data["mappings"]
    for area in maps.values():
        for kind in ("LUT", "FD", "DSP"):
            assert area[kind] == sum(n for k, n in area["primitives"].items() if k.startswith(kind))
        assert area["DSP"] == 0
    assert 8924 < maps["k2"]["LUT"] < 33815
    assert maps["k2"]["primitives"]["URAM288"] == 10
    assert maps["b4"]["primitives"]["URAM288"] == 16
