"""Reference trainer and HBM golden images for the Claude B1+B2 integrated trainer.

Model: two tiles of K = 32 chained EML gates over NC = 24 contexts. Gate j of tile t computes
h <- eml(w[t][prog[t][j]], h), eml(a, b) = exp(a) - ln(b). Tile 0 maps x to the checkpoint C0,
tile 1 maps C0 to y. L = sum_c (y_c - target_c)^2 / 32, so the seed dL/dy = (y - target) / 16 is
an exponent shift. Shift-only AdamW: beta1 = 7/8, beta2 = 31/32, lr = 2^-10, decay 2^-16, eps 2^-24.

The fixture (w = 0.30 + 0.02 sin, alternating +-0.018 teacher offsets, lr 2^-10) is the one GPT
(t4d) settled on in ../ref_trainer.py after the first fixture drove ln() to non-positive
arguments; it is copied here so this run does not depend on a file another agent edits.

Two references:
  bits   GPT's bit-level oracle (b1_gpt_barrel_backward/oracle.py): the RTL must match it word for word.
  exact  float64 math (exp, log, sqrt, divisions), same update rule: the independent check (< 1e-4).

Per step the host runs ten B2 descriptors (mode 0 LOAD+COMPUTE, 1 EMIT, 2 ADAMW):
  D0 load image0 (fwd)            D1 emit C0 -> image1.input
  D2 load image1 (fwd) [fence]    D3 emit y -> Y
  D4 load image1 + targets        D5 emit [G1 | S1 records (w, m, v, g)] -> image0.seed, S1
  D6 load image0 + G1 [fence]     D7 emit [adj x | S0 records] -> S0x
  D8 adamw S1 -> image1.records [fence]   D9 adamw S0 -> image0.records
"""
import json, math, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "hardware/eml_training/b1_gpt_barrel_backward"))
import oracle as O  # noqa: E402  (read only)

NC, K, STEPS, LR, WD, BEAT = 24, 32, 16, 10, 16, 32
f32, bits, value = O.f32, O.bits, O.value


def scale_down(x, n):
    w = bits(x)
    e = (w >> 23) & 255
    return 0.0 if e <= n else value((w & 0x807FFFFF) | ((e - n) << 23))


def init_state():
    prog = [[(5 * j + 3) % K for j in range(K)], [(7 * j + 1) % K for j in range(K)]]
    w = [[f32(0.30 + 0.02 * math.sin(1.3 * j + 0.7 * t)) for j in range(K)] for t in range(2)]
    x = [f32(0.85 + 0.0125 * c) for c in range(NC)]
    teacher = [[f32(wj + (0.018 if prog[t].index(j) % 2 else -0.018)) for j, wj in enumerate(wt)] for t, wt in enumerate(w)]
    return prog, w, x, teacher


def fwd_tile(wt, prog, h):
    tape = []
    for j in range(K):
        a = wt[prog[j]]
        outs = [O.forward(a, hc) for hc in h]
        tape.append([r for _, r in outs])
        h = [y for y, _ in outs]
    return h, tape


def bwd_tile(prog, tape, seed):
    grad = [0.0] * K
    bar = list(seed)
    for j in reversed(range(K)):
        gw = [f32(0.0 + O.backward(bar[c], tape[j][c])) for c in range(NC)]
        bar = [f32(0.0 + O.backward(bar[c], tape[j][c], True)) for c in range(NC)]
        grad[prog[j]] = O.reduce24(gw)
    return bar, grad


def loss_of(y, targets):
    s = 0.0
    for a, b in zip(y, targets):
        d = a - b
        s += d * d
    return s / 32


