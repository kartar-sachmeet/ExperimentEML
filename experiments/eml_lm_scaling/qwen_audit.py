"""Modern atomic primitives and range checks for the pretrained signed-log path."""

import json
import sys
from pathlib import Path

import numpy as np
import torch
from torch.nn import functional as F

from eml import transformer as T

from .equivalence_report import lane_terms


def primitives():
    o = T.Ops()
    env = {}

    def node(value):
        i = len(env)
        env[f"v{i}"] = float(value)
        return T.inp(i)

    # Fixed-position RoPE uses precomputed coefficients as circuit inputs.
    x = torch.tensor([0.5, -0.75, 0.0, 1.25], dtype=torch.double)
    w = torch.tensor([1.0, 0.25, 1.5, -0.5], dtype=torch.double)
    c, s = [
        fn(torch.tensor([3.0, 0.003], dtype=torch.double))
        for fn in (torch.cos, torch.sin)
    ]
    u = list(map(node, x))
    v = list(map(node, w))
    avg = o.div(o.dot(u, u), T.const(4))
    rms = o.sqrt(o.add(avg, T.const(1, 1000000)))
    norm = [o.mul(o.div(a, rms), b) for a, b in zip(u, v)]
    co, si = list(map(node, c)), list(map(node, s))
    rope = [o.sub(o.mul(u[i], co[i]), o.mul(u[i + 2], si[i])) for i in range(2)]
    rope.extend(o.add(o.mul(u[i + 2], co[i]), o.mul(u[i], si[i])) for i in range(2))
    gated = [
        o.mul(o.div(a, o.add(T.const(1), o.exp(o.sub(T.const(0), a)))), b)
        for a, b in zip(u, v)
    ]
    ref = torch.stack(
        [
            F.rms_norm(x, (4,), w, 1e-6),
            torch.cat((x[:2] * c - x[2:] * s, x[2:] * c + x[:2] * s)),
            F.silu(x) * w,
        ]
    )
    compiled = T.Compiled(norm + rope + gated)
    balls, _ = compiled.evaluate(env, prec=256, target=1e-25)
    if not all(b.imag.contains(0) for b in balls):
        raise ArithmeticError("complex result")
    z = torch.tensor(
        [complex(t.mid()).real for t in balls], dtype=torch.double
    ).view_as(ref)
    return {
        "gates": compiled.gates,
        "bits": compiled.last_prec,
        "max_radius": max(float(t.rad()) for t in balls),
        "errors": dict(
            zip(["rmsnorm", "rope", "swiglu"], (z - ref).abs().amax(-1).tolist())
        ),
    }


def ranges(products, exe):
    # The driver accepts pairs and returns one exp per pair. Pad for lane_terms.
    logs = products.abs().log()
    valid = (products != 0).all(-1)
    logs[~valid] = 0
    target = products.prod(-1)

    def evaluate(shift):
        inputs = logs.clone()
        inputs[:, :, 0] -= shift[:, None] * np.log(2.0)
        flat = inputs.reshape(-1, 2)
        padded = F.pad(flat, (0, 0, 0, (-len(flat)) % 4))
        raw = torch.from_numpy(
            lane_terms(padded, exe).flatten()[: len(flat)]
        ).reshape_as(target)
        actual = raw * target.sign() * torch.exp2(shift[:, None])
        error = (actual - target).abs()
        return {
            "saturated": int(((raw == (2**31 - 1) / 2**24) & valid).sum()),
            "rounded_zero": int(((raw == 0) & valid).sum()),
            "max_abs": error.max().item(),
            "relative_l2": (error.norm() / target.norm()).item(),
        }

    # Peak for each call computed across ALL rows and output channels.
    peak = target[:, -1].abs()
    shift = (peak / 64).log2().ceil().clamp_min(0)
    names = ["q", "k", "v", "o", "gate", "up", "down"]
    labels = [f"layer.{i}.{op}" for i in range(24) for op in names] + ["head"]
    down = torch.tensor(
        [5.0 if name.endswith(".down") else 0.0 for name in labels], dtype=shift.dtype
    )
    return {
        "outliers": {
            labels[i]: {"peak": peak[i].item(), "shift": int(shift[i])}
            for i in (peak >= 128).nonzero().flatten().tolist()
        },
        "fixed_down_5": evaluate(down),
        "projections": len(products),
        "sampled": target.numel(),
        "peak": peak.max().item(),
        "projections_over_limit": int((peak >= 128).sum()),
        "maximum_shift": int(shift.max()),
        "direct": evaluate(torch.zeros_like(shift)),
        "rescaled": evaluate(shift),
    }


def report(folder, exe):
    result = json.loads((folder / "result.json").read_text())
    result["atomic"] = primitives()
    result["lane"] = ranges(torch.load(folder / "products.pt", weights_only=True), exe)
    print(result["atomic"], result["lane"])
    Path("docs/research/qwen_equivalence.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    report(Path(sys.argv[1]), sys.argv[2])
