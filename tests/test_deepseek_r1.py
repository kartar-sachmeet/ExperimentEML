"""DeepSeek adapter tests without downloading any model weights."""

import os
from pathlib import Path

import pytest
import torch

from experiments.eml_lm_scaling.deepseek_r1 import R1, Matrix, codebook, linear
from experiments.eml_lm_scaling.qwen_integer import UNIT, Integer, coefficients, quant


@pytest.fixture(scope="module")
def engine():
    return R1(2)


def test_codebook(engine):
    lut = torch.from_numpy(codebook(engine))
    assert lut.shape == (65536,)
    values = torch.arange(65536).short().view(torch.bfloat16)
    valid = values.abs() < 2**31
    assert (lut[~valid] == -1).all()
    assert torch.equal(linear(lut[valid]), quant(values[valid]))


def test_128_attention(engine):
    rng = torch.Generator().manual_seed(13)
    q, k, v = [torch.randn(4, 128, generator=rng, dtype=torch.double) for _ in range(3)]
    mask = torch.ones(4, 4, dtype=torch.uint8).tril()
    actual = engine.attention(quant(q), quant(k), quant(v), mask).double() / UNIT
    scores = (q @ k.T) / 128**0.5
    expected = scores.masked_fill(~mask.bool(), -torch.inf).softmax(1) @ v
    torch.testing.assert_close(actual, expected, rtol=0, atol=5e-5)
    # Future positions cannot influence the first row.
    v[1:] *= 5000
    changed = engine.attention(quant(q), quant(k), quant(v), mask)
    assert torch.equal(changed[0], quant(actual[0]))


def test_rope_and_qwen_defaults():
    pos = torch.tensor([0, 1, 17, 1024])
    assert (
        Integer.head_dim == 64 and Integer.query_heads == 14 and Integer.kv_groups == 7
    )
    for a, b in zip(coefficients(pos), coefficients(pos, 64, 1000000), strict=True):
        assert torch.equal(a, b)
    cos, sin = coefficients(pos, 128, 10000)
    assert cos.shape == (4, 128)
    assert torch.equal(sin[:, :64], sin[:, 64:])
    assert cos[0].eq(UNIT).all()
    assert abs(float(cos[2, 32]) / UNIT - torch.cos(torch.tensor(0.17)).item()) < 1e-6


@pytest.mark.parametrize("depth", [1536, 8960])
def test_projection(engine, depth):
    path = os.getenv("R1_TILE")
    e = R1(2, Path(path)) if path else engine
    rng = torch.Generator().manual_seed(depth)
    p = torch.nn.Linear(depth, 64, dtype=torch.bfloat16)
    with torch.no_grad():
        p.weight.copy_(torch.randn(64, depth, generator=rng) * 0.05)
        p.weight[0].zero_()
        p.bias.zero_()
    x = quant(torch.randn(2, depth, generator=rng))
    x[1, ::7] = 0
    code = e.convert(p.weight.detach())
    logs = torch.from_numpy(e.lookup[code.numpy()])
    w = Matrix(logs, torch.where(code < 8192, 1, -1).char(), logs.amax(1))
    e.matrices[id(p.weight)] = (w, code)
    e.enable = bool(path)
    got = e.project(p, x, "probe")
    assert torch.equal(got, e.dot(x, quant(p.weight), "direct"))
    if path:
        assert e.trace == [("probe", 64, depth, 2 * depth + 6)]


def archived():
    import json

    return json.loads(
        (Path(__file__).parents[1] / "docs/research/deepseek_r1.json").read_text()
    )


def test_archive():
    from experiments.eml_lm_scaling.r1_evidence import equivalence, verify

    data = archived()
    verify(data)
    equivalence(data)


@pytest.mark.parametrize(
    "failure", ["prompt", "rows", "cycles", "tokens", "integer", "logit"]
)
def test_reject_invalid_record(failure):
    from experiments.eml_lm_scaling.r1_evidence import equivalence, verify

    data = archived()
    if failure == "prompt":
        data["chat"]["cases"][0]["inputs"][-1] += 1
    elif failure == "rows":
        data["rtl"]["rtl_rows"] -= 1
    elif failure == "cycles":
        data["rtl"]["rtl_cycles"] += 1
    elif failure == "tokens":
        data["chat"]["eml_tokens"][0] += 1
    elif failure == "integer":
        data["match"]["argmax_mismatches"] = 1
    else:
        data["float"]["dense_eml_max"] = 0.1
    with pytest.raises(ValueError):
        verify(data)
        equivalence(data)


def test_blocked_signed_log_matches_single_batch(tmp_path):
    from experiments.eml_lm_scaling.qwen_equivalence import Dot

    dot = Dot(tmp_path, 2)
    rng = torch.Generator().manual_seed(41)
    x = torch.randn(267, 512, generator=rng, dtype=torch.double)
    x[0] = 0
    w = torch.randn(12, 512, generator=rng, dtype=torch.double)
    w[:, ::5] = 0
    blocked = dot(x, w)
    assert torch.equal(blocked, torch.cat([dot(chunk, w) for chunk in x.split(89)]))
    torch.testing.assert_close(blocked, x @ w.T, rtol=1e-11, atol=1e-11)
