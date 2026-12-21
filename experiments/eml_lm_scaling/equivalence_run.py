"""Local matched training. Run once per seed and save both states outside git."""

import hashlib
import json
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
from torch.nn import functional as F

from .chain_data import pairs
from .equivalence_circuit import tail_bound
from .equivalent import EquivalentLM
from .models import Shape, StandardTransformerLM
from .transfer_memory import data

SHAPE = Shape(16, 32, 2, 2)
ROOT = Path("/tmp/eml-matched-7ec114d")
CORPUS = Path(__file__).with_name("b3_corpus_ctx128.npz")


def digest(xs):
    h = hashlib.sha256()
    for x in xs:
        h.update(x.detach().contiguous().numpy().tobytes())
    return h.hexdigest()


def graphs(seed, n, hops, style):
    rows = [
        (list(x), y[-1])
        for a, b, c, d in pairs(seed, n, hops, style)
        for x, y in [(a, b), (c, d)]
    ]
    return torch.tensor([x for x, y in rows]), torch.tensor([y for x, y in rows])


def batches(seed, steps):
    train = np.load(CORPUS)["frames_train"]
    rng = random.Random(seed + 200)
    for i in range(steps):
        if i % 2 == 0:
            rows = torch.tensor(
                train[rng.sample(range(len(train)), 4), :33], dtype=torch.long
            )
            yield rows[:, :-1], rows[:, 1:]
        elif i % 4 == 1:
            yield graphs(seed * 100000 + i, 4, 1 + i // 4 % 2, "train")
        else:
            yield data(rng, 4, 112, (b"=",))


def predict(model, x, last):
    y = model(x, last=last) if isinstance(model, EquivalentLM) else model(x)
    return y[:, -1] if last else y


class Ranges:
    def __init__(self):
        self.peak = 0.0
        self.max_qk = 0.0
        self.max_v = 0.0

    @torch.no_grad()
    def __call__(self, pre, q, k, v, x):
        self.peak = max(self.peak, pre.abs().max().item())
        self.max_qk = max(self.max_qk, (q.amax(-2) + k.amax(-2)).max().item())
        self.max_v = max(self.max_v, v.max().item())

    def report(self):
        return {
            "max_gelu": self.peak,
            "tail_bound": tail_bound(self.peak, 80),
            "qk_unmasked_exp_max": float(np.exp(self.max_qk)),
            "v_exp_max": float(np.exp(self.max_v)),
        }


def run(seed, steps=240):
    torch.set_num_threads(1)
    torch.manual_seed(seed)
    a, b = StandardTransformerLM(SHAPE).double(), EquivalentLM(SHAPE).double()
    b.load_state_dict(a.state_dict())
    assert digest(a.parameters()) == digest(b.parameters())
    stats = Ranges()
    b.observe = stats
    result = {
        "seed": seed,
        "parameters": SHAPE.total,
        "steps": steps,
        "initial": digest(a.parameters()),
    }
    opts = [
        torch.optim.AdamW(m.parameters(), lr=0.003, weight_decay=0.01) for m in (a, b)
    ]
    elapsed = [0.0, 0.0]
    seen = []
    trace = []
    for i, (x, y) in enumerate(batches(seed, steps)):
        seen.extend([x, y])
        preds = []
        for j, (m, opt) in enumerate(zip((a, b), opts)):
            t = time.perf_counter()
            opt.zero_grad(set_to_none=True)
            z = predict(m, x, y.ndim == 1)
            loss = F.cross_entropy(z.reshape(-1, 256), y.flatten())
            loss.backward()
            preds.append(z.detach())
            elapsed[j] += time.perf_counter() - t
        delta = (preds[0] - preds[1]).abs().max().item()
        grad = max(
            (p.grad - q.grad).abs().max().item()
            for p, q in zip(a.parameters(), b.parameters())
        )
        if i == 0 and max(delta, grad) > 1e-10:
            raise ValueError("initial mismatch")
        for j, opt in enumerate(opts):
            t = time.perf_counter()
            opt.step()
            elapsed[j] += time.perf_counter() - t
        trace.append((delta, grad))
    result.update(
        batch_hash=digest(seen),
        targets=sum(z.numel() for z in seen[1::2]),
        initial_errors=trace[0],
        peak_errors=np.max(trace, axis=0).tolist(),
        final_parameter_delta=max(
            (p - q).detach().abs().max().item()
            for p, q in zip(a.parameters(), b.parameters())
        ),
        seconds=elapsed,
        ranges=stats.report(),
    )
    ROOT.mkdir(exist_ok=True)
    torch.save([m.state_dict() for m in (a, b)], ROOT / f"{seed}.pt")
    (ROOT / f"{seed}.json").write_text(json.dumps(result, allow_nan=False))
    print(result)


if __name__ == "__main__":
    run(int(sys.argv[1]))
