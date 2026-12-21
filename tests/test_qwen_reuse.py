"""Validate recorded comparisons without a model, hardware or synthesis tools."""

import pytest

from experiments.eml_lm_scaling.qwen_reuse import RESEARCH, read, verify


@pytest.fixture
def comparison():
    return read(RESEARCH / "qwen_reuse.json")


def test_matched_replay(comparison):
    verify(comparison)
    for name in ("eml", "mac"):
        prefill, decode = comparison[name]["inference"]["steps"]
        assert prefill["load_cycles"] == 983936
        assert decode["load_cycles"] == 182144
        assert decode["weight_bytes"] == 866256384
        assert comparison[name]["cells"]["URAM288"] == 8


@pytest.mark.parametrize(
    "key",
    [
        "load_cycles",
        "cycles",
        "weight_bytes",
        "layer_sha256",
        "logits_sha256",
        "input_ids",
    ],
)
@pytest.mark.parametrize("name", ["eml", "mac"])
def test_reject_changed_results(comparison, name, key):
    comparison[name]["inference"]["steps"][1][key] = None
    with pytest.raises(ValueError):
        verify(comparison)


def test_require_physical_multipliers_in_baseline(comparison):
    comparison["mac"]["cells"]["DSP48E2"] = 0
    with pytest.raises(ValueError, match="DSP"):
        verify(comparison)


def test_reject_missing_fault_test(comparison):
    comparison["eml"]["cache_rejections"] -= 1
    with pytest.raises(ValueError, match="coverage"):
        verify(comparison)
