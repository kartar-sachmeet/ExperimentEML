"""Paired retrieval transfer, long windows and explicit Cartesian state checks."""

import itertools
import json
import random
import time
import types

import torch
from torch.nn import functional as F

from .run import HERE, SEEDS, Memory, corpus, deploy, evaluate, model

ARMS = ("W3", "Real", "B0", "Hybrid", "RealHybrid", "W4", "Real4")


def prompts(seed, pairs, t, heldout, hops):
    rng = random.Random(seed)
    rows = []
    labels = []
    for _ in range(pairs):
        n = hops or rng.choice((1, 2, 3))
        left, right = rng.sample("0123456789", 2)
        key, *nodes = rng.sample("ABCDEFGHIJKLMNOP", 1 + 2 * (n - 1))
        paths = [nodes[: n - 1] + [left], nodes[n - 1 :] + [right]]
        edges = [f"{a}={b}" for path in paths for a, b in itertools.pairwise(path)]
        rng.shuffle(edges)
        suffix = (
            (" | " if heldout else " ; ").join(edges)
            + (" find " if heldout else " get ")
            + key
            + "="
        )
        for i in (0, 1):
            tags = ("accept", "ignore")[:: 1 - 2 * i]
            head = ("case " if heldout else "set ") + " ".join(
                f"{tag} {key}={p[0]}" for tag, p in zip(tags, paths)
            )
            prompt = head.ljust(t - len(suffix), ".") + suffix
            assert len(prompt) == t
            rows.append(list(prompt.encode()))
            labels.append(ord(paths[i][-1]))
    return torch.tensor(rows), torch.tensor(labels)


def transfer(m, seed):
    x, y = prompts(seed + 1000, 1536, 128, False, None)
    opt = torch.optim.AdamW(m.parameters(), lr=0.002)
    for a, b in zip(x.split(16), y.split(16)):
        opt.zero_grad(set_to_none=True)
        F.cross_entropy(m(a)[:, -1], b).backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0, error_if_nonfinite=True)
        opt.step()
    m = deploy(m, "B0")
    stats = {}
    with torch.no_grad():
        for t in (128, 512):
            for h in (1, 2, 3):
                x, y = prompts(9000 + h, 128, t, True, h)
                ok = torch.cat([m(a)[:, -1].argmax(1) for a in x.split(16)]) == y
                stats[f"{t}_{h}"] = [int(ok.sum()), int(ok.view(-1, 2).all(1).sum())]
    return stats


def scan(self, x, bias):
    d = x.size(-1)
    inj = self.B(F.layer_norm(x, (d,))).unflatten(-1, (d, 2))
    radius = (-self.nu.exp()).exp()
    phase = self.phase
    if self.quant:
        phase = (phase * (32768 / torch.pi)).round() * (torch.pi / 32768)
    a, b = radius * phase.cos(), radius * phase.sin()
    z = torch.zeros_like(inj[:, 0])
    states = []
    for u in inj.unbind(1):
        r, i = z.unbind(-1)
        z = torch.stack((a * r - b * i, b * r + a * i), -1) + u
        if self.quant:
            scale = z.abs().amax((1, 2), keepdim=True).clamp_min(1e-12) / 127
            z = (z / scale).round().clamp(-127, 127) * scale
        states.append(z)
    z = torch.stack(states, 1)
    self.peak = float(z.detach().abs().max())
    self.bad = int((~torch.isfinite(z)).any((0, 1, 3)).sum() + (radius >= 1).sum())
    x = x + self.C(z.flatten(-2))
    return x + self.down(F.gelu(self.up(F.layer_norm(x, (d,)))))


@torch.no_grad()
def diagnose(m, test, arm):
    d = deploy(m, arm)
    # Adjacent test frames are ordered but document boundaries aren't recorded.
    long = test[:256].reshape(64, -1)[:, :513]
    result = {"long_nll": float(evaluate(d, long).mean())}
    waves = [l for l in d.blocks if isinstance(l, Memory) and l.wave]
    if waves:
        sample = test[:8, :-1]
        anchor = d(sample)
        for l in waves:
            l.quant = False
            l.forward = types.MethodType(scan, l)
        result["scan_max_logit_diff"] = float((anchor - d(sample)).abs().max())
        for l in waves:
            l.quant = True
        result["int8_nll"] = float(evaluate(d, test).mean())
        # Only the recurrent prefix is needed for stability.
        x = d.embedding(test.flatten()[:4096][None])
        for l in waves:
            x = l(x, None)
        result.update(
            unstable=sum(l.bad for l in waves), peak=max(l.peak for l in waves)
        )
    return result


def probe(task):
    arm, seed = task
    dest = HERE / f"{arm}-{seed}.json"
    if dest.exists():
        return
    m = model(arm)
    m.load_state_dict(
        torch.load(dest.with_suffix(".pt"), map_location="cpu", weights_only=True)
    )
    test = list(corpus())[-1]
    result = diagnose(m, test, arm)
    result["retrieval"] = transfer(m, seed)
    print(task, result, flush=True)
    dest.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    import multiprocessing as mp

    torch.set_num_threads(1)
    tasks = [(a, s) for s in SEEDS for a in ARMS]
    with mp.get_context("fork").Pool(3) as pool:
        jobs = []
        while tasks:
            for task in tasks.copy():
                if (HERE / f"{task[0]}-{task[1]}.npz").exists() and (
                    HERE / f"{task[0]}-{task[1]}.pt"
                ).exists():
                    jobs.append(pool.apply_async(probe, (task,)))
                    tasks.remove(task)
            for j in jobs:
                if j.ready():
                    j.get()
            if tasks:
                time.sleep(5)
        for j in jobs:
            j.get()
