"""Check archived evidence and independently rerun all fixed array simulations."""
import json
from pathlib import Path
import shutil

import pytest

from hardware.r1_tile.array_bench import MODES, simulate


REPORT = Path(__file__).resolve().parents[1] / "hardware/r1_tile/reports/array/results.json"


@pytest.mark.parametrize("pipe", [False, True])
def test_array_accounting(pipe):
    results = json.loads(REPORT.read_text())
    ii = 17 if pipe else 16
    for mode, fmt in enumerate(MODES):
        run = results[fmt + ("-pipe" if pipe else "-direct")]
        stream = run["STREAM"]
        assert run["PASS"] == {"format": mode, "II": ii, "rows_checked": 2*32*256}
        assert stream["loads"] == 16*16
        assert stream["activations"] == stream["beats"] == 32*16
        assert stream["first_valid"] == ii+1
        assert stream["hot"] == 32*ii+17
        assert stream["cold"] == stream["hot"] + stream["loads"]
        assert 0 < stream["overlap"] < stream["beats"]
        assert run["STALL"]["beats"] == stream["beats"]
        assert run["STALL"]["held"] > 0 and run["STALL"]["blocked"] > 0
        width = 16 if fmt == "bf16" else 8
        # Weight storage, sum and result bank, before controller and pipeline.
        assert run["cells"] > run["dff"] >= 256*(16*width + 64)
        assert run["area_um2"] > run["sequential_um2"] > 0


@pytest.mark.parametrize("pipe", [False, True])
@pytest.mark.parametrize("mode", range(3), ids=MODES)
def test_array_against_golden(tmp_path, mode, pipe):
    if not (shutil.which("iverilog") and shutil.which("vvp")):
        pytest.skip("Icarus Verilog and vvp needed for array simulation")
    measured = simulate(tmp_path, mode, pipe)
    name = MODES[mode] + ("-pipe" if pipe else "-direct")
    saved = json.loads(REPORT.read_text())[name]
    assert set(measured) == {"STREAM", "STALL", "PASS"}
    assert measured == {key: saved[key] for key in measured}


def test_log8_floorplan_matches_array_mapping():
    text = REPORT.with_name("log8-direct-floorplan.txt").read_text()
    mapped = json.loads(REPORT.read_text())["log8-direct"]
    assert "Mapped netlist: log8-direct.v" in text
    assert f"cells={mapped['cells']} pins=660" in text
    assert f"{mapped['area_um2']:.3f} um^2" in text
    assert any("I/O w/sink" in line and line.endswith(" 660") for line in text.splitlines())
