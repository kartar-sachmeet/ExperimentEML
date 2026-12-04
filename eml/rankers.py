"""Exp 9 step 2: rank one candidate set three ways (the CLAUDE.md protocol).

Task: **inverse search**.  A target is a function of ``x`` given only by its
values at the eight ``WIDE_PROBES``; a candidate is any tree over ``{1, x}``
up to ``N_MAX`` internals (``eml.corpus.AllTrees``, 862,118 trees at 8); a
candidate *solves* the target when it is good, unambiguous and in the
target's class.  Each ranker orders all candidates; the cost of a target is
the (expected) position of the first solving candidate, i.e. the number of
candidates a verifier checks before the first verified solution.  Ties are
broken uniformly at random, so a tie block of ``T`` candidates with ``H``
solutions costs ``(T + 1) / (H + 1)`` in expectation.

The three rankers:

1. ``heuristic``: cost order, smaller trees first (the order of every
   exhaustive search in this repo); ties within a size.
2. ``id``: one learned vector per whole tree (its row, i.e. its Gödel number)
   seen in training, a shared zero vector for every other tree, scored against
   a learned target encoding.  This is the lookup-table embedding the
   protocol warns about.
3. ``tree``: a compositional encoder, ``h(eml(a, b)) = f(h(a), h(b))``, over
   structure only (never the candidate's values, which would be the
   verifier itself), scored against the same kind of target encoding.

Both learned rankers are trained on training classes only, with a full
softmax over every training-size tree; test classes have no tree of training
size, so every solution they have is a tree the models never saw.
"""
from __future__ import annotations

import time

import numpy as np
import torch
from torch import nn

from eml.corpus import AllTrees

FEAT = 32


def target_features(v: np.ndarray) -> np.ndarray:
    """(B, 8) complex values -> (B, 32) features: asinh of Re and Im, log modulus,
    and the angle, per probe."""
    v = np.asarray(v)
    a = np.abs(v)
    f = [np.arcsinh(v.real), np.arcsinh(v.imag), np.log(a + 1e-12) / 10, np.angle(v) / np.pi]
    return np.concatenate(f, axis=1).astype(np.float32)


def expected_rank(scores: np.ndarray, hit: np.ndarray) -> float:
    """Expected position (1-based) of the first hit, with random tie-breaking."""
    best = scores[hit].max()
    greater = int((scores > best).sum())
    tie = scores == best
    return greater + (int(tie.sum()) + 1) / (int((tie & hit).sum()) + 1)


class TargetEncoder(nn.Module):
    def __init__(self, d: int = 128, width: int = 256):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(FEAT, width), nn.GELU(), nn.Linear(width, width), nn.GELU(),
                                 nn.Linear(width, d))

    def forward(self, f):
        return self.net(f)


class TreeEncoder(nn.Module):
    """Bottom-up: two leaf vectors and one combine network shared by every node."""

    def __init__(self, d: int = 128, width: int = 256):
        super().__init__()
        self.leaf = nn.Parameter(torch.randn(2, d) * 0.5)
        self.comb = nn.Sequential(nn.Linear(2 * d, width), nn.GELU(), nn.Linear(width, width), nn.GELU(),
                                  nn.Linear(width, d))
        self.norm = nn.LayerNorm(d)

    def forward(self, A: AllTrees, upto: int, chunk: int = 200_000):
        """Vectors for every row of size <= ``upto`` (rows are size-ordered)."""
        h = self.leaf
        dev = self.leaf.device
        cache = self.__dict__.setdefault("_idx", {})
        for n in range(1, upto + 1):
            key = (id(A), n, str(dev))
            if key not in cache:
                sl = A.rows_of_size(n)
                cache[key] = (torch.as_tensor(A.left[sl], dtype=torch.long, device=dev),
                              torch.as_tensor(A.right[sl], dtype=torch.long, device=dev))
            li, ri = cache[key]
            outs = []
            for lo in range(0, len(li), chunk):
                x = torch.cat([h[li[lo:lo + chunk]], h[ri[lo:lo + chunk]]], 1)
                outs.append(self.norm(self.comb(x)))
            h = torch.cat([h] + outs)
        return h


class IdEncoder(nn.Module):
    """A free vector per training-size row; every other row gets 0."""

    def __init__(self, n_rows: int, d: int = 128):
        super().__init__()
        self.emb = nn.Parameter(torch.randn(n_rows, d) * 0.1)

    def forward(self, A: AllTrees, upto: int):
        n = A.offsets[upto + 1]
        if n <= len(self.emb):
            return self.emb[:n]
        return torch.cat([self.emb, torch.zeros(n - len(self.emb), self.emb.shape[1])])


