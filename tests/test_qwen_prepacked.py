"""Byte-level image checks and parity with the original integer ABI."""

import io
import json
import os
import struct
from pathlib import Path

import numpy as np
import pytest
import torch

from experiments.eml_lm_scaling.qwen_compact import compress
from experiments.eml_lm_scaling.qwen_integer import SHA, Integer, quant
from experiments.eml_lm_scaling.qwen_prepacked import (
    RESEARCH,
    Matrix,
    Prepacked,
    linear,
    verify,
)
from experiments.eml_lm_scaling.qwen_prepacked_format import (
    FORMAT,
    geometry,
    stripe,
    unstripe,
)


def test_stripes_against_independent_bitstream():
    rng = np.random.default_rng(14)
    codes = rng.integers(0, 16384, (64, 16))
    peaks = rng.integers(-100000000, 1 << 22, 64)
    data = bytearray()
    for start in (0, 32):
        data.extend(struct.pack("<32i", *peaks[start : start + 32]))
        for column in codes[start : start + 32].T:
            word = sum(int(c) << (14 * i) for i, c in enumerate(column))
            data.extend(word.to_bytes(56, "little"))
    channels = stripe(codes, peaks)
    for i, channel in enumerate(channels):
        assert channel == b"".join(
            data[j : j + 32] for j in range(32 * i, len(data), 64)
        )
    actual, headers = unstripe(channels, 64, 16)
    np.testing.assert_array_equal(codes, actual)
    np.testing.assert_array_equal(peaks, headers)
    with pytest.raises(ValueError):
        unstripe((channels[0][:-1], channels[1]), 64, 16)
    for shape in [(33, 8), (32, 9), (0, 8)]:
        with pytest.raises(ValueError):
            geometry(*shape)


@pytest.fixture(scope="module")
def engine():
    return Prepacked(1)


def test_preencoded_dot_and_headers(engine):
    gen = torch.Generator().manual_seed(17)
    w = quant(torch.randn(64, 24, generator=gen).bfloat16())
    w[0] = 0
    w[1, :5] = torch.tensor([-127, -1, 0, 1, 2])
    code = compress(w)
    peak = engine.encode(w).amax(1)
    channels = stripe(code.numpy(), peak.numpy())
    matrix, saved = Matrix.read(
        list(map(io.BytesIO, channels)), w.shape, engine.lookup, True
    )
    assert torch.equal(linear(saved), w)
    assert torch.equal(matrix.logs, engine.encode(w))
    assert torch.equal(matrix.signs < 0, w < 0)
    x = quant(torch.randn(4, 24, generator=gen))
    x[0] = 0
    x[2] *= 100
    for a in (x, x[-1:]):
        ref = Integer.dot(engine, a, w, "original")
        assert torch.equal(engine.encoded_dot(a, matrix, "packed"), ref)
    assert engine.stats["packed"]["weight_elements"] == 2 * w.numel()
    for k, v in engine.stats["original"].items():
        assert engine.stats["packed"][k] == v
    damaged = bytearray(channels[0])
    damaged[0] ^= 1
    with pytest.raises(ValueError, match="peak"):
        Matrix.read(
            [io.BytesIO(damaged), io.BytesIO(channels[1])], w.shape, engine.lookup
        )
    with pytest.raises(ValueError, match="static"):
        engine.dot(x, w, "head")


def test_norm_and_linear(engine):
    raw = torch.arange(-127, 129)
    values = (torch.arange(128, 256) << torch.arange(56)[:, None]).flatten()
    w = torch.cat([raw, values, -values])
    assert torch.equal(linear(compress(w)), w)
    w = quant(torch.linspace(-1, 1, 129).bfloat16())
    engine.norm_logs[w.numpy().tobytes()] = engine.lookup[compress(w)]
    x = quant(torch.linspace(-2, 2, 3 * 129).reshape(3, 129))
    assert torch.equal(engine.rms(x, w), Integer.rms(engine, x, w))


