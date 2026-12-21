"""Release checks for the common bandwidth cap and offline board memory layout."""

import json
from pathlib import Path

import pytest

from hardware.r1_f2.stage import FILES, GIB, layout
from hardware.r1_f2.stage import verify as verify_files
from hardware.r1_parallel.fixed import verify


def test_plan():
    plan = layout()
    assert plan["kv_bytes"] == 14 * GIB
    assert [item["offset"] for item in plan["loads"]] == [0, 2 * GIB, 16 * GIB]
    assert plan["loads"][-1]["zero_pad"] == 24
    assert plan["kv_bytes"] + sum(f[3] for f in FILES[:2]) > 16 * GIB


@pytest.mark.parametrize("space,base", [("DDR", 0), ("HBM", 1), ("HBM", 16 * GIB)])
def test_bad_layout(space, base):
    with pytest.raises(ValueError):
        layout([("test", space, base, 64, "")])


def test_partial_image(tmp_path):
    (tmp_path / "channel0.bin").write_bytes(b"truncated")
    with pytest.raises(ValueError, match="size mismatch"):
        verify_files(tmp_path, tmp_path)


@pytest.fixture
def report():
    return json.loads(Path("docs/research/r1_fixed.json").read_text())


def test_fixed(report):
    verify(report)


@pytest.mark.parametrize("width", ["64", "128"])
@pytest.mark.parametrize(
    "path,value",
    [
        (("memory", "peak_beats"), 3),
        (("memory", "capped"), 0),
        (("memory", "deferred_cycles"), 0),
        (("cells", "DSP48E2"), 1),
        (("states", "19"), 1),
        (("steps", 0, "token"), 151649),
        (("steps", 1, "layers", 27), "0" * 64),
        (("steps", 0, "logits"), "0" * 64),
        (("emits", 0, 1), 42256791),
        (("cycles",), 1),
    ],
)
def test_corruption(report, width, path, value):
    node = report[width]
    for part in path[:-1]:
        node = node[part]
    node[path[-1]] = value
    with pytest.raises(ValueError):
        verify(report)


def test_board_rehearsal():
    root = Path("docs/research")
    plan = json.loads((root / "r1_f2_plan.json").read_text())
    assert plan == layout()
    *trace, summary = (root / "r1_f2_replay.txt").read_text().splitlines()
    assert summary == (
        "PASS cycles 119239476 tokens 692 151649 beats 169027168 "
        "constant_lines 237651 KV 7168 10752"
    )
    assert len(trace) == 12
    lines = beats = 0
    for i, row in enumerate(trace):
        clock, tick, label, line, unit, beat = row.split()
        assert (clock, label, unit) == ("cycle", "lines", "beats")
        assert int(tick) == i * 10000000
        assert lines <= int(line) <= 237651
        assert beats <= int(beat) <= plan["weight_beats"]
        lines, beats = int(line), int(beat)
