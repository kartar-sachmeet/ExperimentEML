"""Regression checks on the three multiplier-free bank configurations."""

import pytest

from experiments.eml_lm_scaling.qwen_wide import RESEARCH, read, verify


@pytest.fixture
def report():
    return read(RESEARCH / "qwen_wide.json")


def test_full_replay(report):
    verify(report)
    prior = read(RESEARCH / "qwen_tile.json")
    for item, cycles in [
        (prior, 52880771),
        (report["q32"], 51989771),
        (report["q64"], 29630363),
    ]:
        steps = item["inference"]["steps"]
        assert [s["cycles"] for s in steps] == [cycles, 17678819]
        assert [s["token_id"] for s in steps] == [20, 11]


@pytest.mark.parametrize(
    "path,value,reason",
    [
        ("cells.DSP48E2", 1, "DSP"),
        ("cells.RAMB36E2", 16, "memory"),
        ("inference.steps.0.logits_sha256", "broken", "logits_sha256"),
        ("inference.steps.1.weight_bytes", 0, "weight_bytes"),
        ("inference.steps.0.cycles", 1, "model cycles"),
        ("activity.outputs", 512, "activity work"),
        ("fixtures.passed", 223, "coverage"),
        ("fixtures.ideal_ticks.896", 15005, "ideal command"),
        ("fixtures.quad.ideal.issues", 645120, "matched work"),
        ("fixtures.quad.blocked_sink.blocked", 0, "blocking"),
        ("fixtures.quad.ideal.including_load_and_start", 664286, "loads"),
    ],
)
def test_reject_inconsistent_evidence(report, path, value, reason):
    obj = report["q64"]
    *keys, last = path.split(".")
    for key in keys:
        obj = obj[int(key) if isinstance(obj, list) else key]
    obj[last] = value
    with pytest.raises(ValueError, match=reason):
        verify(report)


def test_input_stalls(report):
    report["q64"]["fixtures"]["quad"]["ideal"]["starved"] += 1
    with pytest.raises(ValueError, match="matched input stalls"):
        verify(report)


def test_reject_wide_without_queue():
    from experiments.eml_lm_scaling.qwen_tile import check_fixture

    with pytest.raises(ValueError, match="wide requires a queue"):
        check_fixture({}, wide=True)
