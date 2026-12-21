"""Reference trainer for the integrated B1+B2 core, and the HBM image/descriptor generator.

Model: a two-tile EML chain regressor over 24 contexts (one micro-batch).
  tile t (t = 0, 1) holds K parameters; gate j of tile t computes h <- eml(w[t][prog[t][j]], h)
  with eml(a, b) = exp(a) - ln(b). Tile 0 maps the input x_c to the checkpoint C0_c; tile 1 maps
  C0_c to the output y_c. Loss L = sum_c (y_c - target_c)^2 / 32, so dL/dy_c = (y_c - target_c) / 16
  is an exponent shift.
Arithmetic (mode "bits") is GPT's B1 integer-table oracle (b1_gpt_barrel_backward/oracle.py),
which its CXXRTL run matched bit for bit; mode "exact" is float64 math with the same update rule.

The training step, as the hardware runs it from HBM (six B2 descriptors):
  F0  read image0 (header, program, records, x)       -> write C0 into image1's input slot
  F1  read image1 (header, program, records, C0)       -> write y to the Y region       [fence]
  B1  read targets; reuse tile 1 tape, seed (y - target)/16, reverse
                                                        -> write G1 into image0's seed slot, then S1 records (w, m, v, g)
  B0  read image0 (+ G1); recompute tile 0, reverse     -> write adj(x), then S0 records          [fence]
  A1  read S1 records; shift-only AdamW                 -> write image1 records (w', m', v', 0)
  A0  read S0 records; shift-only AdamW                 -> write image0 records                  [fence]
"""
import json, math, struct, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "hardware/eml_training/b1_gpt_barrel_backward"))
import oracle as O  # noqa: E402  GPT's bit-level oracle (read only)

NC = 24          # contexts per micro-batch
K = 32           # parameters (gates) per tile; the engine holds one tile at a time (KMAX = 32)
STEPS = 16
LR = 10           # step = 2^-LR * mhat / (sqrt(vhat) + 2^-24)
WD = 16          # decoupled weight decay 2^-WD
BEAT = 32

f32, bits, value = O.f32, O.bits, O.value


def scale_down(x, n):
    """Exponent shift by -n with flush to zero (the RTL 'scale' and a /2^n in f32)."""
    w = bits(x)
    e = (w >> 23) & 255
    return 0.0 if e <= n else value((w & 0x807FFFFF) | ((e - n) << 23))


def init_state():
    prog = [[(5 * j + 3) % K for j in range(K)], [(7 * j + 1) % K for j in range(K)]]   # gate -> parameter index
    w = [[f32(0.30 + 0.02 * math.sin(1.3 * j + 0.7 * t)) for j in range(K)] for t in range(2)]
    x = [f32(0.85 + 0.0125 * c) for c in range(NC)]
    teacher = [[f32(wj + (0.018 if prog[t].index(j) % 2 else -0.018)) for j,wj in enumerate(wt)] for t,wt in enumerate(w)]
    return prog, w, x, teacher


# ---------------------------------------------------------------- bit-exact pieces (GPT oracle)
def fwd_tile(wt, prog, h):
    tape = []
    for j in range(K):
        a = wt[prog[j]]
        row = []
        nh = []
        for hc in h:
            y, rec = O.forward(a, hc)
            row.append(rec)
            nh.append(y)
        tape.append(row)
        h = nh
    return h, tape


def bwd_tile(prog, tape, seed):
    grad = [0.0] * K
    bar = list(seed)
    for j in reversed(range(K)):
        gw = [f32(0.0 + O.backward(bar[c], tape[j][c])) for c in range(NC)]
        bar = [f32(0.0 + O.backward(bar[c], tape[j][c], True)) for c in range(NC)]
        grad[prog[j]] = f32(grad[prog[j]] + O.reduce24(gw))
    return bar, grad


