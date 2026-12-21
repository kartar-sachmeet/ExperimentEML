import math

import pytest
import torch

from experiments.eml_lm_scaling import campaign4_paired as c4
from experiments.eml_lm_scaling.corpus import Corpus


def test_real_cpu_pairs_replay_identical_windows(monkeypatch):
    original = Corpus.batches
    streams = []

    def trace(self, split, tokens, batch_size, seed):
        batches = []
        streams.append((split, seed, batches))
        for x, y in original(self, split, tokens, batch_size, seed):
            batches.append((x.numpy().tobytes(), y.numpy().tobytes()))
            yield x, y

    monkeypatch.setattr(Corpus, "batches", trace)
    threads = torch.get_num_threads()
    try:
        torch.set_num_threads(1)
        report = c4.compare(seeds=[7, 31], budgets=[256, 384], val_tokens=128)
    finally:
        torch.set_num_threads(threads)

    assert [s for s, _, _ in streams] == ["train", "val", "val"] * 4
    assert streams == streams[:3] * 4
    assert streams[1] == streams[2]
    assert all(seed == 73 and batches for _, seed, batches in streams)
    assert report["total_train_tokens"] == 4 * 384
    assert report["total_validation_tokens"] == 8 * 128
    assert [(p["seed"], p["D"]) for p in report["pairs"]] == [
        (7, 256), (7, 384), (31, 256), (31, 384)
    ]
    for pair in report["pairs"]:
        dense, eml = pair["dense"], pair["eml"]
        assert (dense["architecture"], eml["architecture"]) == (c4.DENSE, c4.EML)
        assert dense["N_total"] == eml["N_total"] == c4.MICRO[0].total
        assert pair["eml_minus_dense_nll"] == eml["val_nll_nats"] - dense["val_nll_nats"]
        for row in (dense, eml):
            assert row["device"] == "cpu" and row["train_seconds"] > 0
            assert math.isfinite(row["val_nll_nats"])
    for summary in report["means_by_budget"]:
        deltas = [p["eml_minus_dense_nll"] for p in report["pairs"] if p["D"] == summary["D"]]
        assert summary["mean_eml_minus_dense_nll"] == pytest.approx(sum(deltas) / 2)


def test_corpus_hash_required(monkeypatch):
    monkeypatch.setattr(c4, "CORPUS_SHA256", "0" * 64)
    with pytest.raises(ValueError, match="SHA-256"):
        c4.compare()


@pytest.mark.parametrize("kwargs", [
    dict(seeds=[7, 7]), dict(budgets=[]), dict(budgets=[128, 512]),
    dict(budgets=[256, 257]), dict(val_tokens=127), dict(val_tokens=128 * 4000),
])
def test_invalid_protocol_rejected_before_training(monkeypatch, kwargs):
    monkeypatch.setattr(c4, "train_run", lambda *a, **kw: pytest.fail("started training"))
    with pytest.raises(ValueError):
        c4.compare(**kwargs)


@pytest.mark.parametrize("arch", ["StandardTransformerLM", c4.DENSE])
def test_cli_fixed_rates_at_every_update(monkeypatch, tmp_path, arch):
    import json
    import sys
    from torch.optim.optimizer import register_optimizer_step_pre_hook
    from experiments.eml_lm_scaling.optimizer import HardwareOptimizerEmulation

    observed = []

    def trace_step(optimizer, args, kwargs):
        observed.append((type(optimizer), {group["lr"] for group in optimizer.param_groups}))

    output = tmp_path / "report.json"
    monkeypatch.setattr(sys, "argv", [
        "campaign4_paired", "--dense-arch", arch, "--dense-lr", "0.001",
        "--eml-lr", "0.00390625", "--seeds", "7", "--output", str(output),
    ])
    threads = torch.get_num_threads()
    try:
        with register_optimizer_step_pre_hook(trace_step):
            c4.main()
    finally:
        torch.set_num_threads(threads)
    report = json.loads(output.read_text())
    assert report["device"] == "cpu"
    assert report["pairs"][0]["dense"]["architecture"] == arch
    assert report["fixed_lr_overrides"] == {arch: 0.001, c4.EML: 2**-8}
    assert observed == [(torch.optim.AdamW, {0.001})] * 2 + [(HardwareOptimizerEmulation, {2**-8})] * 2


def test_invalid_rates_and_unavailable_cuda(monkeypatch):
    with pytest.raises(ValueError, match="ShiftAdamW"):
        c4.compare(eml_lr=0.01)
    with pytest.raises(ValueError, match="dense LR"):
        c4.compare(dense_lr=float("nan"))
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)
    with pytest.raises(ValueError, match="unavailable"):
        c4.compare(device="cuda")
