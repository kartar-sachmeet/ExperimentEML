"""Exact CPU maximum-inner-product search over a fixed snapshot of 24-D keys.

Spatial blocks need not be contiguous in time. Index only the visible history.
Construction and summary work are separate from the number of keys scored.
"""

from operator import index

import numpy as np
import torch


def _array(x, rank):
    if (
        not isinstance(x, torch.Tensor)
        or x.device.type != "cpu"
        or not x.is_floating_point()
        or x.ndim != rank
        or x.shape[-1] != 24
    ):
        raise ValueError("expected floating CPU tensor with last dimension 24")
    a = x.detach().double().numpy()
    if not np.isfinite(a).all():
        raise ValueError("nonfinite input")
    return a


class BlockIndex:
    """Query-independent PCA partition, coarse blocks and small leaf blocks.

    Bounds use component extrema and the maximum residual norm, including
    outliers. For any prefix p, q.x <= box(q[:p]) + ||q[p:]|| max ||x[p:]||.
    Scores use float64. Ties go to the smaller original position.
    """

    def __init__(self, keys, block_size=128):
        x = _array(keys, 2)
        self.block_size = index(block_size)
        if self.block_size < 1:
            raise ValueError("positive block_size required")
        self.n = len(x)
        if not self.n:
            return
        # Collapse exact repeats, retaining every original position.
        unique, inv, counts = np.unique(
            x, axis=0, return_inverse=True, return_counts=True
        )
        self.positions = np.argsort(inv.ravel(), kind="stable")
        self.starts = counts.cumsum() - counts
        self.counts = counts
        centered = unique - unique.mean(0)
        self.axes = np.linalg.eigh(centered.T @ centered)[1][:, ::-1].copy()
        z = centered @ self.axes
        self.scale = np.linalg.norm(unique, axis=1).max()
        # Split on the widest rotated coordinate. Each coarse region owns
        # contiguous leaf ranges in the permutation, including the short tail.
        order = np.arange(len(unique))
        coarse, leaves, children = [], [], []
        leaf_size = min(8, self.block_size)

        def partition(lo, hi, size):
            if hi - lo <= size:
                if size == leaf_size:
                    leaves.append(lo)
                else:
                    coarse.append(lo)
                    children.append(len(leaves))
                    partition(lo, hi, leaf_size)
                return
            ids = order[lo:hi]
            points = z[ids]
            axis = np.ptp(points, axis=0).argmax()
            mid = (lo + hi) // 2
            ids[:] = ids[np.argpartition(points[:, axis], mid - lo)]
            partition(lo, mid, size)
            partition(mid, hi, size)

        partition(0, len(unique), self.block_size)
        self.order = order
        self.keys = unique[order]
        self.leaves = np.array(leaves + [len(order)])
        self.children = np.array(children + [len(leaves)])
        rotated = z[order]
        self.levels = []
        for starts in [coarse, leaves] if coarse else [leaves]:
            lows = np.minimum.reduceat(rotated, starts, axis=0)
            highs = np.maximum.reduceat(rotated, starts, axis=0)
            radii = np.maximum.reduceat(np.linalg.norm(rotated, axis=1), starts)
            self.levels.append((lows, highs, radii))
        self.center = unique.mean(0)

    def search(self, query, k=32):
        """Return descending original indices and counts of summary and key scores."""
        q = _array(query, 1)
        k = index(k)
        if k < 0:
            raise ValueError("nonnegative k required")
        k = min(k, self.n)
        stats = dict(keys_scored=0, blocks_scored=0, leaves_scored=0)
        if not k or not np.any(q):
            return torch.arange(k, dtype=torch.long), stats
        r = self.axes.T @ q
        norm = np.linalg.norm(r)
        offset = self.center @ q
        # Guard against roundoff in rotation, centering and summation.
        slack = 1e-12 * self.scale * norm

        def bounds(level, ids):
            low, high, radius = self.levels[level]
            stats["blocks_scored"] += len(ids)
            box = high[ids] @ np.maximum(r, 0) + low[ids] @ np.minimum(r, 0)
            return offset + np.minimum(box, radius[ids] * norm) + slack

        def ranges(edges, ids):
            sizes = edges[ids + 1] - edges[ids]
            return np.repeat(edges[ids] - (sizes.cumsum() - sizes), sizes) + np.arange(
                sizes.sum()
            )

        ids = np.arange(len(self.levels[0][0]))
        upper = bounds(0, ids)
        # Obtain a feasible cutoff from promising leaves, then revisit every
        # other coarse block whose upper bound can still reach that cutoff.
        if len(self.levels) == 2:
            first = upper.argmax()
            initial = np.arange(self.children[first], self.children[first + 1])
            initial_upper = bounds(1, initial)
        else:
            initial, initial_upper = ids, upper

        best_ids = np.empty(0, dtype=np.int64)
        best_scores = np.empty(0)
        cutoff = -np.inf

        def visit(leaves, scores):
            nonlocal best_ids, best_scores, cutoff
            ranked = np.argsort(-scores)
            width = max(1, (k + 7) // 8)
            while len(ranked) and scores[ranked[0]] >= cutoff:
                take = ranked[:width]
                take = take[scores[take] >= cutoff]
                ranked = ranked[width:]
                ix = ranges(self.leaves, leaves[take])
                stats["leaves_scored"] += len(take)
                stats["keys_scored"] += len(ix)
                values = self.keys[ix] @ q
                gids = self.order[ix]
                # Expand only the first k occurrences of any identical vector.
                sizes = np.minimum(self.counts[gids], k)
                pos = np.repeat(
                    self.starts[gids] - (sizes.cumsum() - sizes), sizes
                ) + np.arange(sizes.sum())
                candidates = np.concatenate((best_ids, self.positions[pos]))
                values = np.concatenate((best_scores, np.repeat(values, sizes)))
                keep = np.lexsort((candidates, -values))[:k]
                best_ids, best_scores = candidates[keep], values[keep]
                if len(best_ids) == k:
                    cutoff = best_scores[-1]
                width = min(width * 2, 512)

        visit(initial, initial_upper)
        if len(self.levels) == 2:
            remaining = ids[(ids != first) & (upper >= cutoff)]
            if len(remaining):
                rest = ranges(self.children, remaining)
                visit(rest, bounds(1, rest))
        return torch.from_numpy(best_ids), stats
