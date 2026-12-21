from collections import Counter

import pytest
import torch

from experiments.eml_lm_scaling.models import LogMuP_Sinh2, eml_squash
from experiments.eml_lm_scaling.readout_recovery import FullSinh, build
from experiments.eml_lm_scaling.recurrent_eval import rule_path, suites
from experiments.eml_lm_scaling.recurrent_memory import (
    Recurrent,
    encode,
    examples,
    pack,
    tokenise,
)
from experiments.eml_lm_scaling.recurrent_stress import documents


def test_pairs_and_labels():
    for name, rows in suites():
        assert len(rows) == 100
        for (a, q, p), (b, k, r) in zip(rows[::2], rows[1::2], strict=True):
            assert Counter(a) == Counter(b) and q == k and p[-1] != r[-1]
            if name != "repeat":
                assert rule_path(a, q) == p and rule_path(b, k) == r


def test_different_lengths_same_document():
    for sides in documents(count=5):
        assert Counter(sides[0][0]) == Counter(sides[1][0])
        for text, paths in sides:
            assert [len(p) - 1 for p in paths] == [1, 3, 5]
            assert all(rule_path(text, p[0]) == p[1:] for p in paths)


def test_no_label_leakage_and_token_width():
    assert tokenise(b"Ada=HQ5;") == [b"Ada", b"=", b"HQ5", b";"]
    with pytest.raises(ValueError):
        encode(b"a" * 11)
    rows = list(examples(0, 3, 2))
    for x, y in zip(pack(rows), pack([(t, k, []) for t, k, _ in rows]), strict=True):
        assert torch.equal(x, y)


def test_feedback_has_gradient_and_padding_is_excluded():
    net = Recurrent(torch.randn(256, 16))
    ids, keys = pack(list(examples(3, 4, 2)))
    cache = net.prepare(ids)
    logits, q = net.step(cache, net.represent(keys))
    assert (logits[:, :-1][ids[:, :, 0] == 256] < -9000).all()
    nxt, _ = net.step(cache, q)
    grad = torch.autograd.grad(nxt[:, :-1].max(1).values.sum(), logits)[0]
    assert torch.isfinite(grad).all() and grad.abs().sum() > 0


def test_cycle_and_budget_exits():
    model = Recurrent(torch.randn(256, 8))
    for p in model.parameters():
        p.data.zero_()
    model.stop.data.fill_(-1)
    assert model.follow(b"A A", b"A") == ([], "cycle")
    assert model.follow(b"A B", b"A", 1) == ([b"B"], "limit")
    assert model.follow(b"", b"A") == ([], "missing")


def test_sinh_projection_matches_grouped_at_init_and_four_exponentials():
    torch.manual_seed(7)
    source = LogMuP_Sinh2(8, 12, is_output=True)
    layer = FullSinh(source)
    x = torch.randn(4, 8)
    torch.testing.assert_close(layer(x), source(x))
    with torch.no_grad():
        layer.weight.normal_()
    w = layer.weight[None]
    z = eml_squash(x)[:, None]
    direct = ((w + z).exp() - (w - z).exp() - (-w + z).exp() + (-w - z).exp()).sum(
        -1
    ) / 8 + layer.bias
    torch.testing.assert_close(layer(x), direct)
    assert (
        len(
            {
                sum(p.numel() for p in build(7, k).parameters())
                for k in ("grouped", "dense", "full")
            }
        )
        == 1
    )
