"""Exercise the activity checks without a local OpenROAD installation."""
import json
from hashlib import sha256
from pathlib import Path

import pytest

from hardware.r1_tile.array_activity import CYCLES, ROWS, digest, power
from hardware.r1_tile.array_bench import fixture
from hardware.r1_tile.activity_report import audit_vcd


LOG = """worst slack max 1.3613
worst slack min 0.0094
tns max 0.00
tns min 0.00
Annotated 10 pin activities.
Total  0.1 0.2 0.01 0.31 100.0%
"""


def test_energy_counts_load_and_drain():
    assert CYCLES == 785 and ROWS == 8192
    assert power(LOG, 10)["pJ_per_dot16"] == pytest.approx(310*785*5/8192)


@pytest.mark.parametrize("old,new", [
    ("10 pin", "9 pin"), ("0.0094", "-0.0005"), ("0.31", "0.30"),
    ("0.31", "nan"), ("tns max", "Warning\ntns max"), ("0.00", "-0.01"),
])
def test_reject_invalid_log(old, new):
    with pytest.raises(ValueError):
        power(LOG.replace(old, new), 10)


def test_clock_aliases_and_unknowns(tmp_path):
    trace = tmp_path/"test.vcd"
    pins = {"clk", "group[0].row[0].u/ff/CK"}
    header = """$scope module tb $end
$scope module dut $end
$var wire 1 ! clk $end
$scope module group[0].row[0].u/ff $end
$var wire 1 ! CK $end
$upscope $end
$upscope $end
$upscope $end
$enddefinitions $end
#0
0!
#2500
1!
#5000
"""
    trace.write_text(header+"0!\n")
    assert audit_vcd(trace, pins, 1) == (1, 1)
    with pytest.raises(ValueError):
        audit_vcd(trace, pins | {"rst"}, 1)
    trace.write_text(header+"x!\n")
    with pytest.raises(ValueError):
        audit_vcd(trace, pins, 1)
    trace.write_text(header+"1!\n")
    with pytest.raises(AssertionError):
        audit_vcd(trace, pins, 1)


@pytest.mark.parametrize("mode,name,record", [
    (0, "log8", "log8-direct-eco"),
    (1, "int8", "int8-repaired"),
])
def test_measured_pair(tmp_path, mode, name, record):
    tile = Path(__file__).resolve().parents[1]/"hardware/r1_tile"
    data = json.loads((tile/"array_activity.json").read_text())[name]
    assert data["mode"] == name
    assert (data["cycles"], data["rows"], data["period_ps"]) == (785, 8192, 5000)
    assert data["ports"] == 660 and data["clock_sinks"] == 49171
    assert data["annotated"] == (972422, 1130700)[mode]
    assert data["unannotated"] == 0
    assert 49171 < data["toggling_cell_pins"] <= data["annotated"]-660
    route = (tile/"reports/array"/f"{record}.txt").read_text()
    for file in ("route.odb", "route.spef"):
        assert f'{data["sha256"][file]}  {file}' in route
    fixture(tmp_path, mode)
    for file in ("vectors.hex", "weights.hex", "golden.hex"):
        assert digest(tmp_path/file) == data["sha256"][file]
    log = tile/f"array_activity_{name}.txt"
    assert digest(log) == data["sha256"]["power.log"]
    for key, value in power(log.read_text(), data["annotated"]).items():
        assert value == data[key]
    mw = data["mW"]
    assert sum(mw[k] for k in ("internal", "switching", "leakage")) == pytest.approx(mw["total"])
    assert data["pJ_per_dot16"] == pytest.approx(mw["total"]*3925/8192)


def test_same_library_and_constraints():
    tile = Path(__file__).resolve().parents[1]/"hardware/r1_tile"
    saved = json.loads((tile/"array_activity.json").read_text())
    assert set(saved) == {"log8", "int8"}
    for name in ("constraints.tcl", "cells.v"):
        assert saved["log8"]["sha256"][name] == saved["int8"]["sha256"][name]
    source = (tile/"physical.tcl").read_bytes().splitlines(keepends=True)
    first = next(i for i, line in enumerate(source) if line.startswith(b"create_clock "))
    last = next(i for i, line in enumerate(source) if line.startswith(b"set_global_routing_layer_adjustment "))
    assert sha256(b"".join(source[first:last+1])).hexdigest() == saved["log8"]["sha256"]["constraints.tcl"]