class Ranker(nn.Module):
    def __init__(self, trees: nn.Module, d: int = 128):
        super().__init__()
        self.trees = trees
        self.target = TargetEncoder(d)
        self.log_scale = nn.Parameter(torch.tensor(2.0))

    def scores(self, h, f):
        return self.log_scale.exp() * self.target(f) @ h.T


def row_vectors(tree_enc: TreeEncoder, A: AllTrees, rows: np.ndarray, chunk: int = 200_000) -> tuple[torch.Tensor, dict[int, int]]:
    """Differentiable bottom-up encoder vectors for just the unique subtrees of ``rows``."""
    dev = tree_enc.leaf.device
    need: set[int] = set()
    stack = [int(r) for r in rows if int(r) >= 2]
    while stack:
        r = stack.pop()
        if r in need:
            continue
        need.add(r)
        l, rr = int(A.left[r]), int(A.right[r])
        if l >= 2:
            stack.append(l)
        if rr >= 2:
            stack.append(rr)
    ordered = sorted(need)
    pos = {0: 0, 1: 1}
    for k, r in enumerate(ordered, start=2):
        pos[r] = k
    by_size: dict[int, list[int]] = {}
    for r in ordered:
        by_size.setdefault(int(A.size[r]), []).append(r)
    h = tree_enc.leaf
    for sz in sorted(by_size):
        rs = np.asarray(by_size[sz], dtype=np.int64)
        li = torch.as_tensor([pos[int(x)] for x in A.left[rs]], dtype=torch.long, device=dev)
        ri = torch.as_tensor([pos[int(x)] for x in A.right[rs]], dtype=torch.long, device=dev)
        outs = []
        for lo in range(0, len(rs), chunk):
            x = torch.cat([h[li[lo:lo + chunk]], h[ri[lo:lo + chunk]]], 1)
            outs.append(tree_enc.norm(tree_enc.comb(x)))
        h = torch.cat([h] + outs)
    idx = torch.as_tensor([pos[int(r)] for r in rows], dtype=torch.long, device=dev)
    return h[idx], pos


def train(model: Ranker, A: AllTrees, classes: np.ndarray, upto: int, steps: int = 1500, batch: int = 256,
          lr: float = 2e-3, seed: int = 0, log=print, negatives: int = 0) -> list:
    """Multi-positive softmax over every row of size <= ``upto`` (or sampled
    negatives via ``row_vectors`` when ``negatives > 0``): maximize the
    probability mass on the target class's members."""
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    dev = next(model.parameters()).device
    n = A.offsets[upto + 1]
    cls_rows_np = A.cls[:n]
    cls_rows = None if negatives > 0 else torch.as_tensor(cls_rows_np, dtype=torch.long, device=dev)
    first = np.full(len(A.class_min), -1)
    rows = np.nonzero(cls_rows_np >= 0)[0]
    first[A.cls[rows][::-1]] = rows[::-1]
    feats = target_features(A.vals[first[classes]])
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    hist = []
    for s in range(steps):
        idx = rng.choice(len(classes), batch, replace=False)
        bc = classes[idx]
        if negatives > 0:
            pos_rows = first[bc]
            neg_rows = rng.integers(0, n, size=negatives, dtype=np.int64)
            cand_rows = np.unique(np.concatenate([pos_rows, neg_rows]))
            h, _ = row_vectors(model.trees, A, cand_rows)
            cand_cls = torch.as_tensor(cls_rows_np[cand_rows], dtype=torch.long, device=dev)
            c = torch.as_tensor(bc, dtype=torch.long, device=dev)
            pos = cand_cls[None, :] == c[:, None]
        else:
            c = torch.as_tensor(bc, dtype=torch.long, device=dev)
            h = model.trees(A, upto)
            pos = cls_rows[None, :] == c[:, None]
        logits = model.scores(h, torch.as_tensor(feats[idx], device=dev))
        loss = (torch.logsumexp(logits, 1) - torch.logsumexp(logits.masked_fill(~pos, -1e9), 1)).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
        sched.step()
        if s % 100 == 0 or s == steps - 1:
            hist.append((s, loss.item()))
            log(f"    step {s}: loss {loss.item():.3f}")
    return hist


