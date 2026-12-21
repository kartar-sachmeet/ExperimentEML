import random

import pytest
import torch

from experiments.eml_lm_scaling.parallel_eval import probes, rule
from experiments.eml_lm_scaling.parallel_memory import Trial, make_data, span_read


@pytest.mark.parametrize("name", ["context", "selector", "joint"])
def test_no_peeking_and_gradients(name):
    torch.manual_seed(91)
    model = Trial("output", name, 7)
    x = torch.tensor([list(b"A=4 ; B=2 ?A"), list(b"A=4 ; B=9 ?A")])
    logits = model(x)
    torch.testing.assert_close(logits[0, :8], logits[1, :8])
    logits[0, -1, 52].backward()
    for param in (model.gate.weight, model.base.embedding.weight):
        assert param.grad.isfinite().all() and param.grad.abs().sum() > 0
    if name != "context":
        assert model.selector.weight.grad.abs().sum() > 0


def test_selector_can_move_between_offsets():
    emb = torch.eye(4)[[0, 1, 2, 3, 0]][None]
    z = torch.eye(5)[None]
    for i in (1, 3):
        score = torch.zeros(1, 5, 1)
        score[:, i] = 20
        got = span_read(emb, z, score)
        assert got[0, -1, i] > 0.999
        assert got[0, 0].abs().sum() < 1e-6


def test_pairs_and_rule():
    for name, (x, y) in probes():
        assert torch.equal(x[::2].sort(1).values, x[1::2].sort(1).values)
        assert (y[::2] != y[1::2]).all()
        assert torch.equal(x[::2, -2:], x[1::2, -2:])
        assert ((x[::2] != x[1::2]).sum(1) == 2).all()
        if name in ("adjacent", "decoy", "repeat"):
            assert rule(x, y) == (50 if name == "adjacent" else 0)
        if name == "decoy":
            for row, target in zip(x, y, strict=True):
                i = int(torch.where(row[:-2] == row[-1])[0].item())
                assert (
                    48 <= row[i + 1] <= 57
                    and row[i + 1] != target
                    and row[i + 3] == target
                )


def test_matched_fixed_initialization():
    x, _ = make_data(random.Random(1), 1)
    model = Trial("eml", "joint", 7)
    model.active = False
    torch.testing.assert_close(model(x), Trial("eml", "none", 7)(x), atol=0, rtol=0)


def test_chain_lessons_include_the_intermediate_key():
    from experiments.eml_lm_scaling.parallel_chain import lessons

    x, y = next(lessons(7, count=1))
    assert torch.equal(y[::2], x[1::2, -1])
    for row, target in zip(x, y, strict=True):
        assert bytes([row[-1], 61, target, 59]) in bytes(row[:-2].tolist())


def test_simple_digit_rule_also_handles_heldout_wording():
    for name, (x, y) in probes():
        if name in ("decoy", "repeat"):
            continue
        for row, answer in zip(x, y, strict=True):
            text = bytes(row.tolist())
            start = text[:-2].rfind(text[-1:]) + 1
            assert next(c for c in text[start : start + 10] if 48 <= c <= 57) == answer
