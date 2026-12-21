"""Matched four-layer joint trial. The memory path returns hidden states, never labels."""

import argparse
import hashlib
import itertools
import resource
import time
from pathlib import Path

import torch
from torch import nn
from torch.nn import functional as F

from .joint_local import (
    ADAM,
    CORPUS_SHA256,
    ROOT,
    load_pinned_corpus,
    make_model,
    stream,
)
from .models import eml_center

ARMS = ("transformer", "eml", "memory")


def read_history(emb, states):
    """Address by cosine similarity to previous bytes. Values include their successor.
    For query t, only pairs (i,i+1) with i+1 <= t are visible.
    """
    _b, t, _d = emb.shape
    unit = F.normalize(emb, dim=-1)
    score = 16 * (unit @ unit.transpose(1, 2))
    pos = torch.arange(t, device=emb.device)
    lag = pos[:, None] - pos[None, :]
    score = score - lag.clamp_min(1).float().log()
    score = score.masked_fill(lag <= 0, -torch.inf)
    # A null slot keeps empty histories finite and lets weak matches abstain.
    weight = F.pad(score, (0, 1), value=6.0).softmax(-1)
    return weight[:, :, : t - 1] @ states[:, 1:]


class Integrated(nn.Module):
    def __init__(self, seed):
        super().__init__()
        self.base = make_model(3, "eml", seed)
        self.gate = nn.Linear(self.base.embedding.embedding_dim, 1)
        nn.init.zeros_(self.gate.weight)
        nn.init.zeros_(self.gate.bias)
        self.enabled = True

    def forward(self, ids):
        if not self.enabled:
            return self.base(ids)
        emb = self.base.embedding(ids)
        x = emb
        pos = torch.arange(ids.size(1), device=ids.device)
        lag = pos[:, None] - pos
        bias = (-lag.clamp_min(0).float().log1p()).masked_fill(lag < 0, -torch.inf)
        for i, block in enumerate(self.base.blocks):
            x = block(x, bias)
            if i == 1:
                z = eml_center(x)
                x = x + self.gate(z).sigmoid() * read_history(emb, z)
        return self.base.output(eml_center(x))


def build_arm(arm, seed):
    if arm not in ARMS:
        raise ValueError(arm)
    return Integrated(seed) if arm == "memory" else make_model(3, arm, seed)


def digest_batches(data):
    h = hashlib.sha256()
    for row in data:
        for x in row:
            h.update(x.byte().numpy().tobytes())
    return h.hexdigest()


def filename(device, seed, arm):
    return ROOT / f"integrated_{device}_{seed}_{arm}.pt"


def train(arm, seed, device, power_path=None):
    gpu = device == "cuda"
    sync = torch.cuda.synchronize if gpu else lambda: None
    torch.manual_seed(seed)
    data = list(stream(load_pinned_corpus(), seed))
    model = build_arm(arm, seed).to(device)
    opt = torch.optim.AdamW(model.parameters(), **{**ADAM, "lr": 0.003}, foreach=False)
    if gpu:
        torch.cuda.reset_peak_memory_stats()
    curve = []
    samples = []
    sync()
    start = time.perf_counter()

    def sample():
        if power_path:
            samples.append(
                (time.perf_counter() - start, int(Path(power_path).read_text()) / 1e6)
            )

    sample()
    for i, (x, y, a) in enumerate(data, 1):
        opt.zero_grad(set_to_none=True)
        out = model(x.to(device))
        lm = F.cross_entropy(out[:4].flatten(0, 1), y.to(device).flatten())
        aux = F.cross_entropy(out[4:, -1], a.to(device))
        (lm + 0.5 * aux).backward()
        norm = nn.utils.clip_grad_norm_(model.parameters(), 1.0, foreach=False)
        opt.step()
        sample()
        if i == 8:
            sync()
            warm = time.perf_counter()
        if i % 32 == 0:
            if not torch.isfinite(norm):
                raise ArithmeticError("nonfinite gradient")
            curve.append([i, lm.item(), aux.item()])
            print(device, seed, arm, curve[-1], flush=True)
    sync()
    sample()
    end = time.perf_counter()
    info = {
        "arm": arm,
        "seed": seed,
        "device": device,
        "torch": str(torch.__version__),
        "hardware": torch.cuda.get_device_name() if gpu else "cpu",
        "parameters": sum(p.numel() for p in model.parameters()),
        "curve": curve,
        "steps": i,
        "train_s": end - start,
        "warm_input_bytes_s": (i - 8) * x.numel() / (end - warm),
        "peak_device_bytes": torch.cuda.max_memory_allocated() if gpu else None,
        "process_peak_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "data_hash": digest_batches(data),
        "corpus": CORPUS_SHA256,
    }
    if samples:
        info["ppt_samples"] = samples
        info["ppt_joules"] = sum(
            (b - a) * (u + v) / 2 for (a, u), (b, v) in itertools.pairwise(samples)
        )
    ROOT.mkdir(exist_ok=True, parents=True)
    torch.save(
        {"info": info, "weights": model.cpu().state_dict()}, filename(device, seed, arm)
    )
    print("finished", arm, info["train_s"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("device", choices=["cpu", "cuda"])
    parser.add_argument("seed", type=int)
    parser.add_argument("arm", choices=ARMS)
    parser.add_argument("--power-path")
    args = parser.parse_args()
    torch.set_num_threads(1)
    train(args.arm, args.seed, args.device, args.power_path)
