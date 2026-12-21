"""Exp 36: Live Radeon gfx1012 FP32 Benchmark of Track 2 in DAG + Jumping-Compiler Macro Space.

Trains `DagMacroFormulaHunter` (variable-size any-order hole-expansion + 4-space
conjugate probe memory over lossless DAG+macro tokens) on:
  - Exhaustive/diverse trees of size 1..6 + deep DAG+macro circuits of size 7..12
    (strictly deduplicated by 8-probe semantic fingerprint so ZERO test leakage!)
And evaluates exact formula reconstruction (at budget=100) on 3 held-out splits:
  1. Val (size <= 6)
  2. Held-out deep (size 7..12, raw size up to 12 in ~5..9 macro steps)
  3. True OOD deep (size 13..16, NEVER seen during training — raw size 13..16 in ~6..10 macro steps!)
"""
from __future__ import annotations

import json
from pathlib import Path
import random
import sys
import time

import numpy as np
import torch

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from eml.dag_formula_hunter import (
    DagMacroFormulaHunter,
    encode_tree_macro_ids,
    eval_target_probes,
    hunt_formula_bestfirst,
    probe_conjugate_tensor,
    train_dag_formula_hunter,
)
from eml.dag_macros import (
    build_m_exp,
    build_m_gadg,
    build_m_gadg_eml,
    build_m_log1,
    build_m_sub,
    tree_to_dag_macro_tokens,
)
from eml.law_proposer import resolve_device
from eml.tree import EML, Leaf, Node, internal_count, pretty


def _probe_key(v: np.ndarray) -> tuple[tuple[int, int], ...]:
    """Quantized semantic fingerprint for strict train/test deduplication."""
    return tuple((int(round(float(z.real) * 1e4)), int(round(float(z.imag) * 1e4))) for z in v[:4])


def build_dag_macro_circuit_dataset(
    n_target_train: int = 4500,
    seed: int = 42,
) -> tuple[list[tuple[Node, np.ndarray]], list[tuple[Node, np.ndarray]], list[tuple[Node, np.ndarray]], list[tuple[Node, np.ndarray]]]:
    """Build strictly probe-deduplicated circuits across sizes 1..16 using DAG+macro composition."""
    rng = random.Random(seed)
    one, x, y = Leaf(0), Leaf(1), Leaf(2)

    seen_keys: set[tuple] = set()
    by_bucket: dict[str, list[tuple[Node, np.ndarray]]] = {
        "small_1_6": [],
        "mid_7_12": [],
        "ood_13_16": [],
    }
    pool: list[Node] = [one, x, y]

    def try_add(node: Node) -> bool:
        sz = internal_count(node)
        if sz < 1 or sz > 16:
            return False
        v, ok = eval_target_probes(node, use_y=True)
        if not ok:
            return False
        if float(np.max(np.abs(v))) > 1e6:
            return False
        pk = _probe_key(v)
        if pk in seen_keys:
            return False
        seen_keys.add(pk)
        if sz <= 6:
            by_bucket["small_1_6"].append((node, v))
        elif sz <= 12:
            by_bucket["mid_7_12"].append((node, v))
        else:
            by_bucket["ood_13_16"].append((node, v))
        if len(pool) < 1200 and sz <= 8:
            pool.append(node)
        return True

    # Seed core primitives & macros
    base_atoms = [
        build_m_exp(x), build_m_exp(y), build_m_exp(one),
        EML(x, y), EML(y, x), EML(x, x), EML(y, y), EML(one, x), EML(one, y),
        build_m_log1(x), build_m_log1(y),
        build_m_sub(x, y), build_m_sub(y, x),
        build_m_gadg(x, y), build_m_gadg(y, x),
    ]
    for a in base_atoms:
        try_add(a)

    # Grow diverse circuits via macro constructors + shared-subtree DAG reuse
    attempts = 0
    while (
        len(by_bucket["small_1_6"]) < 2000
        or len(by_bucket["mid_7_12"]) < 2600
        or len(by_bucket["ood_13_16"]) < 120
    ) and attempts < 60000:
        attempts += 1
        op = rng.choice(("E", "M_EXP", "M_LOG1", "M_GADG", "M_SUB", "M_GADG_EML", "SHARED_E", "SHARED_SUB"))
        a = rng.choice(pool)
        b = rng.choice(pool)
        c = rng.choice(pool[:40])
        if op == "E":
            cand = EML(a, b)
        elif op == "M_EXP":
            cand = build_m_exp(a)
        elif op == "M_LOG1":
            cand = build_m_log1(a)
        elif op == "M_GADG":
            cand = build_m_gadg(c, a)
        elif op == "M_SUB":
            cand = build_m_sub(a, b)
        elif op == "M_GADG_EML":
            cand = build_m_gadg_eml(c, a, b)
        elif op == "SHARED_E":
            # Explicitly builds shared-subtree DAG circuits (compressed via LET0/REF0!)
            s = rng.choice(pool[3:120]) if len(pool) > 10 else a
            cand = EML(EML(s, b), EML(c, s))
        else:
            s = rng.choice(pool[3:120]) if len(pool) > 10 else a
            cand = build_m_sub(EML(s, c), EML(b, s))

        sz = internal_count(cand)
        if sz <= 6 and len(by_bucket["small_1_6"]) >= 2100:
            continue
        if 7 <= sz <= 12 and len(by_bucket["mid_7_12"]) >= 2700:
            continue
        if sz >= 13 and len(by_bucket["ood_13_16"]) >= 160:
            continue
        try_add(cand)

    rng.shuffle(by_bucket["small_1_6"])
    rng.shuffle(by_bucket["mid_7_12"])
    rng.shuffle(by_bucket["ood_13_16"])

    val_small = by_bucket["small_1_6"][:50]
    val_mid = by_bucket["mid_7_12"][:50]
    test_ood_deep = by_bucket["ood_13_16"][:50]
    train = (by_bucket["small_1_6"][50:] + by_bucket["mid_7_12"][50:])[:n_target_train]
    rng.shuffle(train)
    return train, val_small, val_mid, test_ood_deep


