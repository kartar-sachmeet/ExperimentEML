"""Experiment 4 checks: memoization correctness, speedup, idempotency,
int64 invariant, and registry preservation across re-runs.

Phase-5 and phase-6 rediscovery assertions live in the driver's report,
not here — they're too slow for the default pytest suite.
"""
from __future__ import annotations

import tempfile
import time
from pathlib import Path

from eml.canonical import serialize
from eml.cluster import cluster_trees
from eml.enumerate import enumerate_trees
from eml.enumerate_memo import enumerate_memoized
from eml.registry import Registry
from eml.tree import EML, Leaf, Node, depth as tree_depth


LEAVES = [0, 1, 2]  # 1, x, y
DEPTH4_MAX_INTERNALS = 4


def _has_var(node: Node) -> bool:
    if isinstance(node, Leaf):
        return node.id in (1, 2, 3)
    return _has_var(node.left) or _has_var(node.right)


# ----- Check 1: memoized == Exp 2 canonical set at depth 4 -----------------

def test_memo_matches_exp2_canonicals_at_depth4():
    classes_memo, _ = enumerate_memoized(4, LEAVES, max_internals=DEPTH4_MAX_INTERNALS)
    trees = list(enumerate_trees(4, LEAVES, max_internals=DEPTH4_MAX_INTERNALS))
    classes_exp2, _ = cluster_trees(trees)

    memo_canon = sorted(serialize(c.canonical) for c in classes_memo)
    exp2_canon = sorted(serialize(c.canonical) for c in classes_exp2)
    assert memo_canon == exp2_canon


# ----- Pruning rule 1: exp-unsafe left-child skip is exact -----------------

def test_exp_unsafe_left_pruning_preserves_class_set():
    """Skipping exp-unsafe canonicals as left children loses no real class:
    every composite it skips would evaluate to None (exp overflow) anyway."""
    base, _ = enumerate_memoized(4, LEAVES, max_internals=DEPTH4_MAX_INTERNALS)
    pruned, stats = enumerate_memoized(
        4, LEAVES, max_internals=DEPTH4_MAX_INTERNALS, prune_exp_unsafe_left=True
    )
    base_set = sorted(serialize(c.canonical) for c in base)
    pruned_set = sorted(serialize(c.canonical) for c in pruned)
    assert pruned_set == base_set
    assert stats["exp_unsafe_left_skipped"] > 0


# ----- Pruning rule 2: max_const_depth truncates constant towers -----------

def test_max_const_depth_drops_only_deep_constants():
    full, _ = enumerate_memoized(4, LEAVES, max_internals=DEPTH4_MAX_INTERNALS)
    trunc, stats = enumerate_memoized(
        4, LEAVES, max_internals=DEPTH4_MAX_INTERNALS, max_const_depth=1
    )
    # Identity is the signature; canonical *bytes* may differ when a class
    # re-forms via a larger representative after its deep-constant subtree is
    # truncated. The function set, however, never grows.
    full_sigs = {c.signature for c in full}
    trunc_sigs = {c.signature for c in trunc}
    assert trunc_sigs < full_sigs
    assert stats["const_truncated"] > 0
    # Nothing variable-free deeper than the budget survives.
    for c in trunc:
        if not _has_var(c.canonical):
            assert tree_depth(c.canonical) <= 1


# ----- Check 6: speedup + cache hit rates ----------------------------------

def test_memo_is_at_least_10x_faster_than_exp2_at_depth4():
    t0 = time.monotonic()
    trees = list(enumerate_trees(4, LEAVES, max_internals=DEPTH4_MAX_INTERNALS))
    cluster_trees(trees)
    t_exp2 = time.monotonic() - t0

    t0 = time.monotonic()
    enumerate_memoized(4, LEAVES, max_internals=DEPTH4_MAX_INTERNALS)
    t_memo = time.monotonic() - t0

    assert t_exp2 / t_memo >= 10.0, f"speedup {t_exp2/t_memo:.1f}x < 10x"


def test_memo_cache_hit_rates_reach_structural_ceiling():
    """Canonical-only enumeration has a 2/3 theoretical hit rate ceiling.

    Every new EML candidate contributes 1 miss (the fresh node itself) and
    2 hits (its two canonical children, already cached). The spec's >=70%
    target was written without this structural ceiling in mind; we hold to
    >=65% here and document the ceiling in the enumerator.
    """
    _, stats = enumerate_memoized(4, LEAVES, max_internals=DEPTH4_MAX_INTERNALS)
    cb_total = (
        stats["canonical_bytes_cache_hits"] + stats["canonical_bytes_cache_misses"]
    )
    sg_total = (
        stats["signature_cache_hits"] + stats["signature_cache_misses"]
    )
    cb_rate = stats["canonical_bytes_cache_hits"] / cb_total
    sg_rate = stats["signature_cache_hits"] / sg_total
    assert cb_rate >= 0.65, f"canonical_bytes hit rate {cb_rate:.3f} < 0.65"
    assert sg_rate >= 0.65, f"signature hit rate {sg_rate:.3f} < 0.65"


# ----- Check 7: idempotency across reruns ----------------------------------

def test_memo_idempotent_across_runs():
    c1, _ = enumerate_memoized(4, LEAVES, max_internals=DEPTH4_MAX_INTERNALS)
    c2, _ = enumerate_memoized(4, LEAVES, max_internals=DEPTH4_MAX_INTERNALS)
    s1 = sorted(serialize(c.canonical) for c in c1)
    s2 = sorted(serialize(c.canonical) for c in c2)
    assert s1 == s2


# ----- Check 8: large token_id mints and round-trips after TEXT migration ----

def test_mint_supports_large_token_id_after_text_migration(monkeypatch):
    """Post-migration: token_id is TEXT, so ids beyond signed int64 mint and
    round-trip (this is exactly what Exp 5 needs for deep trees)."""
    from eml import registry as reg_mod
    from eml.cluster import EquivalenceClass
    from eml.tree import Leaf

    big = (1 << 70) + 12345  # well beyond int64
    with tempfile.TemporaryDirectory() as td:
        db = Path(td) / "big.db"
        with Registry(db) as reg:
            monkeypatch.setattr(reg_mod, "godel_encode", lambda _t: big)
            cls = EquivalenceClass(signature=((1.0, 0.0),) * 7, members=[Leaf(0)])
            tok = reg.mint(cls, name=None, source_experiment="big_test")
            assert tok.token_id == big
            assert reg.get(big).token_id == big


# ----- Check 2: registry preservation across re-builds ---------------------

def test_registry_preserved_across_rebuilds():
    from experiments.exp3_build_registry import build

    with tempfile.TemporaryDirectory() as td:
        db = Path(td) / "preserve.db"
        build(db_path=db, max_depth=4, max_internals=4, leaf_symbols=("1", "x", "y"))
        with Registry(db) as r1:
            snap1 = {
                t.token_id: (serialize(t.canonical_tree), t.signature, t.name)
                for t in r1.all_tokens()
            }
        build(db_path=db, max_depth=4, max_internals=4, leaf_symbols=("1", "x", "y"))
        with Registry(db) as r2:
            snap2 = {
                t.token_id: (serialize(t.canonical_tree), t.signature, t.name)
                for t in r2.all_tokens()
            }
        assert snap1 == snap2
