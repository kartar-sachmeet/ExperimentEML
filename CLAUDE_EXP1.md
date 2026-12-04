# CLAUDE.md — EML Compositional Tree Architecture

**Project:** Gödel-Indexed Tokenization for Mathematical Language Models
**Owner:** Ricky (Sachmeet Singh Bhatia), Kartar AI Labs Pvt Ltd
**Phase:** 1 of 6 — Foundation Architecture
**Experiment:** 1 — Stand up the compositional tree substrate

---

## What this experiment is

Build the core representational substrate on which every later phase depends: binary trees of `eml` nodes with eight learned leaf embeddings and a recursive COMPOSE function that produces an embedding for any EML tree of any depth.

No discovery engine, no LLM, no training corpus, no dynamic vocabulary growth. Just the substrate, validated end-to-end on a handful of known EML identities from the paper.

## What this experiment is NOT

Explicitly out of scope. Do not let ambition expand the work:

- Not building a discovery engine (Phase 2).
- Not minting Gödel tokens dynamically (Phase 3).
- Not training a transformer on EML sequences (Phase 4).
- Not doing symbolic regression on data (Phase 5).
- Not exploring depth > 4 trees.
- Not handling DAG compression of shared subtrees.
- Not fine-tuning any pretrained model.

If any of these feel urgent, they go in `FUTURE.md`, not here.

## Reference

Odrzywołek, A. (2026). *All elementary functions from a single operator.* arXiv:2603.21852v2.

Operator: `eml(x, y) = exp(x) − ln(y)`, computed over ℂ using the principal branch.
Grammar: `S → 1 | x | y | eml(S, S)`.

---

## The architecture (fixed for this experiment)

### Tree representation

Algebraic data type with two variants:

```
Node = Leaf(id: int)                 # one of the 8 leaf tokens
     | EML(left: Node, right: Node)  # binary internal node
```

No other node types. Every internal node is an `eml` application.

### The eight leaf embeddings

Exactly eight learned vectors. No more, no less.

| Token ID | Symbol    | Role                                    |
|----------|-----------|-----------------------------------------|
| 0        | `1`       | The universal distinguished constant    |
| 1        | `x`       | Input variable 1                        |
| 2        | `y`       | Input variable 2                        |
| 3        | `z`       | Input variable 3                        |
| 4        | `[START]` | Sequence start marker                   |
| 5        | `[END]`   | Sequence end marker                     |
| 6        | `[EQ]`    | Equality / identity separator           |
| 7        | `[SEP]`   | General-purpose separator               |

Embedding dimension: **256**.
Total stored leaf parameters: **8 × 256 = 2,048**.
Every other token's embedding is computed by COMPOSE, never stored.

### COMPOSE function

A small neural network: `COMPOSE : ℝ²⁵⁶ × ℝ²⁵⁶ → ℝ²⁵⁶`.

Required properties:

- **Non-commutative.** `eml(x, y) ≠ eml(y, x)`, so COMPOSE must distinguish left from right child. Use separate input projections for left and right.
- **Non-linear.** Use GELU activation. Linearity cannot approximate exp/log composition.
- **Norm-stable.** Deep recursion must not explode or collapse magnitudes. Apply LayerNorm to the output.
- **Parameter-light.** Target ~400K parameters total. This is a small helper network, not the main model.

Reference architecture (PyTorch):

```python
class Compose(nn.Module):
    def __init__(self, dim=256, hidden=1024):
        super().__init__()
        self.left_proj  = nn.Linear(dim, dim)
        self.right_proj = nn.Linear(dim, dim)
        self.mlp = nn.Sequential(
            nn.Linear(2*dim, hidden),
            nn.GELU(),
            nn.Linear(hidden, dim),
        )
        self.norm = nn.LayerNorm(dim)

    def forward(self, left_emb, right_emb):
        l = self.left_proj(left_emb)
        r = self.right_proj(right_emb)
        out = self.mlp(torch.cat([l, r], dim=-1))
        return self.norm(out)
```

### Recursive tree walk

Computing the embedding of any EML tree is a bottom-up traversal:

```python
def embed_tree(node, leaf_table, compose):
    if isinstance(node, Leaf):
        return leaf_table[node.id]
    left  = embed_tree(node.left,  leaf_table, compose)
    right = embed_tree(node.right, leaf_table, compose)
    return compose(left, right)
```

