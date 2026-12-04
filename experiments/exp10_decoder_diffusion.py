"""Exp 10: Head-to-head benchmark of Baseline Decoders (GRU / Causal TDecoder),
Improved Grammar-Aware Cross-Attention Decoder (``GrammarTDecoder``),
and Discrete Masked Tree Diffusion (``TreeDiffusion``), plus Hybrid merging.

    .venv/bin/python experiments/exp10_decoder_diffusion.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import corpus as CO, decoder as D, decoder_improved as DI, decoder_residual as DR, rankers as R, tree_diffusion as TD  # noqa: E402

HERE = Path(__file__).resolve().parent


def build_splits(n_max: int = 7, train_max: int = 6, val_n: int = 150, test_n: int = 150, seed: int = 42):
    """Split minimal trees into:
    - ``train``: minimal trees with size <= train_max
    - ``val``: unseen minimal classes with size <= train_max (same-size generalization)
    - ``test``: unseen minimal classes with size == n_max (harder OOD size generalization)
    """
    A = CO.AllTrees.build(n_max)
    RI = D.RowIndex(A)
    rng = np.random.default_rng(seed)

    # First occurrence of each good class is its minimal tree (since A is size-ordered)
    good_mask = A.cls >= 0
    _, first_idx = np.unique(A.cls[good_mask], return_index=True)
    good_rows = np.nonzero(good_mask)[0][first_idx]
    cls_ids = A.cls[good_rows]
    cls_sizes = A.size[good_rows]

    in_scope = np.nonzero((cls_sizes >= 1) & (cls_sizes <= train_max))[0]
    perm_in = rng.permutation(in_scope)
    val_idx = perm_in[:val_n]
    train_idx = perm_in[val_n:]

    ood_scope = np.nonzero(cls_sizes == n_max)[0]
    test_idx = rng.permutation(ood_scope)[:test_n]

    tr_rows = good_rows[train_idx]
    va_rows = good_rows[val_idx]
    te_rows = good_rows[test_idx]
    return A, RI, tr_rows, va_rows, te_rows


def _eval_candidates(A, RI, target_cls: np.ndarray, cands: list[tuple[np.ndarray, list]], budgets=(10, 50, 150, 300)):
    max_b = max(budgets)
    ranks = []
    valid_cnt, total_cnt = 0, 0
    for c, (_, toks_list) in zip(target_cls, cands):
        hit_pos = max_b + 1
        for pos, tok in enumerate(toks_list[:max_b], start=1):
            r = RI.row(tok)
            if r >= 0:
                valid_cnt += 1
                if A.cls[r] == c and hit_pos > max_b:
                    hit_pos = pos
                    break
            total_cnt += 1
        # count remaining tokens up to hit if hit occurred
        ranks.append(hit_pos)
    out = R.summarize(ranks, budgets=budgets)
    out["solved"] = round(float(np.mean([r <= max_b for r in ranks])), 4)
    return out, ranks


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--append-residual", action="store_true",
                    help="Run residual_tdecoder on the exact same seed=42 split and append to existing summary")
    args = ap.parse_args()

    t0 = time.time()
    torch.set_num_threads(6)
    n_max, train_max = 7, 6
    budget = 300
    steps = 1200
    batch = 256
    lr = 1.5e-3

    A, RI, tr_rows, va_rows, te_rows = build_splits(n_max=n_max, train_max=train_max, val_n=120, test_n=120)
    tr_seqs = [D.encode(A.tokens(int(r))) for r in tr_rows]
    tr_vals = A.vals[tr_rows]
    tr_feats = R.target_features(tr_vals)

    va_seqs = [D.encode(A.tokens(int(r))) for r in va_rows]
    va_vals = A.vals[va_rows]
    va_feats = R.target_features(va_vals)
    va_cls = A.cls[va_rows]

    te_vals = A.vals[te_rows]
    te_feats = R.target_features(te_vals)
    te_cls = A.cls[te_rows]

    print(f"Dataset: train={len(tr_rows):,} minimal (<= {train_max}), val={len(va_rows)} (<= {train_max}), test={len(te_rows)} (size={n_max})", flush=True)

    out_path = HERE / "exp10_decoder_diffusion_summary.json"
    if args.append_residual and out_path.exists():
        results = json.loads(out_path.read_text())
        saved_cands = {}
    else:
        va_inp, va_tgt = D.pack(va_seqs)
        va_packed_ar = (torch.as_tensor(va_feats), va_inp, va_tgt)
        va_x0, va_act, va_sz = TD.pack_diffusion(va_seqs, n_max)
        va_packed_diff = (torch.as_tensor(va_feats), va_x0, va_act, va_sz)

        models_ar = [
            ("gru_baseline", lambda: D.make_model("gru", d=128, layers=2)),
            ("tdecoder_baseline", lambda: D.make_model("transformer", d=128, layers=3, heads=4, max_len=2 * n_max + 2)),
            ("grammar_tdecoder_improved", lambda: DI.GrammarTDecoder(d=128, layers=3, heads=4, max_len=2 * n_max + 2)),
        ]

        results = {"train_trees": len(tr_rows), "val_targets": len(va_rows), "test_targets": len(te_rows),
                   "budget": budget, "steps": steps, "models": {}}
        saved_cands = {}

        for name, ctor in models_ar:
            m = ctor()
            n_params = sum(p.numel() for p in m.parameters())
            t_tr = time.time()
            hist = D.train(m, tr_feats, tr_seqs, steps=steps, batch=batch, lr=lr, seed=1,
                           heldout=va_packed_ar, log_every=400, keep_best=True)
            train_sec = round(time.time() - t_tr, 1)

            t_ev = time.time()
            va_cands = D.generate_many(m, va_feats, max_size=n_max, k=budget, chunk=60)
            te_cands = D.generate_many(m, te_feats, max_size=n_max, k=budget, chunk=60)
            eval_sec = round(time.time() - t_ev, 1)

            va_sum, _ = _eval_candidates(A, RI, va_cls, va_cands, budgets=(10, 50, 150, 300))
            te_sum, _ = _eval_candidates(A, RI, te_cls, te_cands, budgets=(10, 50, 150, 300))
            saved_cands[name] = (va_cands, te_cands)
            results["models"][name] = {
                "params": n_params,
                "best_val_loss": round(min(h[2] for h in hist if h[2] is not None), 4),
                "train_sec": train_sec,
                "eval_sec": eval_sec,
                "val_same_size": va_sum,
                "test_ood_size7": te_sum,
            }
            print(f"[{name}] params={n_params:,} val_loss={results['models'][name]['best_val_loss']} | "
                  f"VAL solved={va_sum['solved']:.1%} (med {va_sum['median']}) | "
                  f"OOD_7 solved={te_sum['solved']:.1%} (med {te_sum['median']})", flush=True)

        diff = TD.TreeDiffusion(d=128, layers=3, heads=4, max_size=n_max)
        n_params_d = sum(p.numel() for p in diff.parameters())
        t_tr = time.time()
        d_hist = TD.train_diffusion(diff, tr_feats, tr_seqs, steps=steps, batch=batch, lr=lr, seed=1,
                                    heldout=va_packed_diff, log_every=400, keep_best=True)
        d_train_sec = round(time.time() - t_tr, 1)

        t_ev = time.time()
        va_diff = TD.sample_diffusion(diff, va_feats, max_size=n_max, n_samples=budget,
                                      diff_steps=6, temp=1.1, batch_samples=192, min_size=1)
        te_diff = TD.sample_diffusion(diff, te_feats, max_size=n_max, n_samples=budget,
                                      diff_steps=6, temp=1.15, batch_samples=192, min_size=1)
        d_eval_sec = round(time.time() - t_ev, 1)

        va_d_sum, _ = _eval_candidates(A, RI, va_cls, va_diff, budgets=(10, 50, 150, 300))
        te_d_sum, _ = _eval_candidates(A, RI, te_cls, te_diff, budgets=(10, 50, 150, 300))
        results["models"]["tree_diffusion"] = {
            "params": n_params_d,
            "best_val_loss": round(min(h[2] for h in d_hist if h[2] is not None), 4),
            "train_sec": d_train_sec,
            "eval_sec": d_eval_sec,
            "val_same_size": va_d_sum,
            "test_ood_size7": te_d_sum,
        }
        print(f"[tree_diffusion] params={n_params_d:,} val_loss={results['models']['tree_diffusion']['best_val_loss']} | "
              f"VAL solved={va_d_sum['solved']:.1%} (med {va_d_sum['median']}) | "
              f"OOD_7 solved={te_d_sum['solved']:.1%} (med {te_d_sum['median']})", flush=True)

    # Execution-Guided Residual Target + Dewey Path Decoder (ResidualTreeDecoder)
    t_pk = time.time()
    packed_tr = DR.pack_residual_dataset(tr_seqs, tr_vals, width=2 * n_max + 2)
    packed_va = DR.pack_residual_dataset(va_seqs, va_vals, width=2 * n_max + 2)
    print(f"packed residual features in {time.time() - t_pk:.1f}s", flush=True)

    rmodel = DR.ResidualTreeDecoder(d=128, layers=3, heads=4, max_len=2 * n_max + 2)
    n_params_r = sum(p.numel() for p in rmodel.parameters())
    t_tr = time.time()
    r_hist = DR.train_residual(rmodel, packed_tr, steps=steps, batch=batch, lr=lr, seed=1,
                               heldout=packed_va, log_every=400, keep_best=True)
    r_train_sec = round(time.time() - t_tr, 1)

    t_ev = time.time()
    va_res = DR.generate_residual_many(rmodel, va_vals, max_size=n_max, k=budget, chunk=40, prune_bad=True)
    te_res = DR.generate_residual_many(rmodel, te_vals, max_size=n_max, k=budget, chunk=40, prune_bad=True)
    r_eval_sec = round(time.time() - t_ev, 1)

    va_r_sum, _ = _eval_candidates(A, RI, va_cls, va_res, budgets=(10, 50, 150, 300))
    te_r_sum, _ = _eval_candidates(A, RI, te_cls, te_res, budgets=(10, 50, 150, 300))
    results["models"]["residual_tdecoder_dewey"] = {
        "params": n_params_r,
        "best_val_loss": round(min(h[2] for h in r_hist if h[2] is not None), 4),
        "train_sec": r_train_sec,
        "eval_sec": r_eval_sec,
        "val_same_size": va_r_sum,
        "test_ood_size7": te_r_sum,
    }
    print(f"[residual_tdecoder_dewey] params={n_params_r:,} val_loss={results['models']['residual_tdecoder_dewey']['best_val_loss']} | "
          f"VAL solved={va_r_sum['solved']:.1%} (med {va_r_sum['median']}) | "
          f"OOD_7 solved={te_r_sum['solved']:.1%} (med {te_r_sum['median']})", flush=True)

    if saved_cands:
        def _merge(ar_list, df_list, k_tot):
            merged = []
            for (_, a_toks), (_, d_toks) in zip(ar_list, df_list):
                seen, seq = set(), []
                i = j = 0
                while len(seq) < k_tot and (i < len(a_toks) or j < len(d_toks)):
                    if i < len(a_toks):
                        if a_toks[i] not in seen:
                            seen.add(a_toks[i]); seq.append(a_toks[i])
                        i += 1
                    if len(seq) >= k_tot:
                        break
                    if j < len(d_toks):
                        if d_toks[j] not in seen:
                            seen.add(d_toks[j]); seq.append(d_toks[j])
                        j += 1
                merged.append((np.zeros(len(seq)), seq))
            return merged

        va_gr, te_gr = saved_cands["grammar_tdecoder_improved"]
        va_hyb = _merge(va_gr, va_diff, budget)
        te_hyb = _merge(te_gr, te_diff, budget)
        va_h_sum, _ = _eval_candidates(A, RI, va_cls, va_hyb, budgets=(10, 50, 150, 300))
        te_h_sum, _ = _eval_candidates(A, RI, te_cls, te_hyb, budgets=(10, 50, 150, 300))
        results["models"]["hybrid_grammar_plus_diffusion"] = {
            "val_same_size": va_h_sum,
            "test_ood_size7": te_h_sum,
        }
        print(f"[hybrid_grammar+diff] VAL solved={va_h_sum['solved']:.1%} (med {va_h_sum['median']}) | "
              f"OOD_7 solved={te_h_sum['solved']:.1%} (med {te_h_sum['median']})", flush=True)

    results["total_seconds"] = round(time.time() - t0, 1)
    out_path.write_text(json.dumps(results, indent=2) + "\n")
    print(f"wrote {out_path} ({results['total_seconds']}s)", flush=True)


if __name__ == "__main__":
    main()
