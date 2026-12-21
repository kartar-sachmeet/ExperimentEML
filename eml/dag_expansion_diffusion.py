"""Variable-Size Any-Order Hole-Expansion Diffusion over DAG + Jumping-Compiler Macro Laws.

Ports the variable-size subtree-absorbing ``TreeExpansionDiffusion`` architecture
(bidirectional tree self-attention with pairwise parent/child/sibling edge biases,
Dewey path embeddings, ZERO fixed-size conditioning, and confidence-ordered
min-entropy hole unmasking) into ExperimentEML's lossless DAG + jumping-compiler
macro law representation (``eml/dag_macros.py``).

Why any-order hole expansion improves law discovery over left-to-right AR:
  1. **Simultaneous LHS <-> RHS co-design:** AR must blindly finish the entire LHS
     before committing to a single RHS token. Bidirectional hole expansion can
     skeletonize BOTH sides first (e.g., ``= M_GADG_EML(?,?,?) M_GADG_EML(?,?,?)``)
     and fill the lowest-entropy (highest-confidence) holes anywhere across ``lhs``,
     ``rhs``, and shared ``LET0``/``LET1`` bindings.
  2. **Zero fixed-size conditioning:** Starts from a single root ``HOLE`` under a
     domain token and grows organically to sizes 7..18+ without OOD length embeddings.
  3. **Infilling & structural completion:** Can start from any partial law template
     with arbitrary ``HOLE``s (e.g., fixed LHS, fixed RHS, or fixed outer gadget)
     and complete it losslessly into pure ``eml.tree.Node`` pairs for Lean 4.
"""
from __future__ import annotations

from dataclasses import dataclass
import heapq
import math
from pathlib import Path
import random
import sys
from typing import Any, Sequence

import torch
from torch import nn

_RUST_CORE = None
_RUST_CORE_CHECKED = False


def _get_rust_core():
    """Lazy-load multithreaded Rust `eml_core_rs` (52x faster Track 1 DAG law parse/collate)."""
    global _RUST_CORE, _RUST_CORE_CHECKED
    if not _RUST_CORE_CHECKED:
        _RUST_CORE_CHECKED = True
        rs_dir = Path(__file__).resolve().parent.parent / "eml-core-rs"
        if (rs_dir / "target" / "release" / "libeml_core.so").exists():
            try:
                if str(rs_dir) not in sys.path:
                    sys.path.insert(0, str(rs_dir))
                import eml_core_rs as _rs
                if hasattr(_rs, "dag_law_parse_batch"):
                    _RUST_CORE = _rs
            except Exception:
                _RUST_CORE = None
    return _RUST_CORE

from eml.dag_macros import (
    DAG_DOM_IDS,
    DAG_EQ_ID,
    DAG_OUT_VOCAB,
    DAG_TOK2ID,
    DAG_VOCAB,
    DagLawCandidate,
    TOKEN_ARITY,
    build_dag_training_sequences,
    decode_dag_law,
)
from eml.law_proposer import DOMAIN_PROFILES, LawBook, resolve_device
from eml.tree import Node, internal_count, pretty

# ------------------------------------------------------------------ Vocabulary Extension

# Reuse exact token IDs 0..DAG_OUT_VOCAB-1 from eml.dag_macros, adding HOLE & PAD cleanly.
EXP_HOLE_ID: int = DAG_OUT_VOCAB
EXP_PAD_ID: int = DAG_OUT_VOCAB + 1
EXP_VOCAB_SIZE: int = DAG_OUT_VOCAB + 2

_OP_IDS: tuple[int, ...] = tuple(
    DAG_TOK2ID[t] for t in ("E", "M_EXP", "M_LOG1", "M_GADG", "M_SUB", "M_GADG_EML")
)
_LEAF_IDS: tuple[int, ...] = tuple(DAG_TOK2ID[t] for t in ("1", "x", "y"))
_LET0_ID: int = DAG_TOK2ID["LET0"]
_LET1_ID: int = DAG_TOK2ID["LET1"]
_REF0_ID: int = DAG_TOK2ID["REF0"]
_REF1_ID: int = DAG_TOK2ID["REF1"]

_ID_ARITY: dict[int, int] = {DAG_TOK2ID[k]: v for k, v in TOKEN_ARITY.items()}
_ID_ARITY[EXP_HOLE_ID] = 0


# ------------------------------------------------------------------ Partial DAG Law Structure & Parsing


