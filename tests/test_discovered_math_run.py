"""Replay the published circuits independently from their compact Gödel IDs."""
import json
import math
import re
from collections import Counter
from itertools import combinations

import numpy as np
import pytest

from eml import anti_circle as ac, godel, macros
from eml.math_ir import Matrix2x2Model
from experiments import run_full_verified_math_discovery as run


REPORT = json.loads(run.SUMMARY.read_text())
LAWS = REPORT["laws"]
MODELS = {"complex_principal", "dual_nilpotent_jet", "matrix_2x2_noncomm",
          "tropical_dequant_limit", "padic_rescaled"}


@pytest.mark.parametrize("law", LAWS, ids=lambda law: law["theorem"].split(".")[-1])
def test_replay_certified_law(law):
    pair = [godel.dag_godel_decode(int(i)) for i in law["dag_godel_ids"]]
    lhs, rhs = run.as_pair(law)
    assert pair == [macros.expand(run.node(e)) for e in (lhs,rhs)]
    assert ac.check_rule1_lawvere_quotient(*pair, run.seed_book()).admitted
    assert law["rule1_admitted"]
    cost = ac.check_rule2_dag_complexity(*pair)
    assert cost.admitted and law["rule2"]["admitted"]
    assert (cost.lhs_dag_size,cost.rhs_dag_size) == tuple(
        law["rule2"][k] for k in ("lhs_dag_size","rhs_dag_size"))
    err,turns,n = run.verify(*pair)
    assert n == law["high_precision_probes"] and n >= 6
    assert law["precision_digits"] >= 50 and err <= 1e-40
    assert err == law["max_relative_error"] and turns == law["inner_winding_turns"]
    if law["category"]=="winding":
        assert any(turns)
    if law["category"].startswith("three_"):
        assert run.evars(lhs) == run.evars(rhs) == set("xyz")
        assert not run.generators(lhs,rhs)
    transfer = ac.check_rule3_model_transfer(*pair)
    assert set(transfer.holds_in) == MODELS and transfer.holds_in == law["holds_in"]
    for model,d in transfer.max_defects.items():
        if math.isfinite(d):
            assert law["max_defects"][model] == pytest.approx(d,abs=1e-12)
        else:
            assert law["max_defects"][model] is None
    p_defect = transfer.max_defects["padic_rescaled"]
    assert law["padic_status"] == ("unresolved" if not math.isfinite(p_defect)
                                   else "passed" if p_defect == 0 else "residue_mismatch")
    assert run.transfer_class(transfer) == law["matrix_class"]
    if "matrix_domain_proof" in law:
        assert run.additive_matrix_form(lhs) == run.additive_matrix_form(rhs)
    assert law["decompiled"]["mechanism"] and law["equation"]
    source = run.LEAN.read_text()
    assert run.lean_theorem(law["theorem"].split(".")[-1],lhs,rhs) in source


def test_kernel_artifact_and_sweep():
    source = run.LEAN.read_text()
    assert not re.search(r"\b(sorry|admit|axiom)\b",source)
    names = {r["theorem"].split(".")[-1] for r in LAWS}
    assert len(LAWS)==len(names)>=18
    assert names == set(re.findall(r"^theorem (\w+)",source,re.M))
    assert names == set(re.findall(r"^#print axioms (\w+)",source,re.M))
    assert all(set(r["axioms"]) <= {"propext","Classical.choice","Quot.sound"} for r in LAWS)
    assert len({run.pair_key(*run.as_pair(r)) for r in LAWS}) == len(LAWS)
    assert REPORT["categories"] == dict(Counter(r["category"] for r in LAWS))
    assert {"phase_i","negated","three_log","three_variable","winding"} <= REPORT["categories"].keys()
    assert any(r["rule2"]["lhs_dag_size"]>r["rule2"]["rhs_dag_size"] for r in LAWS)
    assert all(r["candidates"]>r["cards"]>0 for r in REPORT["native_decks"].values())
    assert any("matrix_domain_proof" in law for law in LAWS)
    assert all(s=="IMPOSSIBLE_INFINITE_SIZE" for s in REPORT["rule4_target_controls"].values())


def test_noncommuting_witness_and_diagonal_control():
    sensitive = [r for r in LAWS if r["matrix_class"]=="commutator_sensitive"]
    assert sensitive and any(r["matrix_class"]=="matrix_surviving" for r in LAWS)
    for r in sensitive:
        assert r["holds_in"]["complex_principal"] and r["holds_in"]["dual_nilpotent_jet"]
        lhs,rhs = [godel.dag_godel_decode(int(i)) for i in r["dag_godel_ids"]]
        model = Matrix2x2Model()
        defects = []
        xy_witnesses = []
        for trial in r["matrix_trials"]:
            t = trial["t"]
            env = dict(x=np.array([[.8,t],[t,1.4]]),y=np.array([[1.4,-.1],[-.1,1.2]]),
                       z=np.array([[1.3,.05j],[-.05j,1.1]]))
            # At t=.3 the first two matrices commute, while z still fails to
            # commute with x. Keep the three-input test and verify xy separately.
            assert max(np.linalg.norm(a@b-b@a) for a,b in combinations(env.values(),2)) > 1e-3
            xy_defect = np.linalg.norm(env["x"]@env["y"]-env["y"]@env["x"])
            defects.append(np.linalg.norm(model.evaluate(lhs,env)-model.evaluate(rhs,env)))
            if xy_defect > 1e-3:
                xy_witnesses.append(defects[-1])
            diagonal = {v:np.diag(np.linalg.eigvalsh(a)) for v,a in env.items()}
            control = np.linalg.norm(model.evaluate(lhs,diagonal)-model.evaluate(rhs,diagonal))
            assert control < 1e-10
            assert trial["commuting_frobenius"] == pytest.approx(control,abs=1e-12)
            assert trial["noncommuting_frobenius"] == pytest.approx(defects[-1],abs=1e-12)
        assert max(xy_witnesses)>1e-8
        assert max(defects)==pytest.approx(r["max_defects"]["matrix_2x2_noncomm"])
