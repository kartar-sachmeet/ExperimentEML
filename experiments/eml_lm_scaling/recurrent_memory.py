"""Contextual pointer over lexical tokens with differentiable recurrent reads."""

import json
import random
import re
import string
import sys
from hashlib import sha256

import torch
from torch import nn
from torch.nn import functional as F

from .chain_data import pairs
from .parallel_memory import ROOT, checkpoint

MAX_BYTES = 10
LOOKBACK = 4
SEPS = (b"=", b" maps to ", b" is ", b" -> ")
TYPES = ("digit", "letter", "name", "code")


def tokenise(text):
    return re.findall(rb"[A-Za-z0-9]+|[^\s]", text)


def examples(seed, count, hops, kind="digit", style="normal"):
    """Three shuffled paths. Swap two destinations at a random edge depth."""
    rng = random.Random(seed)
    for _ in range(count):

        def word():
            return "".join(rng.choices(string.ascii_lowercase, k=rng.randint(3, 6)))

        def sample(t):
            if t == "digit":
                return rng.choice(string.digits)
            if t == "letter":
                return rng.choice(string.ascii_uppercase)
            if t == "code":
                return rng.choice(string.ascii_uppercase) + str(rng.randrange(100, 999))
            if t == "name":
                return word().title()
            return word()

        def unique(t, used):
            while True:
                val = sample(t).encode()
                if val not in used:
                    used.add(val)
                    return val

        used = {b"is", b"to", b"maps", b"holds"}
        value_type = rng.choice(TYPES) if kind == "mixed" else kind
        paths = []
        shared = word().encode()
        for i in range(3):
            path = []
            for j in range(hops):
                if j == 0 and style == "collision":
                    key = shared[:3] + bytes([65 + i]) + shared[-2:]
                    used.add(key)
                else:
                    key = unique(
                        rng.choice(TYPES[1:]) if kind == "mixed" else "word", used
                    )
                path.append(key)
            paths.append(path + [unique(value_type, used)])
        edges = [(i, j) for i in range(3) for j in range(hops)]
        rng.shuffle(edges)
        gaps = [rng.choice(SEPS) for _ in edges]
        if style == "far":
            gaps = [b" is assigned to "] * len(edges)
        if style == "diverse":
            gaps = [
                rng.choice(
                    [
                        g,
                        b" now points to ",
                        b" is linked with ",
                        b" " + str(rng.randrange(10)).encode() + b" / ",
                        b" " + str(rng.randrange(10)).encode() + b" > ",
                    ]
                )
                for g in gaps
            ]
        if style == "fresh":
            gaps = [
                rng.choice(
                    (
                        b" is tied to ",
                        b" now leads to ",
                        b" " + str(rng.randrange(10)).encode() + b" : ",
                    )
                )
                for _ in gaps
            ]
        cut = rng.randrange(1, hops + 1)
        for side in range(2):
            chunks = []
            for (i, j), gap in zip(edges, gaps, strict=True):
                src = paths[i][j]
                target = paths[1 - i if side and i < 2 and j + 1 == cut else i][j + 1]
                if style == "decoy":
                    gap = b" " + str((int(paths[i][-1]) + 4) % 10).encode() + b":"
                chunks.append(src + gap + target + b";")
            if style == "repeat":
                chunks.append(paths[0][0] + b" x 9;")
            answer = paths[0][1:cut] + paths[side][cut:]
            yield b"".join(chunks), paths[0][0], answer


def original(hops, spaced=False):
    for p, a, q, b in pairs(67120, 50, hops, "train"):
        for text, path in ((p, a), (q, b)):
            facts = text[:-2].replace(b">", b"=")
            if spaced:
                facts = facts.replace(b";", b";        ")
            yield facts, text[-2:-1], [bytes([c]) for c in path]


def encode(token):
    if not 0 < len(token) <= MAX_BYTES:
        raise ValueError("unsupported token width")
    return list(token) + [256] * (MAX_BYTES - len(token))


def pack(rows):
    docs = [tokenise(text) for text, _, _ in rows]
    n = max(map(len, docs))
    ids = torch.tensor(
        [
            [encode(w) for w in words] + [[256] * MAX_BYTES] * (n - len(words))
            for words in docs
        ]
    )
    query = torch.tensor([encode(q) for _, q, _ in rows])
    return ids, query