@dataclass
class ParsedPartialDagLaw:
    """Structural parse of a partial DAG+macro law ``(dom_id, *expr_tokens_with_holes)``."""
    toks: tuple[int, ...]
    parent: list[int]
    depth: list[int]
    role: list[int]       # 0=dom, 1=eq/root, 2=child0, 3=child1, 4=child2
    side: list[int]       # 0=header/eq/let, 1=lhs, 2=rhs
    scope: list[int]      # 2-bit mask: bit0=REF0 in scope, bit1=REF1 in scope
    is_eq_slot: list[bool]
    path: list[int]       # rolling 7-bit Dewey path bucket (0..127)
    hole_indices: list[int]


def parse_partial_dag_law(seq: Sequence[int]) -> ParsedPartialDagLaw:
    """Parse ``(dom_id, t_1, ..., t_m)`` containing zero or more ``EXP_HOLE_ID`` tokens.

    Computes exact parent pointers, tree depth, child role, side (header/LHS/RHS),
    2-bit ``REF0/REF1`` scope mask, ``is_eq_slot`` flags, and 7-bit Dewey paths.
    """
    toks = tuple(int(t) for t in seq)
    n = len(toks)
    if n < 2:
        raise ValueError("Partial DAG law must have at least (dom_id, root_tok)")

    parent = [-1] * n
    depth = [0] * n
    role = [0] * n
    side = [0] * n
    scope = [0] * n
    is_eq_slot = [False] * n
    path = [0] * n
    holes: list[int] = []

    # Index 0 is the domain token (<global>, <strip>, <real>, <pos_real>)
    role[0] = 0
    side[0] = 0
    scope[0] = 0
    path[0] = 1

    # Stack entries: (parent_idx, depth, role_id, side_id, scope_mask, is_eq, dewey_path)
    stack: list[tuple[int, int, int, int, int, bool, int]] = [(0, 1, 1, 0, 0, True, 1)]

    for i in range(1, n):
        if not stack:
            raise ValueError(f"Trailing token at index {i} in partial DAG law")
        p_idx, d, r_id, sd, sc, eq_flag, pth = stack.pop()
        tok = toks[i]
        parent[i] = p_idx
        depth[i] = min(d, 31)
        role[i] = r_id
        side[i] = sd
        scope[i] = sc & 3
        is_eq_slot[i] = eq_flag
        path[i] = pth & 127

        if tok == EXP_HOLE_ID:
            holes.append(i)
            continue

        if eq_flag:
            if tok == DAG_EQ_ID:
                # Push RHS (side=2) then LHS (side=1)
                stack.append((i, d + 1, 3, 2, sc, False, ((pth << 1) | 1) & 127))
                stack.append((i, d + 1, 2, 1, sc, False, (pth << 1) & 127))
            elif tok == _LET0_ID:
                stack.append((i, d + 1, 3, 0, sc | 1, True, ((pth << 1) | 1) & 127))
                stack.append((i, d + 1, 2, 0, sc, False, (pth << 1) & 127))
            elif tok == _LET1_ID:
                stack.append((i, d + 1, 3, 0, sc | 2, True, ((pth << 1) | 1) & 127))
                stack.append((i, d + 1, 2, 0, sc, False, (pth << 1) & 127))
            else:
                raise ValueError(f"Invalid eq-slot token id {tok} at index {i}")
            continue

        # Normal tree slot
        arity = _ID_ARITY.get(tok, -1)
        if arity < 0:
            raise ValueError(f"Unknown token id {tok} at index {i}")
        if tok == _LET0_ID:
            stack.append((i, d + 1, 3, sd, sc | 1, False, ((pth << 1) | 1) & 127))
            stack.append((i, d + 1, 2, sd, sc, False, (pth << 1) & 127))
        elif tok == _LET1_ID:
            stack.append((i, d + 1, 3, sd, sc | 2, False, ((pth << 1) | 1) & 127))
            stack.append((i, d + 1, 2, sd, sc, False, (pth << 1) & 127))
        elif arity == 1:
            stack.append((i, d + 1, 2, sd, sc, False, (pth << 1) & 127))
        elif arity == 2:
            stack.append((i, d + 1, 3, sd, sc, False, ((pth << 1) | 1) & 127))
            stack.append((i, d + 1, 2, sd, sc, False, (pth << 1) & 127))
        elif arity == 3:
            stack.append((i, d + 1, 4, sd, sc, False, ((pth << 1) | 1) & 127))
            stack.append((i, d + 1, 3, sd, sc, False, ((pth << 1) | 1) & 127))
            stack.append((i, d + 1, 2, sd, sc, False, (pth << 1) & 127))

    if stack:
        raise ValueError(f"Incomplete partial DAG law: {len(stack)} unclosed slots remain")

    return ParsedPartialDagLaw(
        toks=toks,
        parent=parent,
        depth=depth,
        role=role,
        side=side,
        scope=scope,
        is_eq_slot=is_eq_slot,
        path=path,
        hole_indices=holes,
    )


