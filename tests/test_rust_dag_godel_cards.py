"""End-to-end verification of the DAG-optimized Rust Gödel Cards engine,
Python <-> Rust parity, and all core audit fixes."""
from __future__ import annotations

from pathlib import Path
import random
import sys
import tempfile

import numpy as np
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
RUST_DIR = REPO_ROOT / "eml-core-rs"
if str(RUST_DIR) not in sys.path:
    sys.path.insert(0, str(RUST_DIR))

import eml_core_rs as rs
from eml import canonical, compact, exact_eval, godel, macros
from eml.cluster import EquivalenceClass, cluster_trees
from eml.enumerate import enumerate_trees
from eml.funclib import WIDE_PROBES
from eml.keys import value_keys as py_value_keys
from eml.lawlib import LawLibrary
from eml.numeric import eval_tree
from eml.registry import Registry
from eml.signature import signature
from eml.tree import EML, Leaf, depth, internal_count, node_count, one, var


def test_splitmix64_value_keys_parity_and_no_sign_collision():
    rng = np.random.default_rng(12345)
    vals = rng.normal(size=(2048, 8)) + 1j * rng.normal(size=(2048, 8))
    for bits, tiny in [(36, 1e-10), (40, 1e-12)]:
        rk = rs.value_keys(vals, bits=bits, tiny=tiny)
        pk = py_value_keys(vals, bits=bits, tiny=tiny)
        assert np.array_equal(rk, pk)

    # Opposite-sign functions and real constants must NEVER collide (audit R1)
    f = vals[:32]
    stacked = np.vstack([f, -f, f.conj()])
    keys = rs.value_keys(stacked, bits=36, tiny=1e-10)
    assert len(set(keys.tolist())) == len(stacked)

    c_pos_neg = np.array([[2.0 + 0j] * 8, [-2.0 + 0j] * 8], dtype=np.complex128)
    ck = rs.value_keys(c_pos_neg, bits=36, tiny=1e-10)
    assert ck[0] != ck[1]


def test_join_multi_probe_thread_determinism_and_sign_retention():
    z = WIDE_PROBES[None, :]
    a = np.vstack([z, z + 1j * np.pi, np.zeros_like(z), np.full_like(z, 705.0)])
    b = np.ones((4, len(WIDE_PROBES)), dtype=np.complex128)
    v_dedup, _, _, h_dedup = rs.join_multi_probe(a[:2], b[:1], threads=1, dedup=True)
    assert len(h_dedup) == 2  # both +exp(z) and -exp(z) survive!

    for dedup in (False, True):
        ref_v, ref_l, ref_r, ref_h = rs.join_multi_probe(
            a, b, max_out=5, threads=1, dedup=dedup
        )
        for t in (2, 4, 8):
            v, l, r, h = rs.join_multi_probe(a, b, max_out=5, threads=t, dedup=dedup)
            assert np.array_equal(h, ref_h)
            assert np.array_equal(l, ref_l)
            assert np.array_equal(r, ref_r)
            assert np.allclose(v, ref_v)


def test_rust_cut_exact_eval_matches_gate0():
    px = np.array([-1.0 + 0j, 0.5 + 0j, 0.37 + 0.81j], dtype=np.complex128)
    # L(x) at x = -1 must be -pi*i with k = -1 (audit R3)
    l_x = EML(one(), EML(EML(one(), var("x")), one()))
    vals, k, bad, amb = rs.eval_tree_exact_bytes(canonical.serialize(l_x), px)
    assert not bad[0] and not amb[0]
    assert k[0] == -1
    assert np.isclose(vals[0], -1j * np.pi, atol=1e-12)

    # Certified compact constants: -pi*i, -i, i, pi
    p0 = np.array([0.0 + 0j], dtype=np.complex128)
    for tree, target, expected_k in [
        (compact.neg_pi_i_tree(), -1j * np.pi, -1),
        (compact.neg_i_tree(), -1j, 99),
        (compact.i_compact_tree(), 1j, 99),
        (compact.pi_compact_tree(), np.pi + 0j, 99),
    ]:
        v, tk, tbad, tamb = rs.eval_tree_exact_bytes(canonical.serialize(tree), p0)
        assert not tbad[0] and not tamb[0]
        assert tk[0] == expected_k
        assert np.isclose(v[0], target, atol=1e-11)


