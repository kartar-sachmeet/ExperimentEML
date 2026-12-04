"""Validation checks for Experiment 3: canonical bytes, Gödel encoding,
SQLite registry, persistence, idempotency, cross-run stability."""
from __future__ import annotations

import random
import tempfile
from pathlib import Path

import pytest

from eml.canonical import canonical_of_cluster, deserialize, serialize
from eml.cluster import EquivalenceClass, cluster_trees
from eml.enumerate import enumerate_trees
from eml.godel import godel_decode, godel_encode, pair, unpair
from eml.identities import (
    EXP_X, E_CONST, EXP_EXP_X, ZERO, LN_X, EXP_X_MINUS_1, LN_EXP_X,
)
from eml.reference import REFERENCE_SIGNATURES, identify
from eml.registry import Registry
from eml.tree import EML, LEAF_IDS, Leaf, depth, node_count
from experiments.exp2_depth4_sweep import run as exp2_run
from experiments.exp3_build_registry import build as exp3_build, SOURCE_EXPERIMENT


LEAVES_3 = [LEAF_IDS["1"], LEAF_IDS["x"], LEAF_IDS["y"]]
ALL_IDENTITIES = (EXP_X, E_CONST, EXP_EXP_X, ZERO, LN_X, EXP_X_MINUS_1, LN_EXP_X)


# ---- Check 1 — canonical serialization -------------------------------------

def test_serialize_is_deterministic() -> None:
    for t in ALL_IDENTITIES:
        first = serialize(t)
        for _ in range(100):
            assert serialize(t) == first


def test_serialize_identifies_structure() -> None:
    for a in ALL_IDENTITIES:
        for b in ALL_IDENTITIES:
            same = (a == b)
            assert (serialize(a) == serialize(b)) == same


def test_deserialize_round_trip_identities() -> None:
    for t in ALL_IDENTITIES:
        assert deserialize(serialize(t)) == t


def test_deserialize_round_trip_random_50() -> None:
    rng = random.Random(0xC0FFEE)
    pool = list(enumerate_trees(3, LEAVES_3))
    sample = rng.sample(pool, 50)
    for t in sample:
        assert deserialize(serialize(t)) == t


def test_canonical_of_cluster_byte_deterministic() -> None:
    members = [EML(Leaf(0), Leaf(1)), EML(Leaf(1), Leaf(0)), Leaf(0), Leaf(1)]
    assert canonical_of_cluster(members) == Leaf(0)
    # tied at node_count=1 → smaller serialized byte wins (0 < 1)
    members2 = [Leaf(2), Leaf(5)]
    assert canonical_of_cluster(members2) == Leaf(2)


# ---- Check 2 — Gödel encoding ---------------------------------------------

def test_pair_unpair_inverses() -> None:
    for a in range(8):
        for b in range(8):
            assert unpair(pair(a, b)) == (a, b)


def test_godel_sanity_values() -> None:
    assert godel_encode(Leaf(0)) == 0
    assert godel_encode(Leaf(1)) == 1
    assert godel_encode(Leaf(7)) == 28
    assert godel_encode(EML(Leaf(0), Leaf(0))) == 2


def test_godel_round_trip_all_canonical() -> None:
    # 3,540 canonical trees, courtesy Experiment 2
    res = exp2_run()
    canonicals = [c.canonical for c in res["classes"]]
    ids: set[int] = set()
    for c in canonicals:
        n = godel_encode(c)
        assert godel_decode(n) == c, f"round-trip failed for godel={n}"
        ids.add(n)
    assert len(ids) == len(canonicals), "Gödel collision among canonical trees"


def test_godel_fits_in_int64() -> None:
    res = exp2_run()
    max_id = max(godel_encode(c.canonical) for c in res["classes"])
    assert max_id < 2 ** 63


# ---- Check 3 — registry content-addressability ----------------------------

@pytest.fixture(scope="module")
def built_registry(tmp_path_factory):
    db = tmp_path_factory.mktemp("reg") / "registry.db"
    out = exp3_build(db_path=db)
    return db, out


def test_registry_round_trip_all_keys(built_registry) -> None:
    db, out = built_registry
    with Registry(db) as reg:
        for tok in out["tokens"]:
            assert reg.get(tok.token_id).canonical_tree == tok.canonical_tree
            assert reg.lookup_by_tree(tok.canonical_tree).token_id == tok.token_id
            assert reg.lookup_by_signature(tok.signature).token_id == tok.token_id
            if tok.name is not None:
                assert reg.lookup_by_name(tok.name).token_id == tok.token_id


# ---- Check 4 — persistence (close & reopen) -------------------------------

def test_persistence_close_and_reopen(built_registry) -> None:
    db, out = built_registry
    expected = {t.token_id: t for t in out["tokens"]}

    reg = Registry(db)
    try:
        loaded = list(reg.all_tokens())
    finally:
        reg.close()

    assert len(loaded) == len(expected)
    for t in loaded:
        e = expected[t.token_id]
        assert t.canonical_tree == e.canonical_tree
        assert t.signature == e.signature
        assert t.name == e.name
        assert t.depth == e.depth
        assert t.node_count == e.node_count


# ---- Check 5 — mint idempotency -------------------------------------------

def test_mint_idempotency(tmp_path) -> None:
    db = tmp_path / "registry.db"
    out1 = exp3_build(db_path=db)
    n1 = out1["stats"]["total"]
    ids1 = sorted(t.token_id for t in out1["tokens"])

    out2 = exp3_build(db_path=db)  # second run, same db
    n2 = out2["stats"]["total"]
    ids2 = sorted(t.token_id for t in out2["tokens"])

    assert n1 == n2
    assert ids1 == ids2


# ---- Check 6 — cross-run stability -----------------------------------------

def test_cross_run_named_token_ids_stable(tmp_path) -> None:
    db_a = tmp_path / "a.db"
    db_b = tmp_path / "b.db"
    out_a = exp3_build(db_path=db_a)
    out_b = exp3_build(db_path=db_b)
    named_a = {t.name: t.token_id for t in out_a["tokens"] if t.name}
    named_b = {t.name: t.token_id for t in out_b["tokens"] if t.name}
    assert named_a == named_b


# ---- Check 7 — named tokens sanity ----------------------------------------

EXPECTED_NAMES = {
    "1", "x", "y", "e", "exp(x)", "exp(y)",
    "exp(exp(x))", "exp(x)-1", "0", "ln(x)", "ln(y)",
}
UNREACHABLE_NAMES = {"-x", "x+y", "x*y"}


def test_named_tokens_present_and_unreachable_absent(built_registry) -> None:
    db, _ = built_registry
    with Registry(db) as reg:
        for n in EXPECTED_NAMES:
            tok = reg.lookup_by_name(n)
            assert tok is not None, f"missing named token: {n}"
        for n in UNREACHABLE_NAMES:
            assert reg.lookup_by_name(n) is None
