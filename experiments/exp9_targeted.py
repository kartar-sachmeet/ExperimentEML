"""Exp 9 targeted search on calibration targets and open minimal-size gaps.

Uses a KV-cached transformer (or GRU) decoder with constrained best-first
search (``generate_many``), batched constrained sampling (``sample_many``),
and ``TreeEncoder`` reranking (``eml.rankers.tree_vectors``).

Targets include:
* Calibration beyond training sizes: ``1/x`` (8), ``x^2`` (8), ``2*x`` (12),
  ``x^3`` (12), ``x + 1`` (exact minimum 13).
* Open gaps (``DISCOVERIES.md``): ``-x`` ([13, 16]), ``i`` ([20, 33]),
  ``pi`` ([20, 48]), ``sqrt(2)`` (>= 20).

Every candidate hit at ``WIDE_PROBES`` is re-verified with 50- and 100-digit
branch-exact evaluation (``eml.exact_eval``) across held-out complex points
and enclosed in Arb balls (``eml.circuit.Circuit``).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import mpmath as mp
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import decoder as D, rankers as R          # noqa: E402
from eml.circuit import Circuit                     # noqa: E402
from eml.corpus import AllTrees, from_tokens, to_tokens  # noqa: E402
from eml.exact_eval import Ambiguous, EvalReject, eml_exact, evaluate, leaf_k  # noqa: E402
from eml.funclib import EXP_HI, EXP_LO, MAX_ABS, WIDE_PROBES, ZERO, keys as func_keys  # noqa: E402
from eml.tree import internal_count, pretty         # noqa: E402

HERE = Path(__file__).resolve().parent
CORPUS = HERE.parent / "corpus"

HELD_PROBES = np.array([
    0.41 + 0.73j, -1.31 + 0.59j, 1.87 - 0.94j, -0.77 - 1.91j,
    0.93 + 3.41j, -1.62 - 3.77j, 2.15 + 0.25j, -0.45 + 1.25j,
    0.53 + 0.0j, 1.91 + 0.0j, -0.61 + 0.0j, -1.83 + 0.0j,
])


def targets_spec():
    return {
        "inv_x": (lambda z: 1 / z, 8, 9),
        "x_sq": (lambda z: z * z, 8, 9),
        "two_x": (lambda z: 2 * z, 12, 13),
        "x_cube": (lambda z: z ** 3, 12, 13),
        "x_plus_1": (lambda z: z + 1, 13, 14),
        "neg_x": (lambda z: -z, 13, 16),
        "i": (lambda z: mp.mpc(0, 1), 20, 33),
        "pi": (lambda z: mp.pi, 20, 48),
        "sqrt2": (lambda z: mp.sqrt(2), 20, 24),
    }


def eval_prefix_batch(toks_list: list[tuple[int, ...]], probes: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Evaluate prefix token tuples at ``probes`` using exact numpy branch tracking.
    Returns ``(vals (M, P), ok (M,))``."""
    M, P = len(toks_list), len(probes)
    vals = np.empty((M, P), dtype=np.complex128)
    ok = np.zeros(M, dtype=bool)
    p1 = np.ones(P, dtype=np.complex128)
    k1 = np.zeros(P, dtype=np.int8)
    px = probes.astype(np.complex128)
    kx = leaf_k(px)
    with np.errstate(all="ignore"):
        for idx, toks in enumerate(toks_list):
            st = []
            bad = False
            for t in reversed(toks):
                if t == D.ONE_:
                    st.append((p1, k1))
                elif t == D.X_:
                    st.append((px, kx))
                else:
                    a, ka = st.pop()
                    b, kb = st.pop()
                    if (np.abs(a.real) > EXP_HI).any() or (a.real < EXP_LO).any() or (np.abs(b) < ZERO).any():
                        bad = True
                        break
                    v, kv, amb, _ = eml_exact(a, ka, b, kb)
                    if amb.any() or (~np.isfinite(v)).any() or (np.abs(v) > MAX_ABS).any():
                        bad = True
                        break
                    st.append((v, kv))
            if not bad and len(st) == 1:
                vals[idx] = st[0][0]
                ok[idx] = True
    return vals, ok


