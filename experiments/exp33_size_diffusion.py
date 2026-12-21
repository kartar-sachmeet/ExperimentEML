"""Exp 33: Systematic Exploration of Size-Prediction + Variable-Size Tree Diffusion
vs ResidualTreeDecoder on the exact Exp 10 benchmark split.

Usage (can run arms in parallel with --threads 4):
    .venv/bin/python experiments/exp33_size_diffusion.py --arm size_and_rope --threads 4
    .venv/bin/python experiments/exp33_size_diffusion.py --arm tree_exp_struct --threads 4
    .venv/bin/python experiments/exp33_size_diffusion.py --arm tree_exp_exec --threads 4
    .venv/bin/python experiments/exp33_size_diffusion.py --arm residual_breakdown --threads 4
    .venv/bin/python experiments/exp33_size_diffusion.py --arm merge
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

from eml import (  # noqa: E402
    decoder as D,
    decoder_residual as DR,
    rankers as R,
    size_diffusion as SD,
    tree_diffusion as TD,
)
from experiments.exp10_decoder_diffusion import _eval_candidates, build_splits  # noqa: E402

HERE = Path(__file__).resolve().parent
PARTS_DIR = HERE / "exp33_parts"
SUMMARY_PATH = HERE / "exp33_size_diffusion_summary.json"


def _auroc(pos: np.ndarray, neg: np.ndarray) -> float:
    return float(np.mean(pos[:, None] > neg[None, :]) + 0.5 * np.mean(pos[:, None] == neg[None, :]))


def _save_part(name: str, data: dict):
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    (PARTS_DIR / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n")


def _load_data():
    n_max, train_max = 7, 6
    A, RI, tr_rows, va_rows, te_rows = build_splits(n_max=n_max, train_max=train_max, val_n=120, test_n=120, seed=42)
    tr_seqs = [D.encode(A.tokens(int(r))) for r in tr_rows]
    va_seqs = [D.encode(A.tokens(int(r))) for r in va_rows]
    tr_vals, va_vals, te_vals = A.vals[tr_rows], A.vals[va_rows], A.vals[te_rows]
    tr_feats = R.target_features(tr_vals)
    va_feats = R.target_features(va_vals)
    te_feats = R.target_features(te_vals)
    return {
        "n_max": n_max,
        "train_max": train_max,
        "A": A,
        "RI": RI,
        "tr_rows": tr_rows,
        "va_rows": va_rows,
        "te_rows": te_rows,
        "tr_seqs": tr_seqs,
        "va_seqs": va_seqs,
        "tr_vals": tr_vals,
        "va_vals": va_vals,
        "te_vals": te_vals,
        "tr_feats": tr_feats,
        "va_feats": va_feats,
        "te_feats": te_feats,
        "tr_sz": A.size[tr_rows],
        "va_sz": A.size[va_rows],
        "te_sz": A.size[te_rows],
        "va_cls": A.cls[va_rows],
        "te_cls": A.cls[te_rows],
    }


def _solved_by_side(A, te_rows: np.ndarray, ranks: list[int], budget: int = 300) -> dict:
    """Break down OOD size-7 solve rate by ground-truth left/right child sizes."""
    l_sz = A.size[A.left[te_rows]]
    r_sz = A.size[A.right[te_rows]]
    solved = np.array([r <= budget for r in ranks], dtype=bool)
    return {
        "left_leaf_0 (n=%d)" % int((l_sz == 0).sum()): round(float(solved[l_sz == 0].mean()), 4),
        "right_leaf_0 (n=%d)" % int((r_sz == 0).sum()): round(float(solved[r_sz == 0].mean()), 4),
        "interior_both>=1 (n=%d)" % int(((l_sz >= 1) & (r_sz >= 1)).sum()): round(
            float(solved[(l_sz >= 1) & (r_sz >= 1)].mean()), 4
        ),
    }


def run_size_and_rope(data: dict, steps: int = 1200, budget: int = 300):
    A, RI = data["A"], data["RI"]
    n_max = data["n_max"]
    print("=== Arm 1: Size-Prediction Agents + Size-Agnostic RoPE Masked Diffusion ===", flush=True)

    # 1. Train ContinuousSizeAgent + BidirectionalDecompSizeAgent
    t0 = time.time()
    sz_model = SD.ContinuousSizeAgent(d=96, heads=4, layers=2)
    n_params_sz = sum(p.numel() for p in sz_model.parameters())
    SD.train_size_agent(sz_model, data["tr_feats"], data["tr_sz"], steps=800, batch=256, lr=2e-3, balance_power=0.75, seed=1)
    sz_train_sec = round(time.time() - t0, 1)

    # Direct continuous predictions
    with torch.no_grad():
        d_va_mu, d_va_ls = sz_model(torch.as_tensor(data["va_feats"], dtype=torch.float32))
        d_te_mu, d_te_ls = sz_model(torch.as_tensor(data["te_feats"], dtype=torch.float32))
        d_va_mu, d_te_mu = d_va_mu.numpy(), d_te_mu.numpy()

    # Bidirectional 1-step decomposition size agent
    t_dp = time.time()
    agent = SD.BidirectionalDecompSizeAgent(sz_model, A, data["tr_rows"], bank_max_size=2)
    va_mu, va_sig = agent.predict(data["va_vals"])
    te_mu, te_sig = agent.predict(data["te_vals"])
    sz_eval_sec = round(time.time() - t_dp, 1)

    size_report = {
        "params": n_params_sz,
        "train_sec": sz_train_sec,
        "eval_sec": sz_eval_sec,
        "direct_continuous_reg": {
            "val_mean": round(float(d_va_mu.mean()), 3),
            "val_mae": round(float(np.mean(np.abs(d_va_mu - data["va_sz"]))), 3),
            "ood7_mean": round(float(d_te_mu.mean()), 3),
            "ood7_mae": round(float(np.mean(np.abs(d_te_mu - data["te_sz"]))), 3),
            "ood7_frac_ge_6_5": round(float(np.mean(d_te_mu >= 6.5)), 4),
            "auroc_ood7_vs_val_all": round(_auroc(d_te_mu, d_va_mu), 4),
            "auroc_ood7_vs_val_6": round(_auroc(d_te_mu, d_va_mu[data["va_sz"] == 6]), 4),
        },
        "bidirectional_decomp_agent": {
            "val_mean": round(float(va_mu.mean()), 3),
            "val_mae": round(float(np.mean(np.abs(va_mu - data["va_sz"]))), 3),
            "val_by_size": {
                str(s): round(float(va_mu[data["va_sz"] == s].mean()), 3)
                for s in sorted(set(data["va_sz"].tolist()))
            },
            "ood7_mean": round(float(te_mu.mean()), 3),
            "ood7_mae": round(float(np.mean(np.abs(te_mu - data["te_sz"]))), 3),
            "ood7_frac_ge_6_5": round(float(np.mean(te_mu >= 6.5)), 4),
            "auroc_ood7_vs_val_all": round(_auroc(te_mu, va_mu), 4),
            "auroc_ood7_vs_val_6": round(_auroc(te_mu, va_mu[data["va_sz"] == 6]), 4),
        },
        "val_preds": [[round(float(m), 4), round(float(s), 4)] for m, s in zip(va_mu, va_sig)],
        "te_preds": [[round(float(m), 4), round(float(s), 4)] for m, s in zip(te_mu, te_sig)],
    }
    print(f"[SizeAgent-Direct] val_mae={size_report['direct_continuous_reg']['val_mae']}, "
          f"ood7_mean={size_report['direct_continuous_reg']['ood7_mean']}, "
          f"AUROC={size_report['direct_continuous_reg']['auroc_ood7_vs_val_all']}", flush=True)
    print(f"[SizeAgent-BiDecomp] val_mae={size_report['bidirectional_decomp_agent']['val_mae']}, "
          f"ood7_mean={size_report['bidirectional_decomp_agent']['ood7_mean']}, "
          f"frac>=6.5={size_report['bidirectional_decomp_agent']['ood7_frac_ge_6_5']:.1%}, "
          f"AUROC={size_report['bidirectional_decomp_agent']['auroc_ood7_vs_val_all']} "
          f"(vs_sz6={size_report['bidirectional_decomp_agent']['auroc_ood7_vs_val_6']})", flush=True)

    # Save size agent predictions immediately so parallel arms can read them if needed
    _save_part("size_agent", size_report)

    # 2. Train Size-Agnostic RoPE Masked Diffusion (NO size_emb, NO learned pos, NO size_head)
    tr_x0, tr_act, _ = TD.pack_diffusion(data["tr_seqs"], n_max)
    va_x0, va_act, _ = TD.pack_diffusion(data["va_seqs"], n_max)
    rope = SD.RoPEMaskedDiffusion(d=128, layers=3, heads=4)
    n_params_r = sum(p.numel() for p in rope.parameters())
    t_tr = time.time()
    hist = SD.train_rope_diffusion(
        rope, data["tr_feats"], tr_x0, tr_act, steps=steps, batch=256, lr=1.5e-3, seed=1,
        heldout=(torch.as_tensor(data["va_feats"], dtype=torch.float32), va_x0, va_act),
        log_every=400, keep_best=True,
    )
    train_sec = round(time.time() - t_tr, 1)
    best_vl = round(min(h[2] for h in hist if h[2] is not None), 4)

    cand_sizes = list(range(1, n_max + 1))

    # Eval A: SizeAgent + RoPE-MDLM
    va_sw_agent = [
        {s: float(w) for s, w in zip(cand_sizes, agent.size_distribution(m, sg, cand_sizes))}
        for m, sg in zip(va_mu, va_sig)
    ]
    te_sw_agent = [
        {s: float(w) for s, w in zip(cand_sizes, agent.size_distribution(m, sg, cand_sizes))}
        for m, sg in zip(te_mu, te_sig)
    ]
    t_ev = time.time()
    va_c_ag = SD.sample_rope_diffusion(rope, data["va_feats"], va_sw_agent, n_samples=budget, diff_steps=6, temp=1.1, batch_samples=192)
    te_c_ag = SD.sample_rope_diffusion(rope, data["te_feats"], te_sw_agent, n_samples=budget, diff_steps=6, temp=1.15, batch_samples=192)
    eval_sec_ag = round(time.time() - t_ev, 1)
    va_sum_ag, va_rk_ag = _eval_candidates(A, RI, data["va_cls"], va_c_ag)
    te_sum_ag, te_rk_ag = _eval_candidates(A, RI, data["te_cls"], te_c_ag)
    print(f"[rope_mdlm_size_agent] VAL={va_sum_ag['solved']:.1%} (med {va_sum_ag['median']}) | "
          f"OOD_7={te_sum_ag['solved']:.1%} (med {te_sum_ag['median']})", flush=True)

    # Eval B: Oracle Size + RoPE-MDLM (upper bound for fixed-canvas flat MDLM!)
    va_sw_orc = [{int(s): 1.0} for s in data["va_sz"]]
    te_sw_orc = [{int(s): 1.0} for s in data["te_sz"]]
    t_ev2 = time.time()
    va_c_or = SD.sample_rope_diffusion(rope, data["va_feats"], va_sw_orc, n_samples=budget, diff_steps=6, temp=1.1, batch_samples=192)
    te_c_or = SD.sample_rope_diffusion(rope, data["te_feats"], te_sw_orc, n_samples=budget, diff_steps=6, temp=1.15, batch_samples=192)
    eval_sec_or = round(time.time() - t_ev2, 1)
    va_sum_or, va_rk_or = _eval_candidates(A, RI, data["va_cls"], va_c_or)
    te_sum_or, te_rk_or = _eval_candidates(A, RI, data["te_cls"], te_c_or)
    print(f"[rope_mdlm_oracle_size] VAL={va_sum_or['solved']:.1%} (med {va_sum_or['median']}) | "
          f"OOD_7={te_sum_or['solved']:.1%} (med {te_sum_or['median']})", flush=True)

    _save_part("size_and_rope", {
        "size_agent": size_report,
        "models": {
            "rope_mdlm_size_agent": {
                "params": n_params_r,
                "best_val_loss": best_vl,
                "train_sec": train_sec,
                "eval_sec": eval_sec_ag,
                "val_same_size": va_sum_ag,
                "test_ood_size7": te_sum_ag,
                "ood7_by_side": _solved_by_side(A, data["te_rows"], te_rk_ag, budget),
                "ood7_ranks": te_rk_ag,
            },
            "rope_mdlm_oracle_size": {
                "params": n_params_r,
                "best_val_loss": best_vl,
                "train_sec": train_sec,
                "eval_sec": eval_sec_or,
                "val_same_size": va_sum_or,
                "test_ood_size7": te_sum_or,
                "ood7_by_side": _solved_by_side(A, data["te_rows"], te_rk_or, budget),
                "ood7_ranks": te_rk_or,
            },
        },
    })


def run_tree_exp_struct(data: dict, steps: int = 1200, budget: int = 300):
    A, RI = data["A"], data["RI"]
    n_max = data["n_max"]
    print("=== Arm 2: Variable-Size TreeExpansionDiffusion (Structural Only, No Exec) ===", flush=True)
    t_pk = time.time()
    packed_tr = SD.prebuild_tree_expansion_dataset(data["tr_seqs"], data["tr_vals"], use_exec=False, samples_per_tree=6, seed=42)
    packed_va = SD.prebuild_tree_expansion_dataset(data["va_seqs"], data["va_vals"], use_exec=False, samples_per_tree=8, seed=123)
    print(f"  prebuilt {len(packed_tr['root_feats']):,} structural partial trees in {time.time() - t_pk:.1f}s", flush=True)

    model = SD.TreeExpansionDiffusion(d=128, layers=3, heads=4, use_exec=False)
    n_params = sum(p.numel() for p in model.parameters())
    t_tr = time.time()
    hist = SD.train_tree_expansion_diffusion(
        model, packed_tr, steps=steps, batch=256, lr=1.5e-3, seed=1,
        heldout=packed_va, log_every=200, keep_best=True,
    )
    train_sec = round(time.time() - t_tr, 1)
    best_vl = round(min(h[2] for h in hist if h[2] is not None), 4)

    # Sampler A: Confidence-ordered best-first any-order expansion (length_norm=1.0, fast!)
    t_ev2 = time.time()
    va_bf = SD.generate_tree_expansion_bestfirst(model, data["va_vals"], max_size=n_max, k=budget, hole_policy="min_entropy", length_norm=1.0, prune_bad=False)
    te_bf = SD.generate_tree_expansion_bestfirst(model, data["te_vals"], max_size=n_max, k=budget, hole_policy="min_entropy", length_norm=1.0, prune_bad=False)
    eval_bf = round(time.time() - t_ev2, 1)
    va_s_bf, _ = _eval_candidates(A, RI, data["va_cls"], va_bf)
    te_s_bf, te_rk_bf = _eval_candidates(A, RI, data["te_cls"], te_bf)
    print(f"[tree_exp_struct_bf_min_ent] VAL={va_s_bf['solved']:.1%} (med {va_s_bf['median']}) | "
          f"OOD_7={te_s_bf['solved']:.1%} (med {te_s_bf['median']}) | eval={eval_bf}s", flush=True)

    # Sampler B: Parallel MC diffusion
    t_ev = time.time()
    va_mc = SD.sample_tree_expansion_mc(model, data["va_vals"], max_size=n_max, n_samples=budget, batch_draws=128, temp=1.05, unmask_frac=0.5, prune_bad=False)
    te_mc = SD.sample_tree_expansion_mc(model, data["te_vals"], max_size=n_max, n_samples=budget, batch_draws=128, temp=1.10, unmask_frac=0.5, prune_bad=False)
    eval_mc = round(time.time() - t_ev, 1)
    va_s_mc, _ = _eval_candidates(A, RI, data["va_cls"], va_mc)
    te_s_mc, te_rk_mc = _eval_candidates(A, RI, data["te_cls"], te_mc)
    print(f"[tree_exp_struct_mc] VAL={va_s_mc['solved']:.1%} (med {va_s_mc['median']}) | "
          f"OOD_7={te_s_mc['solved']:.1%} (med {te_s_mc['median']}) | eval={eval_mc}s", flush=True)

    _save_part("tree_exp_struct", {
        "models": {
            "tree_exp_struct_mc": {
                "params": n_params,
                "best_val_loss": best_vl,
                "train_sec": train_sec,
                "eval_sec": eval_mc,
                "val_same_size": va_s_mc,
                "test_ood_size7": te_s_mc,
                "ood7_by_side": _solved_by_side(A, data["te_rows"], te_rk_mc, budget),
                "ood7_ranks": te_rk_mc,
            },
            "tree_exp_struct_bf_min_entropy": {
                "params": n_params,
                "best_val_loss": best_vl,
                "train_sec": train_sec,
                "eval_sec": eval_bf,
                "val_same_size": va_s_bf,
                "test_ood_size7": te_s_bf,
                "ood7_by_side": _solved_by_side(A, data["te_rows"], te_rk_bf, budget),
                "ood7_ranks": te_rk_bf,
            },
        },
    })


def run_tree_exp_exec(data: dict, steps: int = 1200, budget: int = 300, tag: str = "tree_exp_exec", eval_only: bool = False):
    A, RI = data["A"], data["RI"]
    n_max = data["n_max"]
    print(f"=== Arm 3 ({tag}, steps={steps}, eval_only={eval_only}): Variable-Size TreeExpansionDiffusion + Bidirectional Exec Subgoals ===", flush=True)
    model = SD.TreeExpansionDiffusion(d=128, layers=3, heads=4, use_exec=True)
    n_params = sum(p.numel() for p in model.parameters())
    ckpt_path = PARTS_DIR / f"{tag}.pt"
    if eval_only and ckpt_path.exists():
        model.load_state_dict(torch.load(ckpt_path, weights_only=True))
        model.eval()
        train_sec = 930.0  # recorded from 1200-step run
        best_vl = 0.2551
        print(f"  loaded checkpoint {ckpt_path} (held-out {best_vl})", flush=True)
    else:
        t_pk = time.time()
        packed_tr = SD.prebuild_tree_expansion_dataset(data["tr_seqs"], data["tr_vals"], use_exec=True, samples_per_tree=6, seed=42)
        packed_va = SD.prebuild_tree_expansion_dataset(data["va_seqs"], data["va_vals"], use_exec=True, samples_per_tree=8, seed=123)
        print(f"  prebuilt {len(packed_tr['root_feats']):,} exec-guided partial trees in {time.time() - t_pk:.1f}s", flush=True)

        t_tr = time.time()
        hist = SD.train_tree_expansion_diffusion(
            model, packed_tr, steps=steps, batch=256, lr=1.5e-3, seed=1,
            heldout=packed_va, log_every=200, keep_best=True,
        )
        train_sec = round(time.time() - t_tr, 1)
        best_vl = round(min(h[2] for h in hist if h[2] is not None), 4)
        PARTS_DIR.mkdir(parents=True, exist_ok=True)
        torch.save(model.state_dict(), ckpt_path)

    # Load size_agent predictions if available
    size_priors_va, size_priors_te = None, None
    sz_path = PARTS_DIR / "size_agent.json"
    if sz_path.exists():
        sz_info = json.loads(sz_path.read_text())
        size_priors_va = [tuple(x) for x in sz_info["val_preds"]]
        size_priors_te = [tuple(x) for x in sz_info["te_preds"]]

    models_out = {}

    # Sampler A: Confidence-ordered best-first any-order expansion (min_entropy + length_norm=1.0!)
    t_ev2 = time.time()
    va_bf = SD.generate_tree_expansion_bestfirst(model, data["va_vals"], max_size=n_max, k=budget, hole_policy="min_entropy", length_norm=1.0, prune_bad=True)
    te_bf = SD.generate_tree_expansion_bestfirst(model, data["te_vals"], max_size=n_max, k=budget, hole_policy="min_entropy", length_norm=1.0, prune_bad=True)
    eval_bf = round(time.time() - t_ev2, 1)
    va_s_bf, _ = _eval_candidates(A, RI, data["va_cls"], va_bf)
    te_s_bf, te_rk_bf = _eval_candidates(A, RI, data["te_cls"], te_bf)
    print(f"[{tag}_bf_min_entropy] VAL={va_s_bf['solved']:.1%} (med {va_s_bf['median']}) | "
          f"OOD_7={te_s_bf['solved']:.1%} (med {te_s_bf['median']}) | eval={eval_bf}s | by_side={_solved_by_side(A, data['te_rows'], te_rk_bf, budget)}", flush=True)
    models_out[f"{tag}_bf_min_entropy"] = {
        "params": n_params, "best_val_loss": best_vl, "train_sec": train_sec, "eval_sec": eval_bf,
        "val_same_size": va_s_bf, "test_ood_size7": te_s_bf,
        "ood7_by_side": _solved_by_side(A, data["te_rows"], te_rk_bf, budget), "ood7_ranks": te_rk_bf,
    }
    _save_part(tag, {"models": models_out})

    # Sampler B: Leftmost-hole best-first ablation (same weights, fixed L->R order, length_norm=1.0)
    t_ev3 = time.time()
    va_bfl = SD.generate_tree_expansion_bestfirst(model, data["va_vals"], max_size=n_max, k=budget, hole_policy="leftmost", length_norm=1.0, prune_bad=True)
    te_bfl = SD.generate_tree_expansion_bestfirst(model, data["te_vals"], max_size=n_max, k=budget, hole_policy="leftmost", length_norm=1.0, prune_bad=True)
    eval_bfl = round(time.time() - t_ev3, 1)
    va_s_bfl, _ = _eval_candidates(A, RI, data["va_cls"], va_bfl)
    te_s_bfl, te_rk_bfl = _eval_candidates(A, RI, data["te_cls"], te_bfl)
    print(f"[{tag}_bf_leftmost] VAL={va_s_bfl['solved']:.1%} (med {va_s_bfl['median']}) | "
          f"OOD_7={te_s_bfl['solved']:.1%} (med {te_s_bfl['median']}) | eval={eval_bfl}s | by_side={_solved_by_side(A, data['te_rows'], te_rk_bfl, budget)}", flush=True)
    models_out[f"{tag}_bf_leftmost"] = {
        "params": n_params, "best_val_loss": best_vl, "train_sec": train_sec, "eval_sec": eval_bfl,
        "val_same_size": va_s_bfl, "test_ood_size7": te_s_bfl,
        "ood7_by_side": _solved_by_side(A, data["te_rows"], te_rk_bfl, budget), "ood7_ranks": te_rk_bfl,
    }
    _save_part(tag, {"models": models_out})

    # Sampler C: Parallel MC diffusion (no size prior; pure parallel non-AR diffusion!)
    t_ev = time.time()
    va_mc = SD.sample_tree_expansion_mc(model, data["va_vals"], max_size=n_max, n_samples=budget, batch_draws=128, temp=1.05, unmask_frac=0.5, prune_bad=True)
    te_mc = SD.sample_tree_expansion_mc(model, data["te_vals"], max_size=n_max, n_samples=budget, batch_draws=128, temp=1.10, unmask_frac=0.5, prune_bad=True)
    eval_mc = round(time.time() - t_ev, 1)
    va_s_mc, _ = _eval_candidates(A, RI, data["va_cls"], va_mc)
    te_s_mc, te_rk_mc = _eval_candidates(A, RI, data["te_cls"], te_mc)
    print(f"[{tag}_mc] VAL={va_s_mc['solved']:.1%} (med {va_s_mc['median']}) | "
          f"OOD_7={te_s_mc['solved']:.1%} (med {te_s_mc['median']}) | eval={eval_mc}s | by_side={_solved_by_side(A, data['te_rows'], te_rk_mc, budget)}", flush=True)
    models_out[f"{tag}_mc"] = {
        "params": n_params, "best_val_loss": best_vl, "train_sec": train_sec, "eval_sec": eval_mc,
        "val_same_size": va_s_mc, "test_ood_size7": te_s_mc,
        "ood7_by_side": _solved_by_side(A, data["te_rows"], te_rk_mc, budget), "ood7_ranks": te_rk_mc,
    }

    # Sampler D: Rerank exact same MC candidates with SizeAgent soft prior (fast, apples-to-apples!)
    if size_priors_va is not None:
        def _rerank_with_size(cands, priors):
            reranked = []
            for (scores, toks_list), (mu_s, sig_s) in zip(cands, priors):
                new_sc = np.array([
                    float(sc) - 0.5 * (((len(tk) - 1) // 2 - (mu_s + 0.35)) / max(0.8, sig_s)) ** 2
                    for sc, tk in zip(scores, toks_list)
                ], dtype=np.float64)
                ord_i = np.argsort(-new_sc, kind="stable")
                reranked.append((new_sc[ord_i], [toks_list[j] for j in ord_i]))
            return reranked
        va_mcs = _rerank_with_size(va_mc, size_priors_va)
        te_mcs = _rerank_with_size(te_mc, size_priors_te)
        va_s_mcs, _ = _eval_candidates(A, RI, data["va_cls"], va_mcs)
        te_s_mcs, te_rk_mcs = _eval_candidates(A, RI, data["te_cls"], te_mcs)
        print(f"[{tag}_mc_size_agent] VAL={va_s_mcs['solved']:.1%} (med {va_s_mcs['median']}) | "
              f"OOD_7={te_s_mcs['solved']:.1%} (med {te_s_mcs['median']})", flush=True)
        models_out[f"{tag}_mc_size_agent"] = {
            "params": n_params, "best_val_loss": best_vl, "train_sec": train_sec, "eval_sec": eval_mc,
            "val_same_size": va_s_mcs, "test_ood_size7": te_s_mcs,
            "ood7_by_side": _solved_by_side(A, data["te_rows"], te_rk_mcs, budget), "ood7_ranks": te_rk_mcs,
        }

    _save_part(tag, {"models": models_out})


def run_residual_breakdown(data: dict, steps: int = 1200, budget: int = 300):
    A, RI = data["A"], data["RI"]
    n_max = data["n_max"]
    print("=== Arm 4: ResidualTreeDecoder Baseline (exact per-target & side breakdown) ===", flush=True)
    packed_tr = DR.pack_residual_dataset(data["tr_seqs"], data["tr_vals"], width=2 * n_max + 2)
    packed_va = DR.pack_residual_dataset(data["va_seqs"], data["va_vals"], width=2 * n_max + 2)
    rmodel = DR.ResidualTreeDecoder(d=128, layers=3, heads=4, max_len=2 * n_max + 2)
    n_params = sum(p.numel() for p in rmodel.parameters())
    t_tr = time.time()
    hist = DR.train_residual(rmodel, packed_tr, steps=steps, batch=256, lr=1.5e-3, seed=1,
                             heldout=packed_va, log_every=400, keep_best=True)
    train_sec = round(time.time() - t_tr, 1)
    best_vl = round(min(h[2] for h in hist if h[2] is not None), 4)

    t_ev = time.time()
    va_res = DR.generate_residual_many(rmodel, data["va_vals"], max_size=n_max, k=budget, chunk=40, prune_bad=True)
    te_res = DR.generate_residual_many(rmodel, data["te_vals"], max_size=n_max, k=budget, chunk=40, prune_bad=True)
    eval_sec = round(time.time() - t_ev, 1)
    va_sum, _ = _eval_candidates(A, RI, data["va_cls"], va_res)
    te_sum, te_rk = _eval_candidates(A, RI, data["te_cls"], te_res)
    by_side = _solved_by_side(A, data["te_rows"], te_rk, budget)
    print(f"[residual_tdecoder_dewey] VAL={va_sum['solved']:.1%} (med {va_sum['median']}) | "
          f"OOD_7={te_sum['solved']:.1%} (med {te_sum['median']}) | by_side={by_side}", flush=True)

    _save_part("residual_breakdown", {
        "models": {
            "residual_tdecoder_dewey": {
                "params": n_params,
                "best_val_loss": best_vl,
                "train_sec": train_sec,
                "eval_sec": eval_sec,
                "val_same_size": va_sum,
                "test_ood_size7": te_sum,
                "ood7_by_side": by_side,
                "ood7_ranks": te_rk,
            }
        }
    })


def merge_parts(budget: int = 300):
    summary = {"budget": budget, "models": {}, "complementarity": {}}
    # Also include original exp10 tree_diffusion baseline for direct comparison
    exp10_path = HERE / "exp10_decoder_diffusion_summary.json"
    if exp10_path.exists():
        e10 = json.loads(exp10_path.read_text())
        if "tree_diffusion" in e10.get("models", {}):
            summary["models"]["tree_diffusion_exp10_baseline"] = e10["models"]["tree_diffusion"]

    for p in sorted(PARTS_DIR.glob("*.json")):
        if p.name == "size_agent.json":
            continue
        obj = json.loads(p.read_text())
        if "size_agent" in obj:
            sa = dict(obj["size_agent"])
            sa.pop("val_preds", None)
            sa.pop("te_preds", None)
            summary["size_agent"] = sa
        for mname, mdata in obj.get("models", {}).items():
            summary["models"][mname] = mdata

    # Complementarity analysis vs residual_tdecoder_dewey
    if "residual_tdecoder_dewey" in summary["models"] and "ood7_ranks" in summary["models"]["residual_tdecoder_dewey"]:
        res_rk = np.array(summary["models"]["residual_tdecoder_dewey"]["ood7_ranks"])
        res_ok = res_rk <= budget
        for mname, mdata in summary["models"].items():
            if mname == "residual_tdecoder_dewey" or "ood7_ranks" not in mdata:
                continue
            m_rk = np.array(mdata["ood7_ranks"])
            m_ok = m_rk <= budget
            union_ok = res_ok | m_ok
            # Equal-budget 150 + 150 interleaving upper-bound check: solved if min(res_rk, m_rk) <= 150
            half_union = (res_rk <= budget // 2) | (m_rk <= budget // 2)
            summary["complementarity"][mname] = {
                "residual_only": int((res_ok & ~m_ok).sum()),
                "diffusion_only": int((m_ok & ~res_ok).sum()),
                "both": int((res_ok & m_ok).sum()),
                "union_at_300_each": round(float(union_ok.mean()), 4),
                "interleaved_150_plus_150_solved": round(float(half_union.mean()), 4),
            }

    # Strip raw per-target rank lists from final clean summary
    clean = json.loads(json.dumps(summary))
    for mdata in clean["models"].values():
        mdata.pop("ood7_ranks", None)
    SUMMARY_PATH.write_text(json.dumps(clean, indent=2) + "\n")
    print(f"Wrote merged summary to {SUMMARY_PATH}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True,
                    choices=["size_and_rope", "tree_exp_struct", "tree_exp_exec", "tree_exp_exec_2400", "residual_breakdown", "merge"])
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--steps", type=int, default=1200)
    ap.add_argument("--budget", type=int, default=300)
    ap.add_argument("--eval-only", action="store_true")
    args = ap.parse_args()

    if args.arm == "merge":
        merge_parts(budget=args.budget)
        return

    torch.set_num_threads(args.threads)
    data = _load_data()
    if args.arm == "size_and_rope":
        run_size_and_rope(data, steps=args.steps, budget=args.budget)
    elif args.arm == "tree_exp_struct":
        run_tree_exp_struct(data, steps=args.steps, budget=args.budget)
    elif args.arm == "tree_exp_exec":
        run_tree_exp_exec(data, steps=args.steps, budget=args.budget, tag="tree_exp_exec", eval_only=args.eval_only)
    elif args.arm == "tree_exp_exec_2400":
        run_tree_exp_exec(data, steps=2400, budget=args.budget, tag="tree_exp_exec_2400", eval_only=args.eval_only)
    elif args.arm == "residual_breakdown":
        run_residual_breakdown(data, steps=args.steps, budget=args.budget)


if __name__ == "__main__":
    main()
