"""Execution-Guided Residual Target + Dewey Tree-Path Decoder (``ResidualTreeDecoder``).

Highest-ROI architectural upgrade over flat & grammar-only autoregressive EML
decoders:

1. **Analytical Residual Target Subgoal Propagation:**
   Because ``eml(a, b) = exp(a) - Log(b)`` is invertible in both branches,
   whenever a left child ``a(x)`` finishes during top-down prefix emission,
   evaluating ``a`` at ``WIDE_PROBES`` gives the exact numerical subgoal for its
   right sibling ``b(x)``:

       b_target = exp(exp(a) - goal_parent).

   Completed subtrees are checked with ``eml.exact_eval`` semantics
   (``EXP_LO/HI``, ``ZERO``, ``MAX_ABS``, ``amb``), pruning provably invalid or
   ambiguous branches in O(1) before wasting search budget on dead right
   subtrees, while propagating exact finite residual subgoals down valid branches.

2. **Binary Dewey Tree-Path Structural Embeddings:**
   Each slot carries its ancestor ``L/R`` binary path code alongside
   ``(need, depth, role, size)``, eliminating 1D sequence shift brittleness when
   a left subtree grows by one or more nodes on OOD size-7+ targets.

3. **Subgoal Probe Encoder + Root Probe Cross-Attention:**
   At each step ``t``, the token fuses the current node's live residual subgoal
   probe features ``(sub_feats[t], sub_ok[t])`` and cross-attends to the 9-token
   root ``ProbeMemoryEncoder`` memory.
"""
from __future__ import annotations

import heapq
from dataclasses import dataclass

import numpy as np
import torch
from torch import nn

from eml.decoder import BOS, E_, ONE_, VOCAB, X_, _autocast
from eml.decoder_improved import MEM_TOKENS, ProbeMemoryEncoder, RMSNorm, SwiGLU, _CrossAttnBlock
from eml.exact_eval import UNK, eml_exact, exp_exact, leaf_k
from eml.funclib import EXP_HI, EXP_LO, MAX_ABS, WIDE_PROBES, ZERO
from eml.rankers import FEAT, target_features

N_PROBES = len(WIDE_PROBES)
RESID_ABS_CAP = 1e6
P_ONE = np.ones(N_PROBES, dtype=np.complex128)
K_ONE = np.zeros(N_PROBES, dtype=np.int8)
P_X = WIDE_PROBES.astype(np.complex128)
K_X = leaf_k(P_X)
PATH_VOCAB = 256  # 7-level recent binary L/R ancestor path + sentinel bit


def _safe_subgoal_features(vals: np.ndarray, ok_mask: np.ndarray) -> tuple[np.ndarray, float]:
    """Convert `(8,)` complex subgoal values + per-probe validity mask into `(32,)`
    float32 features matching ``rankers.target_features`` (masked probes zeroed)
    plus scalar validity fraction in ``[0, 1]``."""
    safe = np.where(ok_mask & np.isfinite(vals) & (np.abs(vals) < RESID_ABS_CAP), vals, 0.0 + 0.0j)
    a = np.abs(safe)
    feat = np.concatenate([
        np.arcsinh(safe.real),
        np.arcsinh(safe.imag),
        np.log(a + 1e-12) / 10.0,
        np.angle(safe) / np.pi,
    ]).astype(np.float32)
    # Zero out invalid probe slots across all 4 feature blocks
    bad4 = np.tile(~ok_mask, 4)
    feat[bad4] = 0.0
    return feat, float(np.mean(ok_mask))


