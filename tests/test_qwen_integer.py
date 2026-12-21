"""Small independent numerical checks. Optional RTL parity with QWEN_STREAM_SO."""

import os
from pathlib import Path

import pytest
import torch

from experiments.eml_lm_scaling.qwen_integer import UNIT, Integer, quant


@pytest.fixture(scope="module")
def engine():
    return Integer(threads=1)


def test_projection_stress(engine):
    a = torch.tensor(
        [[1730.1, 0.0, -4.0], [0.0, 0.0, 0.0], [6805.0, -6805.0, 1.0]],
        dtype=torch.double,
    )
    b = torch.tensor([[0.625, -1.0, 0.0], [1.0, 1.0, 1.0]], dtype=torch.double)
    result = engine.dot(quant(a), quant(b), "stress")
    torch.testing.assert_close(result.double() / UNIT, a @ b.T, atol=1e-6, rtol=8e-6)
    assert (
        engine.stats["stress"]["min_fraction"] < engine.stats["stress"]["max_fraction"]
    )
    assert result[-1, 1] == UNIT


def test_rms_scale_and_epsilon(engine):
    x = torch.zeros((4, 896), dtype=torch.double)
    x[1, 0] = 1710.0
    x[2, :] = 1e-4
    x[3, 0] = -5e-5
    w = torch.linspace(-1.0, 1.0, 896, dtype=torch.double)
    y = engine.rms(quant(x), quant(w))
    expected = x * w / torch.sqrt((x * x).mean(1, keepdim=True) + 1e-6)
    torch.testing.assert_close(y.double() / UNIT, expected, rtol=1.5e-5, atol=2e-7)


def test_swiglu(engine):
    x = torch.tensor([-90.0, -1.0, 0.0, 0.125, 3.0, 1000.0], dtype=torch.double)
    w = x.flip(0)
    y = engine.op(quant(x), quant(w), 2)
    torch.testing.assert_close(
        y.double() / UNIT, torch.nn.functional.silu(x) * w, rtol=1e-5, atol=1e-8
    )


def test_mask(engine):
    q = torch.zeros((2, 64), dtype=torch.double)
    q[:, 0] = 128.0
    k = q.clone()
    k[0, 0] = -128.0
    v = torch.tensor([[2.0, 3.0], [5.0, 4.0]], dtype=torch.double)
    visible = torch.tensor([[1, 0], [1, 1]], dtype=torch.uint8)
    out = engine.attention(quant(q), quant(k), quant(v), visible)
    torch.testing.assert_close(out.double() / UNIT, v, rtol=1e-5, atol=0)
    with pytest.raises(ArithmeticError):
        engine.attention(quant(q), quant(k), quant(v), visible * 0)


def test_guard_rails(engine):
    with pytest.raises(ArithmeticError):
        quant(torch.tensor([float("nan")]))
    with pytest.raises(OverflowError):
        engine.dot(
            quant(torch.tensor([[2.0**20]])),
            quant(torch.tensor([[2.0**20]])),
            "overflow",
        )
    with pytest.raises(OverflowError):
        engine.op(torch.tensor([2**63 - 1]), torch.tensor([1]))
    with pytest.raises(ValueError):
        engine.dot(
            torch.ones((2, 3), dtype=torch.long),
            torch.ones((2, 4), dtype=torch.long),
            "shape",
        )


@pytest.mark.skipif(
    not os.getenv("QWEN_STREAM_SO"), reason="build hardware/qwen_stream first"
)
def test_verilated_stream(engine):
    rtl = Integer(rtl=Path(os.environ["QWEN_STREAM_SO"]))
    g = torch.Generator().manual_seed(12)
    x = quant(torch.randn(7, 64, generator=g))
    x[0] = 0
    x[1] *= 1710
    x[2, 0] = 1
    x[3] *= -4
    y = x.flip(0)
    for name, args in [
        ("dot", (x, y, "qk")),
        ("rms", (x, y[1])),
        ("op", (x, y, 2)),
        ("attention", (x, y, x, torch.ones(7, 7, dtype=torch.uint8).tril())),
    ]:
        assert torch.equal(getattr(engine, name)(*args), getattr(rtl, name)(*args)), (
            name
        )
    assert rtl.counters()[1] == 0


def test_compact_transport(engine):
    from experiments.eml_lm_scaling.qwen_compact import compress, expand, table
    from experiments.eml_lm_scaling.qwen_integer import ROOT

    mantissas = torch.arange(128, 256, dtype=torch.long)
    x = (mantissas << torch.arange(56)[:, None]).flatten()
    x = torch.cat((x, -x, torch.arange(-127, 128)))
    code = compress(x)
    lut = table(engine)
    saved = ROOT / "hardware/qwen_stream/mantissa.hex"
    assert lut.tolist() == [int(s, 16) for s in saved.read_text().splitlines()]
    assert code.min() == 0 and code.max() < (1 << 14)
    assert torch.equal(expand(code, lut), engine.encode(x))
    assert torch.equal(code >> 13, x < 0)
    with pytest.raises(ValueError):
        compress(torch.tensor([257]))


def test_no_future_leakage(engine):
    # A source stream with a causal encoder and a decoder whose cross-attention
    # may only see the first j+1 source positions at decoder position j.
    g = torch.Generator().manual_seed(1701)
    src = quant(torch.randn(9, 64, generator=g))
    tgt = quant(torch.randn(7, 64, generator=g))

    def causal(q, k):
        return engine.attention(
            q, k, k, torch.ones(len(q), len(k), dtype=torch.uint8).tril()
        )

    def run(a, b):
        memory = causal(a, a)
        return causal(causal(b, b), memory)

    base = run(src, tgt)
    src[4:] *= -3
    tgt[4:] *= 2
    changed = run(src, tgt)
    assert torch.equal(base[:4], changed[:4])
    assert not torch.equal(base[4:], changed[4:])


def test_masked_extreme_cannot_steal_precision(engine):
    q = torch.zeros(1, 64, dtype=torch.long)
    k = torch.zeros(2, 64, dtype=torch.long)
    values = torch.tensor([[3], [1 << 61]], dtype=torch.long)
    visible = torch.tensor([[1, 0]], dtype=torch.uint8)
    assert engine.attention(q, k, values, visible).item() == 3
    assert engine.attention(q, k[:1], values[:1], visible[:, :1]).item() == 3


def test_saved_qwen_fixed_evidence():
    import json

    from experiments.eml_lm_scaling.qwen_evidence import verify
    from experiments.eml_lm_scaling.qwen_integer import ROOT

    data = json.loads((ROOT / "docs/research/qwen_fixed.json").read_text())
    verify(data)
    cycles = {
        (r["lanes"], r["bits_per_cycle"]): r["cycles"]
        for r in data["banks"]["14"]["runs"]
    }
    assert cycles[32, 512] == 19462
    assert cycles[64, 512] == cycles[128, 512] == 17031
    assert cycles[128, 2048] < cycles[64, 2048]
    cells = data["area32x14"]
    assert sum(v for k, v in cells.items() if k.startswith("LUT")) == 65267
    assert cells["FDRE"] + cells["FDSE"] == 10487
    assert cells["RAMB36E2"] == 32
