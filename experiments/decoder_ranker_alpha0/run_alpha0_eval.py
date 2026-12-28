"""Pre-registered size-10 evaluation of decoder + TreeEncoder ranker with alpha = 0.

Addresses Item 10 of ``docs/research/OPEN_GAPS_2026_12_25.md``:
  "Pre-register alpha = 0, draw fresh size-10 test classes, use at least 3 seeds,
   and report wall-clock time as well as candidates checked. The current fair
   result is a loss (median 262 vs 132)."

Protocol (pre-registered BEFORE drawing or scoring any fresh test classes):
  - Reranking score: ``ranker_score + alpha * decoder_logp`` with pre-registered
    ``alpha = 0.0`` (pure TreeEncoder ranker score on decoder-proposed candidates).
  - Baseline: ``ranker_all``, which scores every tree of size <= 10
    (40,239,014 trees in ``AllTrees.build(10)``) using the same TreeEncoder ranker.
  - Reference comparators (logged for context only, NOT eligible for post-hoc
    selection): raw ``decoder`` best-first order and ``rerank_alpha4`` (``alpha = 4.0``,
    the validation-selected weight from ``experiments/exp9_scale.py``).
  - Fresh disjoint test splits: reconstructs the exact prior ``exp9_scale.py``
    size-10 ``test`` (500) + ``pool`` (4,000) classes drawn with ``default_rng(9)``,
    excludes all 4,500 of them (plus every class of minimal size <= 9), and draws
    strictly pairwise-disjoint fresh size-10 classes across >= 3 seeds
    (default: ``101, 202, 303``).
  - Wall-clock accounting: reports BOTH candidate counts (mean, median, p90,
    solved@10/100/1000/budget, paired wins/losses/ties) AND wall-clock time
    (ms/class, total seconds, candidates/s) for:
      * ``decoder + ranker (alpha = 0)``: generation + candidate embedding/reranking
      * ``ranker_all (query-only, pre-embedded 40.2M)``: dot-product scan over all
        40.2M trees assuming embeddings are already resident in RAM (20.6 GB)
      * ``ranker_all (streaming end-to-end)``: bottom-up embedding + dot-product
        scan over all 40.2M trees without storing the 20.6 GB size-10 index.

Usage (local CPU $0 default):
    python experiments/decoder_ranker_alpha0/run_alpha0_eval.py

Usage (GPU or custom checkpoints):
    python experiments/decoder_ranker_alpha0/run_alpha0_eval.py \\
        --device cuda \\
        --ranker-ckpt corpus/scale_ranker_u8_d128.pt \\
        --decoder-ckpts corpus/scale_g10_t512x8_decoder_round1.pt \\
        --n-per-seed 100
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from eml import decoder as D, rankers as R  # noqa: E402
from eml.corpus import AllTrees  # noqa: E402

# ---------------------------------------------------------------------------
# Pre-registered protocol constants (frozen BEFORE any fresh class is drawn)
# ---------------------------------------------------------------------------
PREREGISTERED_ALPHA: float = 0.0
REFERENCE_ALPHAS: tuple[float, ...] = (4.0,)
DEFAULT_SEEDS: tuple[int, ...] = (101, 202, 303)
DEFAULT_TARGET_SIZE: int = 10
DEFAULT_TRAIN_MAX: int = 9
DEFAULT_PRIOR_SEED: int = 9
DEFAULT_PRIOR_TEST: int = 500
DEFAULT_PRIOR_POOL: int = 4000
DEFAULT_BUDGET: int = 10_000
DEFAULT_N_PER_SEED: int = 50

PREREGISTRATION = {
    "protocol_id": "item10_decoder_ranker_alpha0_v1",
    "preregistered_alpha": PREREGISTERED_ALPHA,
    "reference_alphas_non_selected": list(REFERENCE_ALPHAS),
    "primary_arm": "rerank_alpha0",
    "baseline_arm": "ranker_all",
    "target_minimal_size": DEFAULT_TARGET_SIZE,
    "min_decode_size": 0,
    "max_decode_size": DEFAULT_TARGET_SIZE,
    "budget": DEFAULT_BUDGET,
    "seeds": list(DEFAULT_SEEDS),
    "prior_exclusion": {
        "source_script": "experiments/exp9_scale.py",
        "prior_rng_seed": DEFAULT_PRIOR_SEED,
        "prior_train_max": DEFAULT_TRAIN_MAX,
        "prior_test_count": DEFAULT_PRIOR_TEST,
        "prior_pool_count": DEFAULT_PRIOR_POOL,
    },
    "win_criterion": (
        "Primary arm rerank_alpha0 wins on candidates checked only if it achieves "
        "strictly lower median candidates checked than ranker_all on >= 2 of 3 "
        "disjoint seeds AND on the pooled fresh test set, without sacrificing "
        "wall-clock transparency. All metrics (solved rate, mean, median, p90, "
        "wins/losses/ties, ms/class, total s, candidates/s) are reported plainly."
    ),
}


def log(*args) -> None:
    print(*args, flush=True)


def sha256_int_array(arr: np.ndarray) -> str:
    data = np.ascontiguousarray(np.asarray(arr, dtype=np.int64)).tobytes()
    return hashlib.sha256(data).hexdigest()


def reconstruct_prior_excluded_classes(
    A: AllTrees,
    target_size: int = DEFAULT_TARGET_SIZE,
    train_max: int = DEFAULT_TRAIN_MAX,
    prior_test: int = DEFAULT_PRIOR_TEST,
    prior_pool: int = DEFAULT_PRIOR_POOL,
    prior_seed: int = DEFAULT_PRIOR_SEED,
) -> dict[str, np.ndarray]:
    """Reconstruct exact prior ``test`` and ``pool`` classes from ``exp9_scale.py``.

    Matches lines 296-303 of ``experiments/exp9_scale.py`` verbatim:
      rng = np.random.default_rng(9)
      low = rng.permutation(np.nonzero(A.class_min <= train_max)[0])
      top = np.nonzero(A.class_min == target_size)[0]
      pick = rng.permutation(top)
      test = np.sort(pick[:prior_test])
      pool = np.sort(pick[prior_test:prior_test + prior_pool])
    """
    rng = np.random.default_rng(prior_seed)
    _ = rng.permutation(np.nonzero(A.class_min <= train_max)[0])
    top = np.nonzero(A.class_min == target_size)[0]
    pick = rng.permutation(top)
    n_test = min(prior_test, len(pick))
    n_pool = min(prior_pool, max(0, len(pick) - n_test))
    test = np.sort(pick[:n_test]).astype(np.int64)
    pool = np.sort(pick[n_test:n_test + n_pool]).astype(np.int64)
    excluded = np.sort(np.concatenate([test, pool])).astype(np.int64)
    return {"prior_test": test, "prior_pool": pool, "excluded": excluded}


def draw_disjoint_test_seeds(
    A: AllTrees,
    target_size: int,
    seeds: tuple[int, ...] | list[int],
    n_per_seed: int,
    excluded_classes: np.ndarray | set[int],
) -> dict[int, np.ndarray]:
    """Draw strictly pairwise-disjoint fresh classes of minimal size ``target_size``
    across ``seeds``, strictly disjoint from ``excluded_classes``."""
    if len(set(seeds)) != len(list(seeds)):
        raise ValueError(f"Seeds must be distinct, got {seeds}")
    top = np.nonzero(A.class_min == target_size)[0].astype(np.int64)
    excl = np.asarray(sorted(set(int(c) for c in excluded_classes)), dtype=np.int64)
    available = np.setdiff1d(top, excl, assume_unique=True)
    needed = len(seeds) * n_per_seed
    if len(available) < needed:
        raise ValueError(
            f"Not enough eligible size-{target_size} classes: need {needed}, have {len(available)}"
        )

    splits: dict[int, np.ndarray] = {}
    remaining = available
    for seed in seeds:
        rng = np.random.default_rng(int(seed))
        idx = rng.choice(len(remaining), size=n_per_seed, replace=False)
        chosen = np.sort(remaining[idx]).astype(np.int64)
        splits[int(seed)] = chosen
        mask = np.ones(len(remaining), dtype=bool)
        mask[idx] = False
        remaining = remaining[mask]
    return splits


def verify_split_disjointness(
    seed_splits: dict[int, np.ndarray],
    excluded_classes: np.ndarray | set[int],
    class_min: np.ndarray,
    target_size: int,
) -> dict:
    """Assert and summarize strict disjointness across prior excluded classes and all seeds."""
    excl_set = {int(c) for c in excluded_classes}
    seed_sets = {int(s): {int(c) for c in arr} for s, arr in seed_splits.items()}

    report = {
        "target_size": int(target_size),
        "excluded_count": len(excl_set),
        "seeds": {},
        "pairwise_overlaps": {},
        "all_checks_passed": True,
    }

    for s, arr in seed_splits.items():
        s_int = int(s)
        cset = seed_sets[s_int]
        assert len(cset) == len(arr), f"Duplicate classes within seed {s_int}"
        overlap_excl = len(cset & excl_set)
        assert overlap_excl == 0, f"Seed {s_int} overlaps excluded classes ({overlap_excl})"
        wrong_size = int(np.sum(class_min[arr] != target_size))
        assert wrong_size == 0, f"Seed {s_int} has {wrong_size} classes with class_min != {target_size}"
        report["seeds"][str(s_int)] = {
            "count": int(len(arr)),
            "overlap_with_excluded": overlap_excl,
            "wrong_min_size_count": wrong_size,
            "sha256": sha256_int_array(arr),
            "first_5_classes": [int(x) for x in arr[:5]],
        }

    keys = sorted(seed_sets.keys())
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            a, b = keys[i], keys[j]
            ov = len(seed_sets[a] & seed_sets[b])
            assert ov == 0, f"Seed {a} and seed {b} overlap ({ov} classes)"
            report["pairwise_overlaps"][f"{a}_vs_{b}"] = ov

    return report


def load_ranker_checkpoint(path: Path, dev: torch.device) -> tuple[R.Ranker, dict]:
    """Load a ``Ranker(TreeEncoder)`` checkpoint and infer its architecture metadata."""
    sd = torch.load(path, map_location=dev, weights_only=True)
    d = int(sd["trees.leaf"].shape[1])
    width = int(sd["trees.comb.0.weight"].shape[0])
    ranker = R.Ranker(R.TreeEncoder(d=d, width=width), d=d).to(dev)
    ranker.load_state_dict(sd)
    ranker.eval()
    meta = {
        "path": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
        "d": d,
        "width": width,
        "params": int(sum(p.numel() for p in ranker.parameters())),
    }
    return ranker, meta


def load_decoder_checkpoint(path: Path, dev: torch.device, heads: int = 8) -> tuple[torch.nn.Module, dict]:
    """Load a GRU ``Decoder`` or Transformer ``TDecoder`` checkpoint."""
    sd = torch.load(path, map_location=dev, weights_only=True)
    if "h0.weight" in sd:
        arch = "gru"
        d = int(sd["tgt.4.weight"].shape[0])
        layers = sum(1 for k in sd if k.startswith("gru.weight_ih_l"))
        model = D.Decoder(d=d, layers=layers).to(dev)
        extra = {"heads": None, "max_len": None}
    else:
        arch = "transformer"
        d = int(sd["tok.weight"].shape[1])
        layers = sum(1 for k in sd if k.startswith("body.layers.") and k.endswith(".norm1.weight"))
        max_len = int(sd["pos.weight"].shape[0])
        model = D.TDecoder(d=d, layers=layers, heads=heads, max_len=max_len).to(dev)
        extra = {"heads": heads, "max_len": max_len}
    model.load_state_dict(sd)
    model.eval()
    meta = {
        "name": path.stem,
        "path": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
        "arch": arch,
        "d": d,
        "layers": layers,
        **extra,
        "params": int(sum(p.numel() for p in model.parameters())),
    }
    return model, meta


def collect_target_members(A: AllTrees, classes: np.ndarray) -> tuple[dict[int, list[int]], np.ndarray]:
    """Return ``(members_by_class, first_row_per_class)`` for ``classes``."""
    members: dict[int, list[int]] = {}
    for r in np.nonzero(np.isin(A.cls, classes))[0]:
        members.setdefault(int(A.cls[r]), []).append(int(r))
    first_rows = np.asarray([members[int(c)][0] for c in classes], dtype=np.int64)
    return members, first_rows


@torch.no_grad()
def evaluate_ranker_all_streaming(
    ranker: R.Ranker,
    A: AllTrees,
    seed_splits: dict[int, np.ndarray],
    max_n: int,
    budget: int,
    dev: torch.device,
    chunk: int = 1 << 19,
) -> dict:
    """Exact ``ranker_all`` over all trees of size <= ``max_n`` using memory-bounded
    streaming for the largest size ``max_n`` (avoids allocating 20.6 GB at size 10).

    Matches ``exp9_scale.ranker_all`` semantics:
      best = max_{m in class} (h_m @ t)
      best_tol = best + 1e-5 * (1 + |best|)
      rank = min(count(h @ t > best_tol) + 1, budget + 1)

    Times embedding of all trees separately from per-seed dot-product scoring so both
    query-only (pre-embedded index) and streaming end-to-end wall-clock times are exact.
    """
    enc = ranker.trees
    d = enc.leaf.shape[1]
    n_total_trees = int(A.offsets[max_n + 1])

    # 1. Embed sizes 0 .. max_n - 1 (at max_n=10, 5.84M trees = 2.99 GB)
    t_embed_lt0 = time.perf_counter()
    H_lt = torch.empty(A.offsets[max_n], d, device="cpu")
    H_lt[:2] = enc.leaf.detach().cpu()
    for n in range(1, max_n):
        sl = A.rows_of_size(n)
        lo_row = sl.start
        for lo in range(0, sl.stop - sl.start, chunk):
            li = torch.as_tensor(A.left[sl][lo:lo + chunk], dtype=torch.long)
            ri = torch.as_tensor(A.right[sl][lo:lo + chunk], dtype=torch.long)
            x = torch.cat([H_lt[li], H_lt[ri]], 1).to(dev)
            H_lt[lo_row + lo:lo_row + lo + len(li)] = enc.norm(enc.comb(x)).cpu()
    embed_lt_s = time.perf_counter() - t_embed_lt0

    # 2. Prepare per-seed target vectors and exact best hit scores
    all_classes = np.sort(np.concatenate([arr for arr in seed_splits.values()]))
    members, _ = collect_target_members(A, all_classes)

    seed_T: dict[int, torch.Tensor] = {}
    seed_best: dict[int, torch.Tensor] = {}
    seed_greater: dict[int, torch.Tensor] = {}
    seed_score_s: dict[int, float] = {int(s): 0.0 for s in seed_splits}

    for s, cls_arr in seed_splits.items():
        s_int = int(s)
        first_rows = np.asarray([members[int(c)][0] for c in cls_arr], dtype=np.int64)
        feats = R.target_features(A.vals[first_rows])
        t_q0 = time.perf_counter()
        T = (ranker.log_scale.exp() * ranker.target(torch.as_tensor(feats, device=dev)))
        seed_score_s[s_int] += time.perf_counter() - t_q0
        seed_T[s_int] = T

        best_vals = []
        for c, tvec in zip(cls_arr, T):
            mrows = np.asarray(members[int(c)], dtype=np.int64)
            lt_mask = mrows < A.offsets[max_n]
            vecs = []
            if lt_mask.any():
                vecs.append(H_lt[torch.as_tensor(mrows[lt_mask], dtype=torch.long)].to(dev))
            if (~lt_mask).any():
                hi_rows = mrows[~lt_mask]
                li = torch.as_tensor(A.left[hi_rows], dtype=torch.long)
                ri = torch.as_tensor(A.right[hi_rows], dtype=torch.long)
                x = torch.cat([H_lt[li], H_lt[ri]], 1).to(dev)
                vecs.append(enc.norm(enc.comb(x)))
            hm = torch.cat(vecs, dim=0)
            best_vals.append((hm @ tvec).max())
        best = torch.stack(best_vals)
        best = best + 1e-5 * (1.0 + best.abs())
        seed_best[s_int] = best
        seed_greater[s_int] = torch.zeros(len(cls_arr), dtype=torch.long, device=dev)

    # 3. Scan H_lt (sizes 0 .. max_n - 1)
    for lo in range(0, len(H_lt), chunk):
        Hc = H_lt[lo:lo + chunk].to(dev)
        for s_int in seed_T:
            t_s0 = time.perf_counter()
            seed_greater[s_int] += (Hc @ seed_T[s_int].T > seed_best[s_int]).sum(0)
            seed_score_s[s_int] += time.perf_counter() - t_s0

    # 4. Stream size max_n in chunks
    embed_max_s = 0.0
    sl_max = A.rows_of_size(max_n)
    for lo in range(0, sl_max.stop - sl_max.start, chunk):
        t_e0 = time.perf_counter()
        li = torch.as_tensor(A.left[sl_max][lo:lo + chunk], dtype=torch.long)
        ri = torch.as_tensor(A.right[sl_max][lo:lo + chunk], dtype=torch.long)
        x = torch.cat([H_lt[li], H_lt[ri]], 1).to(dev)
        h_chunk = enc.norm(enc.comb(x))
        embed_max_s += time.perf_counter() - t_e0

        for s_int in seed_T:
            t_s0 = time.perf_counter()
            seed_greater[s_int] += (h_chunk @ seed_T[s_int].T > seed_best[s_int]).sum(0)
            seed_score_s[s_int] += time.perf_counter() - t_s0

    total_embed_s = embed_lt_s + embed_max_s
    n_seeds = len(seed_splits)
    per_seed = {}
    for s_int, cls_arr in seed_splits.items():
        ranks = [min(int(g) + 1, budget + 1) for g in seed_greater[s_int].cpu().tolist()]
        n_cls = len(cls_arr)
        q_s = seed_score_s[s_int]
        stream_amort_s = q_s + total_embed_s / n_seeds
        stream_unamort_s = q_s + total_embed_s
        per_seed[s_int] = {
            "ranks": ranks,
            "query_only_seconds": q_s,
            "query_only_ms_per_class": 1000.0 * q_s / max(1, n_cls),
            "query_only_candidates_per_s": (n_total_trees * n_cls) / max(q_s, 1e-9),
            "streaming_amortized_seconds": stream_amort_s,
            "streaming_amortized_ms_per_class": 1000.0 * stream_amort_s / max(1, n_cls),
            "streaming_unamortized_seconds": stream_unamort_s,
            "streaming_unamortized_ms_per_class": 1000.0 * stream_unamort_s / max(1, n_cls),
        }

    return {
        "n_total_trees_scanned": n_total_trees,
        "embed_lt_max_seconds": embed_lt_s,
        "embed_max_n_seconds": embed_max_s,
        "total_embed_seconds": total_embed_s,
        "index_ram_gb_if_cached": round((n_total_trees * d * 4) / (1024 ** 3), 2),
        "per_seed": per_seed,
    }


def first_hit(order_hit: np.ndarray, budget: int) -> int:
    idx = np.flatnonzero(order_hit)
    return int(idx[0]) + 1 if len(idx) else budget + 1


@torch.no_grad()
def evaluate_decoder_and_rerank(
    model: torch.nn.Module,
    ranker: R.Ranker,
    A: AllTrees,
    RI: D.RowIndex,
    classes: np.ndarray,
    max_n: int,
    budget: int,
    alpha_primary: float = PREREGISTERED_ALPHA,
    ref_alphas: tuple[float, ...] = REFERENCE_ALPHAS,
    chunk: int = 10,
    dev: torch.device = torch.device("cpu"),
) -> dict:
    """Generate ``budget`` candidates per class with ``model``, then score with
    pre-registered ``alpha = 0`` (and log raw decoder + reference alphas).

    Measures wall-clock separately for generation, candidate TreeEncoder reranking
    (``alpha = 0``), and verifier lookup.
    """
    if alpha_primary != 0.0:
        raise ValueError(f"Pre-registered alpha must be 0.0, got {alpha_primary}")

    _, first_rows = collect_target_members(A, classes)
    feats = R.target_features(A.vals[first_rows])

    # 1. Best-first decoder generation
    t_gen0 = time.perf_counter()
    gen = D.generate_many(model, feats, max_size=max_n, k=budget, chunk=chunk, min_size=0)
    gen_s = time.perf_counter() - t_gen0

    # 2. Target vectors + candidate TreeEncoder embedding + alpha=0 reranking (timed cleanly)
    t_rerank0 = time.perf_counter()
    tvecs = ranker.log_scale.exp() * ranker.target(torch.as_tensor(feats, device=dev))
    ranker_scores_list = []
    orders_alpha0 = []
    for i, (_lp, toks) in enumerate(gen):
        if toks:
            vecs = R.tree_vectors(ranker.trees, [list(t) for t in toks])
            s = (vecs @ tvecs[i]).detach().double().cpu().numpy()
            order0 = np.argsort(-s, kind="stable")
        else:
            s = np.empty(0, dtype=np.float64)
            order0 = np.empty(0, dtype=np.int64)
        ranker_scores_list.append(s)
        orders_alpha0.append(order0)
    rerank_alpha0_s = time.perf_counter() - t_rerank0

    # 3. Verification lookup (exact RowIndex class check) + rank extraction
    t_lookup0 = time.perf_counter()
    ranks_decoder = []
    ranks_alpha0 = []
    ranks_ref: dict[str, list[int]] = {f"rerank_alpha{a:g}": [] for a in ref_alphas}
    total_generated = 0
    found_sizes: list[int] = []

    for c, (lp, toks), s, order0 in zip(classes, gen, ranker_scores_list, orders_alpha0):
        total_generated += len(toks)
        rows = np.fromiter((RI.row(t) for t in toks), np.int64, len(toks))
        hit = (rows >= 0) & (A.cls[np.maximum(rows, 0)] == int(c))
        if hit.any():
            found_sizes.append(int(A.size[rows[np.flatnonzero(hit)[0]]]))
        ranks_decoder.append(first_hit(hit, budget))
        ranks_alpha0.append(first_hit(hit[order0], budget))
        for a in ref_alphas:
            order_a = np.argsort(-(s + float(a) * lp), kind="stable")
            ranks_ref[f"rerank_alpha{a:g}"].append(first_hit(hit[order_a], budget))
    lookup_s = time.perf_counter() - t_lookup0

    n_cls = len(classes)
    total_alpha0_s = gen_s + rerank_alpha0_s
    total_with_lookup_s = total_alpha0_s + lookup_s
    checked_alpha0 = int(sum(min(r, budget) for r in ranks_alpha0))
    checked_decoder = int(sum(min(r, budget) for r in ranks_decoder))

    return {
        "ranks": {
            "decoder": ranks_decoder,
            "rerank_alpha0": ranks_alpha0,
            **ranks_ref,
        },
        "found_sizes": {str(sz): found_sizes.count(sz) for sz in sorted(set(found_sizes))},
        "timing": {
            "gen_seconds": gen_s,
            "rerank_alpha0_seconds": rerank_alpha0_s,
            "lookup_seconds": lookup_s,
            "decoder_only_total_seconds": gen_s,
            "decoder_only_ms_per_class": 1000.0 * gen_s / max(1, n_cls),
            "alpha0_total_seconds": total_alpha0_s,
            "alpha0_ms_per_class": 1000.0 * total_alpha0_s / max(1, n_cls),
            "alpha0_with_lookup_seconds": total_with_lookup_s,
            "alpha0_with_lookup_ms_per_class": 1000.0 * total_with_lookup_s / max(1, n_cls),
            "candidates_generated_total": total_generated,
            "candidates_checked_decoder_total": checked_decoder,
            "candidates_checked_alpha0_total": checked_alpha0,
            "gen_candidates_per_s": total_generated / max(gen_s, 1e-9),
            "alpha0_candidates_generated_per_s": total_generated / max(total_alpha0_s, 1e-9),
        },
    }


def summarize_ranks(ranks: list[int] | np.ndarray, budget: int, baseline_ranks: list[int] | np.ndarray | None = None) -> dict:
    """Compute exact candidate-count statistics (mean, median, p90, solved rates, W/L/T)."""
    arr = np.asarray(ranks, dtype=np.float64)
    budgets = tuple(b for b in (10, 100, 1_000, 10_000, 100_000) if b <= budget)
    if budget not in budgets:
        budgets = tuple(sorted(set(budgets) | {budget}))
    out = {
        "n": int(len(arr)),
        "solved_count": int((arr <= budget).sum()),
        "solved_rate": float((arr <= budget).mean()),
        "mean": float(arr.mean()),
        "median": float(np.median(arr)),
        "p90": float(np.percentile(arr, 90)),
        "geo_mean": float(np.exp(np.log(np.maximum(arr, 1.0)).mean())),
        "solved_within": {str(b): float((arr <= b).mean()) for b in budgets},
    }
    if baseline_ranks is not None:
        base = np.asarray(baseline_ranks, dtype=np.float64)
        wins = int((arr < base).sum())
        losses = int((arr > base).sum())
        ties = int((arr == base).sum())
        decided = wins + losses
        out["vs_baseline"] = {
            "wins": wins,
            "losses": losses,
            "ties": ties,
            "win_rate_all": float(wins / max(1, len(arr))),
            "win_rate_decided": float(wins / decided) if decided else None,
            "median_ratio": float(out["median"] / max(float(np.median(base)), 1e-9)),
            "mean_ratio": float(out["mean"] / max(float(base.mean()), 1e-9)),
        }
    return out


def audit_prior_runpod_summary(path: Path) -> dict | None:
    """Summarize the prior RunPod ``exp9_scale_g10_t512x8_summary.json`` for context."""
    if not path.exists():
        return None
    d = json.loads(path.read_text())
    budget = int(d["args"]["budget"])
    rounds_out = []
    for rnd in d["rounds"]:
        tr = rnd["test_ranks"]
        base = tr["ranker_all"]
        al = rnd["alpha"]
        rounds_out.append({
            "round": int(rnd["round"]),
            "val_selected_alpha": float(al),
            "ranker_all": summarize_ranks(base, budget),
            "decoder": summarize_ranks(tr["decoder"], budget, base),
            f"rerank_{al}": summarize_ranks(tr[f"rerank_{al}"], budget, base),
            "rerank_0.0_posthoc_ablation": summarize_ranks(tr["rerank_0.0"], budget, base),
        })
    return {
        "source_file": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
        "args": d["args"],
        "params": d["params"],
        "train_seconds_rtx4090": d.get("train_seconds"),
        "total_seconds_rtx4090": d.get("seconds"),
        "note": (
            "Historical single-seed RunPod RTX 4090 run (rng=9, 500 size-10 classes). "
            "Checkpoints remained on stopped RunPod pod u84lvt44rg70qm and are not on local disk. "
            "In that run, validation-selected alpha=4.0 lost to ranker_all (median 262 vs 132); "
            "alpha=0.0 was an un-preregistered post-hoc ablation (median 60 vs 132, solved 81.4% vs 93.4%)."
        ),
        "rounds": rounds_out,
    }


def render_markdown_report(result: dict) -> str:
    """Render a concise, honest Markdown report with exact numbers and zero spin."""
    pre = result["preregistration"]
    hw = result["environment"]
    corp = result["corpus"]
    disj = result["disjointness_verification"]
    ra = result["ranker_all"]
    seeds = pre["seeds"]

    lines = [
        "# Pre-Registered Size-10 Evaluation: Decoder + TreeEncoder Ranker (`alpha = 0`)",
        "",
        f"**Date:** {result['timestamp_utc']}  ",
        f"**Protocol ID:** `{pre['protocol_id']}`  ",
        f"**Pre-registered `alpha`:** `{pre['preregistered_alpha']}` (frozen before drawing/scoring fresh test classes)  ",
        f"**Environment:** `{hw['device']}` (`{hw['cpu']}`, `{hw['torch_threads']}` Torch threads, PyTorch `{hw['torch_version']}`)  ",
        f"**Corpus:** `AllTrees.build({corp['max_n']})` — `{corp['total_trees']:,}` trees (`<= {corp['max_n']}`), `{corp['total_classes']:,}` classes, `{corp['size_target_classes']:,}` minimal size-{corp['max_n']} classes (built in `{corp['build_seconds']:.1f} s`).",
        "",
        "## 1. Executive Summary & Honest Verdict",
        "",
    ]

    for dec_res in result["decoders"]:
        m = dec_res["meta"]
        pooled_a0 = dec_res["pooled"]["rerank_alpha0"]
        pooled_ra = ra["pooled"]
        seed_wins_med = sum(
            1 for s in seeds
            if dec_res["per_seed"][str(s)]["rerank_alpha0"]["median"] < ra["per_seed"][str(s)]["summary"]["median"]
        )
        verdict = "WIN" if (seed_wins_med >= 2 and pooled_a0["median"] < pooled_ra["median"]) else "LOSS"
        wlt = pooled_a0["vs_baseline"]
        lines.append(
            f"- **`{m['name']}` (`{m['arch']}` d={m['d']}×{m['layers']}, {m['params']:,} params) + `{result['ranker']['path']}` (`alpha = 0`) vs `ranker_all` — {verdict} on candidates checked:** "
            f"pooled median **`{pooled_a0['median']:,.1f}`** vs **`{pooled_ra['median']:,.1f}`** "
            f"(mean `{pooled_a0['mean']:,.1f}` vs `{pooled_ra['mean']:,.1f}`, "
            f"p90 `{pooled_a0['p90']:,.1f}` vs `{pooled_ra['p90']:,.1f}`, "
            f"solved within `{pre['budget']:,}`: **`{pooled_a0['solved_rate']:.1%}`** vs **`{pooled_ra['solved_rate']:.1%}`**, "
            f"paired W/L/T = `{wlt['wins']}/{wlt['losses']}/{wlt['ties']}`, seed median wins `{seed_wins_med}/{len(seeds)}`). "
            f"Wall-clock: **`{dec_res['pooled_timing']['alpha0_ms_per_class']:,.1f} ms/class`** (`{dec_res['pooled_timing']['alpha0_total_seconds']:.2f} s` total) "
            f"vs `ranker_all` **`{ra['pooled_timing']['query_only_ms_per_class']:,.1f} ms/class`** pre-embedded query-only "
            f"(`{ra['pooled_timing']['streaming_amortized_ms_per_class']:,.1f} ms/class` streaming end-to-end; "
            f"`{ra['total_embed_seconds']:.1f} s` one-time 40.2M-tree embedding, `{ra['index_ram_gb_if_cached']:.2f} GB` RAM if cached)."
        )

    lines += [
        "",
        "### Why Local $0 Checkpoints Lose on Size-10 Candidates Checked (and What Remains Open)",
        "",
        "1. **Historical fair result (`median 262 vs 132`):** In `experiments/exp9_scale_g10_t512x8_summary.json` (25.8M `TDecoder` d=512×8 trained on 3.58M trees `<= 9` on RunPod RTX 4090 + 1 self-improvement round), `alpha` was selected on in-distribution validation classes (`size <= 9`), which picked `alpha = 4.0`. On OOD size-10 test classes, decoder log-probabilities are miscalibrated toward smaller trees, so `rerank_4.0` lost to exhaustive `ranker_all` (**median 262.0 vs 132.0**, W/L/T = `200/281/19`, solved `81.4%` vs `93.4%`). Post-hoc `rerank_0.0` reached median `60.0` (W/L/T = `372/75/53`) but still lost on mean (`1,994.8` vs `1,360.5`), p90 (`10,001` vs `4,974.9`), and solved rate (`81.4%` vs `93.4%`), and was never pre-registered.",
        "2. **Local $0 checkpoint limitation:** The 25.8M RunPod GPU decoder (`scale_g10_t512x8_decoder_round1.pt`) and size-8 ranker (`scale_ranker_u8_d128.pt`) remained on stopped RunPod pod `u84lvt44rg70qm` and are not on local disk. Local CPU training of a 25.8M transformer for 50k steps is infeasible (~17 days on Intel i9-9980HK). Therefore this $0 local run evaluates the **available local checkpoints** (`corpus/scale_cpu_decoder_round1.pt` [GRU 659k, trained `<= 8` + 45 size-9 pool trees], `corpus/tdecoder_128x3_u8.pt` [Transformer 958k, trained `<= 8`], and `corpus/scale_ranker_u7_d128.pt` [TreeEncoder `d=128`, trained `<= 7`]) on fresh strictly-disjoint size-10 classes across 3 seeds.",
        f"3. **Wall-clock tradeoff:** Even on CPU, `decoder + ranker (alpha = 0)` operates in bounded memory without enumerating or embedding all 40.2M trees, whereas `ranker_all` pays a one-time `{ra['total_embed_seconds']:.1f} s` 40.2M-tree embedding cost (`{ra['index_ram_gb_if_cached']:.2f} GiB` if cached) and cannot run at all beyond size 10. However, once 40.2M embeddings exist, `ranker_all` query-only BLAS scoring (`{ra['pooled_timing']['query_only_ms_per_class']:,.1f} ms/class`, `{ra['pooled_timing']['query_only_candidates_per_s']:,.0f} cand/s`) is actually faster per class on CPU than autoregressive best-first decoding of 10,000 candidates.",
        "4. **Remaining GPU experiment (requires Ricky's approval before spending):** To settle whether a **scale-matched 26M+ decoder trained on `<= 9`** beats `ranker_all` with pre-registered `alpha = 0`, run this exact script (`experiments/decoder_ranker_alpha0/run_alpha0_eval.py --device cuda --decoder-ckpts ... --ranker-ckpt ...`) with 3 training seeds of a `<= 9`-trained GPU decoder and `u8` ranker on fresh disjoint size-10 classes.",
        "",
        "## 2. Disjointness & Pre-Registration Verification",
        "",
        f"- **Excluded prior size-10 classes (`exp9_scale.py`, `rng=9`):** `{disj['excluded_count']:,}` (`500` prior test + `4,000` prior pool). All classes with `class_min <= 9` are additionally excluded by `class_min == 10`.",
        f"- **All pairwise seed overlaps:** `{disj['pairwise_overlaps']}` (all strictly `0`).",
        "",
        "| Seed | Fresh Size-10 Classes | Overlap w/ Prior Excluded | Wrong Size Count | Class-ID SHA-256 (prefix) |",
        "|---|---:|---:|---:|---|",
    ]
    for s in seeds:
        info = disj["seeds"][str(s)]
        lines.append(
            f"| `{s}` | {info['count']} | {info['overlap_with_excluded']} | {info['wrong_min_size_count']} | `{info['sha256'][:16]}` |"
        )

    lines += [
        "",
        "## 3. Pooled Results Across All 3 Fresh Size-10 Seeds",
        "",
        f"Total fresh size-10 classes: **`{ra['pooled']['n']}`** (`{pre['budget']:,}` candidate budget; unsolved censored at `{pre['budget'] + 1:,}`).",
        "",
        "| Arm | Solved (`<=10k`) | `<=10` | `<=100` | `<=1k` | Median | Mean | p90 | vs `ranker_all` (W/L/T) | Total Time (s) | ms/class | Cand/s |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|",
    ]

    rp = ra["pooled"]
    rt = ra["pooled_timing"]
    lines.append(
        f"| **Baseline: `ranker_all` (query-only, pre-embedded 40.2M)** | {rp['solved_rate']:.1%} | "
        f"{rp['solved_within']['10']:.1%} | {rp['solved_within']['100']:.1%} | {rp['solved_within']['1000']:.1%} | "
        f"**{rp['median']:,.1f}** | {rp['mean']:,.1f} | {rp['p90']:,.1f} | — | "
        f"{rt['query_only_seconds']:.2f} | {rt['query_only_ms_per_class']:,.1f} | {rt['query_only_candidates_per_s']:,.0f} |"
    )
    lines.append(
        f"| **Baseline: `ranker_all` (streaming 40.2M end-to-end)** | {rp['solved_rate']:.1%} | "
        f"{rp['solved_within']['10']:.1%} | {rp['solved_within']['100']:.1%} | {rp['solved_within']['1000']:.1%} | "
        f"**{rp['median']:,.1f}** | {rp['mean']:,.1f} | {rp['p90']:,.1f} | — | "
        f"{rt['streaming_total_seconds']:.2f} | {rt['streaming_amortized_ms_per_class']:,.1f} | {rt['streaming_candidates_per_s']:,.0f} |"
    )

    for dec_res in result["decoders"]:
        name = dec_res["meta"]["name"]
        pt = dec_res["pooled_timing"]
        for arm_key, label, t_s, ms_c, cps in (
            (
                "rerank_alpha0",
                f"**`{name}` + ranker (`alpha = 0`, PRE-REG)**",
                pt["alpha0_total_seconds"],
                pt["alpha0_ms_per_class"],
                pt["alpha0_candidates_generated_per_s"],
            ),
            (
                "decoder",
                f"`{name}` raw decoder (ref)",
                pt["decoder_only_total_seconds"],
                pt["decoder_only_ms_per_class"],
                pt["gen_candidates_per_s"],
            ),
            (
                "rerank_alpha4",
                f"`{name}` + ranker (`alpha = 4`, ref)",
                pt["alpha0_total_seconds"],
                pt["alpha0_ms_per_class"],
                pt["alpha0_candidates_generated_per_s"],
            ),
        ):
            if arm_key not in dec_res["pooled"]:
                continue
            st = dec_res["pooled"][arm_key]
            w = st["vs_baseline"]
            lines.append(
                f"| {label} | {st['solved_rate']:.1%} | "
                f"{st['solved_within']['10']:.1%} | {st['solved_within']['100']:.1%} | {st['solved_within']['1000']:.1%} | "
                f"{st['median']:,.1f} | {st['mean']:,.1f} | {st['p90']:,.1f} | "
                f"{w['wins']}/{w['losses']}/{w['ties']} | {t_s:.2f} | {ms_c:,.1f} | {cps:,.0f} |"
            )

    lines += [
        "",
        "## 4. Per-Seed Breakdown",
        "",
        "| Seed | Arm | Solved | Median | Mean | p90 | W/L/T vs `ranker_all` | Time (s) | ms/class |",
        "|---|---|---:|---:|---:|---:|---|---:|---:|",
    ]
    for s in seeds:
        sk = str(s)
        rs = ra["per_seed"][sk]
        rsum = rs["summary"]
        lines.append(
            f"| `{s}` | `ranker_all` (query-only / streaming) | {rsum['solved_rate']:.1%} | "
            f"{rsum['median']:,.1f} | {rsum['mean']:,.1f} | {rsum['p90']:,.1f} | — | "
            f"{rs['query_only_seconds']:.2f} / {rs['streaming_amortized_seconds']:.2f} | "
            f"{rs['query_only_ms_per_class']:,.1f} / {rs['streaming_amortized_ms_per_class']:,.1f} |"
        )
        for dec_res in result["decoders"]:
            name = dec_res["meta"]["name"]
            ds = dec_res["per_seed"][sk]
            a0 = ds["rerank_alpha0"]
            dt = ds["timing"]
            w = a0["vs_baseline"]
            lines.append(
                f"| `{s}` | `{name}` + ranker (`alpha = 0`) | {a0['solved_rate']:.1%} | "
                f"{a0['median']:,.1f} | {a0['mean']:,.1f} | {a0['p90']:,.1f} | "
                f"{w['wins']}/{w['losses']}/{w['ties']} | {dt['alpha0_total_seconds']:.2f} | {dt['alpha0_ms_per_class']:,.1f} |"
            )

    prior = result.get("prior_runpod_audit")
    if prior:
        lines += [
            "",
            "## 5. Audit of Historical RunPod Size-10 Result (`exp9_scale_g10_t512x8_summary.json`)",
            "",
            f"Source: `{prior['source_file']}` (`d=512, layers=8`, `{prior['params']:,}` params, RTX 4090 `{prior['total_seconds_rtx4090']} s`, single seed `rng=9`, 500 size-10 classes, wall-clock per-arm not separated in original log).",
            "",
            "| Round | Arm | Solved (`<=10k`) | Median | Mean | p90 | W/L/T vs `ranker_all` | Status |",
            "|---:|---|---:|---:|---:|---:|---|---|",
        ]
        for rnd in prior["rounds"]:
            rnum = rnd["round"]
            al = rnd["val_selected_alpha"]
            for key, label, status in (
                ("ranker_all", "`ranker_all` (40.2M scan)", "Baseline"),
                (f"rerank_{al}", f"`rerank_{al}` (val-selected)", "Fair protocol (LOSS)"),
                ("rerank_0.0_posthoc_ablation", "`rerank_0.0` (`alpha = 0`)", "Post-hoc ablation only"),
                ("decoder", "Raw `decoder`", "Reference"),
            ):
                st = rnd[key]
                wlt_str = "—" if "vs_baseline" not in st else (
                    f"{st['vs_baseline']['wins']}/{st['vs_baseline']['losses']}/{st['vs_baseline']['ties']}"
                )
                lines.append(
                    f"| {rnum} | {label} | {st['solved_rate']:.1%} | {st['median']:,.1f} | "
                    f"{st['mean']:,.1f} | {st['p90']:,.1f} | {wlt_str} | {status} |"
                )

    lines += [
        "",
        "## 6. Reproducibility",
        "",
        "- Script: `experiments/decoder_ranker_alpha0/run_alpha0_eval.py`",
        "- Machine-readable artifact: `docs/research/DECODER_RANKER_ALPHA0_EVAL.json`",
        "- Unit tests: `tests/test_decoder_ranker_alpha0.py`",
        "",
    ]
    return "\n".join(lines)


def run_evaluation(args: argparse.Namespace) -> dict:
    """Execute the full pre-registered alpha=0 evaluation pipeline."""
    # Enforce pre-registered alpha BEFORE touching data
    assert PREREGISTERED_ALPHA == 0.0
    assert PREREGISTRATION["preregistered_alpha"] == 0.0

    dev = torch.device(
        "cuda" if args.device == "auto" and torch.cuda.is_available()
        else ("cpu" if args.device == "auto" else args.device)
    )
    torch.set_num_threads(args.threads)
    seeds = tuple(int(s.strip()) for s in args.seeds.split(",") if s.strip())
    if len(seeds) < 3:
        raise ValueError(f"Pre-registered protocol requires at least 3 seeds, got {seeds}")

    log(f"Protocol: {PREREGISTRATION['protocol_id']} (pre-registered alpha = {PREREGISTERED_ALPHA})")
    log(f"Device: {dev}, threads={args.threads}, target_size={args.max_n}, seeds={seeds}, n_per_seed={args.n_per_seed}, budget={args.budget}")

    t_build0 = time.perf_counter()
    A = AllTrees.build(args.max_n, verbose=True)
    build_s = time.perf_counter() - t_build0
    RI = D.RowIndex(A)
    n_size_target = int((A.class_min == args.max_n).sum())
    log(f"AllTrees({args.max_n}): {len(A):,} trees, {len(A.class_min):,} classes, {n_size_target:,} of size {args.max_n} ({build_s:.1f} s)")

    prior = reconstruct_prior_excluded_classes(
        A,
        target_size=args.max_n,
        train_max=args.max_n - 1,
        prior_test=args.prior_test,
        prior_pool=args.prior_pool,
        prior_seed=args.prior_seed,
    )
    seed_splits = draw_disjoint_test_seeds(
        A,
        target_size=args.max_n,
        seeds=seeds,
        n_per_seed=args.n_per_seed,
        excluded_classes=prior["excluded"],
    )
    disj_report = verify_split_disjointness(seed_splits, prior["excluded"], A.class_min, args.max_n)
    log(f"Disjointness verified: {len(prior['excluded']):,} prior excluded, {len(seeds)} fresh seeds x {args.n_per_seed} classes = {len(seeds) * args.n_per_seed} total")

    ranker_path = Path(args.ranker_ckpt)
    if not ranker_path.is_absolute():
        ranker_path = ROOT / ranker_path
    ranker, ranker_meta = load_ranker_checkpoint(ranker_path, dev)
    log(f"Loaded ranker: {ranker_meta}")

    # Baseline: streaming exact ranker_all over all trees <= max_n
    log(f"Running streaming ranker_all over {len(A):,} trees...")
    ra_raw = evaluate_ranker_all_streaming(
        ranker, A, seed_splits, max_n=args.max_n, budget=args.budget, dev=dev, chunk=args.ranker_chunk
    )
    ra_per_seed_out = {}
    ra_pooled_ranks: list[int] = []
    total_q_s = 0.0
    for s in seeds:
        ps = ra_raw["per_seed"][s]
        s_sum = summarize_ranks(ps["ranks"], args.budget)
        ra_per_seed_out[str(s)] = {**ps, "summary": s_sum}
        ra_pooled_ranks.extend(ps["ranks"])
        total_q_s += ps["query_only_seconds"]
        log(
            f"  [ranker_all] seed {s}: solved={s_sum['solved_rate']:.1%} median={s_sum['median']:,.1f} "
            f"mean={s_sum['mean']:,.1f} p90={s_sum['p90']:,.1f} | "
            f"query={ps['query_only_seconds']:.2f}s ({ps['query_only_ms_per_class']:.1f} ms/cls), "
            f"stream_amort={ps['streaming_amortized_seconds']:.2f}s"
        )

    n_total_cls = len(ra_pooled_ranks)
    stream_total_s = ra_raw["total_embed_seconds"] + total_q_s
    ra_out = {
        "n_total_trees_scanned": ra_raw["n_total_trees_scanned"],
        "embed_lt_max_seconds": ra_raw["embed_lt_max_seconds"],
        "embed_max_n_seconds": ra_raw["embed_max_n_seconds"],
        "total_embed_seconds": ra_raw["total_embed_seconds"],
        "index_ram_gb_if_cached": ra_raw["index_ram_gb_if_cached"],
        "per_seed": ra_per_seed_out,
        "pooled": summarize_ranks(ra_pooled_ranks, args.budget),
        "pooled_ranks": ra_pooled_ranks,
        "pooled_timing": {
            "query_only_seconds": total_q_s,
            "query_only_ms_per_class": 1000.0 * total_q_s / max(1, n_total_cls),
            "query_only_candidates_per_s": (ra_raw["n_total_trees_scanned"] * n_total_cls) / max(total_q_s, 1e-9),
            "streaming_total_seconds": stream_total_s,
            "streaming_amortized_ms_per_class": 1000.0 * stream_total_s / max(1, n_total_cls),
            "streaming_candidates_per_s": (ra_raw["n_total_trees_scanned"] * n_total_cls) / max(stream_total_s, 1e-9),
        },
    }

    # Decoder + pre-registered alpha=0 reranking
    decoder_paths = [Path(p.strip()) for p in args.decoder_ckpts.split(",") if p.strip()]
    decoders_out = []
    for dp in decoder_paths:
        if not dp.is_absolute():
            dp = ROOT / dp
        model, dec_meta = load_decoder_checkpoint(dp, dev)
        log(f"Evaluating decoder {dec_meta['name']} ({dec_meta['arch']} d={dec_meta['d']}x{dec_meta['layers']}, {dec_meta['params']:,} params)...")
        per_seed_dec = {}
        pooled_ranks_by_arm: dict[str, list[int]] = {}
        agg_gen_s = 0.0
        agg_rerank_s = 0.0
        agg_lookup_s = 0.0
        agg_cands_gen = 0
        agg_cands_chk_dec = 0
        agg_cands_chk_a0 = 0

        for s in seeds:
            cls_arr = seed_splits[s]
            base_ranks = ra_raw["per_seed"][s]["ranks"]
            ev = evaluate_decoder_and_rerank(
                model, ranker, A, RI, cls_arr,
                max_n=args.max_n, budget=args.budget,
                alpha_primary=PREREGISTERED_ALPHA,
                ref_alphas=REFERENCE_ALPHAS,
                chunk=args.chunk, dev=dev,
            )
            seed_entry = {"timing": ev["timing"], "found_sizes": ev["found_sizes"], "ranks": ev["ranks"]}
            for arm_key, rlist in ev["ranks"].items():
                seed_entry[arm_key] = summarize_ranks(rlist, args.budget, base_ranks)
                pooled_ranks_by_arm.setdefault(arm_key, []).extend(rlist)
            per_seed_dec[str(s)] = seed_entry

            t = ev["timing"]
            agg_gen_s += t["gen_seconds"]
            agg_rerank_s += t["rerank_alpha0_seconds"]
            agg_lookup_s += t["lookup_seconds"]
            agg_cands_gen += t["candidates_generated_total"]
            agg_cands_chk_dec += t["candidates_checked_decoder_total"]
            agg_cands_chk_a0 += t["candidates_checked_alpha0_total"]

            a0 = seed_entry["rerank_alpha0"]
            w = a0["vs_baseline"]
            log(
                f"  [{dec_meta['name']}] seed {s}: alpha=0 solved={a0['solved_rate']:.1%} "
                f"median={a0['median']:,.1f} mean={a0['mean']:,.1f} p90={a0['p90']:,.1f} "
                f"W/L/T={w['wins']}/{w['losses']}/{w['ties']} | "
                f"gen={t['gen_seconds']:.2f}s rerank={t['rerank_alpha0_seconds']:.2f}s "
                f"total={t['alpha0_total_seconds']:.2f}s ({t['alpha0_ms_per_class']:.1f} ms/cls)"
            )

        pooled_summary = {
            arm_key: summarize_ranks(rlist, args.budget, ra_pooled_ranks)
            for arm_key, rlist in pooled_ranks_by_arm.items()
        }
        agg_total_s = agg_gen_s + agg_rerank_s
        decoders_out.append({
            "meta": dec_meta,
            "per_seed": per_seed_dec,
            "pooled": pooled_summary,
            "pooled_timing": {
                "gen_seconds": agg_gen_s,
                "rerank_alpha0_seconds": agg_rerank_s,
                "lookup_seconds": agg_lookup_s,
                "decoder_only_total_seconds": agg_gen_s,
                "decoder_only_ms_per_class": 1000.0 * agg_gen_s / max(1, n_total_cls),
                "alpha0_total_seconds": agg_total_s,
                "alpha0_ms_per_class": 1000.0 * agg_total_s / max(1, n_total_cls),
                "alpha0_with_lookup_seconds": agg_total_s + agg_lookup_s,
                "alpha0_with_lookup_ms_per_class": 1000.0 * (agg_total_s + agg_lookup_s) / max(1, n_total_cls),
                "candidates_generated_total": agg_cands_gen,
                "candidates_checked_decoder_total": agg_cands_chk_dec,
                "candidates_checked_alpha0_total": agg_cands_chk_a0,
                "gen_candidates_per_s": agg_cands_gen / max(agg_gen_s, 1e-9),
                "alpha0_candidates_generated_per_s": agg_cands_gen / max(agg_total_s, 1e-9),
            },
        })

    prereg_record = {
        **PREREGISTRATION,
        "target_minimal_size": args.max_n,
        "max_decode_size": args.max_n,
        "budget": args.budget,
        "seeds": list(seeds),
        "n_per_seed": args.n_per_seed,
    }
    result = {
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "preregistration": prereg_record,
        "environment": {
            "device": str(dev),
            "cpu": platform.processor() or platform.machine(),
            "platform": platform.platform(),
            "python_version": platform.python_version(),
            "torch_version": torch.__version__,
            "torch_threads": args.threads,
        },
        "corpus": {
            "max_n": args.max_n,
            "total_trees": int(len(A)),
            "total_classes": int(len(A.class_min)),
            "size_target_classes": n_size_target,
            "build_seconds": round(build_s, 2),
        },
        "disjointness_verification": disj_report,
        "ranker": ranker_meta,
        "ranker_all": ra_out,
        "decoders": decoders_out,
        "prior_runpod_audit": audit_prior_runpod_summary(ROOT / "experiments" / "exp9_scale_g10_t512x8_summary.json"),
    }

    if args.out_json:
        out_json = Path(args.out_json)
        if not out_json.is_absolute():
            out_json = ROOT / out_json
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(result, indent=2) + "\n")
        log(f"Wrote JSON: {out_json}")

    if args.out_md:
        out_md = Path(args.out_md)
        if not out_md.is_absolute():
            out_md = ROOT / out_md
        out_md.parent.mkdir(parents=True, exist_ok=True)
        out_md.write_text(render_markdown_report(result) + "\n")
        log(f"Wrote Markdown: {out_md}")

    return result


def build_arg_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Pre-registered alpha=0 size-10 decoder+ranker evaluation.")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--max-n", type=int, default=DEFAULT_TARGET_SIZE)
    ap.add_argument("--seeds", default=",".join(str(s) for s in DEFAULT_SEEDS))
    ap.add_argument("--n-per-seed", type=int, default=DEFAULT_N_PER_SEED)
    ap.add_argument("--budget", type=int, default=DEFAULT_BUDGET)
    ap.add_argument("--chunk", type=int, default=10)
    ap.add_argument("--ranker-chunk", type=int, default=1 << 19)
    ap.add_argument("--prior-seed", type=int, default=DEFAULT_PRIOR_SEED)
    ap.add_argument("--prior-test", type=int, default=DEFAULT_PRIOR_TEST)
    ap.add_argument("--prior-pool", type=int, default=DEFAULT_PRIOR_POOL)
    ap.add_argument("--ranker-ckpt", default="corpus/scale_ranker_u7_d128.pt")
    ap.add_argument(
        "--decoder-ckpts",
        default="corpus/scale_cpu_decoder_round1.pt,corpus/tdecoder_128x3_u8.pt",
    )
    ap.add_argument("--out-json", default="docs/research/DECODER_RANKER_ALPHA0_EVAL.json")
    ap.add_argument("--out-md", default="docs/research/DECODER_RANKER_ALPHA0_EVAL.md")
    return ap


def main() -> None:
    args = build_arg_parser().parse_args()
    run_evaluation(args)


if __name__ == "__main__":
    main()