def test_saved_replay():
    result = json.loads((RESEARCH / "qwen_prepacked.json").read_text())
    rtl = json.loads((RESEARCH / "qwen_fixed.json").read_text())["rtl"]
    assert result["format"] == FORMAT
    assert result["checkpoint"] == rtl["checkpoint"] == SHA
    assert result["prompt"] == rtl["prompt"] == "2+3="
    assert (
        result["matrix_elements"] + result["norm_elements"] + result["bias_elements"]
        == 494032768
    )
    assert result["groups"] * 128 == result["header_bytes"]
    for i in range(2):
        size = result["files"][f"channel{i}.bin"]["bytes"]
        assert size * 2 == result["header_bytes"] + result["matrix_elements"] * 14 // 8
    assert len(result["steps"]) == 2
    for step, ref in zip(result["steps"], rtl["steps"], strict=True):
        for key in (
            "ids",
            "phase",
            "token",
            "dot_terms",
            "layer_sha256",
            "logits_sha256",
        ):
            assert step[key] == ref[key]
        assert step["kv_length"] == len(ref["ids"])
        assert step["online_weight_logs"] == step["faults"] == 0
        assert step["preencoded_dots"] == result["matrices"] == 169
        assert step["matrix_weight_logs_avoided"] == result["matrix_elements"]
        assert step["rms_weight_logs_avoided"] == (48 * step["query_rows"] + 1) * 896


@pytest.mark.skipif(not os.getenv("QWEN_PREPACKED"), reason="provide a converted image")
def test_image_replay():
    folder = Path(os.environ["QWEN_PREPACKED"])
    assert verify(folder) == json.loads((RESEARCH / "qwen_prepacked.json").read_text())


@pytest.mark.skipif(
    not (os.getenv("QWEN_PREPACKED") and os.getenv("QWEN_CHECKPOINT")),
    reason="provide both the image and original checkpoint for an independent audit",
)
def test_all_stored_weights(engine):
    from safetensors import safe_open

    from experiments.eml_lm_scaling.qwen_prepacked_format import digest

    folder = Path(os.environ["QWEN_PREPACKED"])
    original = Path(os.environ["QWEN_CHECKPOINT"]) / "model.safetensors"
    assert digest(original) == SHA
    manifest = json.loads((folder / "manifest.json").read_text())
    count = zeros = 0
    with (
        safe_open(original, framework="pt") as src,
        (folder / "channel0.bin").open("rb") as low,
        (folder / "channel1.bin").open("rb") as high,
        (folder / "vectors.bin").open("rb") as vectors,
    ):
        assert sorted(src.keys()) == sorted(manifest["tensors"])
        for name in sorted(src.keys()):
            t = src.get_tensor(name)
            entry = manifest["tensors"][name]
            assert list(t.shape) == entry["shape"]
            if t.ndim == 2:
                assert entry["offset"] == low.tell() == high.tell()
            else:
                assert entry["offset"] == vectors.tell()
            for chunk in t.split(1024):
                raw = quant(chunk)
                count += raw.numel()
                zeros += int((raw == 0).sum())
                if raw.ndim == 2:
                    groups, beats = geometry(*raw.shape)
                    data = [f.read(groups * beats * 32) for f in (low, high)]
                    codes, peaks = unstripe(data, *raw.shape)
                    code = torch.from_numpy(codes.astype(np.int64))
                    assert torch.equal(
                        torch.from_numpy(peaks), engine.encode(raw).amax(1)
                    )
                else:
                    code = torch.from_numpy(
                        np.fromfile(vectors, "<u2", len(raw)).astype(np.int64)
                    )
                assert torch.equal(linear(code), raw), name
                assert torch.equal(engine.lookup[code], engine.encode(raw)), name
                assert torch.equal(code >= 8192, raw < 0), name
    assert count == 494032768
    assert zeros == manifest["zeros"] == 5