def expand_dag_hole(seq: tuple[int, ...], hole_idx: int, new_tok: int) -> tuple[int, ...]:
    """Replace ``seq[hole_idx] == EXP_HOLE_ID`` with ``new_tok`` plus ``arity(new_tok)`` child holes."""
    if seq[hole_idx] != EXP_HOLE_ID:
        raise ValueError(f"Index {hole_idx} is not a HOLE")
    arity = _ID_ARITY[new_tok]
    replacement = (new_tok,) + (EXP_HOLE_ID,) * arity
    return seq[:hole_idx] + replacement + seq[hole_idx + 1 :]


def expand_multiple_dag_holes(seq: tuple[int, ...], replacements: dict[int, int]) -> tuple[int, ...]:
    """Simultaneously expand multiple ``HOLE`` positions in one parallel unmasking step."""
    out: list[int] = []
    for i, tk in enumerate(seq):
        if i in replacements:
            new_tok = replacements[i]
            out.append(new_tok)
            out.extend([EXP_HOLE_ID] * _ID_ARITY[new_tok])
        else:
            out.append(tk)
    return tuple(out)


def allowed_tokens_for_hole(
    parsed: ParsedPartialDagLaw,
    hole_idx: int,
    max_tokens: int = 32,
) -> list[int]:
    """Return exact grammar- and scope-valid token IDs for ``hole_idx``."""
    cur_len = len(parsed.toks)
    # Every existing eq_slot hole will expand by at least +2 tokens (=, leaf, leaf)
    other_eq_extra = sum(
        2 for h in parsed.hole_indices if h != hole_idx and parsed.is_eq_slot[h]
    )
    budget_extra = max_tokens - cur_len - other_eq_extra

    sc = parsed.scope[hole_idx]
    d = parsed.depth[hole_idx]
    if parsed.is_eq_slot[hole_idx]:
        allowed: list[int] = []
        if budget_extra >= 2:
            allowed.append(DAG_EQ_ID)
        if (sc & 1) == 0 and d < 4 and budget_extra >= 4:
            allowed.append(_LET0_ID)
        if (sc & 1) != 0 and (sc & 2) == 0 and d < 4 and budget_extra >= 4:
            allowed.append(_LET1_ID)
        if not allowed:
            allowed.append(DAG_EQ_ID)
        return allowed

    # Tree slot: leaves always valid
    allowed = list(_LEAF_IDS)
    if (sc & 1) != 0:
        allowed.append(_REF0_ID)
    if (sc & 2) != 0:
        allowed.append(_REF1_ID)

    if d < 12:
        for op in _OP_IDS:
            ar = _ID_ARITY[op]
            if ar <= budget_extra:
                allowed.append(op)
    if (sc & 1) == 0 and d < 5 and 2 <= budget_extra:
        allowed.append(_LET0_ID)
    if (sc & 1) != 0 and (sc & 2) == 0 and d < 5 and 2 <= budget_extra:
        allowed.append(_LET1_ID)
    return allowed


# ------------------------------------------------------------------ Subtree-Absorbing Forward Corruption


def _dag_subtree_end(seq: Sequence[int], start: int) -> int:
    """Return exclusive end index of the prefix subtree rooted at ``start``."""
    need = 1
    i = start
    n = len(seq)
    while i < n and need > 0:
        need += _ID_ARITY.get(int(seq[i]), 0) - 1
        i += 1
    return i


def sample_corrupted_partial_dag_law(
    full_seq: Sequence[int],
    rng: random.Random,
) -> tuple[tuple[int, ...], dict[int, int]]:
    """Sample a reachable any-order partial DAG law along a random tree-expansion trajectory.

    Starts from ``(dom_id, HOLE)`` and randomly expands ``k ~ Uniform(0, n_nodes-1)``
    currently-open ``HOLE``s (matching the exact distribution of any-order unmasking!),
    returning ``(partial_seq, {hole_idx: true_token_id})``.
    """
    dom_id = int(full_seq[0])
    # Represent partial tree nodes as (tok_id, orig_index_in_full_seq)
    nodes: list[tuple[int, int]] = [(EXP_HOLE_ID, 1)]
    n_total = len(full_seq) - 1  # number of non-domain tokens
    n_reveal = rng.randint(0, max(0, n_total - 1))

    for _ in range(n_reveal):
        hole_pos = [idx for idx, (tk, _) in enumerate(nodes) if tk == EXP_HOLE_ID]
        if not hole_pos:
            break
        pick = rng.choice(hole_pos)
        _, orig_i = nodes[pick]
        true_tok = int(full_seq[orig_i])
        arity = _ID_ARITY[true_tok]
        if arity == 0:
            nodes[pick] = (true_tok, orig_i)
        else:
            # Find exact start indices of all `arity` children in `full_seq`
            child_entries: list[tuple[int, int]] = []
            cursor = orig_i + 1
            for _c in range(arity):
                child_entries.append((EXP_HOLE_ID, cursor))
                cursor = _dag_subtree_end(full_seq, cursor)
            nodes[pick : pick + 1] = [(true_tok, orig_i)] + child_entries

    partial_seq = (dom_id,) + tuple(tk for tk, _ in nodes)
    hole_targets = {
        i + 1: int(full_seq[orig_i])
        for i, (tk, orig_i) in enumerate(nodes)
        if tk == EXP_HOLE_ID
    }
    return partial_seq, hole_targets


