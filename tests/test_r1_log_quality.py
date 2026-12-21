"""Checkpoint-free checks for the bounded DeepSeek comparison."""
import json
import math

import numpy as np
import pytest
import torch

from experiments.eml_lm_scaling import r1_log_quality as quality
from hardware.r1_local.accuracy import encode


def test_tile_encodings():
    x = np.random.default_rng(44).uniform(-1, 1, 4096).astype(np.float32)
    x[:8] = [1, -1, 0, 2**-17, -2**-16, 0.5, -0.5, 1/256]
    codes = np.frombuffer(encode(x)[0], np.uint32)
    i = (codes & 255).astype(np.int8).astype(np.float32)/128
    log = (codes >> 8) & 255
    mag = (log & 127).astype(np.float32)
    values = np.where(mag == 0, 0, np.exp2((1-mag)/8))
    values[log >= 128] *= -1
    for mode, expected in [("INT8", i), ("Log8", values),
                           ("BF16", (codes & 0xffff0000).view(np.float32))]:
        actual = quality.normalized(torch.from_numpy(x), mode)
        torch.testing.assert_close(actual, torch.from_numpy(expected), atol=0, rtol=2e-7)


@pytest.mark.parametrize("mode,steps", [("Log8", 8), ("Log10", 32), ("Log12", 128)])
def test_octaves_and_row_scales(mode, steps):
    x = torch.tensor([[2., -2*2**(-1/steps), 0.], [0., 0., 0.], [-8., 4., 2.]])
    torch.testing.assert_close(quality.scaled(x, mode), x)


def test_transport():
    x = torch.tensor([0, 2**-34, -2**-32, 1, -4], dtype=torch.bfloat16)
    bits = x.view(torch.int16).numpy().view(np.uint16)
    assert quality.transport()[bits].tolist() == [0, 0, -2**-32, 1, -4]


def test_boundaries_and_targets():
    class Tokenizer:
        def encode(self, text, add_special_tokens=True):
            return [1, 2, 3, 4] if add_special_tokens else [5]

    ids, pos, mask, take, labels, tasks = quality.inputs(Tokenizer(), True)
    assert ids.tolist() == [1, 2, 3, 1, 2, 3, 4]
    assert pos.tolist() == [0, 1, 2, 0, 1, 2, 3]
    assert take == [0, 1, 2, 6]
    assert labels.tolist() == [2, 3, 4] and tasks.tolist() == [5]
    for i, p in enumerate(pos):
        assert torch.where(mask[i].isfinite())[0].tolist() == list(range(i-int(p), i+1))


def test_evidence():
    data = json.loads((quality.ROOT/"docs/research/R1_LOG_QUALITY.json").read_text())
    assert data["checkpoint"] == quality.r1.SHA and not data["smoke"]
    assert data["peak_rss_kib"] < 10*1024**2
    rows = data["results"]
    assert set(rows) == set(quality.FORMATS) | {"INT8+A", "Log8+A", "Log10+A", "Log12+A"}
    for name, row in rows.items():
        assert row["perplexity"] == pytest.approx(math.exp(row["nll"]))
        assert 0 <= row["greedy_matches"] <= data["tokens"]
        assert len(row["predictions"]) == data["tasks"] == len(quality.TASKS)
        hits = sum(y == a for y, (_, a) in zip(row["predictions"], quality.TASKS, strict=True))
        assert hits == row["task_hits"]
        mode = name.split("+")[0]
        size = 2*data["other_weights"] + quality.FORMATS[mode]*data["projection_weights"]//8
        if mode not in ("BF16", "R1"):
            size += 4*data["rows"]
        assert size == row["packed_bytes"]
