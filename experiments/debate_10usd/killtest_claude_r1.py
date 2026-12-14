#!/usr/bin/env python3
"""Round-1 adversarial kill-tests (agent claude-1) against Exp 1, the continuous causal EML-LM.

Targets:
  experiments/run_exp1_continuous_eml_lm.py and its summary JSON,
  eml-core-rs/src/continuous_train.rs (pure-EML autodiff and the causal LM DAG),
  lean/EML/ContinuousModels.lean.

The script is read-only on the targets. It retrains Exp 1 with its own functions and seeds,
then runs three attacks plus an equivalence check:
  A0  A float64 torch closed form of the same model reproduces the 15,380-gate DAG.
  A1  Periodic memorization vs compositional generalization (variable swap, time dilation,
      equal-time bag-of-tokens, 4-gram lookup baseline).
  A2  Expressivity of the tropical LSE head (logit shift invariance, monotone Jacobian,
      linear-target fit, softmax participation at d_model = 8..128).
  A3  Throughput and gradient accuracy of continuous_eval_and_grad against torch autograd,
      and the $10 projection.

Usage:  .venv/bin/python experiments/debate_10usd/killtest_claude_r1.py
Prints a JSON result block on stdout (no files written).
"""
from __future__ import annotations

import importlib.util
import json
import math
import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import torch

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "eml-core-rs"))
import eml_core_rs as emlrs  # noqa: E402

spec = importlib.util.spec_from_file_location("exp1", REPO / "experiments" / "run_exp1_continuous_eml_lm.py")
exp1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exp1)

torch.set_default_dtype(torch.float64)
N_CTX, D, V = exp1.N_CTX, exp1.D_MODEL, exp1.VOCAB


# ---------------------------------------------------------------------------
# Retrain Exp 1 exactly (same splits, seeds, optimizer) and keep the parameters
# ---------------------------------------------------------------------------
def train_exp1():
    tr = exp1.build_continuous_equation_split(n_streams=28, stream_len=46, jitter_sigma=0.18, seed=101)
    va = exp1.build_continuous_equation_split(n_streams=12, stream_len=46, jitter_sigma=0.30, seed=202)
    rng = np.random.default_rng(20261213)
    lam_q = np.array([0.45])
    lam_sym = rng.normal(0.0, 0.25, size=(V,))
    emb = rng.normal(0.0, 1.15, size=(V, D))
    head = rng.normal(0.0, 0.45, size=(V, 2 * D + 1))
    head[:, 2 * D] = 0.0
    params = [lam_q, lam_sym, emb, head]
    m = [np.zeros_like(p) for p in params]
    v = [np.zeros_like(p) for p in params]
    n_steps, bs, lr0, lr1 = 520, 48, 0.095, 0.004
    for step in range(1, n_steps + 1):
        idx = rng.integers(0, len(tr[2]), size=bs)
        bt, bd, by = tr[0][idx], tr[1][idx], tr[2][idx]
        x = exp1.pack_circuit_inputs(bt, bd, *params)
        _, g = emlrs.continuous_eval_and_grad(x, exp1.make_nll_seeds(by), model="causal_lm", p0=N_CTX, p1=D, p2=V)
        grads = exp1.unpack_param_grads(g, bt)
        lr = lr1 + (lr0 - lr1) * 0.5 * (1 + math.cos(math.pi * (step - 1) / n_steps))
        for i, (p, gg) in enumerate(zip(params, grads)):
            m[i] = 0.9 * m[i] + 0.1 * gg
            v[i] = 0.999 * v[i] + 0.001 * gg * gg
            p -= lr * (m[i] / (1 - 0.9 ** step)) / (np.sqrt(v[i] / (1 - 0.999 ** step)) + 1e-8)
        np.clip(lam_q, -4, 4, out=lam_q)
        np.clip(lam_sym, -4, 4, out=lam_sym)
        np.clip(emb, -9.5, 9.5, out=emb)
        np.clip(head, -9.5, 9.5, out=head)
    return params, tr, va


