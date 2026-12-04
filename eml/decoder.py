"""Exp 9 step 3: a small decoder that writes trees in the four-token alphabet.

Input: a target's values at the eight ``WIDE_PROBES`` (``rankers.target_features``).
Output: the prefix string of a tree over ``E 1 x``, one token at a time.
Decoding is **constrained**: a leaf is always allowed, ``E`` only while the
tree stays within ``max_size`` internals, and a string ends exactly when the
open-slot counter reaches 0, so every output is a valid tree.

Two models share one interface (``make_model``): ``Decoder``, a GRU
conditioned on a target embedding (at the initial state and at every step),
whose stored state per search node makes best-first search cheap on a CPU;
and ``TDecoder``, a causal transformer that re-reads each prefix (at most
``2·max_size + 1`` tokens, cheap on a GPU).  ``train`` runs on any device
(bf16 on CUDA) and logs a held-out loss curve.  ``generate_many`` returns the
first k completed trees per target, for reranking (``experiments/exp9_scale.py``).

``search_many`` runs best-first over prefixes by total log-probability for
many targets at once (each target has its own heap and order; one batched
cell step per round) and checks every completed tree with a verifier until
one solves the target or the candidate budget is spent.  A child's
log-probability never exceeds its parent's, so completed trees come out in
(nearly, by batch) decreasing probability: the cost of a target is the number
of trees checked, comparable to ``eml.rankers``.
"""
from __future__ import annotations

import heapq

import numpy as np
import torch
from torch import nn

from eml.corpus import AllTrees
from eml.rankers import FEAT

TOKS = ("E", "1", "x")
E_, ONE_, X_ = 0, 1, 2
BOS = 3
VOCAB = 4


class Decoder(nn.Module):
    """GRU decoder: a recurrent state per search node, one cell step per expansion."""
    stateful = True

    def __init__(self, d: int = 128, layers: int = 2, out_vocab: int = 3, in_vocab: int = VOCAB):
        super().__init__()
        self.d, self.layers, self.out_vocab = d, layers, out_vocab
        self.tgt = nn.Sequential(nn.Linear(FEAT, 512), nn.GELU(), nn.Linear(512, 512), nn.GELU(), nn.Linear(512, d))
        self.h0 = nn.Linear(d, layers * d)
        self.tok = nn.Embedding(in_vocab, d)
        self.gru = nn.GRU(2 * d, d, layers, batch_first=True)
        self.out = nn.Sequential(nn.Linear(2 * d, d), nn.GELU(), nn.Linear(d, out_vocab))

    def start(self, f):
        """features (B, 32) -> (target embedding (B, d), state (layers, B, d))."""
        c = self.tgt(f)
        h = torch.tanh(self.h0(c)).view(-1, self.layers, self.d).transpose(0, 1).contiguous()
        return c, h

    def forward(self, f, inp):
        """Teacher forcing: inp (B, T) starting with BOS -> logits (B, T, 3)."""
        c, h = self.start(f)
        ce = c[:, None, :].expand(-1, inp.shape[1], -1)
        o, _ = self.gru(torch.cat([self.tok(inp), ce], -1), h)
        return self.out(torch.cat([o, ce], -1))

    def step(self, c, h, tok):
        """One token for a batch: c (B, d), h (layers, B, d), tok (B,) -> (logits, new h)."""
        o, h2 = self.gru(torch.cat([self.tok(tok), c], -1)[:, None, :], h)
        return self.out(torch.cat([o[:, 0], c], -1)), h2


