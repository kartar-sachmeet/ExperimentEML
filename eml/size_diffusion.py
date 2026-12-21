"""Size-Prediction + Variable-Size Tree Diffusion for EML Inverse Search.

Implements three progressively stronger paradigms to investigate the
``size-prediction + diffusion`` path and overcome fixed-size OOD collapse:

1. **OOD-Capable Size-Prediction Agents (``ContinuousSizeAgent`` &
   ``BidirectionalDecompSizeAgent``):**
   - Direct heteroscedastic regression ``(mu, log_sigma)`` trained with
     size-balanced sampling over ``size <= train_max``.
   - Bidirectional 1-step algebraic subgoal decomposition: inverts both
     left children ``b = exp(exp(a) - g)`` and right children
     ``a = Log(g + Log(b))`` over tiny known subtrees (sizes 0..2), mapping
     OOD size-7 targets onto strictly in-distribution size <= 6 subgoals.

2. **Size-Agnostic Flat Masked Diffusion (``RoPEMaskedDiffusion``):**
   - Strips ``size_emb`` and ``size_head`` from ``TreeDiffusion``.
   - Replaces learned absolute position embeddings (untrained at OOD slots)
     with Rotary Position Embeddings (RoPE) + padding-masked self-attention.
   - Evaluates both ``SizeAgent + RoPE-MDLM`` and ``OracleSize + RoPE-MDLM``
     to isolate size-prediction error from flat 1D diffusion OOD collapse.

3. **Variable-Size Subtree-Absorbing Tree-Expansion Diffusion
   (``TreeExpansionDiffusion``):**
   - Operates directly on variable-size partial binary trees ``T_t`` with
     nodes in ``{E, 1, x, HOLE}`` (ZERO fixed-size conditioning, ZERO 1D
     prefix position embeddings!).
   - Forward corruption: random-order subtree absorption back to a single
     root ``HOLE``.
   - Denoiser: bidirectional tree transformer with Dewey tree-path
     embeddings, depth, role, and optional bidirectional analytical subgoal
     inversion (exact ``L -> R`` and principal ``R -> L``) + ``eml_exact``
     pruning.
   - Inference: supports both (a) parallel multi-step Monte Carlo tree
     diffusion (with optional Gibbs subtree-remask refinement & SizeAgent
     reranking) and (b) confidence-ordered best-first any-order expansion
     (dynamically unmasking the lowest-entropy ``HOLE`` anywhere in the tree).
"""
from __future__ import annotations

import heapq
import math
from dataclasses import dataclass

import numpy as np
import torch
from torch import nn

from eml.decoder import E_, ONE_, X_, _autocast
from eml.decoder_improved import MEM_TOKENS, ProbeMemoryEncoder, RMSNorm, SwiGLU
from eml.decoder_residual import (
    K_ONE,
    K_X,
    N_PROBES,
    P_ONE,
    P_X,
    PATH_VOCAB,
    RESID_ABS_CAP,
    SubgoalProbeEncoder,
    _compute_right_subgoal,
    _safe_subgoal_features,
)
from eml.exact_eval import eml_exact
from eml.funclib import EXP_HI, EXP_LO, MAX_ABS, ZERO
from eml.rankers import FEAT, target_features
from eml.tree_diffusion import MASK_TOK, PAD_TOK, cosine_mask_prob, repair_to_valid_tree, sinusoidal_t_emb

# Token vocabulary for TreeExpansionDiffusion nodes: E=0, 1=1, x=2, HOLE=3, PAD=4
HOLE_TOK = 3
TREE_PAD_TOK = 4
TREE_VOCAB = 5


# =============================================================================
# 1. Analytical Bidirectional Subgoal Inversion Helpers
# =============================================================================