def exact_verify_tree(toks: tuple[int, ...], fn) -> dict | None:
    """Verify a candidate tree at 50 digits, 100 digits, and Arb balls across ``HELD_PROBES``."""
    tree = from_tokens([D.TOKS[t] for t in toks])
    for dps, tol in ((50, mp.mpf("1e-35")), (100, mp.mpf("1e-75"))):
        with mp.workdps(dps):
            for z in HELD_PROBES:
                mz = mp.mpc(z.real, z.imag)
                try:
                    got = evaluate(tree, {"x": mz}, max_exp=1e4)
                except (Ambiguous, EvalReject, ZeroDivisionError, OverflowError, ValueError):
                    return None
                want = mp.mpc(fn(mz))
                if abs(got - want) > tol * (1 + abs(want)):
                    return None
    c = Circuit()
    root = c.from_tree(tree)
    arb_max_err = 0.0
    for z in HELD_PROBES[:4]:
        vals, sites = c.evaluate_ball(160, env={1: complex(z)})
        if sites:
            return None
        with mp.workdps(50):
            want = complex(fn(mp.mpc(z.real, z.imag)))
        err = float(abs(complex(vals[root].mid()) - want))
        arb_max_err = max(arb_max_err, err)
    return {
        "expr": pretty(tree),
        "tokens": "".join(D.TOKS[t] for t in toks),
        "internals": internal_count(tree),
        "arb_max_err": arb_max_err,
    }