def train_bits():
    prog, w, x, teacher = init_state()
    targets = fwd_tile(teacher[1], prog[1], fwd_tile(teacher[0], prog[0], x)[0])[0]
    m = [[0.0] * K for _ in range(2)]
    v = [[0.0] * K for _ in range(2)]
    hist = []
    for s in range(STEPS):
        c0, _ = fwd_tile(w[0], prog[0], x)
        y, tape1 = fwd_tile(w[1], prog[1], c0)
        seed = [scale_down(f32(a - b), 4) for a, b in zip(y, targets)]
        g1, grad1 = bwd_tile(prog[1], tape1, seed)
        _, tape0 = fwd_tile(w[0], prog[0], x)
        adj, grad0 = bwd_tile(prog[0], tape0, g1)
        old = [[list(w[t]), list(m[t]), list(v[t])] for t in range(2)]
        for t, grad in ((1, grad1), (0, grad0)):
            for p in range(K):
                w[t][p], m[t][p], v[t][p] = O.optimizer(w[t][p], m[t][p], v[t][p], grad[p], s + 1, LR, WD)
        hist.append(dict(loss=loss_of(y, targets), y=y, c0=c0, g1=g1, adj=adj, grad=[grad0, grad1], old=old,
                         new=[[list(w[t]), list(m[t]), list(v[t])] for t in range(2)]))
    return prog, x, targets, hist


def train_exact():
    prog, w, x, teacher = init_state()

    def fwd(wt, pg, h):
        hs = [h]
        for j in range(K):
            h = [math.exp(wt[pg[j]]) - math.log(hc) for hc in h]
            hs.append(h)
        return h, hs

    def bwd(wt, pg, hs, seed):
        grad, bar = [0.0] * K, list(seed)
        for j in reversed(range(K)):
            grad[pg[j]] = sum(b * math.exp(wt[pg[j]]) for b in bar)
            bar = [-b / hc for b, hc in zip(bar, hs[j])]
        return bar, grad

    targets = fwd(teacher[1], prog[1], fwd(teacher[0], prog[0], x)[0])[0]
    m = [[0.0] * K for _ in range(2)]
    v = [[0.0] * K for _ in range(2)]
    hist = []
    for s in range(STEPS):
        t = s + 1
        c0, hs0 = fwd(w[0], prog[0], x)
        y, hs1 = fwd(w[1], prog[1], c0)
        hist.append(loss_of(y, targets))
        seed = [(a - b) / 16 for a, b in zip(y, targets)]
        g1, grad1 = bwd(w[1], prog[1], hs1, seed)
        _, grad0 = bwd(w[0], prog[0], hs0, g1)
        for tt, grad in ((1, grad1), (0, grad0)):
            for p in range(K):
                g = grad[p]
                m[tt][p] = m[tt][p] - m[tt][p] / 8 + g / 8
                v[tt][p] = v[tt][p] - v[tt][p] / 32 + g * g / 32
                root = math.sqrt(v[tt][p] / (1 - (31 / 32) ** t))
                step = (m[tt][p] / (1 - (7 / 8) ** t)) / (root + 2 ** -24) / 2 ** LR
                w[tt][p] = w[tt][p] - w[tt][p] / 2 ** WD - step
    return hist


# ---------------------------------------------------------------- HBM layout
PB, RB = (K + 7) // 8, (K + 1) // 2
O_REC, O_INP = 1 + PB, 1 + PB + RB
O_SD = O_INP + 3
O_END = O_SD + 3
A = dict(image0=0x00010F00, image1=0x00023FE0, S0x=0x00031FA0, Y=0x00040FC0)   # all cross a 4 KiB line
A["S1"] = A["image0"] + BEAT * O_END            # D5 writes [G1 | S1] from image0's seed slot onward
A["S0"] = A["S0x"] + BEAT * 3


def at(base, beat):
    return base + BEAT * beat


