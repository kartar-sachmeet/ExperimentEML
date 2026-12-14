#!/usr/bin/env python3
"""Exp 1 v2: compositional, time-scale-invariant, multiplication-free continuous EML-LM.

Round-2 fix of the Round-1 findings CA-CLAUDE-2..5 against Exp 1:

* CA-CLAUDE-2 (periodic memorization). The corpus is procedural and non-periodic: variable-binding
  episodes such as ``c8;a3;f1;?c8;`` with random names, random digits, 2..k bindings and
  irregular continuous timestamps. Answering ``?c -> 8`` needs retrieval by content. Every model
  metric is reported next to an exact backoff n-gram lookup baseline fitted on the training
  streams. Held-out splits: unseen (name, digit) pairs, more distractors, unseen names, time
  dilation and compression, and equal spacing.
* CA-CLAUDE-2/4 (time scale, no content attention). Lags are normalized in log space,
  ``u = ln dt - lse_k ln dt_k + ln K`` (the log of dt / mean dt), so time dilation leaves every
  input unchanged. Attention is multi-head:
  ``alpha = content(q, k) - softplus(lam) * (softplus(u - mu) + softplus(mu - u))``,
  with the tropical content overlap ``content = LSE(q+k, -q-k) - LSE(q-k, -q+k)``.
  The network has two residual layers with mean-centering.
* CA-CLAUDE-3 (monotone two-way head). The four-way signed head is
  ``logit_v = LSE_j(h_j + A_vj, -h_j + B_vj) - LSE_j(h_j + C_vj, -h_j + D_vj) + b_v``.
  It is ablated against the Exp 1 two-way head and an ordinary linear head, on a random linear
  target (KL fit) and on held-out compositional NLL and accuracy.
* CA-CLAUDE-5 (CPU-only, 100-200x slower pure-EML training). Training uses vectorized torch
  (``--device auto|cpu|cuda``; fp32 training, fp64 certification). A pure-EML DAG compiler (a Python
  mirror of the Rust ``EmlBuilder``: every node is ``eml(l, r) = exp(l) - ln(r)``, constants are
  built from the leaf 1, and no multiplication appears anywhere) re-evaluates the model. The DAG
  is evaluated by a levelized exp/ln/subtract interpreter, and small slices are cross-checked as
  TreeN prefix bytes through ``eml_core_rs.eval_dagn_batch``. The pass condition is
  max |torch - EML| < 1e-11, with a Gate-0 log-argument audit.

Usage:
  .venv/bin/python experiments/run_exp1_continuous_eml_lm_v2.py                         # local CPU
  .venv/bin/python experiments/run_exp1_continuous_eml_lm_v2.py --scale runpod --device cuda
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "eml-core-rs"))
try:
    import eml_core_rs as emlrs  # noqa: E402
except Exception:  # pragma: no cover - the RunPod image may lack the native library
    emlrs = None

# ---------------------------------------------------------------------------
# Corpus
# ---------------------------------------------------------------------------
NAMES_ALL = list("abcdefghjk")
NAMES_TRAIN = NAMES_ALL[:8]          # j, k never appear in training
DIGITS = list("0123456789")
VOCAB = NAMES_ALL + DIGITS + [";", "?"]
STOI = {c: i for i, c in enumerate(VOCAB)}
V = len(VOCAB)


def heldout_pair(name: str, digit: str) -> bool:
    """(name, digit) bindings excluded from training everywhere: 1 in 7 of all pairs."""
    return (NAMES_ALL.index(name) + int(digit)) % 7 == 3


def inter_arrival(prev: str, rng, sigma: float) -> float:
    base = 1.25 if prev == ";" else 0.82 if prev == "?" else 0.54
    return max(0.14, base * math.exp(float(rng.normal(0.0, sigma))) + float(rng.uniform(-0.08, 0.08)))


def make_episode(rng, k: int, names, *, allow_heldout: bool, force_heldout_query: bool = False):
    chosen = list(rng.choice(names, size=k, replace=False))
    q = int(rng.integers(0, k))
    digits = []
    for i, n in enumerate(chosen):
        while True:
            d = DIGITS[int(rng.integers(0, 10))]
            h = heldout_pair(n, d)
            if i == q and force_heldout_query:
                if h:
                    break
                continue
            if h and not allow_heldout:
                continue
            break
        digits.append(d)
    s = "".join(f"{n}{d};" for n, d in zip(chosen, digits)) + f"?{chosen[q]}{digits[q]};"
    return s, len(s) - 2          # index of the answer digit


def make_stream(rng, n_episodes, kmin, kmax, names, *, sigma, allow_heldout=False, force_heldout_query=False,
                dilation=1.0, equal_dt=None):
    text, answers = [], []
    off = 0
    for _ in range(n_episodes):
        s, a = make_episode(rng, int(rng.integers(kmin, kmax + 1)), names, allow_heldout=allow_heldout,
                            force_heldout_query=force_heldout_query)
        text.append(s)
        answers.append(off + a)
        off += len(s)
    text = "".join(text)
    taus = np.empty(len(text) + 1)
    taus[0] = rng.uniform(0, 2)
    for i in range(1, len(text) + 1):
        step = equal_dt if equal_dt is not None else inter_arrival(text[i - 1], rng, sigma)
        taus[i] = taus[i - 1] + dilation * step
    return np.array([STOI[c] for c in text]), taus, np.array(answers)


def answer_windows(tok, taus, answers, T):
    """Windows ending at the query name; the target is the answer digit."""
    keep = answers[answers - T >= 0]
    idx = keep[:, None] - T + np.arange(T)[None]               # positions answer-T .. answer-1
    return tok[idx], taus[keep[:, None] - T + np.arange(T + 1)[None]], tok[keep]


def random_windows(rng, tok, taus, T, n, is_answer=None):
    s = rng.integers(0, len(tok) - T - 1, size=n)
    idx = s[:, None] + np.arange(T)[None]
    out = (tok[idx], taus[s[:, None] + np.arange(T + 1)[None]], tok[idx + 1])
    return out if is_answer is None else out + (is_answer[idx + 1],)


# ---------------------------------------------------------------------------
# n-gram lookup baseline (exact counts, longest-context backoff)
# ---------------------------------------------------------------------------
class NGram:
    def __init__(self, tok, nmax):
        self.nmax = nmax
        self.tab = [defaultdict(Counter) for _ in range(nmax + 1)]
        t = tok.tolist()
        for i in range(len(t)):
            for n in range(0, nmax + 1):
                if i - n < 0:
                    break
                self.tab[n][tuple(t[i - n:i])][t[i]] += 1

    def predict(self, ctx):
        c = list(ctx)
        for n in range(min(self.nmax, len(c)), -1, -1):
            key = tuple(c[len(c) - n:])
            if key in self.tab[n]:
                return self.tab[n][key].most_common(1)[0][0]
        return 0

    def accuracy(self, ctx_rows, targets):
        return float(np.mean([self.predict(r) == y for r, y in zip(ctx_rows.tolist(), targets.tolist())]))


# ---------------------------------------------------------------------------
# Torch closed form
# ---------------------------------------------------------------------------
def signed4(x, P):
    """Four-way signed tropical LSE layer: mixed-sign Jacobian, no multiplications in EML form."""
    A, B, C, D, b = P
    xe = x[..., None, :]
    pos = torch.logaddexp(torch.logsumexp(xe + A, -1), torch.logsumexp(-xe + B, -1))
    neg = torch.logaddexp(torch.logsumexp(xe + C, -1), torch.logsumexp(-xe + D, -1))
    return pos - neg + b


def tropical2(x, P):
    """Exp 1 head: LSE(h + W_pos) - LSE(-h + W_neg) + b (monotone in every h_j)."""
    A, B, b = P
    xe = x[..., None, :]
    return torch.logsumexp(xe + A, -1) - torch.logsumexp(-xe + B, -1) + b


def linear(x, P):
    W, b = P
    return x @ W.T + b


HEADS = {"signed4": signed4, "tropical2": tropical2, "linear": linear}


def init_head(kind, dout, din, gen, scale=0.5):
    r = lambda *s: torch.randn(*s, generator=gen) * scale
    if kind == "signed4":
        return [r(dout, din), r(dout, din), r(dout, din), r(dout, din), torch.zeros(dout)]
    if kind == "tropical2":
        return [r(dout, din), r(dout, din), torch.zeros(dout)]
    return [torch.randn(dout, din, generator=gen) / math.sqrt(din), torch.zeros(dout)]


@dataclass
class Cfg:
    d_model: int = 32
    n_heads: int = 2
    n_layers: int = 2
    n_ctx: int = 16
    head: str = "signed4"


def init_params(cfg: Cfg, seed: int, scale: float = 2.0):
    g = torch.Generator().manual_seed(seed)
    d, H = cfg.d_model, cfg.n_heads
    dh = d // H
    p = {"emb": torch.randn(V, d, generator=g), "emb_prev": torch.randn(V + 1, d, generator=g) * 0.5}
    for l in range(cfg.n_layers):
        for nm in ("q", "k", "v"):
            p[f"L{l}.{nm}"] = init_head("signed4", d, d, g, scale)
        p[f"L{l}.o"] = init_head("signed4", d, d, g, scale)
        p[f"L{l}.lam"] = torch.zeros(H)
        p[f"L{l}.mu"] = torch.linspace(-1.5, 0.5, H)
    p["out"] = init_head(cfg.head, V, d, g, scale)
    assert dh * H == d
    return p


def flat_params(p):
    out = []
    for v in p.values():
        out.extend(v if isinstance(v, list) else [v])
    return out


def norm_log_lags(taus, T):
    """u[b,i,j] = ln(lag_ij) - lse_{k<=i} ln(lag_ik) + ln(i+1),  lag_ij = tau_{i+1} - tau_j  (j <= i)."""
    lag = taus[:, 1:, None] - taus[:, None, :-1]                          # (B,T,T)
    mask = torch.tril(torch.ones(T, T, dtype=torch.bool, device=taus.device))
    ll = torch.log(torch.where(mask, lag, torch.ones_like(lag)))
    ll = ll.masked_fill(~mask, -torch.inf)
    cnt = torch.arange(1, T + 1, device=taus.device, dtype=taus.dtype)
    u = ll - torch.logsumexp(ll, -1, keepdim=True) + torch.log(cnt)[None, :, None]
    return u.masked_fill(~mask, 0.0), mask


def center(x):
    return x - x.mean(-1, keepdim=True)


def content_score(q, k):
    """Tropical content overlap: LSE_c(q+k, -q-k) - LSE_c(q-k, -q+k), shape (B,H,T,T)."""
    a = q[..., :, None, :] + k[..., None, :, :]
    b = q[..., :, None, :] - k[..., None, :, :]
    return torch.logsumexp(torch.cat([a, -a], -1), -1) - torch.logsumexp(torch.cat([b, -b], -1), -1)


def forward(p, cfg: Cfg, tok, taus, *, return_hidden=False):
    B, T = tok.shape
    d, H = cfg.d_model, cfg.n_heads
    dh = d // H
    u, mask = norm_log_lags(taus, T)
    prev = torch.cat([torch.full_like(tok[:, :1], V), tok[:, :-1]], 1)   # width-2 causal shift; V = window start
    x = p["emb"][tok] + p["emb_prev"][prev]
    for l in range(cfg.n_layers):
        q = signed4(x, p[f"L{l}.q"]).view(B, T, H, dh).transpose(1, 2)
        k = signed4(x, p[f"L{l}.k"]).view(B, T, H, dh).transpose(1, 2)
        v = signed4(x, p[f"L{l}.v"]).view(B, T, H, dh).transpose(1, 2)
        mu = p[f"L{l}.mu"][None, :, None, None]
        bump = F.softplus(u[:, None] - mu) + F.softplus(mu - u[:, None])
        alpha = content_score(q, k) - F.softplus(p[f"L{l}.lam"])[None, :, None, None] * bump
        a = torch.softmax(alpha.masked_fill(~mask, -torch.inf), -1)
        o = (a @ v).transpose(1, 2).reshape(B, T, d)
        x = center(x + signed4(o, p[f"L{l}.o"]))
    logits = HEADS[cfg.head](x, p["out"])
    return (logits, x) if return_hidden else logits


# ---------------------------------------------------------------------------
# Training / evaluation
# ---------------------------------------------------------------------------
def train(cfg, data, *, steps, batch, lr, device, dtype, seed, log_every=0, answer_weight=8.0, init_scale=2.0):
    torch.manual_seed(seed)
    p = init_params(cfg, seed, init_scale)
    for k in p:
        if isinstance(p[k], list):
            p[k] = [t.to(device, dtype).requires_grad_(True) for t in p[k]]
        else:
            p[k] = p[k].to(device, dtype).requires_grad_(True)
    opt = torch.optim.Adam(flat_params(p), lr=lr)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=steps, pct_start=0.1)
    tok, taus, answers = data
    is_answer = np.zeros(len(tok), bool)
    is_answer[answers] = True
    rng = np.random.default_rng(seed)
    T = cfg.n_ctx
    hist = []
    t0 = time.perf_counter()
    for step in range(1, steps + 1):
        bt, bta, by, ba = random_windows(rng, tok, taus, T, batch, is_answer)
        bt, by = torch.tensor(bt, device=device), torch.tensor(by, device=device)
        bta = torch.tensor(bta, device=device, dtype=dtype)
        wgt = 1.0 + (answer_weight - 1.0) * torch.tensor(ba, device=device, dtype=dtype)
        logits = forward(p, cfg, bt, bta)
        nll = F.cross_entropy(logits.reshape(-1, V), by.reshape(-1), reduction="none")
        loss = (nll * wgt.reshape(-1)).sum() / wgt.sum()
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(flat_params(p), 1.0)
        opt.step()
        sched.step()
        if log_every and (step % log_every == 0 or step == 1):
            hist.append({"step": step, "loss": float(loss.detach())})
            print(f"  [{cfg.head}] step {step:5d} loss {float(loss.detach()):.4f}", flush=True)
    if device.type == "cuda":
        torch.cuda.synchronize()
    wall = time.perf_counter() - t0
    return p, {"steps": steps, "batch": batch, "wall_sec": wall, "windows_per_sec": steps * batch / wall,
               "tokens_per_sec": steps * batch * T / wall, "history": hist}


@torch.no_grad()
def evaluate(p, cfg, windows, device, dtype, *, last_only):
    tok, taus, y = windows
    out_nll, out_acc, logits_all = [], [], []
    for s in range(0, len(tok), 128):
        bt = torch.tensor(tok[s:s + 128], device=device)
        bta = torch.tensor(taus[s:s + 128], device=device, dtype=dtype)
        by = torch.tensor(y[s:s + 128], device=device)
        lg = forward(p, cfg, bt, bta)
        if last_only:
            lg = lg[:, -1]
        logits_all.append(lg.double().cpu())
        out_nll.append(F.cross_entropy(lg.reshape(-1, V), by.reshape(-1), reduction="none").double().cpu())
        out_acc.append((lg.argmax(-1) == by).reshape(-1).double().cpu())
    return {"nll_nats": float(torch.cat(out_nll).mean()), "accuracy": float(torch.cat(out_acc).mean()),
            "n": int(len(tok))}, torch.cat(logits_all)


# ---------------------------------------------------------------------------
# Random-linear-target expressivity ablation (CA-CLAUDE-3)
# ---------------------------------------------------------------------------
def linear_target_ablation(dims, steps, seed=7):
    res = {}
    g = torch.Generator().manual_seed(seed)
    for d in dims:
        A = torch.randn(16, d, generator=g, dtype=torch.float64) / math.sqrt(d)
        Htr = torch.randn(4096, d, generator=g, dtype=torch.float64)
        Hte = torch.randn(1024, d, generator=g, dtype=torch.float64)
        tgt = lambda H: torch.log_softmax(3.0 * H @ A.T, 1)
        row = {}
        for kind in ("tropical2", "signed4", "linear"):
            gg = torch.Generator().manual_seed(0)
            P = [t.double().requires_grad_(True) for t in init_head(kind, 16, d, gg, 0.45)]
            opt = torch.optim.Adam(P, lr=0.03)
            for _ in range(steps):
                opt.zero_grad()
                F.kl_div(torch.log_softmax(HEADS[kind](Htr, P), 1), tgt(Htr), log_target=True, reduction="batchmean").backward()
                opt.step()
            with torch.no_grad():
                lg = HEADS[kind](Hte, P)
                kl = F.kl_div(torch.log_softmax(lg, 1), tgt(Hte), log_target=True, reduction="batchmean")
                agree = (lg.argmax(1) == tgt(Hte).argmax(1)).double().mean()
                J = torch.autograd.functional.jacobian(lambda z: HEADS[kind](z, [t.detach() for t in P]), Hte[:1])
            row[kind] = {"heldout_KL_nats": float(kl), "top1_agreement": float(agree),
                         "frac_negative_jacobian_entries": float((J < 0).double().mean())}
        res[f"d{d}"] = row
    return res


# ---------------------------------------------------------------------------
# Pure-EML DAG compiler (Python mirror of eml-core-rs EmlBuilder) and certifier
# ---------------------------------------------------------------------------
class EmlDag:
    """Hash-consed DAG whose every internal node is eml(l, r) = exp(l) - ln(r).

    Node ids: 0 is the leaf 1; Var(i) leaves and Eml gates follow in creation (topological) order.
    Constants e, 0, 2, ln 2, e^-1 and exp(-e^e) are built from 1 exactly as EmlBuilder::new does.
    """

    def __init__(self):
        self.kind, self.a, self.b = [], [], []
        self.memo = {}
        self.one = self._intern(("1",))
        e = self.eml(self.one, self.one)
        exp_e = self.eml(e, self.one)
        self.zero = self.eml(self.one, exp_e)
        em1 = self.eml(self.one, e)
        em2 = self.eml(self._ln_raw(em1), e)
        two = self.eml(self.one, self.eml(em2, self.one))
        self.ln_two = self._ln_raw(two)
        self.inv_e = self.eml(self.neg(self.one), self.one)
        self.anchor_c = self.eml(self.neg(exp_e), self.one)
        self._ints = {1: self.one}

    def _intern(self, key):
        if key in self.memo:
            return self.memo[key]
        i = len(self.kind)
        self.memo[key] = i
        self.kind.append(key[0])
        self.a.append(key[1] if len(key) > 1 else -1)
        self.b.append(key[2] if len(key) > 2 else -1)
        return i

    def var(self, i):
        return self._intern(("v", i))

    def eml(self, l, r):
        return self._intern(("e", l, r))

    def _ln_raw(self, p):
        return self.eml(self.one, self.eml(self.eml(self.one, p), self.one))

    exp = lambda self, x: self.eml(x, self.one)
    ln_pos = _ln_raw

    def one_minus(self, x):
        return self.eml(self.zero, self.exp(x))

    def neg(self, x):
        opx = self.eml(self.ln_two, self.exp(self.one_minus(x)))
        return self.one_minus(opx)

    def sub_pos(self, p, y):
        return self.eml(self.ln_pos(p), self.exp(y))

    def add(self, u, v):
        if u == self.zero:
            return v
        if v == self.zero:
            return u
        pu = self.ln_pos(self.eml(u, self.anchor_c))
        return self.sub_pos(pu, self.sub_pos(self.sub_pos(pu, u), v))

    def sub(self, u, v):
        return u if v == self.zero else self.add(u, self.neg(v))

    def softplus(self, x):
        return self.ln_pos(self.eml(x, self.inv_e))

    def lse2(self, a, b):
        return self.add(a, self.softplus(self.sub(b, a)))

    def lse(self, xs):
        cur = list(xs)
        while len(cur) > 1:
            cur = [self.lse2(cur[i], cur[i + 1]) if i + 1 < len(cur) else cur[i] for i in range(0, len(cur), 2)]
        return cur[0]

    def log_mul_pos(self, p, q):
        return self.exp(self.add(self.ln_pos(p), self.ln_pos(q)))

    def integer(self, n):
        if n not in self._ints:
            self._ints[n] = self.add(self.integer(n - 1), self.one)
        return self._ints[n]

    # --- model blocks -----------------------------------------------------
    def signed4(self, x, W):
        A, B, C, D, b = W
        out = []
        for v in range(len(b)):
            pos = self.lse([self.add(xj, A[v][j]) for j, xj in enumerate(x)] + [self.add(self.neg(xj), B[v][j]) for j, xj in enumerate(x)])
            neg = self.lse([self.add(xj, C[v][j]) for j, xj in enumerate(x)] + [self.add(self.neg(xj), D[v][j]) for j, xj in enumerate(x)])
            out.append(self.add(self.sub(pos, neg), b[v]))
        return out

    def tropical2(self, x, W):
        A, B, b = W
        return [self.add(self.sub(self.lse([self.add(xj, A[v][j]) for j, xj in enumerate(x)]),
                                  self.lse([self.add(self.neg(xj), B[v][j]) for j, xj in enumerate(x)])), b[v])
                for v in range(len(b))]

    def signed_mix(self, alphas, vals):
        """sum_m softmax(alpha)_m * v_m via the softplus split v = P - Q, in log space."""
        lz = self.lse(alphas)
        lp = [self.ln_pos(self.softplus(v)) for v in vals]
        lq = [self.ln_pos(self.softplus(self.neg(v))) for v in vals]
        pm = self.exp(self.sub(self.lse([self.add(a, l) for a, l in zip(alphas, lp)]), lz))
        qm = self.exp(self.sub(self.lse([self.add(a, l) for a, l in zip(alphas, lq)]), lz))
        return self.sub(pm, qm)

    def center(self, x):
        lnd = self.ln_pos(self.integer(len(x)))
        pm = self.exp(self.sub(self.lse([self.ln_pos(self.softplus(v)) for v in x]), lnd))
        qm = self.exp(self.sub(self.lse([self.ln_pos(self.softplus(self.neg(v))) for v in x]), lnd))
        mean = self.sub(pm, qm)
        return [self.sub(v, mean) for v in x]

    def content(self, q, k):
        a = [self.add(qc, kc) for qc, kc in zip(q, k)]
        b = [self.sub(qc, kc) for qc, kc in zip(q, k)]
        return self.sub(self.lse(a + [self.neg(t) for t in a]), self.lse(b + [self.neg(t) for t in b]))

    # --- evaluation -------------------------------------------------------
    def levels(self):
        lvl = np.zeros(len(self.kind), np.int64)
        for i, k in enumerate(self.kind):
            if k == "e":
                lvl[i] = 1 + max(lvl[self.a[i]], lvl[self.b[i]])
        return lvl

    def evaluate(self, var_values, roots):
        """Levelized pure-EML interpreter: each gate is exp(l) - log(r); returns (roots, Gate-0 stats).

        var_values: (B, n_vars) float64. Only np.exp, np.log and a subtraction are applied to node values.
        """
        n = len(self.kind)
        Bn = var_values.shape[0]
        val = np.empty((n, Bn))
        kinds = np.array(self.kind)
        a, b = np.array(self.a), np.array(self.b)
        val[kinds == "1"] = 1.0
        vi = np.where(kinds == "v")[0]
        val[vi] = var_values[:, a[vi]].T
        lvl = self.levels()
        min_ln, max_exp, poles = np.inf, -np.inf, 0
        for L in range(1, int(lvl.max()) + 1):
            g = np.where(lvl == L)[0]
            lv, rv = val[a[g]], val[b[g]]
            min_ln = min(min_ln, float(rv.min()))
            max_exp = max(max_exp, float(lv.max()))
            poles += int(np.sum(~(rv > 0)) + np.sum(~np.isfinite(lv)))
            with np.errstate(all="ignore"):
                val[g] = np.exp(lv) - np.log(rv)
        return val[roots].T, {"gates": int(np.sum(kinds == "e")), "wavefront_depth": int(lvl.max()),
                              "min_ln_arg": min_ln, "max_exp_arg": max_exp, "gate0_pole_violations": poles,
                              "multiplications": 0}

    def tree_size(self, root):
        memo = {}
        order = self._topo(root)
        for i in order:
            memo[i] = 1 if self.kind[i] != "e" else 1 + memo[self.a[i]] + memo[self.b[i]]
        return memo[root]

    def _topo(self, root):
        seen, order, stack = set(), [], [(root, False)]
        while stack:
            i, done = stack.pop()
            if done:
                order.append(i)
                continue
            if i in seen:
                continue
            seen.add(i)
            stack.append((i, True))
            if self.kind[i] == "e":
                stack.extend([(self.b[i], False), (self.a[i], False)])
        return order

    def prefix_bytes(self, root):
        """TreeN prefix serialization (eml/tree_n.py wire format): 255 = Eml, 0 = One, 1..3 / 254+varint = Var."""
        out = bytearray()
        stack = [root]
        while stack:
            i = stack.pop()
            k = self.kind[i]
            if k == "e":
                out.append(255)
                stack.extend((self.b[i], self.a[i]))
            elif k == "1":
                out.append(0)
            else:
                v = self.a[i]
                if v < 3:
                    out.append(v + 1)
                else:
                    out.append(254)
                    while v >= 128:
                        out.append(128 | (v & 127))
                        v >>= 7
                    out.append(v)
        return bytes(out)


class VarPool:
    """Maps real-valued inputs (weights, embeddings, lags) to DAG variables."""

    def __init__(self, dag):
        self.dag, self.values = dag, []

    def __call__(self, x: float):
        self.values.append(float(x))
        return self.dag.var(len(self.values) - 1)

    def tensor(self, t):
        a = t.detach().double().cpu().numpy()
        if a.ndim == 0:
            return self(a)
        return [self.tensor(torch.tensor(r)) for r in a] if a.ndim > 1 else [self(v) for v in a]


def compile_full_model(p, cfg, tok_row, tau_row):
    """Whole forward pass (all layers, last position logits) as one pure-EML DAG."""
    dag = EmlDag()
    pool = VarPool(dag)
    T, d, H = cfg.n_ctx, cfg.d_model, cfg.n_heads
    dh = d // H
    prev = [V] + [int(t) for t in tok_row[:-1]]
    x = [[dag.add(a, b) for a, b in zip(pool.tensor(p["emb"][int(t)]), pool.tensor(p["emb_prev"][pv]))]
         for t, pv in zip(tok_row, prev)]
    taus = [float(t) for t in tau_row]
    lnlag = [[dag.ln_pos(pool(taus[i + 1] - taus[j])) for j in range(i + 1)] for i in range(T)]
    u = []
    for i in range(T):
        z = dag.lse(lnlag[i])
        lnk = dag.ln_pos(dag.integer(i + 1))
        u.append([dag.add(dag.sub(l, z), lnk) for l in lnlag[i]])
    for l in range(cfg.n_layers):
        W = {nm: [pool.tensor(t) for t in p[f"L{l}.{nm}"]] for nm in ("q", "k", "v", "o")}
        lam = pool.tensor(p[f"L{l}.lam"])
        mu = pool.tensor(p[f"L{l}.mu"])
        Q = [dag.signed4(xi, W["q"]) for xi in x]
        K = [dag.signed4(xi, W["k"]) for xi in x]
        Vv = [dag.signed4(xi, W["v"]) for xi in x]
        newx = []
        for i in range(T):
            o = []
            for h in range(H):
                sl = slice(h * dh, (h + 1) * dh)
                rate = dag.softplus(lam[h])
                alphas = []
                for j in range(i + 1):
                    bump = dag.add(dag.softplus(dag.sub(u[i][j], mu[h])), dag.softplus(dag.sub(mu[h], u[i][j])))
                    alphas.append(dag.sub(dag.content(Q[i][sl], K[j][sl]), dag.log_mul_pos(rate, bump)))
                o.extend(dag.signed_mix(alphas, [Vv[j][c] for j in range(i + 1)]) for c in range(sl.start, sl.stop))
            proj = dag.signed4(o, W["o"])
            newx.append(dag.center([dag.add(xc, pc) for xc, pc in zip(x[i], proj)]))
        x = newx
    Wout = [pool.tensor(t) for t in p["out"]]
    head = dag.signed4 if cfg.head == "signed4" else dag.tropical2
    roots = head(x[-1], Wout)
    return dag, roots, np.array(pool.values)


def compile_head(p, cfg, h_rows):
    """Trained output head on real final hidden states (one DAG, hidden state as variables)."""
    dag = EmlDag()
    nv = cfg.d_model
    hv = [dag.var(j) for j in range(nv)]
    pool_vals = []

    def wvar(x):
        pool_vals.append(float(x))
        return dag.var(nv + len(pool_vals) - 1)
    Wout = [[[wvar(v) for v in r] for r in t.detach().double().cpu().numpy()] if t.dim() == 2
            else [wvar(v) for v in t.detach().double().cpu().numpy()] for t in p["out"]]
    roots = (dag.signed4 if cfg.head == "signed4" else dag.tropical2)(hv, Wout)
    vals = np.concatenate([h_rows, np.repeat(np.array(pool_vals)[None], len(h_rows), 0)], 1)
    return dag, roots, vals


def certify(args, p_trained, cfg, val_windows, device):
    rep = {}
    # (1) Whole tiny model, random weights, every block (lag normalization, content attention, mixing,
    #     residual, centering, 4-way head).
    tiny = Cfg(d_model=4, n_heads=2, n_layers=2, n_ctx=5, head="signed4")
    pt = init_params(tiny, 99)
    rng = np.random.default_rng(5)
    tok = rng.integers(0, V, size=(3, tiny.n_ctx))
    taus = np.cumsum(rng.uniform(0.2, 1.6, size=(3, tiny.n_ctx + 1)), 1)
    pt64 = {k: ([t.double() for t in v] if isinstance(v, list) else v.double()) for k, v in pt.items()}
    ref = forward(pt64, tiny, torch.tensor(tok), torch.tensor(taus, dtype=torch.float64))[:, -1].numpy()
    errs, stats = [], None
    t0 = time.perf_counter()
    for r in range(len(tok)):
        dag, roots, vals = compile_full_model(pt64, tiny, tok[r], taus[r])
        out, stats = dag.evaluate(vals[None], roots)
        errs.append(float(np.max(np.abs(out[0] - ref[r]))))
    rep["full_tiny_model"] = {"config": asdict(tiny), "rows": len(tok), "max_abs_err_vs_torch_fp64": max(errs),
                              "compile_eval_sec": time.perf_counter() - t0, **stats}
    # (2) Trained checkpoint: output head on real final hidden states of held-out answer windows
    p64 = {k: ([t.detach().double().cpu() for t in v] if isinstance(v, list) else v.detach().double().cpu())
           for k, v in p_trained.items()}
    if cfg.head in ("signed4", "tropical2"):
        tk, ta, _ = val_windows
        n = min(64, len(tk))
        lg, hid = forward(p64, cfg, torch.tensor(tk[:n]), torch.tensor(ta[:n], dtype=torch.float64), return_hidden=True)
        dag, roots, vals = compile_head(p64, cfg, hid[:, -1].numpy())
        out, st = dag.evaluate(vals, roots)
        rep["trained_head_on_heldout_hidden_states"] = {"rows": n, "max_abs_err_vs_torch_fp64": float(np.max(np.abs(out - lg[:, -1].numpy()))), **st}
    # (3) Cross-check the levelized interpreter against the native Rust NodeN::Eml engine on TreeN
    #     prefix bytes (slices small enough to unfold): lag normalization, content score, one head logit.
    if emlrs is not None:
        dag = EmlDag()
        lags = [dag.var(i) for i in range(4)]
        ll = [dag.ln_pos(x) for x in lags]
        z = dag.lse(ll)
        u_roots = [dag.add(dag.sub(l, z), dag.ln_pos(dag.integer(4))) for l in ll]
        q, k = [dag.var(4), dag.var(5)], [dag.var(6), dag.var(7)]
        c_root = dag.content(q, k)
        h = [dag.var(8), dag.var(9)]
        W = [[[dag.var(10 + 2 * m + j) for j in range(2)]] for m in range(4)] + [[dag.var(18)]]
        s_root = dag.signed4(h, W)[0]
        roots = u_roots + [c_root, s_root]
        rng = np.random.default_rng(1)
        X = np.concatenate([rng.uniform(0.2, 3.0, (8, 4)), rng.normal(0, 1, (8, 15))], 1)
        mine, st = dag.evaluate(X, roots)
        trees = [dag.prefix_bytes(r) for r in roots]
        native = emlrs.eval_dagn_batch(trees, X.astype(np.complex128), backend="auto")
        lagsT = torch.tensor(X[:, :4])
        tu = torch.log(lagsT) - torch.logsumexp(torch.log(lagsT), 1, keepdim=True) + math.log(4)
        tc = content_score(torch.tensor(X[:, 4:6])[:, None, :], torch.tensor(X[:, 6:8])[:, None, :])[:, 0, 0]
        Wt = [torch.tensor(X[:, 10 + 2 * m:12 + 2 * m])[:, None, :] for m in range(4)]
        hh = torch.tensor(X[:, 8:10])[:, None, :]
        ts_ = (torch.logsumexp(torch.cat([hh + Wt[0], -hh + Wt[1]], -1), -1)
               - torch.logsumexp(torch.cat([hh + Wt[2], -hh + Wt[3]], -1), -1))[:, 0] + torch.tensor(X[:, 18])
        tref = torch.cat([tu, tc[:, None], ts_[:, None]], 1).numpy()
        enc = emlrs.dagn_godel_encode(trees, num_vars=19)
        rep["native_eval_dagn_batch_slices"] = {
            "slices": ["normalized_log_lag_K4 (4 roots)", "content_score_dh2", "signed4_logit_din2"],
            "prefix_tree_bytes": [len(t) for t in trees],
            "max_abs_err_native_vs_torch": float(np.max(np.abs(native - tref))),
            "max_imag_native": float(np.max(np.abs(native.imag))),
            "max_abs_err_interpreter_vs_native": float(np.max(np.abs(mine - native.real))),
            "dagn_godel_hex_prefix": format(enc, "x")[:48], "gates_hash_consed": st["gates"],
        }
    worst = max(v["max_abs_err_vs_torch_fp64"] if "max_abs_err_vs_torch_fp64" in v else v.get("max_abs_err_native_vs_torch", 0)
                for v in rep.values())
    rep["pass_threshold"] = 1e-11
    rep["passed"] = bool(worst < 1e-11 and all(v.get("gate0_pole_violations", 0) == 0 for v in rep.values() if isinstance(v, dict)))
    rep["worst_abs_err"] = worst
    return rep


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
SCALES = {
    "local": dict(cfg=Cfg(16, 2, 2, 16), kmin=2, kmax=3, k_distract=4, episodes=6000, steps=3000, batch=64,
                  lr=6e-3, ablation_steps=900, ablation_dims=(8, 32, 64, 128), lin_steps=600),
    "runpod": dict(cfg=Cfg(128, 4, 2, 32), kmin=2, kmax=6, k_distract=7, episodes=60000, steps=12000, batch=128,
                   lr=2.5e-3, ablation_steps=4000, ablation_dims=(8, 32, 64, 128, 256), lin_steps=1500),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", default="auto", choices=["auto", "cpu", "cuda"])
    ap.add_argument("--scale", default="local", choices=list(SCALES))
    ap.add_argument("--seed", type=int, default=20261213)
    ap.add_argument("--out", default=str(REPO / "experiments" / "exp1_continuous_eml_lm_v2_summary.json"))
    args = ap.parse_args()
    S = SCALES[args.scale]
    dev = torch.device("cuda" if (args.device == "cuda" or (args.device == "auto" and torch.cuda.is_available())) else "cpu")
    dtype = torch.float32          # training/eval dtype; certification recomputes the torch reference in fp64
    torch.set_num_threads(max(1, torch.get_num_threads()))
    cfg0: Cfg = S["cfg"]
    T = cfg0.n_ctx
    print(f"[v2] device={dev} dtype={dtype} scale={args.scale} cfg={asdict(cfg0)}", flush=True)

    rng = np.random.default_rng(args.seed)
    train_tok, train_tau, train_ans = make_stream(rng, S["episodes"], S["kmin"], S["kmax"], NAMES_TRAIN, sigma=0.18)
    vr = lambda seed: np.random.default_rng(seed)
    E = max(800, S["episodes"] // 8)
    splits = {
        "iid_val": make_stream(vr(1), E, S["kmin"], S["kmax"], NAMES_TRAIN, sigma=0.30),
        "heldout_name_digit_pairs": make_stream(vr(2), E, S["kmin"], S["kmax"], NAMES_TRAIN, sigma=0.30,
                                                allow_heldout=True, force_heldout_query=True),
        f"more_distractors_k{S['k_distract']}": make_stream(vr(3), E, S["k_distract"], S["k_distract"], NAMES_TRAIN, sigma=0.30),
        "unseen_names_j_k": make_stream(vr(4), E, S["kmin"], S["kmax"], NAMES_ALL, sigma=0.30),
        "time_dilation_3x": make_stream(vr(1), E, S["kmin"], S["kmax"], NAMES_TRAIN, sigma=0.30, dilation=3.0),
        "time_compression_1/3x": make_stream(vr(1), E, S["kmin"], S["kmax"], NAMES_TRAIN, sigma=0.30, dilation=1 / 3),
        "equal_dt_0.7": make_stream(vr(1), E, S["kmin"], S["kmax"], NAMES_TRAIN, sigma=0.30, equal_dt=0.7),
    }
    ng = NGram(train_tok, nmax=T)
    win = {k: answer_windows(*v, T) for k, v in splits.items()}
    allpos = {k: random_windows(np.random.default_rng(9), v[0], v[1], T, 2000) for k, v in splits.items() if k == "iid_val"}

    results = {"heads": {}}
    for head in ("signed4", "tropical2", "linear"):
        cfg = Cfg(cfg0.d_model, cfg0.n_heads, cfg0.n_layers, T, head)
        print(f"[train] head={head}", flush=True)
        p, tr = train(cfg, (train_tok, train_tau, train_ans), steps=S["steps"], batch=S["batch"], lr=S["lr"], device=dev,
                      dtype=dtype, seed=args.seed, log_every=max(1, S["steps"] // 5))
        row = {"training": tr, "answer_slot": {}, "all_positions_iid": None}
        logits_ref = None
        for name, w in win.items():
            m, lg = evaluate(p, cfg, w, dev, dtype, last_only=True)
            m["ngram_lookup_accuracy"] = ng.accuracy(w[0], w[2])
            if name == "iid_val":
                logits_ref = lg
            if name in ("time_dilation_3x", "time_compression_1/3x") and logits_ref is not None:
                m["max_abs_logit_change_vs_iid"] = float((lg - logits_ref).abs().max())
            row["answer_slot"][name] = m
            print(f"   {name:28s} acc {m['accuracy']:.4f} nll {m['nll_nats']:.4f} | n-gram {m['ngram_lookup_accuracy']:.4f}", flush=True)
        m, _ = evaluate(p, cfg, allpos["iid_val"], dev, dtype, last_only=False)
        tk, _, ty = allpos["iid_val"]
        m["ngram_lookup_accuracy"] = float(np.mean([ng.predict(tk[r, :c + 1]) == ty[r, c] for r in range(len(tk)) for c in range(T)]))
        row["all_positions_iid"] = m
        results["heads"][head] = row
        if head == "signed4":
            p_main, cfg_main = p, cfg

    print("[ablation] random linear target", flush=True)
    lin = linear_target_ablation(S["ablation_dims"], S["lin_steps"])
    print("[certify] pure-EML DAG", flush=True)
    cert = certify(args, p_main, cfg_main, win["iid_val"], dev)
    print(json.dumps(cert, indent=1), flush=True)

    sig = results["heads"]["signed4"]["answer_slot"]
    summary = {
        "experiment": "exp1_continuous_eml_lm_v2",
        "title": "Compositional time-scale-invariant multiplication-free continuous EML-LM (Round-2 fix of CA-CLAUDE-2..5)",
        "epistemic_grade": "EMPIRICAL_BENCHMARK (training/eval) + BOUNDED_FINITE_CHECK (pure-EML DAG equivalence on stated rows)",
        "args": vars(args), "device": str(dev), "dtype": str(dtype), "config": asdict(cfg0),
        "corpus": {"vocab": "".join(VOCAB), "format": "binding episodes like 'c8;a3;f1;?c8;' (answer = digit bound to the queried name)",
                   "train_episodes": S["episodes"], "bindings_per_episode": [S["kmin"], S["kmax"]],
                   "train_names": "".join(NAMES_TRAIN), "heldout_pairs_rule": "(name_index + digit) % 7 == 3 never in training",
                   "train_tokens": int(len(train_tok)), "eval_answer_windows": {k: int(len(v[0])) for k, v in win.items()},
                   "chance_answer_accuracy": 0.1},
        "results": results,
        "random_linear_target_ablation": lin,
        "pure_eml_certification": cert,
        "headline": {
            "signed4_iid_answer_acc": sig["iid_val"]["accuracy"],
            "signed4_heldout_pairs_answer_acc": sig["heldout_name_digit_pairs"]["accuracy"],
            "ngram_iid_answer_acc": sig["iid_val"]["ngram_lookup_accuracy"],
            "time_dilation_acc_drop": sig["iid_val"]["accuracy"] - sig["time_dilation_3x"]["accuracy"],
            "time_compression_acc_drop": sig["iid_val"]["accuracy"] - sig["time_compression_1/3x"]["accuracy"],
            "certification_passed": cert["passed"],
        },
    }
    Path(args.out).write_text(json.dumps(summary, indent=1) + "\n")
    print(f"[saved] {args.out}")
    print(json.dumps(summary["headline"], indent=1))


if __name__ == "__main__":
    main()
