"""Neural substrate: 8 learned leaf embeddings + recursive COMPOSE."""
from __future__ import annotations

import torch
import torch.nn as nn

from eml.tree import EML, Leaf, Node, NUM_LEAVES

EMBED_DIM = 256


class LeafTable(nn.Module):
    """Stores the eight learned leaf embeddings. Nothing else is ever stored."""

    def __init__(self, dim: int = EMBED_DIM, num_leaves: int = NUM_LEAVES) -> None:
        super().__init__()
        self.dim = dim
        self.embedding = nn.Embedding(num_leaves, dim)
        nn.init.normal_(self.embedding.weight, mean=0.0, std=0.02)

    def forward(self, leaf_id: int) -> torch.Tensor:
        idx = torch.tensor(leaf_id, dtype=torch.long, device=self.embedding.weight.device)
        return self.embedding(idx)


class Compose(nn.Module):
    """Non-commutative, non-linear, norm-stable composition: R^d x R^d -> R^d."""

    def __init__(self, dim: int = EMBED_DIM, hidden: int = 1024) -> None:
        super().__init__()
        self.dim = dim
        self.left_proj = nn.Linear(dim, dim)
        self.right_proj = nn.Linear(dim, dim)
        self.mlp = nn.Sequential(
            nn.Linear(2 * dim, hidden),
            nn.GELU(),
            nn.Linear(hidden, dim),
        )
        self.norm = nn.LayerNorm(dim)

    def forward(self, left_emb: torch.Tensor, right_emb: torch.Tensor) -> torch.Tensor:
        l = self.left_proj(left_emb)
        r = self.right_proj(right_emb)
        out = self.mlp(torch.cat([l, r], dim=-1))
        return self.norm(out)


def embed_tree(node: Node, leaf_table: LeafTable, compose: Compose) -> torch.Tensor:
    if isinstance(node, Leaf):
        return leaf_table(node.id)
    left = embed_tree(node.left, leaf_table, compose)
    right = embed_tree(node.right, leaf_table, compose)
    return compose(left, right)
