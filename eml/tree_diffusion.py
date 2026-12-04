"""Discrete Masked Diffusion (MDLM) over EML prefix trees.

Rather than left-to-right autoregressive commitment, ``TreeDiffusion`` corrupts
valid prefix strings ``x_0 in {E, 1, x}^{2n+1}`` with an absorbing ``[MASK]``
state under a continuous cosine schedule ``gamma(t) = 1 - cos(pi/2 * t)`` and
learns a bidirectional cross-attention denoiser ``p_theta(x_0 | x_t, f, t, n)``
conditioned on the 8 ``ProbeMemoryEncoder`` target tokens, timestep ``t``, and
tree internal size ``n`` (plus a joint target-to-size prior head ``size_head``).

During reverse generation:
1. Confident anchors anywhere in the AST (root, leaves, right ``Log(...)``
   subtrees) unmask first via confidence/margin ordering over ``K`` parallel
   denoising steps.
2. Live prefix-grammar constraints + ``repair_to_valid_tree`` guarantee every
   decoded candidate is a 100% syntactically valid EML tree of exact size ``n``.
3. ``refine_trees`` supports iterative mask-and-redenoise local search around
   promising candidates.
"""
from __future__ import annotations

import math

import numpy as np
import torch
from torch import nn

from eml.decoder import E_, ONE_, X_, _autocast
from eml.decoder_improved import MEM_TOKENS, ProbeMemoryEncoder, RMSNorm, SwiGLU, _CrossAttnBlock

MASK_TOK = 3
PAD_TOK = 4
DIFF_VOCAB = 5  # E, 1, x, MASK, PAD


def sinusoidal_t_emb(t: torch.Tensor, d: int) -> torch.Tensor:
    """Continuous scalar timestep ``t in [0, 1]`` of shape ``(B,)`` -> ``(B, d)``."""
    half = d // 2
    freqs = torch.exp(-math.log(1000.0) * torch.arange(half, device=t.device, dtype=torch.float32) / max(1, half - 1))
    ang = t.float()[:, None] * freqs[None, :] * (2.0 * math.pi)
    emb = torch.cat([torch.sin(ang), torch.cos(ang)], dim=-1)
    if emb.shape[-1] < d:
        emb = torch.nn.functional.pad(emb, (0, d - emb.shape[-1]))
    return emb


def cosine_mask_prob(t: torch.Tensor) -> torch.Tensor:
    """Absorbing mask rate ``gamma(t) = 1 - cos(pi/2 * t)`` cleanly spanning ``[0, 1]``."""
    return 1.0 - torch.cos((math.pi / 2.0) * t)


