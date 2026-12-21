"""Local replay and performance report consistency. No GPU or weights required."""

import json
from itertools import pairwise
from pathlib import Path
from statistics import median

import pytest

from experiments.eml_lm_scaling.r1_control_evidence import verify


def read(name):
    return json.loads(
        (
            Path(__file__).resolve().parents[1]
            / "docs/research"
            / ("r1_" + name + ".json")
        ).read_text()
    )


def test_packed():
    report = read("packed")
    prior = read("benchmark")
    for k in ("token_ids", "bf16_sha256", "gpu"):
        assert report[k] == prior[k]
    for base, case in zip(prior["cases"], report["cases"], strict=True):
        for k in ("layer", "name", "m", "n", "k"):
            assert case[k] == base[k]
        for mode in ("dense", "online", "cached", "dense_bf16", "online_bf16"):
            samples = case["gpu"][mode]
            assert samples["relative_l2"] < 1e-4
            assert len(samples["ms"]) == 27 and min(samples["ms"]) > 0
            assert median(samples["ms"]) == samples["median_ms"]


@pytest.mark.parametrize("report", ["radeon", "radeon_repeat"])
def test_training(report):
    cpu = read("training")
    run = read(report)
    assert run["bf16_sha256"] == cpu["bf16_sha256"]
    assert run["ids"] == cpu["token_ids"]
    assert run["learning_rate"] == 0.01
    for name, case in zip("qkv", run["cases"], strict=True):
        assert case["name"].endswith(name + "_proj")
        for mode in ("dense", "eml"):
            samples = case["samples"][mode]
            assert len(samples) == 9
            assert case["median_ms"][mode] == median(s["ms"] for s in samples)
            losses = [s["loss"] for s in samples]
            assert all(a > b for a, b in pairwise(losses))
            for sample in samples:
                assert sample["ms"] > 0
                for key in ("y", "dx", "dw", "loss", "w_after"):
                    assert 0 <= sample["errors"][key]["relative_l2"] < 1e-4


def test_controller_report():
    verify(read("control"), read("hbm"))


@pytest.mark.parametrize("key", ["cycles", "stalls", "commands", "DSP", "token"])
def test_fault(key):
    report = read("control")
    if key == "DSP":
        report["mapping"]["DSP48E2"] = 1
    elif key == "token":
        report["arithmetic"]["steps"][1]["token"] = 0
    elif key == "commands":
        report["control"]["commands"]["8"] = 0
    else:
        report["control"][key] += 1
    with pytest.raises(ValueError):
        verify(report, read("hbm"))