def _compute_right_subgoal(a_val: np.ndarray, g_val: np.ndarray, g_ok: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Invert ``g = exp(a) - Log(b)`` -> ``b = exp(exp(a) - g)`` per probe safely."""
    ok = g_ok & np.isfinite(a_val) & (a_val.real > EXP_LO) & (a_val.real < 20.0)
    with np.errstate(all="ignore"):
        exp_a = np.where(ok, np.exp(np.where(ok, a_val, 0.0)), 0.0)
        arg = exp_a - g_val
        ok = ok & np.isfinite(arg) & (arg.real > -30.0) & (arg.real < 22.0)
        b_goal = np.where(ok, np.exp(np.where(ok, arg, 0.0)), 0.0)
        ok = ok & np.isfinite(b_goal) & (np.abs(b_goal) >= ZERO) & (np.abs(b_goal) < RESID_ABS_CAP)
    return b_goal.astype(np.complex128), ok.astype(bool)


@dataclass
class AstExecState:
    """Immutable-style snapshot of incremental AST grammar + execution state."""
    open_stack: tuple     # tuple of (depth, role, path_code, goal_vals (8,), goal_ok (8,))
    eval_stack: tuple     # tuple of ("L", v_arr, k_arr) | ("R", ...) matching pending parent E nodes
    size: int
    dead: bool
    need: int
    depth: int
    role: int
    path_code: int
    sub_feat: np.ndarray  # (32,) float32
    sub_ok: float


def initial_ast_state(root_vals: np.ndarray, max_cap: int = 32) -> AstExecState:
    root_ok = np.isfinite(root_vals) & (np.abs(root_vals) < MAX_ABS)
    sub_f, ok_frac = _safe_subgoal_features(root_vals, root_ok)
    slot0 = (0, 0, 1, root_vals.astype(np.complex128), root_ok)
    return AstExecState(
        open_stack=(slot0,),
        eval_stack=(),
        size=0,
        dead=False,
        need=1,
        depth=0,
        role=0,
        path_code=1,
        sub_feat=sub_f,
        sub_ok=ok_frac,
    )


def advance_ast_state(st: AstExecState, tok: int, max_cap: int = 32) -> AstExecState:
    """Advance incremental grammar + exact subgoal execution by one prefix token ``tok``."""
    if st.dead or not st.open_stack:
        return AstExecState(
            open_stack=(), eval_stack=(), size=st.size, dead=True,
            need=0, depth=0, role=3, path_code=0,
            sub_feat=np.zeros(FEAT, dtype=np.float32), sub_ok=0.0,
        )

    cap = max_cap - 1
    d_cur, r_cur, p_cur, g_cur, gok_cur = st.open_stack[-1]
    rest_open = list(st.open_stack[:-1])
    eval_st = list(st.eval_stack)
    size = st.size
    dead = False

    if tok == E_:
        size = min(size + 1, cap)
        nd = min(d_cur + 1, cap)
        # Compact 7-bit rolling ancestor Dewey path with sentinel bit 1
        lp = ((p_cur << 1) & (PATH_VOCAB - 1)) | 0
        rp = ((p_cur << 1) & (PATH_VOCAB - 1)) | 1
        if lp == 0:
            lp = 2
        if rp == 0:
            rp = 3
        # Parent E waits in eval_stack with its parent goal + role so upward completion knows how to invert
        eval_st.append(("P", r_cur, g_cur, gok_cur))
        # Preorder: push right child first, then left child on top!
        # Initially right child inherits parent's placeholder goal mask until left finishes & inverts
        rest_open.append((nd, 2, rp, g_cur, np.zeros(N_PROBES, dtype=bool)))
        rest_open.append((nd, 1, lp, g_cur, gok_cur))
    else:
        # Leaf completes immediately!
        v_node = P_ONE if tok == ONE_ else P_X
        k_node = K_ONE if tok == ONE_ else K_X
        cur_side = r_cur  # 0 (root leaf), 1 (left child), 2 (right child)

        # Propagate completion upward across finished parent E nodes
        while True:
            if not eval_st:
                # Completed the root tree (depth 0)! Check global validity just in case
                if (not np.isfinite(v_node).all()) or (np.abs(v_node) >= MAX_ABS).any():
                    dead = True
                break
            top = eval_st[-1]
            if top[0] == "P":
                # We just finished a LEFT child of parent P!
                # Verify left child satisfies AllTrees exp domain [EXP_LO, EXP_HI]
                if not ((v_node.real > EXP_LO).all() and (v_node.real < EXP_HI).all()):
                    dead = True
                    break
                _, p_role, p_goal, p_gok = eval_st.pop()
                eval_st.append(("L", v_node, k_node, p_role, p_goal, p_gok))
                # Update top of open_stack (which IS the parent's right sibling!) with exact residual goal
                if rest_open:
                    rd, rr, rp, _, _ = rest_open[-1]
                    b_goal, b_ok = _compute_right_subgoal(v_node, p_goal, p_gok)
                    rest_open[-1] = (rd, rr, rp, b_goal, b_ok)
                break
            else:
                # top is ("L", v_left, k_left, p_role, p_goal, p_gok) -> we just finished RIGHT child!
                _, v_l, k_l, p_role, _, _ = eval_st.pop()
                if (np.abs(v_node) < ZERO).any():
                    dead = True
                    break
                with np.errstate(all="ignore"):
                    v_p, k_p, amb_p, _ = eml_exact(v_l, k_l, v_node, k_node)
                if amb_p.any() or (not np.isfinite(v_p).all()) or (np.abs(v_p) >= MAX_ABS).any():
                    dead = True
                    break
                v_node, k_node = v_p, k_p
                cur_side = p_role

    if dead or not rest_open:
        return AstExecState(
            open_stack=tuple(rest_open),
            eval_stack=tuple(eval_st),
            size=size,
            dead=dead,
            need=0 if not dead else 0,
            depth=0,
            role=3,
            path_code=0,
            sub_feat=np.zeros(FEAT, dtype=np.float32),
            sub_ok=0.0,
        )

    nd, nr, npth, ng, ng_ok = rest_open[-1]
    sub_f, ok_frac = _safe_subgoal_features(ng, ng_ok)
    return AstExecState(
        open_stack=tuple(rest_open),
        eval_stack=tuple(eval_st),
        size=size,
        dead=False,
        need=min(len(rest_open), cap),
        depth=nd,
        role=nr,
        path_code=npth % PATH_VOCAB,
        sub_feat=sub_f,
        sub_ok=ok_frac,
    )


def pack_residual_dataset(seqs: list, root_vals: np.ndarray, width: int | None = None,
                          max_cap: int = 32) -> tuple[torch.Tensor, ...]:
    """Precompute exact causal grammar, Dewey path, and residual subgoal tensors for all ``seqs``."""
    N = len(seqs)
    T = width or max(len(s) for s in seqs)
    root_feats = torch.as_tensor(target_features(root_vals), dtype=torch.float32)
    inp = torch.full((N, T), BOS, dtype=torch.long)
    tgt = torch.full((N, T), -100, dtype=torch.long)
    need = torch.zeros((N, T), dtype=torch.long)
    depth = torch.zeros((N, T), dtype=torch.long)
    role = torch.full((N, T), 3, dtype=torch.long)
    size = torch.zeros((N, T), dtype=torch.long)
    path = torch.zeros((N, T), dtype=torch.long)
    sub_f = torch.zeros((N, T, FEAT), dtype=torch.float32)
    sub_ok = torch.zeros((N, T, 1), dtype=torch.float32)

    for idx, s in enumerate(seqs):
        L = len(s)
        inp[idx, 1:L] = torch.as_tensor(s[:-1], dtype=torch.long)
        tgt[idx, :L] = torch.as_tensor(s, dtype=torch.long)
        st = initial_ast_state(root_vals[idx], max_cap=max_cap)
        for t in range(L):
            need[idx, t] = st.need
            depth[idx, t] = st.depth
            role[idx, t] = st.role
            size[idx, t] = st.size
            path[idx, t] = st.path_code
            sub_f[idx, t] = torch.from_numpy(st.sub_feat)
            sub_ok[idx, t, 0] = st.sub_ok
            if t + 1 < L:
                st = advance_ast_state(st, int(s[t]), max_cap=max_cap)
    return root_feats, inp, tgt, need, depth, role, size, path, sub_f, sub_ok


class SubgoalProbeEncoder(nn.Module):
    """Per-probe MLP encoding ``(B, T, 32)`` residual subgoal features + ``probe_xy`` + ``sub_ok`` -> ``(B, T, d)``."""

    def __init__(self, d: int):
        super().__init__()
        coords = np.stack([WIDE_PROBES.real / 3.0, WIDE_PROBES.imag / 5.0], axis=-1).astype(np.float32)
        self.register_buffer("probe_xy", torch.from_numpy(coords), persistent=False)
        dp = max(16, d // 4)
        self.per_probe = nn.Sequential(nn.Linear(6, dp), nn.SiLU(), nn.Linear(dp, dp))
        self.proj = nn.Linear(N_PROBES * dp + 1, d)

    def forward(self, sub_f: torch.Tensor, sub_ok: torch.Tensor) -> torch.Tensor:
        B, T, _ = sub_f.shape
        p_out = sub_f.view(B, T, 4, N_PROBES).transpose(2, 3)         # (B, T, 8, 4)
        p_xy = self.probe_xy[None, None].expand(B, T, -1, -1)         # (B, T, 8, 2)
        h = self.per_probe(torch.cat([p_out, p_xy], dim=-1))          # (B, T, 8, dp)
        flat = torch.cat([h.reshape(B, T, -1), sub_ok], dim=-1)
        return self.proj(flat)


class ResidualTreeDecoder(nn.Module):
    """Grammar + Dewey Tree-Path + Execution-Guided Residual Subgoal Transformer."""

    def __init__(self, d: int = 128, layers: int = 3, heads: int = 4, max_len: int = 32,
                 out_vocab: int = 3, in_vocab: int = VOCAB, struct_cap: int = 32):
        super().__init__()
        self.d, self.layers, self.heads, self.out_vocab = d, layers, heads, out_vocab
        self.struct_cap = struct_cap
        self.probe_enc = ProbeMemoryEncoder(d=d, heads=heads, layers=2)
        self.sub_enc = SubgoalProbeEncoder(d=d)
        self.tok = nn.Embedding(in_vocab, d)
        self.pos = nn.Embedding(max_len, d)
        self.emb_need = nn.Embedding(struct_cap, d)
        self.emb_depth = nn.Embedding(struct_cap, d)
        self.emb_role = nn.Embedding(4, d)
        self.emb_size = nn.Embedding(struct_cap, d)
        self.emb_path = nn.Embedding(PATH_VOCAB, d)
        self.blocks = nn.ModuleList([_CrossAttnBlock(d, heads) for _ in range(layers)])
        self.norm = RMSNorm(d)
        self.out = nn.Linear(d, out_vocab)

    def forward(self, root_f: torch.Tensor, inp: torch.Tensor, need: torch.Tensor,
                depth: torch.Tensor, role: torch.Tensor, size: torch.Tensor,
                path: torch.Tensor, sub_f: torch.Tensor, sub_ok: torch.Tensor) -> torch.Tensor:
        B, T = inp.shape
        mem = self.probe_enc(root_f)  # (B, 9, d)
        pos_ids = torch.arange(T, device=inp.device)[None]
        x = (
            self.tok(inp)
            + self.pos(pos_ids)
            + self.emb_need(need.clamp(0, self.struct_cap - 1))
            + self.emb_depth(depth.clamp(0, self.struct_cap - 1))
            + self.emb_role(role.clamp(0, 3))
            + self.emb_size(size.clamp(0, self.struct_cap - 1))
            + self.emb_path(path.clamp(0, PATH_VOCAB - 1))
            + self.sub_enc(sub_f, sub_ok)
            + mem[:, :1, :]
        )
        mask = nn.Transformer.generate_square_subsequent_mask(T, device=inp.device)
        for blk in self.blocks:
            x = blk(x, mem, mask)
        return self.out(self.norm(x))


def _residual_loss(model: ResidualTreeDecoder, batch_tensors: tuple[torch.Tensor, ...]) -> torch.Tensor:
    rf, inp, tgt, need, depth, role, size, path, sub_f, sub_ok = batch_tensors
    m = int((tgt != -100).sum(1).max())
    logits = model(
        rf, inp[:, :m], need[:, :m], depth[:, :m], role[:, :m],
        size[:, :m], path[:, :m], sub_f[:, :m], sub_ok[:, :m],
    )
    return nn.functional.cross_entropy(logits.reshape(-1, model.out_vocab).float(), tgt[:, :m].reshape(-1), ignore_index=-100)


@torch.no_grad()
def heldout_residual_loss(model: ResidualTreeDecoder, data: tuple[torch.Tensor, ...], batch: int = 2048) -> float:
    was = model.training
    model.eval()
    dev = next(model.parameters()).device
    tot, n = 0.0, 0
    M = len(data[0])
    for lo in range(0, M, batch):
        hi = min(lo + batch, M)
        bt = tuple(t[lo:hi].to(dev) for t in data)
        k = int((bt[2] != -100).sum())
        with _autocast(dev):
            tot += _residual_loss(model, bt).item() * k
        n += k
    model.train(was)
    return tot / max(1, n)


def train_residual(model: ResidualTreeDecoder, packed_train: tuple[torch.Tensor, ...],
                   steps: int, batch: int = 256, lr: float = 1.5e-3, seed: int = 0,
                   log=print, heldout=None, log_every: int = 400, keep_best: bool = True) -> list:
    dev = next(model.parameters()).device
    data_dev = packed_train[0].device
    torch.manual_seed(seed)
    g = torch.Generator(device=data_dev).manual_seed(seed)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, lr, total_steps=steps,
                                                pct_start=0.05 if steps >= 100 else 0.3)
    hist, run = [], []
    best = (float("inf"), None, -1)
    model.train()
    M = len(packed_train[0])
    for s in range(steps):
        idx = torch.randint(M, (batch,), device=data_dev, generator=g)
        bt = tuple(t[idx].to(dev, non_blocking=True) for t in packed_train)
        with _autocast(dev):
            loss = _residual_loss(model, bt)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        sched.step()
        run.append(loss.detach())
        if s % log_every == 0 or s == steps - 1:
            tl = torch.stack(run).mean().item()
            run = []
            hl = heldout_residual_loss(model, heldout) if heldout is not None else None
            hist.append((s, tl, hl))
            log(f"    [resid] step {s}: loss {tl:.4f}" + ("" if hl is None else f", held-out {hl:.4f}"))
            if keep_best and hl is not None and hl < best[0]:
                best = (hl, {k: v.detach().clone() for k, v in model.state_dict().items()}, s)
    if keep_best and best[1] is not None:
        model.load_state_dict(best[1])
        log(f"    [resid] kept step {best[2]} (held-out {best[0]:.4f})")
    model.eval()
    return hist


@torch.no_grad()
def generate_residual_many(model: ResidualTreeDecoder, root_vals: np.ndarray, max_size: int, k: int,
                           max_batch: int = 2048, chunk: int = 40, prune_bad: bool = True,
                           ranker=None, ranker_alpha: float = 0.0) -> list[tuple[np.ndarray, list[tuple[int, ...]]]]:
    """Execution-guided best-first constrained search over ``ResidualTreeDecoder``.

    Maintains persistent incremental AST execution state (grammar stack, Dewey
    path, residual subgoal vector) per search node and optionally prunes any
    subtree violating ``eml.exact_eval`` validity before expanding its siblings.
    """
    dev = next(model.parameters()).device
    was = model.training
    model.eval()
    out = []
    for lo in range(0, len(root_vals), chunk):
        rv_ch = root_vals[lo:lo + chunk]
        N = len(rv_ch)
        rf_ch = torch.as_tensor(target_features(rv_ch), device=dev)
        mem_all = model.probe_enc(rf_ch)  # (N, 9, d)

        tvecs = None
        if ranker is not None and ranker_alpha != 0.0:
            tvecs = ranker.log_scale.exp() * ranker.target(rf_ch)

        part = [([], []) for _ in range(N)]
        # Node tables per chunk: states indexed 0..n_nodes-1
        states: list[AstExecState] = [initial_ast_state(rv_ch[i]) for i in range(N)]
        # heap entry: (priority, true_nlp, prefix_tuple, state_idx, parent_history_indices)
        heaps = [[(0.0, 0.0, (), i, (i,))] for i in range(N)]
        active = set(range(N))

        while active:
            per = max(8, max_batch // len(active))
            group = []
            for t in sorted(active):
                h, taken, done_t = heaps[t], 0, False
                while h and taken < per:
                    e = heapq.heappop(h)
                    st = states[e[3]]
                    if st.need == 0 and len(e[2]) > 0:
                        part[t][0].append(-e[1])
                        part[t][1].append(e[2])
                        if len(part[t][1]) >= k:
                            done_t = True
                            break
                        continue
                    group.append((t,) + e)
                    taken += 1
                if done_t or (not h and taken == 0):
                    active.discard(t)
            group = [g for g in group if g[0] in active]
            if not group:
                break

            G = len(group)
            max_T = max(len(g[3]) + 1 for g in group)
            tid = torch.as_tensor([g[0] for g in group], dtype=torch.long, device=dev)
            inp = torch.full((G, max_T), BOS, dtype=torch.long)
            need = torch.zeros((G, max_T), dtype=torch.long)
            depth = torch.zeros((G, max_T), dtype=torch.long)
            role = torch.full((G, max_T), 3, dtype=torch.long)
            size = torch.zeros((G, max_T), dtype=torch.long)
            path = torch.zeros((G, max_T), dtype=torch.long)
            sub_f = torch.zeros((G, max_T, FEAT), dtype=torch.float32)
            sub_ok = torch.zeros((G, max_T, 1), dtype=torch.float32)
            lens = np.zeros(G, dtype=np.int64)

            for r_i, g in enumerate(group):
                pre = g[3]
                hist_ids = g[5]
                L_g = len(pre)
                lens[r_i] = L_g
                if L_g:
                    inp[r_i, 1:L_g + 1] = torch.as_tensor(pre, dtype=torch.long)
                for p_idx, st_id in enumerate(hist_ids):
                    s_p = states[st_id]
                    need[r_i, p_idx] = s_p.need
                    depth[r_i, p_idx] = s_p.depth
                    role[r_i, p_idx] = s_p.role
                    size[r_i, p_idx] = s_p.size
                    path[r_i, p_idx] = s_p.path_code
                    sub_f[r_i, p_idx] = torch.from_numpy(s_p.sub_feat)
                    sub_ok[r_i, p_idx, 0] = s_p.sub_ok

            mem_g = mem_all[tid]
            pos_ids = torch.arange(max_T, device=dev)[None]
            x = (
                model.tok(inp.to(dev))
                + model.pos(pos_ids)
                + model.emb_need(need.to(dev).clamp(0, model.struct_cap - 1))
                + model.emb_depth(depth.to(dev).clamp(0, model.struct_cap - 1))
                + model.emb_role(role.to(dev).clamp(0, 3))
                + model.emb_size(size.to(dev).clamp(0, model.struct_cap - 1))
                + model.emb_path(path.to(dev).clamp(0, PATH_VOCAB - 1))
                + model.sub_enc(sub_f.to(dev), sub_ok.to(dev))
                + mem_g[:, :1, :]
            )
            mask = nn.Transformer.generate_square_subsequent_mask(max_T, device=dev)
            with _autocast(dev):
                for blk in model.blocks:
                    x = blk(x, mem_g, mask)
                out_all = model.out(model.norm(x))
            logits = out_all[torch.arange(G, device=dev), torch.as_tensor(lens, device=dev)]
            lp = torch.log_softmax(logits.float(), -1).cpu().numpy().astype(np.float64)

            cur_states = [states[g[4]] for g in group]
            full = np.array([s.size >= max_size for s in cur_states])
            if full.any():
                lp[full, E_] = -np.inf
                lp[full, 1:] -= np.logaddexp(lp[full, 1], lp[full, 2])[:, None]

            children_to_score = []
            for r_i, g in enumerate(group):
                t_i, _, nlp, pre, _, hist_ids = g
                par_st = cur_states[r_i]
                row = lp[r_i]
                for tok_id in (E_, ONE_, X_):
                    if row[tok_id] <= -np.inf:
                        continue
                    nxt_st = advance_ast_state(par_st, tok_id)
                    if prune_bad and nxt_st.dead:
                        continue
                    nxt_id = len(states)
                    states.append(nxt_st)
                    children_to_score.append((t_i, nlp - row[tok_id], pre + (tok_id,), nxt_id, hist_ids + (nxt_id,)))

            if tvecs is not None and children_to_score:
                from eml.rankers import partial_tree_vectors
                pvecs = partial_tree_vectors(ranker.trees, [c[2] for c in children_to_score])
                ctids = torch.as_tensor([c[0] for c in children_to_score], device=dev)
                pscores = (pvecs * tvecs[ctids]).sum(-1).cpu().numpy().astype(np.float64)
                for c, ps in zip(children_to_score, pscores):
                    heapq.heappush(heaps[c[0]], (c[1] - ranker_alpha * float(ps), c[1], c[2], c[3], c[4]))
            else:
                for c in children_to_score:
                    heapq.heappush(heaps[c[0]], (c[1], c[1], c[2], c[3], c[4]))

        out += [(np.asarray(a, dtype=np.float64), b) for a, b in part]
    model.train(was)
    return out
