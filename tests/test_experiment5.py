import tempfile
from pathlib import Path
import pytest

from eml.cluster import EquivalenceClass
from eml.numeric import eval_tree
from eml.signature import PROBES, ROUND_DIGITS
from eml.tree import EML, Leaf
from eml.inverse_search import invert_left, invert_right, raw_sig_of_tree, round_key


def test_invert_left_recovers_right_child():
    # T = eml(x, 1) = exp(x) - ln(1) = exp(x).  Fix a=x, required b must be 1.
    a, b = Leaf(1), Leaf(0)          # x, 1
    T = EML(a, b)
    s_a, s_b, s_T = raw_sig_of_tree(a), raw_sig_of_tree(b), raw_sig_of_tree(T)
    got = invert_left(s_a, s_T)
    assert round_key(got) == round_key(s_b)


def test_invert_right_recovers_left_child():
    a, b = Leaf(1), Leaf(0)
    T = EML(a, b)
    s_a, s_b, s_T = raw_sig_of_tree(a), raw_sig_of_tree(b), raw_sig_of_tree(T)
    got = invert_right(s_b, s_T)
    assert round_key(got) == round_key(s_a)


from eml.inverse_search import Solver, build_atoms, build_oracle, verify_construction
from eml.registry import Registry
from eml.tree import EML, Leaf, depth as tree_depth

DB = "registry.db"
_NEED_DB = pytest.mark.skipif(not Path(DB).exists(), reason="registry.db (275 MiB) not shipped in git")


@_NEED_DB
def test_solver_finds_exp_x_at_depth_1():
    with Registry(DB) as reg:
        atoms = build_atoms(reg)
        oracle = build_oracle(reg)
    s = Solver(atoms, oracle)
    from eml.inverse_search import raw_sig_of_tree
    target = raw_sig_of_tree(EML(Leaf(1), Leaf(0)))   # exp(x)
    found = s.solve(target, budget=1)
    assert found is not None
    assert tree_depth(found.tree) <= 1
    ok, err = verify_construction(found.tree, target)
    assert ok, f"verification failed, err={err}"


@_NEED_DB
def test_gate1_rediscovers_x_minus_1_at_depth_4():
    from eml.inverse_search import raw_sig_of_callable
    with Registry(DB) as reg:
        atoms = build_atoms(reg)
        oracle = build_oracle(reg)
    s = Solver(atoms, oracle)
    target = raw_sig_of_callable(lambda e: e["x"] - 1)
    assert s.solve(target, budget=3) is None
    found = s.solve(target, budget=4)
    assert found is not None
    assert tree_depth(found.tree) == 4
    ok, err = verify_construction(found.tree, target)
    assert ok, f"verification failed err={err}"


def test_set_name_updates_existing_token():
    with tempfile.TemporaryDirectory() as td:
        db = Path(td) / "n.db"
        with Registry(db) as reg:
            cls = EquivalenceClass(signature=((1.0, 0.0),) * 7, members=[Leaf(0)])
            tok = reg.mint(cls, name=None, source_experiment="t")
            assert tok.name is None
            reg.set_name(tok.token_id, "one")
            assert reg.get(tok.token_id).name == "one"


import shutil


@_NEED_DB
def test_driver_mints_only_reference_matches(tmp_path):
    from experiments.exp5_inverse_search import run_target
    db = tmp_path / "reg.db"
    shutil.copy("registry.db", db)
    with Registry(db) as reg:
        before = reg.stats()["total"]
        atoms, oracle = build_atoms(reg), build_oracle(reg)
        s = Solver(atoms, oracle)
        res = run_target(reg, s, name="x_minus_1", fn=lambda e: e["x"] - 1, max_depth=6)
        after = reg.stats()["total"]
    assert res["found"] is True
    assert res["depth"] == 4
    assert after - before == res["newly_minted"]
