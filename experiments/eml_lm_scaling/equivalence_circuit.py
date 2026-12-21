"""Atomic exp-minus-log replay of a two-byte Transformer slice."""

import math

import torch

from eml import transformer as T

from .models import Shape, StandardTransformerLM


def tail_bound(x, terms):
    # The first omitted term bounds the tail after a geometric correction.
    z = x * x
    if z >= 2 * terms + 3:
        return math.inf
    first = math.exp(-z / 2) * z / math.sqrt(2 * math.pi)
    for n in range(1, terms + 1):
        first *= z / (2 * n + 1)
    return first / (1 - z / (2 * terms + 3))


def circuit_gelu(o, x, terms):
    z = o.mul(x, x)
    s = T.const(1)
    for n in range(terms - 1, 0, -1):
        s = o.add(T.const(1), o.div(o.mul(z, s), T.const(2 * n + 1)))
    neg = o.sub(T.const(0), o.div(z, T.const(2)))
    den = o.sqrt(o.mul(T.const(2), T.C.pi_compact_tree()))
    return o.add(o.div(x, T.const(2)), o.div(o.mul(o.mul(z, o.exp(neg)), s), den))


def replay(trained=False):
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(7)
        m = StandardTransformerLM(Shape(4, 4, 1, 1)).double()
    if trained:
        from .equivalence_run import ROOT, SHAPE

        m = StandardTransformerLM(SHAPE).double()
        m.load_state_dict(torch.load(ROOT / "7.pt", weights_only=True)[1])
    env = {}
    o = T.Ops()

    def leaf(v):
        i = len(env)
        env[f"v{i}"] = float(v)
        return T.inp(i)

    def project(layer, x, limit=None):
        return [
            o.add(o.dot(list(map(leaf, row)), x), leaf(b))
            for row, b in zip(
                layer.weight.tolist()[:limit], layer.bias.tolist()[:limit]
            )
        ]

    def norm(x):
        return o.layernorm(x, [T.const(1)] * len(x), [T.const(0)] * len(x))

    ids = torch.tensor([[17, 29]])
    x = [list(map(leaf, row)) for row in m.embedding(ids)[0].tolist()]
    bias = o.sub(T.const(0), T.log_template(T.const(2)))
    up, act, pre = [], [], []
    terms = 32 if trained else 20
    for i, block in enumerate(m.blocks):
        z = list(map(norm, x))
        k, v = [[project(layer, r) for r in z] for layer in (block.k, block.v)]
        width = len(x[0]) // block.heads
        start = 1 if i == len(m.blocks) - 1 else 0
        final = []
        for j in range(start, 2):
            q = project(block.q, z[j])
            ctx = []
            for h in range(block.heads):
                sl = slice(h * width, (h + 1) * width)
                mask = [bias, T.const(0)] if j else [T.const(0)]
                ctx.extend(
                    o.scaled_dot_product(
                        [q[sl]],
                        [r[sl] for r in k[: j + 1]],
                        [r[sl] for r in v[: j + 1]],
                        [mask],
                    )[0]
                )
            residual = list(map(o.add, x[j], project(block.o, ctx)))
            u = project(block.up, norm(residual))
            a = [circuit_gelu(o, r, terms) for r in u]
            up.extend(u)
            act.extend(a)
            final.append(list(map(o.add, residual, project(block.down, a))))
        x = final
        block.up.register_forward_hook(
            lambda _, args, y, start=start: pre.append(y[0, start:].flatten())
        )
    roots = project(m.output, x[-1], 2)
    circuit = T.Compiled(up + act + roots)
    balls, _ = circuit.evaluate(
        env, prec=2048 if trained else 256, target=1e-22, max_prec=4096
    )
    assert all(z.imag.contains(0) for z in balls)
    vals = torch.tensor([complex(z.mid()).real for z in balls], dtype=torch.double)
    expected = m(ids)[0, -1, :2]
    ref = torch.cat(
        [torch.cat(pre), torch.nn.functional.gelu(torch.cat(pre)), expected]
    ).detach()
    return {
        "gates": circuit.gates,
        "bits": circuit.last_prec,
        "max_radius": max(float(z.rad()) for z in balls),
        "max_abs_error": (vals - ref).abs().max().item(),
        "logits": vals[-2:].tolist(),
        "reference": expected.tolist(),
        "pre_max": vals[: len(up)].abs().max().item(),
        "tail": tail_bound(vals[: len(up)].abs().max().item(), terms),
    }


if __name__ == "__main__":
    print(replay())
