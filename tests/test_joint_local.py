import random

import pytest
import torch

from experiments.eml_lm_scaling.cached_decode import CachedDecoder
from experiments.eml_lm_scaling.joint_local import ARMS, make_model, sums
from experiments.eml_lm_scaling.joint_eval import load, recall, report
from experiments.eml_lm_scaling.joint_bridge import PilotLM
from experiments.eml_lm_scaling.models import ladder


@pytest.mark.parametrize("arm", ARMS)
def test_causal_models_reload_with_right_config(tmp_path, arm):
    model = make_model(2, arm, 7)
    assert sum(p.numel() for p in model.parameters()) == ladder()[2].total
    x = torch.tensor([[1, 2, 3, 4, 5]])
    path = tmp_path/"model.pt"
    torch.save(dict(info=dict(scale=2, arm=arm, seed=7), weights=model.state_dict()), path)
    restored, _ = load(path)
    assert getattr(restored, "mixed_distance", False) == arm.startswith("mixed")
    torch.testing.assert_close(restored(x[:, :3]), model(x)[:, :3])
    if not arm.startswith("transformer"):
        cache = CachedDecoder(restored, 4)
        torch.testing.assert_close(cache.prefill(x[:, :3]), model(x)[0, 2])
        torch.testing.assert_close(cache.step(4), model(x)[0, 3])
        torch.testing.assert_close(cache.step(5), model(x[:, 1:])[0, -1])


def test_same_initial_weights_and_shift():
    a,b,c = [make_model(2, arm, 7) for arm in ("hybrid", "mixed", "mixed_pair")]
    for key, p in a.state_dict().items():
        assert torch.equal(p, b.state_dict()[key])
        assert torch.equal(p, c.state_dict()[key])
    x = torch.tensor([[25, 42]])
    assert torch.equal(c.embedding(x)[0,1,::2], a.embedding(x)[0,0,::2])
    assert torch.equal(c.embedding(x)[0,1,1::2], a.embedding(x)[0,1,1::2])
    assert not c.embedding(x)[0,0,::2].any()


def test_addition_partitions_and_answers():
    sets = []
    for heldout in (True, False):
        x, y = sums(random.Random(177), 128, 500, heldout)
        assert torch.equal(y, (x[:, -4] + x[:, -2] - 96) % 10 + 48)
        sets.append(set(map(tuple, x[:, -4:].tolist())))
    assert not sets[0] & sets[1] and len(sets[0]) == 20


def test_same_pilot_predicts_both_tasks():
    model = PilotLM("mixed")
    x = torch.randint(0, 256, (2, 32))
    torch.testing.assert_close(model.recall(x), model(x)[:, -1])


def test_constant_prediction_cannot_solve_swaps():
    bins = recall(lambda x: torch.zeros(*x.shape, 256), 128, 2)
    assert len(bins)==5 and all(b["both"]==b["changed"]==0 for b in bins)


def test_incomplete_report_rejected():
    with pytest.raises(ValueError, match="incomplete"):
        report([])


def test_staged_has_same_number_of_examples():
    from experiments.eml_lm_scaling.joint_bridge import language_batch_count
    staged = [language_batch_count("staged", step) for step in range(500)]
    assert not any(staged[:200])
    assert all(staged[200:])
    assert sum(staged) == sum(language_batch_count("joint", i) for i in range(500)) == 500


def test_staged_vs_interleaved_batch_histogram():
    from experiments.eml_lm_scaling.joint_bridge import language_batch_count
    expected = [0]*200 + [1]*100 + [2]*200
    for strategy in ("staged", "interleaved"):
        assert sorted(language_batch_count(strategy,i) for i in range(500)) == expected


def test_separator_transfer_scores_both_swaps():
    from experiments.eml_lm_scaling.joint_transfer import score

    class AdjacentLookup:
        def recall(self, x):
            # Look for key immediately followed by a digit, otherwise predict byte 0.
            chars = x[:, 1:]
            valid = (x[:, :-1] == x[:, -1:]) & (chars >= 48) & (chars <= 57)
            return torch.nn.functional.one_hot((chars*valid).sum(1),256)

    assert score(AdjacentLookup(),128) == {"adjacent":100,"equals":0}


def test_larger_staging_keeps_the_same_examples():
    from experiments.eml_lm_scaling.joint_stage_device import staged
    from experiments.eml_lm_scaling.joint_local import load_pinned_corpus, stream
    source = list(stream(load_pinned_corpus(), 7))
    reordered = list(staged(source))
    assert len(source) == len(reordered) == 128
    assert all(len(y) == 0 and len(a) == 4 for x,y,a in reordered[:48])

    def separate(data):
        return [torch.cat(parts) for parts in zip(*[
            (x[:len(y)],y,x[len(y):len(y)+4],a[:4],x[len(y)+4:],a[4:])
            for x,y,a in data])]

    for original, scheduled in zip(separate(source), separate(reordered)):
        assert torch.equal(original,scheduled)
