"""Audit recorded bank runs without proprietary tooling or a model download."""

import json
from pathlib import Path

import pytest

from experiments.eml_lm_scaling.qwen_hbm_evidence import verify


def saved():
    return json.loads(
        (
            Path(__file__).resolve().parents[1] / "docs/research/qwen_hbm.json"
        ).read_text()
    )


def test_hbm_replay():
    report = saved()
    verify(report)
    assert report["paths"] == {"baseline": [20, 84], "carry_save": [20, 59]}
    assert len(report["runs"]) == 112
    assert len(report["rejections"]) == 14
    assert sum(row[8] for row in report["runs"]) == 14336
    for step, cycles in zip(
        report["inference"]["steps"], [67415011, 21355747], strict=True
    ):
        assert step["cycles"] == cycles
        assert step["starved_cycles"] == 519 * step["commands"]


@pytest.mark.parametrize(
    "key", ["commands", "weight_bytes", "cycles", "logits_sha256", "layer_sha256"]
)
def test_reject_altered_evidence(key):
    report = saved()
    report["inference"]["steps"][1][key] = 0
    with pytest.raises(ValueError):
        verify(report)


def test_no_double_counting():
    report = saved()
    report["runs"][1] = report["runs"][0]
    with pytest.raises(ValueError, match="coverage"):
        verify(report)


def test_reject_early_reset():
    report = saved()
    report["rejections"][-1][-1] -= 1
    with pytest.raises(ValueError, match="fault drainage"):
        verify(report)