def ev(params, tok, dt, y):
    return exp1.evaluate_dataset(tok, dt, y, *params)


# ---------------------------------------------------------------------------
# A0: closed-form torch reference of the same model
# ---------------------------------------------------------------------------
def torch_model(lam_q, lam_sym, emb, head, tok, dt):
    """Same function as build_continuous_causal_lm_dag, written with ordinary arithmetic."""
    sp = torch.nn.functional.softplus
    rate = sp(lam_q)
    lam_m = lam_sym[tok]                                  # (B, n_ctx)
    alpha = -(rate * sp(dt) + torch.logaddexp(lam_q.expand_as(lam_m), lam_m))
    a = torch.softmax(alpha, dim=1)                       # (B, n_ctx)
    h = torch.einsum("bm,bmd->bd", a, emb[tok])           # P(e) - Q(e) = e exactly
    d = emb.shape[1]
    wp, wn, bias = head[:, :d], head[:, d:2 * d], head[:, 2 * d]
    logits = (torch.logsumexp(h[:, None, :] + wp[None], dim=2)
              - torch.logsumexp(-h[:, None, :] + wn[None], dim=2) + bias[None])
    return logits, torch.logsumexp(logits, dim=1)


def to_t(*arrs, grad=False):
    return [torch.tensor(a, requires_grad=grad) for a in arrs]


def a0_equivalence(params, va):
    tok, dt, y = va
    x = exp1.pack_circuit_inputs(tok, dt, *params)
    out, _ = emlrs.continuous_eval_and_grad(x, np.zeros((len(y), V + 1)), model="causal_lm", p0=N_CTX, p1=D, p2=V)
    lq, ls, em, hd = to_t(*params)
    lg, lz = torch_model(lq, ls, em, hd, torch.tensor(tok), torch.tensor(dt))
    ref = torch.cat([lg, lz[:, None]], 1).numpy()
    return {"max_abs_diff_eml_dag_vs_torch_closed_form": float(np.max(np.abs(out - ref))),
            "rows": int(len(y)),
            "note": "The 15,380-gate DAG computes softmax(time-decay) attention over 4 embeddings plus the LSE head; "
                    "attention logits depend only on (dt_m, lam_sym[token_m]) and a single global lam_q: there is no query-key content term."}


# ---------------------------------------------------------------------------
# A1: memorization probes
# ---------------------------------------------------------------------------
def build_split(cycle, *, n_streams, stream_len, jitter_sigma, seed, dilation=1.0, equal_dt=None):
    rng = np.random.default_rng(seed)
    L = len(cycle)
    toks, dts, ys = [], [], []
    for s in range(n_streams):
        off = (s * 7 + int(rng.integers(0, L))) % L
        ch = [cycle[(off + k) % L] for k in range(stream_len)]
        ids = [exp1.STOI[c] for c in ch]
        taus = np.empty(stream_len)
        taus[0] = rng.uniform(0, 2)
        for k in range(1, stream_len):
            step = equal_dt if equal_dt is not None else exp1.sample_inter_arrival(ch[k - 1], rng, jitter_sigma)
            taus[k] = taus[k - 1] + dilation * step
        for t in range(N_CTX, stream_len):
            toks.append(ids[t - N_CTX:t])
            dts.append([taus[t] - taus[t - N_CTX + m] for m in range(N_CTX)])
            ys.append(ids[t])
    return np.array(toks), np.array(dts), np.array(ys)


def ngram_table(cycle):
    tab = defaultdict(Counter)
    L = len(cycle)
    for i in range(L):
        tab[tuple(cycle[(i + k) % L] for k in range(N_CTX))][cycle[(i + N_CTX) % L]] += 1
    return tab


def ngram_acc(tab, tok, y):
    hit = 0
    for t, yy in zip(tok, y):
        key = tuple(exp1.ITOS[int(i)] for i in t)
        if key in tab and tab[key].most_common(1)[0][0] == exp1.ITOS[int(yy)]:
            hit += 1
    return hit / len(y)


