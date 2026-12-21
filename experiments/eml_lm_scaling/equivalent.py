"""Independent float64 exp/log contraction backend for StandardTransformerLM."""

import math

import torch

from .models import StandardTransformerLM


def parts(x):
    # Return logs of the positive parts P, N with P - N = x.
    return x, (x.exp() - x).log()


def product(x, y):
    a, b = parts(x)
    c, d = parts(y)
    return ((a + c).exp() - (a + d).exp()) - ((b + c).exp() - (b + d).exp())


def contract(x, w):
    """Batched rows times transposed rows, with bounded query workspace."""
    if x.shape[-2] > 32:
        return torch.cat([contract(z, w) for z in x.split(32, -2)], -2)
    return product(x.unsqueeze(-2), w.unsqueeze(-3)).sum(-1)


def linear(x, layer):
    return contract(x, layer.weight) + layer.bias


def norm(x):
    centered = x - x.mean(-1, keepdim=True)
    var = product(centered, centered).mean(-1, keepdim=True)
    log_std = (var + 1e-5).log() / 2
    a, b = parts(centered)
    return (a - log_std).exp() - (b - log_std).exp()


def gelu(x, terms=80):
    # Positive Gaussian CDF series, valid for either sign. No tanh substitution.
    z = product(x, x)
    s = torch.ones_like(x)
    for n in range(terms - 1, 0, -1):
        s = 1 + z * s / (2 * n + 1)
    return x / 2 + z * (-z / 2).exp() * s / math.sqrt(2 * math.pi)


def attention(q, k, v, bias):
    scores = contract(q, k) / math.sqrt(q.shape[-1]) + bias
    # Masked pairs have zero mass. Keep the original finite causal self entry.
    # Sum p*V directly in the positive decomposition of V.
    a, b = parts(v)
    lp = scores - scores.logsumexp(-1, keepdim=True)
    return (
        (lp.unsqueeze(-1) + a.unsqueeze(-3)).exp()
        - (lp.unsqueeze(-1) + b.unsqueeze(-3)).exp()
    ).sum(-2)


class EquivalentLM(StandardTransformerLM):
    """Identical parameter names, no use of dense layers' forward kernels."""

    def forward(self, tokens, last=False):
        x = self.embedding(tokens)
        b, t, d = x.shape
        pos = torch.arange(t)
        for i, block in enumerate(self.blocks):
            z = norm(x)

            def project(layer, rows, heads=block.heads):
                return (
                    linear(rows, layer)
                    .reshape(b, -1, heads, d // heads)
                    .transpose(1, 2)
                )

            k, v = project(block.k, z), project(block.v, z)
            start = t - 1 if last and i == len(self.blocks) - 1 else 0
            q = project(block.q, z[:, start:])
            pieces = []
            for j in range(start, t, 32):
                end = min(j + 32, t)
                lag = pos[j:end, None] - pos[:end]
                bias = (
                    -(lag.clamp_min(0).double() + 1)
                    .log()
                    .masked_fill(lag < 0, torch.inf)
                )
                pieces.append(
                    attention(
                        q[:, :, j - start : end - start],
                        k[:, :, :end],
                        v[:, :, :end],
                        bias,
                    )
                )
            out = torch.cat(pieces, 2).transpose(1, 2).reshape(b, -1, d)
            x = x[:, start:] + linear(out, block.o)
            pre = linear(norm(x), block.up)
            if getattr(self, "observe", None) is not None:
                self.observe(pre, q, k, v, x)
            x = x + linear(gelu(pre), block.down)
        return linear(x, self.output)
