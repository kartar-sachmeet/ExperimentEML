"""Causal patch selection, lossless offsets and online vs batched LM parity."""

import numpy as np
import pytest
import torch

from experiments.eml_lm_scaling.byte_patches import BytePatcher
from experiments.eml_lm_scaling.byte_patches_benchmark import PatchLM, layout


@pytest.fixture(params=["fixed", "dynamic"])
def patcher(request):
    if request.param == "fixed":
        return BytePatcher.fixed(6)
    return BytePatcher.fit([b"map red cat " * 30, b"small blue boat " * 30])


def test_lossless_chunks_and_every_prefix(patcher):
    data = bytes(range(256)) + "किताब 🌍".encode() + b"red cat " * 4
    assert patcher.offsets(b"") == [0]
    offsets = patcher.offsets(data)
    assert offsets[-1] == len(data)
    assert all(a < b for a, b in zip(offsets, offsets[1:]))
    assert b"".join(data[a:b] for a, b in zip(offsets, offsets[1:])) == data
    ends = patcher.offsets(data, include_tail=False)[1:]
    for size in (1, 3, 7, 63, 512):
        stream = patcher.stream()
        assert [
            end
            for i in range(0, len(data), size)
            for end in stream.feed(data[i : i + size])
        ] == ends
    for i in range(len(data) + 1):
        assert patcher.offsets(data[:i], include_tail=False) == [0] + [
            e for e in ends if e <= i
        ]


def test_train_only_and_reset():
    p = BytePatcher.fit([b"aa", b"bb"])
    assert p.costs[97, 98] == p.costs[97, 99]  # no artificial a->b join
    assert p.costs[97, 97] < p.costs[97, 98]
    before = p.costs.copy()
    p.offsets(b"unseen bytes" * 40)
    np.testing.assert_array_equal(before, p.costs)
    with pytest.raises(ValueError):
        BytePatcher.fit(b"")
    with pytest.raises(ValueError):
        p.stream().push(256)


def test_variable_lengths_and_target():
    data = np.random.default_rng(21).integers(0, 256, 8192, dtype=np.uint8).tobytes()
    train = b"aaaaabbb " * 1000 + data
    p = BytePatcher.fit(train, 6)
    lengths = np.diff(p.offsets(train, include_tail=False))
    assert 2 <= lengths.min() < lengths.max() <= 12
    assert 4 <= lengths.mean() <= 8


@torch.inference_mode()
def test_online_logits_and_future_invariance(patcher):
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(2)
        model = PatchLM(8).double().eval()
    data = b"map red cat small blue boat \x00\xff hello!"
    x = torch.tensor([list(data), list(data[:13] + b"!" * (len(data) - 13))])
    ends, active = layout(patcher, x)
    logits = model(x, ends, active)
    torch.testing.assert_close(logits[0, :13], logits[1, :13], atol=1e-12, rtol=0)
    # Independent online reference holds only the unfinished bytes and two means.
    stream = patcher.stream()
    zero = torch.zeros_like(model.embed.weight[0])
    previous = context = last_mean = zero
    pending = []
    for i, byte in enumerate(data):
        current = model.embed.weight[byte]
        pending.append(current)
        if stream.push(byte):
            pooled = torch.stack(pending).mean(0)
            context = model.patch(torch.cat([last_mean, pooled]))
            last_mean = pooled
            pending.clear()
        expected = model.readout(torch.cat([previous, current, context]))
        torch.testing.assert_close(logits[0, i], expected, atol=1e-12, rtol=0)
        previous = current
    short = x[:, :1]
    torch.testing.assert_close(model(short, *layout(patcher, short)), logits[:, :1])