DESC = [  # (rd_addr, rd_beats, wr_addr, wr_beats, mode, fence)
    (A["image0"], O_SD, 0, 0, 0, 0),
    (at(A["image1"], O_INP), 3, at(A["image1"], O_INP), 3, 1, 0),
    (A["image1"], O_SD, 0, 0, 0, 1),
    (A["Y"], 3, A["Y"], 3, 1, 0),
    (A["image1"], O_END, 0, 0, 0, 0),
    (at(A["image0"], O_SD), 3 + RB, at(A["image0"], O_SD), 3 + RB, 1, 0),
    (A["image0"], O_END, 0, 0, 0, 1),
    (A["S0x"], 3 + RB, A["S0x"], 3 + RB, 1, 0),
    (A["S1"], RB, at(A["image1"], O_REC), RB, 2, 1),
    (A["S0"], RB, at(A["image0"], O_REC), RB, 2, 0),
]


def words(mem, base, beat, ws):
    for i, wd in enumerate(ws):
        mem[base + BEAT * beat + 4 * i] = wd & 0xFFFFFFFF


def vec(mem, base, beat, vals):
    words(mem, base, beat, [bits(a) for a in vals])


def recs(mem, base, beat, w, m, v, g):
    ws = []
    for p in range(K):
        ws += [bits(w[p]), bits(m[p]), bits(v[p]), bits(g[p]) if g is not None else 0]
    words(mem, base, beat, ws)


def main():
    prog, x, targets, hist = train_bits()
    exact = train_exact()
    _, w0, _, _ = init_state()
    mem = {}
    for t in range(2):
        base = A[f"image{t}"]
        words(mem, base, 0, [K | ((1 - t) << 8)] + [0] * 7)
        words(mem, base, 1, prog[t])
        recs(mem, base, O_REC, w0[t], [0.0] * K, [0.0] * K, None)
    vec(mem, A["image0"], O_INP, x)
    vec(mem, A["image1"], O_SD, targets)
    init = dict(mem)
    goldens = []
    for h in hist:
        g = {}
        vec(g, A["image1"], O_INP, h["c0"])
        vec(g, A["Y"], 0, h["y"])
        vec(g, A["image0"], O_SD, h["g1"])
        recs(g, A["S1"], 0, *h["old"][1], h["grad"][1])
        vec(g, A["S0x"], 0, h["adj"])
        recs(g, A["S0"], 0, *h["old"][0], h["grad"][0])
        for t in range(2):
            recs(g, A[f"image{t}"], O_REC, *h["new"][t], None)
        goldens.append(g)
    with open(HERE / "golden.txt", "w") as f:
        f.write(f"{len(init)} {STEPS} {LR} {WD}\n")
        f.write("".join(f"{a:x} {wd:x}\n" for a, wd in sorted(init.items())))
        f.write(" ".join(f"{a:x}" for a in [A["Y"]] + [bits(t) for t in targets]) + "\n")
        for g in goldens:
            f.write(f"{len(g)}\n" + "".join(f"{a:x} {wd:x}\n" for a, wd in sorted(g.items())))
    with open(HERE / "descriptors.txt", "w") as f:
        f.write(f"{len(DESC)}\n" + "".join(" ".join(f"{v:x}" for v in d) + "\n" for d in DESC))
    lb = [h["loss"] for h in hist]
    ref = dict(K=K, contexts=NC, tiles=2, steps=STEPS, lr_shift=LR, wd_shift=WD,
               layout={k: hex(v) for k, v in A.items()}, image_beats=O_END,
               descriptors=[dict(rd_addr=hex(d[0]), rd_beats=d[1], wr_addr=hex(d[2]), wr_beats=d[3],
                                 mode=["LOAD_COMPUTE", "EMIT", "ADAMW"][d[4]], fence=d[5]) for d in DESC],
               loss_oracle_bits=lb, loss_exact_float64=exact,
               max_rel_oracle_vs_exact=max(abs(a - b) / b for a, b in zip(lb, exact)),
               loss_drop_oracle=lb[0] / lb[-1], monotone_oracle=all(b < a for a, b in zip(lb, lb[1:])))
    (HERE / "reference.json").write_text(json.dumps(ref, indent=1) + "\n")
    print(json.dumps({k: v for k, v in ref.items() if k not in ("descriptors", "layout", "loss_exact_float64")}, indent=1))


if __name__ == "__main__":
    main()
