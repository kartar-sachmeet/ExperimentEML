"""Exp 11: Full 4-Stage New-Math Discovery Pipeline.

Stage 1: ResidualTreeDecoder self-improvement (train <= 6 -> discover unseen size 7/8 -> retrain)
         + named/open target synthesis (``exp(x), ln(x), 1/x, x^2, x+1, ...``).
Stage 2: Multi-proposer conjecture generation (ResidualTreeDecoder + TreeDiffusion +
         neural bivariate {1,x,y} proposer + nested macro rewrites).
Stage 3: 4-layer semantic & algebraic filter (``laws.judge`` -> ``novelty`` mod 2pi*i ->
         ``ruler.derivable`` against ``n<=6`` basis -> ``sectors``).
Stage 4: Dual Certification (100-digit Arb/``exact_eval`` + real Lean 4.19.0 kernel proof via ``lake``).

    .venv/bin/python experiments/exp11_discover_math.py
    .venv/bin/python experiments/exp11_discover_math.py --device cuda --scale frontier --out-dir /outputs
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
    corpus as CO,
    decoder as D,
    discovery_pipeline as DP,
    rankers as R,
    tree_diffusion as TD,
)

HERE = Path(__file__).resolve().parent

SCALES = {
    "standard": dict(
        n_max=8, train_max=6, val_n=100, test_n=100, pool_n=400,
        d=128, layers=3, heads=4, round0_steps=900, retrain_steps=450, rounds=2,
        batch=256, budget=300, pool_budget=220, open_max_size=8, open_budget=350,
        k_cand=60, diff_steps=600, bivariate_steps=450, bivariate_samples=700, bivariate_max_size=7,
    ),
    "frontier": dict(
        n_max=9, train_max=7, val_n=150, test_n=150, pool_n=1000,
        d=256, layers=4, heads=8, round0_steps=1600, retrain_steps=700, rounds=3,
        batch=512, budget=600, pool_budget=400, open_max_size=10, open_budget=800,
        k_cand=100, diff_steps=1200, bivariate_steps=800, bivariate_samples=1600, bivariate_max_size=8,
    ),
}


def build_discovery_splits(n_max: int = 8, train_max: int = 6, val_n: int = 100,
                           test_n: int = 100, pool_n: int = 500, seed: int = 42):
    A = CO.AllTrees.build(n_max)
    RI = D.RowIndex(A)
    rng = np.random.default_rng(seed)

    good_mask = A.cls >= 0
    _, first_idx = np.unique(A.cls[good_mask], return_index=True)
    good_rows = np.nonzero(good_mask)[0][first_idx]
    cls_sizes = A.size[good_rows]

    in_scope = np.nonzero((cls_sizes >= 1) & (cls_sizes <= train_max))[0]
    perm_in = rng.permutation(in_scope)
    val_idx = perm_in[:val_n]
    train_idx = perm_in[val_n:]

    ood_lo = rng.permutation(np.nonzero(cls_sizes == train_max + 1)[0])
    ood_hi = rng.permutation(np.nonzero(cls_sizes == n_max)[0]) if n_max > train_max + 1 else np.empty(0, dtype=np.int64)
    test_idx = ood_lo[:test_n]
    # Unlabeled discovery pool: disjoint unseen OOD targets strictly above train_max
    if len(ood_hi):
        pool_idx = np.concatenate([ood_lo[test_n:test_n + pool_n // 2], ood_hi[:pool_n // 2]])
    else:
        pool_idx = ood_lo[test_n:test_n + pool_n]

    return (
        A,
        RI,
        good_rows[train_idx],
        good_rows[val_idx],
        good_rows[test_idx],
        good_rows[pool_idx],
    )


def main():
    p = argparse.ArgumentParser(description="Exp 11: 4-Stage New-Math Discovery Pipeline")
    p.add_argument("--device", default="auto", choices=("auto", "cpu", "cuda"))
    p.add_argument("--scale", default="standard", choices=tuple(SCALES))
    p.add_argument("--out-dir", default=str(HERE))
    p.add_argument("--lake", default=DP.DEFAULT_LAKE)
    p.add_argument("--lean-timeout", type=float, default=45.0)
    p.add_argument("--max-lean-tree-size", type=int, default=22)
    args = p.parse_args()

    cfg = SCALES[args.scale]
    dev = DP.resolve_device(args.device)
    if dev.type == "cpu":
        torch.set_num_threads(6)

    t0 = time.time()
    gpu_name = torch.cuda.get_device_name(dev) if dev.type == "cuda" else "cpu"
    print(f"=== Exp 11 ({args.scale}) | device={dev} ({gpu_name}) | lake={args.lake} ===", flush=True)

    print(f"=== Stage 1: ResidualTreeDecoder Self-Improvement (train<={cfg['train_max']} -> OOD pool) ===", flush=True)
    A, RI, tr_rows, va_rows, te_rows, pool_rows = build_discovery_splits(
        n_max=cfg["n_max"], train_max=cfg["train_max"], val_n=cfg["val_n"],
        test_n=cfg["test_n"], pool_n=cfg["pool_n"], seed=42,
    )
    model_r, s1_res = DP.self_improve_residual(
        A, RI, tr_rows, va_rows, te_rows, pool_rows,
        d=cfg["d"], layers=cfg["layers"], heads=cfg["heads"],
        round0_steps=cfg["round0_steps"], retrain_steps=cfg["retrain_steps"], rounds=cfg["rounds"],
        batch=cfg["batch"], lr=1.5e-3, budget=cfg["budget"], pool_budget=cfg["pool_budget"],
        seed=1, device=dev,
    )

    print("\n=== Stage 1b/4: Open & Calibrated Target Synthesis + Lean Kernel Certification ===", flush=True)
    open_targets = DP.discover_and_prove_open_targets(
        model_r, max_size=cfg["open_max_size"], budget=cfg["open_budget"], lake=args.lake,
    )
    for rec in open_targets:
        print(f"  target={rec['target']:10} solved={rec['solved']} rank={rec['rank']:3d} "
              f"size={str(rec['tree_size']):4} lean={rec['lean']['status']}", flush=True)

    print("\n=== Stage 2: Multi-Proposer Candidate Conjecture Generation ===", flush=True)
    # Train matched TreeDiffusion on same training split for cross-synthesis collisions
    tr_seqs = [D.encode(A.tokens(int(r))) for r in tr_rows]
    tr_feats = R.target_features(A.vals[tr_rows])
    diff_m = TD.TreeDiffusion(d=cfg["d"], layers=cfg["layers"], heads=cfg["heads"], max_size=cfg["n_max"]).to(dev)
    TD.train_diffusion(diff_m, tr_feats, tr_seqs, steps=cfg["diff_steps"], batch=cfg["batch"], lr=1.5e-3, seed=1, log=lambda *a: None)

    prompt_rows = np.concatenate([te_rows[:25], pool_rows[:25]])
    prop_rd = DP.propose_from_residual_and_diffusion(model_r, diff_m, A, RI, prompt_rows, k_cand=cfg["k_cand"])
    prop_macro = DP.propose_from_macro_rewrites(A)
    prop_bi, pts, basis_rules = DP.propose_bivariate_identities_neural(
        steps=cfg["bivariate_steps"], n_samples=cfg["bivariate_samples"],
        max_size=cfg["bivariate_max_size"], min_lhs=4, device=dev,
    )
    all_proposals = prop_rd + prop_macro + prop_bi
    print(f"Proposed total={len(all_proposals)} (residual+diff={len(prop_rd)}, macro={len(prop_macro)}, bivariate_neural={len(prop_bi)})", flush=True)

    print("\n=== Stage 3: Triage (Judge -> Novelty mod 2pi*i -> Ruler Independence -> Sectors) ===", flush=True)
    triage = DP.triage_conjectures(all_proposals, basis_rules, pts=pts)
    print(f"Triage: proposed={triage['total_proposed']} | judge_rej={triage['rejected_judge']} | "
          f"useless_mod2pi={triage['filtered_useless_mod2pi']} | derivable_n6={triage['derived_from_n6']} | "
          f"INDEPENDENT={triage['independent_count']}", flush=True)

    print("\n=== Stage 4: Dual Certification (100-digit Arb + Lean 4.19.0 Kernel Proofs) ===", flush=True)
    certified = DP.certify_survivors(
        triage["survivors"], lake=args.lake, max_lean_checks=12,
        lean_timeout=args.lean_timeout, max_lean_tree_size=args.max_lean_tree_size,
    )
    arb_ok = sum(1 for c in certified if c["arb"]["arb_passed"])
    lean_ok = sum(1 for c in certified if c["lean"]["verified"])
    print(f"Certified: Arb_100={arb_ok}/{len(certified)} | Lean_kernel_verified={lean_ok}/{len(certified)}", flush=True)
    for c in certified[:10]:
        print(f"  [{c['source']}] ({c['lhs_size']},{c['rhs_size']}) [{c['label']}] "
              f"arb={c['arb']['arb_passed']} lean={c['lean']['status']} ({c['lean'].get('domain', '')}): "
              f"{c['lhs_pretty']} = {c['rhs_pretty']}", flush=True)

    out = {
        "scale": args.scale,
        "device": str(dev),
        "gpu_name": gpu_name,
        "config": cfg,
        "stage1_self_improvement": {
            "params": s1_res["params"],
            "rounds": s1_res["rounds"],
            "total_self_discovered": len(s1_res["discovered_seqs"]),
        },
        "stage1_open_targets_lean": open_targets,
        "stage2_proposals": {
            "residual_plus_diffusion": len(prop_rd),
            "macro_rewrites": len(prop_macro),
            "bivariate_neural": len(prop_bi),
            "total": len(all_proposals),
        },
        "stage3_triage": {k: v for k, v in triage.items() if k != "survivors"},
        "stage4_certified": {
            "arb_passed": arb_ok,
            "lean_verified": lean_ok,
            "survivors_evaluated": len(certified),
            "records": certified,
        },
        "seconds": round(time.time() - t0, 1),
    }
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "exp11_discover_math_summary.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n")
    print(f"wrote {out_path} ({out['seconds']}s)", flush=True)


if __name__ == "__main__":
    main()
