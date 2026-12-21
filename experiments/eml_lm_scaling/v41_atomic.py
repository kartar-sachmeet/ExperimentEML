"""Atomic EML-gate replay of DeepSeek-V4.1 arithmetic slices.

Each slice is compiled from ``eml(a, b) = exp(a) - Log(b)`` gates with the
repository's total real arithmetic (``eml.transformer.Ops``) and evaluated in
Arb ball arithmetic. Inputs are small fixed tensors; references are float64
formulas transcribed from upstream (see v41_reference.py). Comparisons that
choose a branch (top-k, clamp, masking) are control logic: they are applied to
float64 values before the circuit, as the hardware would apply them to sign
and magnitude channels.
"""

from __future__ import annotations

import math

import torch
from torch.nn import functional as F

from eml import transformer as T
from eml.constants import log_template


class Builder:
    def __init__(self):
        self.o = T.Ops()
        self.env = {}

    def node(self, value):
        i = len(self.env)
        self.env[f"v{i}"] = float(value)
        return T.inp(i)

    def nodes(self, t):
        return [self.node(v) for v in t.flatten().tolist()]

    # Positive-argument helpers built from gates.
    def log(self, a):
        return log_template(a)

    def softplus(self, a):
        return self.log(self.o.add(T.const(1), self.o.exp(a)))

    def sigmoid(self, a):
        return self.o.div(T.const(1), self.o.add(T.const(1), self.o.exp(self.o.sub(T.const(0), a))))


def _run(builder, roots, ref):
    compiled = T.Compiled(roots)
    balls, _ = compiled.evaluate(builder.env, prec=256, target=1e-25)
    if not all(b.imag.contains(0) for b in balls):
        raise ArithmeticError("complex result")
    got = torch.tensor([complex(b.mid()).real for b in balls], dtype=torch.float64)
    return {
        "gates": compiled.gates,
        "bits": compiled.last_prec,
        "max_radius": max(float(b.rad()) for b in balls),
        "max_abs_error": float((got - ref.flatten()).abs().max()),
        "outputs": len(roots),
    }


def router():
    """sqrtsoftplus scores, bias-selected top-2, normalized and scaled (model.py:811-829)."""
    x = torch.tensor([0.7, -1.2, 0.4], dtype=torch.float64)
    W = torch.tensor([[0.5, -0.3, 1.1], [-0.8, 0.2, 0.6], [0.3, 0.9, -0.4], [1.2, -0.7, 0.1]], dtype=torch.float64)
    bias = torch.tensor([0.05, -0.02, 0.3, 0.0], dtype=torch.float64)
    scores = F.softplus(W @ x).sqrt()
    sel = (scores + bias).topk(2).indices
    w = scores[sel] / (scores[sel].sum() + 1e-20) * 1.5
    b = Builder()
    o = b.o
    xs, Ws = b.nodes(x), [b.nodes(r) for r in W]
    s = [o.sqrt(b.softplus(o.dot(row, xs))) for row in Ws]
    chosen = [s[i] for i in sel.tolist()]
    tot = o.add(o.sum(chosen), T.const(1, 10**20))
    roots = [o.mul(o.div(c, tot), T.const(3, 2)) for c in chosen]
    return {"selected": sel.tolist(), **_run(b, roots, w)}


def sink_attention():
    """Two heads, three keys with one masked, K = V, learned sink (kernel.py:310-389)."""
    q = torch.tensor([[0.9, -0.4], [-0.3, 1.1]], dtype=torch.float64)
    kv = torch.tensor([[0.5, 0.2], [-1.0, 0.7], [0.3, -0.6]], dtype=torch.float64)
    sink = torch.tensor([0.4, -1.5], dtype=torch.float64)
    valid = [0, 2]  # index 1 is -1 in topk_idxs
    scale = 2**-0.5
    ref = []
    for h in range(2):
        sc = torch.stack([q[h] @ kv[j] * scale for j in valid] + [sink[h]])
        p = sc.softmax(0)[:-1]
        ref.append(sum(pi * kv[j] for pi, j in zip(p, valid)))
    ref = torch.stack(ref)
    b = Builder()
    o = b.o
    qs = [b.nodes(r) for r in q]
    ks = [b.nodes(r) for r in kv]
    sinks = b.nodes(sink)
    sc_node = o.sqrt(T.const(1, 2))
    roots = []
    for h in range(2):
        e = [o.exp(o.mul(o.dot(qs[h], ks[j]), sc_node)) for j in valid]
        den = o.add(o.sum(e), o.exp(sinks[h]))
        for c in range(2):
            roots.append(o.div(o.dot(e, [ks[j][c] for j in valid]), den))
    return _run(b, roots, ref)


