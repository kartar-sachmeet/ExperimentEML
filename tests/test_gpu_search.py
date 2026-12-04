import cmath
from pathlib import Path
import pytest
import torch
from eml.inverse_search import invert_left, invert_right, round_key
from eml.gpu_search import (
    to_tensor, invert_left_batch, invert_right_batch, finite_mask, hash_keys,
)

A = [(complex(0.4, 0.9),)*7, (complex(1.1, -0.2),)*7]          # 2 atoms
T = [(complex(0.7, 0.3),)*7, (complex(-0.5, 1.2),)*7, (complex(2.0,0.1),)*7]  # 3 targets

def test_invert_left_batch_matches_scalar():
    at, tt = to_tensor(A), to_tensor(T)
    got = invert_left_batch(at, tt)            # [3,2,7]
    for i, t in enumerate(T):
        for j, a in enumerate(A):
            ref = invert_left(a, t)             # scalar reference (may be None)
            row = got[i, j]
            if ref is None:
                assert not bool(finite_mask(row)), (i, j)
            else:
                for k in range(7):
                    assert abs(complex(row[k]) - ref[k]) < 1e-9, (i, j, k)

def test_hash_keys_match_round_key():
    tt = to_tensor(T)                          # [3,7]
    keys = hash_keys(tt)
    for i, t in enumerate(T):
        assert keys[i] == round_key(t)

from eml.registry import Registry
from eml.tree import EML, Leaf, pretty
from eml.gpu_search import load_atoms, load_oracle, BackRef, reassemble

DB = "registry.db"
_NEED_DB = pytest.mark.skipif(not Path(DB).exists(), reason="registry.db (275 MiB) not shipped in git")


@_NEED_DB
def test_load_atoms_and_oracle():
    with Registry(DB) as reg:
        atoms = load_atoms(reg)
        oracle = load_oracle(reg)
    assert atoms.tensor.shape == (len(atoms.trees), 7)
    assert len(atoms.trees) == len(atoms.depths)
    assert len(oracle) > 200000

def test_reassemble_walks_parent_chain():
    # atoms.trees[0] = x ; node 1 attaches as: x is LEFT child of root, node 1 is right child.
    class A:
        trees = [Leaf(1)]            # atom 0 = x
    backrefs = [BackRef(parent=None, atom_index=None, direction=None),   # node 0 = root
                BackRef(parent=0, atom_index=0, direction="L")]          # node 1
    # node 1 resolved to the constant 1 -> root tree = EML(x, 1) = eml(x, 1)
    tree = reassemble(1, backrefs, A, Leaf(0))
    assert pretty(tree) == "eml(x, 1)"

def test_reassemble_right_direction():
    class A:
        trees = [Leaf(1)]            # atom 0 = x
    backrefs = [BackRef(parent=None, atom_index=None, direction=None),
                BackRef(parent=0, atom_index=0, direction="R")]          # x is RIGHT child
    tree = reassemble(1, backrefs, A, Leaf(0))   # node 1 resolved to 1 (the LEFT child)
    assert pretty(tree) == "eml(1, x)"

from eml.inverse_search import raw_sig_of_callable
from eml.gpu_search import frontier_search, Guards
from eml.tree import depth as tree_depth

def _atoms_oracle():
    with Registry(DB) as reg:
        return load_atoms(reg), load_oracle(reg)

@_NEED_DB
def test_gate1_gpu_finds_x_minus_1_depth_4():
    atoms, oracle = _atoms_oracle()
    target = raw_sig_of_callable(lambda e: e["x"] - 1)
    r = frontier_search(target, atoms, oracle, max_depth=4)
    assert r.found and r.verified
    assert r.depth == 4
    assert tree_depth(r.tree) == 4

@_NEED_DB
def test_gpu_rejects_non_finite_xplus1_bounded():
    # x+1 is provably NOT constructible at depth<=6 (Exp 4 exhaustive). The
    # engine must NOT report a verified find; bounded guards keep the laptop safe.
    atoms, oracle = _atoms_oracle()
    target = raw_sig_of_callable(lambda e: e["x"] + 1)
    g = Guards(max_frontier_rows=50_000, max_host_ram_mb=3000, wall_clock_s=90)
    r = frontier_search(target, atoms, oracle, max_depth=5, guards=g)
    assert not (r.found and r.verified)
    for rej in r.rejections:
        assert rej["reason"].startswith("non-finite") or rej["reason"].startswith("off-target")

@_NEED_DB
def test_driver_run_one_x_minus_1():
    from experiments.exp5_gpu_search import run_one
    from eml.gpu_search import Guards
    with Registry(DB) as reg:
        out = run_one(reg, "x_minus_1", lambda e: e["x"] - 1, max_depth=4, guards=Guards())
    assert out["found"] and out["verified"] and out["depth"] == 4
    assert out["tree"] is not None
    assert "wall_clock_s" in out["stats"] and "peak_host_ram_mb" in out["stats"]
