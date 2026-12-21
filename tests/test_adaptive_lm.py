from collections import Counter

import pytest
import torch

from experiments.eml_lm_scaling.adaptive_data import battery, training
from experiments.eml_lm_scaling.adaptive_eval import oracle
from experiments.eml_lm_scaling.adaptive_lm import AdaptiveLM, objective
from experiments.eml_lm_scaling.profile_memory import MarkdownMemory
from experiments.eml_lm_scaling.readout_recovery import build


def test_graph_disjoint_and_matched_edits():
    seen = set()
    for seed in (7, 31):
        for phase, n in [("core", 360), ("language", 240)]:
            for i in range(n):
                seen.update(g for _, _, g in training(seed, phase, i))
    for name, rows in battery():
        assert len(rows) == 100
        for (a, y, g), (b, z, h) in zip(rows[::2], rows[1::2], strict=True):
            assert g not in seen and h not in seen and g != h
            seen.update([g, h])
            assert Counter(a) == Counter(b) and y[-1] != z[-1]
            assert oracle(a, name[:-1]) == y[-1] and oracle(b, name[:-1]) == z[-1]


@pytest.mark.parametrize("strict", [True, False])
def test_gradients_and_early_exit(strict):
    torch.manual_seed(7)
    net = AdaptiveLM(build(7, "full"), 64)
    net.hidden_only = strict
    x = torch.tensor([list(buf) for buf, _, _ in training(7, "core", 100)])
    logits, halts = net(x, 3)
    scores, d = net.predict(x, 3)
    torch.testing.assert_close(scores, logits[torch.arange(len(x)), d - 1])
    objective(logits, halts, torch.tensor([[65]] * len(x)), "answer").backward()
    for param in (
        net.relative,
        net.role[0].weight,
        net.lm.base.blocks[0].q.weights,
        net.lm.base.output.weight,
    ):
        assert param.grad.isfinite().all() and param.grad.abs().sum() > 0


def test_only_final_label_used():
    logits = torch.randn(2, 3, 256)
    halt = torch.randn(2, 3)
    a = objective(logits, halt, torch.tensor([[70, 65], [88, 67]]), "answer")
    b = objective(logits, halt, torch.tensor([[65], [67]]), "answer")
    assert a == b


def test_private_profile_reload_update_forget(tmp_path):
    store = MarkdownMemory(tmp_path / "demo")
    store.remember("owner", "A")
    store.remember("city", "B")
    store.remember("owner", "C")
    assert MarkdownMemory(tmp_path / "demo").prompt("owner", "?") == b"C ?"
    assert not MarkdownMemory(tmp_path / "other").read()
    with pytest.raises(ValueError):
        store.remember("owner", "a\n- injected")
    with pytest.raises(ValueError):
        store.prompt("city", "?", 1)
    store.forget("owner")
    with pytest.raises(KeyError):
        store.prompt("owner", "?")
    assert store.read() == {"city": "B"}


def test_preexisting_notes_never_overwritten(tmp_path):
    notes = tmp_path / "memory.md"
    notes.write_text("# Personal notes\n")
    with pytest.raises(ValueError):
        MarkdownMemory(tmp_path).remember("city", "B")
    assert notes.read_text() == "# Personal notes\n"


def test_deeper_budget_must_improve_and_meet_threshold():
    from experiments.eml_lm_scaling.adaptive_report import verdict

    scores = {k: {"both": 40, "budgets": [30], "right_depth": 80} for k, _ in battery()}
    assert verdict(scores) == []
    scores["compact5"]["budgets"] = [31]
    scores["count3"]["both"] = 39
    assert verdict(scores) == ["count3", "compact5_gain"]
