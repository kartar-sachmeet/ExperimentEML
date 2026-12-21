"""Factorial screen for context, learned offset selection and language components."""

import argparse
import json
import random
from time import perf_counter

import torch
from torch import nn
from torch.nn import functional as F

from .ablation_factorial import tangent_linear
from .hybrid_scale import ADAM, build, frame_hash, load_pinned_corpus, validate
from .integrated_trial import digest_batches, read_history
from .joint_local import ROOT
from .models import Shape, eml_center, eml_sinh_attn

SEPS = (b"", b"=", b" is ", b" has ", b" -> ")
VARIANTS = ("eml", "attention", "norm", "ffn", "output", "transformer")
READS = ("none", "fixed", "context", "selector", "joint")


def make_data(rng, count, sep=None, n=64, challenge=None):
    rows = []
    targets = []
    for _ in range(count):
        keys = rng.sample(b"ABCDEFGH", 5)
        digits = rng.sample(b"0123456789", 5)
        buf = bytearray(rng.choices(b"abcdefghijklmnopqrstuvwxyz ", k=n))
        buf[-2:] = bytes([63, keys[0]])
        slots = rng.sample(range(0, n - 12, 12), 5)
        # Within a slot, leave space for the longest held-out format.
        offsets = [i + rng.randrange(2) for i in slots]
        gaps = [rng.choice(SEPS) if sep is None else sep for _ in keys]
        if challenge == "decoy":
            gaps = [
                bytes([rng.choice([d for d in range(48, 58) if d not in digits])])
                + b":"
                for _ in keys
            ]
        if challenge == "repeat":
            buf[-6:-3] = bytes([keys[0], ord("x"), ord("9")])
        for _ in range(2):
            for p, k, g, d in zip(offsets, keys, gaps, digits, strict=True):
                chunk = bytes([k]) + g + bytes([d])
                buf[p : p + len(chunk)] = chunk
            rows.append(list(buf))
            targets.append(digits[0])
            digits[0], digits[1] = digits[1], digits[0]
    return torch.tensor(rows), torch.tensor(targets)


def batches(corpus, seed, steps):
    rng = random.Random(97311 + seed)
    for x, y in corpus.batches("train", 128 * steps, 1, 73):
        q, a = make_data(rng, 2)
        yield torch.cat((x.reshape(2, 64), q)), y.reshape(2, 64), a


def normalize(x, kind):
    return F.layer_norm(x, (x.shape[-1],)) if kind == "norm" else eml_center(x)


def layer(block, x, bias, kind):
    if kind not in ("attention", "norm"):
        return block(x, bias)
    b, t, d = x.shape
    z = normalize(x, kind)
    q, k, v = [
        p(z).view(b, t, block.heads, -1).transpose(1, 2)
        for p in (block.q, block.k, block.v)
    ]
    impl = F.scaled_dot_product_attention if kind == "attention" else eml_sinh_attn
    out = impl(q, k, v, bias)
    x = x + block.o(out.transpose(1, 2).reshape(b, t, d))
    return x + block.down(F.softplus(block.up(normalize(x, kind))))


def span_read(emb, z, score, width=10):
    # At candidate j, match query t to the best anchor in [j-width,j).
    key = F.normalize(emb, dim=-1)
    match = key @ key.transpose(1, 2)
    affinity = F.max_pool1d(
        F.pad(match[:, :, :-1], (width, 0), value=-1.0), width, stride=1
    )
    lag = torch.arange(z.size(1), device=z.device)
    lag = lag[:, None] - lag[None, :]
    logits = 16 * affinity - lag.clamp_min(0).float().log1p() + score.transpose(1, 2)
    logits = logits.masked_fill(lag < 0, -torch.inf)
    weights = F.pad(logits, (0, 1), value=6.0).softmax(-1)
    return weights[:, :, :-1] @ z


DEFAULT_SHAPE = Shape(64, 128, 4, 4)


