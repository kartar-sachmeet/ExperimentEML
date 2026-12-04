"""Exp 9 step 3: a small four-token decoder, then generate -> verify -> retrain.

    .venv/bin/python experiments/exp9_decoder.py [--steps 3000] [--rounds 3]

Round 0 trains on every good tree of training size (<= 6 internals) whose
class is in the training split (the ranker comparison's ``val`` classes are
held out too), with the tree's own values as the input.  Each later round
searches a fixed sample of *pool* targets (classes of minimal size 7 and 8 not
in test; their trees are never given), keeps every verified solution, and
continues training on training trees plus everything verified so far.

After every round the decoder is scored on ``val`` and ``test`` (as in
``exp9_rankers.py``): candidates checked before the first verified solution,
censored at ``--budget``.  From round 1 on the decoder has trained on
self-found trees of sizes 7 and 8 (never test classes), so test is then
"unseen functions" but no longer "larger than every training tree".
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

from eml import decoder as D                       # noqa: E402
from eml.corpus import AllTrees                    # noqa: E402
from eml.rankers import summarize, target_features  # noqa: E402
from exp9_corpus import N_MAX, TRAIN_MAX, splits   # noqa: E402

HERE = Path(__file__).resolve().parent
torch.set_num_threads(6)


def verifier(A, RI, c):
    def ok(pre):
        r = RI.row(pre)
        return r >= 0 and A.cls[r] == c
    return ok


def evaluate(model, A, RI, classes, budget):
    first = {}
    for r in np.nonzero(np.isin(A.cls, classes))[0]:
        first.setdefault(int(A.cls[r]), r)
    feats = target_features(A.vals[[first[int(c)] for c in classes]])
    t0 = time.time()
    res, passes = D.search_many(model, feats, [verifier(A, RI, int(c)) for c in classes], N_MAX, budget)
    ranks = [ch if tok is not None else budget + 1 for ch, tok in res]   # censored
    s = summarize(ranks, budgets=tuple(b for b in (10, 100, 1_000, 10_000, 100_000) if b <= budget))
    s["solved"] = float(np.mean([tok is not None for _, tok in res]))
    s["forward_passes"] = passes
    s["seconds"] = round(time.time() - t0, 1)
    s["found_sizes"] = [None if tok is None else int(sum(1 for t in tok if t == D.E_)) for _, tok in res]
    s["ranks"] = ranks
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=3000)
    ap.add_argument("--round-steps", type=int, default=1500)
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--budget", type=int, default=10_000)
    ap.add_argument("--pool", type=int, default=4000)
    ap.add_argument("--pool-budget", type=int, default=2000)
    args = ap.parse_args()
    t0 = time.time()
    A = AllTrees.build(N_MAX)
    RI = D.RowIndex(A)
    sp = splits(A)
    rng = np.random.default_rng(1)
    tr = rng.permutation(sp["train"])
    val, train = np.sort(tr[:600]), np.sort(tr[600:])
    test = sp["test"]
    pool = np.sort(np.random.default_rng(2).choice(sp["pool"], args.pool, replace=False))

    rows = np.nonzero(np.isin(A.cls, train) & (A.size <= TRAIN_MAX))[0]
    seqs = [D.encode(A.tokens(r)) for r in rows]
    feats = target_features(A.vals[rows])
    print(f"round 0: {len(seqs):,} training trees (<= {TRAIN_MAX} internals)", flush=True)

    model = D.Decoder()
    out = {"params": sum(p.numel() for p in model.parameters()), "training_trees": len(seqs),
           "budget": args.budget, "rounds": []}
    hist = D.train(model, feats, seqs, args.steps)
    pool_first = {}
    for r in np.nonzero(np.isin(A.cls, pool))[0]:
        pool_first.setdefault(int(A.cls[r]), r)
    found_seqs, found_feats, solved_pool = [], [], set()
    for rnd in range(args.rounds + 1):
        row = {"round": rnd, "loss_history": hist, "training_trees": len(seqs) + len(found_seqs),
               "self_found_trees": len(found_seqs)}
        for name, cls in (("val", val), ("test", test)):
            s = evaluate(model, A, RI, cls, args.budget)
            row[name] = s
            print(f"  round {rnd} {name}: solved {s['solved']:.0%} within {args.budget:,}; median {s['median']:,.0f}; "
                  + ", ".join(f"<= {k}: {v:.0%}" for k, v in s["solved_within"].items())
                  + f" ({s['seconds']} s)", flush=True)
        out["rounds"].append(row)
        torch.save(model.state_dict(), HERE.parent / "corpus" / f"decoder_round{rnd}.pt")
        if rnd == args.rounds:
            break
        todo = [int(c) for c in pool if int(c) not in solved_pool]
        tf = target_features(A.vals[[pool_first[c] for c in todo]])
        t1 = time.time()
        res, _ = D.search_many(model, tf, [verifier(A, RI, c) for c in todo], N_MAX, args.pool_budget)
        new = 0
        for c, f, (_, tok) in zip(todo, tf, res):
            if tok is not None:
                solved_pool.add(c)
                found_seqs.append(list(tok))
                found_feats.append(f)
                new += 1
        row["pool_searched"], row["pool_new_solutions"] = len(todo), new
        row["pool_solved_total"] = len(solved_pool)
        print(f"  round {rnd + 1}: pool search solved {new} of {len(todo)} ({time.time() - t1:.0f} s); "
              f"{len(solved_pool)} of {len(pool)} pool targets solved so far", flush=True)
        all_seqs = seqs + found_seqs
        all_feats = np.concatenate([feats, np.asarray(found_feats, np.float32)])
        hist = D.train(model, all_feats, all_seqs, args.round_steps, lr=5e-4, seed=rnd + 1)
    out["seconds"] = round(time.time() - t0, 1)
    (HERE / "exp9_decoder_summary.json").write_text(json.dumps(out, indent=1))
    print(f"wrote experiments/exp9_decoder_summary.json ({out['seconds']} s)")


if __name__ == "__main__":
    main()
