"""Independent geometry checks and live replay of the saved discovery run."""
import json
import re

import mpmath as mp
import pytest
import sympy as sp

from experiments import run_gr_qm_identity_discovery as discovery
from experiments.run_gr_qm_identity_discovery import a, lam, q, r, s


@pytest.fixture(scope="module")
def replay():
    return discovery.run()


def test_metric4d_charged():
    g = discovery.geometry()["charged"]
    assert len(g["sections"]) == 6
    assert g["R"] == 4 * lam
    assert sp.factor(g["Ric2"] - 4 * (lam**2 + q**4/r**8)) == 0
    assert sp.factor(g["C2"].subs(r, 2*q*q/s)) == 0
    assert sp.simplify(g["K"].subs({q: 0, lam: 0}) - 12*s*s/r**6) == 0


def test_metric4d_bounce():
    g = discovery.geometry()["bounce"]
    # At zero mass the spatial throat still has curvature.
    assert sp.simplify(g["R"].subs(s, 0) + 2*a*a/(a*a+r*r)**2) == 0
    throat = g["K"].subs(r, 0)
    assert sp.simplify(throat.subs(a, s) - 5/s**4) == 0
    assert sp.limit(throat, a, 0, dir="+") == sp.oo
    assert sp.simplify(sp.limit(g["K"], a, 0) - 12*s*s/r**6) == 0
    assert sp.simplify(2*g["Ric2"].subs(r, 0) - g["R"].subs(r, 0)**2 - 4/a**4) == 0


def test_optical_branches():
    o = discovery.optics()
    assert sp.simplify(o["derivative"].subs(r, o["outer_radius"])) == 0
    assert o["derivative"].subs(r, 0) == 0
    assert sp.factor(o["lambda2"]*o["b2"] + 4*a*a/(9*s*s)-1) == 0
    for radius, sign in [(s*5/4, -1), (s*3/2, 0), (s*2, 1)]:
        assert sp.sign(o["throat_lambda2"].subs(a, radius)) == sign


def test_relation_search(replay):
    relations = replay["relations"]
    for key, expected in [("charged_decomposition", [3,-3,-6,1]),
                          ("throat_ricci", [-2,1,4]),
                          ("throat_kretschmann", [-3,3,-4,16])]:
        assert expected in relations[key]["integer_nullspace"]
        assert relations[key]["singular_values"][-1] < 1e-12
    p = relations["thermal_pslq"]["relation"]
    assert p == [p[0], -p[0], -2*p[0]] and abs(p[0]) == 1


def test_kernel_certificates(replay):
    source = discovery.LEAN.read_text()
    assert not re.search(r"\bsorry\b|^\s*axiom\s", source, re.M)
    proofs = replay["kernel_dependencies"]
    assert set(proofs) == set(re.findall(r"^theorem (\w+)", source, re.M))
    assert len(proofs) >= 16
    for deps in proofs.values():
        assert set(deps) <= {"propext", "Classical.choice", "Quot.sound"}
    for row in replay["identities"] + replay["circuits"]:
        assert row["lean_theorem"].removeprefix("EML.GRQuantum.") in proofs


def test_all_numeric_witnesses_and_lowerings(replay):
    for row in replay["identities"] + replay["circuits"]:
        assert mp.mpf(row["residual"]) <= mp.mpf("1e-80")
        assert row["tree_internals"] >= row["dag_size"] >= 0
        assert row["compression_ratio"] >= 1
    for row in replay["circuits"]:
        assert row["decompiled"]
        choices = row["candidates"]
        assert row["dag_size"] == min(c["dag_size"] for c in choices)
        assert row["compression_ratio"] == choices[0]["dag_size"]/row["dag_size"]
        assert all(mp.mpf(c["residual"]) <= mp.mpf("1e-80") for c in choices)
    by_target = {row["target"]: row for row in replay["circuits"]}
    thermal = by_target["horizon_tree_doubling"]
    assert thermal["lean_theorem"].endswith(".compact_horizon_doubling")
    assert thermal["compression_ratio"] > 1
    assert by_target["redshift_chain"]["compression_ratio"] > 1
    assert replay["commonalities"]["shared_dag_gates"][0][1] > 0


def test_saved_report_reproducible(replay):
    saved = json.loads(discovery.OUT.read_text())
    assert saved == replay
