"""Parallel RTL evidence must identify changed outputs and impossible budgets."""

import json
from pathlib import Path

import pytest

from hardware.r1_parallel.evidence import (
    TERMS,
    bank_cycles,
    hardwire,
    validate_parallel,
)

ROOT = Path(__file__).resolve().parents[1] / "docs/research"


def archived():
    return tuple(
        json.loads((ROOT / f"r1_{name}.json").read_text())
        for name in ("parallel", "system")
    )


def test_fixed_weights_keep_the_issue_cost():
    assert TERMS == 1_543_569_408
    model = hardwire(173_857_540, 49_797_935, 1)
    assert model["issue_per_decision"] == 48_236_544
    assert model["speedup_same_lanes"] == pytest.approx(1.01829, rel=1e-5)
    assert model["speedup_instant_projections"] == pytest.approx(2.34115, rel=1e-5)
    with pytest.raises(ValueError):
        hardwire(173_857_540, 48_236_543, 1)


def test_parallel_report():
    report, baseline = archived()
    validate_parallel(report, baseline)
    for b, ideal, fixed in (
        (1, 49_797_935, 49_797_935),
        (2, 25_919_156, 44_067_866),
        (4, 13_976_989, 43_745_987),
    ):
        assert bank_cycles(report["tiles"], b, "independent") == ideal
        assert bank_cycles(report["tiles"], b, "fixed_64B") == fixed
    assert report["heads"][-1]["shared"]["cycles"] == 718916
    assert report["system"]["cycles"] < baseline["cycles"]


@pytest.mark.parametrize(
    "path",
    [
        ("tiles", 3, "sha256"),
        ("tiles", 2, "cycles"),
        ("heads", 2, "shared", "reads"),
        ("system", "steps", 1, "logits"),
        ("system", "steps", 0, "layers", 15),
        ("system", "emits", 1, "bank"),
        ("system", "kv_read"),
        ("hardwire", "4", "speedup_same_lanes"),
    ],
)
def test_reject_changed_evidence(path):
    report, baseline = archived()
    obj = report
    for key in path[:-1]:
        obj = obj[key]
    obj[path[-1]] = 0
    with pytest.raises(ValueError):
        validate_parallel(report, baseline)
