"""Repeat the short-only pilot with the same batch stream and an added language objective."""
import json
import random
import sys

import torch
from torch.nn import functional as F

from .distance_pilot import Recall, batch, evaluate
from .hybrid_scale import load_pinned_corpus, validate
from .models import eml_center
from .joint_local import ROOT


class PilotLM(Recall):
    def forward(self, ids):
        t = ids.size(1)
        pos = torch.arange(t, device=ids.device)
        lag = pos[:,None] - pos
        bias = -torch.tensor([1., 0.], device=ids.device)[:,None,None] * torch.log1p(lag.clamp_min(0))
        bias.masked_fill_(lag < 0, -torch.inf)
        return self.output(eml_center(self.block(self.encode(ids), bias)))

    def recall(self, x):
        return super().forward(x)


def language_batch_count(task, step):
    if task == "interleaved":
        # Same 200 retrieval-only, 100 single-frame and 200 two-frame updates as staged.
        return (1,0,2,0,2)[step%5]
    if task == "staged":
        # 200 retrieval updates. Then distribute all 500 language frames over 300 joint updates.
        return 0 if step < 200 else 1 + int((step-200)%3 != 0)
    if task not in ("lm", "joint", "recall"):
        raise ValueError("unknown training schedule")
    return int(task != "recall")


def run(seed, task):
    torch.manual_seed(seed)
    model = PilotLM("mixed")
    rng = random.Random(seed)
    corpus = load_pinned_corpus()
    opt = torch.optim.AdamW(model.parameters(), lr=.012)
    text = iter(corpus.batches("train",64000,1,73))
    for step in range(500):
        inputs, labels = batch(rng, 128, 6)
        opt.zero_grad(set_to_none=True)
        if task != "lm":
            F.cross_entropy(model.recall(inputs), labels).backward()
        n = language_batch_count(task, step)
        if n:
            inputs_lm = [next(text) for _ in range(n)]
            x,y = (torch.cat(parts) for parts in zip(*inputs_lm))
            F.cross_entropy(model(x).flatten(0,1), y.flatten()).backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
        opt.step()
    ROOT.mkdir(exist_ok=True, parents=True)
    torch.save(dict(seed=seed, task=task, weights=model.state_dict()), ROOT/f"pilot_{task}_{seed}.pt")
    test = validate(model, corpus.batches("test",8192,4,73))
    return dict(seed=seed,task=task,test_nll=test,parameters=sum(p.numel() for p in model.parameters()),
                both=evaluate(model.recall))


if __name__ == "__main__":
    torch.set_num_threads(1)
    for seed in (42,43,44):
        print(json.dumps(run(seed,sys.argv[1])),flush=True)
