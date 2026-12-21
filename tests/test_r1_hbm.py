"""Offline evidence and transport regression checks for DeepSeek R1."""

import json
import statistics
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

import pytest
import torch

from experiments.eml_lm_scaling.r1_hbm import issue
from experiments.eml_lm_scaling.r1_hbm_evidence import SHA, verify

ROOT = Path(__file__).resolve().parents[1] / "docs/research"


def read(name):
    return json.loads((ROOT / (name + ".json")).read_text())


def test_replay():
    verify(read("r1_hbm"))


@pytest.mark.parametrize(
    "key", ["token", "cpu_digest", "bank_cycles", "rows", *range(6)]
)
def test_corrupt_step(key):
    report = read("r1_hbm")
    step = report["steps"][1]
    if isinstance(key, int):
        step["metrics"][key] += 1
    else:
        step[key] = 0
    with pytest.raises(ValueError):
        verify(report)


@pytest.mark.parametrize(
    "section,key",
    [
        ("hbm_area", "DSP48E2"),
        ("stream_area", "DSP48E2"),
        ("stream", "errors"),
        ("stream", "terms"),
    ],
)
def test_invalid_hardware(section, key):
    report = read("r1_hbm")
    report[section][key] = 1
    with pytest.raises(ValueError):
        verify(report)


def test_truncated_response():
    proc = SimpleNamespace(stdin=BytesIO(), stdout=BytesIO(bytes(1063)))
    with pytest.raises(ValueError, match="truncated"):
        issue(proc, 0, 128, torch.zeros(1536, dtype=torch.int64))


def test_forward_benchmark():
    report = read("r1_cpu_timing")
    assert report["checkpoint"] == SHA and report["token"] == 20
    assert report["inputs"] == [151646, 17, 10, 18, 28]
    assert 0 <= report["max_gap"] < 1e-9
    for mode in ("dense", "signed"):
        times = report["seconds"][mode]
        assert len(times) == 3 and min(times) > 0
        assert statistics.median(times) == report["median_seconds"][mode]


def test_projection_benchmark():
    cases = read("r1_benchmark")["cases"]
    assert len(cases) == 6
    assert {(c["m"], c["n"], c["k"]) for c in cases} == {
        (m, n, 1536) for m in (1, 16) for n in (256, 1536, 8960)
    }
    for case in cases:
        for device in ("cpu", "gpu"):
            for mode in ("dense", "online", "cached"):
                result = case[device][mode]
                assert len(result["ms"]) == 27 and min(result["ms"]) > 0
                assert result["median_ms"] == statistics.median(result["ms"])
                assert 0 <= result["relative_l2"] < 1e-4
