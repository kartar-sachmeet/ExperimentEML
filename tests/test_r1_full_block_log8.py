"""Offline arithmetic, causal isolation and paired study checks."""
import json
import math
from pathlib import Path

import pytest
import torch

from experiments.eml_lm_scaling import r1_full_block_log8 as s


@pytest.fixture(scope="module")
def block():
    return s.Block(s.q.kernel(), "full", {})


def test_drain():
    from hardware.r1_f2.log8.verify import rescale
    peak = torch.arange(-512, 512) * 512 + 511
    dots = torch.arange(-512, 512).int() * 319
    assert s.drain(dots, peak, 32).tolist() == rescale(dots.numpy(), peak.numpy()).tolist()
    assert s.exp2(torch.tensor([-s.ONE, 0, s.ONE])).tolist() == [s.UNIT//2, s.UNIT, 2*s.UNIT]


def test_codes(block):
    x = torch.tensor([[0, 1, -1, 2, -2, 4], [0]*6]) * s.UNIT
    codes, peak = block.encode(x)
    assert codes.tolist() == [[0, 17, 145, 9, 137, 1], [0]*6]
    assert peak[0] == 2*s.ONE
    d = torch.tensor([16384, 49152, 134*32768, 134*32768+1])
    assert s.log_codes(d, False).tolist() == [2, 2, 127, 0]


def test_norm(block):
    norm = torch.nn.RMSNorm(4)
    norm.variance_epsilon = 1e-6
    norm.weight.data.copy_(torch.tensor([1., -1., .5, 0.]))
    x = torch.tensor([[1., -1., 1., 1.]])
    c, p = block.norm(norm, x)
    assert c.tolist() == [[1, 1, 9, 0]]
    assert abs(p.item()) < 4
    layer = torch.nn.LayerNorm(4)
    assert block.norm(layer, torch.ones_like(x))[0].count_nonzero() == 0
    layer.bias.data.fill_(2.)
    assert block.norm(layer, torch.ones_like(x))[1].item() == s.ONE


def test_softmax_and_attention(block):
    score = torch.zeros(3, 3, dtype=torch.long)
    score[2, 0] = round(math.log(2)*s.UNIT)
    p = s.exp2(block.softmax(score)).float()/s.UNIT
    torch.testing.assert_close(p, torch.tensor([[1., 0., 0.], [.5, .5, 0.], [.5, .25, .25]]),
                               atol=.001, rtol=0)
    a = torch.zeros(1, 1, 3, 4, dtype=torch.long)
    v = torch.full_like(a, s.UNIT)
    v[..., 1, :] *= -1
    y = block.attention(a, a, v)
    assert y[..., 0, :].eq(s.UNIT).all() and y[..., 1, :].eq(0).all()
    v[..., 2, :] *= 1024
    a[..., 2, :] += s.UNIT
    assert torch.equal(block.attention(a, a, v)[..., :2, :], y[..., :2, :])


def test_gate(block):
    x = torch.tensor([[-1., 0., 1.]])
    for up in (None, -torch.ones_like(x)):
        c, p = block.nonlinearity(x, up)
        assert c[0, 1] == 0
        assert (c[0, 0] >= 128).item() == (up is None)
        expected = torch.nn.functional.gelu(x) if up is None else torch.nn.functional.silu(x)*up
        assert s.exp2(p).item()/s.UNIT == pytest.approx(expected.abs().max().item(), abs=.002)


@pytest.mark.parametrize("family", ["qwen2", "llama", "gpt_neox"])
@torch.inference_mode()
def test_tiny_graph(family, block):
    hf = pytest.importorskip("transformers")
    cfg = hf.AutoConfig.for_model(family, hidden_size=32, num_hidden_layers=1,
                                  intermediate_size=64, num_attention_heads=4,
                                  num_key_value_heads=2, vocab_size=32)
    model = hf.AutoModelForCausalLM.from_config(cfg).eval()
    ids = torch.tensor([[1, 3, 2, 4]])
    cache = {}
    for mode in s.MODES[2:] + s.EXTRA["FULL"] + s.EXTRA["PYTHIA"]:
        b = s.Block(block.dots, mode, cache)
        out = b.forward(model, ids)
        assert torch.isfinite(out).all() and out.shape == (1, 4, 32)
        assert set(b.calls) == {m for m in model.modules() if isinstance(m, torch.nn.Linear)}
        if b.full:
            assert torch.equal(out[:, :3], b.forward(model, ids[:, :3]))


def test_attention_scale_and_axes(block):
    # Two orthogonal keys. The second query selects the second token by exp(2).
    q = torch.tensor([[[[0, 0, 0, 0], [0, 4, 0, 0]]]]) * s.UNIT
    k = torch.tensor([[[[1, 0, 0, 0], [0, 1, 0, 0]]]]) * s.UNIT
    v = k.clone()
    v[..., 1, :] *= 2
    y = block.attention(q, k, v).float() / s.UNIT
    assert y[0, 0, 1, 0].item() == pytest.approx(1/(1+math.exp(2)), abs=.006)
    assert y[0, 0, 1, 1].item() == pytest.approx(2/(1+math.exp(-2)), abs=.004)


def test_residual_rounding(block):
    b = s.Block(block.dots, "res8", {})
    x = torch.tensor([-2049, -2048, 2047, 2048])
    assert b.residual(x).tolist() == [-4096, 0, 0, 4096]
    assert torch.equal(block.residual(x), x)
    with pytest.raises(ValueError):
        s.Block(block.dots, "res21", {})


def test_evidence():
    for tag in ("FULL", "SMOLLM2", "PYTHIA"):
        data = json.loads((s.REF / f"R1_FULL_BLOCK_LOG8_{tag}.json").read_text())
        prior = json.loads((s.REF / data["reference"]).read_text())
        assert data["checkpoint"] == prior["plan"]["checkpoint"]
        assert data["indices"] == [0, 1, 48, 49]
        assert data["draws"] == 10000
        assert data["seed"] == 20261219
        for doc, i in zip(data["documents"], data["indices"], strict=True):
            assert doc["ids_sha256"] == prior["documents"][i]["ids_sha256"]
            assert doc["tokens"] == doc["scores"]["BF16"]["agree"] == 128
            for row in doc["scores"].values():
                assert math.isfinite(row["loss"]) and row["loss"] > 0
                assert 0 <= row["correct"] <= 128 and 0 <= row["agree"] <= 128
        assert set(data["summary"]) == set(s.MODES) | set(s.EXTRA[tag])
        assert data["summary"] == s.summarize(data["documents"], data["summary"])
        frozen = Path(__file__).parent / "fixtures/q14/subset_block.py.txt"
        assert data["sources"][Path(s.__file__).name] == s.multi.digest(frozen)
        for path in (s.ROM, s.q.CPP, s.q.RTL):
            assert data["sources"][path.name] == s.multi.digest(path)


@torch.inference_mode()
def test_guard_cross_terms(block):
    layer = torch.nn.Linear(4, 1, bias=False)
    layer.weight.copy_(torch.tensor([[1., -.73, .34, .17]]))
    x = s.fixed(torch.tensor([[.33, -.65, 1., -.08]]))
    guard = s.Block(block.dots, "guard", {})
    y = guard.project(layer, x)
    # Independent un-packed bytes and all three signed products.
    u, pu = guard.encode(x)
    w, scale = s.q.encode(layer.weight, "Log8")
    pw = (scale.log2()*s.ONE).round().long()
    du, su = guard.error(x, u, pu)
    dw, sw = guard.error(s.fixed(layer.weight), w, pw)
    terms = [(u, w, pu+pw), (u, dw, pu+sw), (du, w, su+pw)]
    expected = sum(s.drain(block.dots(a, b, "Log8"), p) for a, b, p in terms)
    assert torch.equal(y, expected)
    assert y.item()/s.UNIT == pytest.approx(layer(x.float()/s.UNIT).item(), abs=.004)


def test_paired_draws():
    docs = [dict(domain=domain, tokens=n, scores={
        "BF16": dict(loss=n, agree=n, correct=0),
        "full": dict(loss=n + 1, agree=n - 1, correct=1)})
        for domain, n in (("wiki", 2), ("python", 4))]
    row = s.summarize(docs, ("BF16", "full"))["full"]
    for metric, expected in (("nll", 1/3), ("agreement", -1/3), ("accuracy", 1/3),
                             ("ppl", math.exp(4/3) - math.e)):
        assert row["minus_BF16"][metric]["delta"] == pytest.approx(expected)
        assert row["minus_BF16"][metric]["ci95"] == pytest.approx([expected]*2)


def test_centered_attention_translation(block):
    centered = s.Block(block.dots, "center8", {})
    gen = torch.Generator().manual_seed(71)
    q, k, v = (torch.randint(-s.UNIT, s.UNIT, (1, 1, 4, 8), generator=gen) for _ in range(3))
    offset = torch.arange(8) * s.UNIT
    assert torch.equal(centered.attention(q, k, v), centered.attention(q, k + offset, v))


def test_combined_key_correction(block):
    gen = torch.Generator().manual_seed(147)
    q, k, v = (torch.randint(-s.UNIT, s.UNIT, (1, 1, 8, 16), generator=gen) for _ in range(3))
    b = s.Block(block.dots, "center8-k2@10", {})
    y = b.attention(q, k, v)
    assert torch.equal(y, s.Block(block.dots, "k2", {}).attention(q, k - k[..., :1, :], v))
    assert not torch.equal(y, s.Block(block.dots, "center8", {}).attention(q, k, v))
    assert b.residual(torch.tensor([-513, -512, 511, 512])).tolist() == [-1024, 0, 0, 1024]
    assert s.register_range([dict(batch_bounds=list(map(int, b.bounds[0])))])["signed_bits"] == 2


def test_interrupted_validation(tmp_path, monkeypatch):
    output = tmp_path / "out.json"
    calls = []

    def fake(model, layers, ids, mode, *args):
        calls.append(mode)
        if len(calls) == 4:
            raise InterruptedError
        return [dict(loss=128 if mode == "k2" else 129, pred=[0]*128, agree=128,
                     correct=0, batch_bounds=[-128, 127]) for _ in ids]

    monkeypatch.setattr(s, "load", lambda *_: (None, None, None, None, torch.zeros(64, 129)))
    monkeypatch.setattr(s.q, "ready", lambda: None)
    monkeypatch.setattr(s.q, "kernel", lambda: None)
    monkeypatch.setattr(s.q, "evaluate", fake)
    monkeypatch.setattr(s, "evaluate", fake)
    args = (tmp_path, "FULL", output, 2)
    with pytest.raises(InterruptedError):
        s.run(*args, [8, 20], True)
    assert not output.exists()
    with pytest.raises(ValueError, match="progress plan"):
        s.run(*args, [10], True)
    s.run(*args, [8, 20], True)
    assert calls == ["BF16", "Log8-Q14", "center8", "k2", "k2", "center8-k2", "INT8-full", "k2@8"]
    report = json.loads(output.read_text())
    assert report["winner"] == "k2"
    assert report["registers"]["k2@8"]["signed_bits"] == 8
    assert set(report["domains"]) == {"wiki", "python"}


@pytest.mark.parametrize("tag", ["FULL", "SMOLLM2", "PYTHIA"])
def test_validation_report(tag):
    data = json.loads((s.REF / f"R1_FULL_BLOCK_LOG8_64DOC_{tag}.json").read_text())
    prior = json.loads((s.REF / data["reference"]).read_text())
    assert data["reference_sha256"] == s.multi.digest(s.REF / data["reference"])
    assert data["checkpoint"] == prior["plan"]["checkpoint"]
    assert data["indices"] == list(range(64))
    assert data["draws"] == 10000 and data["seed"] == 20261219
    assert data["sources"][Path(s.__file__).name] == s.multi.digest(Path(s.__file__))
    docs, rows = data["documents"], data["summary"]
    assert data["winner"] == min(s.FIXES, key=lambda m: rows[m]["nll"])
    modes = {*s.FIXES, "INT8-full"} | {f"{data['winner']}@{b}" for b in (8, 10, 12, 14, 16)}
    assert set(data["registers"]) == modes
    assert set(rows) == modes | {"BF16", "Log8-Q14"}
    for doc, old in zip(docs, prior["documents"], strict=True):
        assert doc["ids_sha256"] == old["ids_sha256"]
        assert doc["tokens"] == doc["scores"]["BF16"]["agree"] == 128
        assert doc["scores"]["Log8-Q14"]["loss"] == old["scores"]["Log8-Q14"]["loss"]
        assert set(doc["scores"]) == set(rows)
        for r in doc["scores"].values():
            assert 0 <= r["correct"] <= 128 and 0 <= r["agree"] <= 128
            assert math.isfinite(r["loss"]) and r["loss"] > 0
    for r in data["registers"].values():
        bound = 1 << (r["signed_bits"] - 1)
        assert -bound <= r["minimum"] <= r["maximum"] < bound
        assert r["minimum"] < -bound // 2 or r["maximum"] >= bound // 2
    assert s.summarize(docs, rows) == rows
    for domain, n in (("wiki", 48), ("python", 16)):
        subset = [d for d in docs if d["domain"] == domain]
        assert len(subset) == n
        assert s.summarize(subset, rows) == data["domains"][domain]
