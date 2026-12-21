"""Checkpoint-free checks for the larger paired study."""
import json
import math

import pytest
import torch

from experiments.eml_lm_scaling import r1_log_expanded as study


@pytest.mark.parametrize("mode", study.MODES)
def test_projection(mode):
    layer = torch.nn.Linear(3, 4097, dtype=torch.bfloat16)
    x = torch.tensor([[[0., 0., 0.], [1., -1., .43]]])
    inputs = x.repeat(len(study.MODES[mode]), 1, 1)
    actual = study.project(layer, inputs, mode)
    for name, row in zip(study.MODES[mode], actual, strict=True):
        values = study.decode(x, mode) if name.endswith("+A") else x
        expected = torch.nn.functional.linear(values, study.decode(layer.weight.float(), mode),
                                               layer.bias.float())
        torch.testing.assert_close(row, expected[0])
    assert study.decode(x, "Sym127").tolist()[0][1][:2] == [1, -1]


def test_score():
    scores, pred = study.measure(torch.tensor([[0., 1.], [2., 0.]]),
                                 torch.tensor([1, 1]), torch.tensor([0, 1]))
    assert pred.tolist() == [1, 0]
    assert scores["agree"] == 0 and scores["correct"] == 1
    assert scores["loss"] == pytest.approx(math.log1p(math.exp(-1))+math.log1p(math.exp(2)))


def test_stratified_pairs():
    docs = [dict(domain=d, tokens=n, scores={k: dict(loss=n+(k=="Log8"), correct=1, agree=1)
            for k in study.NAMES}) for d, n in [("wiki", 1), ("python", 3)]]
    row = study.summarize(docs)["all"]
    assert row["paired"]["Log8 minus INT8"]["ci95"] == [.5, .5]
    assert row["scores"]["Log8"]["perplexity"] == math.exp(1.5)
    assert row["scores"]["Log8"]["accuracy"] == .5


def test_expanded_evidence():
    path = study.pilot.ROOT/"docs/research/R1_LOG_EXPANDED.json"
    data = json.loads(path.read_text())
    assert not data["smoke"] and data["checkpoint"] == study.pilot.r1.SHA
    assert data["wiki_revision"] == study.REV and data["parquet_sha256"] == study.PARQUET
    assert data["code_revision"] == study.COMMIT and data["code_sha256"] == study.CODE
    docs = data["documents"]
    assert len({d["ids_sha256"] for d in docs}) == len(docs) == 64
    assert len({(d["domain"], d["source"]) for d in docs}) == 64
    for doc in docs:
        assert doc["tokens"] == 128 and doc["scores"]["BF16"]["agree"] == 128
        assert set(doc["scores"]) == set(study.NAMES)
        for row in doc["scores"].values():
            assert math.isfinite(row["loss"]) and row["loss"] > 0
            assert 0 <= row["correct"] <= 128 and 0 <= row["agree"] <= 128
    assert [data["summary"][d]["tokens"] for d in ("wiki", "python", "all")] == [6144, 2048, 8192]
    assert data["summary"] == study.summarize(docs)
    assert data["peak_rss_kib"] < 10*1024**2
    assert data["packed_bytes"]["BF16"] == 3554176000
    assert all(data["packed_bytes"][n] == 2013794816 for n in study.NAMES[1:])