def compute_left_subgoal(b_val: np.ndarray, g_val: np.ndarray, g_ok: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Principal right-to-left analytical inverse of ``g = exp(a) - Log(b)``:
    ``exp(a) = g + Log(b)`` => ``a = Log(g + Log(b))`` (exact in Re(a), mod 2*pi*i in Im(a)).
    """
    ok = g_ok & np.isfinite(b_val) & (np.abs(b_val) >= ZERO) & (np.abs(b_val) < MAX_ABS)
    with np.errstate(all="ignore"):
        log_b = np.where(ok, np.log(np.where(ok, b_val, 1.0)), 0.0)
        arg = g_val + log_b
        ok = ok & np.isfinite(arg) & (np.abs(arg) >= ZERO) & (np.abs(arg) < MAX_ABS)
        a_goal = np.where(ok, np.log(np.where(ok, arg, 1.0)), 0.0)
        ok = ok & np.isfinite(a_goal) & (a_goal.real > EXP_LO) & (a_goal.real < EXP_HI) & (np.abs(a_goal) < RESID_ABS_CAP)
    return a_goal.astype(np.complex128), ok.astype(bool)


# =============================================================================
# 2. OOD-Capable Size-Prediction Agents
# =============================================================================

class ContinuousSizeAgent(nn.Module):
    """Lightweight heteroscedastic neural size regressor ``f -> (mu, log_sigma)``."""

    def __init__(self, d: int = 96, heads: int = 4, layers: int = 2):
        super().__init__()
        self.enc = ProbeMemoryEncoder(d=d, heads=heads, layers=layers)
        self.head = nn.Sequential(nn.Linear(d, d), nn.SiLU(), nn.Linear(d, 2))

    def forward(self, f: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        h = self.enc(f)[:, 0, :]
        out = self.head(h)
        mu = out[:, 0]
        log_sig = out[:, 1].clamp(-2.5, 2.0)
        return mu, log_sig


def train_size_agent(
    model: ContinuousSizeAgent,
    tr_feats: np.ndarray,
    tr_sizes: np.ndarray,
    steps: int = 800,
    batch: int = 256,
    lr: float = 2e-3,
    balance_power: float = 0.75,
    seed: int = 1,
) -> list[tuple[int, float]]:
    """Train ``ContinuousSizeAgent`` with inverse-frequency size balancing."""
    dev = next(model.parameters()).device
    f_all = torch.as_tensor(tr_feats, dtype=torch.float32)
    y_all = torch.as_tensor(tr_sizes, dtype=torch.float32)
    counts = np.bincount(tr_sizes, minlength=int(tr_sizes.max()) + 1).astype(np.float64)
    w = np.array([1.0 / (max(1.0, counts[s]) ** balance_power) for s in tr_sizes], dtype=np.float64)
    w /= w.sum()

    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-2)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, lr, total_steps=steps, pct_start=0.1 if steps >= 50 else 0.3)
    N = len(f_all)
    hist = []
    model.train()
    for step in range(steps):
        idx = rng.choice(N, size=batch, p=w)
        fb = f_all[idx].to(dev)
        yb = y_all[idx].to(dev)
        mu, log_sig = model(fb)
        inv_var = torch.exp(-2.0 * log_sig)
        nll = 0.5 * ((yb - mu) ** 2 * inv_var + 2.0 * log_sig)
        huber = nn.functional.smooth_l1_loss(mu, yb, beta=0.5)
        loss = 0.5 * nll.mean() + huber
        opt.zero_grad(set_to_none=True)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        sched.step()
        if step % 200 == 0 or step == steps - 1:
            hist.append((step, float(loss.item())))
    model.eval()
    return hist


class BidirectionalDecompSizeAgent:
    """Two-stage size agent: combines ``ContinuousSizeAgent`` with 1-step
    exact ``L -> R`` and principal ``R -> L`` algebraic decomposition over
    tiny training subtrees (sizes 0..``bank_max_size``).

    Maps OOD size-7 targets onto strictly in-distribution size ``<= 6``
    residual subgoals without any lookup table over target classes.
    """

    def __init__(self, reg_model: ContinuousSizeAgent, A, tr_rows: np.ndarray, bank_max_size: int = 2):
        self.reg = reg_model
        # Leaves (rows 0, 1: '1' and 'x') + minimal training trees of size <= bank_max_size
        small_rows = [0, 1] + [int(r) for r in tr_rows if A.size[r] <= bank_max_size]
        self.small_vals = A.vals[small_rows]
        self.small_sizes = A.size[small_rows].astype(np.int64)
        self.leaf_vals = A.vals[[0, 1]]

    @torch.no_grad()
    def predict(self, target_vals: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Return ``(est_size (N,), est_sigma (N,))`` for each target."""
        dev = next(self.reg.parameters()).device
        self.reg.eval()
        N = len(target_vals)
        direct_f = torch.as_tensor(target_features(target_vals), dtype=torch.float32, device=dev)
        d_mu, d_ls = self.reg(direct_f)
        d_mu_np = d_mu.cpu().numpy()
        d_sig_np = np.exp(d_ls.cpu().numpy())

        est_mu = np.zeros(N, dtype=np.float64)
        est_sig = np.zeros(N, dtype=np.float64)
        for i in range(N):
            g = target_vals[i]
            g_ok = np.isfinite(g) & (np.abs(g) < MAX_ABS)
            # Check exact leaf match first (size 0)
            if any(np.all(np.abs(g - lv) < 1e-9) for lv in self.leaf_vals):
                est_mu[i] = 0.0
                est_sig[i] = 0.1
                continue

            feats_list = []
            base_sz = []
            exact_hit = None

            # 1) Left-to-right decomposition: g = exp(a) - Log(b) => b = exp(exp(a) - g)
            for a_val, a_sz in zip(self.small_vals, self.small_sizes):
                if not ((a_val.real > EXP_LO).all() and (a_val.real < EXP_HI).all()):
                    continue
                b_goal, b_ok = _compute_right_subgoal(a_val, g, g_ok)
                if b_ok.all():
                    # Exact check against leaves only (size 0 -> exact size 1 + a_sz)
                    if any(np.all(np.abs(b_goal - lv) < 1e-7) for lv in self.leaf_vals):
                        cand_sz = 1 + int(a_sz)
                        exact_hit = cand_sz if exact_hit is None else min(exact_hit, cand_sz)
                    sf, _ = _safe_subgoal_features(b_goal, b_ok)
                    feats_list.append(sf)
                    base_sz.append(1 + int(a_sz))

            # 2) Right-to-left decomposition: g = exp(a) - Log(b) => a = Log(g + Log(b))
            for b_val, b_sz in zip(self.small_vals, self.small_sizes):
                if (np.abs(b_val) < ZERO).any():
                    continue
                a_goal, a_ok = compute_left_subgoal(b_val, g, g_ok)
                if a_ok.all():
                    if any(np.all(np.abs(a_goal - lv) < 1e-7) for lv in self.leaf_vals):
                        cand_sz = 1 + int(b_sz)
                        exact_hit = cand_sz if exact_hit is None else min(exact_hit, cand_sz)
                    sf, _ = _safe_subgoal_features(a_goal, a_ok)
                    feats_list.append(sf)
                    base_sz.append(1 + int(b_sz))

            if exact_hit is not None:
                est_mu[i] = float(exact_hit)
                est_sig[i] = 0.25
                continue

            if feats_list:
                bf = torch.as_tensor(np.stack(feats_list), dtype=torch.float32, device=dev)
                b_mu, b_ls = self.reg(bf)
                b_mu_np = b_mu.cpu().numpy()
                b_sig_np = np.exp(b_ls.cpu().numpy())
                # Total size = 1 + size(known_child) + predicted_size(residual_child)
                ests = np.asarray(base_sz, dtype=np.float64) + b_mu_np
                best_j = int(np.argmin(ests))
                est_mu[i] = float(ests[best_j])
                est_sig[i] = float(max(0.5, b_sig_np[best_j]))
            else:
                est_mu[i] = float(d_mu_np[i])
                est_sig[i] = float(max(0.5, d_sig_np[i]))
        return est_mu, est_sig

    def size_distribution(
        self,
        est_mu: float,
        est_sig: float,
        cand_sizes: list[int],
        floor_uniform: float = 0.10,
        ood_shift: float = 0.35,
    ) -> np.ndarray:
        """Convert continuous ``(est_mu, est_sig)`` into a probability distribution over ``cand_sizes``.

        Because ``ContinuousSizeAgent`` regresses toward the mean on size-6 subgoals
        (shrinking true 6 -> ~5.3), ``ood_shift`` calibrates the upper tail smoothly
        without hard-coding a discrete cutoff.
        """
        mu = est_mu + ood_shift
        sig = max(0.75, est_sig)
        sz = np.asarray(cand_sizes, dtype=np.float64)
        logw = -0.5 * ((sz - mu) / sig) ** 2
        logw -= logw.max()
        w = np.exp(logw)
        w /= w.sum()
        w = (1.0 - floor_uniform) * w + floor_uniform / len(cand_sizes)
        return w


# =============================================================================
# 3. Size-Agnostic Flat Masked Diffusion with RoPE (No size_emb, No learned pos)
# =============================================================================

def _apply_rope(q: torch.Tensor, k: torch.Tensor, base: float = 100.0) -> tuple[torch.Tensor, torch.Tensor]:
    """Apply 1D Rotary Position Embeddings to ``q, k`` of shape ``(B, H, T, D)``."""
    T, D = q.shape[2], q.shape[3]
    half = D // 2
    inv_freq = 1.0 / (base ** (torch.arange(0, half, device=q.device, dtype=torch.float32) / half))
    pos = torch.arange(T, device=q.device, dtype=torch.float32)
    freqs = torch.outer(pos, inv_freq)  # (T, half)
    cos = torch.cos(freqs)[None, None, :, :]
    sin = torch.sin(freqs)[None, None, :, :]

    def rot(x):
        x1, x2 = x[..., :half], x[..., half:2 * half]
        return torch.cat([x1 * cos - x2 * sin, x1 * sin + x2 * cos], dim=-1)

    return rot(q), rot(k)


class _RoPECrossAttnBlock(nn.Module):
    """Bidirectional self-attention with RoPE + cross-attention to target probe memory."""

    def __init__(self, d: int, heads: int):
        super().__init__()
        self.d = d
        self.heads = heads
        self.hd = d // heads
        self.norm1 = RMSNorm(d)
        self.qkv = nn.Linear(d, 3 * d, bias=False)
        self.proj = nn.Linear(d, d, bias=False)
        self.norm_c = RMSNorm(d)
        self.cross_attn = nn.MultiheadAttention(d, heads, dropout=0.0, batch_first=True)
        self.norm2 = RMSNorm(d)
        self.ffn = SwiGLU(d)

    def forward(self, x: torch.Tensor, mem: torch.Tensor, active_mask: torch.Tensor | None = None) -> torch.Tensor:
        B, T, D = x.shape
        h = self.norm1(x)
        q, k, v = self.qkv(h).chunk(3, dim=-1)
        q = q.view(B, T, self.heads, self.hd).transpose(1, 2)
        k = k.view(B, T, self.heads, self.hd).transpose(1, 2)
        v = v.view(B, T, self.heads, self.hd).transpose(1, 2)
        q, k = _apply_rope(q, k)

        attn_mask = None
        if active_mask is not None:
            # active_mask: (B, T) bool, True = valid token
            attn_mask = active_mask[:, None, None, :]  # broadcast to (B, H, T, T)
        sa = nn.functional.scaled_dot_product_attention(q, k, v, attn_mask=attn_mask)
        sa = sa.transpose(1, 2).reshape(B, T, D)
        x = x + self.proj(sa)

        hc = self.norm_c(x)
        ca, _ = self.cross_attn(hc, mem, mem, need_weights=False)
        x = x + ca
        return x + self.ffn(self.norm2(x))


class RoPEMaskedDiffusion(nn.Module):
    """Size-agnostic flat MDLM over prefix strings.

    Removes ``size_emb``, ``size_head``, and learned absolute ``pos`` embeddings
    so there are ZERO untrained parameters at OOD lengths (e.g. L=15 for size 7).
    """

    def __init__(self, d: int = 128, layers: int = 3, heads: int = 4):
        super().__init__()
        self.d = d
        self.probe_enc = ProbeMemoryEncoder(d=d, heads=heads, layers=2)
        self.tok = nn.Embedding(5, d)  # E, 1, x, MASK, PAD
        self.time_mlp = nn.Sequential(nn.Linear(d, d), nn.SiLU(), nn.Linear(d, d))
        # Relative boundary flags: is_first (root), is_last (final leaf), interior
        self.boundary_emb = nn.Embedding(3, d)
        self.blocks = nn.ModuleList([_RoPECrossAttnBlock(d, heads) for _ in range(layers)])
        self.norm = RMSNorm(d)
        self.out = nn.Linear(d, 3)

    def encode_target(self, f: torch.Tensor) -> torch.Tensor:
        return self.probe_enc(f)

    def forward_with_mem(
        self,
        mem: torch.Tensor,
        x_t: torch.Tensor,
        t: torch.Tensor,
        active_mask: torch.Tensor,
    ) -> torch.Tensor:
        B, T = x_t.shape
        t_emb = self.time_mlp(sinusoidal_t_emb(t, self.d))[:, None, :]
        # Boundary indicator independent of absolute size
        lengths = active_mask.sum(dim=1)  # (B,)
        pos_ids = torch.arange(T, device=x_t.device)[None, :]
        bnd = torch.zeros((B, T), dtype=torch.long, device=x_t.device)
        bnd = torch.where(pos_ids == 0, torch.ones_like(bnd), bnd)
        bnd = torch.where(pos_ids == (lengths[:, None] - 1).clamp(min=0), torch.full_like(bnd, 2), bnd)

        x = self.tok(x_t) + self.boundary_emb(bnd) + t_emb + mem[:, :1, :]
        for blk in self.blocks:
            x = blk(x, mem, active_mask=active_mask)
        return self.out(self.norm(x))

    def forward(self, f: torch.Tensor, x_t: torch.Tensor, t: torch.Tensor, active_mask: torch.Tensor) -> torch.Tensor:
        mem = self.encode_target(f)
        return self.forward_with_mem(mem, x_t, t, active_mask)


def rope_diffusion_loss(
    model: RoPEMaskedDiffusion,
    f: torch.Tensor,
    x0: torch.Tensor,
    active: torch.Tensor,
    gen: torch.Generator | None = None,
) -> torch.Tensor:
    B = x0.shape[0]
    dev = f.device
    m = int(active.sum(1).max())
    x0_m = x0[:, :m]
    act_m = active[:, :m]

    u = torch.rand((B,), device=dev, generator=gen)
    t = 0.02 + 0.98 * u
    p_mask = cosine_mask_prob(t)[:, None]
    rand_u = torch.rand((B, m), device=dev, generator=gen)
    masked = act_m & (rand_u < p_mask)
    no_mask = masked.sum(dim=1) == 0
    if no_mask.any():
        for b in torch.nonzero(no_mask, as_tuple=True)[0]:
            L = int(act_m[b].sum())
            idx = int(torch.randint(L, (1,), device=dev, generator=gen).item())
            masked[b, idx] = True

    x_t = torch.where(masked, torch.full_like(x0_m, MASK_TOK), x0_m)
    logits = model(f, x_t, t, act_m)
    tgt = torch.where(masked, x0_m, torch.full_like(x0_m, -100))
    ce = nn.functional.cross_entropy(logits.reshape(-1, 3).float(), tgt.reshape(-1), reduction="none", ignore_index=-100)
    ce = ce.view(B, m)
    weight = 1.0 / p_mask.clamp(min=0.2)
    return (ce * masked.float() * weight).sum() / masked.float().sum().clamp(min=1.0)


def train_rope_diffusion(
    model: RoPEMaskedDiffusion,
    feats: np.ndarray,
    x0_all: torch.Tensor,
    act_all: torch.Tensor,
    steps: int = 1200,
    batch: int = 256,
    lr: float = 1.5e-3,
    seed: int = 1,
    heldout: tuple | None = None,
    log_every: int = 400,
    keep_best: bool = True,
    log=print,
) -> list:
    dev = next(model.parameters()).device
    f_all = torch.as_tensor(feats, dtype=torch.float32)
    torch.manual_seed(seed)
    g_idx = torch.Generator().manual_seed(seed)
    g_noise = torch.Generator(device=dev).manual_seed(seed + 99)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, lr, total_steps=steps, pct_start=0.05 if steps >= 100 else 0.3)
    hist, run = [], []
    best = (float("inf"), None, -1)
    model.train()
    M = len(f_all)
    for s in range(steps):
        idx = torch.randint(M, (batch,), generator=g_idx)
        with _autocast(dev):
            loss = rope_diffusion_loss(model, f_all[idx].to(dev), x0_all[idx].to(dev), act_all[idx].to(dev), gen=g_noise)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        sched.step()
        run.append(loss.detach())
        if s % log_every == 0 or s == steps - 1:
            tl = torch.stack(run).mean().item()
            run = []
            hl = None
            if heldout is not None:
                model.eval()
                with torch.no_grad():
                    hf, hx, ha = heldout
                    gh = torch.Generator(device=dev).manual_seed(123)
                    hl = float(rope_diffusion_loss(model, hf.to(dev), hx.to(dev), ha.to(dev), gen=gh).item())
                model.train()
            hist.append((s, tl, hl))
            log(f"    [rope-diff] step {s}: loss {tl:.4f}" + ("" if hl is None else f", held-out {hl:.4f}"))
            if keep_best and hl is not None and hl < best[0]:
                best = (hl, {k: v.detach().clone() for k, v in model.state_dict().items()}, s)
    if keep_best and best[1] is not None:
        model.load_state_dict(best[1])
        log(f"    [rope-diff] kept step {best[2]} (held-out {best[0]:.4f})")
    model.eval()
    return hist