# ------------------------------------------------------------------ Bidirectional Tree/DAG Transformer


def build_dag_rel_matrix(parsed: ParsedPartialDagLaw, T: int) -> list[list[int]]:
    """Build ``(T, T)`` pairwise structural edge relation matrix:
      0=other, 1=self, 2=parent->child, 3=child->parent, 4=sibling, 5=cross-side same-depth.
    """
    M = len(parsed.toks)
    rel = [[0] * T for _ in range(T)]
    children: dict[int, list[int]] = {}
    for i in range(M):
        rel[i][i] = 1
        p = parsed.parent[i]
        if p >= 0:
            rel[p][i] = 2
            rel[i][p] = 3
            for prev in children.get(p, ()):
                rel[prev][i] = 4
                rel[i][prev] = 4
            children.setdefault(p, []).append(i)
    # Cross-side same-depth relation (LHS node <-> RHS node at matching depth)
    for i in range(1, M):
        if parsed.side[i] == 1:
            di = parsed.depth[i]
            for j in range(1, M):
                if parsed.side[j] == 2 and parsed.depth[j] == di and rel[i][j] == 0:
                    rel[i][j] = 5
                    rel[j][i] = 5
    return rel


class _DagBidirectionalBlock(nn.Module):
    """Bidirectional self-attention block with pairwise DAG/tree edge biases + GELU FFN."""

    def __init__(self, d_model: int, n_heads: int, dropout: float = 0.0):
        super().__init__()
        self.d_model = d_model
        self.n_heads = n_heads
        self.head_dim = d_model // n_heads
        self.norm1 = nn.LayerNorm(d_model)
        self.qkv = nn.Linear(d_model, 3 * d_model, bias=False)
        self.proj = nn.Linear(d_model, d_model, bias=False)
        self.rel_bias = nn.Embedding(6, n_heads)
        self.norm2 = nn.LayerNorm(d_model)
        self.ffn = nn.Sequential(
            nn.Linear(d_model, d_model * 4),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(d_model * 4, d_model),
            nn.Dropout(dropout),
        )

    def forward(
        self,
        x: torch.Tensor,
        rel_mat: torch.Tensor,
        active_mask: torch.Tensor,
    ) -> torch.Tensor:
        B, T, D = x.shape
        h = self.norm1(x)
        q, k, v = self.qkv(h).chunk(3, dim=-1)
        q = q.view(B, T, self.n_heads, self.head_dim).transpose(1, 2)
        k = k.view(B, T, self.n_heads, self.head_dim).transpose(1, 2)
        v = v.view(B, T, self.n_heads, self.head_dim).transpose(1, 2)

        bias = self.rel_bias(rel_mat).permute(0, 3, 1, 2).to(q.dtype)  # (B, H, T, T)
        pad_mask = (~active_mask)[:, None, None, :]
        bias = bias.masked_fill(pad_mask, -1e9)

        sa = nn.functional.scaled_dot_product_attention(q, k, v, attn_mask=bias)
        sa = sa.transpose(1, 2).reshape(B, T, D)
        x = x + self.proj(sa)
        return x + self.ffn(self.norm2(x))


