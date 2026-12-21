"""Recheck the archived full-block and system evidence without GPU or weights."""

import json
import math
from pathlib import Path
from statistics import median

import pytest

from hardware.r1_system.evidence import validate


def report(name):
    return json.loads(
        (
            Path(__file__).resolve().parents[1]
            / "docs/research"
            / ("r1_" + name + ".json")
        ).read_text()
    )


def test_gpu():
    cpu = report("cpu_block")
    main = report("gpu_block")
    tiled = report("gpu_tiled")
    confirm = report("gpu_confirm")
    assert tiled["hashes"] == main["hashes"]
    assert main["hashes"]["target"] == cpu["target_sha256"]
    assert tiled["device"] == main["device"] == confirm["device"]
    modes = main["modes"] | tiled["modes"]
    assert set(modes) == {
        kind + suffix
        for kind in ("dense", "eml")
        for suffix in ("", "_small", "_tiled")
    }
    assert len(confirm["order"]) == 24
    assert all(sorted(order) == sorted(modes) for order in confirm["order"])
    params = [
        "a",
        "b",
        "qbias",
        "kbias",
        "vbias",
        "q",
        "k",
        "v",
        "o",
        "gate",
        "up",
        "down",
    ]
    keys = {"out", "dx"} | {prefix + key for key in params for prefix in ("d", "new")}
    for mode, values in modes.items():
        assert set(values["errors"]) == keys
        assert all(0 <= err < 1e-3 for err in values["errors"].values())
        assert len(confirm["sample_hashes"][mode]) == 64
        for samples in [
            confirm["step_ms"][mode],
            *[
                values[key]
                for key in ("q", "qkv", "mlp", "forward", "step", "dx", "dw")
            ],
        ]:
            assert len(samples) == 24 and all(0 < t < math.inf for t in samples)
        assert median(values["step"]) > median(values["forward"])


def test_external():
    record = report("external")
    assert record["backend"]["sequential_writes_layer_27"] == 131072
    assert record["aperture_bytes"] == 131072 * 28 * 4096
    assert record["address_check"]["rows_per_base"] == 131072 * 28
    assert record["last_row_address"] == 2**34 - 4096
    assert record["xcup_cells"]["RAMB36E2"] == 4
    assert not any("DSP" in k and v for k, v in record["xcup_cells"].items())


def test_system():
    validate(report("system"))


@pytest.mark.parametrize(
    "key",
    [
        "kv_written",
        "weight_beats",
        "kv_read",
        "logits",
        "layers",
        "token",
        "cycles",
        "probe",
    ],
)
def test_reject(key):
    record = report("system")
    if key in ("layers", "logits", "token"):
        record["steps"][1][key] = [] if key == "layers" else 0
    elif key == "probe":
        record[key].pop()
    else:
        record[key] = 0
    with pytest.raises(ValueError):
        validate(record)


def test_mapped_system():
    cells = report("system_area")["design"]["num_cells_by_type"]
    assert not any("DSP" in k and n for k, n in cells.items())
    assert sum(n for k, n in cells.items() if k.startswith("LUT")) == 50680
    assert cells["RAMB36E2"] == 646 and cells["URAM288"] == 10