@torch.no_grad()
def sample_rope_diffusion(
    model: RoPEMaskedDiffusion,
    feats: np.ndarray,
    size_weights_per_target: list[dict[int, float]],
    n_samples: int = 300,
    diff_steps: int = 6,
    temp: float = 1.1,
    batch_samples: int = 192,
    seed: int = 0,
) -> list[tuple[np.ndarray, list[tuple[int, ...]]]]:
    """Sample from ``RoPEMaskedDiffusion`` using external per-target size weights
    (from either ``BidirectionalDecompSizeAgent`` or Oracle)."""
    dev = next(model.parameters()).device
    gen = torch.Generator(device=dev).manual_seed(seed)
    f_t = torch.as_tensor(feats, dtype=torch.float32, device=dev)
    mem_all = model.encode_target(f_t)
    was = model.training
    model.eval()
    out = []
    for t_idx in range(len(feats)):
        mem_1 = mem_all[t_idx:t_idx + 1]
        sw = size_weights_per_target[t_idx]
        cand_sizes = sorted(sw.keys())
        weights = np.array([sw[s] for s in cand_sizes], dtype=np.float64)
        weights /= weights.sum()
        log_sw = {s: math.log(max(1e-8, float(w))) for s, w in zip(cand_sizes, weights)}

        seen: dict[tuple[int, ...], float] = {}
        ordered_toks, ordered_lps = [], []
        draws, draw_limit, round_idx = 0, max(n_samples * 3, batch_samples), 0
        while len(ordered_toks) < n_samples and draws < draw_limit:
            B = min(batch_samples, draw_limit - draws)
            draws += B
            cur_temp = temp * (1.0 + 0.15 * min(round_idx, 4))
            round_idx += 1
            rng_np = np.random.default_rng(seed + t_idx * 1009 + draws)
            chosen_sizes = rng_np.choice(cand_sizes, size=B, p=weights)

            for sz_n in cand_sizes:
                sub_idx = np.flatnonzero(chosen_sizes == sz_n)
                if len(sub_idx) == 0:
                    continue
                Bs = len(sub_idx)
                L = 2 * sz_n + 1
                x = torch.full((Bs, L), MASK_TOK, dtype=torch.long, device=dev)
                if sz_n >= 1:
                    x[:, 0] = E_
                act = torch.ones((Bs, L), dtype=torch.bool, device=dev)
                mem_b = mem_1.expand(Bs, -1, -1)

                last_lps = None
                for step in range(diff_steps, 0, -1):
                    t_cur = step / diff_steps
                    t_next = (step - 1) / diff_steps
                    t_vec = torch.full((Bs,), t_cur, dtype=torch.float32, device=dev)
                    logits = model.forward_with_mem(mem_b, x, t_vec, act).float()
                    if sz_n >= 1:
                        logits[:, 0, ONE_] = -1e9
                        logits[:, 0, X_] = -1e9
                    logits[:, L - 1, E_] = -1e9
                    last_lps = torch.log_softmax(logits, dim=-1)
                    probs = torch.softmax(logits / max(cur_temp, 1e-4), dim=-1)
                    sampled = torch.multinomial(probs.view(-1, 3), 1, generator=gen).view(Bs, L)
                    conf = last_lps.gather(-1, sampled[:, :, None]).squeeze(-1)

                    is_masked = (x == MASK_TOK)
                    if step == 1:
                        x = torch.where(is_masked, sampled, x)
                    else:
                        frac = 1.0 - (1.0 - math.cos(0.5 * math.pi * t_next)) / max(1e-6, 1.0 - math.cos(0.5 * math.pi * t_cur))
                        for r_i in range(Bs):
                            m_pos = torch.nonzero(is_masked[r_i], as_tuple=True)[0]
                            if len(m_pos) == 0:
                                continue
                            k_unmask = max(1, int(round(frac * len(m_pos))))
                            top_idx = torch.topk(conf[r_i, m_pos], k=min(k_unmask, len(m_pos))).indices
                            x[r_i, m_pos[top_idx]] = sampled[r_i, m_pos[top_idx]]

                x_np = x.cpu().numpy()
                lp_np = last_lps.cpu().numpy()
                for b_i in range(Bs):
                    tup, seq_lp = repair_to_valid_tree(x_np[b_i], lp_np[b_i], sz_n)
                    # Length-normalized score + mild size prior so OOD length isn't penalized by L
                    score = seq_lp / L + 0.25 * log_sw[sz_n]
                    if tup not in seen:
                        seen[tup] = score
                        ordered_toks.append(tup)
                        ordered_lps.append(score)
                        if len(ordered_toks) >= n_samples:
                            break
                if len(ordered_toks) >= n_samples:
                    break
        order = np.argsort(-np.asarray(ordered_lps, dtype=np.float64), kind="stable")[:n_samples]
        out.append((
            np.asarray([ordered_lps[i] for i in order], dtype=np.float64),
            [ordered_toks[i] for i in order],
        ))
    model.train(was)
    return out