def a1_memorization(params, tr):
    cyc = exp1.CORPUS_CYCLE
    swap = cyc.translate(str.maketrans({"x": "z", "y": "t", "z": "x", "t": "y"}))   # eml(z,t)=e(z)-l(t)+0;1-y=x;
    tab = ngram_table(cyc)
    unique_ctx = sum(1 for c in tab.values() if len(c) == 1)
    bags = defaultdict(set)
    L = len(cyc)
    for i in range(L):
        bags[tuple(sorted(cyc[(i + k) % L] for k in range(N_CTX)))].add(cyc[(i + N_CTX) % L])
    bag_conflicts = sum(1 for s in bags.values() if len(s) > 1)

    kw = dict(n_streams=12, stream_len=46, seed=202)
    probes = {
        "val_heldout_jitter_reproduced": build_split(cyc, jitter_sigma=0.30, **kw),
        "variable_swap_eml(z,t)=e(z)-l(t)+0;1-y=x;": build_split(swap, jitter_sigma=0.30, **kw),
        "time_dilation_3x": build_split(cyc, jitter_sigma=0.30, dilation=3.0, **kw),
        "time_compression_1/3x": build_split(cyc, jitter_sigma=0.30, dilation=1 / 3, **kw),
        "equal_dt_0.7_no_cadence_cue": build_split(cyc, jitter_sigma=0.0, equal_dt=0.7, **kw),
    }
    res = {}
    for name, (tok, dt, y) in probes.items():
        m = ev(params, tok, dt, y)
        res[name] = {"accuracy": m["accuracy"], "nll_nats": m["nll_nats"],
                     "fourgram_lookup_accuracy": ngram_acc(tab, tok, y),
                     "examples": int(len(y))}
    # Which positions of the swapped cycle fail: the variable slots are the compositional test.
    tok, dt, y = probes["variable_swap_eml(z,t)=e(z)-l(t)+0;1-y=x;"]
    x = exp1.pack_circuit_inputs(tok, dt, *params)
    out, _ = emlrs.continuous_eval_and_grad(x, np.zeros((len(y), V + 1)), model="causal_lm", p0=N_CTX, p1=D, p2=V)
    pred = out[:, :V].argmax(1)
    var_ids = {exp1.STOI[c] for c in "xyzt"}
    is_var = np.array([int(t) in var_ids for t in y])
    res["variable_swap_accuracy_on_variable_targets"] = float(np.mean(pred[is_var] == y[is_var]))
    res["variable_swap_accuracy_on_nonvariable_targets"] = float(np.mean(pred[~is_var] == y[~is_var]))
    res["variable_swap_fraction_predicting_training_variable"] = float(np.mean(
        [exp1.ITOS[int(p)] == {"z": "x", "t": "y", "x": "z", "y": "t"}[exp1.ITOS[int(t)]]
         for p, t in zip(pred[is_var], y[is_var])]))
    res["cycle_structure"] = {
        "cycle": cyc, "cycle_length": L, "distinct_4gram_contexts": len(tab),
        "contexts_with_unique_next_char": unique_ctx,
        "bag_of_tokens_contexts_with_conflicting_next_char": bag_conflicts,
        "implication": "every 4-char context of the 27-char cycle determines the next char, so a 27-row lookup table "
                       "scores 100%; train/val differ only in timestamp jitter, never in symbol content",
    }
    tok, dt, y = tr
    res["train_fourgram_lookup_accuracy"] = ngram_acc(tab, tok, y)
    return res


# ---------------------------------------------------------------------------
# A2: tropical LSE head expressivity
# ---------------------------------------------------------------------------
def lse_head(h, head, d):
    wp, wn, b = head[:, :d], head[:, d:2 * d], head[:, 2 * d]
    return (torch.logsumexp(h[:, None, :] + wp[None], 2) - torch.logsumexp(-h[:, None, :] + wn[None], 2) + b[None])