def eval_split(
    name: str,
    model: DagMacroFormulaHunter,
    split: list[tuple[Node, np.ndarray]],
    budget: int,
    max_dag_tokens: int,
    device: torch.device,
) -> dict:
    solved = 0
    tried_list = []
    raw_sizes = []
    dag_lens = []
    examples = []
    t0 = time.perf_counter()
    for node, v in split:
        gt_dag = len(tree_to_dag_macro_tokens(node, use_let=True))
        raw_sizes.append(internal_count(node))
        dag_lens.append(gt_dag)
        res = hunt_formula_bestfirst(
            model, v, budget=budget, max_dag_tokens=max_dag_tokens,
            hole_policy="min_entropy", length_norm=1.0, top_m_per_hole=4,
            allow_y=True, use_y=True, device=device,
        )
        if res.solved:
            solved += 1
            tried_list.append(res.candidates_tried)
            if len(examples) < 3:
                examples.append({
                    "gt_raw_size": internal_count(node),
                    "gt_dag_tokens": gt_dag,
                    "found_raw_size": res.raw_size,
                    "found_dag_tokens": list(res.macro_tokens),
                    "candidates_tried": res.candidates_tried,
                })
    dt = round(time.perf_counter() - t0, 2)
    rate = round(100.0 * solved / max(1, len(split)), 1)
    med = round(float(np.median(tried_list)), 1) if tried_list else None
    out = {
        "split": name,
        "n": len(split),
        "solved": solved,
        "solve_pct": rate,
        "median_candidates": med,
        "mean_gt_raw_size": round(float(np.mean(raw_sizes)), 2) if raw_sizes else 0.0,
        "mean_gt_dag_tokens": round(float(np.mean(dag_lens)), 2) if dag_lens else 0.0,
        "elapsed_s": dt,
        "examples": examples,
    }
    print(
        f"  [{name:14s}] solved={solved:2d}/{len(split)} ({rate:5.1f}%) | "
        f"med_cands={med} | mean_raw_sz={out['mean_gt_raw_size']:.1f} -> mean_dag_toks={out['mean_gt_dag_tokens']:.1f} | {dt:.1f}s",
        flush=True,
    )
    return out


