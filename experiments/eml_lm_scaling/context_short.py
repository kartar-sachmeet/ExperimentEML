"""Short text cost of global top-k. Apply the policy at every causal position."""

import json
import math
import sys

import torch
from torch.nn import functional as F

from .context_bench import load
from .models import eml_center
from .selective_context import transform
from .transfer_prose import load_stories, STORY_HASH


def forward(model, x, k=None, temperature=1.0):
    e = model.encode(x)
    z = eml_center(e)
    b, t, d = e.shape
    block = model.block
    q, key, v = [
        transform(layer(z)).view(b, t, 2, d // 2).transpose(1, 2)
        for layer in (block.q, block.k, block.v)
    ]
    scores = (q @ key.transpose(-1, -2)) * 0.25
    pos = torch.arange(t, device=x.device)
    lag = pos[:, None] - pos
    scores[:, 0] -= lag.clamp_min(0).log1p()
    scores.masked_fill_(lag < 0, -torch.inf)
    scores[:, 1] /= temperature
    if k is not None:
        top = scores[:, 1].topk(min(k, t))
        scores[:, 1] = torch.full_like(scores[:, 1], -torch.inf).scatter_(
            -1, top.indices, top.values
        )
    att = scores.softmax(-1) @ v
    h = e + block.o(att.transpose(1, 2).reshape(b, t, d))
    return model.output(eml_center(h + block.down(F.softplus(block.up(eml_center(h))))))


@torch.inference_mode()
def evaluate(seed, test):
    model, digest = load(seed)
    x, y = test[:, :-1], test[:, 1:]
    reference = model(x)
    scores = {}
    for name, opts in (
        ("dense", {}),
        ("top32", dict(k=32)),
        ("sharper", dict(temperature=0.5)),
    ):
        logits = forward(model, x, **opts)
        if name == "dense":
            torch.testing.assert_close(logits, reference, atol=1e-5, rtol=1e-5)
        scores[name] = float(
            F.cross_entropy(logits.flatten(0, 1), y.flatten())
        ) / math.log(2)
    return dict(seed=seed, checkpoint=digest, bits_per_byte=scores)


if __name__ == "__main__":
    torch.set_num_threads(1)
    _, test = load_stories(sys.argv[1])
    print(
        json.dumps(
            dict(
                stories=STORY_HASH,
                targets=test[:, :-1].numel(),
                rows=[evaluate(s, test) for s in (42, 43, 44)],
            ),
            indent=2,
        )
    )
