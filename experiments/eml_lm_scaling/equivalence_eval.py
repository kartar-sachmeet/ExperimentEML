"""Evaluate paired final states on shared, fresh CPU probes."""

import json
import random
import sys

import numpy as np
import torch
from torch.nn import functional as F

from .equivalence_run import (
    CORPUS,
    ROOT,
    SHAPE,
    EquivalentLM,
    Ranges,
    StandardTransformerLM,
    data,
    digest,
    graphs,
    predict,
)


def far_pair():
    # One deliberately distant counterfactual with 64 other assignment records.
    rng = random.Random(44101)
    x = bytearray(rng.choices(b"abcdefghijklmnop 0123456789=XYZ", k=4096))
    for i in range(64):
        at = 128 + 60 * i
        x[at : at + 3] = bytes([rng.choice(b"CDEFGH"), 61, rng.choice(b"01234567")])
    x[-2:] = b"?A"
    x[30:33] = b"A=8"
    x[70:73] = b"B=9"
    y = x.copy()
    y[32], y[72] = y[72], y[32]
    return torch.tensor([list(x), list(y)]), torch.tensor([56, 57])


@torch.no_grad()
def evaluate(seed, extended=False):
    torch.set_num_threads(1)
    models = StandardTransformerLM(SHAPE).double(), EquivalentLM(SHAPE).double()
    for m, state in zip(models, torch.load(ROOT / f"{seed}.pt", weights_only=True)):
        m.load_state_dict(state)
        m.eval()
    ranges = Ranges()
    models[1].observe = ranges
    frames = np.load(CORPUS)["frames_test"]
    test = torch.tensor(
        frames[np.random.default_rng(301).choice(len(frames), 32, replace=False)],
        dtype=torch.long,
    )
    tasks = {"language": (test[:, :-1], test[:, 1:])}
    for depth in (1, 2, 3):
        for style in ("train", "test"):
            tasks[f"chain_{depth}_{style}"] = graphs(90000123, 100, depth, style)
    for length, count in [(112, 100), (512, 24), (1024, 12)]:
        tasks[f"recall_{length}"] = data(
            random.Random(300000 + length), count, length, (b"=",)
        )
    if extended:
        tasks = {"far_4096": far_pair()}
    result = {}
    for name, (x, y) in tasks.items():
        scores = []
        for m in models:
            logits = torch.cat(
                [
                    predict(m, b, y.ndim == 1)
                    for b in x.split(2 if x.shape[1] > 128 else 8)
                ]
            )
            scores.append(logits)
        good = [s.argmax(-1) == y for s in scores]
        item = {
            "count": y.numel(),
            "data_hash": digest([x, y]),
            "nll": [
                F.cross_entropy(s.reshape(-1, 256), y.flatten()).item() for s in scores
            ],
            "correct": [int(g.sum()) for g in good],
            "disagreements": int((scores[0].argmax(-1) != scores[1].argmax(-1)).sum()),
            "max_error": (scores[0] - scores[1]).abs().max().item(),
        }
        if y.ndim == 1:
            item["both"] = [int(g.reshape(-1, 2).all(1).sum()) for g in good]
        result[name] = item
    result["ranges"] = ranges.report()
    tag = "extended" if extended else "eval"
    (ROOT / f"{seed}-{tag}.json").write_text(json.dumps(result, allow_nan=False))
    print(seed, result["ranges"])


if __name__ == "__main__":
    evaluate(int(sys.argv[1]), "--extended" in sys.argv)
