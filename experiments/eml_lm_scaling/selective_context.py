"""Frozen LocalLM(8) last-query probes. Prefix projections are reusable across final bytes."""

import torch
from torch.nn import functional as F

from .models import eml_center, eml_squash


def transform(x):
    t = eml_squash(x)
    return t.exp() - (-t).exp()


class Prefix:
    """Single CPU stream, two mixed heads. Keep the model frozen for the lifetime of this prefix."""

    @torch.inference_mode()
    def __init__(self, model, text, chunk=8192):
        if not text or chunk < 1 or model.bias != "mixed":
            raise ValueError(
                "expected a nonempty prefix, positive chunk size and mixed attention"
            )
        self.model = model.eval()
        self.n = len(text)
        self.tail = text[-model.span :]
        self.index = None
        self.k, self.v = torch.empty(
            2, 2, self.n, 24, dtype=model.embedding.weight.dtype
        )
        ids = torch.frombuffer(bytearray(text), dtype=torch.uint8)
        for i in range(0, self.n, chunk):
            start = max(0, i - model.span)
            z = eml_center(
                model.encode(ids[start : i + chunk].long()[None])[:, i - start :]
            )
            for layer, out in ((model.block.k, self.k), (model.block.v, self.v)):
                out[:, i : i + chunk] = (
                    transform(layer(z)).view(-1, 2, 24).transpose(0, 1)
                )

    def build(self, index_type, **kwargs):
        self.index = index_type(self.k[1], **kwargs)

    @torch.inference_mode()
    def ask(self, byte, *, k=None, local=None, routed=False, temperature=1.0):
        """Return logits, selected global offsets and route statistics. None means dense."""
        if (
            not 0 <= byte <= 255
            or (k is not None and k < 1)
            or (local is not None and local < 1)
        ):
            raise ValueError("invalid byte or budget")
        if not temperature > 0:
            raise ValueError("expected positive temperature")
        if routed and (self.index is None or k is None):
            raise ValueError("build an index and pass k before routing")
        model = self.model
        block = model.block
        x = model.encode(torch.tensor([list(self.tail) + [byte]]))[:, -1]
        z = eml_center(x)
        q, key, value = [
            transform(layer(z)).view(2, 24) for layer in (block.q, block.k, block.v)
        ]
        q = q * 0.25  # eml_sinh_attn rounds log2(sqrt(24)) to 2.
        own = (q * key).sum(-1)
        start = max(0, self.n + 1 - local) if local else 0
        local_scores = self.k[0, start:] @ q[0]
        ls = torch.cat((local_scores, own[:1]))
        ls -= torch.arange(len(ls), 0, -1, dtype=q.dtype).log()
        w = ls.softmax(0)
        near = w[:-1] @ self.v[0, start:] + w[-1] * value[0]

        stats = {}
        if routed:
            candidates, stats = self.index.search(q[1], k=min(k, self.n))
            scores = self.k[1, candidates] @ q[1]
        else:
            scores = self.k[1] @ q[1]
        scores = torch.cat((scores, own[1:]))
        if temperature != 1.0:
            scores = scores / temperature
        positions = None
        if k is not None:
            top, idx = scores.topk(min(k, len(scores)))
            positions = (
                idx
                if not routed
                else torch.cat((candidates, idx.new_tensor([self.n])))[idx]
            )
            vals = self.v[1, positions.clamp_max(self.n - 1)]
            vals[positions == self.n] = value[1]
            far = top.softmax(0) @ vals
        else:
            w = scores.softmax(0)
            far = w[:-1] @ self.v[1] + w[-1] * value[1]
        last = x + block.o(torch.cat((near, far)).view(1, 48))
        h = last + block.down(F.softplus(block.up(eml_center(last))))
        return model.output(eml_center(h))[0], positions, stats


class StreamingTopK:
    """Exhaustive reference with bounded score workspace and reusable projected keys."""

    def __init__(self, keys, chunk=8192):
        if chunk < 1:
            raise ValueError("chunk must be positive")
        self.keys = keys
        self.chunk = chunk

    def search(self, query, k):
        if not 1 <= k <= len(self.keys):
            raise ValueError("invalid k")
        scores = self.keys.new_empty(0)
        ids = torch.empty(0, dtype=torch.long)
        for i, part in enumerate(self.keys.split(self.chunk)):
            vals, idx = (part @ query).topk(min(len(part), k))
            joined = torch.cat((scores, vals))
            scores, keep = joined.topk(min(len(joined), k))
            ids = torch.cat((ids, idx + i * self.chunk))[keep]
        return ids, dict(keys_scored=len(self.keys), blocks_scored=0)