def a2_head(params):
    out = {}
    g = torch.Generator().manual_seed(7)
    # (i) shift invariance and monotone Jacobian, on the trained Exp 1 head
    head = torch.tensor(params[3])
    h = torch.randn(256, D, generator=g) * 2
    lp0 = torch.log_softmax(lse_head(h, head, D), 1)
    lp1 = torch.log_softmax(lse_head(h + 5.0, head, D), 1)
    hj = h[:1].clone().requires_grad_(True)
    J = torch.autograd.functional.jacobian(lambda z: lse_head(z, head, D)[0], hj)[:, 0, :]
    out["shift_invariance_max_logprob_change_h_plus_5"] = float((lp0 - lp1).abs().max())
    out["jacobian_min_entry"] = float(J.min())
    out["jacobian_row_sums_min_max"] = [float(J.sum(1).min()), float(J.sum(1).max())]
    out["theorem"] = ("d logit_v / d h_j = softmax_j(h+W_pos[v]) + softmax_j(-h+W_neg[v]) >= 0 and sums to 2 over j: "
                      "every logit is non-decreasing in every h_j, and h -> h + c*1 adds 2c to all logits, "
                      "so the softmax is blind to one direction of h (rank <= d_model-1) and gains are capped at 2")
    # (ii) fit a random linear map, vs an ordinary linear head; (iii) participation
    fits = {}
    for d in (8, 32, 64, 128):
        A = torch.randn(V, d, generator=g) / math.sqrt(d)
        Htr, Hte = torch.randn(4096, d, generator=g), torch.randn(1024, d, generator=g)
        tgt = lambda H: torch.log_softmax(H @ A.T * 3.0, 1)      # target distribution, ~3 nats spread
        res = {}
        for kind in ("tropical_lse_head", "linear_head"):
            torch.manual_seed(0)
            if kind == "tropical_lse_head":
                P = (torch.randn(V, 2 * d + 1) * 0.45).requires_grad_(True)
                f = lambda H: lse_head(H, P, d)
            else:
                P = (torch.randn(V, d + 1) * 0.1).requires_grad_(True)
                f = lambda H: H @ P[:, :d].T + P[:, d]
            opt = torch.optim.Adam([P], lr=0.03)
            for _ in range(800):
                opt.zero_grad()
                loss = torch.nn.functional.kl_div(torch.log_softmax(f(Htr), 1), tgt(Htr), log_target=True, reduction="batchmean")
                loss.backward()
                opt.step()
            with torch.no_grad():
                kl = torch.nn.functional.kl_div(torch.log_softmax(f(Hte), 1), tgt(Hte), log_target=True, reduction="batchmean")
                acc = (f(Hte).argmax(1) == tgt(Hte).argmax(1)).double().mean()
            res[kind] = {"heldout_KL_nats": float(kl), "heldout_top1_agreement": float(acc)}
        with torch.no_grad():
            P0 = torch.randn(V, 2 * d + 1, generator=g) * 0.45
            Hs = torch.randn(512, d, generator=g) * 2
            p = torch.softmax(Hs[:, None, :] + P0[None, :, :d], 2)
            pr = (1.0 / (p ** 2).sum(2)).mean()
            top1 = p.max(2).values.mean()
        res["init_softmax_participation_ratio_over_d"] = float(pr / d)
        res["init_top1_gradient_share"] = float(top1)
        fits[f"d_model_{d}"] = res
    out["linear_target_fit"] = fits
    return out


# ---------------------------------------------------------------------------
# A3: throughput, gradient accuracy, $10 projection
# ---------------------------------------------------------------------------
def bench(fn, reps):
    fn()
    t = time.perf_counter()
    for _ in range(reps):
        fn()
    return (time.perf_counter() - t) / reps