class TreeDiffusion(nn.Module):
    """Bidirectional Masked Discrete Diffusion Transformer for EML trees."""

    def __init__(self, d: int = 192, layers: int = 4, heads: int = 6, max_size: int = 12):
        super().__init__()
        self.d = d
        self.max_size = max_size
        self.max_len = 2 * max_size + 1
        self.probe_enc = ProbeMemoryEncoder(d=d, heads=heads, layers=2)
        self.tok = nn.Embedding(DIFF_VOCAB, d)
        self.pos = nn.Embedding(self.max_len, d)
        self.size_emb = nn.Embedding(max_size + 1, d)
        self.time_mlp = nn.Sequential(nn.Linear(d, d), nn.SiLU(), nn.Linear(d, d))
        self.blocks = nn.ModuleList([_CrossAttnBlock(d, heads) for _ in range(layers)])
        self.norm = RMSNorm(d)
        self.out = nn.Linear(d, 3)  # logits over {E, 1, x}
        self.size_head = nn.Sequential(nn.Linear(d, d), nn.SiLU(), nn.Linear(d, max_size + 1))

    def encode_target(self, f: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        mem = self.probe_enc(f)
        size_logits = self.size_head(mem[:, 0, :])
        return mem, size_logits

    def forward_with_mem(self, mem: torch.Tensor, x_t: torch.Tensor, t: torch.Tensor,
                         tree_sizes: torch.Tensor) -> torch.Tensor:
        B, T = x_t.shape
        t_emb = self.time_mlp(sinusoidal_t_emb(t, self.d))[:, None, :]
        s_emb = self.size_emb(tree_sizes.clamp(0, self.max_size))[:, None, :]
        pos_ids = torch.arange(T, device=x_t.device)[None]
        x = self.tok(x_t) + self.pos(pos_ids) + t_emb + s_emb + mem[:, :1, :]
        for blk in self.blocks:
            x = blk(x, mem, causal_mask=None)
        return self.out(self.norm(x))

    def forward(self, f: torch.Tensor, x_t: torch.Tensor, t: torch.Tensor,
                tree_sizes: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        mem, size_logits = self.encode_target(f)
        logits = self.forward_with_mem(mem, x_t, t, tree_sizes)
        return logits, size_logits


def pack_diffusion(seqs: list, max_size: int) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """Pack prefix token sequences into ``(x0 (N, 2*max_size+1), active_mask (N, T), tree_sizes (N,))``."""
    N = len(seqs)
    T = 2 * max_size + 1
    x0 = torch.full((N, T), PAD_TOK, dtype=torch.long)
    active = torch.zeros((N, T), dtype=torch.bool)
    sizes = torch.zeros(N, dtype=torch.long)
    for i, s in enumerate(seqs):
        L = len(s)
        x0[i, :L] = torch.as_tensor(s, dtype=torch.long)
        active[i, :L] = True
        sizes[i] = (L - 1) // 2
    return x0, active, sizes


def diffusion_loss(model: TreeDiffusion, f: torch.Tensor, x0: torch.Tensor,
                   active: torch.Tensor, sizes: torch.Tensor,
                   gen: torch.Generator | None = None) -> torch.Tensor:
    """Weighted masked discrete diffusion cross-entropy + size-prediction auxiliary loss."""
    B, T = x0.shape
    dev = f.device
    m = int(active.sum(1).max())
    x0_m = x0[:, :m]
    act_m = active[:, :m]

    # Sample continuous noise t in [0.02, 1.0]
    u = torch.rand((B,), device=dev, generator=gen)
    t = 0.02 + 0.98 * u
    p_mask = cosine_mask_prob(t)[:, None]                      # (B, 1)
    rand_u = torch.rand((B, m), device=dev, generator=gen)
    masked = act_m & (rand_u < p_mask)
    # Ensure at least one active token is masked per sequence so loss is always informative
    no_mask = masked.sum(dim=1) == 0
    if no_mask.any():
        for b in torch.nonzero(no_mask, as_tuple=True)[0]:
            L = int(act_m[b].sum())
            idx = int(torch.randint(L, (1,), device=dev, generator=gen).item())
            masked[b, idx] = True

    x_t = torch.where(masked, torch.full_like(x0_m, MASK_TOK), x0_m)
    logits, size_logits = model(f, x_t, t, sizes)
    tgt = torch.where(masked, x0_m, torch.full_like(x0_m, -100))

    # MDLM inverse-gamma weighting clipped safely to [1.0, 5.0] emphasizes low-noise refinement
    ce_per_pos = nn.functional.cross_entropy(logits.reshape(-1, 3).float(), tgt.reshape(-1), reduction="none", ignore_index=-100)
    ce_per_pos = ce_per_pos.view(B, m)
    weight = (1.0 / p_mask.clamp(min=0.2))
    seq_loss = (ce_per_pos * masked.float() * weight).sum() / masked.float().sum().clamp(min=1.0)
    size_loss = nn.functional.cross_entropy(size_logits.float(), sizes.clamp(0, model.max_size))
    return seq_loss + 0.1 * size_loss


@torch.no_grad()
def heldout_diffusion_loss(model: TreeDiffusion, data: tuple, batch: int = 2048, seed: int = 123) -> float:
    f, x0, active, sizes = data
    was = model.training
    model.eval()
    dev = next(model.parameters()).device
    g = torch.Generator(device=dev).manual_seed(seed)
    tot, n = 0.0, 0
    for lo in range(0, len(f), batch):
        hi = min(lo + batch, len(f))
        with _autocast(dev):
            l = diffusion_loss(model, f[lo:hi].to(dev), x0[lo:hi].to(dev), active[lo:hi].to(dev), sizes[lo:hi].to(dev), gen=g)
        tot += float(l.item()) * (hi - lo)
        n += (hi - lo)
    model.train(was)
    return tot / max(1, n)


def train_diffusion(model: TreeDiffusion, feats, seqs, steps: int, batch: int = 256,
                    lr: float = 1e-3, seed: int = 0, log=print, heldout=None,
                    log_every: int = 250, keep_best: bool = False) -> list:
    dev = next(model.parameters()).device
    if seqs is None:
        f_all, x0_all, act_all, sz_all = feats
    else:
        f_all = torch.as_tensor(feats)
        x0_all, act_all, sz_all = pack_diffusion(seqs, model.max_size)
    data_dev = f_all.device
    torch.manual_seed(seed)
    g_idx = torch.Generator(device=data_dev).manual_seed(seed)
    g_noise = torch.Generator(device=dev).manual_seed(seed + 99)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, lr, total_steps=steps,
                                                pct_start=0.05 if steps >= 100 else 0.3)
    hist, run = [], []
    best = (float("inf"), None, -1)
    model.train()
    M = len(f_all)
    for s in range(steps):
        idx = torch.randint(M, (batch,), device=data_dev, generator=g_idx)
        with _autocast(dev):
            loss = diffusion_loss(
                model,
                f_all[idx].to(dev, non_blocking=True),
                x0_all[idx].to(dev, non_blocking=True),
                act_all[idx].to(dev, non_blocking=True),
                sz_all[idx].to(dev, non_blocking=True),
                gen=g_noise,
            )
        opt.zero_grad(set_to_none=True)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        sched.step()
        run.append(loss.detach())
        if s % log_every == 0 or s == steps - 1:
            tl = torch.stack(run).mean().item()
            run = []
            hl = heldout_diffusion_loss(model, heldout) if heldout is not None else None
            hist.append((s, tl, hl))
            log(f"    [diff] step {s}: loss {tl:.4f}" + ("" if hl is None else f", held-out {hl:.4f}"))
            if keep_best and hl is not None and hl < best[0]:
                best = (hl, {k: v.detach().clone() for k, v in model.state_dict().items()}, s)
    if keep_best and best[1] is not None:
        model.load_state_dict(best[1])
        log(f"    [diff] kept step {best[2]} (held-out {best[0]:.4f})")
    model.eval()
    return hist


def repair_to_valid_tree(raw_toks: np.ndarray, log_probs: np.ndarray, n_internal: int) -> tuple[tuple[int, ...], float]:
    """Project a size-``n_internal`` prefix candidate (length ``L = 2n+1``) onto the exact
    EML prefix-grammar manifold using final-step diffusion log-probabilities, keeping any
    already-valid choices and adjusting only invalid slots."""
    L = 2 * n_internal + 1
    need = 1
    e_used = 0
    out = []
    lp_sum = 0.0
    for pos in range(L):
        tok = int(raw_toks[pos])
        allow_e = (e_used < n_internal)
        allow_leaf = (need > 1) or (pos == L - 1)
        if allow_e and not allow_leaf:
            chosen = E_
        elif allow_leaf and not allow_e:
            chosen = tok if tok in (ONE_, X_) else (ONE_ if log_probs[pos, ONE_] >= log_probs[pos, X_] else X_)
        elif tok == E_ and allow_e:
            chosen = E_
        elif tok in (ONE_, X_) and allow_leaf:
            chosen = tok
        else:
            cand = []
            if allow_e:
                cand.append(E_)
            if allow_leaf:
                cand.extend((ONE_, X_))
            chosen = max(cand, key=lambda c: float(log_probs[pos, c]))
        out.append(chosen)
        lp_sum += float(log_probs[pos, chosen])
        if chosen == E_:
            need += 1
            e_used += 1
        else:
            need -= 1
    return tuple(out), lp_sum


@torch.no_grad()
def sample_diffusion(model: TreeDiffusion, feats: np.ndarray, max_size: int, n_samples: int,
                     diff_steps: int = 8, temp: float = 1.0, batch_samples: int = 256,
                     seed: int = 0, min_size: int = 1, size_weights: dict[int, float] | None = None,
                     refine_steps: int = 0, refine_mask_frac: float = 0.35) -> list[tuple[np.ndarray, list[tuple[int, ...]]]]:
    """Reverse discrete diffusion sampling for ``len(feats)`` targets.

    Runs ``diff_steps`` parallel bidirectional unmasking steps from all-``MASK``
    across sizes in ``[min_size, max_size]`` (guided by the model's ``size_head``
    or uniform weights), projects via ``repair_to_valid_tree`` to guarantee 100%
    valid prefix syntax, deduplicates, and returns ``[(score, tokens)]``.
    """
    dev = next(model.parameters()).device
    gen = torch.Generator(device=dev).manual_seed(seed)
    f_t = torch.as_tensor(feats, device=dev)
    mem_all, size_logits_all = model.encode_target(f_t)
    was = model.training
    model.eval()

    cand_sizes = list(range(max(0, min_size), min(max_size, model.max_size) + 1))
    out = []
    for t_idx in range(len(feats)):
        mem_1 = mem_all[t_idx:t_idx + 1]
        sz_lp = torch.log_softmax(size_logits_all[t_idx].float(), dim=-1).cpu().numpy()
        if size_weights is None:
            weights = np.array([math.exp(float(sz_lp[s])) for s in cand_sizes], dtype=np.float64)
            # Blend predicted size prior with 35% uniform so unseen larger sizes get explored cleanly
            weights = 0.65 * (weights / weights.sum()) + 0.35 / len(cand_sizes)
        else:
            weights = np.array([size_weights.get(s, 1.0) for s in cand_sizes], dtype=np.float64)
            weights /= weights.sum()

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

            # Group by tree size so each batch has uniform length L = 2*n+1 (zero wasted PAD compute!)
            for sz_n in cand_sizes:
                sub_idx = np.flatnonzero(chosen_sizes == sz_n)
                if len(sub_idx) == 0:
                    continue
                Bs = len(sub_idx)
                L = 2 * sz_n + 1
                x = torch.full((Bs, L), MASK_TOK, dtype=torch.long, device=dev)
                if sz_n >= 1:
                    x[:, 0] = E_
                sz_tensor = torch.full((Bs,), sz_n, dtype=torch.long, device=dev)
                mem_b = mem_1.expand(Bs, -1, -1)

                last_lps = None
                for step in range(diff_steps, 0, -1):
                    t_cur = step / diff_steps
                    t_next = (step - 1) / diff_steps
                    t_vec = torch.full((Bs,), t_cur, dtype=torch.float32, device=dev)
                    with _autocast(dev):
                        logits = model.forward_with_mem(mem_b, x, t_vec, sz_tensor).float()
                    # Position 0 must be E when sz_n >= 1; final position L-1 must be a leaf
                    if sz_n >= 1:
                        logits[:, 0, ONE_] = -1e9
                        logits[:, 0, X_] = -1e9
                    logits[:, L - 1, E_] = -1e9
                    last_lps = torch.log_softmax(logits, dim=-1)
                    probs = torch.softmax(logits / max(cur_temp, 1e-4), dim=-1)
                    sampled = torch.multinomial(probs.view(-1, 3), 1, generator=gen).view(Bs, L)
                    conf = last_lps.gather(-1, sampled[:, :, None]).squeeze(-1)  # higher logp = higher confidence

                    is_masked = (x == MASK_TOK)
                    if step == 1:
                        x = torch.where(is_masked, sampled, x)
                    else:
                        # Unmask fraction following cosine ratio so high-confidence anchors lock in early
                        frac = 1.0 - (1.0 - math.cos(0.5 * math.pi * t_next)) / max(1e-6, 1.0 - math.cos(0.5 * math.pi * t_cur))
                        for r_i in range(Bs):
                            m_pos = torch.nonzero(is_masked[r_i], as_tuple=True)[0]
                            if len(m_pos) == 0:
                                continue
                            k_unmask = max(1, int(round(frac * len(m_pos))))
                            m_conf = conf[r_i, m_pos]
                            top_idx = torch.topk(m_conf, k=min(k_unmask, len(m_pos))).indices
                            chosen_pos = m_pos[top_idx]
                            x[r_i, chosen_pos] = sampled[r_i, chosen_pos]

                if refine_steps > 0 and sz_n >= 2:
                    for r_s in range(refine_steps, 0, -1):
                        rmask = (torch.rand((Bs, L), device=dev, generator=gen) < refine_mask_frac)
                        if sz_n >= 1:
                            rmask[:, 0] = False
                        x_r = torch.where(rmask, torch.full_like(x, MASK_TOK), x)
                        t_vec = torch.full((Bs,), refine_mask_frac * (r_s / refine_steps), dtype=torch.float32, device=dev)
                        with _autocast(dev):
                            logits_r = model.forward_with_mem(mem_b, x_r, t_vec, sz_tensor).float()
                        logits_r[:, L - 1, E_] = -1e9
                        last_lps = torch.log_softmax(logits_r, dim=-1)
                        samp_r = torch.multinomial(torch.softmax(logits_r / max(cur_temp, 1e-4), dim=-1).view(-1, 3), 1, generator=gen).view(Bs, L)
                        x = torch.where(rmask, samp_r, x)

                x_np = x.cpu().numpy()
                lp_np = last_lps.cpu().numpy()
                for b_i in range(Bs):
                    tup, seq_lp = repair_to_valid_tree(x_np[b_i], lp_np[b_i], sz_n)
                    seq_lp += float(sz_lp[sz_n])
                    if tup not in seen:
                        seen[tup] = seq_lp
                        ordered_toks.append(tup)
                        ordered_lps.append(seq_lp)
                        if len(ordered_toks) >= n_samples:
                            break
                if len(ordered_toks) >= n_samples:
                    break
        # Order deduplicated candidates by diffusion log-likelihood descending
        order = np.argsort(-np.asarray(ordered_lps, dtype=np.float64), kind="stable")[:n_samples]
        out.append((
            np.asarray([ordered_lps[i] for i in order], dtype=np.float64),
            [ordered_toks[i] for i in order],
        ))
    model.train(was)
    return out
