"""Exploratory rehearsal on short noisy prompts after the frozen benchmark."""

import json
import random
import sys

import torch
from torch.nn import functional as F

from .context_bench import load, Prefix, document
from .transfer_memory import ROOT


def training_pair(rng, hard):
    # Randomize the queried and decoy keys. The target cannot be inferred from case alone.
    keys = rng.sample(b"ABCDEFGH", 8)
    digits = rng.sample(b"0123456789", 6)
    pool = b"abcdefghijklmnopqrstuvwxyz "
    if hard:
        pool += b"IJKLMNOPQRSTUVWXYZ0123456789:= " + bytes(keys[6:])
    buf = bytearray(rng.choices(pool, k=256))
    buf[-2:] = b"?" + bytes([keys[0]])
    locations = rng.sample(range(12), 8 if hard else 6)
    for j, slot in enumerate(locations):
        pos = slot * 20 + rng.randrange(6)
        sep = rng.choice((b"=", b" := ", b" has "))
        val = digits[j] if j < 6 else rng.choice(b"0123456789")
        fact = bytes([keys[j]]) + sep + bytes([val])
        buf[pos : pos + len(fact)] = fact
        locations[j] = pos + len(fact) - 1
    first = bytes(buf)
    buf[locations[0]], buf[locations[1]] = digits[1], digits[0]
    return ((first, digits[0]), (bytes(buf), digits[1]))


def adapt(model, seed):
    rng = random.Random(seed + 1580)
    opt = torch.optim.AdamW(model.parameters(), lr=0.002)
    for step in range(250):
        rows = [pair for _ in range(4) for pair in training_pair(rng, step % 4 != 0)]
        x = torch.tensor([list(b) for b, y in rows])
        y = torch.tensor([y for b, y in rows])
        opt.zero_grad(set_to_none=True)
        F.cross_entropy(model.recall(x), y).backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
        opt.step()


@torch.inference_mode()
def test(model, kind, n=32768, reps=range(50, 53)):
    count = 0
    for rep in reps:
        hits = []
        for text, queries in document(n, kind, rep):
            p = Prefix(model, text)
            hits.append([int(p.ask(q, k=32)[0].argmax()) == y for q, y, _ in queries])
        count += sum(a and b for a, b in zip(*hits))
    return count


if __name__ == "__main__":
    torch.set_num_threads(1)
    seed = int(sys.argv[1])
    model, digest = load(seed)
    result = dict(seed=seed, checkpoint=digest)
    for stage in ("before", "after"):
        if stage == "after":
            adapt(model, seed)
            torch.save(model.state_dict(), ROOT / f"noisy_{seed}.pt")
        result[stage] = {k: test(model, k) for k in ("plain", "noise", "updates")}
    print(json.dumps(result))
