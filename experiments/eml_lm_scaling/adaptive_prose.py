"""Post-test intervention. Supervise byte-to-byte relations on training examples only."""

import json
import random
import sys

import torch
from torch import nn
from torch.nn import functional as F

from .adaptive_data import make
from .adaptive_lm import AdaptiveLM, initial, objective, path
from .parallel_memory import load_pinned_corpus

TRAIN = (
    "{} sends it to {}. ",
    "{} passes it to {}. ",
    "{} gives a bag to {}. ",
    "{} hands it to {}. ",
    "{1} gets it from {0}. ",
    "{1} receives it from {0}. ",
    "{1} took a bag from {0}. ",
    "{}={};",
)
FRESH = (
    "{} gives a box to {}. ",
    "{1} received a box from {0}. ",
    "{} lends a pen to {}. ",
    "{1} borrowed a pen from {0}. ",
)


def sentence(pair, template):
    # Only training uses the source/destination offsets as supervision.
    data = []
    for text, labels, graph in pair:
        chunks = []
        pointers = []
        for edge in text[:-2].decode().split(";")[:-1]:
            a, b = edge.split("=")
            part = template.format(a, b)
            start = sum(map(len, chunks))
            pointers.append((start + part.index(a), start + part.index(b)))
            chunks.append(part)
        prompt = "".join(chunks) + "Who has it now? Start at " + chr(text[-1])
        data.append((prompt.encode(), labels, pointers))
    return data


class ContextLM(AdaptiveLM):
    def __init__(self, seed):
        base = initial(seed)
        base.load_state_dict(
            torch.load(path(seed, "answer", "core"), weights_only=True)
        )
        super().__init__(base.lm, 64)
        self.load_state_dict(base.state_dict())
        self.role = nn.Sequential(
            nn.Conv1d(64, 64, 11, padding=5), nn.SiLU(), nn.Conv1d(64, 5, 1)
        )
        with torch.no_grad():
            self.relative.copy_(-torch.arange(-32, 33).abs().float() * 0.24)

    def encode(self, x, return_roles=False):
        emb = self.lm.base.embedding(x)
        z = F.layer_norm(self.lm.hidden(x), (64,))
        states = emb + 0.08 * z
        src, dst, end, left, right = self.role(states.transpose(1, 2)).unbind(1)
        pos = torch.arange(x.size(1))
        delta = pos[None, :] - pos[:, None]
        bias = self.relative[delta.clamp(-32, 32) + 32].masked_fill(
            (delta.abs() > 32) | (delta == 0), -torch.inf
        )
        direction = torch.where(delta > 0, right[:, :, None], left[:, :, None])
        scores = bias + direction + dst[:, None, :]
        if return_roles:
            return src, dst, scores
        values = scores.softmax(-1) @ states
        return states[:, -1], (
            F.normalize(states[:, :-1], dim=-1),
            values[:, :-1],
            src[:, :-1],
            end[:, :-1],
        )


def train(seed):
    net = ContextLM(seed)
    opt = torch.optim.AdamW(
        [
            {"params": net.lm.parameters(), "lr": 0.0003},
            {
                "params": [
                    p for n, p in net.named_parameters() if not n.startswith("lm.")
                ],
                "lr": 0.004,
            },
        ]
    )
    text = list(load_pinned_corpus().batches("train", 128 * 300, 1, 73))
    for i, (tx, ty) in enumerate(text):
        rng = random.Random(712001 + seed * 2000 + i)
        h = rng.choice((1, 2))
        template = rng.choice(TRAIN)
        rows = [
            r
            for _ in range(2)
            for r in sentence(make(rng, h, "compact", 2 - h), template)
        ]
        x = torch.tensor([list(t) for t, _, _ in rows])
        target = torch.tensor([list(a) for _, a, _ in rows])
        labels = torch.tensor([l for _, _, l in rows])
        opt.zero_grad(set_to_none=True)
        logits, stop = net(x, 3)
        main = objective(logits, stop, target, "assisted")
        src, dst, scores = net.encode(x, True)
        b = torch.arange(len(x))[:, None]
        anchors, objects = labels.unbind(2)
        align = F.cross_entropy(scores[b, anchors].flatten(0, 1), objects.flatten())
        roles = 0
        for pred, at in ((src, anchors), (dst, objects)):
            mask = torch.zeros_like(pred).scatter_(1, at, 1.0)
            roles = roles + F.binary_cross_entropy_with_logits(
                pred, mask, pos_weight=pred.new_tensor(12.0)
            )
        lm = F.cross_entropy(net.lm(tx).flatten(0, 1), ty.flatten())
        (main + 0.3 * lm + 0.4 * align + 0.3 * roles).backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1, error_if_nonfinite=True)
        opt.step()
        if (i + 1) % 50 == 0:
            print(
                json.dumps([i + 1, main.item(), align.item(), roles.item()]), flush=True
            )
    torch.save(net.state_dict(), path(seed, "roles", "language"))


if __name__ == "__main__":
    torch.set_num_threads(1)
    train(int(sys.argv[1]))