class DagMacroExpansionDiffusion(nn.Module):
    """Variable-size any-order hole-expansion diffusion model over DAG + macro EML laws.

    - NO fixed target-size conditioning and NO 1D left-to-right positional embeddings!
    - Embeds every node by: ``tok + depth + role + side(hdr/lhs/rhs) + scope(REF0/1) + Dewey path``.
    - Bidirectional attention with explicit 6-way tree/cross-equals edge biases.
    - Predicts logits over all ``DAG_OUT_VOCAB`` tokens in parallel at every ``HOLE``.
    """

    def __init__(
        self,
        d_model: int = 128,
        n_heads: int = 4,
        n_layers: int = 4,
        dropout: float = 0.05,
    ):
        super().__init__()
        self.d_model = d_model
        self.n_heads = n_heads
        self.n_layers = n_layers

        self.tok_emb = nn.Embedding(EXP_VOCAB_SIZE, d_model, padding_idx=EXP_PAD_ID)
        self.depth_emb = nn.Embedding(32, d_model)
        self.role_emb = nn.Embedding(5, d_model)
        self.side_emb = nn.Embedding(3, d_model)
        self.scope_emb = nn.Embedding(4, d_model)
        self.path_emb = nn.Embedding(128, d_model)

        self.blocks = nn.ModuleList(
            [_DagBidirectionalBlock(d_model, n_heads, dropout=dropout) for _ in range(n_layers)]
        )
        self.norm = nn.LayerNorm(d_model)
        self.head = nn.Linear(d_model, DAG_OUT_VOCAB)

    def forward(
        self,
        toks: torch.Tensor,
        depth: torch.Tensor,
        role: torch.Tensor,
        side: torch.Tensor,
        scope: torch.Tensor,
        path: torch.Tensor,
        rel_mat: torch.Tensor,
        active_mask: torch.Tensor,
    ) -> torch.Tensor:
        h = (
            self.tok_emb(toks)
            + self.depth_emb(depth.clamp(0, 31))
            + self.role_emb(role.clamp(0, 4))
            + self.side_emb(side.clamp(0, 2))
            + self.scope_emb(scope.clamp(0, 3))
            + self.path_emb(path.clamp(0, 127))
        )
        for blk in self.blocks:
            h = blk(h, rel_mat=rel_mat, active_mask=active_mask)
        return self.head(self.norm(h))


def collate_partial_dag_laws(
    parsed_list: Sequence[ParsedPartialDagLaw],
    device: torch.device,
) -> dict[str, torch.Tensor]:
    rs_core = _get_rust_core()
    if rs_core is not None and len(parsed_list) >= 4:
        r = rs_core.dag_law_parse_batch([p.toks for p in parsed_list], pad_id=EXP_PAD_ID, threads=4)
        return {
            "toks": torch.from_numpy(r["toks"]).to(device, non_blocking=True),
            "depth": torch.from_numpy(r["depth"]).to(device, non_blocking=True),
            "role": torch.from_numpy(r["role"]).to(device, non_blocking=True),
            "side": torch.from_numpy(r["side"]).to(device, non_blocking=True),
            "scope": torch.from_numpy(r["scope"]).to(device, non_blocking=True),
            "path": torch.from_numpy(r["path"]).to(device, non_blocking=True),
            "rel": torch.from_numpy(r["rel"]).to(device, non_blocking=True),
            "active": torch.from_numpy(r["active"]).to(device, non_blocking=True),
        }
    B = len(parsed_list)
    T = max(len(p.toks) for p in parsed_list)
    toks = torch.full((B, T), EXP_PAD_ID, dtype=torch.long)
    depth = torch.zeros((B, T), dtype=torch.long)
    role = torch.zeros((B, T), dtype=torch.long)
    side = torch.zeros((B, T), dtype=torch.long)
    scope = torch.zeros((B, T), dtype=torch.long)
    path = torch.zeros((B, T), dtype=torch.long)
    rel = torch.zeros((B, T, T), dtype=torch.long)
    active = torch.zeros((B, T), dtype=torch.bool)

    for bi, p in enumerate(parsed_list):
        L = len(p.toks)
        toks[bi, :L] = torch.tensor(p.toks, dtype=torch.long)
        depth[bi, :L] = torch.tensor(p.depth, dtype=torch.long)
        role[bi, :L] = torch.tensor(p.role, dtype=torch.long)
        side[bi, :L] = torch.tensor(p.side, dtype=torch.long)
        scope[bi, :L] = torch.tensor(p.scope, dtype=torch.long)
        path[bi, :L] = torch.tensor(p.path, dtype=torch.long)
        rel[bi] = torch.tensor(build_dag_rel_matrix(p, T), dtype=torch.long)
        active[bi, :L] = True

    return {
        "toks": toks.to(device, non_blocking=True),
        "depth": depth.to(device, non_blocking=True),
        "role": role.to(device, non_blocking=True),
        "side": side.to(device, non_blocking=True),
        "scope": scope.to(device, non_blocking=True),
        "path": path.to(device, non_blocking=True),
        "rel": rel.to(device, non_blocking=True),
        "active": active.to(device, non_blocking=True),
    }


# ------------------------------------------------------------------ Training