def load_or_train_models(args, dev):
    # Ranker
    rpath = CORPUS / f"scale_ranker_u{args.ranker_upto}_d{args.ranker_d}.pt"
    ranker = R.Ranker(R.TreeEncoder(args.ranker_d), args.ranker_d).to(dev)
    if rpath.exists():
        ranker.load_state_dict(torch.load(rpath, map_location=dev, weights_only=True))
        print(f"loaded ranker from {rpath}", flush=True)
    else:
        A = AllTrees.build(args.ranker_upto)
        rc = np.nonzero(A.class_min <= args.ranker_upto)[0]
        R.train(ranker, A, rc, args.ranker_upto, steps=1500, negatives=512 if args.ranker_upto >= 8 else 0)
        torch.save(ranker.state_dict(), rpath)
    ranker.eval()

    # Decoder
    if args.load_model:
        sd = torch.load(args.load_model, map_location=dev, weights_only=True)
        arch = "gru" if "h0.weight" in sd else "transformer"
        if arch == "gru":
            d = sd["tgt.4.weight"].shape[0]
            layers = sum(1 for k in sd if k.startswith("gru.weight_ih_l"))
            model = D.Decoder(d=d, layers=layers).to(dev)
        else:
            d = sd["tok.weight"].shape[1]
            layers = sum(1 for k in sd if k.startswith("body.layers.") and k.endswith(".norm1.weight"))
            max_len = sd["pos.weight"].shape[0]
            model = D.TDecoder(d=d, layers=layers, heads=args.heads, max_len=max_len).to(dev)
        model.load_state_dict(sd)
        model.eval()
        print(f"loaded {arch} decoder ({d}x{layers}) from {args.load_model}", flush=True)
        return model, ranker

    A = AllTrees.build(args.train_max)
    good = A.cls >= 0
    minimal = good & (A.size == A.class_min[np.maximum(A.cls, 0)]) & (A.size <= args.train_max)
    tr_rows = np.nonzero(minimal)[0]
    inp, tgt = D.pack([D.encode(A.tokens(r)) for r in tr_rows], width=2 * args.train_max + 1)
    TR = (torch.as_tensor(R.target_features(A.vals[tr_rows])), inp, tgt)
    model = D.make_model(args.arch, args.d, args.layers, args.heads, max_len=128).to(dev)
    print(f"training {args.arch} ({args.d}x{args.layers}, {sum(p.numel() for p in model.parameters()):,} params) "
          f"on {len(tr_rows):,} trees <= {args.train_max} for {args.steps} steps...", flush=True)
    D.train(model, TR, None, args.steps, batch=args.batch, lr=args.lr, log_every=max(250, args.steps // 8))
    if args.save_model:
        Path(args.save_model).parent.mkdir(parents=True, exist_ok=True)
        torch.save(model.state_dict(), args.save_model)
        print(f"saved decoder to {args.save_model}", flush=True)
    model.eval()
    return model, ranker


def search_target(name, fn, min_size, max_size, model, ranker, budget, modes, temp, dev, uniform_size=True):
    with mp.workdps(50):
        want_vals = np.array([complex(fn(mp.mpc(z.real, z.imag))) for z in WIDE_PROBES])
    want_key = func_keys(want_vals[None, :])[0]
    feat = R.target_features(want_vals[None, :])
    tvec = (ranker.log_scale.exp() * ranker.target(torch.as_tensor(feat, device=dev)))[0]

    res = {"target": name, "min_size": min_size, "max_size": max_size, "modes": {}}
    for mode in modes:
        t0 = time.time()
        if mode == "best_first":
            (lps, toks), = D.generate_many(model, feat, max_size, budget, chunk=1, min_size=min_size)
        elif mode == "sample":
            (lps, toks), = D.sample_many(model, feat, max_size, budget, temp=temp, top_p=0.98,
                                         seed=42, min_size=min_size, uniform_size=uniform_size)
        elif mode == "hybrid":
            k_bf = budget // 2
            (l1, t1), = D.generate_many(model, feat, max_size, k_bf, chunk=1, min_size=min_size)
            (l2, t2), = D.sample_many(model, feat, max_size, budget - k_bf, temp=temp, top_p=0.98,
                                      seed=42, min_size=min_size, uniform_size=uniform_size)
            seen = set(t1)
            toks, lps = list(t1), list(l1)
            for lp2, tok2 in zip(l2, t2):
                if tok2 not in seen:
                    seen.add(tok2)
                    toks.append(tok2)
                    lps.append(float(lp2))
            lps = np.asarray(lps, dtype=np.float64)
        else:
            raise ValueError(mode)
        gen_s = time.time() - t0
        if not toks:
            res["modes"][mode] = {"candidates": 0, "gen_s": round(gen_s, 2), "verified": None}
            continue
        with torch.no_grad():
            vecs = R.tree_vectors(ranker.trees, [list(t) for t in toks])
            r_scores = (vecs @ tvec).cpu().numpy()
        rerank_order = np.argsort(-r_scores, kind="stable")

        vals, ok = eval_prefix_batch(toks, WIDE_PROBES)
        cand_keys = np.full(len(toks), -1, dtype=np.int64)
        if ok.any():
            cand_keys[ok] = func_keys(vals[ok])
        key_hits = ok & (cand_keys == want_key)

        raw_pos = int(np.flatnonzero(key_hits)[0]) + 1 if key_hits.any() else None
        rerank_pos = None
        verified = None
        if key_hits.any():
            for rank_idx, orig_idx in enumerate(rerank_order):
                if key_hits[orig_idx]:
                    vinfo = exact_verify_tree(toks[int(orig_idx)], fn)
                    if vinfo is not None:
                        rerank_pos = rank_idx + 1
                        verified = vinfo
                        break
        sizes = [sum(1 for x in t if x == D.E_) for t in toks]
        res["modes"][mode] = {
            "candidates": len(toks),
            "gen_s": round(gen_s, 2),
            "trees_per_s": round(len(toks) / max(gen_s, 1e-6), 1),
            "size_min": int(min(sizes)),
            "size_max": int(max(sizes)),
            "size_mean": round(float(np.mean(sizes)), 2),
            "raw_hit_pos": raw_pos,
            "rerank_hit_pos": rerank_pos,
            "verified": verified,
        }
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--load-model", default=None)
    ap.add_argument("--save-model", default=None)
    ap.add_argument("--arch", default="transformer", choices=("transformer", "gru"))
    ap.add_argument("--d", type=int, default=256)
    ap.add_argument("--layers", type=int, default=4)
    ap.add_argument("--heads", type=int, default=8)
    ap.add_argument("--train-max", type=int, default=8)
    ap.add_argument("--steps", type=int, default=3000)
    ap.add_argument("--batch", type=int, default=512)
    ap.add_argument("--lr", type=float, default=8e-4)
    ap.add_argument("--ranker-upto", type=int, default=7)
    ap.add_argument("--ranker-d", type=int, default=128)
    ap.add_argument("--budget", type=int, default=4000)
    ap.add_argument("--temp", type=float, default=1.15)
    ap.add_argument("--no-uniform-size", action="store_true")
    ap.add_argument("--modes", default="best_first,sample,hybrid")
    ap.add_argument("--targets", default="inv_x,x_sq,two_x,x_cube,x_plus_1,neg_x,i,pi,sqrt2")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--out", default=str(HERE / "exp9_targeted_summary.json"))
    args = ap.parse_args()

    torch.set_num_threads(args.threads)
    dev = torch.device("cpu")
    model, ranker = load_or_train_models(args, dev)
    all_t = targets_spec()
    chosen = [t.strip() for t in args.targets.split(",") if t.strip()]
    modes = [m.strip() for m in args.modes.split(",") if m.strip()]
    results = []
    for name in chosen:
        fn, min_size, max_size = all_t[name]
        r = search_target(name, fn, min_size, max_size, model, ranker, args.budget, modes, args.temp,
                          dev, uniform_size=not args.no_uniform_size)
        results.append(r)
        line = " | ".join(
            f"{m}: {d['candidates']} ({d['trees_per_s']:.0f}/s, avg_sz={d['size_mean']}, "
            f"raw={d['raw_hit_pos']}, rerank={d['rerank_hit_pos']})"
            for m, d in r["modes"].items()
        )
        print(f"{name:10s} [{min_size:2d},{max_size:2d}]: {line}", flush=True)
        for m, d in r["modes"].items():
            if d["verified"]:
                print(f"   [{m}] VERIFIED size={d['verified']['internals']} err={d['verified']['arb_max_err']:.1e} "
                      f"expr={d['verified']['expr']}", flush=True)
                break
    Path(args.out).write_text(json.dumps({"args": vars(args), "results": results}, indent=2) + "\n")
    print(f"wrote {args.out}", flush=True)


if __name__ == "__main__":
    main()
