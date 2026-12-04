"""Improved autoregressive tree decoder for EML inverse search.

Addresses two main bottlenecks of baseline ``Decoder`` (GRU) and ``TDecoder``
(flat causal transformer) in ``eml/decoder.py``:

1. **Per-Probe Cross-Attention Target Memory (``ProbeMemoryEncoder``):**
   Instead of collapsing all ``8 x 4 = 32`` probe values into a single vector
   and adding it identically at every position, preserves all 8 ``WIDE_PROBES``
   together with their input coordinates ``(Re z_p, Im z_p)`` as an 8-token
   target memory processed by bidirectional probe self-attention. Every decoder
   block cross-attends to this 8-probe memory (plus a pooled summary token).

2. **Exact Causal AST Stack & Role State (``prefix_structural_coords``):**
   In prefix EML order (``eml(left, right) = exp(left) - Log(right)``), tokens
   ``< t`` uniquely determine at step ``t``:
   - ``need[t]``: number of currently open slots on the parse stack;
   - ``depth[t]``: AST depth of the subtree whose token is emitted at ``t``;
   - ``role[t]``: ``0`` = root/bos, ``1`` = left child (inside ``exp``),
     ``2`` = right child (inside ``-Log``);
   - ``size[t]``: count of internal ``E`` nodes emitted before ``t``.
   Embedding these exact grammar coordinates gives the transformer explicit
   awareness of asymmetric ``exp`` vs ``Log`` branches and tree completion.

3. **Modern Transformer Block (``RMSNorm``, ``SwiGLU``, Residual Cross-Attn):**
   Drop-in compatible with ``eml.decoder``'s ``train``, ``heldout_loss``,
   ``search_many``, ``generate_many``, and ``sample_many``.
"""
from __future__ import annotations

import math

import numpy as np
import torch
from torch import nn

from eml.decoder import BOS, E_, ONE_, VOCAB, X_
from eml.funclib import WIDE_PROBES
from eml.rankers import FEAT

N_PROBES = 8
MEM_TOKENS = N_PROBES + 1  # 8 per-probe tokens + 1 global summary token


class RMSNorm(nn.Module):
    def __init__(self, d: int, eps: float = 1e-6):
        super().__init__()
        self.weight = nn.Parameter(torch.ones(d))
        self.eps = eps

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        rms = torch.rsqrt(x.pow(2).mean(dim=-1, keepdim=True) + self.eps)
        return x * rms * self.weight


class SwiGLU(nn.Module):
    def __init__(self, d: int, mult: int = 3):
        super().__init__()
        hid = int((d * mult) // 16 * 16) or d * 2
        self.w_gate_val = nn.Linear(d, 2 * hid, bias=False)
        self.w_out = nn.Linear(hid, d, bias=False)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        g, v = self.w_gate_val(x).chunk(2, dim=-1)
        return self.w_out(nn.functional.silu(g) * v)


class ProbeMemoryEncoder(nn.Module):
    """Encodes ``(B, 32)`` flattened target probe features into ``(B, 9, d)`` memory:
    8 probe tokens (combining output features + probe coordinates) plus 1 pooled token."""

    def __init__(self, d: int = 192, heads: int = 6, layers: int = 2):
        super().__init__()
        self.d = d
        # WIDE_PROBES (8,) -> (8, 2) normalized coordinates
        coords = np.stack([WIDE_PROBES.real / 3.0, WIDE_PROBES.imag / 5.0], axis=-1).astype(np.float32)
        self.register_buffer("probe_xy", torch.from_numpy(coords), persistent=False)
        self.in_proj = nn.Sequential(
            nn.Linear(6, d),
            nn.SiLU(),
            nn.Linear(d, d),
        )
        self.probe_id = nn.Parameter(torch.randn(1, N_PROBES, d) * 0.02)
        enc_layer = nn.TransformerEncoderLayer(
            d, heads, 2 * d, dropout=0.0, activation="gelu", batch_first=True, norm_first=True
        )
        self.enc = nn.TransformerEncoder(enc_layer, layers, enable_nested_tensor=False)
        self.norm = RMSNorm(d)

    def forward(self, f: torch.Tensor) -> torch.Tensor:
        # f has shape (B, 32) laid out as [re(8), im(8), log_abs(8), angle(8)]
        B = f.shape[0]
        p_out = f.view(B, 4, N_PROBES).transpose(1, 2)           # (B, 8, 4)
        p_xy = self.probe_xy[None].expand(B, -1, -1)             # (B, 8, 2)
        x = self.in_proj(torch.cat([p_out, p_xy], dim=-1)) + self.probe_id
        x = self.norm(self.enc(x))                               # (B, 8, d)
        summary = x.mean(dim=1, keepdim=True)                    # (B, 1, d)
        return torch.cat([summary, x], dim=1)                    # (B, 9, d)


def prefix_structural_coords(inp: torch.Tensor, max_cap: int = 32) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]:
    """Compute causal AST stack features ``(need, depth, role, size)`` at every prefix
    position ``t`` from ``inp (B, T)`` where ``inp[:, 0] == BOS``.

    At position ``t`` (before choosing target token ``t``):
    - ``need``: open slots in ``[0, max_cap-1]``;
    - ``depth``: AST depth of the current node in ``[0, max_cap-1]``;
    - ``role``: ``0`` root, ``1`` left child (inside ``exp``), ``2`` right child (inside ``Log``), ``3`` finished;
    - ``size``: ``E`` tokens seen before position ``t`` in ``[0, max_cap-1]``.
    """
    B, T = inp.shape
    inp_cpu = inp.detach().cpu().numpy()
    need = np.zeros((B, T), dtype=np.int64)
    depth = np.zeros((B, T), dtype=np.int64)
    role = np.zeros((B, T), dtype=np.int64)
    size = np.zeros((B, T), dtype=np.int64)
    cap = max_cap - 1

    # Maintain explicit stack of (node_depth, node_role) per batch item in small Python loop (T <= 25)
    for b in range(B):
        stack = [(0, 0)]  # initial root slot: depth=0, role=0
        e_cnt = 0
        row = inp_cpu[b]
        for t in range(T):
            tok = int(row[t])
            if t > 0:
                if tok == E_:
                    e_cnt += 1
                    d_cur, _ = stack.pop() if stack else (0, 0)
                    nd = min(d_cur + 1, cap)
                    # Pre-order pops left first -> push right THEN left onto LIFO stack!
                    stack.append((nd, 2))
                    stack.append((nd, 1))
                elif tok in (ONE_, X_):
                    if stack:
                        stack.pop()
                # BOS/pad at t > 0 treated cleanly via empty stack -> role 3
            if stack:
                d_top, r_top = stack[-1]
                need[b, t] = min(len(stack), cap)
                depth[b, t] = d_top
                role[b, t] = r_top
                size[b, t] = min(e_cnt, cap)
            else:
                need[b, t] = 0
                depth[b, t] = 0
                role[b, t] = 3
                size[b, t] = min(e_cnt, cap)

    dev = inp.device
    return (
        torch.from_numpy(need).to(dev),
        torch.from_numpy(depth).to(dev),
        torch.from_numpy(role).to(dev),
        torch.from_numpy(size).to(dev),
    )


