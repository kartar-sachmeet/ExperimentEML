import pytest
import torch

from experiments.eml_lm_scaling.integrated_eval import paired
from experiments.eml_lm_scaling.integrated_trial import build_arm, read_history


def test_memory_reads_only_visible_successors():
    # A B C A. Only the B state should be a strong match for the last A.
    embeddings = torch.eye(3)[[0, 1, 2, 0]][None]
    states = torch.arange(4.0).view(1, 4, 1)
    got = read_history(embeddings, states)
    assert got[0, 0, 0] == 0
    assert got[0, -1, 0].item() == pytest.approx(1, abs=0.001)
    torch.testing.assert_close(
        got[:, :2], read_history(embeddings[:, :2], states[:, :2])
    )
    torch.testing.assert_close(
        got[:, :1], read_history(embeddings[:, :1], states[:, :1])
    )


def test_integrated_is_causal_and_differentiable():
    model = build_arm("memory", 7)
    x = torch.tensor([list(b"A2 C4 ?A"), list(b"A2 C4 ?C")])
    logits = model(x)
    torch.testing.assert_close(logits[0, :-1], logits[1, :-1])
    logits[0, -1, 50].backward()
    for w in (
        model.gate.weight,
        model.base.embedding.weight,
        model.base.blocks[0].q.weights,
    ):
        assert torch.isfinite(w.grad).all() and w.grad.abs().sum() > 0


def test_same_start_and_same_weight_ablation():
    model = build_arm("memory", 31)
    baseline = build_arm("eml", 31)
    model.enabled = False
    x = torch.tensor([list(b"A2 C4 ?A")])
    torch.testing.assert_close(model(x), baseline(x), atol=0, rtol=0)
    size = lambda m: sum(p.numel() for p in m.parameters())
    assert size(model) == size(baseline) + 201
    assert size(build_arm("transformer", 31)) == size(baseline)


def test_recall_requires_both_sides():
    result = paired(torch.eye(3)[[0, 0, 1, 2]], torch.tensor([0, 1, 1, 2]))
    assert (result["pairs"], result["both"], result["correct"], result["changed"]) == (
        2,
        1,
        3,
        1,
    )


def test_format_control_keeps_inventory_and_answers():
    from experiments.eml_lm_scaling.integrated_transfer import examples

    data, labels = examples(10)
    a, b = data["adjacent"], data["equals"]
    assert torch.equal(a.sort(1).values, b.sort(1).values)
    assert torch.equal(a[:, -2:], b[:, -2:])
    for first, second, y in zip(a, b, labels, strict=True):
        key = first[-1]
        pos = int(torch.where(first[:-2] == key)[0].item())
        assert first[pos - 1] == second[pos] == ord("=")
        assert second[pos - 1] == key
        assert first[pos + 1] == second[pos + 1] == y