def train_bits(steps=STEPS, record=None):
    prog, w, x, teacher = init_state()
    targets, _ = fwd_tile(teacher[1], prog[1], fwd_tile(teacher[0], prog[0], x)[0])
    m = [[0.0] * K for _ in range(2)]
    v = [[0.0] * K for _ in range(2)]
    hist = []
    for s in range(steps):
        t = s + 1
        c0, _ = fwd_tile(w[0], prog[0], x)
        y, tape1 = fwd_tile(w[1], prog[1], c0)
        loss = sum((yc - tc) ** 2 for yc, tc in zip(y, targets)) / 32
        seed = [scale_down(f32(yc - tc), 4) for yc, tc in zip(y, targets)]
        g1, grad1 = bwd_tile(prog[1], tape1, seed)
        _, tape0 = fwd_tile(w[0], prog[0], x)
        adj0, grad0 = bwd_tile(prog[0], tape0, g1)
        for tt, grad in ((1, grad1), (0, grad0)):
            for p in range(K):
                w[tt][p], m[tt][p], v[tt][p] = O.optimizer(w[tt][p], m[tt][p], v[tt][p], grad[p], t, LR, WD)
        hist.append(dict(step=s, loss=loss, y=[bits(a) for a in y], c0=[bits(a) for a in c0], g1=[bits(a) for a in g1],
                         adj0=[bits(a) for a in adj0], grad=[[bits(a) for a in grad0], [bits(a) for a in grad1]],
                         w=[[bits(a) for a in wt] for wt in w], m=[[bits(a) for a in mt] for mt in m],
                         v=[[bits(a) for a in vt] for vt in v]))
    return dict(prog=prog, x=[bits(a) for a in x], targets=[bits(a) for a in targets], hist=hist)


# ---------------------------------------------------------------- float64 exact-math trainer
def train_exact(steps=STEPS):
    prog, w, x, teacher = init_state()

    def fwd(wt, pg, h):
        hs = [h]
        for j in range(K):
            a = wt[pg[j]]
            h = [math.exp(a) - math.log(hc) for hc in h]
            hs.append(h)
        return h, hs

    def bwd(wt, pg, hs, seed):
        grad = [0.0] * K
        bar = list(seed)
        for j in reversed(range(K)):
            a = wt[pg[j]]
            grad[pg[j]] += sum(b * math.exp(a) for b in bar)
            bar = [-b / hc for b, hc in zip(bar, hs[j])]
        return bar, grad

    targets = fwd(teacher[1], prog[1], fwd(teacher[0], prog[0], x)[0])[0]
    m = [[0.0] * K for _ in range(2)]
    v = [[0.0] * K for _ in range(2)]
    hist = []
    for s in range(steps):
        t = s + 1
        c0, hs0 = fwd(w[0], prog[0], x)
        y, hs1 = fwd(w[1], prog[1], c0)
        hist.append(sum((a - b) ** 2 for a, b in zip(y, targets)) / 32)
        seed = [(a - b) / 16 for a, b in zip(y, targets)]
        g1, grad1 = bwd(w[1], prog[1], hs1, seed)
        _, grad0 = bwd(w[0], prog[0], hs0, g1)
        for tt, grad in ((1, grad1), (0, grad0)):
            for p in range(K):
                g = grad[p]
                m[tt][p] = m[tt][p] - m[tt][p] / 8 + g / 8
                v[tt][p] = v[tt][p] - v[tt][p] / 32 + g * g / 32
                root = math.sqrt(v[tt][p] / (1 - (31 / 32) ** t))
                step = (m[tt][p] / (1 - (7 / 8) ** t)) / (root + 2 ** -24) * 2 ** -LR
                w[tt][p] = w[tt][p] - w[tt][p] * 2 ** -WD - step
    return hist