def test_dual_godel_codecs_python_rust_parity_and_dag_compression():
    # Small sanity checks
    cases = [
        (Leaf(0), 0),
        (Leaf(1), 1),
        (EML(Leaf(0), Leaf(0)), 2),
        (Leaf(7), 28),
        (EML(Leaf(1), Leaf(0)), 46),
    ]
    for tree, expected_tree_id in cases:
        tb = canonical.serialize(tree)
        assert godel.godel_encode(tree) == expected_tree_id
        assert rs.tree_godel_encode_bytes(tb) == expected_tree_id
        assert rs.tree_godel_decode_bytes(expected_tree_id) == tb

        py_dag_id = godel.dag_godel_encode(tree)
        rs_dag_id, _ = rs.dag_godel_encode_bytes(tb)
        assert py_dag_id == rs_dag_id
        assert canonical.serialize(godel.dag_godel_decode(py_dag_id)) == tb
        assert rs.dag_godel_decode_bytes(rs_dag_id) == tb

    # Random trees including macro Leaf(8) ('i')
    rng = random.Random(2026)
    pool = [Leaf(0), Leaf(1), Leaf(2), Leaf(3), Leaf(8)]
    for _ in range(120):
        a = rng.choice(pool)
        b = rng.choice(pool)
        t = EML(a, b)
        pool.append(t)
        tb = canonical.serialize(t)
        exp_tb = canonical.serialize(macros.expand(t))

        py_dg = godel.dag_godel_encode(t)
        rs_dg, dsz = rs.dag_godel_encode_bytes(tb)
        assert py_dg == rs_dg
        assert dsz == godel.dag_size_of_tree(t)
        assert rs.dag_godel_decode_bytes(rs_dg) == exp_tb
        assert canonical.serialize(godel.dag_godel_decode(py_dg)) == exp_tb

    # Compact i (33 tree internals -> 24 DAG gates; 79,400 bits -> 193 bits)
    # Compact pi (48 tree internals -> 28 DAG gates; 1,270,375 bits -> 233 bits)
    for tree, tree_int, dag_gates, dag_bits, tree_bits in [
        (compact.i_compact_tree(), 33, 24, 193, 79_400),
        (compact.pi_compact_tree(), 48, 28, 233, 1_270_375),
    ]:
        assert internal_count(tree) == tree_int
        tb = canonical.serialize(tree)
        rs_dg, dsz = rs.dag_godel_encode_bytes(tb)
        py_dg = godel.dag_godel_encode(tree)
        rs_tg = rs.tree_godel_encode_bytes(tb)
        py_tg = godel.godel_encode(tree)

        assert dsz == dag_gates
        assert rs_dg == py_dg
        assert rs_dg.bit_length() == dag_bits
        assert rs_tg == py_tg
        assert rs_tg.bit_length() == tree_bits
        assert rs.dag_godel_decode_bytes(rs_dg) == tb
        assert rs.tree_godel_decode_bytes(rs_tg) == tb