class TDecoder(nn.Module):
    """Causal transformer decoder (pre-norm).  The target embedding is added at
    every position.  Supports both full-sequence ``run`` and incremental
    KV-cached ``step_kv`` / ``prefill_or_step`` using the same encoder layer
    weights (100% checkpoint compatible)."""
    stateful = False
    kv_cached = True

    def __init__(self, d: int = 256, layers: int = 6, heads: int = 8, max_len: int = 64,
                 out_vocab: int = 3, in_vocab: int = VOCAB):
        super().__init__()
        self.d, self.layers, self.heads, self.out_vocab = d, layers, heads, out_vocab
        self.tgt = nn.Sequential(nn.Linear(FEAT, 512), nn.GELU(), nn.Linear(512, 512), nn.GELU(), nn.Linear(512, d))
        self.tok = nn.Embedding(in_vocab, d)
        self.pos = nn.Embedding(max_len, d)
        layer = nn.TransformerEncoderLayer(d, heads, 4 * d, dropout=0.0, activation="gelu", batch_first=True,
                                           norm_first=True)
        self.body = nn.TransformerEncoder(layer, layers, enable_nested_tensor=False)
        self.norm = nn.LayerNorm(d)
        self.out = nn.Linear(d, out_vocab)

    def start(self, f):
        return self.tgt(f), None

    def run(self, c, inp):
        T = inp.shape[1]
        x = self.tok(inp) + self.pos(torch.arange(T, device=inp.device))[None] + c[:, None, :]
        mask = nn.Transformer.generate_square_subsequent_mask(T, device=inp.device)
        return self.out(self.norm(self.body(x, mask=mask, is_causal=True)))

    def step_kv(self, c, tok, pos, past_k=None, past_v=None, past_mask=None):
        """Incremental cached step for one token per batch item.

        ``c``: (B, d); ``tok``: (B,); ``pos``: int or (B,) sequence position;
        ``past_k``/``past_v``: optional (layers, B, T_past, d);
        ``past_mask``: optional bool mask (B, T_past) where True = valid past token.
        Returns ``(logits (B, 3), new_k (layers, B, d), new_v (layers, B, d))``.
        """
        B = tok.shape[0]
        pos_t = self.pos.weight[pos] if isinstance(pos, int) else self.pos(pos)
        x = self.tok(tok) + pos_t + c
        new_ks, new_vs = [], []
        H = self.body.layers[0].self_attn.num_heads
        D = self.d // H
        attn_mask = None
        if past_k is not None and past_mask is not None:
            # Allow attending to valid past positions plus the current token at the end.
            cur_valid = torch.ones((B, 1), dtype=torch.bool, device=x.device)
            attn_mask = torch.cat([past_mask, cur_valid], dim=1)[:, None, None, :]
        for li, layer in enumerate(self.body.layers):
            h = layer.norm1(x)
            sa = layer.self_attn
            qkv = nn.functional.linear(h, sa.in_proj_weight, sa.in_proj_bias)
            q, k, v = qkv.chunk(3, dim=-1)
            new_ks.append(k)
            new_vs.append(v)
            if past_k is not None:
                K = torch.cat([past_k[li], k[:, None, :]], dim=1)
                V = torch.cat([past_v[li], v[:, None, :]], dim=1)
            else:
                K, V = k[:, None, :], v[:, None, :]
            T_tot = K.shape[1]
            qh = q.view(B, 1, H, D).transpose(1, 2)
            kh = K.view(B, T_tot, H, D).transpose(1, 2)
            vh = V.view(B, T_tot, H, D).transpose(1, 2)
            ctx = nn.functional.scaled_dot_product_attention(qh, kh, vh, attn_mask=attn_mask)
            ctx = ctx.transpose(1, 2).reshape(B, self.d)
            x = x + sa.out_proj(ctx)
            x = x + layer.linear2(nn.functional.gelu(layer.linear1(layer.norm2(x))))
        return self.out(self.norm(x)), torch.stack(new_ks, 0), torch.stack(new_vs, 0)

    def forward(self, f, inp):
        return self.run(self.tgt(f), inp)


def make_model(arch: str, d: int, layers: int, heads: int = 8, max_len: int = 64,
               out_vocab: int = 3, in_vocab: int = VOCAB) -> nn.Module:
    return (Decoder(d, layers, out_vocab=out_vocab, in_vocab=in_vocab) if arch == "gru"
            else TDecoder(d, layers, heads, max_len=max_len, out_vocab=out_vocab, in_vocab=in_vocab))


def encode(tokens, vocab=TOKS) -> list[int]:
    return [vocab.index(t) for t in tokens]


def pack(seqs: list, width: int | None = None, bos_id: int = BOS) -> tuple[torch.Tensor, torch.Tensor]:
    """Teacher-forcing tensors: input (bos_id + seq[:-1]) and target (seq, -100 pad)."""
    T = width or max(len(s) for s in seqs)
    inp = torch.full((len(seqs), T), bos_id, dtype=torch.long)
    tgt = torch.full((len(seqs), T), -100, dtype=torch.long)
    for k, s in enumerate(seqs):
        inp[k, 1:len(s)] = torch.as_tensor(s[:-1])
        tgt[k, :len(s)] = torch.as_tensor(s)
    return inp, tgt


def _loss(model, f, inp, tgt):
    m = int((tgt != -100).sum(1).max())                 # trim padding columns
    logits = model(f, inp[:, :m])
    v = getattr(model, "out_vocab", logits.shape[-1])
    return nn.functional.cross_entropy(logits.reshape(-1, v).float(), tgt[:, :m].reshape(-1), ignore_index=-100)