def train_dag_expansion_diffusion(
    model: DagMacroExpansionDiffusion,
    seqs: Sequence[Sequence[int]],
    epochs: int = 80,
    batch_size: int = 32,
    samples_per_seq: int = 2,
    lr: float = 2e-3,
    device: str | torch.device = "auto",
    seed: int = 42,
) -> dict[str, float]:
    """Train ``DagMacroExpansionDiffusion`` with random any-order subtree-absorbing corruption.

    Vectorizes hole masking on CPU and transfers once per batch so GPU utilization
    stays high without per-hole kernel launch overhead.
    """
    dev = resolve_device(device)
    model.to(dev)
    model.train()
    rng = random.Random(seed)
    torch.manual_seed(seed)

    valid_seqs = [list(s) for s in seqs if len(s) >= 4]
    if not valid_seqs:
        raise ValueError("No valid DAG law sequences for diffusion training")

    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-2)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=max(1, epochs))
    loss_fn = nn.CrossEntropyLoss()

    first_loss = 0.0
    last_loss = 0.0
    for ep in range(epochs):
        examples: list[tuple[ParsedPartialDagLaw, dict[int, int]]] = []
        for s in valid_seqs:
            for _ in range(samples_per_seq):
                pseq, targets = sample_corrupted_partial_dag_law(s, rng)
                if targets:
                    examples.append((parse_partial_dag_law(pseq), targets))
        rng.shuffle(examples)

        ep_loss = 0.0
        n_batches = 0
        for i in range(0, len(examples), batch_size):
            batch = examples[i : i + batch_size]
            parsed_b = [x[0] for x in batch]
            tgts_b = [x[1] for x in batch]
            bt = collate_partial_dag_laws(parsed_b, dev)

            # Vectorized CPU build of hole indices, targets, and grammar masks (single transfer!)
            b_idx_list: list[int] = []
            t_idx_list: list[int] = []
            tgt_list: list[int] = []
            mask_rows: list[list[float]] = []
            for bi, (parsed, tmap) in enumerate(zip(parsed_b, tgts_b)):
                for h_idx, true_tok in tmap.items():
                    allowed = allowed_tokens_for_hole(parsed, h_idx, max_tokens=48)
                    row_m = [-1e9] * DAG_OUT_VOCAB
                    for aid in allowed:
                        row_m[aid] = 0.0
                    row_m[true_tok] = 0.0
                    b_idx_list.append(bi)
                    t_idx_list.append(h_idx)
                    tgt_list.append(true_tok)
                    mask_rows.append(row_m)

            if not tgt_list:
                continue

            b_idx_t = torch.tensor(b_idx_list, dtype=torch.long, device=dev)
            t_idx_t = torch.tensor(t_idx_list, dtype=torch.long, device=dev)
            ht = torch.tensor(tgt_list, dtype=torch.long, device=dev)
            hm = torch.tensor(mask_rows, dtype=torch.float32, device=dev)

            logits = model(
                bt["toks"], bt["depth"], bt["role"], bt["side"],
                bt["scope"], bt["path"], bt["rel"], bt["active"],
            )
            hl = logits[b_idx_t, t_idx_t] + hm
            loss = loss_fn(hl, ht)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            ep_loss += float(loss.item())
            n_batches += 1

        sched.step()
        avg = ep_loss / max(1, n_batches)
        if ep == 0:
            first_loss = avg
        last_loss = avg

    model.eval()
    return {
        "first_loss": round(first_loss, 4),
        "final_loss": round(last_loss, 4),
        "n_seqs": len(valid_seqs),
    }


# ------------------------------------------------------------------ Any-Order Confidence-Ordered Best-First & Parallel MC Sampling


