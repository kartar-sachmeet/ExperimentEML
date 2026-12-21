"""Exp 9 at scale: train on every minimal tree up to 8 internals, test on size 9,
rank the decoder's candidates with the tree-encoder ranker, self-improve on
size-9 targets.  Runs on CPU or GPU (``--device``); the RunPod recipe is in
``scripts/runpod_exp9.sh``.

    .venv/bin/python experiments/exp9_scale.py --tag local --arch gru --d 128 --layers 2 --steps 4000
    python experiments/exp9_scale.py --tag gpu --arch transformer --d 384 --layers 8 --steps 60000 --batch 1024

Data (``AllTrees.build(9)``: 5.84M trees, 3.5M classes):

* ``train``: every minimal tree of every class of minimal size <= 8, except
  ``val`` (about 570k trees, against 15k in ``exp9_decoder.py``);
* ``val``: ``--val`` classes of minimal size <= 8, held out (same sizes as
  training, unseen functions); their minimal trees give the held-out loss curve;
* ``test``: ``--test`` classes of minimal size 9 (unseen and larger than every
  training tree);
* ``pool``: ``--pool`` other size-9 classes, searched in the self-improvement
  rounds with only their values given.

The **loss floor** is printed with the curve: a class with k minimal trees
costs at least log k per tree (the input is the same for all of them), so no
model goes below ``sum log k / tokens`` on training data.

Every target's cost is measured from one generation pass: the decoder's first
``--budget`` completed trees in best-first order.  ``decoder`` is the position
of the first verified solution in that order (identical to ``search_many``);
``rerank`` reorders the same list by ``ranker score + alpha * decoder logp``
(alpha chosen on ``val``); ``ranker_all`` scores every tree of size <= 9 with the
ranker alone (possible only because size 9 is enumerable).  Unsolved targets
are censored at budget + 1.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import decoder as D, decoder_residual as DR, rankers as R  # noqa: E402
from eml.corpus import AllTrees                      # noqa: E402
from eml.funclib import WIDE_PROBES                  # noqa: E402

HERE = Path(__file__).resolve().parent
CORPUS = HERE.parent / "corpus"
ALPHAS = (0.0, 0.25, 0.5, 1.0, 2.0, 4.0)


def log(*a):
    print(*a, flush=True)


def first_rows(A, classes):
    want = set(int(c) for c in classes)
    first = {}
    for r in np.nonzero(np.isin(A.cls, classes))[0]:
        c = int(A.cls[r])
        if c in want and c not in first:
            first[c] = r
    return np.asarray([first[int(c)] for c in classes])


class _RustTreesAdapter:
    """Adapter exposing ``eml_core_rs.RustForest`` with the ``AllTrees`` interface
    so ``exp9_scale.py`` can train/evaluate on Rust-collected frontiers at sizes 10..12+."""

    def __init__(self, rf):
        self._rf = rf
        self.vals = rf.vals
        self.size = rf.size
        # RustForest stores leaves at rows 0..1; map internal rows' parent indices directly
        # (AllTrees uses -1/-2 for leaf children at row 0..1, but ranker_vectors uses H[li] directly
        # where H[:2] = leaf embeddings, so unsigned 0/1 works directly!).
        self.left = rf.left.astype(np.int32)
        self.right = rf.right.astype(np.int32)
        self.offsets = rf.offsets
        # Each RustForest row is already deduplicated across levels -> unique class id = row index
        n = len(rf)
        self.cls = np.arange(n, dtype=np.int32)
        self.class_min = rf.size.copy()

    def __len__(self) -> int:
        return len(self.size)

    def tokens(self, r: int) -> list[str]:
        return self._rf.tokens(int(r))

    def rows_of_size(self, n: int) -> slice:
        return slice(self.offsets[n], self.offsets[n + 1])


class _RustRowIndex:
    """O(length) token-sequence -> row lookup for deduplicated/capped ``_RustTreesAdapter``."""

    def __init__(self, A: _RustTreesAdapter):
        self.pair_to_row: dict[tuple[int, int], int] = {}
        for r in range(2, len(A)):
            self.pair_to_row[(int(A.left[r]), int(A.right[r]))] = r

    def row(self, toks) -> int:
        stack: list[int] = []
        for t in reversed(toks):
            if t == D.ONE_:
                stack.append(0)
            elif t == D.X_:
                stack.append(1)
            else:
                ra, rb = stack.pop(), stack.pop()
                r = self.pair_to_row.get((ra, rb), -1)
                if r < 0:
                    return -1
                stack.append(r)
        return stack[0] if len(stack) == 1 else -1


def _load_tree_corpus(n_max: int, rust_cap: int, threads: int):
    if rust_cap > 0:
        sys.path.insert(0, str(HERE.parent / "eml-core-rs"))
        import eml_core_rs as rs
        rf = rs.RustForest.build(n_max, WIDE_PROBES, max_per_level=rust_cap, threads=threads)
        adapter = _RustTreesAdapter(rf)
        return adapter, _RustRowIndex(adapter)
    A = AllTrees.build(n_max)
    return A, D.RowIndex(A)


def candidates(model, A, RI, classes, k, max_size, chunk, sampler="best_first", temp=1.0,
               ranker=None, guide_alpha: float = 0.0):
    """Per target: (rows of its first k decoder trees, decoder logp, hit mask)."""
    f_rows = first_rows(A, classes)
    raw_vals = A.vals[f_rows]
    feats = R.target_features(raw_vals)
    is_resid = isinstance(model, DR.ResidualTreeDecoder)
    out = []
    for lo in range(0, len(classes), chunk):
        f_ch = feats[lo:lo + chunk]
        if is_resid:
            gen = DR.generate_residual_many(
                model, raw_vals[lo:lo + chunk], max_size, k, chunk=chunk,
                ranker=ranker if guide_alpha != 0.0 else None,
                ranker_alpha=guide_alpha,
            )
        elif sampler == "sample":
            gen = D.sample_many(model, f_ch, max_size, k, temp=temp)
        elif sampler == "hybrid":
            k_bf = k // 2
            bf = D.generate_many(model, f_ch, max_size, k_bf, chunk=chunk)
            sp = D.sample_many(model, f_ch, max_size, k - k_bf, temp=temp)
            gen = []
            for (l1, t1), (l2, t2) in zip(bf, sp):
                seen = set(t1)
                toks, lps = list(t1), list(l1)
                for lp2, tok2 in zip(l2, t2):
                    if tok2 not in seen:
                        seen.add(tok2)
                        toks.append(tok2)
                        lps.append(float(lp2))
                gen.append((np.asarray(lps, dtype=np.float64), toks))
        else:
            gen = D.generate_many(model, f_ch, max_size, k, chunk=chunk)
        for c, (lp, toks) in zip(classes[lo:lo + chunk], gen):
            rows = np.fromiter((RI.row(t) for t in toks), np.int64, len(toks))
            hit = (rows >= 0) & (A.cls[np.maximum(rows, 0)] == c)
            out.append((rows, lp, hit))
    return feats, out


def first_hit(order_hit, k):
    i = np.flatnonzero(order_hit)
    return int(i[0]) + 1 if len(i) else k + 1


@torch.no_grad()
def ranker_vectors(ranker, A, upto, dev, chunk=1 << 20):
    """Encoder vectors for every row <= ``upto``, kept in host memory (40M rows
    at size 10 do not fit next to training on a 24 GB card); each level is
    computed on ``dev`` in chunks."""
    enc = ranker.trees
    H = torch.empty(A.offsets[upto + 1], enc.leaf.shape[1])
    H[:2] = enc.leaf.cpu()
    for n in range(1, upto + 1):
        sl = A.rows_of_size(n)
        lo_row = sl.start
        for lo in range(0, sl.stop - sl.start, chunk):
            li = torch.as_tensor(A.left[sl][lo:lo + chunk], dtype=torch.long)
            ri = torch.as_tensor(A.right[sl][lo:lo + chunk], dtype=torch.long)
            x = torch.cat([H[li], H[ri]], 1).to(dev)
            H[lo_row + lo:lo_row + lo + len(li)] = enc.norm(enc.comb(x)).cpu()
    return H


@torch.no_grad()
def target_vec(ranker, feats, dev):
    return ranker.log_scale.exp() * ranker.target(torch.as_tensor(feats, device=dev))


@torch.no_grad()
def ranker_logits(ranker, H, feats, rows, dev):
    t = target_vec(ranker, feats[None], dev)[0]
    return (H[torch.as_tensor(np.maximum(rows, 0))].to(dev) @ t).double().cpu().numpy()


def score_all(ranker, H, A, cands, feats, k, alphas, dev):
    """Costs per method; ``rerank`` per alpha."""
    res = {"decoder": [], **{f"rerank_{a}": [] for a in alphas}}
    for f, (rows, lp, hit) in zip(feats, cands):
        res["decoder"].append(first_hit(hit, k))
        if ranker is None:
            continue
        s = ranker_logits(ranker, H, f, rows, dev)
        for a in alphas:
            order = np.argsort(-(s + a * lp), kind="stable")
            res[f"rerank_{a}"].append(first_hit(hit[order], k))
    return {m: v for m, v in res.items() if v}


@torch.no_grad()
def ranker_all(ranker, H, A, classes, feats, cap, dev, batch=64, chunk=1 << 22):
    """Rank of the first solution among all trees <= n_max by ranker score alone."""
    T = target_vec(ranker, feats, dev)
    members = {}
    for r in np.nonzero(np.isin(A.cls, classes))[0]:
        members.setdefault(int(A.cls[r]), []).append(r)
    best = torch.stack([(H[torch.as_tensor(members[int(c)])].to(dev) @ t).max() for c, t in zip(classes, T)])
    best = best + 1e-5 * (1 + best.abs())      # the same score via another matmul shape differs by rounding
    greater = torch.zeros(len(classes), dtype=torch.long, device=dev)
    for lo in range(0, len(H), chunk):
        Hc = H[lo:lo + chunk].to(dev)
        for b in range(0, len(classes), batch):
            greater[b:b + batch] += (Hc @ T[b:b + batch].T > best[b:b + batch]).sum(0)
    return [min(int(g) + 1, cap + 1) for g in greater.cpu()]


def summ(ranks, budget):
    s = R.summarize(ranks, budgets=tuple(b for b in (10, 100, 1_000, 10_000, 100_000) if b <= budget))
    s["solved"] = float(np.mean(np.asarray(ranks) <= budget))
    return s


def line(name, s, budget):
    return (f"    {name:<16} solved {s['solved']:.0%} within {budget:,}; median {s['median']:,.0f}; "
            + ", ".join(f"<= {k}: {v:.0%}" for k, v in s["solved_within"].items()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="local")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--arch", default="gru", choices=("gru", "transformer", "residual"))
    ap.add_argument("--d", type=int, default=128)
    ap.add_argument("--layers", type=int, default=2)
    ap.add_argument("--heads", type=int, default=8)
    ap.add_argument("--steps", type=int, default=4000)
    ap.add_argument("--batch", type=int, default=512)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--log-every", type=int, default=500)
    ap.add_argument("--val", type=int, default=500)
    ap.add_argument("--test", type=int, default=500)
    ap.add_argument("--heldout", type=int, default=3000, help="classes held out for the loss curve")
    ap.add_argument("--budget", type=int, default=10_000)
    ap.add_argument("--chunk", type=int, default=64)
    ap.add_argument("--ranker-upto", type=int, default=7)
    ap.add_argument("--ranker-steps", type=int, default=1500)
    ap.add_argument("--ranker-d", type=int, default=128)
    ap.add_argument("--rounds", type=int, default=1)
    ap.add_argument("--round-steps", type=int, default=2000)
    ap.add_argument("--pool", type=int, default=5000)
    ap.add_argument("--pool-budget", type=int, default=2000)
    ap.add_argument("--n-max", type=int, default=9)
    ap.add_argument("--train-max", type=int, default=8)
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--sampler", default="best_first", choices=("best_first", "sample", "hybrid"))
    ap.add_argument("--temp", type=float, default=1.0)
    ap.add_argument("--guide-alpha", type=float, default=0.0,
                    help="Optional live TreeEncoder partial-tree guidance weight during ResidualTreeDecoder search")
    ap.add_argument("--rust-forest-cap", type=int, default=0,
                    help="If >0, collect multi-probe tree frontiers via Rust eml-core-rs (enables sizes 10..12+)")
    ap.add_argument("--ranker-negatives", type=int, default=0)
    ap.add_argument("--stage-cpu", action="store_true",
                    help="Keep packed training tensors on CPU and copy batches to GPU per step")
    args = ap.parse_args()
    dev = torch.device("cuda" if args.device == "auto" and torch.cuda.is_available()
                       else ("cpu" if args.device == "auto" else args.device))
    torch.set_num_threads(args.threads)
    CORPUS.mkdir(exist_ok=True)
    t0 = time.time()
    log(f"device {dev}; {vars(args)}")

    A, RI = _load_tree_corpus(args.n_max, args.rust_forest_cap, args.threads)
    rng = np.random.default_rng(9)
    low = rng.permutation(np.nonzero(A.class_min <= args.train_max)[0])
    val = np.sort(low[:args.val])
    held = np.sort(low[:max(args.val, args.heldout)])  # held out of training; loss curve on all of it
    top = np.nonzero(A.class_min == args.n_max)[0]
    pick = rng.permutation(top)
    test = np.sort(pick[:args.test])
    pool = np.sort(pick[args.test:args.test + args.pool])
    log(f"{len(A):,} trees <= {args.n_max}; {len(low):,} classes <= {args.train_max}; "
        f"{len(top):,} of size {args.n_max} ({time.time() - t0:.0f} s)")

    good = A.cls >= 0
    minimal = good & (A.size == A.class_min[np.maximum(A.cls, 0)]) & (A.size <= args.train_max)
    is_val = np.isin(A.cls, held)
    tr_rows = np.nonzero(minimal & ~is_val)[0]
    va_rows = np.nonzero(minimal & is_val)[0]
    kcount = np.bincount(A.cls[tr_rows], minlength=len(A.class_min))
    tr_len = 2 * A.size[tr_rows] + 1
    floor = float(np.log(kcount[A.cls[tr_rows]]).sum() / tr_len.sum())
    log(f"train: {len(tr_rows):,} minimal trees; held-out: {len(va_rows):,}; loss floor {floor:.4f} nats/token")

    is_resid = args.arch == "residual"

    def packed(rows):
        seqs = [D.encode(A.tokens(r)) for r in rows]
        if is_resid:
            tensors = DR.pack_residual_dataset(seqs, A.vals[rows], width=2 * args.n_max + 1)
            if args.stage_cpu or (dev.type == "cuda" and len(rows) > 1_000_000):
                return tensors
            return tuple(t.to(dev) for t in tensors)
        inp, tgt = D.pack(seqs, width=2 * args.n_max + 1)
        f = torch.as_tensor(R.target_features(A.vals[rows]))
        if args.stage_cpu or (dev.type == "cuda" and len(rows) > 5_000_000):
            return (f, inp, tgt)
        return (f.to(dev), inp.to(dev), tgt.to(dev))
    t1 = time.time()
    TR, VA = packed(tr_rows), packed(va_rows)
    log(f"packed in {time.time() - t1:.0f} s")

    if is_resid:
        model = DR.ResidualTreeDecoder(d=args.d, layers=args.layers, heads=args.heads,
                                       max_len=max(64, 2 * args.n_max + 4)).to(dev)
    else:
        model = D.make_model(args.arch, args.d, args.layers, args.heads,
                             max_len=max(64, 2 * args.n_max + 4)).to(dev)
    nparam = sum(p.numel() for p in model.parameters())
    out = {"args": vars(args), "device": str(dev), "params": nparam, "train_trees": len(tr_rows),
           "heldout_trees": len(va_rows), "loss_floor": floor, "rounds": []}
    log(f"decoder: {args.arch} d={args.d} layers={args.layers}, {nparam:,} params")
    t1 = time.time()
    if is_resid:
        hist = DR.train_residual(model, TR, args.steps, batch=args.batch, lr=args.lr,
                                 heldout=VA, log_every=args.log_every, keep_best=True, log=log)
    else:
        hist = D.train(model, TR, None, args.steps, batch=args.batch, lr=args.lr, heldout=VA,
                       log_every=args.log_every, keep_best=True, log=log)
    out["train_seconds"] = round(time.time() - t1, 1)
    log(f"  trained in {out['train_seconds']} s")

    # ---------------------------------------------------------------- ranker
    rpath = CORPUS / f"scale_ranker_u{args.ranker_upto}_d{args.ranker_d}.pt"
    ranker = R.Ranker(R.TreeEncoder(args.ranker_d), args.ranker_d).to(dev)
    if rpath.exists():
        ranker.load_state_dict(torch.load(rpath, map_location=dev))
        log(f"ranker loaded from {rpath.name}")
    elif args.ranker_steps > 0:
        rc = np.setdiff1d(np.nonzero(A.class_min <= args.ranker_upto)[0], held)
        t1 = time.time()
        R.train(ranker, A, rc, args.ranker_upto, steps=args.ranker_steps, log=log,
                negatives=args.ranker_negatives)
        torch.save(ranker.state_dict(), rpath)
        out["ranker_train_seconds"] = round(time.time() - t1, 1)
        log(f"ranker trained ({out['ranker_train_seconds']} s)")
    ranker.eval()
    H = ranker_vectors(ranker, A, args.n_max, dev)
    log(f"ranker vectors for {len(H):,} trees")

    # ---------------------------------------------------------------- rounds
    found_rows = []
    vf = None
    for rnd in range(args.rounds + 1):
        row = {"round": rnd, "loss_history": hist, "self_found_trees": len(found_rows)}
        t1 = time.time()
        vf, vc = candidates(model, A, RI, val, args.budget, args.n_max, args.chunk,
                           sampler=args.sampler, temp=args.temp, ranker=ranker, guide_alpha=args.guide_alpha)
        vres = score_all(ranker, H, A, vc, vf, args.budget, ALPHAS, dev)
        best_a = min(ALPHAS, key=lambda a: (np.median(vres[f"rerank_{a}"]), np.mean(vres[f"rerank_{a}"])))
        row["alpha"] = best_a
        row["val"] = {m: summ(r, args.budget) for m, r in vres.items()}
        log(f"  round {rnd} val ({time.time() - t1:.0f} s), alpha = {best_a}:")
        for m in ("decoder", f"rerank_{best_a}"):
            log(line(m, row["val"][m], args.budget))
        t1 = time.time()
        tf, tc = candidates(model, A, RI, test, args.budget, args.n_max, args.chunk,
                           sampler=args.sampler, temp=args.temp, ranker=ranker, guide_alpha=args.guide_alpha)
        tres = score_all(ranker, H, A, tc, tf, args.budget, (best_a, 0.0), dev)
        tres["ranker_all"] = ranker_all(ranker, H, A, test, tf, args.budget, dev)
        row["test"] = {m: summ(r, args.budget) for m, r in tres.items()}
        row["test_ranks"] = tres
        sizes = [int(A.size[rows[np.flatnonzero(hit)[0]]]) for rows, _, hit in tc if hit.any()]
        row["test_found_sizes"] = {str(s): sizes.count(s) for s in sorted(set(sizes))}
        log(f"  round {rnd} test ({time.time() - t1:.0f} s); found sizes {row['test_found_sizes']}:")
        for m in ("decoder", f"rerank_{best_a}", "rerank_0.0", "ranker_all"):
            if m in row["test"]:
                log(line(m, row["test"][m], args.budget))
        out["rounds"].append(row)
        torch.save(model.state_dict(), CORPUS / f"scale_{args.tag}_decoder_round{rnd}.pt")
        (HERE / f"exp9_scale_{args.tag}_summary.json").write_text(json.dumps(out, indent=1))
        if rnd == args.rounds:
            break
        # self-improvement on pool targets: verify in reranked order
        t1 = time.time()
        pf, pc = candidates(model, A, RI, pool, args.pool_budget, args.n_max, args.chunk,
                           sampler=args.sampler, temp=args.temp, ranker=ranker, guide_alpha=args.guide_alpha)
        have = set(int(A.cls[r]) for r in found_rows)
        new = 0
        for f, (rows, lp, hit) in zip(pf, pc):
            order = np.argsort(-(ranker_logits(ranker, H, f, rows, dev) + best_a * lp), kind="stable")
            h = np.flatnonzero(hit[order])
            if len(h):
                r = int(rows[order[h[0]]])
                if int(A.cls[r]) not in have:
                    found_rows.append(r)
                    have.add(int(A.cls[r]))
                    new += 1
        row["pool_new"] = new
        log(f"  round {rnd + 1}: pool search solved {new} new of {len(pool)} ({time.time() - t1:.0f} s); "
            f"{len(found_rows)} self-found trees")
        mix = TR
        if found_rows:
            FR = packed(np.asarray(found_rows, dtype=np.int64))
            # self-found trees are upweighted to about a quarter of each batch
            rep = max(1, len(tr_rows) // (3 * len(found_rows)))
            mix = tuple(torch.cat([a] + [b] * rep) for a, b in zip(TR, FR))
        if is_resid:
            hist = DR.train_residual(model, mix, args.round_steps, batch=args.batch, lr=args.lr / 2,
                                     seed=rnd + 1, heldout=VA, log_every=args.log_every, keep_best=True, log=log)
        else:
            hist = D.train(model, mix, None, args.round_steps, batch=args.batch, lr=args.lr / 2, seed=rnd + 1,
                           heldout=VA, log_every=args.log_every, keep_best=True, log=log)
    out["seconds"] = round(time.time() - t0, 1)
    (HERE / f"exp9_scale_{args.tag}_summary.json").write_text(json.dumps(out, indent=1))
    log(f"wrote experiments/exp9_scale_{args.tag}_summary.json ({out['seconds']} s)")


if __name__ == "__main__":
    main()
