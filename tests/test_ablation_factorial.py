import math

import pytest
import torch
from torch import nn

from experiments.eml_lm_scaling import ablation_factorial as ab
from experiments.eml_lm_scaling.corpus import Corpus
from experiments.eml_lm_scaling.models import LogMuP_PureEML_LM, LogMuP_Sinh2, Shape

TINY = Shape(8, 16, 1, 2)


@pytest.fixture(scope="module", autouse=True)
def one_thread():
    old = torch.get_num_threads()
    torch.set_num_threads(1)
    yield
    torch.set_num_threads(old)


def test_dense_matches_interleaved_logmup_jacobian():
    layer = LogMuP_Sinh2(8, 16)
    dense = ab.tangent_linear(layer)
    zero = torch.zeros(8)
    torch.testing.assert_close(dense(zero), layer(zero))
    torch.testing.assert_close(dense.weight, torch.autograd.functional.jacobian(layer, zero))


def test_full_logmup_matches_original():
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(31)
        reference = LogMuP_PureEML_LM(TINY)
    tokens = torch.arange(16).reshape(2, 8)
    model = ab.build(TINY, 31, "logmup", "sinh")
    torch.testing.assert_close(model(tokens), reference(tokens), rtol=0, atol=0)


@pytest.mark.parametrize("projection", ["dense", "logmup"])
def test_only_attention_changes(projection):
    standard, sinh = [ab.build(TINY, 31, projection, a) for a in ("standard", "sinh")]
    torch.testing.assert_close(standard.state_dict(), sinh.state_dict(), rtol=0, atol=0)
    tokens = torch.arange(16).reshape(2, 8)
    assert not torch.allclose(standard(tokens), sinh(tokens))
    for model in (standard, sinh):
        assert sum(isinstance(m, nn.Linear) for m in model.modules()) == (7 if projection == "dense" else 0)
        assert sum(isinstance(m, LogMuP_Sinh2) for m in model.modules()) == (7 if projection == "logmup" else 0)
        changed = tokens.clone()
        changed[:, 4:] += 5
        torch.testing.assert_close(model(tokens)[:, :4], model(changed)[:, :4])


def test_identical_streams_all_arms(monkeypatch):
    original = Corpus.batches
    seen = []

    def trace(self, split, tokens, batch_size, seed):
        batches = []
        seen.append((split, seed, batches))
        for x, y in original(self, split, tokens, batch_size, seed):
            batches.append((x.numpy().tobytes(), y.numpy().tobytes()))
            yield x, y

    monkeypatch.setattr(Corpus, "batches", trace)
    report = ab.run(seeds=(7, 31), budgets=(128, 256), batch=1, val_tokens=128)
    assert [s for s, _, _ in seen] == ["train", "val", "val"] * 8
    assert seen == seen[:3] * 8 and seen[1] == seen[2]
    assert report["total_train_tokens"] == report["total_validation_tokens"] == 2048
    assert len(report["rows"]) == 16
    assert all(math.isfinite(r["val_nll_nats"]) and r["train_seconds"] > 0 for r in report["rows"])
    assert report["summary"][-1]["means"].keys() == {"_".join(a) for a in ab.ARMS}


def test_signed_main_effects_and_interaction():
    rows = [dict(seed=7, projection=p, attention=a, D=128, val_nll_nats=n, train_seconds=1)
            for (p, a), n in zip(ab.ARMS, [3, 4, 5, 8], strict=True)]
    assert ab.summarize(rows, [7], 128)["paired_nll_effects"] == {
        "logmup_minus_dense": 3, "sinh_minus_standard": 2, "interaction": 2,
    }


@pytest.mark.parametrize("kind", ["dense_output", "dense_body"])
def test_partial_projection(kind):
    model = ab.build(TINY, 7, kind, "sinh")
    assert isinstance(model.output, nn.Linear) == (kind == "dense_output")
    assert isinstance(model.blocks[0].q, nn.Linear) == (kind == "dense_body")
    assert ab.counts(model)["N_total"] == TINY.total