@torch.no_grad()
def generate_dag_laws_bestfirst(
    model: DagMacroExpansionDiffusion,
    book: LawBook,
    dom_tok: str = "<global>",
    k: int = 64,
    min_size: int = 7,
    max_size: int = 18,
    max_dag_tokens: int = 24,
    hole_policy: str = "min_entropy",
    length_norm: float = 1.0,
    top_m_per_hole: int = 4,
    max_expansions: int = 512,
    initial_partial: tuple[int, ...] | None = None,
    device: str | torch.device = "auto",
) -> list[DagLawCandidate]:
    """Confidence-ordered best-first any-order hole-expansion law generator.

    Matches ``t3z``'s winning ``bf_min_entropy`` strategy:
    - Scores ALL open ``HOLE``s simultaneously with the bidirectional DAG Transformer.
    - Picks the single lowest-entropy (highest-confidence) hole anywhere across
      ``lhs``, ``rhs``, and ``LET0``/``LET1`` (``hole_policy="min_entropy"``), or
      preorder leftmost hole (``hole_policy="leftmost"`` for ablation).
    - Length-normalized priority ``nlp / max(1, steps)**length_norm`` prevents
      tiny laws from starving deep size 10–18+ laws.
    - Supports arbitrary infilling via ``initial_partial``!
    """
    dev = resolve_device(device)
    model.to(dev)
    model.eval()

    dom_id = DAG_TOK2ID[dom_tok]
    start_seq = initial_partial if initial_partial is not None else (dom_id, EXP_HOLE_ID)
    # Heap item: (priority, true_nlp, steps, seq_tuple)
    heap: list[tuple[float, float, int, tuple[int, ...]]] = [(0.0, 0.0, 0, start_seq)]
    visited: set[tuple[int, ...]] = {start_seq}
    seen_laws: set[tuple[str, Node, Node]] = set()
    out: list[DagLawCandidate] = []
    expansions = 0

    while heap and len(out) < k and expansions < max_expansions:
        # Pop a micro-batch of partial states for batched GPU/CPU forward
        batch_items: list[tuple[float, float, int, tuple[int, ...]]] = []
        while heap and len(batch_items) < 16:
            prio, nlp, stp, seq = heapq.heappop(heap)
            if EXP_HOLE_ID not in seq:
                try:
                    d_tok, lhs, rhs = decode_dag_law(seq)
                except Exception:
                    continue
                sz = max(internal_count(lhs), internal_count(rhs))
                if min_size <= sz <= max_size:
                    if (d_tok, lhs, rhs) not in seen_laws and (d_tok, rhs, lhs) not in seen_laws:
                        if book.novelty_rejection_reason(lhs, rhs) is None:
                            seen_laws.add((d_tok, lhs, rhs))
                            out.append(
                                DagLawCandidate(
                                    lhs=lhs,
                                    rhs=rhs,
                                    dom_tok=d_tok,
                                    log_prob=-prio,
                                    source=f"dag_diff_{hole_policy}(toks={len(seq)},sz={sz})",
                                )
                            )
                            if len(out) >= k:
                                break
                continue
            batch_items.append((prio, nlp, stp, seq))

        if not batch_items or len(out) >= k:
            break

        expansions += len(batch_items)
        parsed_batch = [parse_partial_dag_law(item[3]) for item in batch_items]
        bt = collate_partial_dag_laws(parsed_batch, dev)
        logits = model(
            bt["toks"], bt["depth"], bt["role"], bt["side"],
            bt["scope"], bt["path"], bt["rel"], bt["active"],
        )

        for bi, (_, nlp, stp, seq) in enumerate(batch_items):
            parsed = parsed_batch[bi]
            if not parsed.hole_indices:
                continue

            # Compute grammar-masked distribution & entropy for EVERY open hole
            hole_dists: list[tuple[float, int, list[tuple[int, float]]]] = []
            for h_idx in parsed.hole_indices:
                allowed = allowed_tokens_for_hole(parsed, h_idx, max_tokens=max_dag_tokens)
                row = logits[bi, h_idx]
                vals = torch.tensor([float(row[aid].item()) for aid in allowed], dtype=torch.float32)
                logp = torch.log_softmax(vals, dim=-1)
                probs = torch.exp(logp)
                ent = float(-(probs * logp).sum().item())
                ranked_toks = sorted(
                    [(allowed[j], float(logp[j].item())) for j in range(len(allowed))],
                    key=lambda x: x[1],
                    reverse=True,
                )
                hole_dists.append((ent, h_idx, ranked_toks))

            if hole_policy == "leftmost":
                _, chosen_h, ranked_toks = hole_dists[0]
            else:
                # min_entropy: unmask the highest-confidence hole anywhere in the DAG!
                _, chosen_h, ranked_toks = min(hole_dists, key=lambda item: (item[0], item[1]))

            for tok_id, lp in ranked_toks[:top_m_per_hole]:
                nxt = expand_dag_hole(seq, chosen_h, tok_id)
                if len(nxt) > max_dag_tokens or nxt in visited:
                    continue
                visited.add(nxt)
                new_nlp = nlp - lp
                new_stp = stp + 1
                new_prio = new_nlp / (new_stp ** length_norm)
                heapq.heappush(heap, (new_prio, new_nlp, new_stp, nxt))

    out.sort(key=lambda c: c.log_prob, reverse=True)
    return out


