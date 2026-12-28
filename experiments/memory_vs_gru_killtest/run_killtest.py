#!/usr/bin/env python3
"""$0 Local CPU Memory-vs-GRU Kill-Test Runner.

Executes:
  1. Step 1 — Zero-Training Algebraic Gate (MUST pass 100% before any training).
  2. Step 2 — 3-Seed Paired Scope-Inversion & Collision Kill-Test (seeds 101, 202, 303):
       * Regimes: K_active=2 (4x16 orthogonal) and K_active=12 (2x8 forced key collision)
       * 6 Arms: Hard-Bypass GDN, Soft GDN, 2-Factor DeltaProduct, GRU, B5, Exact Dictionary Oracle
       * 2 Budget Tracks: Track A (Equal-Param <50K) and Track B (Equal-State BF16, param cap lifted)
       * Eval: N_pairs=1,024 fresh value-swapped pairs per seed per length at T in {32, 256, 512}
               (requiring BOTH swap partners correct for joint_exact).
  3. Bonus <3 min Geometry Diagnostic — Non-Abelian A_5 (60 states, Weil rigidity + M_reset)
     comparing F_su2_spinor_M_reset vs GRU vs Soft GDN at T in {32, 256, 512}.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any

# Prevent OpenMP thread contention across parallel worker processes
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from experiments.memory_vs_gru_killtest.algebraic_gate import run_step1_algebraic_gate
from experiments.memory_vs_gru_killtest.dataset import (
    N_NEUTRAL,
    REGIME_K2,
    REGIME_K12,
    REGIMES,
    RegimeSpec,
    oracle_predict_batch,
    sample_a5_batch,
    sample_paired_dataset,
    sample_train_batch,
)
from experiments.memory_vs_gru_killtest.models import (
    A5GRUModel,
    A5SoftGDNModel,
    A5SpinorResetModel,
    FactorizedGDN,
    build_step2_model,
    count_params,
)

OUT_JSON = ROOT / "docs" / "research" / "MEMORY_VS_GRU_KILLTEST.json"
OUT_MD = ROOT / "docs" / "research" / "MEMORY_VS_GRU_KILLTEST.md"

SEEDS = [101, 202, 303]
T_TRAIN = 32
T_EVALS = [32, 256, 512]
N_PAIRS_EVAL = 1024  # 1,024 fresh value-swapped pairs = 2,048 sequences per seed per length
STEPS = 1000
BATCH_SIZE = 64  # Calibrated for 100% $0 CPU full 3-seed suite (~8-12 min wall); override via --batch-size
LR_MAX = 6e-3
LR_MIN = 1e-4
WARMUP_STEPS = 50
GRAD_CLIP = 1.0

# Bonus A_5 config (prefix-supervised, matching spinor_cover_state_tracking)
A5_STEPS = 800
A5_BATCH_SIZE = 128
A5_N_EVAL = 512
A5_T_EVALS = [32, 256, 512]

LEARNED_ARMS = ["hard_bypass_gdn", "soft_gdn", "deltaproduct_2", "gru", "b5"]
SHARED_MATRIX_ARMS = {"hard_bypass_gdn", "soft_gdn", "deltaproduct_2"}
TRACKS = ["track_a_equal_param", "track_b_equal_state"]


def lr_at_step(step: int, total_steps: int, warmup: int, lr_max: float, lr_min: float) -> float:
    if step < warmup:
        return lr_max * float(step + 1) / float(max(1, warmup))
    prog = float(step - warmup) / float(max(1, total_steps - warmup))
    return lr_min + 0.5 * (lr_max - lr_min) * (1.0 + math.cos(math.pi * prog))


def _eval_paired_metrics(preds: torch.Tensor, y: torch.Tensor) -> dict[str, float]:
    """Compute per-sequence accuracy and strict pair-swap joint_exact accuracy."""
    correct = (preds == y).view(-1, 2)  # [N_pairs, 2]
    seq_acc = float(correct.float().mean().item() * 100.0)
    joint_exact = float((correct[:, 0] & correct[:, 1]).float().mean().item() * 100.0)
    one_only = float((correct[:, 0] ^ correct[:, 1]).float().mean().item() * 100.0)
    return {
        "joint_exact_pct": round(joint_exact, 4),
        "seq_acc_pct": round(seq_acc, 4),
        "single_partner_only_pct": round(one_only, 4),
    }


@torch.inference_mode()
def evaluate_step2_model(
    model: nn.Module,
    regime: RegimeSpec,
    seed: int,
    n_pairs: int = N_PAIRS_EVAL,
    eval_chunk: int = 256,
) -> tuple[dict[str, dict[str, float]], dict[str, float] | None]:
    """Evaluate model on fresh seed-specific value-swapped pairs at T in {32, 256, 512}.

    Primary gated evaluation uses mixed neutral + IGNORE distractor tail (tail_ignore_prob=0.25)
    at N_pairs=1,024 fresh value-swapped pairs per seed per length.
    Also logs a diagnostic pure-neutral tail slice (tail_ignore_prob=0.0, N_pairs=512) at T=256, 512
    to separate neutral-filler decay from IGNORE-distractor interference.
    """
    model.eval()
    results: dict[str, dict[str, float]] = {}
    for t_len in T_EVALS:
        eval_rng = np.random.default_rng(700_000 + regime.k_active * 10_000 + seed * 100 + t_len)
        x, y, _ = sample_paired_dataset(
            regime=regime,
            n_pairs=n_pairs,
            seq_len=t_len,
            split="eval",
            rng=eval_rng,
            tail_ignore_prob=0.25,
        )
        preds_list = []
        for start in range(0, x.shape[0], eval_chunk):
            logits = model(x[start : start + eval_chunk])
            preds_list.append(logits.argmax(dim=-1))
        preds = torch.cat(preds_list, dim=0)
        results[f"T{t_len}"] = _eval_paired_metrics(preds, y)

    # Secondary diagnostic: pure neutral filler tail (tail_ignore_prob=0.0)
    diag_pairs = min(512, n_pairs)
    for t_len in [256, 512]:
        eval_rng = np.random.default_rng(750_000 + regime.k_active * 10_000 + seed * 100 + t_len)
        x, y, _ = sample_paired_dataset(
            regime=regime,
            n_pairs=diag_pairs,
            seq_len=t_len,
            split="eval",
            rng=eval_rng,
            tail_ignore_prob=0.0,
        )
        preds_list = []
        for start in range(0, x.shape[0], eval_chunk):
            logits = model(x[start : start + eval_chunk])
            preds_list.append(logits.argmax(dim=-1))
        preds = torch.cat(preds_list, dim=0)
        results[f"T{t_len}_neutral_only"] = _eval_paired_metrics(preds, y)

    # Gate activation diagnostics for Hard-Bypass GDN (by token category)
    gate_diag: dict[str, float] | None = None
    if isinstance(model, FactorizedGDN) and model.hard_bypass and model.w_g is not None:
        k = regime.k_active
        all_toks = torch.arange(regime.vocab_size, dtype=torch.long)
        e_all = model.emb(all_toks)
        g_hard = (torch.sigmoid(model.w_g(e_all)) >= 0.5).float()  # [V, H]
        gate_diag = {
            "accept_open_rate": round(float(g_hard[: 2 * k].mean().item()), 4),
            "ignore_open_rate": round(float(g_hard[2 * k : 4 * k].mean().item()), 4),
            "neutral_open_rate": round(float(g_hard[4 * k : 4 * k + N_NEUTRAL].mean().item()), 4),
            "query_open_rate": round(float(g_hard[4 * k + N_NEUTRAL :].mean().item()), 4),
        }

    return results, gate_diag


def evaluate_oracle(regime: RegimeSpec, seeds: list[int], n_pairs: int = N_PAIRS_EVAL) -> dict[str, Any]:
    """Run Exact Dictionary Oracle ceiling across all seeds and eval lengths."""
    per_seed: dict[int, dict[str, dict[str, float]]] = {}
    for seed in seeds:
        per_seed[seed] = {}
        for t_len in T_EVALS:
            eval_rng = np.random.default_rng(700_000 + regime.k_active * 10_000 + seed * 100 + t_len)
            x, y, _ = sample_paired_dataset(regime, n_pairs, t_len, split="eval", rng=eval_rng)
            preds = oracle_predict_batch(x, regime.k_active)
            per_seed[seed][f"T{t_len}"] = _eval_paired_metrics(preds, y)
    return {
        "arm": "exact_dictionary_oracle",
        "params": 0,
        "state_scalars": regime.k_active,
        "state_bytes_bf16": 2 * regime.k_active,
        "per_seed": {str(s): per_seed[s] for s in seeds},
    }


def _train_step2_worker(job: dict[str, Any]) -> dict[str, Any]:
    """Isolated single-threaded CPU worker for one (regime, track, arm, seed) run."""
    torch.set_num_threads(1)
    regime_name = job["regime_name"]
    regime = REGIME_K2 if regime_name == REGIME_K2.name else REGIME_K12
    track = job["track"]
    arm = job["arm"]
    seed = job["seed"]
    steps = job["steps"]
    batch_size = job["batch_size"]
    n_pairs_eval = job["n_pairs_eval"]

    torch.manual_seed(seed)
    np.random.seed(seed)
    # Identical training data stream across ALL arms/tracks for the same (regime, seed)!
    train_rng = np.random.default_rng(100_000 + regime.k_active * 10_000 + seed)

    model = build_step2_model(regime, track, arm)
    n_params = count_params(model)
    opt = torch.optim.AdamW(model.parameters(), lr=LR_MAX, weight_decay=0.0)

    t0 = time.perf_counter()
    model.train()
    last_loss = 0.0
    for step in range(steps):
        lr = lr_at_step(step, steps, WARMUP_STEPS, LR_MAX, LR_MIN)
        for pg in opt.param_groups:
            pg["lr"] = lr

        x, y = sample_train_batch(regime, batch_size, T_TRAIN, train_rng)
        logits = model(x)
        loss = F.cross_entropy(logits, y)

        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), GRAD_CLIP)
        opt.step()
        last_loss = float(loss.item())

    train_sec = time.perf_counter() - t0

    t_ev = time.perf_counter()
    metrics, gate_diag = evaluate_step2_model(model, regime, seed, n_pairs=n_pairs_eval)
    eval_sec = time.perf_counter() - t_ev

    return {
        "regime": regime.name,
        "k_active": regime.k_active,
        "track": track,
        "arm": arm,
        "seed": seed,
        "params": n_params,
        "state_scalars": model.state_scalars,
        "state_bytes_bf16": model.state_bytes_bf16,
        "final_train_loss": round(last_loss, 6),
        "train_seconds": round(train_sec, 2),
        "eval_seconds": round(eval_sec, 2),
        "metrics": metrics,
        "gate_diagnostics": gate_diag,
    }


def _train_a5_worker(job: dict[str, Any]) -> dict[str, Any]:
    """Isolated single-threaded CPU worker for Bonus A_5 Geometry Diagnostic."""
    torch.set_num_threads(1)
    arm = job["arm"]
    seed = job["seed"]
    steps = job["steps"]
    batch_size = job["batch_size"]
    n_eval = job["n_eval"]

    torch.manual_seed(seed)
    np.random.seed(seed)
    train_rng = np.random.default_rng(550_000 + seed)

    if arm == "F_su2_spinor_M_reset":
        model: nn.Module = A5SpinorResetModel()
    elif arm == "A5_gru":
        model = A5GRUModel()
    elif arm == "A5_soft_gdn":
        model = A5SoftGDNModel()
    else:
        raise ValueError(f"Unknown A5 arm: {arm}")

    n_params = count_params(model)
    opt = torch.optim.AdamW(model.parameters(), lr=LR_MAX, weight_decay=0.0)

    t0 = time.perf_counter()
    model.train()
    last_loss = 0.0
    for step in range(steps):
        lr = lr_at_step(step, steps, WARMUP_STEPS, LR_MAX, LR_MIN)
        for pg in opt.param_groups:
            pg["lr"] = lr
        x, y = sample_a5_batch(batch_size, T_TRAIN, train_rng, p_reset=0.05)
        logits = model(x)
        loss = F.cross_entropy(logits.reshape(-1, 60), y.reshape(-1))
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), GRAD_CLIP)
        opt.step()
        last_loss = float(loss.item())
    train_sec = time.perf_counter() - t0

    model.eval()
    metrics: dict[str, dict[str, float]] = {}
    with torch.no_grad():
        for t_len in A5_T_EVALS:
            eval_rng = np.random.default_rng(880_000 + seed * 100 + t_len)
            xe, ye = sample_a5_batch(n_eval, t_len, eval_rng, p_reset=0.05)
            # Chunked eval
            preds_chunks = []
            for start in range(0, n_eval, 128):
                preds_chunks.append(model(xe[start : start + 128]).argmax(dim=-1))
            preds = torch.cat(preds_chunks, dim=0)
            corr = (preds == ye).float()
            metrics[f"T{t_len}"] = {
                "final_acc_pct": round(float(corr[:, -1].mean().item() * 100.0), 3),
                "all_acc_pct": round(float(corr.mean().item() * 100.0), 3),
            }
            # Also evaluate reset-free A_5 generalization (pure Weil rigidity, p_reset=0.0)
            eval_rng_nr = np.random.default_rng(890_000 + seed * 100 + t_len)
            xe_nr, ye_nr = sample_a5_batch(n_eval, t_len, eval_rng_nr, p_reset=0.0)
            preds_nr = torch.cat(
                [model(xe_nr[s : s + 128]).argmax(dim=-1) for s in range(0, n_eval, 128)],
                dim=0,
            )
            corr_nr = (preds_nr == ye_nr).float()
            metrics[f"T{t_len}_no_reset"] = {
                "final_acc_pct": round(float(corr_nr[:, -1].mean().item() * 100.0), 3),
                "all_acc_pct": round(float(corr_nr.mean().item() * 100.0), 3),
            }

    return {
        "arm": arm,
        "seed": seed,
        "params": n_params,
        "state_scalars": model.state_scalars,
        "state_bytes_bf16": 2 * model.state_scalars,
        "final_train_loss": round(last_loss, 6),
        "train_seconds": round(train_sec, 2),
        "metrics": metrics,
    }


def aggregate_step2(
    runs: list[dict[str, Any]],
    oracles: dict[str, dict[str, Any]],
    seeds: list[int],
) -> dict[str, Any]:
    """Build structured summary[regime][track][arm] with per-seed & mean/std joint_exact."""
    # Index raw runs by (regime, track, arm, seed).
    # Shared matrix arms (hard_bypass_gdn, soft_gdn, deltaproduct_2) are run once per (regime, seed)
    # under track='shared' and appear in BOTH Track A and Track B summaries identically!
    lookup: dict[tuple[str, str, str, int], dict[str, Any]] = {}
    for r in runs:
        lookup[(r["regime"], r["track"], r["arm"], r["seed"])] = r

    summary: dict[str, Any] = {}
    for regime in REGIMES:
        rname = regime.name
        summary[rname] = {}
        for track in TRACKS:
            summary[rname][track] = {}
            for arm in LEARNED_ARMS:
                t_key = "shared" if arm in SHARED_MATRIX_ARMS else track
                mruns = [lookup[(rname, t_key, arm, s)] for s in seeds if (rname, t_key, arm, s) in lookup]
                if not mruns:
                    continue
                entry: dict[str, Any] = {
                    "params": mruns[0]["params"],
                    "state_scalars": mruns[0]["state_scalars"],
                    "state_bytes_bf16": mruns[0]["state_bytes_bf16"],
                    "mean_train_seconds": round(float(np.mean([r["train_seconds"] for r in mruns])), 2),
                    "mean_eval_seconds": round(float(np.mean([r["eval_seconds"] for r in mruns])), 2),
                }
                if mruns[0].get("gate_diagnostics") is not None:
                    gd_keys = list(mruns[0]["gate_diagnostics"].keys())
                    entry["gate_diagnostics_mean"] = {
                        k: round(float(np.mean([r["gate_diagnostics"][k] for r in mruns])), 4)
                        for k in gd_keys
                    }
                for tk in ["T32", "T256", "T512", "T256_neutral_only", "T512_neutral_only"]:
                    if tk not in mruns[0]["metrics"]:
                        continue
                    j_vals = [r["metrics"][tk]["joint_exact_pct"] for r in mruns]
                    s_vals = [r["metrics"][tk]["seq_acc_pct"] for r in mruns]
                    entry[tk] = {
                        "joint_exact_mean_pct": round(float(np.mean(j_vals)), 3),
                        "joint_exact_std_pct": round(float(np.std(j_vals, ddof=0)), 3),
                        "per_seed_joint_exact_pct": [round(v, 3) for v in j_vals],
                        "seq_acc_mean_pct": round(float(np.mean(s_vals)), 3),
                    }
                summary[rname][track][arm] = entry

            # Add Exact Dictionary Oracle ceiling
            ora = oracles[rname]
            o_entry: dict[str, Any] = {
                "params": 0,
                "state_scalars": ora["state_scalars"],
                "state_bytes_bf16": ora["state_bytes_bf16"],
            }
            for t_len in T_EVALS:
                tk = f"T{t_len}"
                j_vals = [ora["per_seed"][str(s)][tk]["joint_exact_pct"] for s in seeds]
                o_entry[tk] = {
                    "joint_exact_mean_pct": round(float(np.mean(j_vals)), 3),
                    "joint_exact_std_pct": 0.0,
                    "per_seed_joint_exact_pct": [round(v, 3) for v in j_vals],
                }
            summary[rname][track]["exact_dictionary_oracle"] = o_entry

    return summary


def evaluate_preregistered_gates(
    step1: dict[str, Any],
    summary: dict[str, Any],
    seeds: list[int],
) -> dict[str, Any]:
    """Evaluate the locked pre-registered Pass / Die rule for Hard-Bypass GDN."""
    def vals(rname: str, track: str, arm: str, tk: str) -> list[float]:
        return summary[rname][track][arm][tk]["per_seed_joint_exact_pct"]

    checks: dict[str, Any] = {}
    all_step2_pass = True

    # 1. K=2 orthogonal regime across BOTH Track A and Track B, T=256 and T=512
    k2_name = REGIME_K2.name
    for track in TRACKS:
        checks[f"{k2_name}__{track}"] = {}
        for tk in ["T256", "T512"]:
            hb = vals(k2_name, track, "hard_bypass_gdn", tk)
            sg = vals(k2_name, track, "soft_gdn", tk)
            dp = vals(k2_name, track, "deltaproduct_2", tk)
            gr = vals(k2_name, track, "gru", tk)
            b5 = vals(k2_name, track, "b5", tk)

            abs_ge_95 = all(v >= 95.0 for v in hb)
            vs_gru = [round(a - b, 3) for a, b in zip(hb, gr)]
            vs_b5 = [round(a - b, 3) for a, b in zip(hb, b5)]
            vs_sg = [round(a - b, 3) for a, b in zip(hb, sg)]
            vs_dp = [round(a - b, 3) for a, b in zip(hb, dp)]

            pass_gru = all(d >= 15.0 for d in vs_gru)
            pass_b5 = all(d >= 10.0 for d in vs_b5)
            # Strict beat over Soft GDN & DeltaProduct (ceiling tie awards win to simpler Soft GDN!)
            pass_sg = all(d > 0.0 for d in vs_sg)
            pass_dp = all(d > 0.0 for d in vs_dp)
            cell_pass = abs_ge_95 and pass_gru and pass_b5 and pass_sg and pass_dp
            if not cell_pass:
                all_step2_pass = False

            checks[f"{k2_name}__{track}"][tk] = {
                "hard_bypass_gdn": hb,
                "abs_ge_95_all_seeds": abs_ge_95,
                "delta_vs_gru": vs_gru,
                "pass_vs_gru_ge_15pp": pass_gru,
                "delta_vs_b5": vs_b5,
                "pass_vs_b5_ge_10pp": pass_b5,
                "delta_vs_soft_gdn": vs_sg,
                "pass_strict_vs_soft_gdn": pass_sg,
                "delta_vs_deltaproduct_2": vs_dp,
                "pass_strict_vs_deltaproduct_2": pass_dp,
                "pass": cell_pass,
            }

    # 2. K=12 forced key-collision regime: >= +2.0 pp over BOTH Soft GDN & DeltaProduct on 3/3 seeds at T256 & T512
    k12_name = REGIME_K12.name
    checks[k12_name] = {}
    for tk in ["T256", "T512"]:
        hb = vals(k12_name, "track_a_equal_param", "hard_bypass_gdn", tk)
        sg = vals(k12_name, "track_a_equal_param", "soft_gdn", tk)
        dp = vals(k12_name, "track_a_equal_param", "deltaproduct_2", tk)
        gr_a = vals(k12_name, "track_a_equal_param", "gru", tk)
        b5_a = vals(k12_name, "track_a_equal_param", "b5", tk)
        gr_b = vals(k12_name, "track_b_equal_state", "gru", tk)
        b5_b = vals(k12_name, "track_b_equal_state", "b5", tk)

        vs_sg = [round(a - b, 3) for a, b in zip(hb, sg)]
        vs_dp = [round(a - b, 3) for a, b in zip(hb, dp)]
        pass_sg_2pp = all(d >= 2.0 for d in vs_sg)
        pass_dp_2pp = all(d >= 2.0 for d in vs_dp)
        cell_pass = pass_sg_2pp and pass_dp_2pp
        if not cell_pass:
            all_step2_pass = False

        checks[k12_name][tk] = {
            "hard_bypass_gdn": hb,
            "delta_vs_soft_gdn": vs_sg,
            "pass_vs_soft_gdn_ge_2pp": pass_sg_2pp,
            "delta_vs_deltaproduct_2": vs_dp,
            "pass_vs_deltaproduct_2_ge_2pp": pass_dp_2pp,
            "delta_vs_gru_track_a": [round(a - b, 3) for a, b in zip(hb, gr_a)],
            "delta_vs_b5_track_a": [round(a - b, 3) for a, b in zip(hb, b5_a)],
            "delta_vs_gru_track_b": [round(a - b, 3) for a, b in zip(hb, gr_b)],
            "delta_vs_b5_track_b": [round(a - b, 3) for a, b in zip(hb, b5_b)],
            "pass": cell_pass,
        }

    overall_pass = bool(step1["pass"]) and all_step2_pass
    verdict = "ADVANCE_TO_STEP3" if overall_pass else "STOP_HARD_BYPASS_ADVANCEMENT"
    return {
        "step1_pass": bool(step1["pass"]),
        "step2_pass": all_step2_pass,
        "overall_pass": overall_pass,
        "verdict": verdict,
        "n_seeds_evaluated": len(seeds),
        "detail": checks,
    }


def aggregate_a5(a5_runs: list[dict[str, Any]], seeds: list[int]) -> dict[str, Any]:
    summary: dict[str, Any] = {}
    for arm in ["F_su2_spinor_M_reset", "A5_gru", "A5_soft_gdn"]:
        mruns = [r for r in a5_runs if r["arm"] == arm]
        if not mruns:
            continue
        entry: dict[str, Any] = {
            "params": mruns[0]["params"],
            "state_scalars": mruns[0]["state_scalars"],
            "state_bytes_bf16": mruns[0]["state_bytes_bf16"],
            "mean_train_seconds": round(float(np.mean([r["train_seconds"] for r in mruns])), 2),
        }
        for tk in ["T32", "T256", "T512", "T32_no_reset", "T256_no_reset", "T512_no_reset"]:
            finals = [r["metrics"][tk]["final_acc_pct"] for r in mruns]
            alls = [r["metrics"][tk]["all_acc_pct"] for r in mruns]
            entry[tk] = {
                "final_acc_mean_pct": round(float(np.mean(finals)), 3),
                "final_acc_std_pct": round(float(np.std(finals, ddof=0)), 3),
                "per_seed_final_acc_pct": [round(v, 3) for v in finals],
                "all_acc_mean_pct": round(float(np.mean(alls)), 3),
            }
        summary[arm] = entry
    return summary


def write_markdown_report(payload: dict[str, Any], out_md: Path) -> None:
    s1 = payload["step1_algebraic_gate"]
    gates = payload["gates"]
    cfg = payload["config"]
    summary = payload["step2_summary"]
    a5_sum = payload.get("bonus_a5_summary", {})

    lines: list[str] = []
    lines.append("# Memory-vs-GRU Kill-Test: Step 1 Algebraic Gate, Step 2 Paired Scope-Inversion & Collision Suite, and Bonus A_5 Check")
    lines.append("")
    lines.append(f"- **Date:** {payload['date']} · **Spend:** `$0.00` (100% local CPU, `torch {payload['torch_version']}`)")
    lines.append(f"- **Total Wall Time:** `{payload['total_wall_seconds']:.1f} s` across `{cfg['workers']}` single-threaded CPU workers")
    lines.append(f"- **Pre-Registered Verdict:** **`{gates['verdict']}`** (`step1_pass={gates['step1_pass']}`, `step2_pass={gates['step2_pass']}`)")
    lines.append(f"- **Config:** `seeds={cfg['seeds']}`, `T_train={cfg['T_train']}`, `steps={cfg['steps']}`, `batch_size={cfg['batch_size']}`, `AdamW` cosine `{cfg['lr_max']} -> {cfg['lr_min']}` (`warmup={cfg['warmup_steps']}`), `T_eval={cfg['T_evals']}`, `N_pairs={cfg['N_pairs_eval']}` fresh value-swapped pairs per seed per length (`2,048` seqs/seed/length), final-answer loss only.")
    lines.append("- **Machine Ledger:** [`MEMORY_VS_GRU_KILLTEST.json`](MEMORY_VS_GRU_KILLTEST.json)")
    lines.append("")

    lines.append("## 1. Step 1 — Zero-Training Algebraic Gate (`16`-Wide Head, `S e_1 = 3`, `S e_2 = 8`)")
    lines.append("")
    old_w = s1["old_unfactorized_falsification"]["write_gamma05_beta1_betaw1"]
    old_u = s1["old_unfactorized_falsification"]["instability_gamma05_beta2_betaw0"]
    hb_w = s1["hard_bypass_gdn"]["write_g1_gamma05_eta1"]
    hb_i = s1["hard_bypass_gdn"]["ignore_g0"]
    hb_r = s1["hard_bypass_gdn"]["reflection_g1_gamma1_eta2_v0"]
    hb_z = s1["hard_bypass_gdn"]["zero_key_diagnostic"]
    hb_o = s1["hard_bypass_gdn"]["overlapping_key_diagnostic"]
    lines.append("| Check | Observed | Expected / Requirement | Status |")
    lines.append("|---|---|---|---|")
    lines.append(f"| Carbon OLD unfactorized overwrite (`gamma=0.5, beta=beta_w=1, v=8`) | `S' e_1 = {old_w['S_prime_e1']}`, `S' e_2 = {old_w['S_prime_e2']}` | Falsification witness: `6.5 != 8.0` | **{'FALSIFIED (CONFIRMED)' if old_w['falsified_as_6_5'] else 'FAIL'}** |")
    lines.append(f"| Carbon OLD instability (`gamma=0.5, beta=2, beta_w=0`) | `S' e_1 = {old_u['S_prime_e1']}` (`{old_u['amplification_factor']}x`) | Confirmed `-1.5x` amplification | **{'CONFIRMED' if old_u['confirmed_minus_1_5x'] else 'FAIL'}** |")
    lines.append(f"| Hard-Bypass GDN exact write (`g=1, gamma=0.5, eta=1, k=e_1, v=8`) | `({hb_w['S_prime_e1']}, {hb_w['S_prime_e2']})` | Exact `(8.0, 4.0)` | **{'PASS' if hb_w['exact_pass'] else 'FAIL'}** |")
    lines.append(f"| Hard-Bypass GDN exact ignore (`g=0`, normal & adversarial) | `{hb_i['case_normal']}` / `{hb_i['case_adversarial']}` | Bit-exact `(3.0, 8.0)` (`S' == S`) | **{'PASS' if hb_i['bit_exact_pass'] else 'FAIL'}** |")
    lines.append(f"| Hard-Bypass GDN reflection (`g=1, gamma=1, eta=2, v=0`) | `e_1`: `{hb_r['e1_reflection_vals']}`; swap: `{hb_r['swap_reflection_vals']}`; `||S'||_F = {hb_r['norm_after_swap_refl']}` | Exact norm preservation (`{hb_r['norm_initial']}`) | **{'PASS' if hb_r['norm_preserved_pass'] else 'FAIL'}** |")
    lines.append(f"| Zero-key diagnostic (`k=0, g=1, gamma=0.5, eta=1`) | finite=`{hb_z['finite']}`, `({hb_z['S_prime_e1']}, {hb_z['S_prime_e2']})` | Finite pure decay `(1.5, 4.0)` | **{'PASS' if hb_z['pass'] else 'FAIL'}** |")
    lines.append(f"| Overlapping-key diagnostic (`k=(e_1+e_2)/sqrt(2), j=e_2`) | `S' k = {hb_o['S_prime_k']}`, interference on `j` = `{hb_o['observed_interference_on_j']}` | Exact match to `eta (v - gamma S k)(k^T j) = {hb_o['expected_eta_delta_k_dot_j']}` | **{'PASS' if hb_o['formula_match_pass'] else 'FAIL'}** |")
    lines.append("")

    lines.append("## 2. Step 2 — 3-Seed Paired Scope-Inversion & Collision Kill-Test (Joint Exact %, Both Swap Partners Required)")
    lines.append("")
    lines.append("All learned models share identical token embeddings (`d_emb=64`), identical final-step readout (`LayerNorm -> Linear(d, 2)`), final-answer-only cross-entropy loss, identical training streams per `(regime, seed)`, and held-out order patterns. Matrix arms (`Hard-Bypass GDN`, `Soft GDN`, `2-Factor DeltaProduct`) are identical across Track A and Track B; `GRU` and `B5` are resized separately for Track A (equal-param `<50K`) and Track B (equal BF16 state bytes, param cap lifted).")
    lines.append("")

    for regime in REGIMES:
        rname = regime.name
        title = (
            f"### 2A. Orthogonal Regime: `{rname}` (`K_active={regime.k_active}`, `{regime.n_heads}x{regime.d_head}` GDN = `{regime.state_scalars}` scalars = `{regime.state_bytes_bf16} B` BF16)"
            if regime.k_active == 2
            else f"### 2B. Forced Key-Collision Regime: `{rname}` (`K_active={regime.k_active} > d_head={regime.d_head}`, `{regime.n_heads}x{regime.d_head}` GDN = `{regime.state_scalars}` scalars = `{regime.state_bytes_bf16} B` BF16)"
        )
        lines.append(title)
        lines.append("")
        for track in TRACKS:
            t_label = "Track A — Equal-Param (`< 50K`)" if track == "track_a_equal_param" else f"Track B — Equal-State (`{regime.state_bytes_bf16} B` BF16, Param Cap Lifted)"
            lines.append(f"#### {t_label}")
            lines.append("")
            lines.append("| Arm | Params | State (Scalars / BF16 B) | Train s | T=32 Joint % | T=256 Joint % (per seed) | T=512 Joint % (per seed) | T=512 Neutral-Only |")
            lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
            for arm in LEARNED_ARMS + ["exact_dictionary_oracle"]:
                if arm not in summary[rname][track]:
                    continue
                e = summary[rname][track][arm]
                tr_s = f"{e.get('mean_train_seconds', 0.0):.1f}"
                t32 = f"{e['T32']['joint_exact_mean_pct']:.2f}%"
                t256 = f"**{e['T256']['joint_exact_mean_pct']:.2f}%** `({', '.join(f'{v:.1f}' for v in e['T256']['per_seed_joint_exact_pct'])})`"
                t512 = f"**{e['T512']['joint_exact_mean_pct']:.2f}%** `({', '.join(f'{v:.1f}' for v in e['T512']['per_seed_joint_exact_pct'])})`"
                t512_n = f"{e['T512_neutral_only']['joint_exact_mean_pct']:.2f}%" if "T512_neutral_only" in e else "100.00%"
                lines.append(f"| `{arm}` | `{e['params']:,}` | `{e['state_scalars']}` / `{e['state_bytes_bf16']} B` | {tr_s} | {t32} | {t256} | {t512} | {t512_n} |")
            lines.append("")

        # Gate diagnostics for Hard-Bypass GDN
        hb_entry = summary[rname]["track_a_equal_param"].get("hard_bypass_gdn", {})
        if "gate_diagnostics_mean" in hb_entry:
            gd = hb_entry["gate_diagnostics_mean"]
            lines.append(
                f"*Hard-Bypass GDN learned hard gate `P(g=1)` mean across seeds (`{rname}`):* "
                f"`ACCEPT={gd['accept_open_rate']:.3f}`, `IGNORE={gd['ignore_open_rate']:.3f}`, "
                f"`NEUTRAL={gd['neutral_open_rate']:.3f}`, `QUERY={gd['query_open_rate']:.3f}`."
            )
            lines.append("")

    lines.append("## 3. Pre-Registered Pass / Die Gate Audit")
    lines.append("")
    lines.append("| Gate Slice | `Hard-Bypass GDN` (seeds) | Key Criterion Checks | Pass? |")
    lines.append("|---|---|---|---|")
    for k, v in gates["detail"].items():
        for tk, info in v.items():
            if "abs_ge_95_all_seeds" in info:
                crit = (
                    f"`>=95%`: {info['abs_ge_95_all_seeds']} · "
                    f"`vs GRU >=+15pp`: {info['pass_vs_gru_ge_15pp']} `{info['delta_vs_gru']}` · "
                    f"`vs B5 >=+10pp`: {info['pass_vs_b5_ge_10pp']} `{info['delta_vs_b5']}` · "
                    f"`> Soft GDN`: {info['pass_strict_vs_soft_gdn']} `{info['delta_vs_soft_gdn']}` · "
                    f"`> DeltaProduct-2`: {info['pass_strict_vs_deltaproduct_2']} `{info['delta_vs_deltaproduct_2']}`"
                )
            else:
                crit = (
                    f"`vs Soft GDN >=+2pp`: {info['pass_vs_soft_gdn_ge_2pp']} `{info['delta_vs_soft_gdn']}` · "
                    f"`vs DeltaProduct-2 >=+2pp`: {info['pass_vs_deltaproduct_2_ge_2pp']} `{info['delta_vs_deltaproduct_2']}` · "
                    f"`vs GRU(A/B)`: `{info['delta_vs_gru_track_a']}` / `{info['delta_vs_gru_track_b']}`"
                )
            lines.append(f"| `{k}` `{tk}` | `{info['hard_bypass_gdn']}` | {crit} | **{'PASS' if info['pass'] else 'FAIL'}** |")
    lines.append("")

    if a5_sum:
        lines.append("## 4. Bonus `$0` Geometry Diagnostic — Non-Abelian `A_5` (`60` States, Order-5 Cycles + `M_reset`)")
        lines.append("")
        lines.append("Standalone geometry check (clearly separated from Step 2 text/memory gates): tests continuous unit-quaternion `F_su2_spinor + M_reset + quat_to_so3_6d` against `GRU` and `Soft GDN` on `A_5` (`<a=(0 1 2), b=(0 1 2 3 4)>` + `RESET`, `T_train=32 -> T_eval={32, 256, 512}`, `3` seeds). Reports both reset-inclusive (`p_reset=0.05`) and pure reset-free (`p_reset=0.0`) final-state accuracy.")
        lines.append("")
        lines.append("| Arm | Params | State (BF16 B) | T=32 (w/ reset) | T=256 (w/ reset) | T=512 (w/ reset) | T=256 (no reset) | T=512 (no reset) |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
        for arm in ["F_su2_spinor_M_reset", "A5_gru", "A5_soft_gdn"]:
            if arm not in a5_sum:
                continue
            e = a5_sum[arm]
            lines.append(
                f"| `{arm}` | `{e['params']:,}` | `{e['state_scalars']}` (`{e['state_bytes_bf16']} B`) | "
                f"{e['T32']['final_acc_mean_pct']:.2f}% | "
                f"**{e['T256']['final_acc_mean_pct']:.2f}%** `({', '.join(f'{v:.1f}' for v in e['T256']['per_seed_final_acc_pct'])})` | "
                f"**{e['T512']['final_acc_mean_pct']:.2f}%** `({', '.join(f'{v:.1f}' for v in e['T512']['per_seed_final_acc_pct'])})` | "
                f"{e['T256_no_reset']['final_acc_mean_pct']:.2f}% | "
                f"{e['T512_no_reset']['final_acc_mean_pct']:.2f}% |"
            )
        lines.append("")

    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(lines) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=STEPS)
    parser.add_argument("--batch-size", type=int, default=BATCH_SIZE)
    parser.add_argument("--seeds", type=int, nargs="+", default=SEEDS)
    parser.add_argument("--n-pairs-eval", type=int, default=N_PAIRS_EVAL)
    parser.add_argument("--workers", type=int, default=min(10, os.cpu_count() or 4))
    parser.add_argument("--a5-steps", type=int, default=A5_STEPS)
    parser.add_argument("--skip-a5", action="store_true")
    parser.add_argument("--out-json", type=Path, default=OUT_JSON)
    parser.add_argument("--out-md", type=Path, default=OUT_MD)
    args = parser.parse_args()

    t_global = time.perf_counter()

    # ------------------------------------------------------------------
    # Step 1: Zero-Training Algebraic Gate (MUST pass 100% first!)
    # ------------------------------------------------------------------
    print("=== STEP 1: Zero-Training Algebraic Gate ===")
    step1 = run_step1_algebraic_gate()
    print(json.dumps(step1, indent=2))
    if not step1["pass"]:
        raise RuntimeError("STEP 1 ALGEBRAIC GATE FAILED — aborting before any training!")
    print("STEP 1 PASSED 100%.\n")

    # ------------------------------------------------------------------
    # Step 2: Paired Scope-Inversion & Forced Collision Kill-Test
    # ------------------------------------------------------------------
    print(
        f"=== STEP 2: Paired Scope-Inversion & Collision Kill-Test | "
        f"seeds={args.seeds} | steps={args.steps} | batch={args.batch_size} | "
        f"N_pairs={args.n_pairs_eval} | workers={args.workers} ==="
    )

    # Exact Dictionary Oracle ceilings
    oracles = {r.name: evaluate_oracle(r, args.seeds, n_pairs=args.n_pairs_eval) for r in REGIMES}
    for rname, ora in oracles.items():
        print(f"  [Oracle] {rname}: T256={ora['per_seed'][str(args.seeds[0])]['T256']['joint_exact_pct']}% T512={ora['per_seed'][str(args.seeds[0])]['T512']['joint_exact_pct']}%")

    # Queue all Step 2 jobs (heaviest first for optimal parallel scheduling!)
    step2_jobs: list[dict[str, Any]] = []
    # Track B K2 GRU (4x256) first so longest job starts immediately
    job_specs: list[tuple[RegimeSpec, str, str]] = [
        (REGIME_K2, "track_b_equal_state", "gru"),
        (REGIME_K2, "shared", "deltaproduct_2"),
        (REGIME_K2, "shared", "hard_bypass_gdn"),
        (REGIME_K2, "shared", "soft_gdn"),
        (REGIME_K2, "track_b_equal_state", "b5"),
        (REGIME_K12, "shared", "deltaproduct_2"),
        (REGIME_K12, "track_b_equal_state", "gru"),
        (REGIME_K12, "shared", "hard_bypass_gdn"),
        (REGIME_K12, "shared", "soft_gdn"),
        (REGIME_K12, "track_b_equal_state", "b5"),
        (REGIME_K2, "track_a_equal_param", "gru"),
        (REGIME_K2, "track_a_equal_param", "b5"),
        (REGIME_K12, "track_a_equal_param", "gru"),
        (REGIME_K12, "track_a_equal_param", "b5"),
    ]
    for regime, track, arm in job_specs:
        for seed in args.seeds:
            step2_jobs.append(
                {
                    "regime_name": regime.name,
                    "track": track,
                    "arm": arm,
                    "seed": seed,
                    "steps": args.steps,
                    "batch_size": args.batch_size,
                    "n_pairs_eval": args.n_pairs_eval,
                }
            )

    a5_jobs: list[dict[str, Any]] = []
    if not args.skip_a5:
        for arm in ["F_su2_spinor_M_reset", "A5_soft_gdn", "A5_gru"]:
            for seed in args.seeds:
                a5_jobs.append(
                    {
                        "arm": arm,
                        "seed": seed,
                        "steps": args.a5_steps,
                        "batch_size": A5_BATCH_SIZE,
                        "n_eval": A5_N_EVAL,
                    }
                )

    step2_runs: list[dict[str, Any]] = []
    a5_runs: list[dict[str, Any]] = []

    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as pool:
        s2_futs = {pool.submit(_train_step2_worker, j): j for j in step2_jobs}
        a5_futs = {pool.submit(_train_a5_worker, j): j for j in a5_jobs}
        all_futs = list(s2_futs.keys()) + list(a5_futs.keys())

        done_count = 0
        total_jobs = len(all_futs)
        for fut in concurrent.futures.as_completed(all_futs):
            done_count += 1
            res = fut.result()
            if fut in s2_futs:
                step2_runs.append(res)
                print(
                    f"  [{done_count:2d}/{total_jobs}] {res['regime']:19s} | {res['track']:19s} | "
                    f"{res['arm']:15s} | s={res['seed']} | p={res['params']:7d} st={res['state_bytes_bf16']:4d}B | "
                    f"T32={res['metrics']['T32']['joint_exact_pct']:6.2f}% "
                    f"T256={res['metrics']['T256']['joint_exact_pct']:6.2f}% "
                    f"T512={res['metrics']['T512']['joint_exact_pct']:6.2f}% "
                    f"({res['train_seconds']:.1f}s+{res['eval_seconds']:.1f}s)",
                    flush=True,
                )
            else:
                a5_runs.append(res)
                print(
                    f"  [{done_count:2d}/{total_jobs}] [A5-BONUS] {res['arm']:21s} | s={res['seed']} | "
                    f"p={res['params']:5d} | "
                    f"T32={res['metrics']['T32']['final_acc_pct']:6.2f}% "
                    f"T256={res['metrics']['T256']['final_acc_pct']:6.2f}% "
                    f"T512={res['metrics']['T512']['final_acc_pct']:6.2f}% "
                    f"(noR T512={res['metrics']['T512_no_reset']['final_acc_pct']:6.2f}%) "
                    f"({res['train_seconds']:.1f}s)",
                    flush=True,
                )

    summary = aggregate_step2(step2_runs, oracles, args.seeds)
    gates = evaluate_preregistered_gates(step1, summary, args.seeds)
    a5_summary = aggregate_a5(a5_runs, args.seeds) if a5_runs else {}
    total_sec = time.perf_counter() - t_global

    payload: dict[str, Any] = {
        "experiment": "memory_vs_gru_killtest",
        "date": "2026-12-26",
        "spend_usd": 0.0,
        "torch_version": torch.__version__,
        "total_wall_seconds": round(total_sec, 2),
        "config": {
            "seeds": args.seeds,
            "T_train": T_TRAIN,
            "T_evals": T_EVALS,
            "N_pairs_eval": args.n_pairs_eval,
            "steps": args.steps,
            "batch_size": args.batch_size,
            "lr_max": LR_MAX,
            "lr_min": LR_MIN,
            "warmup_steps": WARMUP_STEPS,
            "weight_decay": 0.0,
            "grad_clip": GRAD_CLIP,
            "workers": args.workers,
            "a5_steps": args.a5_steps,
            "a5_batch_size": A5_BATCH_SIZE,
            "a5_n_eval": A5_N_EVAL,
            "a5_t_evals": A5_T_EVALS,
        },
        "step1_algebraic_gate": step1,
        "gates": gates,
        "step2_summary": summary,
        "step2_oracles": oracles,
        "step2_runs": step2_runs,
        "bonus_a5_summary": a5_summary,
        "bonus_a5_runs": a5_runs,
    }

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown_report(payload, args.out_md)

    print(f"\nSaved JSON to {args.out_json} and MD to {args.out_md} in {total_sec:.1f}s")
    print(f"PRE-REGISTERED VERDICT: {gates['verdict']}")


if __name__ == "__main__":
    main()
