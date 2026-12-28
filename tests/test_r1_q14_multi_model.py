"""Local, checkpoint-free tests and verification of the published model runs."""
import json
from pathlib import Path

import pytest
import torch

from experiments.eml_lm_scaling import r1_q14_multi_model as multi

q = multi.q
ROOT = q.pilot.ROOT/"docs/research"


@pytest.fixture(scope="module")
def dots():
    return q.kernel()


@pytest.mark.parametrize("family,count,tied,biased", [
    ("llama", 8, True, 0), ("gpt_neox", 5, False, 4), ("gpt2", 5, True, 4)])
@torch.inference_mode()
def test_causal_forward(dots, family, count, tied, biased):
    hf = pytest.importorskip("transformers")
    config = hf.AutoConfig.for_model(family, vocab_size=32, hidden_size=16,
                                     num_attention_heads=2, num_hidden_layers=1,
                                     intermediate_size=32, tie_word_embeddings=tied)
    model = hf.AutoModelForCausalLM.from_config(config).eval().bfloat16().float()
    ids = torch.arange(12).view(2, 6)
    native = multi.causal_logits(model, ids[:, :-1])
    layers = multi.prepare(model, count)
    with pytest.raises(ValueError, match="projections"):
        multi.prepare(model, count+1)
    assert sum(p.bias is not None for p in layers) == biased
    assert (model.get_output_embeddings().weight is model.get_input_embeddings().weight) == tied
    cache = {}
    gold = native.argmax(-1).tolist()
    for mode in multi.report.MODES:
        rows = q.evaluate(model, layers, ids, mode, dots, gold, cache, multi.causal_logits)
        if mode == "BF16":
            for i, row in enumerate(rows):
                assert row["pred"] == gold[i]
                assert row["loss"] == pytest.approx(q.study.measure(native[i], ids[i, 1:], None)[0]["loss"])
        else:
            assert rows == q.evaluate(model, layers, ids, mode, dots, gold, cache, multi.causal_logits)
    assert len(cache) == 2*count
    torch.testing.assert_close(multi.causal_logits(model, ids[:, :-1]), native)


def test_coverage_failure_restores_forward():
    layer = torch.nn.Linear(4, 4)
    ids = torch.ones(1, 4, dtype=torch.long)

    def twice(model, inputs):
        return model(model(torch.ones(1, 3, 4)))

    with pytest.raises(RuntimeError, match="coverage"):
        q.evaluate(layer, [layer], ids, "BF16", None, None, logits_fn=twice)
    assert "forward" not in vars(layer)


@pytest.mark.parametrize("name,count,tied,biased", [
    ("SMOLLM2", 225, True, 0), ("PYTHIA", 97, False, 96)])
def test_evidence(name, count, tied, biased):
    data = json.loads((ROOT/f"R1_Q14_{name}.json").read_text())
    plan = data["plan"]
    assert (plan["projections"], plan["tied"], plan["biased"]) == (count, tied, biased)
    for path in (Path(multi.__file__), Path(q.__file__), Path(multi.report.__file__),
                 Path(q.study.__file__), q.CPP, q.RTL):
        assert plan["sources"][path.name] == multi.digest(path)
    reference = json.loads((ROOT/"R1_Q14_FULL.json").read_text())
    docs = data["documents"]
    assert len(docs) == len({d["ids_sha256"] for d in docs}) == 64
    for doc, original in zip(docs, reference["documents"], strict=True):
        for key in ("domain", "source", "tokens"):
            assert doc[key] == original[key]
        assert doc["scores"]["BF16"]["agree"] == 128
    assert data["draws"] == 10000
    assert data["summary"] == multi.report.summarize(docs)
    assert len(data["timing"]) == 8
    for mode in multi.report.MODES:
        elapsed = sum(batch[mode]["seconds"] for batch in data["timing"])
        assert data["throughput"][mode]["tokens_per_second"] == 8192/elapsed


def test_opening_uses_config_bos_once():
    class Tokenizer:
        def encode(self, text, **kwargs):
            assert kwargs == dict(add_special_tokens=False, truncation=True, max_length=128)
            return [7]*128

    assert multi.OpeningTokenizer(Tokenizer(), 0).encode("text") == [0]+[7]*128
    with pytest.raises(ValueError, match="BOS"):
        multi.OpeningTokenizer(Tokenizer(), None)


def test_resume_checks_identity_before_scoring(tmp_path):
    path = tmp_path/"progress.json"
    plan = dict(checkpoint={"model.safetensors": "a"}, projections=1)
    q.study.save(path, dict(plan=plan, batches={}))
    with pytest.raises(ValueError, match="incompatible resume"):
        q.run_batches(None, [], [], None, None, dict(plan, checkpoint={"model.safetensors": "b"}),
                      [], multi.report.MODES, path, multi.causal_logits)