def batch_loss(model, feats: np.ndarray, seqs: list) -> torch.Tensor:
    inp, tgt = pack(seqs)
    return _loss(model, torch.as_tensor(feats), inp, tgt)


@torch.no_grad()
def heldout_loss(model, data, batch: int = 4096) -> float:
    """Mean per-token cross-entropy on ``data = (feats, inp, tgt)`` (device tensors)."""
    f, inp, tgt = data
    was = model.training
    model.eval()
    tot, n = 0.0, 0
    dev = next(model.parameters()).device
    for lo in range(0, len(f), batch):
        t = tgt[lo:lo + batch].to(dev)
        k = int((t != -100).sum())
        with _autocast(dev):
            tot += _loss(model, f[lo:lo + batch].to(dev), inp[lo:lo + batch].to(dev), t).item() * k
        n += k
    model.train(was)
    return tot / n


def _autocast(dev):
    return torch.autocast("cuda", dtype=torch.bfloat16) if dev.type == "cuda" else torch.autocast("cpu", enabled=False)


def train(model, feats, seqs, steps: int, batch: int = 256, lr: float = 1e-3, seed: int = 0, log=print,
          heldout=None, log_every: int = 250, keep_best: bool = False) -> list:
    """AdamW + one-cycle.  ``feats``/``seqs`` may be numpy + list, or already
    packed tensors ``(feats, inp, tgt)`` via ``seqs=None`` (on CPU or ``dev``;
    when on CPU, only each minibatch is moved to ``dev``).  Returns
    ``[(step, train loss, heldout loss or None)]``.  ``keep_best`` restores the
    weights with the lowest held-out loss (early stopping)."""
    dev = next(model.parameters()).device
    if seqs is None:
        f_all, inp_all, tgt_all = feats
    else:
        inp_all, tgt_all = pack(seqs)
        f_all = torch.as_tensor(feats)
    data_dev = f_all.device
    torch.manual_seed(seed)
    g = torch.Generator(device=data_dev).manual_seed(seed)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, lr, total_steps=steps,
                                                pct_start=0.05 if steps >= 100 else 0.3)
    hist, run = [], []
    best = (float("inf"), None, -1)                    # held-out loss, weights, step
    model.train()
    M = len(f_all)
    for s in range(steps):
        idx = torch.randint(M, (batch,), device=data_dev, generator=g)
        fb = f_all[idx].to(dev, non_blocking=True)
        ib = inp_all[idx].to(dev, non_blocking=True)
        tb = tgt_all[idx].to(dev, non_blocking=True)
        with _autocast(dev):
            loss = _loss(model, fb, ib, tb)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        sched.step()
        run.append(loss.detach())
        if s % log_every == 0 or s == steps - 1:
            tl = torch.stack(run).mean().item()
            run = []
            hl = heldout_loss(model, heldout) if heldout is not None else None
            hist.append((s, tl, hl))
            log(f"    step {s}: loss {tl:.4f}" + ("" if hl is None else f", held-out {hl:.4f}"))
            if keep_best and hl is not None and hl < best[0]:
                best = (hl, {k: v.detach().clone() for k, v in model.state_dict().items()}, s)
    if keep_best and best[1] is not None:
        model.load_state_dict(best[1])
        log(f"    kept the weights of step {best[2]} (held-out {best[0]:.4f})")
    model.eval()
    return hist


# ------------------------------------------------------------------ verification

class RowIndex:
    """Token string -> row of ``AllTrees`` (sizes <= its ``N_MAX``) in O(length)."""

    def __init__(self, A: AllTrees):
        self.A = A
        self.n = len(A.offsets) - 2
        self.N = [A.n_of_size(k) for k in range(self.n + 1)]
        self.base = {}
        for n in range(1, self.n + 1):
            b = A.offsets[n]
            for i in range(n):
                self.base[(n, i)] = b
                b += self.N[i] * self.N[n - 1 - i]

    def row(self, toks) -> int:
        stack = []                       # (row, size) of finished subtrees
        for t in reversed(toks):
            if t == ONE_:
                stack.append((0, 0))
            elif t == X_:
                stack.append((1, 0))
            else:
                (ra, i), (rb, j) = stack.pop(), stack.pop()
                n = i + j + 1
                if n > self.n:
                    return -1
                la, lb = ra - self.A.offsets[i], rb - self.A.offsets[j]
                stack.append((self.base[(n, i)] + la * self.N[j] + lb, n))
        return stack[0][0]


# ------------------------------------------------------------------ search