class _CrossAttnBlock(nn.Module):
    def __init__(self, d: int, heads: int):
        super().__init__()
        self.norm1 = RMSNorm(d)
        self.self_attn = nn.MultiheadAttention(d, heads, dropout=0.0, batch_first=True)
        self.norm_c = RMSNorm(d)
        self.cross_attn = nn.MultiheadAttention(d, heads, dropout=0.0, batch_first=True)
        self.norm2 = RMSNorm(d)
        self.ffn = SwiGLU(d)

    def forward(self, x: torch.Tensor, mem: torch.Tensor, causal_mask: torch.Tensor | None) -> torch.Tensor:
        h = self.norm1(x)
        sa, _ = self.self_attn(h, h, h, attn_mask=causal_mask, need_weights=False, is_causal=(causal_mask is not None))
        x = x + sa
        hc = self.norm_c(x)
        ca, _ = self.cross_attn(hc, mem, mem, need_weights=False)
        x = x + ca
        return x + self.ffn(self.norm2(x))


class GrammarTDecoder(nn.Module):
    """Grammar-aware Cross-Attention Causal Tree Transformer.

    Compatible with ``eml.decoder``'s training and best-first / sampling harnesses:
    ``start(f)`` returns flattened probe memory ``(B, 9 * d)`` and ``None`` so
    ``run(c, inp)`` reconstructs ``(B, 9, d)`` cleanly.
    """
    stateful = False
    kv_cached = False

    def __init__(self, d: int = 192, layers: int = 4, heads: int = 6, max_len: int = 64,
                 out_vocab: int = 3, in_vocab: int = VOCAB, struct_cap: int = 32):
        super().__init__()
        self.d, self.layers, self.heads, self.out_vocab = d, layers, heads, out_vocab
        self.struct_cap = struct_cap
        self.probe_enc = ProbeMemoryEncoder(d=d, heads=heads, layers=2)
        self.tok = nn.Embedding(in_vocab, d)
        self.pos = nn.Embedding(max_len, d)
        self.emb_need = nn.Embedding(struct_cap, d)
        self.emb_depth = nn.Embedding(struct_cap, d)
        self.emb_role = nn.Embedding(4, d)
        self.emb_size = nn.Embedding(struct_cap, d)
        self.blocks = nn.ModuleList([_CrossAttnBlock(d, heads) for _ in range(layers)])
        self.norm = RMSNorm(d)
        self.out = nn.Linear(d, out_vocab)

    def start(self, f: torch.Tensor):
        mem = self.probe_enc(f)  # (B, 9, d)
        return mem.reshape(f.shape[0], -1), None

    def run(self, c: torch.Tensor, inp: torch.Tensor) -> torch.Tensor:
        B, T = inp.shape
        mem = c.view(B, MEM_TOKENS, self.d)
        need, depth, role, size = prefix_structural_coords(inp, max_cap=self.struct_cap)
        pos_ids = torch.arange(T, device=inp.device)[None]
        x = (
            self.tok(inp)
            + self.pos(pos_ids)
            + self.emb_need(need)
            + self.emb_depth(depth)
            + self.emb_role(role)
            + self.emb_size(size)
            + mem[:, :1, :]
        )
        mask = nn.Transformer.generate_square_subsequent_mask(T, device=inp.device)
        for blk in self.blocks:
            x = blk(x, mem, mask)
        return self.out(self.norm(x))

    def forward(self, f: torch.Tensor, inp: torch.Tensor) -> torch.Tensor:
        c, _ = self.start(f)
        return self.run(c, inp)
