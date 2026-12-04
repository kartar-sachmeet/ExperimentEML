"""Labelled transformer circuits for the tree explorer (``docs/ramanujan_explorer.html``).

Builds GELU (compact and total arithmetic), softmax, layer norm over three
inputs, and single-head self-attention (sequence 3, width 2, 22 inputs) with the same gadgets as ``eml.transformer.Ops``, tags every formula-level
intermediate (``x²``, ``Σ e^z``, ``σ²`` ...), compiles them into one
``eml.circuit.Circuit`` and evaluates every gate in Arb ball arithmetic at fixed
sample inputs (constants audited against ``eml.exact_eval`` as in
``Compiled.constants``).  Each GELU build is checked to be the same circuit as
``Ops.gelu``.

    .venv/bin/python experiments/transformer_explorer_export.py OUT.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import compact as C, ladder as LD, transformer as T   # noqa: E402

PREC = 400
SAMPLE_X = 0.7
SAMPLE_Z = (0.2, -1.3, 2.0)
SAMPLE_LN = ((0.5, -1.2, 0.9), (1.2, 0.8, 1.0), (0.1, -0.2, 0.05))
SAMPLE_ATT_X = ((0.3, -0.8), (1.1, 0.4), (-0.5, 0.9))
SAMPLE_ATT_W = {"Wq": ((0.6, -0.4), (0.3, 0.8)), "Wk": ((-0.7, 0.2), (0.5, 0.9)),
                "Wv": ((1.0, 0.3), (-0.6, 0.4)), "Wo": ((0.8, -0.5), (0.2, 0.7))}
SUB = "₀₁₂₃₄₅₆₇₈₉"


class Tagger:
    def __init__(self):
        self.labels: dict[int, tuple[str, str]] = {}
        self.keep = []

    def __call__(self, t, label, kind):
        self.labels.setdefault(id(t), (label, kind))
        self.keep.append(t)
        return t


def gelu_compact(x, tag):
    k = tag(LD.sqrt_pos(tag(C.div_tree(tag(T._int(2), "2", "constant"),
                                      tag(C.pi_compact_tree(), "π", "constant")), "2/π", "÷")),
            "k = √(2/π)", "√")
    c = tag(C.mul_tree(tag(C.neg_nat_tree(2), "−2", "constant"), k), "−2k", "×")
    a = tag(T.const(8943, 200000), "0.044715", "constant")
    x2 = tag(C.square_tree(x), "x²", "×")
    ax2 = tag(C.mul_tree(a, x2), "0.044715·x²", "×")
    inner = tag(C.mul_tree(x, tag(C.plus_one_tree(ax2), "1 + 0.044715·x²", "+")), "x + 0.044715·x³", "×")
    den = tag(C.exp_plus_one_tree(tag(C.mul_tree(c, inner), "−2k(x + 0.044715·x³)", "×")),
              "1 + exp(−2k(…))", "+")
    return tag(C.div_tree(x, den), "GELU(x)", "root")


def gelu_total(x, tag, ops):
    k = tag(ops.sqrt(tag(ops.div(tag(T._int(2), "2", "constant"),
                                 tag(C.pi_compact_tree(), "π", "constant")), "2/π", "÷")),
            "k = √(2/π)", "√")
    c = tag(ops.mul(tag(C.neg_nat_tree(2), "−2", "constant"), k), "−2k", "×")
    a = tag(T.const(8943, 200000), "0.044715", "constant")
    x2 = tag(ops.mul(x, x), "x²", "×")
    ax2 = tag(ops.mul(a, x2), "0.044715·x²", "×")
    one_p = tag(ops.add(T.Leaf(0), ax2), "1 + 0.044715·x²", "+")
    inner = tag(ops.mul(x, one_p), "x + 0.044715·x³", "×")
    den = tag(C.exp_plus_one_tree(tag(ops.mul(c, inner), "−2k(x + 0.044715·x³)", "×")),
              "1 + exp(−2k(…))", "+")
    return tag(ops.div(x, den), "GELU(x)", "root")


def softmax(zs, names, tag, ops):
    es = [tag(ops.exp(z), f"exp({n})", "exp") for z, n in zip(zs, names)]
    s = es[0]
    for j, e in enumerate(es[1:], 2):
        s = tag(ops.add(s, e), " + ".join(f"exp({n})" for n in names[:j]) if j < len(es) else "Σ exp(z)", "+")
    return [tag(ops.div(e, s), f"softmax(z)_{j}", "root") for j, e in enumerate(es, 1)]


def layernorm(xs, gs, bs, tag, ops):
    n = tag(T.const(len(xs)), str(len(xs)), "constant")
    s = xs[0]
    for j, x in enumerate(xs[1:], 2):
        s = tag(ops.add(s, x), "Σ x" if j == len(xs) else "x₁ + x₂", "+")
    mu = tag(ops.div(s, n), "μ", "÷")
    d = [tag(ops.sub(x, mu), f"x{j} − μ", "−") for j, x in enumerate(xs, 1)]
    sq = [tag(ops.mul(t, t), f"(x{j} − μ)²", "×") for j, t in enumerate(d, 1)]
    v = sq[0]
    for j, q in enumerate(sq[1:], 2):
        v = tag(ops.add(v, q), "Σ (x − μ)²" if j == len(sq) else "(x1 − μ)² + (x2 − μ)²", "+")
    var = tag(ops.div(v, n), "σ²", "÷")
    eps = tag(T.const(1, 100000), "ε = 10⁻⁵", "constant")
    std = tag(ops.sqrt(tag(ops.add(var, eps), "σ² + ε", "+")), "√(σ² + ε)", "√")
    out = []
    for j, (g, t, b) in enumerate(zip(gs, d, bs), 1):
        z = tag(ops.div(t, std), f"(x{j} − μ)/√(σ² + ε)", "÷")
        out.append(tag(ops.add(tag(ops.mul(g, z), f"γ{j}·x̂{j}", "×"), b), f"LN(x)_{j}", "root"))
    return out


def attention(X, W, tag, ops):
    """Labelled ``Ops.attention``: the same gadgets in the same order."""
    def dot(row, xs, label):
        terms = [ops.mul(w, x) for w, x in zip(row, xs)]
        return tag(ops.sum(terms), label, "+")

    def mv(Wm, xs, name, i):
        return [dot(row, xs, f"{name}{SUB[i]}[{c + 1}]") for c, row in enumerate(Wm)]

    n, d = len(X), len(W["Wq"])
    Q = [mv(W["Wq"], x, "q", i) for i, x in enumerate(X, 1)]
    K = [mv(W["Wk"], x, "k", i) for i, x in enumerate(X, 1)]
    V = [mv(W["Wv"], x, "v", i) for i, x in enumerate(X, 1)]
    scale = tag(ops.sqrt(tag(T.const(d), str(d), "constant")), f"√d = √{d}", "√")
    out = []
    for i, q in enumerate(Q, 1):
        sc = [tag(ops.div(tag(ops.dot(q, k), f"q{SUB[i]}·k{SUB[j]}", "+"), scale),
                  f"s{SUB[i]}{SUB[j]} = q{SUB[i]}·k{SUB[j]}/√d", "÷") for j, k in enumerate(K, 1)]
        es = [tag(ops.exp(z), f"exp(s{SUB[i]}{SUB[j]})", "exp") for j, z in enumerate(sc, 1)]
        tot = tag(ops.sum(es), f"Σⱼ exp(s{SUB[i]}ⱼ)", "+")
        a = [tag(ops.div(e, tot), f"a{SUB[i]}{SUB[j]} (attention weight)", "÷") for j, e in enumerate(es, 1)]
        ctx = [tag(ops.sum([tag(ops.mul(a[j], V[j][c]), f"a{SUB[i]}{SUB[j + 1]}·v{SUB[j + 1]}[{c + 1}]", "×")
                            for j in range(n)]), f"context{SUB[i]}[{c + 1}]", "+") for c in range(d)]
        out.append([tag(dot(row, ctx, f"out{SUB[i]}[{c + 1}]"), f"attention(X){SUB[i]}[{c + 1}]", "root")
                    for c, row in enumerate(W["Wo"])])
    return out


def main():
    out_path = Path(sys.argv[1])
    tag = Tagger()
    names, env = {}, {}

    def inp(name, value):
        leaf = T.inp(len(env))
        env[f"v{len(env)}"] = value
        names[leaf.id] = name
        return leaf

    x = inp("x", SAMPLE_X)
    roots = {"GELU, compact (272)": gelu_compact(x, tag)}
    tot = T.Ops()
    roots["GELU, total (769)"] = gelu_total(x, tag, tot)
    zs = [inp(f"z{j}", v) for j, v in enumerate(SAMPLE_Z, 1)]
    sm = softmax(zs, [f"z{j}" for j in range(1, 4)], tag, T.Ops("real", "compact"))
    xs = [inp(f"x{j}", v) for j, v in enumerate(SAMPLE_LN[0], 1)]
    gs = [inp(f"γ{j}", v) for j, v in enumerate(SAMPLE_LN[1], 1)]
    bs = [inp(f"β{j}", v) for j, v in enumerate(SAMPLE_LN[2], 1)]
    ln = layernorm(xs, gs, bs, tag, T.Ops("real", "compact"))
    att_ops = T.Ops("real", "compact")
    AX = [[inp(f"x{SUB[i]}[{c + 1}]", v) for c, v in enumerate(row)] for i, row in enumerate(SAMPLE_ATT_X, 1)]
    AW = {k: [[inp(f"{k}[{r + 1},{c + 1}]", v) for c, v in enumerate(row)] for r, row in enumerate(M)]
          for k, M in SAMPLE_ATT_W.items()}
    att = attention(AX, AW, tag, att_ops)
    assert T.Compiled([t for row in att for t in row]).gates == T.Compiled(
        [t for row in T.Ops("real", "compact").attention(AX, AW["Wq"], AW["Wk"], AW["Wv"], AW["Wo"])
         for t in row]).gates
    for j, r in enumerate(sm, 1):
        roots[f"softmax_{j}"] = r
    for j, r in enumerate(ln, 1):
        roots[f"layer norm_{j}"] = r
    for i, row in enumerate(att, 1):
        for col, r in enumerate(row, 1):
            roots[f"attention{SUB[i]}[{col}]"] = r

    # The labelled GELU builds are exactly the experiment's circuits.
    assert T.Compiled([roots["GELU, compact (272)"]]).gates == T.Compiled(
        [T.Ops("real", "compact").gelu(x)]).gates == 272
    assert T.Compiled([roots["GELU, total (769)"]]).gates == T.Compiled([T.Ops().gelu(x)]).gates == 769

    order = list(roots)
    cp = T.Compiled([roots[k] for k in order])
    c = cp.c
    from flint import ctx
    old, ctx.prec = ctx.prec, PREC
    try:
        envid = {T.INPUT_BASE + int(k[1:]): T._to_acb(v) for k, v in env.items()}
    finally:
        ctx.prec = old
    vals, sites = c.evaluate_ball(PREC, env=envid, known=cp.constants(PREC))
    memo = {}
    for k in order:                       # map labels through the same python objects
        c.from_tree(roots[k], memo)
    labels = {}
    for pid, lab in tag.labels.items():
        if pid in memo:
            labels.setdefault(memo[pid], lab)
    for i in range(len(c)):
        if c.left[i] < 0 and (-c.left[i] - 1) in names:
            labels[i] = (names[-c.left[i] - 1], "input")

    # Reference values (float) for the outputs.
    ref = {"GELU, compact (272)": T.ref_gelu(SAMPLE_X), "GELU, total (769)": T.ref_gelu(SAMPLE_X)}
    for j, v in enumerate(T.ref_softmax(list(SAMPLE_Z)), 1):
        ref[f"softmax_{j}"] = v
    for j, v in enumerate(T.ref_layernorm(*map(list, SAMPLE_LN)), 1):
        ref[f"layer norm_{j}"] = v
    aref = T.ref_attention([list(r) for r in SAMPLE_ATT_X], *[[list(r) for r in SAMPLE_ATT_W[k]]
                                                              for k in ("Wq", "Wk", "Wv", "Wo")])
    for i, row in enumerate(aref, 1):
        for col, v in enumerate(row, 1):
            ref[f"attention{SUB[i]}[{col}]"] = v
    for k, r in zip(order, cp.roots):
        z = vals[r]
        assert abs(complex(z.mid()) - ref[k]) < 1e-12, (k, z, ref[k])

    def fmt(z):
        tiny = abs(z) * 1e-35
        part = lambda x: "0" if abs(x) < tiny else x.str(22, radius=False)    # noqa: E731
        return [part(z.real), part(z.imag)] if z is not None else ["?", "0"]

    size, depth = c.sizes(), c.depths()
    data = {"left": list(c.left), "right": list(c.right), "value": [fmt(v) for v in vals],
            "size": size, "depth": depth.tolist(),
            "label": {str(i): list(l) for i, l in labels.items()},
            "roots": {k: r for k, r in zip(order, cp.roots)}, "gallery": {},
            "cut": [s for s in sites if cp.input_dependent[s]],
            "leafname": {str(-sym - 1): n for sym, n in names.items()},
            "samples": {"x": SAMPLE_X, "z": SAMPLE_Z, "x_ln": SAMPLE_LN[0], "gamma": SAMPLE_LN[1],
                        "beta": SAMPLE_LN[2],
                        "attention_X": SAMPLE_ATT_X, "attention_W": SAMPLE_ATT_W},
            "radius_max": max(float(vals[r].rad()) for r in cp.roots)}
    out_path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    print(f"{len(c):,} circuit nodes, {len(labels)} labels, {len(data['cut'])} input cut sites, "
          f"max output radius {data['radius_max']:.1e} -> {out_path}")


if __name__ == "__main__":
    main()
