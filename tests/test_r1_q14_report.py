"""Offline qualification of exact Q14 aggregation, progress and evidence."""
import json
import math
from pathlib import Path
from types import SimpleNamespace

import pytest
import torch

from experiments.eml_lm_scaling import r1_q14_report as report

q = report.q


def test_paired_strata():
    # One document per stratum makes all paired draws identical.
    docs = [dict(domain=d, tokens=n, scores={
        mode: dict(loss=n+i, agree=n-i, correct=i) for i, mode in enumerate(report.MODES)})
        for d, n in (("wiki", 2), ("python", 4))]
    result = report.summarize(docs)["all"]
    paired = result["paired"]["Log8-Q14 minus INT8-Q14"]
    for name, delta in (("accuracy", 1/3), ("agreement", -1/3), ("nll", 1/3),
                        ("perplexity", math.exp(5/3)-math.exp(4/3))):
        assert paired[name]["delta"] == pytest.approx(delta)
        assert paired[name]["ci95"] == pytest.approx([delta, delta])


def test_full_resume(monkeypatch, tmp_path):
    class Body(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.embed_tokens = torch.nn.Embedding(8, 4)
            self.projections = torch.nn.ModuleList([torch.nn.Linear(4, 4) for _ in range(196)])

        def forward(self, inputs_embeds, **kwargs):
            x = inputs_embeds
            for layer in self.projections:
                x = layer(x)
            return SimpleNamespace(last_hidden_state=x)

    model = torch.nn.Module()
    model.model = Body()
    model.lm_head = torch.nn.Linear(4, 8)
    model.bfloat16().eval()
    docs = [dict(domain="wiki" if i < 48 else "python", source=str(i), tokens=2)
            for i in range(64)]
    ids = torch.arange(64*3).reshape(64, 3) % 8
    monkeypatch.setattr(q, "WORK", tmp_path)
    monkeypatch.setattr(q, "ready", lambda: None)
    monkeypatch.setattr(torch, "set_num_interop_threads", lambda _: None)
    monkeypatch.setattr(q.pilot.r1, "check", lambda _: None)
    monkeypatch.setattr(q.pilot.r1, "load", lambda *_: (model, None))
    monkeypatch.setattr(q, "pinned_corpus", lambda _: (docs, ids))
    packed = []
    pack = q.pack_weights

    def count(weights, mode):
        packed.append(mode)
        return pack(weights, mode)

    monkeypatch.setattr(q, "pack_weights", count)
    q.run(tmp_path)
    assert len(packed) == 197*2
    path = tmp_path/"full.json"
    state = json.loads(path.read_text())
    data = report.report(state)
    assert data["summary"]["all"]["tokens"] == 128
    del state["batches"]["7"]["runs"]["Log8-Q14"]
    with pytest.raises(ValueError):
        report.report(state)
    q.study.save(path, state)
    packed.clear()
    q.run(tmp_path)
    assert packed == ["Log8"]*197
    restored = json.loads(path.read_text())
    assert report.report(restored)["documents"] == data["documents"]
    restored["batches"]["0"]["runs"]["BF16"]["rows"][0]["agree"] = 0
    with pytest.raises(ValueError):
        report.report(restored)
    docs[0]["source"] = "changed"
    with pytest.raises(ValueError, match="incompatible resume"):
        q.run(tmp_path)


def test_full_evidence():
    root = q.pilot.ROOT/"docs/research"
    data = json.loads((root/"R1_Q14_FULL.json").read_text())
    expanded = json.loads((root/"R1_LOG_EXPANDED.json").read_text())
    assert data["plan"]["checkpoint"] == expanded["checkpoint"] == q.pilot.r1.SHA
    assert data["plan"]["projections"] == 197
    for path in (Path(q.__file__), q.CPP, q.RTL, Path(q.study.__file__),
                 Path(q.pilot.__file__), Path(q.pilot.r1.__file__)):
        source = root.parent.parent/"tests/fixtures/q14/full_model.py.txt" if path == Path(q.__file__) else path
        assert data["plan"]["sources"][path.name] == q.study.digest(source.read_bytes())
    docs = data["documents"]
    assert len(docs) == 64
    for doc, ref in zip(docs, expanded["documents"], strict=True):
        assert doc["ids_sha256"] == ref["ids_sha256"]
        assert doc["tokens"] == 128 and doc["domain"] == ref["domain"]
        assert doc["scores"]["BF16"]["agree"] == 128
        for row in doc["scores"].values():
            assert 0 <= row["correct"] <= 128 and 0 <= row["agree"] <= 128
            assert 0 < row["loss"] < math.inf
    assert data["summary"] == report.summarize(docs)
    assert len(data["timing"]) == 8
    for mode in report.MODES:
        seconds = sum(batch[mode]["seconds"] for batch in data["timing"])
        assert data["throughput"][mode] == dict(seconds=seconds, tokens_per_second=8192/seconds)
