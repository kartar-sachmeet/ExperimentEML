"""Offline evidence checks and optional simulator tests on mixed prompt sizes."""

import os
import subprocess
from pathlib import Path

import numpy as np
import pytest
import torch

from experiments.eml_lm_scaling.qwen_hbm_inference import Hardware, bundles
from experiments.eml_lm_scaling.qwen_integer import UNIT
from experiments.eml_lm_scaling.qwen_tile import RESEARCH, read, verify
from hardware.qwen_hbm.pack_exp import HERE, pack


def test_exact_rom():
    codes = (HERE / "exp36.hex").read_text().splitlines()
    original = (HERE.parent / "qwen_fixed/exp.hex").read_text().splitlines()
    assert codes == list(pack()) and len(codes) == 512
    for code, word in zip(codes, original, strict=True):
        correction, low = divmod(int(code, 16), 1 << 30)
        assert correction < 64
        b = (1 << 30) + low
        delta = (
            (b >> 10)
            + (b >> 11)
            - (b >> 13)
            + (b >> 16)
            - (b >> 18)
            + (b >> 21)
            + correction
        )
        assert (b << 32) + delta == int(word, 16)


@pytest.mark.parametrize("count", [1, 2, 3, 4, 5, 7, 8, 9, 17])
def test_tail_order(count):
    words = torch.arange(count)
    groups = list(bundles(words, True))
    assert [len(g) for g in groups] == [4] * (count // 4) + [1] * (count % 4)
    assert torch.equal(torch.cat(groups), words)
    assert len(list(bundles(words, False))) == count


def saved():
    return read(RESEARCH / "qwen_tile.json")


def test_verified_evidence():
    verify(saved())


@pytest.mark.parametrize(
    "key",
    [
        "weight_bytes",
        "commands",
        "cycles",
        "compared_rows",
        "load_cycles",
        "layer_sha256",
        "logits_sha256",
        "token_id",
    ],
)
def test_no_changed_prefill(key):
    result = saved()
    result["inference"]["steps"][0][key] = 0
    with pytest.raises(ValueError):
        verify(result)


def test_reject_duplicate_fixture():
    result = saved()
    records = result["fixtures"]["tile_pass"]
    records[-1] = records[0]
    with pytest.raises(ValueError, match="coverage"):
        verify(result)


def test_reject_multiplier():
    report = saved()
    report["cells"]["DSP48E2"] = 1
    with pytest.raises(ValueError, match="DSP"):
        verify(report)


@pytest.mark.skipif(
    not (os.getenv("QWEN_TILE_SIM") and os.getenv("QWEN_PREPACKED")),
    reason="provide simulator and prepacked image",
)
def test_mixed_batches():
    torch.set_num_threads(2)
    folder = Path(os.environ["QWEN_PREPACKED"])
    generator = torch.Generator().manual_seed(1707)
    with subprocess.Popen(
        [os.environ["QWEN_TILE_SIM"], "--serve-tile", folder],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    ) as proc:
        engine = Hardware(folder, proc, reuse=True, mac=False, tile=True)
        engine.metrics = np.zeros(4, dtype=np.int64)
        engine.calls = engine.preload = engine.commands = engine.compared = 0
        layer = engine.layers[21]
        counts = (2, 3, 4, 5, 7, 8, 9)
        for w in (layer.self_attn.q_proj.weight, layer.mlp.down_proj.weight):
            for count in counts:
                x = torch.randint(
                    -UNIT,
                    UNIT,
                    (count, w.logs.shape[1]),
                    dtype=torch.long,
                    generator=generator,
                )
                x[0].zero_()
                x[1].fill_(-1)
                if count >= 3:
                    x[2].fill_(2 * UNIT)
                # encoded_dot checks each output against independent CPU arithmetic.
                assert engine.encoded_dot(x, w, "tail").shape == (count, 896)
        assert engine.compared == 2 * 896 * sum(counts)
        proc.stdin.close()
        assert proc.wait() == 0
