import random

import pytest
import torch

from experiments.eml_lm_scaling.memory_eval import challenge, controls, scope_pair
from experiments.eml_lm_scaling.memory_reader import WIDTH, Reader, sample, windows


def test_match_padding_excludes_query():
    offsets, rows = windows(b"A=1A", 65)
    assert offsets == [0, 3]
    assert rows[0][:3] == list(b"=1A")
    assert rows[1] == [256] * WIDTH
    assert Reader().predict(b"?", lambda: 17) == 17


def test_temporal_rank_discounts_rejected_mentions():
    model = Reader()
    with torch.no_grad():
        model.recency.fill_(3)
    assert model.rank(torch.tensor([10.0, -10.0, 6.0, -10.0])).argmax() == 2


@pytest.mark.parametrize("wide", [False, True])
def test_training_targets_are_visible_digits(wide):
    rng = random.Random(31)
    for n in (512, 2048, 8192):
        for _ in range(25):
            rows, targets, query = sample(rng, n, wide)
            assert len(rows) == len(targets) == 8 and query[0] == 63
            assert 2 <= sum(t > 0 for t in targets) <= 4
            for row, t in zip(rows, targets):
                if t:
                    assert 48 <= row[t - 1] <= 57


@pytest.mark.parametrize("kind", ["before", "after", "new_keys", "new_format", "fresh"])
def test_controls_and_swaps(kind):
    (a, x), (b, y) = challenge(2048, kind, 102)
    assert len(a) == len(b) == 2047
    assert sorted(a) == sorted(b)
    assert {i for i, (u, v) in enumerate(zip(a, b)) if u != v} == {p for _, _, p in x}
    for text, labels in [(a, x), (b, y)]:
        for k, d, pos in labels:
            assert text[pos] == d
            routes = controls(text + bytes([k]))
            assert routes["broad"] == pos
            assert (routes["last"] == pos) == (kind == "before")


def test_missing_has_no_valid_records():
    ((buf, queries),) = challenge(2048, "missing", 100)
    for key, _, _ in queries:
        assert controls(buf + bytes([key]))["broad"] is None


def test_scope_changes_answer_but_not_visible_evidence():
    (a, x), (b, y) = scope_pair()
    assert x != y and a != b
    assert windows(a[:-2], a[-1]) == windows(b[:-2], b[-1])