@torch.no_grad()
def sample_dag_laws_mc(
    model: DagMacroExpansionDiffusion,
    book: LawBook,
    dom_tok: str = "<global>",
    n_samples: int = 64,
    min_size: int = 7,
    max_size: int = 18,
    max_dag_tokens: int = 24,
    temperature: float = 0.9,
    parallel_unmask_frac: float = 0.5,
    initial_partial: tuple[int, ...] | None = None,
    device: str | torch.device = "auto",
    seed: int = 0,
) -> list[DagLawCandidate]:
    """Parallel Monte-Carlo any-order unmasking (unmasks top confident holes simultaneously)."""
    dev = resolve_device(device)
    model.to(dev)
    model.eval()
    rng = random.Random(seed)
    torch.manual_seed(seed)

    dom_id = DAG_TOK2ID[dom_tok]
    start_seq = initial_partial if initial_partial is not None else (dom_id, EXP_HOLE_ID)
    states: list[tuple[tuple[int, ...], float, int]] = [(start_seq, 0.0, 0) for _ in range(n_samples)]
    completed: list[tuple[tuple[int, ...], float]] = []

    for _step in range(max_dag_tokens):
        active = [(idx, st) for idx, st in enumerate(states) if EXP_HOLE_ID in st[0]]
        if not active:
            break
        parsed_batch = [parse_partial_dag_law(st[0]) for _, st in active]
        bt = collate_partial_dag_laws(parsed_batch, dev)
        logits = model(
            bt["toks"], bt["depth"], bt["role"], bt["side"],
            bt["scope"], bt["path"], bt["rel"], bt["active"],
        )

        for bi, (s_idx, (seq, total_lp, n_steps)) in enumerate(active):
            parsed = parsed_batch[bi]
            # Rank open holes by entropy and unmask top `parallel_unmask_frac` (at least 1)
            scored: list[tuple[float, int, list[int], torch.Tensor]] = []
            for h_idx in parsed.hole_indices:
                allowed = allowed_tokens_for_hole(parsed, h_idx, max_tokens=max_dag_tokens)
                row = logits[bi, h_idx]
                vals = torch.tensor([float(row[aid].item()) for aid in allowed], dtype=torch.float32)
                logp = torch.log_softmax(vals, dim=-1)
                probs = torch.exp(logp)
                ent = float(-(probs * logp).sum().item())
                scored.append((ent, h_idx, allowed, vals))
            scored.sort(key=lambda x: x[0])
            n_pick = max(1, int(math.ceil(len(scored) * parallel_unmask_frac)))

            repls: dict[int, int] = {}
            cur_len = len(seq)
            step_lp = 0.0
            for _, h_idx, allowed, vals in scored[:n_pick]:
                # Keep token count strictly within budget when unmasking multiple holes in parallel
                valid_now = [
                    (j, aid) for j, aid in enumerate(allowed)
                    if cur_len + _ID_ARITY[aid] <= max_dag_tokens
                ]
                if not valid_now:
                    valid_now = [(j, aid) for j, aid in enumerate(allowed) if _ID_ARITY[aid] == 0]
                if not valid_now:
                    continue
                sub_vals = torch.tensor([float(vals[j].item()) for j, _ in valid_now], dtype=torch.float32)
                logp = torch.log_softmax(sub_vals, dim=-1)
                probs = torch.softmax(sub_vals / max(1e-3, temperature), dim=-1)
                pick_j = int(torch.multinomial(probs, 1).item())
                tok_id = valid_now[pick_j][1]
                repls[h_idx] = tok_id
                cur_len += _ID_ARITY[tok_id]
                step_lp += float(logp[pick_j].item())

            if not repls:
                continue
            nxt = expand_multiple_dag_holes(seq, repls)
            states[s_idx] = (nxt, total_lp + step_lp, n_steps + len(repls))
            if EXP_HOLE_ID not in nxt:
                completed.append((nxt, (total_lp + step_lp) / max(1, n_steps + len(repls))))

    seen_laws: set[tuple[str, Node, Node]] = set()
    out: list[DagLawCandidate] = []
    for seq, avg_lp in completed:
        try:
            d_tok, lhs, rhs = decode_dag_law(seq)
        except Exception:
            continue
        sz = max(internal_count(lhs), internal_count(rhs))
        if sz < min_size or sz > max_size:
            continue
        if (d_tok, lhs, rhs) in seen_laws or (d_tok, rhs, lhs) in seen_laws:
            continue
        if book.novelty_rejection_reason(lhs, rhs) is not None:
            continue
        seen_laws.add((d_tok, lhs, rhs))
        out.append(
            DagLawCandidate(
                lhs=lhs,
                rhs=rhs,
                dom_tok=d_tok,
                log_prob=avg_lp,
                source=f"dag_diff_mc(toks={len(seq)},sz={sz})",
            )
        )

    out.sort(key=lambda c: c.log_prob, reverse=True)
    return out
