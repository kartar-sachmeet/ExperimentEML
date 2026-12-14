"""Workload for the B1 on-chip training run: tropical signed-LSE EML-LM head with
in-DAG cross-entropy, a teacher-labelled dataset, the fp64 PyTorch reference and
the bit-exact training loop of the golden model."""
from __future__ import annotations

import math

import numpy as np
import torch

import lns_oracle as O

D_MODEL, VOCAB = 2, 4
N_LANES, NCTX, NS_MAX = 2, 24, 340
H_SCALE = 5.0
HP = dict(k1=3, k2=10, kwd=14, wd_en=1, lr=0.2, eps=1e-8, steps=40)


def hyper(hp=HP):
    h = dict(hp)
    h["llr"] = int(round(math.log2(h["lr"]) * 2**O.LQ))
    h["eps_w"] = O.f36_from_float(h["eps"])
    h["_bc"] = O.bias_corr_table(h)
    return h


def make_problem(seed=8, margin_add=True):
    b, nw, loss, logits = O.build_tropical_lm_head(D_MODEL, VOCAB, margin_add)
    comp = O.compile_program(b, nw, loss, NS_MAX)
    rng = np.random.default_rng(seed)
    n = N_LANES * NCTX
    hdat = rng.normal(0.0, H_SCALE, size=(n, D_MODEL))
    teacher = rng.normal(0.0, 1.5, size=nw)
    w0 = rng.normal(0.0, 0.3, size=nw)
    # teacher labels from the fp64 forward of the same DAG
    bias_idx = [(2 * D_MODEL + 1) * v + 2 * D_MODEL for v in range(VOCAB)]
    teacher[bias_idx] = 0.0
    lg = torch_logits(b, logits, teacher, hdat)
    teacher[bias_idx] = -lg.mean(axis=0)          # centre the teacher classes
    lg = torch_logits(b, logits, teacher, hdat)
    y = lg.argmax(axis=1)
    mask = np.where(np.arange(VOCAB)[None, :] == y[:, None], 0.0, -30.0)
    return dict(b=b, nw=nw, loss=loss, logits=logits, comp=comp, h=hdat, y=y, mask=mask,
                teacher=teacher, w0=w0)


def leaf_values(b, h, mask):
    """Per-sample fp64 value of every non-weight leaf: dict node -> array[n]."""
    n = h.shape[0]
    out = {}
    for i, nd in enumerate(b.nodes):
        if nd[0] == "one":
            out[i] = np.ones(n)
        elif nd[0] == "const":
            out[i] = np.full(n, nd[2])
        elif nd[0] == "d":
            nm = nd[1]
            if nm.startswith("nh"):
                out[i] = -h[:, int(nm[2:])]
            elif nm.startswith("h"):
                out[i] = h[:, int(nm[1:])]
            else:
                out[i] = mask[:, int(nm[1:])]
    return out


def torch_eval(b, roots, w, h, mask, need_grad=False):
    n = h.shape[0]
    leaves = leaf_values(b, h, mask)
    wt = torch.tensor(np.asarray(w, dtype=np.float64), requires_grad=need_grad)
    val = {}
    for i, nd in enumerate(b.nodes):
        if nd[0] == "w":
            val[i] = wt[nd[1]].expand(n)
        elif nd[0] == "eml":
            val[i] = torch.exp(val[nd[1]]) - torch.log(val[nd[2]])
        else:
            val[i] = torch.tensor(leaves[i])
    return wt, [val[r] for r in roots]


def torch_logits(b, logits, w, h):
    mask = np.zeros((h.shape[0], VOCAB))
    _, outs = torch_eval(b, logits, w, h, mask)
    return torch.stack(outs, 1).detach().numpy()


def torch_loss_grad(P, w):
    wt, (lv,) = torch_eval(P["b"], [P["loss"]], w, P["h"], P["mask"], need_grad=True)
    tot = lv.sum()
    tot.backward()
    return lv.detach().numpy(), wt.grad.numpy().copy()


def torch_adamw(P, steps, hp=HP):
    """fp64 PyTorch AdamW with the same dyadic betas, lr and decoupled decay."""
    w = torch.tensor(P["w0"], dtype=torch.float64, requires_grad=True)
    opt = torch.optim.AdamW([w], lr=hp["lr"], betas=(1 - 2.0**-hp["k1"], 1 - 2.0**-hp["k2"]),
                            eps=hp["eps"], weight_decay=(2.0**-hp["kwd"]) / hp["lr"] if hp["wd_en"] else 0.0)
    losses, ws = [], []
    for _ in range(steps):
        opt.zero_grad()
        lv = _loss_with(P, w)
        tot = lv.sum()
        losses.append(float(tot.detach()) / lv.shape[0])
        tot.backward()
        opt.step()
        ws.append(w.detach().numpy().copy())
    return np.array(losses), np.array(ws)


def _loss_with(P, w):
    b, h, mask = P["b"], P["h"], P["mask"]
    n = h.shape[0]
    leaves = leaf_values(b, h, mask)
    val = {}
    for i, nd in enumerate(b.nodes):
        if nd[0] == "w":
            val[i] = w[nd[1]].expand(n)
        elif nd[0] == "eml":
            val[i] = torch.exp(val[nd[1]]) - torch.log(val[nd[2]])
        else:
            val[i] = torch.tensor(leaves[i])
    return val[P["loss"]]


# ----------------------------------------------------------------------------
# Golden-model machine setup and loop
# ----------------------------------------------------------------------------
def init_slots(P):
    """Initial slot image [sample, slot] (F36 words): leaves + weights."""
    comp = P["comp"]
    n = N_LANES * NCTX
    S = np.zeros((n, comp["nslots"]), dtype=np.int64)
    leaves = leaf_values(P["b"], P["h"], P["mask"])
    for node, arr in leaves.items():
        if node in comp["slot"]:
            S[:, comp["slot"][node]] = [O.f36_from_float(float(v)) for v in arr]
    w0 = np.array([O.f36_from_float(float(v)) for v in P["w0"]], dtype=np.int64)
    S[:, :P["nw"]] = w0[None, :]
    return S, w0


def golden_train(P, steps, hp=None, log=None):
    h = hp or hyper()
    comp = P["comp"]
    m = O.Machine(N_LANES, NCTX, comp["nslots"], P["nw"], h)
    S, w0 = init_slots(P)
    m.slots = S
    m.W = w0.copy()
    seed = O.f36_from_float(1.0)
    hist = []
    for t in range(steps):
        m.forward(comp["prog"])
        lw = m.slots[:, comp["loss_slot"]].copy()
        m.backward(comp["prog"], seed)
        m.reduce()
        rec = dict(step=t, loss_words=lw, W_before=m.W.copy(), G=m.G.copy())
        m.adamw()
        m.broadcast()
        rec.update(W_after=m.W.copy(), M=m.M.copy(), V=m.V.copy())
        hist.append(rec)
        if log:
            log(t, O.f36_to_float(lw).mean())
    return m, hist
