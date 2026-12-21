"""Matched output-only learning-rate sweep on the four-block joint model."""

import json
import sys
from time import perf_counter

import torch
from torch import nn
from torch.nn import functional as F

from .ablation_factorial import tangent_linear
from .models import eml_squash
from .parallel_memory import (
    ADAM,
    ROOT,
    Trial,
    batches,
    digest_batches,
    frame_hash,
    load_pinned_corpus,
    validate,
)


class FullSinh(nn.Module):
    """One log weight per connection. Share its magnitude across opposite signs."""

    def __init__(self, source):
        super().__init__()
        dense = tangent_linear(source)
        self.weight = nn.Parameter(torch.asinh(4 * dense.weight.detach()))
        self.bias = nn.Parameter(dense.bias.detach().clone())

    def forward(self, x):
        z = eml_squash(x)
        w = self.weight.clamp(-10, 10)
        # Factored software evaluation of the signed four-exponential sum.
        return F.linear(z.exp() - (-z).exp(), (w.exp() - (-w).exp()) / 8, self.bias)


def build(seed, kind):
    net = Trial("eml", "joint", seed)
    if kind == "dense":
        net.base.output = tangent_linear(net.base.output)
    elif kind == "full":
        net.base.output = FullSinh(net.base.output)
    elif kind != "grouped":
        raise ValueError(kind)
    return net


def file(seed, kind, lr):
    return ROOT / f"recovered_{seed}_{kind}_{lr}.pt"


def train(seed, kind, lr):
    torch.manual_seed(seed)
    model = build(seed, kind)
    corpus = load_pinned_corpus()
    data = list(batches(corpus, seed, 192))
    val = tuple(corpus.batches("val", 4096, 4, 73))
    body = [
        p for name, p in model.named_parameters() if not name.startswith("base.output.")
    ]
    opt = torch.optim.AdamW(
        [{"params": body}, {"params": model.base.output.parameters(), "lr": lr}],
        **{**ADAM, "lr": 0.008},
        foreach=False,
    )
    start = perf_counter()
    for x, y, a in data:
        opt.zero_grad(set_to_none=True)
        logits = model(x)
        loss = F.cross_entropy(
            logits[:2].flatten(0, 1), y.flatten()
        ) + 0.5 * F.cross_entropy(logits[2:, -1], a)
        loss.backward()
        nn.utils.clip_grad_norm_(
            model.parameters(), 1, error_if_nonfinite=True, foreach=False
        )
        opt.step()
    elapsed = perf_counter() - start
    info = {
        "seed": seed,
        "kind": kind,
        "lr": lr,
        "seconds": elapsed,
        "train": digest_batches(data),
        "params": sum(p.numel() for p in model.parameters()),
        "validation": frame_hash(val),
        "val": validate(model, val),
    }
    ROOT.mkdir(exist_ok=True, parents=True)
    torch.save(model.state_dict(), file(seed, kind, lr))
    return info


if __name__ == "__main__":
    torch.set_num_threads(1)
    seed, kind = int(sys.argv[1]), sys.argv[2]
    for lr in (0.008, 0.032, 0.08):
        print(json.dumps(train(seed, kind, lr)), flush=True)