# =============================================================================
# 4. Variable-Size Subtree-Absorbing Tree-Expansion Diffusion (NO Fixed Size!)
# =============================================================================

@dataclass(frozen=True)
class PartialTree:
    """Compact immutable representation of a partial EML binary tree.

    Stored as a prefix tuple over ``{E_=0, ONE_=1, X_=2, HOLE_TOK=3}`` where
    every ``HOLE_TOK`` behaves syntactically like a leaf placeholder that can
    expand into ``E(HOLE, HOLE)`` or resolve into ``1`` / ``x``.
    """
    toks: tuple[int, ...]  # valid prefix string over {E, 1, x, HOLE}


# Target-independent cache for exact bottom-up evaluation of complete subtrees:
# subtree_toks -> (is_valid, val_arr_or_None, k_arr_or_None)
_SUBTREE_VAL_CACHE: dict[tuple[int, ...], tuple[bool, np.ndarray | None, np.ndarray | None]] = {
    (ONE_,): (True, P_ONE, K_ONE),
    (X_,): (True, P_X, K_X),
}


def _eval_complete_subtree(toks_slice: tuple[int, ...]) -> tuple[bool, np.ndarray | None, np.ndarray | None]:
    """Memoized bottom-up exact evaluation of a complete EML subtree (no HOLEs)."""
    hit = _SUBTREE_VAL_CACHE.get(toks_slice)
    if hit is not None:
        return hit
    # Recursive split at root E_
    l_end = _subtree_end(toks_slice, 1)
    ok_l, vl, kl = _eval_complete_subtree(toks_slice[1:l_end])
    if not ok_l or not ((vl.real > EXP_LO).all() and (vl.real < EXP_HI).all()):
        res = (False, None, None)
    else:
        ok_r, vr, kr = _eval_complete_subtree(toks_slice[l_end:])
        if not ok_r or (np.abs(vr) < ZERO).any():
            res = (False, None, None)
        else:
            with np.errstate(all="ignore"):
                vp, kp, amb, _ = eml_exact(vl, kl, vr, kr)
            if amb.any() or (not np.isfinite(vp).all()) or (np.abs(vp) >= MAX_ABS).any():
                res = (False, None, None)
            else:
                res = (True, vp, kp)
    if len(_SUBTREE_VAL_CACHE) < 250_000:
        _SUBTREE_VAL_CACHE[toks_slice] = res
    return res


