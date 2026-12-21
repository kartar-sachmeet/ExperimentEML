"""Secondary intervention. Supervise a single step at both nodes of two-edge paths."""

import json
import random
import sys

import torch
from torch.nn import functional as F

from .chain_data import pairs
from .integrated_eval import paired, predictions
from .integrated_trial import digest_batches
from .parallel_eval import trace
from .parallel_memory import (
    Shape,
    Trial,
    checkpoint,
    load_pinned_corpus,
    make_data,
    validate,
)


def lessons(seed, count=96):
    for step in range(count):
        x, y = [], []
        for p, a, q, b in pairs(100000 * seed + step, 2, 2, "train"):
            for text, path in ((p, a), (q, b)):
                prefix = text[:-2].replace(b">", b"=") + b"?"
                for key, answer in zip((text[-2], path[0]), path, strict=True):
                    x.append([*prefix, key])
                    y.append(answer)
        yield torch.tensor(x), torch.tensor(y)


def run(seed, depth):
    path = checkpoint("output", "joint", seed, 0.008, 192, depth)
    state = torch.load(path, weights_only=True, map_location="cpu")
    model = Trial("output", "joint", seed, Shape(**state["info"]["shape"]))
    model.load_state_dict(state["weights"])
    opt = torch.optim.AdamW(model.parameters(), lr=0.002)
    data = list(lessons(seed))
    for x, y in data:
        opt.zero_grad(set_to_none=True)
        loss = F.cross_entropy(model(x)[:, -1], y)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1, error_if_nonfinite=True)
        opt.step()
    torch.save(model.state_dict(), path.with_suffix(".chain.pt"))
    with torch.inference_mode():
        nll = validate(model, tuple(load_pinned_corpus().batches("test", 8192, 4, 73)))
        model.eval()
        x, y = make_data(random.Random(523817), 50, b" holds ")
        return {
            "seed": seed,
            "depth": depth,
            "data": digest_batches(data),
            "nll": nll,
            "new": paired(predictions(model, x), y),
            "chains": {str(h): trace(model, h) for h in (1, 2, 3)},
        }


if __name__ == "__main__":
    torch.set_num_threads(1)
    print(json.dumps(run(int(sys.argv[1]), int(sys.argv[2])), allow_nan=False))
