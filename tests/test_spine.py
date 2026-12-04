"""Exp 7: constant library, exhaustive x-function library, spine search."""
from __future__ import annotations

import mpmath as mp
import numpy as np
import pytest

from eml import compact
from eml.constants import log_template
from eml.constlib import ConstLibrary
from eml.domain import classify
from eml.funclib import WIDE_PROBES, FuncLibrary, target_signature
from eml.inverse_search import raw_sig_of_tree
from eml.mitm import Library
from eml.signature import PROBES
from eml.spine import Libraries, cuts_are_targets, dense_ok, spine_search
from eml.strict_verify import _eval, strict_verify
from eml.tree import EML, internal_count, one, var

x = var("x")


@pytest.fixture(scope="module")
def clib() -> ConstLibrary:
    return ConstLibrary.build(10)


def _min_internals(lib: ConstLibrary, value: complex):
    hit = np.nonzero(np.abs(lib.vals - value) < 1e-9)[0]
    return int(lib.internals[hit].min()) if len(hit) else None


def test_constant_minimal_sizes(clib):
    assert _min_internals(clib, np.e) == 1
    assert _min_internals(clib, 0) == 3
    assert _min_internals(clib, -1) == 8
    assert _min_internals(clib, 2) == 9
    assert _min_internals(clib, 1 / np.e) == 9
    assert _min_internals(clib, 0.5) is None          # needs 15


def test_near_coincident_constants_stay_apart():
    """-log 2 must not be folded into the 9-internal impostor -0.69314717623."""
    from eml.keys import value_keys
    k = value_keys(np.array([-0.6931471805599453, -0.6931471762348788,
                             np.e - np.exp(np.e), np.exp(np.e) - np.e]))
    assert len(set(k.tolist())) == 4
    lib = ConstLibrary.build(15)
    assert lib.min_internals(lambda: -mp.log(2))[0] == 14
    assert lib.min_internals(lambda: mp.mpf(1) / 2)[0] == 15


def test_constant_trees_match_values(clib):
    rng = np.random.default_rng(0)
    for i in rng.choice(len(clib), 200, replace=False):
        with mp.workdps(50):
            v = complex(_eval(clib.tree(int(i)), {}))
        assert internal_count(clib.tree(int(i))) == clib.internals[i]
        assert abs(v - clib.vals[i]) <= 1e-6 * (1 + abs(v))


def test_funclib_minimal_sizes_and_trees():
    lib = FuncLibrary.build(5)
    # 402, not 400: e - e^e and e^e - e are distinct (an FNV fold merged them).
    assert lib.level_sizes[:5] == [2, 4, 16, 80, 402]
    i = lib.find(target_signature(lambda z: z - 1))
    assert i is not None and lib.internals[i] == 5
    assert lib.find(target_signature(lambda z: 1 / z)) is None   # needs 8
    for i in (5, 50, 500, len(lib) - 1):
        got = [complex(_eval(lib.tree(i), {"x": mp.mpc(z.real, z.imag)})) for z in WIDE_PROBES]
        assert np.allclose(got, lib.vals[i], rtol=1e-9, atol=1e-9)


def _tiny_libraries(clib) -> Libraries:
    """Leaves and the depth-<=2 x-trees as both function library and siblings."""
    trees = [one(), x]
    for _ in range(2):
        trees = list({repr(t): t for t in trees + [EML(a, b) for a in trees for b in trees]}.values())
    trees = [t for t in trees + [log_template(x)] if raw_sig_of_tree(t) is not None]
    sigs = np.array([raw_sig_of_tree(t) for t in trees])
    cost = np.array([internal_count(t) for t in trees])
    flib = Library(sigs, cost, trees, 0)
    keep = cost <= 3
    return Libraries(flib, clib, [t for t, k in zip(trees, keep) if k], sigs[keep], cost[keep])


def _sig(fn):
    with mp.workdps(30):
        return np.array([complex(fn(mp.mpc(p["x"]), mp.mpc(p["y"]))) for p in PROBES])


def test_spine_finds_known_minima(clib):
    libs = _tiny_libraries(clib)
    fn = lambda a, b: a - 1
    r = spine_search(libs, _sig(fn), fn, cmax=4)
    assert r.internals == 5 and strict_verify(r.tree, fn).ok
    fn = lambda a, b: a + 1          # eml(log x, 1/e): 3 + 1 + 9 internals
    r = spine_search(libs, _sig(fn), fn, cmax=4)
    assert r.internals == 13 and classify(r.tree).is_global


def test_principal_log_grade():
    fn = lambda a, b: mp.log(a)
    cut = (lambda a, b: a,)
    exact = compact.ln_tree(x)
    assert cuts_are_targets(exact, classify(exact), cut) and dense_ok(exact, fn)
    template = log_template(x)          # off by 2*pi*i on the negative real axis
    assert not cuts_are_targets(template, classify(template), cut)


def test_table_crowded_window_is_exhaustive():
    """A match hidden behind more than ``cap`` near-equal rows is still found."""
    from eml.spine import Table
    rng = np.random.default_rng(3)
    crowd = 1 + 1e-9 * rng.standard_normal((500, 3))      # all within tol of 1
    target = np.array([[1.0, 1.0 + 1e-12, 1.0]])
    values = np.vstack([crowd, target, rng.uniform(-5, 5, (1000, 3))]).astype(complex)
    table = Table(values, np.arange(len(values)), cap=16)
    qi, rows, _ = table.lookup(np.array([[1.0, 1.0, 1.0]], dtype=complex))
    assert 500 in rows.tolist() and table.overflows == 0
    # unit-modulus constants share Re Log = 0; the mixed key spreads them out
    circle = np.exp(1j * np.linspace(0.1, 3.0, 2000))[:, None]
    t = Table(np.log(circle), np.zeros(2000, int), cap=16)
    qi, rows, _ = t.lookup(np.log(circle[[1234]]))
    assert rows.tolist() == [1234]
