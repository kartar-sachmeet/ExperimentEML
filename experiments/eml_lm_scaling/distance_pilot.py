"""Small supervised associative recall experiment. Every position sees a causal byte bigram."""
import json
import random
import torch
from torch import nn
from .models import LogMuPBlock, Shape, eml_center, eml_sinh_attn

LENGTHS = (128, 256, 512, 1024, 2048)
BINS = (10, 30, 50, 70, 90)


def batch(rng, length, count, position=None):
    rows, labels = [], []
    for _ in range(count):
        keys = rng.sample(b"ABCDEFGH", 5)
        values = rng.sample(b"0123456789", 5)
        first = rng.randrange(length-4) if position is None else position*length//100
        locations = [first]
        while len(locations) < len(keys):
            p = rng.randrange(length-4)
            if all(abs(p-old) >= 3 for old in locations):
                locations.append(p)
        buf = bytearray(rng.choices(b"abcdefghijklmnopqrstuvwxyz ", k=length))
        buf[-2:] = bytes([63, keys[0]])
        for _ in range(2):
            for p, k, v in zip(locations, keys, values):
                buf[p:p+2] = bytes([k, v])
            rows.append(list(buf))
            labels.append(values[0])
            values[0], values[1] = values[1], values[0]
    return torch.tensor(rows), torch.tensor(labels)


class Recall(nn.Module):
    def __init__(self, bias):
        super().__init__()
        self.bias = bias
        self.embedding = nn.Embedding(256, 24)
        self.block = LogMuPBlock(Shape(48, 96, 1, 2))
        self.output = nn.Linear(48, 256)

    def encode(self, ids):
        e = self.embedding(ids)
        prev = nn.functional.pad(e[:, :-1], (0, 0, 1, 0))
        return torch.stack((prev, e), dim=-1).flatten(-2)

    def forward(self, ids):
        # Last query only, algebraically identical to taking the final causal row.
        x = self.encode(ids)
        b, t, d = x.shape
        blk = self.block
        z = eml_center(x)
        q = blk.q(z[:, -1:]).view(b, 1, 2, -1).transpose(1, 2)
        k, v = [layer(z).view(b, t, 2, -1).transpose(1, 2) for layer in (blk.k, blk.v)]
        lag = torch.arange(t, 0, -1, dtype=x.dtype)
        slopes = {"shared": [1., 1.], "mixed": [1., 0.], "global": [0., 0.]}[self.bias]
        bias = -x.new_tensor(slopes).view(1, 2, 1, 1) * lag.log()
        att = eml_sinh_attn(q, k, v, bias)
        last = x[:, -1] + blk.o(att.reshape(b, d))
        h = last + blk.down(nn.functional.softplus(blk.up(eml_center(last))))
        return self.output(eml_center(h))


@torch.no_grad()
def evaluate(model, count=24):
    scores = {}
    for length in LENGTHS:
        bins = []
        for pct in BINS:
            rng = random.Random(9000+length+pct)
            correct = 0
            for _ in range(count//4):
                x, y = batch(rng, length, 4, pct)
                correct += int((model(x).argmax(1)==y).view(-1, 2).all(1).sum())
            bins.append(correct)
        scores[length] = bins
    return scores


def run(bias, seed, curriculum=True):
    torch.manual_seed(seed)
    model = Recall(bias)
    opt = torch.optim.AdamW(model.parameters(), lr=.012)
    rng = random.Random(seed)
    losses = []
    for i, (width, steps) in enumerate(zip(LENGTHS, (350, 60, 40, 30, 20))):
        for j in range(steps):
            length = width if curriculum and j % 4 else 128
            x, y = batch(rng, length, 6)
            loss = nn.functional.cross_entropy(model(x), y)
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.)
            opt.step()
        losses.append(round(loss.item(), 4))
    return dict(bias=bias, seed=seed, curriculum=curriculum, last_batch_losses=losses,
                both_correct=evaluate(model))


if __name__ == "__main__":
    torch.set_num_threads(1)
    for seed in (42, 43, 44):
        for bias, progressive in (("mixed", True), ("shared", True), ("global", True), ("mixed", False)):
            print(json.dumps(run(bias, seed, progressive)), flush=True)