@torch.no_grad()
def rank_targets(model: Ranker | None, A: AllTrees, classes: np.ndarray, upto: int) -> tuple[list, float]:
    """Expected first-hit position for each target class (``model=None``: cost
    order).  Returns ranks and the seconds spent on scoring."""
    t0 = time.time()
    cl = A.cls[:A.offsets[upto + 1]]
    if model is None:
        scores_all = -A.size[:len(cl)].astype(np.float64)
    else:
        h = model.trees(A, upto)
    rows_by_class = {}
    sel = np.isin(cl, classes)
    for r in np.nonzero(sel)[0]:
        rows_by_class.setdefault(int(cl[r]), []).append(r)
    ranks = []
    for c in classes:
        rows = np.asarray(rows_by_class[int(c)])
        hit = np.zeros(len(cl), bool)
        hit[rows] = True
        if model is None:
            s = scores_all
        else:
            f = torch.as_tensor(target_features(A.vals[rows[:1]]))
            s = model.scores(h, f)[0].double().numpy()
        ranks.append(expected_rank(s, hit))
    return ranks, time.time() - t0


@torch.no_grad()
def tree_vectors(tree_enc: TreeEncoder, seqs: list) -> torch.Tensor:
    """Encoder vectors for arbitrary trees given as prefix strings over
    ``E 1 x`` (ints 0, 1, 2), any size: nodes are batched by height."""
    nodes = {}                     # (left id, right id) or leaf -> node id, shared across trees
    height, kids, roots = [], [], []
    for s in seqs:
        st = []
        for t in reversed(s):
            if t != 0:
                st.append(t - 1)                       # leaves: node 0 is "1", node 1 is "x"
            else:
                a, b = st.pop(), st.pop()
                k = nodes.get((a, b))
                if k is None:
                    k = nodes[(a, b)] = 2 + len(kids)
                    kids.append((a, b))
                    height.append(1 + max(height[a - 2] if a >= 2 else 0, height[b - 2] if b >= 2 else 0))
                st.append(k)
        roots.append(st[0])
    dev = tree_enc.leaf.device
    h = torch.empty(2 + len(kids), tree_enc.leaf.shape[1], device=dev)
    h[:2] = tree_enc.leaf
    if kids:
        kid = torch.as_tensor(kids, dtype=torch.long, device=dev)
        hgt = np.asarray(height)
        for lev in range(1, int(hgt.max()) + 1):
            ids = np.nonzero(hgt == lev)[0]
            ii = torch.as_tensor(ids, device=dev)
            x = torch.cat([h[kid[ii, 0]], h[kid[ii, 1]]], 1)
            h[ii + 2] = tree_enc.norm(tree_enc.comb(x))
    return h[torch.as_tensor(roots, device=dev)]


@torch.no_grad()
def partial_tree_vectors(tree_enc: TreeEncoder, prefixes: list, hole_vec: torch.Tensor | None = None) -> torch.Tensor:
    """Encoder vectors for partial (or complete) prefix sequences over ``E 1 x``.

    Open slots in an incomplete prefix are filled with a neutral hole embedding
    (``tree_enc.leaf.mean(0)`` by default), turning every valid prefix into a
    complete tree that can be scored inside best-first search."""
    nodes = {}
    height, kids, roots = [], [], []
    for pre in prefixes:
        need = 1
        for t in pre:
            need += 1 if t == 0 else -1
        completed = list(pre) + [-1] * max(0, need)
        st = []
        for t in reversed(completed):
            if t == -1:
                st.append(2)                           # hole embedding at index 2
            elif t != 0:
                st.append(t - 1)                       # 0="1", 1="x"
            else:
                a, b = st.pop(), st.pop()
                k = nodes.get((a, b))
                if k is None:
                    k = nodes[(a, b)] = 3 + len(kids)
                    kids.append((a, b))
                    height.append(1 + max(height[a - 3] if a >= 3 else 0, height[b - 3] if b >= 3 else 0))
                st.append(k)
        roots.append(st[0])
    dev = tree_enc.leaf.device
    h = torch.empty(3 + len(kids), tree_enc.leaf.shape[1], device=dev)
    h[:2] = tree_enc.leaf
    h[2] = tree_enc.leaf.mean(0) if hole_vec is None else hole_vec.to(dev)
    if kids:
        kid = torch.as_tensor(kids, dtype=torch.long, device=dev)
        hgt = np.asarray(height)
        for lev in range(1, int(hgt.max()) + 1):
            ids = np.nonzero(hgt == lev)[0]
            ii = torch.as_tensor(ids, device=dev)
            x = torch.cat([h[kid[ii, 0]], h[kid[ii, 1]]], 1)
            h[ii + 3] = tree_enc.norm(tree_enc.comb(x))
    return h[torch.as_tensor(roots, device=dev)]


def summarize(ranks, budgets=(10, 100, 1_000, 10_000, 100_000)) -> dict:
    r = np.asarray(ranks)
    return {"n": int(len(r)), "median": float(np.median(r)), "geo_mean": float(np.exp(np.log(r).mean())),
            "mean": float(r.mean()),
            "solved_within": {str(b): float((r <= b).mean()) for b in budgets}}
