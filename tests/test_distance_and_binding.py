import random

import pytest
import torch

from experiments.eml_lm_scaling.assistant_and_100m_campaign import generate_assistant_reply
from experiments.eml_lm_scaling.distance_pilot import batch, Recall
from experiments.eml_lm_scaling.frozen_binding import features, pairs, score
from experiments.eml_lm_scaling.models import Shape, LogMuP_PureEML_LM, eml_center


def test_pair_content_and_labels():
    rows = list(pairs(119, 128))
    assert not {r[0] for r in rows} & {r[0] for r in pairs(120, 48)}
    for (left, pos, a), (right, q, b) in zip(rows[::2], rows[1::2]):
        assert sorted(left) == sorted(right) and a != b and pos == q
        assert (left[pos], right[pos]) == (a, b)
    x, y = batch(random.Random(42), 2048, 16, 10)
    assert torch.equal(x[:, 205], y)
    assert torch.equal(x[:, 204], x[:, -1])
    assert torch.all(y[::2] != y[1::2])
    assert torch.equal(x[::2].sort().values, x[1::2].sort().values)


@pytest.mark.parametrize("kind,slopes", [("shared", [1., 1.]), ("mixed", [1., 0.]), ("global", [0., 0.])])
def test_last_query_matches_full_causal(kind, slopes):
    model = Recall(kind)
    ids, _ = batch(random.Random(5), 64, 2)
    lag = torch.arange(64)[:, None] - torch.arange(64)
    bias = -torch.tensor(slopes)[:, None, None] * torch.log1p(lag.clamp_min(0))
    bias.masked_fill_(lag < 0, -torch.inf)
    x = model.block(model.encode(ids), bias)
    expected = model.output(eml_center(x[:, -1]))
    torch.testing.assert_close(model(ids), expected)


def test_feature_extraction_on_padded_inputs():
    model = LogMuP_PureEML_LM(Shape(16, 32, 1, 2))
    rows = list(pairs(120, 3))
    xs, out = features(model, rows)
    for i, (buf, pos, _) in enumerate(rows):
        expected = model(torch.tensor([list(buf)]))[0]
        torch.testing.assert_close(model.output(xs[1, i]), expected[pos])
        torch.testing.assert_close(out[i], expected[-1])
    assert score(torch.eye(4), torch.tensor([0, 1, 2, 1])) == dict(correct=3, both=1)


@pytest.mark.parametrize("window", [8, 2048])
def test_cache_in_assistant(window):
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(45)
        model = LogMuP_PureEML_LM(Shape(16, 32, 2, 2))
        kwargs = dict(max_new_bytes=10, context_window=window)
        full = generate_assistant_reply(model, "Olá", use_cache=False, **kwargs)
        cached = generate_assistant_reply(model, "Olá", **kwargs)
        assert cached["cache_bytes"] > 0 and full["cache_bytes"] == 0
        assert cached["cache_rebuilds"] == (9 if window == 8 else 0)
        for field in ("assistant_reply", "prefix_bytes_evicted", "generated_bytes"):
            assert cached[field] == full[field]


def test_mixed_heads_keep_causal_mask_and_cache_parity():
    from experiments.eml_lm_scaling.cached_decode import CachedDecoder
    model = LogMuP_PureEML_LM(Shape(16, 32, 2, 4)).eval()
    model.mixed_distance = True
    ids = torch.tensor([[7, 8, 9, 10, 11]])
    decoder = CachedDecoder(model, 4)
    torch.testing.assert_close(decoder.prefill(ids[:, :3]), model(ids)[0, 2])
    torch.testing.assert_close(decoder.step(10), model(ids)[0, 3])
    torch.testing.assert_close(decoder.step(11), model(ids[:, 1:])[0, -1])