def a3_throughput(params, tr):
    res = {"cpu_threads": os.cpu_count(), "kernel_backend": "CPU std::thread (crate::workers(16, batch)); no GPU path in eval_and_grad_batch_pure_eml"}
    rng = np.random.default_rng(3)
    rows = {}
    for (nc, d, v, B) in [(4, 8, 16, 48), (4, 8, 16, 2048), (4, 64, 16, 512), (8, 64, 64, 256)]:
        nv = 1 + nc * (2 + d) + v * (2 * d + 1)
        x = rng.normal(0, 0.5, size=(B, nv))
        for m in range(nc):
            x[:, 1 + m * (2 + d)] = np.abs(x[:, 1 + m * (2 + d)]) + 0.2 * (nc - m)
        seeds = np.zeros((B, v + 1))
        seeds[:, v] = 1.0 / B
        seeds[np.arange(B), rng.integers(0, v, B)] -= 1.0 / B
        emlrs.continuous_eval_and_grad(x[:2], seeds[:2], model="causal_lm", p0=nc, p1=d, p2=v)  # build/cache DAG
        sec = bench(lambda: emlrs.continuous_eval_and_grad(x, seeds, model="causal_lm", p0=nc, p1=d, p2=v), 3)
        # torch closed form, same shapes, CPU
        lq = torch.tensor([0.4], requires_grad=True)
        ls = torch.randn(v, requires_grad=True)
        em = torch.randn(v, d, requires_grad=True)
        hd = torch.randn(v, 2 * d + 1, requires_grad=True)
        tok = torch.randint(0, v, (B, nc))
        dt = torch.tensor(x[:, [1 + m * (2 + d) for m in range(nc)]])
        y = torch.randint(0, v, (B,))

        def tstep():
            for p in (lq, ls, em, hd):
                p.grad = None
            lg, lz = torch_model(lq, ls, em, hd, tok, dt)
            (lz - lg[torch.arange(B), y]).mean().backward()
        tsec = bench(tstep, 10)
        gates = emlrs.continuous_causal_lm_info(n_ctx=nc, d_model=d, vocab=v)["dag_gates"]
        rows[f"n_ctx{nc}_d{d}_V{v}_B{B}"] = {
            "dag_gates": gates, "pure_eml_samples_per_s": B / sec, "torch_cpu_samples_per_s": B / tsec,
            "torch_over_pure_eml_speedup": sec / tsec,
            "pure_eml_mega_gate_evals_per_s_fwd_bwd": 2 * gates * B / sec / 1e6}
    res["throughput"] = rows

    # Gradient accuracy of signed-softplus chain rule vs torch autograd on the trained model
    gacc = {}
    for B in (48, 4096):
        idx = np.random.default_rng(11).integers(0, len(tr[2]), size=B)
        bt, bd, by = tr[0][idx], tr[1][idx], tr[2][idx]
        x = exp1.pack_circuit_inputs(bt, bd, *params)
        _, g = emlrs.continuous_eval_and_grad(x, exp1.make_nll_seeds(by), model="causal_lm", p0=N_CTX, p1=D, p2=V)
        ge = np.concatenate([a.ravel() for a in exp1.unpack_param_grads(g, bt)])
        ts = to_t(*params, grad=True)
        lg, lz = torch_model(*ts, torch.tensor(bt), torch.tensor(bd))
        (lz - lg[torch.arange(B), torch.tensor(by)]).mean().backward()
        gt = np.concatenate([t.grad.numpy().ravel() for t in ts])
        nz = np.abs(gt) > 1e-12
        rel = np.abs(ge - gt)[nz] / np.abs(gt)[nz]
        # Central finite differences on the EML forward pass arbitrate the 3 worst disagreements
        flat_e = exp1.unpack_param_grads(g, bt)
        sizes = np.cumsum([0] + [a.size for a in flat_e])

        def loss_at(ps):
            xx = exp1.pack_circuit_inputs(bt, bd, *ps)
            o, _ = emlrs.continuous_eval_and_grad(xx, np.zeros((B, V + 1)), model="causal_lm", p0=N_CTX, p1=D, p2=V)
            return float(np.mean(o[:, V] - o[np.arange(B), by]))
        arb = []
        for k in np.argsort(np.abs(ge - gt))[-3:]:
            gi = int(np.searchsorted(sizes, k, side="right") - 1)
            ix = np.unravel_index(int(k - sizes[gi]), params[gi].shape)
            pp = [q.copy() for q in params]
            pm = [q.copy() for q in params]
            pp[gi][ix] += 1e-5
            pm[gi][ix] -= 1e-5
            arb.append({"param": ["lam_q", "lam_sym", "emb", "head"][gi] + str([int(i) for i in ix]),
                        "pure_eml": float(ge[k]), "torch_autograd": float(gt[k]),
                        "central_fd_eps1e-5": (loss_at(pp) - loss_at(pm)) / 2e-5})
        gacc[f"B{B}"] = {"fd_arbiter_worst3": arb,
                         "rel_l2_error": float(np.linalg.norm(ge - gt) / np.linalg.norm(gt)),
                         "median_rel_error": float(np.median(rel)), "max_rel_error": float(rel.max()),
                         "frac_params_rel_err_gt_1e-6": float(np.mean(rel > 1e-6))}
    res["gradient_accuracy_vs_torch_autograd"] = gacc

    # Micro: adj * exp(lv) via exp(ln_softplus(adj)+lv) - exp(ln_softplus(-adj)+lv), as in continuous_train.rs
    def lsp(u):
        return math.log(u + math.log1p(math.exp(-u))) if u > 0 else math.log(math.log1p(math.exp(u)))
    micro = {}
    for k in (2, 4, 6, 8, 10, 12, 14, 16):
        a = 10.0 ** -k
        got = math.exp(lsp(a)) - math.exp(lsp(-a))
        micro[f"adj_1e-{k}"] = abs(got - a) / a
    res["signed_softplus_chain_rule_relative_error"] = micro
    res["signed_softplus_note"] = ("adj*exp(lv) is formed as exp(lv)*(softplus(adj)-softplus(-adj)), a difference of two "
                                   "~0.693*exp(lv) numbers: each backward edge carries an ABSOLUTE error ~1e-16*exp(lv) that does not "
                                   "shrink with the 1/B seed, so per-row noise summed over B rows grows ~sqrt(B) against an O(1) gradient")
    res["transcendentals_per_backward_edge"] = {"pure_eml": "2 ln_softplus (exp, ln1p, ln each) + 4 exp + 1 ln = 11",
                                                "ordinary": "1 multiply (exp(lv) is already cached from the forward pass)"}

    # $10 projection, using the measured d=64 pure-EML rate scaled by RunPod vCPU share
    base = rows["n_ctx4_d64_V16_B512"]
    vcpu = {"RTX4090_secure": 16, "A100_80GB": 16, "H100_80GB": 20}       # assumption: typical RunPod vCPU allocation
    price = {"RTX4090_secure": 0.89, "A100_80GB": 1.39, "H100_80GB": 2.69}
    proj = {}
    for gpu in price:
        hours = 9.50 / price[gpu] - 0.25                                   # 15 min boot/build/compile overhead
        scale = vcpu[gpu] / res["cpu_threads"]
        proj[gpu] = {"usable_hours_under_9.50": round(hours, 2),
                     "pure_eml_cpu_samples_total_d64": base["pure_eml_samples_per_s"] * scale * hours * 3600,
                     "gpu_utilisation_of_pure_eml_path": 0.0}
    res["ten_dollar_projection"] = proj
    return res


def main():
    t0 = time.time()
    params, tr, va = train_exp1()
    m_tr, m_va = ev(params, *tr), ev(params, *va)
    results = {
        "agent": "claude-1", "model_family": "claude", "grade": "EMPIRICAL_BENCHMARK (this machine, CPU) + closed-form theorems",
        "retrained_exp1": {"train_acc": m_tr["accuracy"], "val_acc": m_va["accuracy"], "val_nll": m_va["nll_nats"]},
        "A0_equivalence": a0_equivalence(params, va),
        "A1_memorization": a1_memorization(params, tr),
        "A2_lse_head": a2_head(params),
        "A3_throughput": a3_throughput(params, tr),
    }
    results["wall_seconds"] = time.time() - t0
    print(json.dumps(results, indent=1))


if __name__ == "__main__":
    main()
