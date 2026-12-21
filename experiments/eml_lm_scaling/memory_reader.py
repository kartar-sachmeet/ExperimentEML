"""Opt-in exact-byte retrieval with a trained local pointer and a frozen LM fallback."""

import random

import torch
from torch import nn
from torch.nn import functional as F

WIDTH = 12
TRAIN = (b"=", b" := ", b" has ", b" is ", b": ", b" -> ")
BAD = (b"42", b"x=4", b"=none5", b" has x2", b" is ?4", b" : a7", b" in 3", b"b8")


def windows(text, key):
    """Return all literal matches and the following visible bytes. Pad with a non-byte."""
    offsets, rows = [], []
    i = text.find(key)
    while i >= 0:
        offsets.append(i)
        row = list(text[i + 1 : i + 1 + WIDTH])
        rows.append(row + [256] * (WIDTH - len(row)))
        i = text.find(key, i + 1)
    return offsets, rows


class Reader(nn.Module):
    def __init__(self):
        super().__init__()
        self.register_buffer("mask_key", torch.tensor(False))
        self.emb = nn.Embedding(257, 12, padding_idx=256)
        self.local = nn.GRU(12, 24, batch_first=True)
        self.pointer = nn.Linear(24, 1)
        self.gate = nn.Sequential(nn.Linear(24, 16), nn.Tanh(), nn.Linear(16, 1))
        self.recency = nn.Parameter(torch.zeros(()))

    def intent(self, suffix):
        if self.mask_key:
            suffix = suffix.clone()
            suffix[..., 1] = 256
        return self.gate(self.emb(suffix).flatten(-2)).squeeze(-1)

    def scores(self, rows):
        states, _ = self.local(self.emb(rows))
        logits = self.pointer(states).squeeze(-1).masked_fill(rows == 256, -1e4)
        # Class zero means "no assignment".
        return F.pad(logits, (1, 0))

    def rank(self, evidence):
        # Compete only against later evidence. Invalid mentions have little effect.
        valid = evidence.sigmoid()
        later = valid.flip(-1).cumsum(-1).flip(-1) - valid
        return evidence.tanh() - self.recency * later

    @torch.inference_mode()
    def locate(self, text, *, temporal=True):
        if len(text) < 3 or self.intent(torch.tensor(list(text[-2:]))) <= 0:
            return None
        offsets, rows = windows(text[:-2], text[-1])
        if not rows:
            return None
        scores = torch.cat(
            [
                self.scores(torch.tensor(rows[i : i + 1024]))
                for i in range(0, len(rows), 1024)
            ]
        )
        evidence, index = scores[:, 1:].max(-1)
        if evidence.max() <= 0:
            return None
        rank = self.rank(evidence) if temporal else evidence
        best = int(rank.masked_fill(evidence <= 0, -torch.inf).argmax())
        return offsets[best] + 1 + int(index[best])

    def predict(self, text, fallback):
        """Hard switch to a copied byte or lazily evaluate the caller's LM."""
        pos = self.locate(text)
        return fallback() if pos is None else text[pos]


POOL = b"abcdefghijklmnopqrstuvwxyz0123456789IJKLMNOPQRSTUVWXYZ =:"
TABLE = bytes(POOL[i % len(POOL)] for i in range(256))


def word(rng):
    return bytes(rng.choices(b"abcdefghijklmnopqrstuvwxyz", k=rng.randint(2, 7)))


def varied_record(rng, positive):
    digit = bytes([rng.randrange(48, 58)])
    if positive:
        # Mix known delimiters with invented one-word relations and punctuation.
        token = word(rng)
        if token in (b"in", b"equals", b"holds"):
            token = b"xyz"
        sep = rng.choice(
            (
                rng.choice(TRAIN),
                b" " + token + b" ",
                b" " + token + b": ",
                b" " + bytes(rng.choices(b":=>-", k=3)) + b" ",
            )
        )
        return sep + digit
    return rng.choice(
        (
            rng.choice(BAD),
            word(rng) + b" " + digit,
            word(rng) + b"=" + digit,
            b" is " + word(rng) + b" " + digit,
            b"=" + word(rng) + digit,
            digit + digit + digit,
            b" in " + digit,
        )
    )[:WIDTH]


def sample(rng, n, diverse=False):
    key = rng.choice(b"ABCDEFGH")
    # Only designated slots contain the queried key.
    buf = bytearray(rng.randbytes(n).translate(TABLE))
    slots = sorted(rng.sample(range((n - 2) // 24), 12))
    positive = set(rng.sample(range(8), rng.randint(2, 4)))
    labels = {}
    for j, slot in enumerate(slots):
        start = slot * 24 + rng.randrange(8)
        k = key if j < 8 else rng.choice(b"IJKLMNOP")
        if j in positive or j >= 8:
            sep = rng.choice(TRAIN)
            payload = sep + bytes([rng.randrange(48, 58)])
            if j < 8:
                labels[start] = len(payload)
        else:
            payload = rng.choice(BAD)
        if diverse:
            payload = varied_record(rng, j in positive or j >= 8)
            if j in positive:
                labels[start] = len(payload)
        buf[start : start + 1 + len(payload)] = bytes([k]) + payload
    buf[-2:] = bytes([63, key])
    offsets, rows = windows(bytes(buf[:-2]), key)
    return rows, [labels.get(i, 0) for i in offsets], list(buf[-2:])


def fit(seed, prose, steps=450, diverse=False):
    torch.manual_seed(seed)
    rng = random.Random(seed + 3821)
    net = Reader()
    net.mask_key.fill_(diverse)
    opt = torch.optim.AdamW(net.parameters(), lr=0.012)
    for step in range(steps):
        n = (512, 2048, 8192)[3 * step // steps]
        rows, targets, suffixes = zip(*(sample(rng, n, diverse) for _ in range(12)))
        x = torch.tensor(rows).flatten(0, 1)
        y = torch.tensor(targets)
        scores = net.scores(x)
        loss = F.cross_entropy(scores, y.flatten())
        correct = torch.arange(8).expand_as(y).masked_fill(y == 0, -1).max(1).values
        evidence = scores[:, 1:].amax(1).view_as(y)
        loss = loss + F.cross_entropy(net.rank(evidence), correct)
        # Replay ordinary prose as no-copy queries and invalid local records.
        z = prose[step % len(prose)]
        negatives = z.unfold(0, 2, 1)
        loss = (
            loss
            + F.softplus(net.intent(negatives)).mean()
            + F.softplus(-net.intent(torch.tensor(suffixes))).mean()
        )
        loss = loss + F.cross_entropy(
            net.scores(z[:120].view(10, 12)), torch.zeros(10, dtype=torch.long)
        )
        opt.zero_grad(set_to_none=True)
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1.0, error_if_nonfinite=True)
        opt.step()
    return net.eval()


if __name__ == "__main__":
    import sys

    from .transfer_memory import ROOT
    from .transfer_prose import load_stories

    torch.set_num_threads(1)
    train, _ = load_stories(sys.argv[1])
    seed = int(sys.argv[2])
    variant = sys.argv[3] if len(sys.argv) > 3 else ""
    model = fit(seed, train, diverse=variant == "wide")
    ROOT.mkdir(exist_ok=True, parents=True)
    torch.save(model.state_dict(), ROOT / f"reader_{variant}{seed}.pt")
    print(
        seed, float(model.recency.detach()), sum(p.numel() for p in model.parameters())
    )
