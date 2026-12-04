"""Validation checks for Experiment 1 substrate.

Three checks, per CLAUDE.md:
  1. Numerical correctness of hand-coded identities.
  2. Embedding determinism and shape.
  3. Gradient flow through leaf table and Compose.
"""
from __future__ import annotations

import cmath

import pytest
import torch

from eml.compose import EMBED_DIM, Compose, LeafTable, embed_tree
from eml.identities import IDENTITIES
from eml.numeric import eval_tree
from eml.tree import EML, Leaf, var, one


# ---- Probe points: avoid x near branch cut, keep |x|, |y|, |z| modest ------

PROBES: list[dict[str, complex]] = [
    {"x": complex(0.5, 0.0),  "y": complex(1.3, 0.0),  "z": complex(2.1, 0.0)},
    {"x": complex(0.1, 0.2),  "y": complex(0.9, 0.4),  "z": complex(1.1, -0.3)},
    {"x": complex(-0.4, 0.0), "y": complex(2.0, 0.0),  "z": complex(0.7, 0.0)},
    {"x": complex(1.0, -0.5), "y": complex(1.5, 0.6),  "z": complex(0.8, 0.2)},
]

TOL = 1e-10


# ---- Check 1 ---------------------------------------------------------------

@pytest.mark.parametrize("name", list(IDENTITIES.keys()))
def test_identity_numerical(name: str) -> None:
    tree, expected = IDENTITIES[name]
    for env in PROBES:
        got = eval_tree(tree, env)
        want = expected(env)
        assert abs(got - want) < TOL, (
            f"{name} mismatch at {env}: got {got}, want {want}"
        )


# ---- Check 2 ---------------------------------------------------------------

def _fresh_modules(seed: int = 0) -> tuple[LeafTable, Compose]:
    torch.manual_seed(seed)
    return LeafTable(), Compose()


def test_embedding_shape_and_determinism() -> None:
    leaf_table, compose = _fresh_modules()
    tree = IDENTITIES["ln(x)"][0]

    e1 = embed_tree(tree, leaf_table, compose)
    e2 = embed_tree(tree, leaf_table, compose)

    assert e1.shape == (EMBED_DIM,)
    assert torch.equal(e1, e2), "embedding is non-deterministic for the same tree"


def test_distinct_trees_distinct_embeddings() -> None:
    leaf_table, compose = _fresh_modules()
    a = IDENTITIES["exp(x)"][0]
    b = IDENTITIES["ln(x)"][0]
    ea = embed_tree(a, leaf_table, compose)
    eb = embed_tree(b, leaf_table, compose)
    assert not torch.allclose(ea, eb), "structurally distinct trees produced equal embeddings"


def test_compose_non_commutative() -> None:
    """Sanity: eml(x, 1) and eml(1, x) must embed differently."""
    leaf_table, compose = _fresh_modules()
    t1 = EML(var("x"), one())
    t2 = EML(one(), var("x"))
    e1 = embed_tree(t1, leaf_table, compose)
    e2 = embed_tree(t2, leaf_table, compose)
    assert not torch.allclose(e1, e2), "Compose is acting commutatively"


# ---- Check 3 ---------------------------------------------------------------

def test_gradient_flow() -> None:
    leaf_table, compose = _fresh_modules()
    tree = IDENTITIES["ln(x)"][0]  # uses leaves 0 ('1') and 1 ('x')

    target = torch.randn(EMBED_DIM)
    emb = embed_tree(tree, leaf_table, compose)
    loss = ((emb - target) ** 2).mean()
    loss.backward()

    grad = leaf_table.embedding.weight.grad
    assert grad is not None, "leaf table received no gradient"

    used_ids = {0, 1}  # leaves appearing in the ln(x) tree
    for lid in used_ids:
        g = grad[lid]
        assert g.abs().sum().item() > 0, f"leaf {lid} got zero gradient"

    unused_ids = set(range(8)) - used_ids
    for lid in unused_ids:
        g = grad[lid]
        assert g.abs().sum().item() == 0, f"unused leaf {lid} got non-zero gradient"

    for name, p in compose.named_parameters():
        assert p.grad is not None, f"Compose param {name} has no grad"
        assert p.grad.abs().sum().item() > 0, f"Compose param {name} got zero gradient"
