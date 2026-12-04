"""Exp 9 step 2: heuristic vs whole-tree ID embeddings vs a compositional tree
encoder, ranking the same 862,118 candidates (``eml.rankers``).

    .venv/bin/python experiments/exp9_rankers.py [--steps 1500]

Targets:

* ``val``: 600 training-size classes (minimal size <= 6) held out of training:
  unseen functions, seen sizes;
* ``test``: the corpus test split, 300 classes of minimal size 7 and 300 of 8:
  unseen functions *and* larger trees than any in training.

Cost of a target = expected candidates checked before the first verified
solution.  Equal compute: every ranker orders the same candidate set; the
learned ones add one encoder pass over all candidates (timed) and a dot
product per target.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import rankers as RK                      # noqa: E402
from eml.corpus import AllTrees                    # noqa: E402
from exp9_corpus import N_MAX, TRAIN_MAX, splits   # noqa: E402

HERE = Path(__file__).resolve().parent
torch.set_num_threads(8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=1500)
    args = ap.parse_args()
    t0 = time.time()
    A = AllTrees.build(N_MAX)
    sp = splits(A)
    rng = np.random.default_rng(1)
    tr = rng.permutation(sp["train"])
    val, train = np.sort(tr[:600]), np.sort(tr[600:])
    test = sp["test"]
    sizes = {"val": A.class_min[val], "test": A.class_min[test]}
    print(f"{len(A):,} candidates; train {len(train):,} classes, val {len(val)}, test {len(test)}", flush=True)

    out = {"candidates": len(A), "train_classes": int(len(train)), "steps": args.steps, "rankers": {}}
    models = {}
    for name in ("heuristic", "id", "tree"):
        print(name, flush=True)
        t1 = time.time()
        model = None
        hist = None
        if name == "id":
            model = RK.Ranker(RK.IdEncoder(A.offsets[TRAIN_MAX + 1]))
        elif name == "tree":
            model = RK.Ranker(RK.TreeEncoder())
        if model is not None:
            hist = RK.train(model, A, train, TRAIN_MAX, steps=args.steps,
                            log=lambda s: print(s, flush=True))
            model.eval()
        train_s = time.time() - t1
        row = {"train_seconds": round(train_s, 1), "loss_history": hist}
        for split, cls in (("val", val), ("test", test)):
            ranks, sec = RK.rank_targets(model, A, cls, N_MAX)
            row[split] = RK.summarize(ranks)
            row[split]["scoring_seconds"] = round(sec, 1)
            for n in sorted(set(sizes[split].tolist())):
                if split == "test":
                    row[split][f"size_{n}"] = RK.summarize(np.asarray(ranks)[sizes[split] == n])
            row[split]["ranks"] = [round(r, 1) for r in ranks]
            s = row[split]
            print(f"  {split}: median {s['median']:,.0f}, geo-mean {s['geo_mean']:,.0f}, solved within "
                  + ", ".join(f"{k}: {v:.0%}" for k, v in s["solved_within"].items()), flush=True)
            if split == "test":
                for n in (7, 8):
                    q = s[f"size_{n}"]
                    print(f"    size {n}: median {q['median']:,.0f}, geo-mean {q['geo_mean']:,.0f}", flush=True)
        out["rankers"][name] = row
        models[name] = model
        if model is not None:
            (HERE.parent / "corpus").mkdir(exist_ok=True)
            torch.save(model.state_dict(), HERE.parent / "corpus" / f"ranker_{name}.pt")
    out["seconds"] = round(time.time() - t0, 1)
    (HERE / "exp9_rankers_summary.json").write_text(json.dumps(out, indent=1))
    print(f"wrote experiments/exp9_rankers_summary.json ({out['seconds']} s)")


if __name__ == "__main__":
    main()
