"""Unit tests for pre-registered alpha=0 decoder+ranker evaluation (Item 10)."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pytest

from eml.corpus import AllTrees

torch = pytest.importorskip("torch")

ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = ROOT / "experiments" / "decoder_ranker_alpha0" / "run_alpha0_eval.py"


def _load_eval_module():
    spec = importlib.util.spec_from_file_location("run_alpha0_eval", SCRIPT_PATH)
    mod = importlib.util.module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def test_preregistration_locks_alpha_zero():
    mod = _load_eval_module()
    assert mod.PREREGISTERED_ALPHA == 0.0
    assert mod.PREREGISTRATION["preregistered_alpha"] == 0.0
    assert mod.PREREGISTRATION["primary_arm"] == "rerank_alpha0"
    assert mod.PREREGISTRATION["baseline_arm"] == "ranker_all"
    assert len(mod.DEFAULT_SEEDS) >= 3
    assert len(set(mod.DEFAULT_SEEDS)) == len(mod.DEFAULT_SEEDS)

    # Attempting to pass a non-zero primary alpha must raise ValueError.
    from eml import decoder as D, rankers as R

    A = AllTrees.build(4)
    RI = D.RowIndex(A)
    model = D.Decoder(d=16, layers=1).eval()
    ranker = R.Ranker(R.TreeEncoder(16, width=32), 16).eval()
    cls4 = np.nonzero(A.class_min == 4)[0][:2]
    with pytest.raises(ValueError, match="Pre-registered alpha must be 0.0"):
        mod.evaluate_decoder_and_rerank(
            model, ranker, A, RI, cls4, max_n=4, budget=10, alpha_primary=1.0
        )


def test_disjoint_fresh_splits_and_reproducibility():
    mod = _load_eval_module()
    A = AllTrees.build(5)
    prior = mod.reconstruct_prior_excluded_classes(
        A, target_size=5, train_max=4, prior_test=25, prior_pool=50, prior_seed=9
    )
    assert len(prior["prior_test"]) == 25
    assert len(prior["prior_pool"]) == 50
    assert len(set(prior["prior_test"]) & set(prior["prior_pool"])) == 0

    seeds = (101, 202, 303)
    splits_a = mod.draw_disjoint_test_seeds(A, target_size=5, seeds=seeds, n_per_seed=20, excluded_classes=prior["excluded"])
    splits_b = mod.draw_disjoint_test_seeds(A, target_size=5, seeds=seeds, n_per_seed=20, excluded_classes=prior["excluded"])

    # Exact reproducibility across repeated draws
    for s in seeds:
        np.testing.assert_array_equal(splits_a[s], splits_b[s])

    # Strict disjointness verification (vs prior excluded and pairwise across seeds)
    report = mod.verify_split_disjointness(splits_a, prior["excluded"], A.class_min, target_size=5)
    assert report["all_checks_passed"] is True
    for s in seeds:
        assert report["seeds"][str(s)]["count"] == 20
        assert report["seeds"][str(s)]["overlap_with_excluded"] == 0
        assert report["seeds"][str(s)]["wrong_min_size_count"] == 0
    for ov in report["pairwise_overlaps"].values():
        assert ov == 0

    # Injecting an overlap must fail verification loudly
    bad_splits = {101: splits_a[101], 202: splits_a[202].copy(), 303: splits_a[303]}
    bad_splits[202][0] = splits_a[101][0]
    with pytest.raises(AssertionError, match="overlap"):
        mod.verify_split_disjointness(bad_splits, prior["excluded"], A.class_min, target_size=5)


def test_streaming_ranker_all_matches_full_ranker_all_and_end_to_end():
    mod = _load_eval_module()
    from eml import decoder as D, rankers as R
    from experiments import exp9_scale

    A = AllTrees.build(5)
    RI = D.RowIndex(A)
    torch.manual_seed(7)
    ranker = R.Ranker(R.TreeEncoder(16, width=32), 16).eval()
    decoder = D.Decoder(d=16, layers=1).eval()

    prior = mod.reconstruct_prior_excluded_classes(
        A, target_size=5, train_max=4, prior_test=10, prior_pool=10, prior_seed=9
    )
    splits = mod.draw_disjoint_test_seeds(A, target_size=5, seeds=(101, 202, 303), n_per_seed=6, excluded_classes=prior["excluded"])

    # Verify streaming ranker_all matches exp9_scale.ranker_all bit-for-bit on ranks
    dev = torch.device("cpu")
    budget = 100
    streaming = mod.evaluate_ranker_all_streaming(ranker, A, splits, max_n=5, budget=budget, dev=dev, chunk=256)
    H_full = exp9_scale.ranker_vectors(ranker, A, 5, dev)

    for s, cls_arr in splits.items():
        _, first_rows = mod.collect_target_members(A, cls_arr)
        feats = R.target_features(A.vals[first_rows])
        expected_ranks = exp9_scale.ranker_all(ranker, H_full, A, cls_arr, feats, budget, dev)
        assert streaming["per_seed"][s]["ranks"] == expected_ranks
        assert streaming["per_seed"][s]["query_only_seconds"] >= 0.0
        assert streaming["per_seed"][s]["streaming_amortized_seconds"] >= streaming["per_seed"][s]["query_only_seconds"]

    # Verify decoder + alpha=0 evaluation produces reproducible ranks and positive wall-clock metrics
    ev1 = mod.evaluate_decoder_and_rerank(decoder, ranker, A, RI, splits[101], max_n=5, budget=40, chunk=3, dev=dev)
    ev2 = mod.evaluate_decoder_and_rerank(decoder, ranker, A, RI, splits[101], max_n=5, budget=40, chunk=3, dev=dev)
    assert ev1["ranks"] == ev2["ranks"]
    assert ev1["timing"]["gen_seconds"] > 0.0
    assert ev1["timing"]["rerank_alpha0_seconds"] > 0.0
    assert ev1["timing"]["candidates_generated_total"] > 0

    summ = mod.summarize_ranks(ev1["ranks"]["rerank_alpha0"], budget=40, baseline_ranks=streaming["per_seed"][101]["ranks"])
    assert summ["n"] == 6
    assert "p90" in summ and "median" in summ and "mean" in summ
    wlt = summ["vs_baseline"]
    assert wlt["wins"] + wlt["losses"] + wlt["ties"] == 6