def _batch_safe_subgoal_features(vals_2d: np.ndarray, ok_2d: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Vectorized ``_safe_subgoal_features`` for ``(M, 8)`` complex arrays -> ``(M, 32)``, ``(M, 1)``."""
    M = vals_2d.shape[0]
    valid = ok_2d & np.isfinite(vals_2d) & (np.abs(vals_2d) < RESID_ABS_CAP)
    safe = np.where(valid, vals_2d, 0.0 + 0.0j)
    a = np.abs(safe)
    feat = np.empty((M, FEAT), dtype=np.float32)
    feat[:, 0:8] = np.arcsinh(safe.real)
    feat[:, 8:16] = np.arcsinh(safe.imag)
    feat[:, 16:24] = np.log(a + 1e-12) / 10.0
    feat[:, 24:32] = np.angle(safe) / np.pi
    bad = ~ok_2d
    if bad.any():
        feat[:, 0:8][bad] = 0.0
        feat[:, 8:16][bad] = 0.0
        feat[:, 16:24][bad] = 0.0
        feat[:, 24:32][bad] = 0.0
    ok_frac = ok_2d.mean(axis=1, keepdims=True).astype(np.float32)
    return feat, ok_frac


def check_partial_tree_dead(toks: tuple[int, ...]) -> bool:
    """Fast O(M) validity check for a partial tree using ``_SUBTREE_VAL_CACHE`` (no subgoal features)."""
    M = len(toks)
    # Build spans & complete flags bottom-up via explicit stack
    left = [-1] * M
    right = [-1] * M
    end_idx = [0] * M
    stack = [(-1, 0)]
    for i, tk in enumerate(toks):
        p_idx, r_cur = stack.pop()
        if p_idx >= 0:
            if r_cur == 1:
                left[p_idx] = i
            else:
                right[p_idx] = i
        if tk == E_:
            stack.append((i, 2))
            stack.append((i, 1))
    complete = [False] * M
    for i in range(M - 1, -1, -1):
        tk = toks[i]
        if tk == ONE_ or tk == X_:
            complete[i] = True
            end_idx[i] = i + 1
        elif tk == HOLE_TOK:
            end_idx[i] = i + 1
        else:
            li, ri = left[i], right[i]
            end_idx[i] = end_idx[ri]
            if complete[li] and complete[ri]:
                ok, _, _ = _eval_complete_subtree(toks[i:end_idx[i]])
                if not ok:
                    return True
                complete[i] = True
            else:
                if complete[li]:
                    ok_l, vl, _ = _eval_complete_subtree(toks[li:end_idx[li]])
                    if (not ok_l) or not ((vl.real > EXP_LO).all() and (vl.real < EXP_HI).all()):
                        return True
                if complete[ri]:
                    ok_r, vr, _ = _eval_complete_subtree(toks[ri:end_idx[ri]])
                    if (not ok_r) or (np.abs(vr) < ZERO).any():
                        return True
    return False


def parse_partial_tree(
    toks: tuple[int, ...] | list[int],
    root_vals: np.ndarray | None = None,
    use_exec: bool = True,
    max_cap: int = 32,
) -> dict:
    """Parse a partial tree (prefix string over ``{E, 1, x, HOLE}``) into:
    - structural node coordinates: ``depth``, ``role``, ``path`` (Dewey code), ``parent``, ``left``, ``right``
    - ``n_internal`` (count of ``E`` nodes), ``hole_indices``
    - if ``use_exec`` and ``root_vals`` is given:
      - memoized bottom-up exact evaluation via ``_SUBTREE_VAL_CACHE`` -> ``dead`` flag
      - top-down bidirectional subgoal propagation (``L -> R`` exact + ``R -> L`` principal)
      - vectorized ``sub_f (M, 32)``, ``sub_ok (M, 1)``, ``sub_dir (M,)``, ``eval_f (M, 32)``, ``eval_ok (M, 1)``
    """
    toks_tup = toks if isinstance(toks, tuple) else tuple(toks)
    M = len(toks_tup)
    depth = np.zeros(M, dtype=np.int64)
    role = np.zeros(M, dtype=np.int64)
    path = np.zeros(M, dtype=np.int64)
    parent = np.full(M, -1, dtype=np.int64)
    left = np.full(M, -1, dtype=np.int64)
    right = np.full(M, -1, dtype=np.int64)

    cap = max_cap - 1
    stack = [(-1, 0, 0, 1)]
    n_internal = 0
    hole_indices = []
    for i, tk in enumerate(toks_tup):
        p_idx, r_cur, d_cur, p_cur = stack.pop()
        depth[i] = min(d_cur, cap)
        role[i] = r_cur
        path[i] = p_cur % PATH_VOCAB
        parent[i] = p_idx
        if p_idx >= 0:
            if r_cur == 1:
                left[p_idx] = i
            else:
                right[p_idx] = i
        if tk == E_:
            n_internal += 1
            nd = min(d_cur + 1, cap)
            lp = ((p_cur << 1) & (PATH_VOCAB - 1)) | 0
            rp = ((p_cur << 1) & (PATH_VOCAB - 1)) | 1
            if lp == 0:
                lp = 2
            if rp == 0:
                rp = 3
            stack.append((i, 2, nd, rp))
            stack.append((i, 1, nd, lp))
        elif tk == HOLE_TOK:
            hole_indices.append(i)

    res = {
        "toks": np.asarray(toks_tup, dtype=np.int64),
        "depth": depth,
        "role": role,
        "path": path,
        "parent": parent,
        "left": left,
        "right": right,
        "n_internal": n_internal,
        "hole_indices": hole_indices,
        "dead": False,
    }
    if not use_exec or root_vals is None:
        return res

    # Memoized bottom-up exact evaluation
    complete = np.zeros(M, dtype=bool)
    end_idx = [0] * M
    vals = [None] * M
    dead = False

    for i in range(M - 1, -1, -1):
        tk = toks_tup[i]
        if tk == ONE_:
            complete[i] = True
            end_idx[i] = i + 1
            vals[i] = P_ONE
        elif tk == X_:
            complete[i] = True
            end_idx[i] = i + 1
            vals[i] = P_X
        elif tk == HOLE_TOK:
            end_idx[i] = i + 1
        else:
            li, ri = int(left[i]), int(right[i])
            end_idx[i] = end_idx[ri]
            if complete[li] and complete[ri]:
                ok, vp, _ = _eval_complete_subtree(toks_tup[i:end_idx[i]])
                if not ok:
                    dead = True
                    break
                complete[i] = True
                vals[i] = vp
            else:
                if complete[li]:
                    vl = vals[li]
                    if not ((vl.real > EXP_LO).all() and (vl.real < EXP_HI).all()):
                        dead = True
                        break
                if complete[ri]:
                    vr = vals[ri]
                    if (np.abs(vr) < ZERO).any():
                        dead = True
                        break

    res["dead"] = dead
    if dead:
        res.update(
            sub_f=np.zeros((M, FEAT), dtype=np.float32),
            sub_ok=np.zeros((M, 1), dtype=np.float32),
            sub_dir=np.zeros(M, dtype=np.int64),
            eval_f=np.zeros((M, FEAT), dtype=np.float32),
            eval_ok=np.zeros((M, 1), dtype=np.float32),
        )
        return res

    # Top-down bidirectional subgoal propagation (collect arrays, then vectorize feature encoding!)
    root_ok = np.isfinite(root_vals) & (np.abs(root_vals) < MAX_ABS)
    goal_vals = np.zeros((M, N_PROBES), dtype=np.complex128)
    goal_oks = np.zeros((M, N_PROBES), dtype=bool)
    eval_vals = np.zeros((M, N_PROBES), dtype=np.complex128)
    eval_oks = np.zeros((M, N_PROBES), dtype=bool)
    sub_dir = np.zeros(M, dtype=np.int64)

    goal_vals[0] = root_vals.astype(np.complex128)
    goal_oks[0] = root_ok
    has_goal = np.zeros(M, dtype=bool)
    has_goal[0] = True

    for i in range(M):
        if complete[i]:
            eval_vals[i] = vals[i]
            eval_oks[i] = True
        if toks_tup[i] == E_:
            li, ri = int(left[i]), int(right[i])
            g_i = goal_vals[i]
            gok_i = goal_oks[i]
            if complete[ri] and has_goal[i]:
                a_goal, a_ok = compute_left_subgoal(vals[ri], g_i, gok_i)
                goal_vals[li] = a_goal
                goal_oks[li] = a_ok
                has_goal[li] = True
                sub_dir[li] = 2
            elif has_goal[i]:
                goal_vals[li] = g_i
                goal_oks[li] = gok_i
                has_goal[li] = True
                sub_dir[li] = 0

            if complete[li] and has_goal[i]:
                b_goal, b_ok = _compute_right_subgoal(vals[li], g_i, gok_i)
                goal_vals[ri] = b_goal
                goal_oks[ri] = b_ok
                has_goal[ri] = True
                sub_dir[ri] = 1
            elif has_goal[i]:
                goal_vals[ri] = g_i
                goal_oks[ri] = False
                has_goal[ri] = True
                sub_dir[ri] = 0

    sub_f, sub_ok = _batch_safe_subgoal_features(goal_vals, goal_oks)
    eval_f, eval_ok = _batch_safe_subgoal_features(eval_vals, eval_oks)
    res.update(sub_f=sub_f, sub_ok=sub_ok, sub_dir=sub_dir, eval_f=eval_f, eval_ok=eval_ok)
    return res


def expand_hole_in_prefix(toks: tuple[int, ...], hole_idx: int, new_tok: int) -> tuple[int, ...]:
    """Replace ``HOLE_TOK`` at ``hole_idx`` with ``1``, ``x``, or ``(E_, HOLE_TOK, HOLE_TOK)``."""
    if new_tok == E_:
        return toks[:hole_idx] + (E_, HOLE_TOK, HOLE_TOK) + toks[hole_idx + 1:]
    return toks[:hole_idx] + (new_tok,) + toks[hole_idx + 1:]


def expand_multiple_holes(toks: tuple[int, ...], replacements: dict[int, int]) -> tuple[int, ...]:
    """Simultaneously expand/resolve multiple ``HOLE_TOK`` indices in one parallel diffusion step."""
    out = []
    for i, tk in enumerate(toks):
        if i in replacements:
            nt = replacements[i]
            if nt == E_:
                out.extend((E_, HOLE_TOK, HOLE_TOK))
            else:
                out.append(nt)
        else:
            out.append(tk)
    return tuple(out)


def _subtree_end(seq: list[int] | tuple[int, ...], start: int) -> int:
    """Return exclusive end index of the subtree starting at ``start`` in prefix ``seq``."""
    need = 1
    i = start
    while need > 0:
        if seq[i] == E_:
            need += 1
        else:
            need -= 1
        i += 1
    return i


def sample_corrupted_partial_tree(
    full_seq: list[int] | tuple[int, ...],
    rng: np.random.Generator,
    order_mode: str = "random",
) -> tuple[tuple[int, ...], dict[int, int]]:
    """Forward subtree-absorption corruption of ``full_seq`` into a variable-size partial tree.

    Starting from a single root ``HOLE`` pointing to index ``0`` of ``full_seq``,
    reveals ``k ~ Uniform(0, len(full_seq) - 1)`` nodes in random frontier order
    (or mixed random/breadth-first/left-first/right-first order).

    Returns ``(partial_toks, hole_targets)`` where ``hole_targets[pos]`` is the
    ground-truth token in ``{E_, ONE_, X_}`` at each ``HOLE`` position ``pos``.
    """
    L = len(full_seq)
    # Number of reveal steps in [0, L-1]; k=0 => single root HOLE!
    k_reveals = int(rng.integers(0, L))
    # Choose corruption schedule:
    # - 40% uniform random frontier (matches parallel multi-step diffusion)
    # - 30% random-side DFS (flips coin at each E to complete L or R first -> rich L->R & R->L subgoals!)
    # - 15% leftmost-first (pure L->R subgoal chain)
    # - 15% rightmost-first (pure R->L subgoal chain)
    if order_mode == "mixed":
        u_mode = rng.random()
        if u_mode < 0.40:
            sched = "random"
        elif u_mode < 0.70:
            sched = "dfs_coin"
        elif u_mode < 0.85:
            sched = "left"
        else:
            sched = "right"
    else:
        sched = order_mode

    # Represent partial tree as list of (tok, orig_idx_in_full_seq)
    nodes: list[tuple[int, int]] = [(HOLE_TOK, 0)]
    # Stack of preferred hole orig_indices for dfs_coin
    dfs_stack: list[int] = [0]
    for _ in range(k_reveals):
        holes = [i for i, (tk, _) in enumerate(nodes) if tk == HOLE_TOK]
        if not holes:
            break
        if sched == "left":
            pick = holes[0]
        elif sched == "right":
            pick = holes[-1]
        elif sched == "dfs_coin":
            pick = None
            while dfs_stack:
                want_orig = dfs_stack.pop()
                for hi in holes:
                    if nodes[hi][1] == want_orig:
                        pick = hi
                        break
                if pick is not None:
                    break
            if pick is None:
                pick = holes[int(rng.integers(0, len(holes)))]
        else:
            pick = holes[int(rng.integers(0, len(holes)))]
        _, orig_i = nodes[pick]
        true_tok = int(full_seq[orig_i])
        if true_tok == E_:
            left_orig = orig_i + 1
            right_orig = _subtree_end(full_seq, left_orig)
            nodes[pick:pick + 1] = [(E_, orig_i), (HOLE_TOK, left_orig), (HOLE_TOK, right_orig)]
            if sched == "dfs_coin":
                if rng.random() < 0.5:
                    dfs_stack.extend([right_orig, left_orig])  # pop left first
                else:
                    dfs_stack.extend([left_orig, right_orig])  # pop right first
        else:
            nodes[pick] = (true_tok, orig_i)

    partial_toks = tuple(tk for tk, _ in nodes)
    hole_targets = {i: int(full_seq[orig_i]) for i, (tk, orig_i) in enumerate(nodes) if tk == HOLE_TOK}
    return partial_toks, hole_targets


class _TreeBidirectionalBlock(nn.Module):
    """Bidirectional tree self-attention with structural pair bias + probe cross-attention."""

    def __init__(self, d: int, heads: int):
        super().__init__()
        self.d = d
        self.heads = heads
        self.hd = d // heads
        self.norm1 = RMSNorm(d)
        self.qkv = nn.Linear(d, 3 * d, bias=False)
        self.proj = nn.Linear(d, d, bias=False)
        # Pairwise tree relation bias: 0=other, 1=self, 2=parent->child, 3=child->parent, 4=sibling
        self.rel_bias = nn.Embedding(5, heads)
        self.norm_c = RMSNorm(d)
        self.cross_attn = nn.MultiheadAttention(d, heads, dropout=0.0, batch_first=True)
        self.norm2 = RMSNorm(d)
        self.ffn = SwiGLU(d)

    def forward(
        self,
        x: torch.Tensor,
        mem: torch.Tensor,
        rel_mat: torch.Tensor,
        active_mask: torch.Tensor,
    ) -> torch.Tensor:
        B, T, D = x.shape
        h = self.norm1(x)
        q, k, v = self.qkv(h).chunk(3, dim=-1)
        q = q.view(B, T, self.heads, self.hd).transpose(1, 2)
        k = k.view(B, T, self.heads, self.hd).transpose(1, 2)
        v = v.view(B, T, self.heads, self.hd).transpose(1, 2)

        # Additive attention bias (B, H, T, T) from pairwise tree edges + padding mask
        bias = self.rel_bias(rel_mat).permute(0, 3, 1, 2)  # (B, H, T, T)
        pad_mask = (~active_mask)[:, None, None, :]        # (B, 1, 1, T)
        bias = bias.masked_fill(pad_mask, -1e9)

        sa = nn.functional.scaled_dot_product_attention(q, k, v, attn_mask=bias)
        sa = sa.transpose(1, 2).reshape(B, T, D)
        x = x + self.proj(sa)

        hc = self.norm_c(x)
        ca, _ = self.cross_attn(hc, mem, mem, need_weights=False)
        x = x + ca
        return x + self.ffn(self.norm2(x))


def build_tree_rel_matrix(parent: np.ndarray, T: int) -> np.ndarray:
    """Build ``(T, T)`` pairwise tree relation IDs for a single partial tree in O(M):
    0=other, 1=self, 2=parent->child (i is parent of j), 3=child->parent, 4=sibling.
    """
    M = len(parent)
    rel = np.zeros((T, T), dtype=np.int64)
    first_child: dict[int, int] = {}
    for i in range(M):
        rel[i, i] = 1
        p = int(parent[i])
        if p >= 0:
            rel[p, i] = 2
            rel[i, p] = 3
            sib = first_child.get(p)
            if sib is None:
                first_child[p] = i
            else:
                rel[sib, i] = 4
                rel[i, sib] = 4
    return rel


class TreeExpansionDiffusion(nn.Module):
    """Variable-Size Subtree-Absorbing / Parallel Tree-Expansion Diffusion Transformer.

    - NO fixed target-size embedding (``size_emb``) and NO 1D prefix position embedding!
    - Every node in the partial tree is embedded by:
      ``tok + depth + role + Dewey path + optional bidirectional execution subgoal & evaluated value``
    - Bidirectional tree self-attention with explicit parent/child/sibling edge biases
      and cross-attention to the root ``ProbeMemoryEncoder`` memory.
    - Predicts ``{E (expand), 1, x}`` in parallel for every ``HOLE`` node.
    """

    def __init__(
        self,
        d: int = 128,
        layers: int = 3,
        heads: int = 4,
        struct_cap: int = 32,
        use_exec: bool = True,
    ):
        super().__init__()
        self.d = d
        self.layers = layers
        self.heads = heads
        self.struct_cap = struct_cap
        self.use_exec = use_exec

        self.probe_enc = ProbeMemoryEncoder(d=d, heads=heads, layers=2)
        self.tok = nn.Embedding(TREE_VOCAB, d)
        self.emb_depth = nn.Embedding(struct_cap, d)
        self.emb_role = nn.Embedding(4, d)
        self.emb_path = nn.Embedding(PATH_VOCAB, d)

        if use_exec:
            self.sub_enc = SubgoalProbeEncoder(d=d)
            self.eval_enc = SubgoalProbeEncoder(d=d)
            self.emb_sub_dir = nn.Embedding(4, d)

        self.blocks = nn.ModuleList([_TreeBidirectionalBlock(d, heads) for _ in range(layers)])
        self.norm = RMSNorm(d)
        self.out = nn.Linear(d, 3)  # logits over {E, 1, x}

    def encode_target(self, f: torch.Tensor) -> torch.Tensor:
        return self.probe_enc(f)

    def forward_with_mem(
        self,
        mem: torch.Tensor,
        toks: torch.Tensor,
        depth: torch.Tensor,
        role: torch.Tensor,
        path: torch.Tensor,
        rel_mat: torch.Tensor,
        active_mask: torch.Tensor,
        sub_f: torch.Tensor | None = None,
        sub_ok: torch.Tensor | None = None,
        sub_dir: torch.Tensor | None = None,
        eval_f: torch.Tensor | None = None,
        eval_ok: torch.Tensor | None = None,
    ) -> torch.Tensor:
        x = (
            self.tok(toks)
            + self.emb_depth(depth.clamp(0, self.struct_cap - 1))
            + self.emb_role(role.clamp(0, 3))
            + self.emb_path(path.clamp(0, PATH_VOCAB - 1))
            + mem[:, :1, :]
        )
        if self.use_exec and sub_f is not None:
            x = x + self.sub_enc(sub_f, sub_ok) + self.eval_enc(eval_f, eval_ok) + self.emb_sub_dir(sub_dir.clamp(0, 3))
        for blk in self.blocks:
            x = blk(x, mem, rel_mat=rel_mat, active_mask=active_mask)
        return self.out(self.norm(x))


def collate_partial_trees(parsed_list: list[dict], use_exec: bool = True, dev=None) -> dict[str, torch.Tensor]:
    """Collate a list of ``parse_partial_tree`` outputs into padded batch tensors."""
    B = len(parsed_list)
    T = max(len(p["toks"]) for p in parsed_list)
    toks = np.full((B, T), TREE_PAD_TOK, dtype=np.int64)
    depth = np.zeros((B, T), dtype=np.int64)
    role = np.full((B, T), 3, dtype=np.int64)
    path = np.zeros((B, T), dtype=np.int64)
    rel = np.zeros((B, T, T), dtype=np.int64)
    active = np.zeros((B, T), dtype=bool)

    if use_exec:
        sub_f = np.zeros((B, T, FEAT), dtype=np.float32)
        sub_ok = np.zeros((B, T, 1), dtype=np.float32)
        sub_dir = np.zeros((B, T), dtype=np.int64)
        eval_f = np.zeros((B, T, FEAT), dtype=np.float32)
        eval_ok = np.zeros((B, T, 1), dtype=np.float32)

    for b, p in enumerate(parsed_list):
        M = len(p["toks"])
        toks[b, :M] = p["toks"]
        depth[b, :M] = p["depth"]
        role[b, :M] = p["role"]
        path[b, :M] = p["path"]
        rel[b] = build_tree_rel_matrix(p["parent"], T)
        active[b, :M] = True
        if use_exec:
            sub_f[b, :M] = p["sub_f"]
            sub_ok[b, :M] = p["sub_ok"]
            sub_dir[b, :M] = p["sub_dir"]
            eval_f[b, :M] = p["eval_f"]
            eval_ok[b, :M] = p["eval_ok"]

    out = {
        "toks": torch.from_numpy(toks),
        "depth": torch.from_numpy(depth),
        "role": torch.from_numpy(role),
        "path": torch.from_numpy(path),
        "rel": torch.from_numpy(rel),
        "active": torch.from_numpy(active),
    }
    if use_exec:
        out["sub_f"] = torch.from_numpy(sub_f)
        out["sub_ok"] = torch.from_numpy(sub_ok)
        out["sub_dir"] = torch.from_numpy(sub_dir)
        out["eval_f"] = torch.from_numpy(eval_f)
        out["eval_ok"] = torch.from_numpy(eval_ok)
    if dev is not None:
        out = {k: v.to(dev) for k, v in out.items()}
    return out


def prebuild_tree_expansion_dataset(
    seqs: list[list[int]],
    root_vals: np.ndarray,
    use_exec: bool = True,
    samples_per_tree: int = 4,
    order_mode: str = "mixed",
    seed: int = 42,
) -> dict[str, torch.Tensor]:
    """Pre-sample corrupted partial trees + exact bidirectional execution subgoals
    for fast vectorized training of ``TreeExpansionDiffusion``."""
    rng = np.random.default_rng(seed)
    N_tot = len(seqs) * samples_per_tree
    root_feats_base = target_features(root_vals)

    parsed_all = []
    targets_all = []
    feat_idx = np.empty(N_tot, dtype=np.int64)
    k = 0
    for i, s in enumerate(seqs):
        rv = root_vals[i]
        for _ in range(samples_per_tree):
            ptoks, htgts = sample_corrupted_partial_tree(s, rng, order_mode=order_mode)
            parsed = parse_partial_tree(ptoks, rv if use_exec else None, use_exec=use_exec)
            parsed_all.append(parsed)
            targets_all.append(htgts)
            feat_idx[k] = i
            k += 1

    batch_dict = collate_partial_trees(parsed_all, use_exec=use_exec)
    B, T = batch_dict["toks"].shape
    tgt = torch.full((B, T), -100, dtype=torch.long)
    for b, htgts in enumerate(targets_all):
        for pos, y in htgts.items():
            tgt[b, pos] = y
    batch_dict["tgt"] = tgt
    batch_dict["root_feats"] = torch.as_tensor(root_feats_base[feat_idx], dtype=torch.float32)
    return batch_dict


def _tree_exp_loss(model: TreeExpansionDiffusion, batch: dict[str, torch.Tensor]) -> torch.Tensor:
    active = batch["active"]
    m = int(active.sum(1).max())
    mem = model.encode_target(batch["root_feats"])
    logits = model.forward_with_mem(
        mem,
        batch["toks"][:, :m],
        batch["depth"][:, :m],
        batch["role"][:, :m],
        batch["path"][:, :m],
        batch["rel"][:, :m, :m],
        active[:, :m],
        sub_f=batch["sub_f"][:, :m] if model.use_exec else None,
        sub_ok=batch["sub_ok"][:, :m] if model.use_exec else None,
        sub_dir=batch["sub_dir"][:, :m] if model.use_exec else None,
        eval_f=batch["eval_f"][:, :m] if model.use_exec else None,
        eval_ok=batch["eval_ok"][:, :m] if model.use_exec else None,
    )
    tgt = batch["tgt"][:, :m]
    # Weight each sample equally regardless of number of open holes (true ELBO expectation over holes)
    ce = nn.functional.cross_entropy(logits.reshape(-1, 3).float(), tgt.reshape(-1), reduction="none", ignore_index=-100)
    ce = ce.view(logits.shape[0], m)
    is_hole = (tgt != -100).float()
    per_ex = (ce * is_hole).sum(dim=1) / is_hole.sum(dim=1).clamp(min=1.0)
    return per_ex.mean()


def train_tree_expansion_diffusion(
    model: TreeExpansionDiffusion,
    packed_train: dict[str, torch.Tensor],
    steps: int = 1200,
    batch: int = 256,
    lr: float = 1.5e-3,
    seed: int = 1,
    heldout: dict[str, torch.Tensor] | None = None,
    log_every: int = 400,
    keep_best: bool = True,
    log=print,
) -> list:
    dev = next(model.parameters()).device
    torch.manual_seed(seed)
    g = torch.Generator().manual_seed(seed)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, lr, total_steps=steps, pct_start=0.05 if steps >= 100 else 0.3)
    M = len(packed_train["root_feats"])
    hist, run = [], []
    best = (float("inf"), None, -1)
    model.train()
    for s in range(steps):
        idx = torch.randint(M, (batch,), generator=g)
        bt = {k: v[idx].to(dev) for k, v in packed_train.items()}
        with _autocast(dev):
            loss = _tree_exp_loss(model, bt)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        sched.step()
        run.append(loss.detach())
        if s % log_every == 0 or s == steps - 1:
            tl = torch.stack(run).mean().item()
            run = []
            hl = None
            if heldout is not None:
                model.eval()
                with torch.no_grad():
                    tot, cnt = 0.0, 0
                    Mh = len(heldout["root_feats"])
                    for lo in range(0, Mh, 512):
                        hi = min(lo + 512, Mh)
                        bh = {k: v[lo:hi].to(dev) for k, v in heldout.items()}
                        tot += float(_tree_exp_loss(model, bh).item()) * (hi - lo)
                        cnt += (hi - lo)
                    hl = tot / max(1, cnt)
                model.train()
            hist.append((s, tl, hl))
            log(f"    [tree-exp] step {s}: loss {tl:.4f}" + ("" if hl is None else f", held-out {hl:.4f}"))
            if keep_best and hl is not None and hl < best[0]:
                best = (hl, {k: v.detach().clone() for k, v in model.state_dict().items()}, s)
    if keep_best and best[1] is not None:
        model.load_state_dict(best[1])
        log(f"    [tree-exp] kept step {best[2]} (held-out {best[0]:.4f})")
    model.eval()
    return hist


# =============================================================================
# 5. Samplers for TreeExpansionDiffusion:
#    (A) Parallel Monte Carlo Tree Diffusion (with optional SizeAgent & Remask)
#    (B) Confidence-Ordered Best-First Any-Order Diffusion Search
# =============================================================================

@torch.no_grad()
def sample_tree_expansion_mc(
    model: TreeExpansionDiffusion,
    root_vals: np.ndarray,
    max_size: int = 7,
    n_samples: int = 300,
    batch_draws: int = 256,
    temp: float = 1.0,
    unmask_frac: float = 0.5,
    prune_bad: bool = True,
    size_priors: list[tuple[float, float]] | None = None,
    seed: int = 0,
) -> list[tuple[np.ndarray, list[tuple[int, ...]]]]:
    """Parallel multi-step variable-size tree diffusion sampling (Monte Carlo).

    Starts every draw from a single root ``HOLE`` (ZERO fixed-size conditioning!).
    At each diffusion step, scores all open ``HOLE``s in parallel, unmasks the
    top-confidence fraction (at least 1 hole per partial tree), updates exact
    bidirectional execution subgoals, and repeats until all holes close.
    """
    dev = next(model.parameters()).device
    was = model.training
    model.eval()
    rf_all = torch.as_tensor(target_features(root_vals), dtype=torch.float32, device=dev)
    mem_all = model.encode_target(rf_all)
    rng = np.random.default_rng(seed)

    out = []
    for t_idx in range(len(root_vals)):
        rv = root_vals[t_idx]
        mem_1 = mem_all[t_idx:t_idx + 1]
        seen: dict[tuple[int, ...], float] = {}
        parse_cache: dict[tuple[int, ...], dict] = {}
        logits_cache: dict[tuple[int, ...], np.ndarray] = {}

        def _get_parsed(tk_tup: tuple[int, ...]) -> dict:
            p = parse_cache.get(tk_tup)
            if p is None:
                p = parse_partial_tree(tk_tup, rv if model.use_exec else None, use_exec=model.use_exec)
                parse_cache[tk_tup] = p
            return p

        ordered_toks, ordered_scores = [], []
        draws, draw_limit, round_idx = 0, max(n_samples * 3, batch_draws), 0

        while len(ordered_toks) < n_samples and draws < draw_limit:
            B = min(batch_draws, draw_limit - draws)
            draws += B
            cur_temp = temp * (1.0 + 0.12 * min(round_idx, 5))
            round_idx += 1

            # Active partial trees: list of (toks_tuple, cum_lp, parsed_dict)
            init_parsed = _get_parsed((HOLE_TOK,))
            active_items = [((HOLE_TOK,), 0.0, init_parsed) for _ in range(B)]

            max_rounds = 2 * max_size + 2
            for _ in range(max_rounds):
                if not active_items:
                    break
                # Deduplicate & only run neural forward pass on uncached unique partial trees!
                uncached_toks: list[tuple[int, ...]] = []
                uncached_parsed: list[dict] = []
                seen_unc = set()
                for toks, _, parsed in active_items:
                    if toks not in logits_cache and toks not in seen_unc:
                        seen_unc.add(toks)
                        uncached_toks.append(toks)
                        uncached_parsed.append(parsed)

                if uncached_parsed:
                    batch_t = collate_partial_trees(uncached_parsed, use_exec=model.use_exec, dev=dev)
                    Bu = len(uncached_parsed)
                    mem_b = mem_1.expand(Bu, -1, -1)
                    lg_u = model.forward_with_mem(
                        mem_b,
                        batch_t["toks"],
                        batch_t["depth"],
                        batch_t["role"],
                        batch_t["path"],
                        batch_t["rel"],
                        batch_t["active"],
                        sub_f=batch_t["sub_f"] if model.use_exec else None,
                        sub_ok=batch_t["sub_ok"] if model.use_exec else None,
                        sub_dir=batch_t["sub_dir"] if model.use_exec else None,
                        eval_f=batch_t["eval_f"] if model.use_exec else None,
                        eval_ok=batch_t["eval_ok"] if model.use_exec else None,
                    ).float().cpu().numpy()
                    for u_i, tk_u in enumerate(uncached_toks):
                        logits_cache[tk_u] = lg_u[u_i, :len(tk_u)]

                next_active = []
                for b_i, (toks, lp_acc, parsed) in enumerate(active_items):
                    holes = parsed["hole_indices"]
                    if not holes:
                        continue
                    n_int = parsed["n_internal"]
                    lg_row = logits_cache[toks]
                    # Score every open hole in parallel
                    hole_lps = []
                    hole_samples = []
                    hole_confs = []
                    for h_pos in holes:
                        lg = lg_row[h_pos].copy()
                        if n_int >= max_size:
                            lg[E_] = -1e9
                        # Log-softmax for true score, tempered softmax for diverse sampling
                        lse = float(np.log(np.sum(np.exp(lg - lg.max()))) + lg.max())
                        lp = lg - lse
                        scaled = lg / max(cur_temp, 1e-4)
                        scaled -= scaled.max()
                        pr = np.exp(scaled)
                        pr /= pr.sum()
                        samp = int(rng.choice(3, p=pr))
                        hole_lps.append(float(lp[samp]))
                        hole_samples.append(samp)
                        # Confidence = max probability (or margin) at this hole
                        hole_confs.append(float(lp.max()))

                    # Unmask top-confidence holes in parallel (respecting max_size budget!)
                    k_unmask = max(1, int(math.ceil(unmask_frac * len(holes))))
                    order_h = np.argsort(-np.asarray(hole_confs))[:k_unmask]
                    reps = {}
                    step_lp = 0.0
                    cur_int = n_int
                    for j in order_h:
                        h_pos = holes[int(j)]
                        tk = hole_samples[int(j)]
                        if tk == E_:
                            if cur_int >= max_size:
                                # Fallback to best leaf
                                lg = lg_row[h_pos]
                                tk = ONE_ if lg[ONE_] >= lg[X_] else X_
                                lse = float(np.log(np.sum(np.exp(lg[1:] - lg[1:].max()))) + lg[1:].max())
                                step_lp += float(lg[tk] - lse)
                            else:
                                cur_int += 1
                                step_lp += hole_lps[int(j)]
                        else:
                            step_lp += hole_lps[int(j)]
                        reps[h_pos] = tk

                    new_toks = expand_multiple_holes(toks, reps)
                    new_parsed = _get_parsed(new_toks)
                    if prune_bad and model.use_exec and new_parsed["dead"]:
                        continue
                    new_lp = lp_acc + step_lp
                    if not new_parsed["hole_indices"]:
                        # Complete tree!
                        sz = (len(new_toks) - 1) // 2
                        score = new_lp
                        if size_priors is not None:
                            mu_s, sig_s = size_priors[t_idx]
                            score -= 0.5 * ((sz - (mu_s + 0.35)) / max(0.8, sig_s)) ** 2
                        if new_toks not in seen or score > seen[new_toks]:
                            if new_toks not in seen:
                                ordered_toks.append(new_toks)
                                ordered_scores.append(score)
                            seen[new_toks] = score
                    else:
                        next_active.append((new_toks, new_lp, new_parsed))
                active_items = next_active

        # Re-read best score per unique tree
        final_scores = np.asarray([seen[tk] for tk in ordered_toks], dtype=np.float64)
        order = np.argsort(-final_scores, kind="stable")[:n_samples]
        out.append((final_scores[order], [ordered_toks[i] for i in order]))

    model.train(was)
    return out


@torch.no_grad()
def generate_tree_expansion_bestfirst(
    model: TreeExpansionDiffusion,
    root_vals: np.ndarray,
    max_size: int = 7,
    k: int = 300,
    hole_policy: str = "min_entropy",
    length_norm: float = 1.0,
    max_batch: int = 1024,
    chunk: int = 40,
    prune_bad: bool = True,
    size_priors: list[tuple[float, float]] | None = None,
) -> list[tuple[np.ndarray, list[tuple[int, ...]]]]:
    """Confidence-ordered best-first any-order expansion over ``TreeExpansionDiffusion``.

    At each partial tree state:
    - Bidirectional tree transformer scores ALL open ``HOLE``s simultaneously.
    - Selects ONE hole via deterministic ``hole_policy``:
      - ``"min_entropy"``: lowest-entropy (highest-confidence) ``HOLE`` anywhere in the
        tree (can unmask right leaves first -> triggers ``R -> L`` inversion!).
      - ``"leftmost"``: preorder leftmost ``HOLE`` (ablation isolating any-order vs L->R).
    - Uses length-normalized priority ``nlp / steps**length_norm`` (default ``1.0``)
      so short trees (size 0..3) do not starve OOD larger trees in the priority queue.
    """
    dev = next(model.parameters()).device
    was = model.training
    model.eval()
    out = []

    for lo in range(0, len(root_vals), chunk):
        rv_ch = root_vals[lo:lo + chunk]
        N = len(rv_ch)
        rf_ch = torch.as_tensor(target_features(rv_ch), dtype=torch.float32, device=dev)
        mem_all = model.encode_target(rf_ch)

        part = [([], []) for _ in range(N)]
        seen_sets = [set() for _ in range(N)]
        # Heap item: (priority, true_nlp, n_steps, toks_tuple, has_hole_bool)
        # Lazy parsing: only run parse_partial_tree on popped items, use fast check_partial_tree_dead on push!
        heaps = [[(0.0, 0.0, 0, (HOLE_TOK,), True)] for _ in range(N)]
        active = set(range(N))

        while active:
            per = max(8, max_batch // len(active))
            group = []
            for t in sorted(active):
                h, taken, done_t = heaps[t], 0, False
                while h and taken < per:
                    prio, nlp, stp, toks, has_hole = heapq.heappop(h)
                    if not has_hole:
                        if toks not in seen_sets[t]:
                            seen_sets[t].add(toks)
                            part[t][0].append(-prio)
                            part[t][1].append(toks)
                            if len(part[t][1]) >= k:
                                done_t = True
                                break
                        continue
                    group.append((t, prio, nlp, stp, toks))
                    taken += 1
                if done_t or (not h and taken == 0):
                    active.discard(t)
            group = [g for g in group if g[0] in active]
            if not group:
                break

            parsed_batch = [
                parse_partial_tree(g[4], rv_ch[g[0]] if model.use_exec else None, use_exec=model.use_exec)
                for g in group
            ]
            batch_t = collate_partial_trees(parsed_batch, use_exec=model.use_exec, dev=dev)
            tid = torch.as_tensor([g[0] for g in group], dtype=torch.long, device=dev)
            mem_g = mem_all[tid]

            with _autocast(dev):
                logits = model.forward_with_mem(
                    mem_g,
                    batch_t["toks"],
                    batch_t["depth"],
                    batch_t["role"],
                    batch_t["path"],
                    batch_t["rel"],
                    batch_t["active"],
                    sub_f=batch_t["sub_f"] if model.use_exec else None,
                    sub_ok=batch_t["sub_ok"] if model.use_exec else None,
                    sub_dir=batch_t["sub_dir"] if model.use_exec else None,
                    eval_f=batch_t["eval_f"] if model.use_exec else None,
                    eval_ok=batch_t["eval_ok"] if model.use_exec else None,
                )
            logits_np = logits.float().cpu().numpy()

            for r_i, g in enumerate(group):
                t_i, _, nlp, stp, toks = g
                p = parsed_batch[r_i]
                holes = p["hole_indices"]
                n_int = p["n_internal"]

                # Compute masked log-probs for all open holes
                best_h = holes[0]
                best_lp = None
                if hole_policy == "min_entropy" and len(holes) > 1:
                    best_ent = float("inf")
                    for h_pos in holes:
                        lg = logits_np[r_i, h_pos].copy()
                        if n_int >= max_size:
                            lg[E_] = -1e9
                        m_lg = float(lg.max())
                        lse = float(np.log(np.sum(np.exp(lg - m_lg))) + m_lg)
                        lp = lg - lse
                        pr = np.exp(lp)
                        ent = float(-np.sum(pr * np.where(pr > 1e-12, lp, 0.0)))
                        if ent < best_ent:
                            best_ent = ent
                            best_h = h_pos
                            best_lp = lp
                else:
                    lg = logits_np[r_i, best_h].copy()
                    if n_int >= max_size:
                        lg[E_] = -1e9
                    m_lg = float(lg.max())
                    lse = float(np.log(np.sum(np.exp(lg - m_lg))) + m_lg)
                    best_lp = lg - lse

                for tok_id in (E_, ONE_, X_):
                    if tok_id == E_ and n_int >= max_size:
                        continue
                    new_toks = expand_hole_in_prefix(toks, best_h, tok_id)
                    if prune_bad and model.use_exec and check_partial_tree_dead(new_toks):
                        continue
                    has_hole = (HOLE_TOK in new_toks)
                    new_nlp = nlp - float(best_lp[tok_id])
                    new_stp = stp + 1
                    new_prio = new_nlp / (new_stp ** length_norm) if length_norm > 0.0 else new_nlp
                    if size_priors is not None and not has_hole:
                        sz = (len(new_toks) - 1) // 2
                        mu_s, sig_s = size_priors[lo + t_i]
                        new_prio += 0.10 * ((sz - (mu_s + 0.35)) / max(0.8, sig_s)) ** 2
                    heapq.heappush(heaps[t_i], (new_prio, new_nlp, new_stp, new_toks, has_hole))

        out += [(np.asarray(a, dtype=np.float64), b) for a, b in part]
    model.train(was)
    return out
