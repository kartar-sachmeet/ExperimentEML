"""A recurrent final-position layer operating inside the EML byte LM."""

import json
import sys
from time import perf_counter

import torch
from torch import nn
from torch.nn import functional as F

from .adaptive_data import training
from .models import eml_center
from .parallel_memory import ROOT, load_pinned_corpus
from .readout_recovery import build, file


class AdaptiveLM(nn.Module):
    def __init__(self, lm, width):
        super().__init__()
        self.lm = lm
        self.hidden_only = False
        self.role = nn.Sequential(nn.Linear(4 * width, 64), nn.SiLU(), nn.Linear(64, 3))
        self.relative = nn.Parameter(-torch.arange(-32, 33).abs().float() * 0.35)
        self.decode = nn.Sequential(
            nn.Linear(width, 2 * width), nn.SiLU(), nn.Linear(2 * width, width)
        )

    def encode(self, x):
        # The full prompt is visible when predicting the one following byte.
        # Language loss uses the unchanged causal path, never these two-sided features.
        emb = self.lm.base.embedding(x)
        h = self.lm.hidden(x)
        z = F.layer_norm(h, (h.size(-1),))
        if self.hidden_only:
            emb = z
        features = torch.cat(
            [F.pad(emb[:, :-1], (0, 0, 1, 0)), emb, F.pad(emb[:, 1:], (0, 0, 0, 1)), z],
            -1,
        )
        src, dst, end = self.role(features).unbind(-1)
        pos = torch.arange(x.size(1), device=x.device)
        delta = pos[None, :] - pos[:, None]
        bias = self.relative[delta.clamp(-32, 32) + 32].masked_fill(
            (delta.abs() > 32) | (delta == 0), -torch.inf
        )
        link = (bias + dst[:, None, :]).softmax(-1)
        states = z if self.hidden_only else emb + 0.08 * z
        keys = F.normalize(states, dim=-1)
        values = link @ states
        return states[:, -1], (keys[:, :-1], values[:, :-1], src[:, :-1], end[:, :-1])

    def step(self, q, cache):
        k, v, src, end = cache
        sim = (k @ F.normalize(q, dim=-1).unsqueeze(-1)).squeeze(-1)
        weight = (24 * sim + src).softmax(-1)
        update = (weight.unsqueeze(1) @ v).squeeze(1)
        stop = (weight * end).sum(-1)
        return update, stop

    def project(self, state):
        return self.lm.base.output(eml_center(state + self.decode(state)))

    def forward(self, x, budget):
        q, cache = self.encode(x)
        states = []
        halts = []
        for _ in range(budget):
            q, _ = self.step(q, cache)
            _, stop = self.step(q, cache)
            states.append(q)
            halts.append(stop)
        return self.project(torch.stack(states, 1)), torch.stack(halts, 1)

    @torch.inference_mode()
    def predict(self, x, budget=6):
        q, cache = self.encode(x)
        indices = torch.arange(len(x), device=x.device)
        result = torch.empty_like(q)
        depths = torch.empty_like(indices)
        for step in range(1, budget + 1):
            q, _ = self.step(q, cache)
            _, stop = self.step(q, cache)
            done = (stop >= 0) | (step == budget)
            result[indices[done]] = q[done]
            depths[indices[done]] = step
            if done.all():
                break
            indices = indices[~done]
            q = q[~done]
            cache = tuple(t[~done] for t in cache)
        return self.project(result), depths


def initial(seed):
    torch.manual_seed(seed)
    lm = build(seed, "full")
    lm.load_state_dict(
        torch.load(
            file(seed, "full", 0.08 if seed == 7 else 0.032),
            weights_only=True,
            map_location="cpu",
        )
    )
    return AdaptiveLM(lm, 64)


def path(seed, arm, phase):
    return ROOT / f"adaptive_{seed}_{arm}_{phase}.pt"


def objective(logits, halts, targets, arm):
    if arm == "assisted":
        h = targets.size(1)
        stop = torch.zeros_like(halts[:, :h])
        stop[:, -1] = 1
        return F.cross_entropy(
            logits[:, :h].flatten(0, 1), targets.flatten()
        ) + 0.2 * F.binary_cross_entropy_with_logits(halts[:, :h], stop)
    # Marginalize latent depth. No path or length supervision.
    continues = F.logsigmoid(-halts[:, :-1])
    reach = F.pad(continues.cumsum(1), (1, 0))
    mass = reach + F.pad(F.logsigmoid(halts[:, :-1]), (0, 1))
    answers = (
        logits.log_softmax(-1)
        .gather(-1, targets[:, -1, None, None].expand(-1, logits.size(1), 1))
        .squeeze(-1)
    )
    return -(mass + answers).logsumexp(1).mean()


def run(seed, arm, phase):
    model = initial(seed)
    if phase == "language":
        model.load_state_dict(torch.load(path(seed, arm, "core"), weights_only=True))
    model.hidden_only = arm == "strict"
    steps = 360 if phase == "core" else 240
    opt = torch.optim.AdamW(
        [
            {"params": model.lm.parameters(), "lr": 0.0006},
            {
                "params": [
                    p for n, p in model.named_parameters() if not n.startswith("lm.")
                ],
                "lr": 0.006,
            },
        ]
    )
    text = list(load_pinned_corpus().batches("train", 128 * steps, 1, 73))
    start = perf_counter()
    for i, (tx, ty) in enumerate(text):
        rows = training(seed, phase, i)
        x = torch.tensor([list(t) for t, _, _ in rows])
        targets = torch.tensor([list(t) for _, t, _ in rows])
        opt.zero_grad(set_to_none=True)
        logits, halts = model(x, 3)
        loss = objective(logits, halts, targets, arm)
        lm = F.cross_entropy(model.lm(tx).flatten(0, 1), ty.flatten())
        (loss + 0.3 * lm).backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1, error_if_nonfinite=True)
        opt.step()
        if (i + 1) % 60 == 0:
            print(
                json.dumps(
                    {
                        "seed": seed,
                        "arm": arm,
                        "phase": phase,
                        "step": i + 1,
                        "loss": loss.item(),
                        "lm": lm.item(),
                        "elapsed": perf_counter() - start,
                    }
                ),
                flush=True,
            )
    torch.save(model.state_dict(), path(seed, arm, phase))


if __name__ == "__main__":
    torch.set_num_threads(1)
    run(int(sys.argv[1]), sys.argv[2], sys.argv[3])