class Recurrent(nn.Module):
    def __init__(self, embedding):
        super().__init__()
        self.register_buffer("basis", F.pad(embedding.detach().clone(), (0, 0, 0, 1)))
        self.role = nn.Sequential(
            nn.Linear(4 * embedding.size(1), 48), nn.SiLU(), nn.Linear(48, LOOKBACK)
        )
        self.stop = nn.Parameter(torch.tensor(0.0))
        self.sharpness = 32.0

    def represent(self, ids, last_only=False):
        emb = F.embedding(ids, self.basis)
        if last_only:
            end = (ids != 256).sum(-1).clamp_min(1) - 1
            emb = emb.gather(
                -2, end[..., None, None].expand(*end.shape, 1, emb.size(-1))
            )
        return F.normalize(emb.flatten(-2), dim=-1)

    def prepare(self, ids, last_only=False):
        # Compute once per document. Candidate features include previous punctuation
        # and neighboring tokens. Only visible input is indexed.
        values = self.represent(ids, last_only)
        pooled = F.embedding(ids, self.basis).sum(-2) / (ids != 256).sum(
            -1, keepdim=True
        ).clamp_min(1)
        n = ids.size(1)
        context = torch.cat([F.pad(pooled, (0, 0, i, 0))[:, :n] for i in range(4)], -1)
        role = self.role(context)
        return values, role.masked_fill((ids[:, :, 0] == 256).unsqueeze(-1), -1e4)

    def step(self, cache, q):
        values, role = cache
        sim = (values @ q.unsqueeze(-1)).squeeze(-1)
        anchors = F.pad(sim, (LOOKBACK, 0), value=-1.0).unfold(1, LOOKBACK, 1)[:, :-1]
        scores = torch.logsumexp(self.sharpness * (anchors - 1) + role, -1)
        logits = torch.cat([scores, self.stop.expand(scores.size(0), 1)], 1)
        # Soft feedback during training. No teacher tokens enter later queries.
        nxt = F.normalize(
            (logits[:, :-1].softmax(1).unsqueeze(1) @ values).squeeze(1), dim=-1
        )
        return logits, nxt

    @torch.inference_mode()
    def follow(self, text, key, cap=7):
        """Return the predicted path and termination status without a supplied length."""
        words = tokenise(text)
        if not words or not key:
            return [], "missing"
        ids, keys = pack([(text, key, [])])
        cache = self.prepare(ids)
        q = self.represent(keys)
        seen = {key}
        path = []
        for _ in range(cap):
            logits, _ = self.step(cache, q)
            i = int(logits.argmax(1).item())
            if i == len(words):
                return path, "stop" if path else "missing"
            if words[i] in seen:
                return path, "cycle"
            path.append(words[i])
            seen.add(words[i])
            q = cache[0][:, i]
        return path, "limit"

    def loss(self, rows):
        ids, keys = pack(rows)
        cache = self.prepare(ids)
        q = self.represent(keys)
        paths = torch.tensor([[encode(w) for w in path] for _, _, path in rows])
        loss = 0.0
        for target in paths.unbind(1):
            logits, q = self.step(cache, q)
            valid = (ids == target[:, None]).all(-1)
            if not valid.any(1).all():
                raise ValueError("answer absent from history")
            loss = (
                loss
                - logits.log_softmax(1)[:, :-1]
                .masked_fill(~valid, -torch.inf)
                .logsumexp(1)
                .mean()
            )
        logits, _ = self.step(cache, q)
        return (loss - logits.log_softmax(1)[:, -1].mean()) / (paths.size(1) + 1)


def file(seed, stage):
    return ROOT / f"recurrent_{stage}_{seed}.pt"


def load(seed, stage):
    data = torch.load(file(seed, stage), map_location="cpu", weights_only=True)
    model = Recurrent(data["basis"][:-1])
    model.load_state_dict(data)
    return model.eval()


def train(seed, stage, embedding=None, prefix=""):
    torch.manual_seed(seed)
    if embedding is not None:
        if not prefix or stage != "A":
            raise ValueError("alternate embedding requires independent A run")
        model = Recurrent(embedding)
    elif stage == "A":
        base = torch.load(
            checkpoint("output", "joint", seed, 0.008, 192, 4),
            map_location="cpu",
            weights_only=True,
        )
        model = Recurrent(base["weights"]["base.embedding.weight"])
    else:
        model = load(seed, prefix + {"D": "A", "C": "D", "control": "D"}[stage]).train()
    opt = torch.optim.AdamW(model.parameters(), lr=0.004)
    digest = sha256()
    for i in range(240):
        hops = 1 if stage == "A" or i % 4 == 0 else 2
        index = (
            seed * 1000000 + {"A": 0, "D": 1000, "C": 2000, "control": 2000}[stage] + i
        )
        rows = list(examples(index, 5, hops, "mixed" if stage == "C" else "digit"))
        digest.update(repr(rows).encode())
        opt.zero_grad(set_to_none=True)
        loss = model.loss(rows)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
        opt.step()
    torch.save(model.state_dict(), file(seed, prefix + stage))
    return {
        "seed": seed,
        "stage": prefix + stage,
        "training": digest.hexdigest(),
        "loss": loss.item(),
        "params": sum(p.numel() for p in model.parameters()),
    }


if __name__ == "__main__":
    torch.set_num_threads(1)
    print(json.dumps(train(int(sys.argv[1]), sys.argv[2])))