def compressor_pool():
    """Ratio-2 softmax pooling per channel (model.py:475)."""
    kv = torch.tensor([[0.6, -0.2, 1.3], [-0.4, 0.8, 0.1]], dtype=torch.float64)
    score = torch.tensor([[0.3, -1.0, 0.5], [-0.2, 0.4, 0.5]], dtype=torch.float64)
    ref = (kv * score.softmax(0)).sum(0)
    b = Builder()
    o = b.o
    k, s = [b.nodes(r) for r in kv], [b.nodes(r) for r in score]
    roots = []
    for c in range(3):
        e = [o.exp(s[t][c]) for t in range(2)]
        roots.append(o.div(o.dot(e, [k[t][c] for t in range(2)]), o.sum(e)))
    return _run(b, roots, ref)


def sinkhorn(iters=3):
    """hc = 2 split: pre, post and Sinkhorn comb (kernel.py:406-462)."""
    hc, eps = 2, 1e-6
    mixes = torch.tensor([0.3, -0.5, 0.8, 0.1, 0.4, -0.9, 0.2, 0.6], dtype=torch.float64)
    scale = torch.tensor([1.1, 0.9, 1.2], dtype=torch.float64)
    base = torch.tensor([0.1, -0.2, 0.3, 0.0, -0.1, 0.2, 0.05, -0.3], dtype=torch.float64)
    pre = torch.sigmoid(mixes[:hc] * scale[0] + base[:hc]) + eps
    post = 2 * torch.sigmoid(mixes[hc : 2 * hc] * scale[1] + base[hc : 2 * hc])
    comb = (mixes[2 * hc :] * scale[2] + base[2 * hc :]).view(hc, hc).softmax(-1) + eps
    comb = comb / (comb.sum(0, keepdim=True) + eps)
    for _ in range(iters - 1):
        comb = comb / (comb.sum(1, keepdim=True) + eps)
        comb = comb / (comb.sum(0, keepdim=True) + eps)
    ref = torch.cat([pre, post, comb.flatten()])
    b = Builder()
    o = b.o
    m, s, bs = b.nodes(mixes), b.nodes(scale), b.nodes(base)
    e6 = T.const(1, 10**6)
    lin = [o.add(o.mul(m[j], s[min(j // hc, 2)]), bs[j]) for j in range(len(m))]
    r_pre = [o.add(b.sigmoid(lin[j]), e6) for j in range(hc)]
    r_post = [o.mul(T.const(2), b.sigmoid(lin[hc + j])) for j in range(hc)]
    c = [[o.exp(lin[2 * hc + j * hc + k]) for k in range(hc)] for j in range(hc)]
    c = [[o.add(o.div(v, o.sum(row)), e6) for v in row] for row in c]

    def cols(c):
        tot = [o.add(o.sum([c[j][k] for j in range(hc)]), e6) for k in range(hc)]
        return [[o.div(c[j][k], tot[k]) for k in range(hc)] for j in range(hc)]

    c = cols(c)
    for _ in range(iters - 1):
        c = [[o.div(v, o.add(o.sum(row), e6)) for v in row] for row in c]
        c = cols(c)
    return {"iterations": iters, **_run(b, r_pre + r_post + [v for row in c for v in row], ref)}


def swiglu_expert():
    """Clamped SwiGLU expert with routing weight (model.py:843-853)."""
    x = torch.tensor([1.5, -0.5], dtype=torch.float64)
    w1 = torch.tensor([[4.0, 1.0], [-0.5, 0.3]], dtype=torch.float64)
    w3 = torch.tensor([[6.0, -2.0], [0.2, 0.7]], dtype=torch.float64)
    w2 = torch.tensor([[0.3, -0.6], [1.1, 0.4]], dtype=torch.float64)
    route, limit = 0.8, 5.0
    gate, up = w1 @ x, w3 @ x
    up_c, gate_c = up.clamp(-limit, limit), gate.clamp(max=limit)
    ref = w2 @ (route * F.silu(gate_c) * up_c)
    b = Builder()
    o = b.o
    xs = b.nodes(x)
    W1, W3, W2 = ([b.nodes(r) for r in w] for w in (w1, w3, w2))
    rw = b.node(route)
    lim = b.node(limit)  # Keep the runtime clamp out of constant folding.
    hidden = []
    for j in range(2):
        g = lim if float(gate[j]) > limit else o.dot(W1[j], xs)  # clamp decided on value
        u = o.dot(W3[j], xs)
        if float(up[j]) > limit:
            u = lim
        elif float(up[j]) < -limit:
            u = o.sub(T.const(0), lim)
        hidden.append(o.mul(rw, o.mul(o.mul(g, b.sigmoid(g)), u)))
    roots = [o.dot(row, hidden) for row in W2]
    clamped = int((up.abs() > limit).sum() + (gate > limit).sum())
    return {"clamped_inputs": clamped, **_run(b, roots, ref)}


def run_all():
    return {
        "router": router(),
        "sink_attention": sink_attention(),
        "compressor_pool": compressor_pool(),
        "sinkhorn": sinkhorn(),
        "swiglu_expert": swiglu_expert(),
    }


if __name__ == "__main__":
    import json

    print(json.dumps(run_all(), indent=2))
