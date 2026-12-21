import pytest
import torch
from torch.optim.optimizer import register_optimizer_step_pre_hook
from experiments.eml_lm_scaling import campaign4_horizon as h
from experiments.eml_lm_scaling.binding_probe import cases, decode
from experiments.eml_lm_scaling.campaign4_paired import MICRO


@pytest.mark.parametrize("arch", [h.DENSE, h.EML])
def test_schedule_applies_after_boundary(arch):
    rates = []

    def record(opt, args, kwargs):
        group, = opt.param_groups
        rates.append(group["lr"])
        if arch == h.DENSE:
            assert group["weight_decay"] * group["lr"] == 2**-17

    kwargs = dict(seed=7, stream_seed=73, batch=1, val_tokens=128, device="cpu", fixed_lr=2**-5)
    corpus = h.load_pinned_corpus()
    with register_optimizer_step_pre_hook(record):
        h.train_run(corpus, MICRO[0], arch, [128, 256, 384], halve_after=(128, 256), **kwargs)
    assert rates == [2**-5, 2**-6, 2**-7]
    with pytest.raises(ValueError, match="halving points"):
        h.train_run(corpus, MICRO[0], arch, [384], halve_after=(129,), **kwargs)


def test_binding_pair_changes_only_query_value():
    rows = list(cases())
    assert len(rows) == 48
    for a, b in zip(rows[::2], rows[1::2]):
        assert a["pair"] == b["pair"]
        assert int(b["expected"]) - int(a["expected"]) == 42
        assert a["prefix"].replace(a["expected"], b["expected"]) == b["prefix"]


def test_decode_ignores_right_padding():
    def next_byte(tokens):
        return torch.nn.functional.one_hot(tokens + 1, 256).float()
    assert decode(next_byte, [{"prefix": "A"}, {"prefix": "ABCDE"}]) == ["BC", "FG"]
