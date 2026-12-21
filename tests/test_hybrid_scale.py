import math

import pytest
import torch
from torch import nn

from experiments.eml_lm_scaling import hybrid_scale as hs
from experiments.eml_lm_scaling.models import LogMuP_Sinh2, StandardTransformerLM, Shape

TINY = Shape(8, 16, 1, 2)


@pytest.fixture(scope="module", autouse=True)
def single_thread():
    previous = torch.get_num_threads()
    torch.set_num_threads(1)
    yield
    torch.set_num_threads(previous)


@pytest.mark.parametrize("shape", hs.SHAPES)
def test_matched_models(shape):
    assert shape.width > 32 and shape.layers > 1
    eml, hybrid, transformer = [hs.build(shape, arm, 7) for arm in hs.ARMS]
    assert type(transformer) is StandardTransformerLM
    assert isinstance(eml.output, LogMuP_Sinh2)
    assert isinstance(hybrid.output, nn.Linear)
    for model in (eml, hybrid, transformer):
        assert sum(p.numel() for p in model.parameters() if p.requires_grad) == shape.total
    for name, p in eml.named_parameters():
        if not name.startswith("output."):
            assert torch.equal(p, hybrid.get_parameter(name))
    zero = torch.zeros(shape.width)
    torch.testing.assert_close(eml.output(zero), hybrid.output(zero))
    _, tangent = torch.autograd.functional.jvp(eml.output, zero, torch.linspace(-1, 1, shape.width))
    torch.testing.assert_close(tangent, hybrid.output.weight @ torch.linspace(-1, 1, shape.width))


@pytest.mark.parametrize("arm", hs.ARMS)
def test_causal_reproducible_forward(arm):
    x = torch.arange(16).reshape(2, 8)
    changed = x.clone()
    changed[:, 4:] += 20
    model = hs.build(TINY, arm, 31)
    torch.testing.assert_close(model(x), hs.build(TINY, arm, 31)(x), rtol=0, atol=0)
    torch.testing.assert_close(model(x)[:, :4], model(changed)[:, :4])


def test_replay_and_metrics(monkeypatch):
    calls = []
    train = hs.train

    def trace(shape, arm, seed, training, validation, budgets):
        calls.append((seed, arm, hs.frame_hash(training), hs.frame_hash(validation)))
        return train(shape, arm, seed, training, validation, budgets)

    monkeypatch.setattr(hs, "train", trace)
    report = hs.run(shapes=(TINY,), seeds=(7, 31), batch=1, budgets=(128, 256), val_tokens=128)
    hashes = report["ordered_frames_sha256"]
    assert hashes["train"] != hashes["val"]
    assert len(calls) == 6
    assert set(calls) == {(s, a, hashes["train"], hashes["val"]) for s in (7, 31) for a in hs.ARMS}
    assert report["total_train_tokens"] == report["total_validation_tokens"] == 1536
    scale = report["scales"][0]
    assert len(scale["rows"]) == 12
    for row in scale["rows"]:
        assert row["train_seconds"] > 0 and math.isfinite(row["val_nll_nats"])
        assert row["steps"] * 128 == row["D"]
        assert row["bits_per_byte"] == pytest.approx(row["val_nll_nats"]/math.log(2))
    for checkpoint in scale["summary"]:
        means = checkpoint["means"]
        for arm in ("eml", "transformer"):
            effect = checkpoint["paired_nll_nats"]["hybrid_minus_" + arm]
            assert effect["mean"] == pytest.approx(
                means["hybrid"]["val_nll_nats"] - means[arm]["val_nll_nats"])


def test_hash_sensitive_to_order():
    batches = [(torch.tensor([[i]]), torch.tensor([[i+1]])) for i in (1, 2)]
    assert hs.frame_hash(batches) != hs.frame_hash(reversed(batches))