class Trial(nn.Module):
    def __init__(self, kind, read, seed, shape=DEFAULT_SHAPE):
        super().__init__()
        if kind not in VARIANTS or read not in READS:
            raise ValueError("unknown design")
        self.kind, self.read = kind, read
        self.base = build(
            shape, kind if kind in ("eml", "transformer") else "eml", seed
        )
        if kind == "output":
            self.base.output = tangent_linear(self.base.output)
        if kind == "ffn":
            for block in self.base.blocks:
                block.up = tangent_linear(block.up)
                block.down = tangent_linear(block.down)
        if read != "none":
            self.gate = nn.Linear(shape.width, 1)
            self.selector = (
                nn.Linear(shape.width, 1, bias=False)
                if read in ("selector", "joint")
                else None
            )
            for p in [
                *self.gate.parameters(),
                *(self.selector.parameters() if self.selector else []),
            ]:
                nn.init.zeros_(p)
        self.active = True

    def forward(self, ids):
        if self.kind == "transformer" and self.read == "none":
            return self.base(ids)
        return self.base.output(self.hidden(ids))

    def hidden(self, ids):
        x = emb = self.base.embedding(ids)
        pos = torch.arange(x.shape[1], device=x.device)
        lag = pos[:, None] - pos
        bias = (-lag.clamp_min(0).float().log1p()).masked_fill(lag < 0, -torch.inf)
        for i, block in enumerate(self.base.blocks):
            x = layer(block, x, bias, self.kind)
            if (
                self.active
                and self.read != "none"
                and i + 1 == len(self.base.blocks) // 2
            ):
                z = normalize(x, self.kind)
                if self.read == "fixed":
                    mem = read_history(emb, z)
                else:
                    source = z if self.read == "joint" else emb
                    score = (
                        self.selector(source)
                        if self.selector
                        else torch.zeros_like(z[:, :, :1])
                    )
                    mem = span_read(emb, z, score)
                x = x + self.gate(z).sigmoid() * mem
        return x if self.kind == "transformer" else normalize(x, self.kind)


def checkpoint(kind, read, seed, lr, steps, depth, large=False):
    return (
        ROOT
        / f"parallel_{kind}_{read}_{seed}_{lr}_{steps}_{depth}{'_large' if large else ''}.pt"
    )


def train(kind, read, seed, lr, steps, depth, device, large=False):
    torch.manual_seed(seed)
    shape = {4: Shape(64, 128, 4, 4), 8: Shape(48, 84, 8, 4), 12: Shape(40, 68, 12, 4)}[
        depth
    ]
    if large:
        if depth != 4:
            raise ValueError("large replication uses four layers")
        shape = Shape(200, 532, 4, 4)
    corpus = load_pinned_corpus()
    data = list(batches(corpus, seed, steps))
    assert len(data) == steps
    net = Trial(kind, read, seed, shape).to(device)
    opt = torch.optim.AdamW(net.parameters(), **{**ADAM, "lr": lr}, foreach=False)
    start = perf_counter()
    for x, y, a in data:
        opt.zero_grad(set_to_none=True)
        out = net(x.to(device))
        loss = F.cross_entropy(
            out[:2].flatten(0, 1), y.to(device).flatten()
        ) + 0.5 * F.cross_entropy(out[2:, -1], a.to(device))
        loss.backward()
        nn.utils.clip_grad_norm_(
            net.parameters(), 1, error_if_nonfinite=True, foreach=False
        )
        opt.step()
    sec = perf_counter() - start
    net.cpu()
    val = tuple(corpus.batches("val", 4096, 4, 73))
    info = {
        "kind": kind,
        "read": read,
        "seed": seed,
        "lr": lr,
        "steps": steps,
        "depth": depth,
        "shape": vars(shape),
        "device": device,
        "seconds": sec,
        "data": digest_batches(data),
        "validation": frame_hash(val),
        "params": sum(p.numel() for p in net.parameters()),
        "val": validate(net, val),
    }
    if large:
        info["large"] = True
    ROOT.mkdir(exist_ok=True, parents=True)
    torch.save(
        {"info": info, "weights": net.state_dict()},
        checkpoint(kind, read, seed, lr, steps, depth, large),
    )
    print(json.dumps(info), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(1)
    p = argparse.ArgumentParser()
    p.add_argument("kind", choices=VARIANTS)
    p.add_argument("read", choices=READS)
    p.add_argument("seed", type=int)
    p.add_argument("lr", type=float)
    p.add_argument("--steps", type=int, default=192)
    p.add_argument("--depth", type=int, default=4)
    p.add_argument("--device", default="cpu")
    p.add_argument("--large", action="store_true")
    train(**vars(p.parse_args()))