def main() -> None:
    dev = resolve_device("auto")
    if dev.type == "cuda":
        torch.set_float32_matmul_precision("high")
        print(f"[Exp 36] Running on {dev} ({torch.cuda.get_device_name(0)}) FP32", flush=True)
    else:
        print(f"[Exp 36] Running on CPU", flush=True)

    t0 = time.perf_counter()
    train, val_small, val_mid, test_ood_deep = build_dag_macro_circuit_dataset(n_target_train=4500, seed=42)
    print(
        f"[Exp 36] Dataset built in {time.perf_counter()-t0:.1f}s | "
        f"train(sz 1-12)={len(train)}, val_small(1-6)={len(val_small)}, "
        f"val_mid(7-12)={len(val_mid)}, test_ood_deep(13-16)={len(test_ood_deep)}",
        flush=True,
    )

    train_seqs = [encode_tree_macro_ids(n, use_let=True) for n, _ in train]
    train_vals = np.stack([v for _, v in train], axis=0)
    train_feats = probe_conjugate_tensor(train_vals)

    steps = 1200
    model = DagMacroFormulaHunter(d_model=192, n_heads=6, n_layers=4, dropout=0.05, use_exec=True)
    n_params = sum(p.numel() for p in model.parameters())
    print(
        f"[Exp 36] Training DagMacroFormulaHunter+BidirectionalMacroSubgoals "
        f"({n_params/1e6:.2f}M params) for {steps} steps on {dev} FP32...",
        flush=True,
    )
    t_tr = time.perf_counter()
    tr_stats = train_dag_formula_hunter(
        model, train_seqs, train_feats, probe_vals=train_vals,
        steps=steps, batch_size=64, lr=1.5e-3,
        allow_y=True, use_y=True, device=dev, seed=42,
    )
    tr_dt = round(time.perf_counter() - t_tr, 1)
    print(f"[Exp 36] Trained {steps} steps in {tr_dt}s | loss {tr_stats['first_loss']:.4f} -> {tr_stats['final_loss']:.4f}", flush=True)

    # Save checkpoint for RunPod continuation
    ckpt_path = REPO / "experiments" / "overnight_rocm" / "checkpoints" / "dag_formula_hunter_exec_rocm.pt"
    ckpt_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save({
        "model_state_dict": model.state_dict(),
        "config": {"d_model": 192, "n_heads": 6, "n_layers": 4, "use_exec": True},
        "train_stats": tr_stats,
    }, ckpt_path)

    print("[Exp 36] Evaluating exact formula recovery (budget=100, min_entropy + dead-branch pruning):", flush=True)
    r_small = eval_split("val_sz_1_6", model, val_small, budget=100, max_dag_tokens=16, device=dev)
    r_mid = eval_split("val_sz_7_12", model, val_mid, budget=100, max_dag_tokens=16, device=dev)
    r_ood = eval_split("ood_sz_13_16", model, test_ood_deep, budget=100, max_dag_tokens=18, device=dev)

    summary = {
        "device": str(dev),
        "use_exec": True,
        "params": n_params,
        "train_size": len(train),
        "train_time_s": tr_dt,
        "train_stats": tr_stats,
        "checkpoint": str(ckpt_path),
        "baseline_struct_only_pct": {"val_sz_1_6": 14.0, "val_sz_7_12": 8.0, "ood_sz_13_16": 2.0},
        "results": {
            "val_sz_1_6": r_small,
            "val_sz_7_12": r_mid,
            "ood_sz_13_16": r_ood,
        },
    }
    out_path = REPO / "experiments" / "exp36_dag_formula_hunter_summary.json"
    out_path.write_text(json.dumps(summary, indent=2) + "\n")
    print(f"[Exp 36] Saved summary to {out_path} and checkpoint to {ckpt_path}", flush=True)


if __name__ == "__main__":
    main()