# ---------------------------------------------------------------- HBM layout and descriptors
def layout(resident=True):
    PB, RB = (K + 7) // 8, (K + 1) // 2
    img = 1 + PB + RB + 3 + 3                       # header, program, records, input, seed
    L = {}
    L["image0"] = 0x00010F00                        # crosses a 4 KiB line
    L["S1"] = L["image0"] + BEAT * img              # B1 writes [G1 | S1] starting at image0's seed slot
    L["image1"] = 0x00023FE0
    L["S0x"] = 0x00031FA0                           # B0 writes [adj(x) | S0]
    L["Y"] = 0x00040FC0
    off = dict(prog=1, rec=1 + PB, inp=1 + PB + RB, seed=1 + PB + RB + 3)
    a = lambda base, beat: base + BEAT * beat
    L["image0_seed"] = a(L["image0"], off["seed"])
    assert L["S1"] == a(L["image0_seed"], 3)
    L["S1"] = a(L["image0_seed"], 3)
    L["S0"] = a(L["S0x"], 3)
    fwd_rd = off["seed"]
    # (rd_addr, rd_beats, wr_addr, wr_beats, mode, fence); mode 0 FWD, 1 BWD, 2 ADAM, 3 RESUME
    desc = [
        (L["image0"], fwd_rd, a(L["image1"], off["inp"]), 3, 0, 0),
        (L["image1"], fwd_rd, L["Y"], 3, 0, 1),
        (L["image1"], img, L["image0_seed"], 3 + RB, 1, 1),
        (L["image0"], img, L["S0x"], 3 + RB, 1, 1),
        (L["S1"], RB, a(L["image1"], off["rec"]), RB, 2, 1),
        (L["S0"], RB, a(L["image0"], off["rec"]), RB, 2, 1),
    ]
    if resident:
        # F1 leaves all operands and the tape live. Targets do not alias Y,
        # so prefetch them during F1. The B0 fence makes S1 durable before
        # A1 can prefetch it during B0. A0 still waits for B0's S0 writes.
        desc[2] = (a(L["image1"], off["seed"]), 3, L["image0_seed"], 3 + RB, 3, 0)
        desc[4] = (L["S1"], RB, a(L["image1"], off["rec"]), RB, 2, 0)
    return L, off, img, desc


def image_words(state):
    """Initial HBM contents as {byte address: 32-bit word}."""
    L, off, img, _ = layout()
    prog, w, x, targets = state["prog"], state["w0"], state["x"], state["targets"]
    mem = {}

    def put(base, beat, words):
        for i, wd in enumerate(words):
            mem[base + BEAT * beat + 4 * i] = wd & 0xFFFFFFFF
    for t in range(2):
        base = L[f"image{t}"]
        put(base, 0, [K | ((1 if t == 0 else 0) << 8)] + [0] * 7)       # seed_mode 1: seed slot holds G1
        put(base, off["prog"], prog[t])
        recs = []
        for p in range(K):
            recs += [w[t][p], 0, 0, 0]
        put(base, off["rec"], recs)
    put(L["image0"], off["inp"], x)
    put(L["image1"], off["seed"], targets)
    return mem


def initial_words(state):
    _, initial, _, _ = init_state()
    return image_words(dict(state, w0=[[bits(w) for w in t] for t in initial]))


def step_updates(mem, step):
    """Return the sparse writes for one step using pre-update optimizer records."""
    address, offsets, _, _ = layout()
    updates = {}
    def write(base, words):
        for i, word in enumerate(words):
            updates[base+4*i] = word
    write(address['Y'], step['y'])
    write(address['image1']+32*offsets['inp'], step['c0'])
    write(address['image0_seed'], step['g1'])
    write(address['S0x'], step['adj0'])
    for t in range(2):
        base = address[f'image{t}']+32*offsets['rec']
        for p in range(K):
            old = [mem[base+16*p+4*i] for i in range(3)]
            write(address[f'S{t}']+16*p, old+[step['grad'][t][p]])
            write(base+16*p, [step[k][t][p] for k in ('w','m','v')]+[0])
    return updates


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--tune", action="store_true")
    args = ap.parse_args()
    if args.tune:
        r = train_bits(STEPS)
        ls = [h["loss"] for h in r["hist"]]
        print("bits ", [f"{a:.3e}" for a in ls], "drop", ls[0] / ls[-1], "monotone", all(b < a for a, b in zip(ls, ls[1:])))
        ex = train_exact(STEPS)
        print("exact", [f"{a:.3e}" for a in ex], "max rel", max(abs(a - b) / b for a, b in zip(ls, ex)))
        return
    from verify import generate
    generate()


if __name__ == "__main__":
    main()
