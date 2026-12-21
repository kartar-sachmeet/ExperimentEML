"""Offline checks for the R1 local comparisons."""
import json
from pathlib import Path

import numpy as np
import pytest

from hardware.r1_local.precision import remap, r1
from hardware.r1_local.report import DEST, replay


@pytest.mark.parametrize("bits", [4, 6, 8])
def test_codebook(bits):
    lut = remap(r1.log_table().numpy(), bits)
    assert len(np.unique(lut)) == (1 << bits) - 1
    assert lut[0] == lut[8192] == 0
    assert np.array_equal(lut[lut], lut)
    assert np.array_equal(lut[8192:], np.where(lut[:8192], lut[:8192] + 8192, 0))
    row = json.loads((DEST / f"log{bits}.json").read_text())
    assert row["projections"] == 197 and row["checkpoint"] == r1.SHA
    assert len(row["cases"]) == len(row["first_logit_relative_l2"]) == 6
    assert row["sequence_match"] == sum(c["generated"] == c["reference"] for c in row["cases"])
    assert row["first_match"] == sum(c["generated"][0] == c["reference"][0] for c in row["cases"])


def test_asic():
    results = json.loads((DEST / "asic.json").read_text())
    for mode in ("direct", "pipeline"):
        assert set(results[mode]) == {"bf16", "int8", "log8"}
        for lane in results[mode].values():
            assert lane["delay_ps"] > 0 and lane["area_um2"] > 0
    accuracy = json.loads((DEST / "accuracy.json").read_text())
    assert len(accuracy["projections"]) == 3
    for row in accuracy["projections"].values():
        assert all(0 <= x < 0.1 for x in row["relative_l2"].values())


def test_optimizer():
    train = json.loads((DEST / "training.json").read_text())
    assert len(train["steps"]) == 2
    for step in train["steps"]:
        assert step["verified_words"] == 3 * 256 * 1536
        assert step["optimizer_cycles"] == 15 * 256 * 1536
    assert train["final_loss"] < train["steps"][0]["loss"]


def test_traffic():
    original = Path("docs/research/r1_atg_replay.txt").read_text()
    assert replay(original) == 289941078
    with pytest.raises(ValueError, match="replay"):
        replay(original.replace("84513584", "84513583"))


def test_inference():
    data = json.loads((DEST / "inference.json").read_text())
    old = json.loads((DEST.parent / "r1_fixed.json").read_text())["64"]
    for variant in ("base", "short"):
        row = data[variant]
        states = row["states"]
        assert row["cycles"] == sum(states.values()) == sum(op["total"] for op in row["opcodes"].values())
        assert row["wait_cycles"] == sum(states.get(str(i), 0) for i in (6, 72, 73))
        for key in ("weight_beats", "kv_read", "kv_written"):
            assert row[key] == old[key]
        for step, ref in zip(row["steps"], old["steps"], strict=True):
            for key in ("layers", "logits", "token"):
                assert step[key] == ref[key]
    assert data["base"]["cycles"] == old["cycles"]
    assert data["short"]["cycles"] < old["cycles"]
    bridge = data["bridge"]
    assert bridge["candidate"] == replay((DEST / "atg.txt").read_text()) < bridge["serial"]
    assert 1 < bridge["peak"] <= 4 and 0 < bridge["parallel_clocks"] < bridge["candidate"]
    assert data["xcup_cells"]["LUT6"] > 0
    assert not any(v for k, v in data["xcup_cells"].items() if "DSP" in k)
