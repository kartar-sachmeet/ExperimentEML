"""CPU audit of raw scaled attention against atomic EML and explicit PyTorch math."""

import json
import math

import torch

from eml import transformer as T

from .models import ExactAttentionBlock, eml_sinh_attn


def circuit_head(q, k, v, bias):
    """Compile a single 2D head, treating negative infinity as a structural mask."""
    env = {}

    def node(x):
        if not math.isfinite(x):
            raise ValueError("expected finite circuit inputs")
        i = len(env)
        env[f"v{i}"] = x
        return T.inp(i)

    matrices = [[[node(x) for x in row] for row in m.tolist()] for m in (q, k, v)]
    mask = [[None if x == -math.inf else node(x) for x in row] for row in bias.tolist()]
    rows = T.Ops().scaled_dot_product(*matrices, mask)
    circuit = T.Compiled([x for row in rows for x in row])
    balls, _ = circuit.evaluate(env, prec=192, target=1e-30)
    if any(not z.imag.contains(0) for z in balls):
        raise ArithmeticError("non-real circuit result")
    mid = torch.tensor([complex(z.mid()).real for z in balls], dtype=torch.float64)
    return mid.reshape(len(q), v.shape[-1]), {
        "gates": circuit.gates,
        "precision_bits": circuit.last_prec,
        "max_radius": max(float(z.rad()) for z in balls),
    }


def reference(q, k, v, bias):
    scores = q @ k.transpose(-1, -2) / math.sqrt(q.shape[-1]) + bias
    return scores.softmax(-1) @ v


def audit():
    q = torch.tensor([[1.0, 0.0, 0.0, 0.0]], dtype=torch.float64)
    v = torch.cat([q, q * 0])
    k, bias = 3 * v, q[:, :2] * 0
    original = eml_sinh_attn(q, k, v, bias)[0, 0].item()
    expected = reference(q, k, v, bias)[0, 0].item()
    corrected = ExactAttentionBlock.attend(q, k, v, bias)[0, 0].item()
    out, stats = circuit_head(q, k, v, bias)
    fixture = dict(
        legacy=original,
        reference=expected,
        corrected=corrected,
        circuit=out[0, 0].item(),
        relative_gap=abs(original / expected - 1),
        **stats,
    )

    gen = torch.Generator().manual_seed(71)

    def rand(*shape):
        return torch.randn(*shape, generator=gen, dtype=torch.float64)

    q, k, v = rand(3, 3), rand(4, 3), rand(4, 2)
    bias = rand(3, 4).tril().masked_fill(torch.ones(3, 4).triu(2).bool(), -math.inf)
    bias[-1] = -math.inf
    out, signed = circuit_head(q, k, v, bias)
    signed["max_abs_error"] = (
        (out - ExactAttentionBlock.attend(q, k, v, bias)).abs().max().item()
    )

    widths = [3, 4, 16, 24, 50, 64, 96, 128]
    errors = []
    for d in widths:
        inputs = [rand(2, 3, 9, d).requires_grad_() for _ in range(3)]
        lag = torch.arange(9)[:, None] - torch.arange(9)
        bias = -lag.clamp_min(0).double().log1p().masked_fill(lag < 0, math.inf)
        upstream = rand(*inputs[0].shape)
        a = reference(*inputs, bias)
        b = ExactAttentionBlock.attend(*inputs, bias)
        da, db = [torch.autograd.grad(y, inputs, upstream) for y in (a, b)]
        errors.append([(x - y).abs().max().item() for x, y in zip((a, *da), (b, *db))])
    return {
        "example": fixture,
        "signed_masked_circuit": signed,
        "torch_widths": widths,
        "torch_max_abs_error": dict(
            zip(("output", "dq", "dk", "dv"), map(max, zip(*errors)))
        ),
    }


if __name__ == "__main__":
    torch.set_num_threads(1)
    print(json.dumps(audit(), indent=2))
