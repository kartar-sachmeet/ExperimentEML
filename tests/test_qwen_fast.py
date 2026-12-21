"""Checks for the short-transfer bank and its normalized shift precondition."""

import pytest

from experiments.eml_lm_scaling.qwen_fast import RESEARCH, read, verify


def test_all_interpolated_mantissas_normalized():
    # test_qwen_tile.test_exact_rom checks the compressed representation.
    rom = RESEARCH.parents[1] / "hardware/qwen_fixed/exp.hex"
    words = rom.read_text().splitlines()
    assert len(words) == 512
    lo, hi = 1 << 32, 0
    for word in words:
        base, delta = divmod(int(word, 16), 1 << 32)
        for rem in range(512):
            m = base + ((delta * rem + 256) >> 9)
            lo, hi = min(lo, m), max(hi, m)
    assert (lo, hi) == (1 << 30, 2147477974)
    assert hi < 1 << 31


@pytest.fixture
def report():
    return read(RESEARCH / "qwen_fast.json")


def test_replay(report):
    verify(report)
    for arm, prefill in [("q32", 50718305), ("q64", 28358897)]:
        steps = report[arm]["inference"]["steps"]
        assert [s["cycles"] for s in steps] == [prefill, 16407353]
        assert [s["token_id"] for s in steps] == [20, 11]


@pytest.mark.parametrize(
    "field,reason",
    [
        ("cycles", "model cycles"),
        ("starved_cycles", "input stalls"),
        ("layer_sha256", "layer_sha256"),
        ("logits_sha256", "logits_sha256"),
        ("weight_bytes", "weight_bytes"),
        ("compared_rows", "compared_rows"),
    ],
)
def test_wrong_decode(report, field, reason):
    report["q64"]["inference"]["steps"][1][field] = 0
    with pytest.raises(ValueError, match=reason):
        verify(report)


def test_multiplier(report):
    report["q32"]["cells"]["DSP48E2"] = 1
    with pytest.raises(ValueError, match="DSP"):
        verify(report)


def test_work(report):
    report["q64"]["fixtures"]["quad"]["jitter"]["outputs"] -= 1
    with pytest.raises(ValueError, match="outputs"):
        verify(report)


def test_mapped_area(report):
    def luts(cells):
        return sum(v for k, v in cells.items() if k.startswith("LUT"))

    assert luts(report["aligners"]["tile_align"]) == 248
    assert luts(report["aligners"]["qf_mshift"]) == 424
    prior = read(RESEARCH / "qwen_wide.json")
    for arm in ("q32", "q64"):
        assert luts(report[arm]["cells"]) < luts(prior[arm]["cells"])