@torch.no_grad()
def _best_first(model, feats, max_size, on_complete, max_batch, use_kv: bool = True, min_size: int = 0,
                ranker=None, ranker_alpha: float = 0.0):
    """Best-first constrained decoding for ``len(feats)`` targets.  Every
    completed tree goes to ``on_complete(t, logp, tokens)``, which returns
    True when target ``t`` is done.  Optional ``ranker`` + ``ranker_alpha``
    adds partial-tree value guidance inside the search priority."""
    N = len(feats)
    dev = next(model.parameters()).device
    c_all, h_all = model.start(torch.as_tensor(feats, device=dev))
    tvecs = None
    if ranker is not None and ranker_alpha != 0.0:
        tvecs = ranker.log_scale.exp() * ranker.target(torch.as_tensor(feats, device=dev))
    kv_mode = (not model.stateful) and use_kv and getattr(model, "kv_cached", False)
    if model.stateful:
        L, d = h_all.shape[0], h_all.shape[2]
        cap = max(4 * N, 1 << 16)
        store = torch.empty(L, cap, d, device=dev)       # node id -> state; roots are 0..N-1
        store[:, :N] = h_all
    elif kv_mode:
        L, d = model.layers, model.d
        cap = max(4 * N, 1 << 16)
        k_store = torch.empty(L, cap, d, device=dev)
        v_store = torch.empty(L, cap, d, device=dev)
        par_node = np.full(cap, -1, dtype=np.int64)
    n_nodes = N
    # heap entries: (priority, true_nlp, prefix, parent node, last token, open slots, size)
    heaps = [[(0.0, 0.0, (), t, BOS, 1, 0)] for t in range(N)]
    active = set(range(N))
    calls = 0
    while active:
        per = max(8, max_batch // len(active))
        group = []
        for t in sorted(active):
            h, taken, done = heaps[t], 0, False
            while h and taken < per:
                e = heapq.heappop(h)
                if e[5] == 0:
                    if on_complete(t, -e[1], e[2]):
                        done = True
                        break
                    continue
                group.append((t,) + e)
                taken += 1
            if done or (not h and taken == 0):
                active.discard(t)
        group = [g for g in group if g[0] in active]
        if not group:
            continue
        G = len(group)
        tid = torch.as_tensor([g[0] for g in group], device=dev)
        if model.stateful:
            par = torch.as_tensor([g[4] for g in group], device=dev)
            toks = torch.as_tensor([g[5] for g in group], device=dev)
            logits, h2 = model.step(c_all[tid], store[:, par], toks)
            if n_nodes + G > cap:
                cap = 2 * (n_nodes + G)
                grown = torch.empty(L, cap, d, device=dev)
                grown[:, :n_nodes] = store[:, :n_nodes]
                store = grown
            store[:, n_nodes:n_nodes + G] = h2
        elif kv_mode:
            lens = np.array([len(g[3]) for g in group], dtype=np.int64)
            max_past = int(lens.max())
            toks = torch.as_tensor([g[5] for g in group], device=dev)
            pos = torch.as_tensor(lens, device=dev)
            if max_past == 0:
                with _autocast(dev):
                    logits, nk, nv = model.step_kv(c_all[tid], toks, pos)
            else:
                anc = np.full((G, max_past), -1, dtype=np.int64)
                cur_par = np.array([g[4] for g in group], dtype=np.int64)
                for col in range(max_past - 1, -1, -1):
                    valid = cur_par >= N
                    anc[valid, col] = cur_par[valid]
                    cur_par[valid] = par_node[cur_par[valid]]
                past_mask = torch.as_tensor(anc >= 0, device=dev)
                anc_idx = torch.as_tensor(np.maximum(anc, 0), device=dev)
                past_k = k_store[:, anc_idx]
                past_v = v_store[:, anc_idx]
                with _autocast(dev):
                    logits, nk, nv = model.step_kv(c_all[tid], toks, pos, past_k, past_v, past_mask)
            if n_nodes + G > cap:
                new_cap = 2 * (n_nodes + G)
                gk = torch.empty(L, new_cap, d, device=dev, dtype=k_store.dtype)
                gv = torch.empty(L, new_cap, d, device=dev, dtype=v_store.dtype)
                gk[:, :n_nodes] = k_store[:, :n_nodes]
                gv[:, :n_nodes] = v_store[:, :n_nodes]
                k_store, v_store = gk, gv
                gp = np.full(new_cap, -1, dtype=np.int64)
                gp[:n_nodes] = par_node[:n_nodes]
                par_node = gp
                cap = new_cap
            k_store[:, n_nodes:n_nodes + G] = nk.to(k_store.dtype)
            v_store[:, n_nodes:n_nodes + G] = nv.to(v_store.dtype)
            par_node[n_nodes:n_nodes + G] = [g[4] for g in group]
        else:
            lens = [len(g[3]) for g in group]
            inp = torch.full((G, max(lens) + 1), BOS, dtype=torch.long)
            for k, g in enumerate(group):
                if lens[k]:
                    inp[k, 1:lens[k] + 1] = torch.as_tensor(g[3])
            inp = inp.to(dev)
            with _autocast(dev):
                out = model.run(c_all[tid], inp)
            logits = out[torch.arange(G, device=dev), torch.as_tensor(lens, device=dev)]
        lp = torch.log_softmax(logits.float(), -1).cpu().numpy().astype(np.float64)
        calls += 1
        full = np.array([g[7] >= max_size for g in group])
        if full.any():                                  # no more E: renormalize over the leaves
            lp[full, E_] = -np.inf
            lp[full, 1:] -= np.logaddexp(lp[full, 1], lp[full, 2])[:, None]
        if min_size > 0:
            # If need == 1 and size < min_size, picking a leaf would finish too small: force E.
            need_e = np.array([(g[6] == 1) and (g[7] < min_size) for g in group]) & ~full
            if need_e.any():
                lp[need_e, E_] = 0.0
                lp[need_e, 1:] = -np.inf
        children_to_score = []
        for k, (t, _prio, nlp, pre, _, _, need, size) in enumerate(group):
            node = n_nodes + k
            row = lp[k]
            for tok_id, dneed, dsz in ((E_, 1, 1), (ONE_, -1, 0), (X_, -1, 0)):
                if row[tok_id] > -np.inf:
                    children_to_score.append((t, nlp - row[tok_id], pre + (tok_id,), node, tok_id, need + dneed, size + dsz))
        if tvecs is not None and children_to_score:
            from eml.rankers import partial_tree_vectors
            pvecs = partial_tree_vectors(ranker.trees, [c[2] for c in children_to_score])
            ctids = torch.as_tensor([c[0] for c in children_to_score], device=dev)
            pscores = (pvecs * tvecs[ctids]).sum(-1).cpu().numpy().astype(np.float64)
            for c, ps in zip(children_to_score, pscores):
                heapq.heappush(heaps[c[0]], (c[1] - ranker_alpha * float(ps), c[1], c[2], c[3], c[4], c[5], c[6]))
        else:
            for c in children_to_score:
                heapq.heappush(heaps[c[0]], (c[1], c[1], c[2], c[3], c[4], c[5], c[6]))
        n_nodes += G
    return calls


@torch.no_grad()
def sample_many(model, feats: np.ndarray, max_size: int, n_samples: int, temp: float = 1.0,
                top_p: float = 1.0, batch_samples: int = 2048, seed: int = 0,
                dedup: bool = True, max_draws: int | None = None, min_size: int = 0,
                uniform_size: bool = False):
    """Batched KV-cached constrained sampling for ``len(feats)`` targets.

    Samples complete valid prefix trees up to ``max_size`` internals in parallel
    and deduplicates them (if ``dedup=True``), returning ``[(logp, tokens)]``
    with the same schema as ``generate_many``.  Each returned ``logp`` is the
    un-tempered constrained sequence log-probability.
    """
    dev = next(model.parameters()).device
    gen = torch.Generator(device=dev).manual_seed(seed)
    c_all, h_all = model.start(torch.as_tensor(feats, device=dev))
    kv_mode = (not model.stateful) and getattr(model, "kv_cached", False)
    max_T = 2 * max_size + 1
    draw_limit = max_draws or (2 * n_samples if dedup else n_samples)
    out = []
    for t in range(len(feats)):
        seen: dict = {}
        ordered_toks, ordered_lps = [], []
        draws = 0
        c_t = c_all[t:t + 1]
        while len(ordered_toks) < n_samples and draws < draw_limit:
            B = min(batch_samples, draw_limit - draws)
            draws += B
            c_b = c_t.expand(B, -1)
            tok = torch.full((B,), BOS, dtype=torch.long, device=dev)
            need = torch.ones(B, dtype=torch.long, device=dev)
            size = torch.zeros(B, dtype=torch.long, device=dev)
            done = torch.zeros(B, dtype=torch.bool, device=dev)
            lps = torch.zeros(B, dtype=torch.float64, device=dev)
            seqs = torch.empty((B, max_T), dtype=torch.long, device=dev)
            lengths = torch.zeros(B, dtype=torch.long, device=dev)
            if uniform_size and max_size > min_size:
                row_tgt = torch.randint(min_size, max_size + 1, (B,), device=dev, generator=gen)
                row_min, row_max = row_tgt, row_tgt
            else:
                row_min, row_max = min_size, max_size
            if model.stateful:
                h = h_all[:, t:t + 1, :].expand(-1, B, -1).contiguous()
            elif kv_mode:
                k_buf = torch.empty(model.layers, B, max_T, model.d, device=dev)
                v_buf = torch.empty(model.layers, B, max_T, model.d, device=dev)
            else:
                inp = torch.full((B, max_T), BOS, dtype=torch.long, device=dev)
            for step in range(max_T):
                if done.all():
                    break
                # Compact to active rows once > 50% are finished so tail steps are cheap.
                if int((~done).sum()) * 2 < B and step > 0:
                    idx = torch.nonzero(~done, as_tuple=True)[0]
                    if model.stateful:
                        logits_a, h_a = model.step(c_b[idx], h[:, idx, :], tok[idx])
                        h[:, idx, :] = h_a
                    elif kv_mode:
                        with _autocast(dev):
                            logits_a, nk, nv = model.step_kv(c_b[idx], tok[idx], step,
                                                             k_buf[:, idx, :step], v_buf[:, idx, :step])
                        k_buf[:, idx, step] = nk.to(k_buf.dtype)
                        v_buf[:, idx, step] = nv.to(v_buf.dtype)
                    else:
                        inp[idx, step] = tok[idx]
                        with _autocast(dev):
                            logits_a = model.run(c_b[idx], inp[idx, :step + 1])[:, -1]
                    act = idx
                else:
                    act = None
                    if model.stateful:
                        logits_a, h = model.step(c_b, h, tok)
                    elif kv_mode:
                        pk = k_buf[:, :, :step] if step > 0 else None
                        pv = v_buf[:, :, :step] if step > 0 else None
                        with _autocast(dev):
                            logits_a, nk, nv = model.step_kv(c_b, tok, step, pk, pv)
                        k_buf[:, :, step] = nk.to(k_buf.dtype)
                        v_buf[:, :, step] = nv.to(v_buf.dtype)
                    else:
                        inp[:, step] = tok
                        with _autocast(dev):
                            logits_a = model.run(c_b, inp[:, :step + 1])[:, -1]
                logits_f = logits_a.float()
                cur_size = size if act is None else size[act]
                cur_need = need if act is None else need[act]
                cur_max = row_max if (act is None or isinstance(row_max, int)) else row_max[act]
                cur_min = row_min if (act is None or isinstance(row_min, int)) else row_min[act]
                full = cur_size >= cur_max
                if full.any():
                    logits_f = logits_f.clone()
                    logits_f[full, E_] = -float("inf")
                if uniform_size or min_size > 0:
                    need_e = (cur_need == 1) & (cur_size < cur_min) & ~full
                    if need_e.any():
                        logits_f = logits_f.clone()
                        logits_f[need_e, ONE_] = -float("inf")
                        logits_f[need_e, X_] = -float("inf")
                logp_true = torch.log_softmax(logits_f, -1)
                scaled = logits_f / max(temp, 1e-4)
                probs = torch.softmax(scaled, -1)
                if top_p < 1.0:
                    sp, si = torch.sort(probs, dim=-1, descending=True)
                    cdf = torch.cumsum(sp, dim=-1)
                    drop = (cdf - sp) >= top_p
                    sp = sp.masked_fill(drop, 0.0)
                    probs = torch.zeros_like(probs).scatter(-1, si, sp)
                    probs = probs / probs.sum(dim=-1, keepdim=True)
                nxt = torch.multinomial(probs, 1, generator=gen).squeeze(1)
                step_lp = logp_true.gather(1, nxt[:, None]).squeeze(1).double()
                is_e = nxt == E_
                if act is None:
                    mask = ~done
                    lps[mask] += step_lp[mask]
                    seqs[mask, step] = nxt[mask]
                    lengths[mask] = step + 1
                    tok[mask] = nxt[mask]
                    need[mask] += torch.where(is_e[mask], 1, -1)
                    size[mask] += is_e[mask].long()
                    done = need == 0
                else:
                    lps[act] += step_lp
                    seqs[act, step] = nxt
                    lengths[act] = step + 1
                    tok[act] = nxt
                    need_act = need[act] + torch.where(is_e, 1, -1)
                    need[act] = need_act
                    size[act] += is_e.long()
                    done[act] = need_act == 0
            seqs_cpu = seqs.cpu().numpy()
            lens_cpu = lengths.cpu().numpy()
            lps_cpu = lps.cpu().numpy()
            for i in range(B):
                if not done[i]:
                    continue
                tup = tuple(int(v) for v in seqs_cpu[i, :lens_cpu[i]])
                if dedup:
                    if tup in seen:
                        continue
                    seen[tup] = True
                ordered_toks.append(tup)
                ordered_lps.append(float(lps_cpu[i]))
                if len(ordered_toks) >= n_samples:
                    break
        out.append((np.asarray(ordered_lps, dtype=np.float64), ordered_toks))
    return out


def search_many(model, feats: np.ndarray, verifiers: list, max_size: int, budget: int,
                max_batch: int = 4096, chunk: int = 64, min_size: int = 0,
                ranker=None, ranker_alpha: float = 0.0):
    """Best-first search with verification (``chunk`` targets at a time).
    ``verifiers[t](tokens) -> bool``.  Returns per target ``(checked, tokens or
    None)`` and the number of batched model calls."""
    res, calls = [], 0
    for lo in range(0, len(verifiers), chunk):
        ver = verifiers[lo:lo + chunk]
        checked, found = [0] * len(ver), [None] * len(ver)

        def done(t, lp, pre):
            checked[t] += 1
            if ver[t](pre):
                found[t] = pre
                return True
            return checked[t] >= budget
        calls += _best_first(model, feats[lo:lo + chunk], max_size, done, max_batch,
                             min_size=min_size, ranker=ranker, ranker_alpha=ranker_alpha)
        res += list(zip(checked, found))
    return res, calls


def generate_many(model, feats: np.ndarray, max_size: int, k: int, max_batch: int = 4096, chunk: int = 64,
                  min_size: int = 0, ranker=None, ranker_alpha: float = 0.0):
    """The first ``k`` completed trees per target in best-first order, as
    ``(logp array, list of token tuples)``.  The position of the first
    solution in this list is exactly ``search_many``'s cost; a reranker can
    reorder the list (``eml.rankers``)."""
    out = []
    for lo in range(0, len(feats), chunk):
        part = [([], []) for _ in range(min(chunk, len(feats) - lo))]

        def take(t, lp, pre):
            part[t][0].append(lp)
            part[t][1].append(pre)
            return len(part[t][1]) >= k
        _best_first(model, feats[lo:lo + chunk], max_size, take, max_batch,
                    min_size=min_size, ranker=ranker, ranker_alpha=ranker_alpha)
        out += [(np.asarray(a), b) for a, b in part]
    return out


@torch.no_grad()
def sample_identities(model, feats: np.ndarray, tokens: tuple[str, ...], max_size: int,
                      n_samples: int, temp: float = 1.0, batch_samples: int = 1024,
                      seed: int = 0, min_lhs: int = 1, max_rhs: int | None = None,
                      eq_mode: bool = True):
    """Constrained batched KV-cached sampling over arbitrary prefix alphabets
    (e.g. ``("E", "1", "x", "y", "=")`` or ``("E", "1", "x", "y", "@", "=")``).

    When ``eq_mode=True``, enforces ``lhs = rhs`` where ``lhs`` and ``rhs``
    are valid prefix trees separated by ``"="``, with binary operators in
    ``{"E", "@"}`` and leaves in the remaining non-``"="`` tokens.
    """
    max_rhs = max_size if max_rhs is None else max_rhs
    dev = next(model.parameters()).device
    gen = torch.Generator(device=dev).manual_seed(seed)
    c_all, h_all = model.start(torch.as_tensor(feats, device=dev))
    kv_mode = (not model.stateful) and getattr(model, "kv_cached", False)
    bos_id = len(tokens)
    bin_ids = [i for i, t in enumerate(tokens) if t in ("E", "@")]
    eq_id = tokens.index("=") if eq_mode else -1
    leaf_ids = [i for i, t in enumerate(tokens) if t not in ("E", "@", "=")]
    max_T = (2 * max_size + 1) + (2 * max_rhs + 3 if eq_mode else 0)
    out = []
    for t in range(len(feats)):
        seen: set[tuple[int, ...]] = set()
        results: list[tuple[int, ...]] = []
        lps_out: list[float] = []
        draws, draw_limit = 0, 3 * n_samples
        c_t = c_all[t:t + 1]
        while len(results) < n_samples and draws < draw_limit:
            B = min(batch_samples, draw_limit - draws)
            draws += B
            c_b = c_t.expand(B, -1)
            tok = torch.full((B,), bos_id, dtype=torch.long, device=dev)
            need = torch.ones(B, dtype=torch.long, device=dev)
            size = torch.zeros(B, dtype=torch.long, device=dev)
            phase = torch.zeros(B, dtype=torch.long, device=dev)  # 0=lhs, 1=rhs
            done = torch.zeros(B, dtype=torch.bool, device=dev)
            lps = torch.zeros(B, dtype=torch.float64, device=dev)
            seqs = torch.empty((B, max_T), dtype=torch.long, device=dev)
            lengths = torch.zeros(B, dtype=torch.long, device=dev)
            if kv_mode:
                k_buf = torch.empty(model.layers, B, max_T, model.d, device=dev)
                v_buf = torch.empty(model.layers, B, max_T, model.d, device=dev)
            elif model.stateful:
                h = h_all[:, t:t + 1, :].expand(-1, B, -1).contiguous()
            else:
                inp = torch.full((B, max_T), bos_id, dtype=torch.long, device=dev)
            for step in range(max_T):
                if done.all():
                    break
                if model.stateful:
                    logits_a, h = model.step(c_b, h, tok)
                elif kv_mode:
                    pk = k_buf[:, :, :step] if step > 0 else None
                    pv = v_buf[:, :, :step] if step > 0 else None
                    with _autocast(dev):
                        logits_a, nk, nv = model.step_kv(c_b, tok, step, pk, pv)
                    k_buf[:, :, step] = nk.to(k_buf.dtype)
                    v_buf[:, :, step] = nv.to(v_buf.dtype)
                else:
                    inp[:, step] = tok
                    with _autocast(dev):
                        logits_a = model.run(c_b, inp[:, :step + 1])[:, -1]
                logits_f = logits_a.float().clone()
                if eq_mode:
                    need_eq = (phase == 0) & (need == 0)
                    active_tree = ~need_eq & ~done
                    # Rows waiting for '=': force '='
                    if need_eq.any():
                        logits_f[need_eq] = -float("inf")
                        logits_f[need_eq, eq_id] = 0.0
                    # Rows inside lhs or rhs: forbid '='
                    if active_tree.any():
                        logits_f[active_tree, eq_id] = -float("inf")
                    cur_cap = torch.where(phase == 0, max_size, max_rhs)
                    full = active_tree & (size >= cur_cap)
                    if full.any():
                        for bid in bin_ids:
                            logits_f[full, bid] = -float("inf")
                    need_e = (phase == 0) & (need == 1) & (size < min_lhs) & ~full & ~done
                    if need_e.any():
                        for lid in leaf_ids:
                            logits_f[need_e, lid] = -float("inf")
                else:
                    full = (size >= max_size) & ~done
                    if full.any():
                        for bid in bin_ids:
                            logits_f[full, bid] = -float("inf")
                    need_e = (need == 1) & (size < min_lhs) & ~full & ~done
                    if need_e.any():
                        for lid in leaf_ids:
                            logits_f[need_e, lid] = -float("inf")
                logp_true = torch.log_softmax(logits_f, -1)
                probs = torch.softmax(logits_f / max(temp, 1e-4), -1)
                nxt = torch.multinomial(probs, 1, generator=gen).squeeze(1)
                mask = ~done
                lps[mask] += logp_true.gather(1, nxt[:, None]).squeeze(1).double()[mask]
                seqs[mask, step] = nxt[mask]
                lengths[mask] = step + 1
                tok[mask] = nxt[mask]
                if eq_mode:
                    is_eq = mask & (nxt == eq_id)
                    if is_eq.any():
                        phase[is_eq] = 1
                        need[is_eq] = 1
                        size[is_eq] = 0
                    tree_step = mask & (nxt != eq_id)
                else:
                    tree_step = mask
                if tree_step.any():
                    is_bin = torch.zeros(B, dtype=torch.bool, device=dev)
                    for bid in bin_ids:
                        is_bin |= (nxt == bid)
                    need[tree_step] += torch.where(is_bin[tree_step], 1, -1)
                    size[tree_step] += is_bin[tree_step].long()
                done = (need == 0) & ((phase == 1) if eq_mode else True)
            seqs_cpu, lens_cpu, lps_cpu = seqs.cpu().numpy(), lengths.cpu().numpy(), lps.cpu().numpy()
            for i in range(B):
                if not done[i]:
                    continue
                tup = tuple(int(v) for v in seqs_cpu[i, :lens_cpu[i]])
                if tup not in seen:
                    seen.add(tup)
                    results.append(tup)
                    lps_out.append(float(lps_cpu[i]))
                    if len(results) >= n_samples:
                        break
        out.append((np.asarray(lps_out, dtype=np.float64), results))
    return out


def search(model, feat: np.ndarray, verify, max_size: int, budget: int):
    (res,), calls = search_many(model, feat[None], [verify], max_size, budget)
    return res[0], res[1], calls