No memoization in v1. Add memoization in Experiment 2 once the substrate is proven.

### Numerical evaluator (ground truth)

Alongside the neural embedder, maintain an exact numerical evaluator for validation:

```python
def eval_tree(node, env):
    if isinstance(node, Leaf):
        if node.id == 0: return complex(1, 0)
        if node.id == 1: return env['x']
        if node.id == 2: return env['y']
        if node.id == 3: return env['z']
        raise ValueError(f"Non-evaluable leaf: {node.id}")
    lv = eval_tree(node.left,  env)
    rv = eval_tree(node.right, env)
    return cmath.exp(lv) - cmath.log(rv)   # principal branch
```

Structural markers (4, 5, 6, 7) are not evaluable — they exist only for later sequence-level work.

---

## Deliverables for this experiment

Five concrete artifacts. Nothing more.

1. **`eml/tree.py`** — `Leaf`, `EML` dataclasses, tree construction helpers, pretty-printer.
2. **`eml/numeric.py`** — `eval_tree` with complex principal-branch arithmetic.
3. **`eml/compose.py`** — `Compose` module, `LeafTable` module (the 8 embeddings), `embed_tree` recursive walker.
4. **`eml/identities.py`** — Hand-coded EML trees for the paper's known identities at depth ≤ 4 (`exp(x)`, `ln(x)`, `e`, `0`, `-x`, and at least two more from the paper's Table 3).
5. **`tests/test_substrate.py`** — Sanity tests covering the three validation checks below.

## Validation checks

The substrate is considered working when all three pass:

**Check 1 — Numerical correctness.**
For each hand-coded identity tree, `eval_tree` returns the expected value to within 1e-10 at several probe points.

*Example:* The tree for `exp(x)` is `EML(Var('x'), Leaf(1))`. Evaluating at `x = 0.5` should give `exp(0.5) ≈ 1.6487...`.

**Check 2 — Embedding determinism and shape.**
`embed_tree` returns a vector of shape `(256,)` for any tree. Running it twice on the same tree returns identical vectors. Running it on two structurally distinct trees returns distinct vectors.

**Check 3 — Gradient flow.**
Define a trivial loss — for example, L2 distance between the embedding of a given tree and a target random vector. Run one optimizer step. Confirm that every leaf embedding used in the tree receives a non-zero gradient, and that COMPOSE parameters receive non-zero gradient. This proves the architecture is trainable end-to-end.

No actual training yet. Just confirm gradients flow. Training is Experiment 2.

---

## Compute

- **Hardware:** Laptop. CPU is fine. No GPU needed for this experiment.
- **Estimated time:** 1–2 focused sessions. This is a clean foundation, not a research contribution yet.
- **Cost:** Zero.

## Dependencies

- Python 3.11+
- PyTorch 2.x (CPU)
- NumPy
- pytest

No JAX yet — stay in PyTorch for now to simplify the downstream path to a transformer. JAX can come back in the discovery engine phase if vectorized enumeration needs it.

---

## Directory layout

```
eml-discovery/
├── CLAUDE.md                ← this file
├── FUTURE.md                ← anything out of scope parked here
├── pyproject.toml
├── eml/
│   ├── __init__.py
│   ├── tree.py
│   ├── numeric.py
│   ├── compose.py
│   └── identities.py
└── tests/
    └── test_substrate.py
```

## Working agreement with Claude

When working on this project:

1. **Stay in scope.** If a suggestion touches Phase 2+ material, park it in `FUTURE.md` and keep going.
2. **Be sharp, not agreeable.** If a design choice is wrong, say so directly. Ricky prefers correction over deference.
3. **No premature optimization.** Memoization, batching, JAX vectorization, and DAG compression are all later. v1 is readable and correct.
4. **Validate numerically at every step.** Any EML tree claimed to equal a known function must be checked by `eval_tree` against the expected value at multiple probe points before being committed.
5. **Reference the paper by equation number** (e.g., "paper eq. 3") when grounding claims about identities.

## Definition of done for Experiment 1

- All five deliverables exist and are importable.
- All three validation checks pass.
- At least 5 known identities from the paper are encoded as EML trees and numerically verified.
- A short `README.md` at the repo root explains how to run the tests and what the architecture is.

When this is done, Experiment 1 closes. Experiment 2 (either: memoization + DAG handling, or: brute-force enumeration at depth ≤ 4 matching the paper's exhaustive search) gets its own CLAUDE.md.