def test_rust_godel_card_deck_mining():
    from eml.signature import PROBES

    px_s = np.array([p["x"] for p in PROBES], dtype=np.complex128)
    py_s = np.array([p["y"] for p in PROBES], dtype=np.complex128)
    cards_s, summary_s = rs.build_godel_cards(4, px_s, py_s, leaves=(0, 1, 2))
    assert summary_s["candidates"] == 3873
    assert summary_s["cards"] == 3238
    assert sum(c.class_size for c in cards_s) + summary_s["bad"] + summary_s["ambiguous"] == 3873

    py = np.roll(WIDE_PROBES, 3)
    cards, summary = rs.build_godel_cards(4, WIDE_PROBES, py, leaves=(0, 1, 2))
    assert summary["candidates"] == 3873
    assert summary["cards"] == 3482
    assert sum(c.class_size for c in cards) + summary["bad"] + summary["ambiguous"] == 3873
    # Card 0 is Leaf(0) == '1' with Gödel ID 0
    assert cards[0].canonical_tree_bytes == b"\x00"
    assert cards[0].dag_godel_id == 0
    assert cards[0].tree_godel_id == 0


def test_registry_382k_digit_pi_macro_consistency_ordering_and_batch_mint():
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "test_reg.db"
        with Registry(db) as reg:
            # Mint macro Leaf(8) ('i') and 382,421-digit pi_compact_tree (audit C1 & C3)
            i_macro = Leaf(8)
            pi_tree = compact.pi_compact_tree()
            sig_i = signature(i_macro)
            sig_pi = signature(pi_tree)
            assert sig_i is not None and sig_pi is not None

            tok_i = reg.mint(EquivalenceClass(sig_i, [i_macro]), "i", "test")
            tok_pi = reg.mint(EquivalenceClass(sig_pi, [pi_tree]), "pi", "test")
            assert tok_i.token_id.bit_length() == 79_400
            assert tok_pi.token_id.bit_length() == 1_270_375

            # Both macro form and expanded form resolve cleanly
            assert reg.lookup_by_tree(Leaf(8)).token_id == tok_i.token_id
            assert reg.lookup_by_tree(compact.i_compact_tree()).token_id == tok_i.token_id

            # Batch minting + numeric all_tokens() ordering (audit C4)
            t1 = Leaf(0)          # id 0
            t2 = Leaf(1)          # id 1
            t3 = EML(t2, t1)      # id 46
            t4 = Leaf(3)          # id 6 ('z')
            batch_items = [
                (EquivalenceClass(signature(t), [t]), name, "batch")
                for t, name in [(t3, "exp_x"), (t1, "one"), (t4, "z"), (t2, "x")]
            ]
            reg.mint_many(batch_items)

            ordered_ids = [tok.token_id for tok in reg.all_tokens()]
            assert ordered_ids == sorted(ordered_ids)
            st = reg.stats()
            assert st["total"] == 6
            assert st["max_token_id"] == tok_pi.token_id


def test_leaf_z_and_i_entrypoints_and_deep_iterative_spine():
    # Leaf(3) ('z') and Leaf(8) ('i') across numeric, signature, LawLibrary
    tz = EML(Leaf(3), Leaf(0))
    ti = EML(Leaf(8), Leaf(0))
    assert np.isclose(eval_tree(tz, {"z": 0.5 + 0j}), np.exp(0.5))
    assert np.isclose(eval_tree(ti, {}), np.exp(1j))
    assert signature(tz) is not None
    assert signature(ti) is not None
    lib_z = LawLibrary.build(1, leaves=("1", "z"))
    assert len(lib_z) == 6

    # Iterative depth-2,000 spine must not hit RecursionError (audit C8)
    spine: Leaf | EML = Leaf(1)
    for _ in range(2000):
        spine = EML(Leaf(0), spine)
    assert depth(spine) == 2000
    assert node_count(spine) == 4001
    raw = canonical.serialize(spine)
    assert canonical.deserialize(raw) == spine
    dg = godel.dag_godel_encode(spine)
    assert godel.dag_godel_decode(dg) == spine

    # Fast bucketed Exp 2 enumeration: exact 3,873 trees -> 3,540 classes (279 excluded)
    trees = list(enumerate_trees(4, (0, 1, 2), max_internals=4))
    assert len(trees) == 3873
    classes, excluded = cluster_trees(trees)
    assert len(classes) == 3540
    assert excluded == 279
