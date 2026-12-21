"""Compare exact hierarchical search and approximate patch routing with exhaustive top-k."""

import json
from statistics import median
from time import perf_counter

import numpy as np
import torch

from .block_search import BlockIndex
from .byte_patches import BytePatcher
from .context_bench import document, load, Prefix, LARGE
from .hybrid_scale import load_pinned_corpus


class PatchIndex:
    """Represent each patch by its largest-norm key. Rerank neighboring raw bytes."""

    def __init__(self, keys, text, patcher, budget=128):
        if len(keys) != len(text) or len(text) < 1 or budget < 1:
            raise ValueError("invalid patch input")
        self.keys = keys
        self.budget = budget
        # Snapshot of visible history only. Include an unfinished suffix for this query.
        self.ends = torch.tensor(patcher.offsets(text))
        norm = keys.norm(dim=1).numpy()
        ends = self.ends.numpy()
        best = np.maximum.reduceat(norm, ends[:-1])
        winners = np.flatnonzero(norm == np.repeat(best, np.diff(ends)))
        ids = winners[np.searchsorted(winners, ends[:-1])]
        self.reps = keys[torch.from_numpy(ids)]
        self.width = int(self.ends.diff().max())

    def search(self, query, k):
        n = len(self.keys)
        if not 1 <= k <= n:
            raise ValueError("invalid k")
        blocks = (
            (self.reps @ query).topk(min(len(self.reps), max(self.budget, k))).indices
        )
        # Include the preceding and following 8 bytes to preserve split assignments.
        ix = self.ends[blocks, None] + torch.arange(-8, self.width + 8)
        ix = ix[(ix >= 0) & (ix < self.ends[blocks + 1, None] + 8) & (ix < n)].unique()
        top = (self.keys[ix] @ query).topk(k).indices
        return ix[top], dict(keys_scored=len(ix), blocks_scored=len(self.reps))


def bytes_used(obj):
    if isinstance(obj, np.ndarray):
        return obj.nbytes
    if isinstance(obj, torch.Tensor):
        return obj.nbytes
    if isinstance(obj, (tuple, list)):
        return sum(map(bytes_used, obj))
    return 0


@torch.inference_mode()
def compare(model, n, kind, patchers, rep=0):
    methods = ["scan", "tree", *patchers]
    records = {m: [] for m in methods}
    prefill = []
    for text, queries in document(n, kind, rep):
        t = perf_counter()
        p = Prefix(model, text)
        prefill.append(perf_counter() - t)
        baseline = {}
        for method in methods:
            p.index = None
            t = perf_counter()
            if method == "tree":
                p.build(BlockIndex)
            if method in patchers:
                p.build(PatchIndex, text=text, patcher=patchers[method])
            setup = perf_counter() - t
            storage = (
                sum(
                    bytes_used(v)
                    for v in vars(p.index).values()
                    if v is not p.k
                    and not (isinstance(p.index, PatchIndex) and v is p.index.keys)
                )
                if p.index
                else 0
            )
            opts = dict(k=32, local=2048, routed=method != "scan")
            p.ask(queries[0][0], **opts)
            runs = []
            for key, answer, pos in queries:
                t = perf_counter()
                logits, ids, stats = p.ask(key, **opts)
                ms = 1000 * (perf_counter() - t)
                offsets = set(ids.tolist())
                if method == "scan":
                    baseline[key] = (logits, offsets)
                reference, expected = baseline[key]
                runs.append(
                    dict(
                        ms=ms,
                        selected=pos in offsets,
                        overlap=len(offsets & expected),
                        same=int(logits.argmax()) == int(reference.argmax()),
                        max_error=float((logits - reference).abs().max()),
                        correct=int(logits.argmax()) == answer,
                        keys=stats.get("keys_scored", p.n),
                        blocks=stats.get("blocks_scored", 0),
                    )
                )
            records[method].append(dict(setup=setup, extra_bytes=storage, runs=runs))
        del p
    summary = {}
    for method, sides in records.items():
        rows = sides[0]["runs"] + sides[1]["runs"]
        summary[method] = dict(
            total_setup_s=sum(s["setup"] for s in sides),
            index_bytes=max(s["extra_bytes"] for s in sides),
            median_ms=median(r["ms"] for r in rows),
            mean_keys=sum(r["keys"] for r in rows) / 12,
            mean_blocks=sum(r["blocks"] for r in rows) / 12,
            top32_overlap=sum(r["overlap"] for r in rows) / (12 * 32),
            prediction_matches=sum(r["same"] for r in rows),
            max_logit_error=max(r["max_error"] for r in rows),
            selected=sum(r["selected"] for r in rows),
            paired=sum(
                a["correct"] and b["correct"] for a, b in zip(rows[:6], rows[6:])
            ),
        )
    return dict(n=n, kind=kind, rep=rep, total_prefill_s=sum(prefill), summary=summary)


if __name__ == "__main__":
    torch.set_num_threads(1)
    model, digest = load(42)
    corpus = load_pinned_corpus()
    train = [
        bytes(row)
        for x, _ in corpus.batches("train", 131072, 16, 73)
        for row in x.tolist()
    ]
    patchers = {
        "fixed4": BytePatcher.fixed(4),
        "fixed6": BytePatcher.fixed(6),
        "dynamic": BytePatcher.fit(train),
    }
    for n in (32768, 131072, LARGE):
        for kind in ("plain", "noise", "updates"):
            print(
                json.dumps(
                    dict(
                        seed=42, checkpoint=digest, **compare(model, n, kind, patchers)
                    )
                ),
                flush=True,
            )
