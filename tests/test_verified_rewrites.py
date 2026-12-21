"""Regression checks for the optional proof-to-DAG path."""

import shutil
from subprocess import TimeoutExpired

import mpmath as mp
import pytest

from eml import exact_eval
from eml import math_ir as ir
from eml import verified_rewrites as vr
from eml.compiler_pipeline import compile_algebraic_program as compile_one
from eml.compiler_pipeline import compile_and_mine_suite
from eml.quat_tree import PairTree

x, y, z = map(ir.var, "xyz")
live = pytest.mark.skipif(
    not shutil.which("lake")
    or not (vr.LEAN_PROJECT / ".lake/packages/mathlib").exists(),
    reason="requires Lake and local mathlib",
)


def test_default_off_and_lean_failure(monkeypatch):
    def timeout(*args):
        raise TimeoutExpired("lake", 900)

    monkeypatch.setattr(vr, "_admit", timeout)
    assert compile_one(x + y).rewrite_audit is None
    with pytest.raises(TimeoutExpired):
        compile_one(x + y, verified_rewrites=True, verify_probes=False)


@pytest.mark.parametrize(
    "report", ["", "depends on axioms: [sorryAx]", "depends on axioms: [custom]"]
)
def test_untrusted(report):
    with pytest.raises(ValueError):
        vr._check_axioms("'CompilerAudit.checked_0' " + report if report else "", 1)


def test_joint_cost_and_budget():
    rule = vr._candidates()[0]
    for other, budget in [(rule.lhs.left, 128), (rule.rhs, 0)]:
        original = compile_one(PairTree(rule.lhs, other)).artifact
        assert vr._optimize(original, (rule,), budget) == (original, ())


@live
def test_unequal_domains_fail_lean(monkeypatch):
    monkeypatch.setattr(vr, "SOURCES", (("rules_n6_xy.json", "CrackedLaws", "law_10"),))
    with pytest.raises(RuntimeError, match="unsolved goals"):
        compile_one(x + y, verified_rewrites=True)


@live
def test_portfolio():
    basis, cracked, *learned = vr._candidates()
    cases = [
        (PairTree(cracked.lhs, cracked.rhs), cracked, 11, 6),
        (PairTree(learned[0].rhs, learned[0].rhs), learned[0], 8, 7),
        (PairTree(learned[1].rhs, learned[1].rhs), learned[1], 8, 6),
    ]
    for expr, rule, before, after in cases:
        # The learned examples overflow at the default probes. Use a high precision point.
        a = compile_one(expr, verify_probes=False)
        b = compile_one(expr, verified_rewrites=True, verify_probes=False)
        assert (a.dag_size, b.dag_size) == (before, after)
        (step,) = b.rewrite_audit.steps
        assert step.theorem == rule.theorem and step.reverse == (rule in learned)
        with mp.workdps(100):
            env = {"x": 2, "y": 2}
            assert all(
                mp.almosteq(u, v, rel_eps=mp.mpf("1e-70"))
                for u, v in zip(
                    a.artifact.evaluate(env), b.artifact.evaluate(env), strict=True
                )
            )

    expr = z.eml(x).exp().log_l().eml(y)
    a, b = [compile_one(expr, verified_rewrites=flag) for flag in (False, True)]
    assert b.rewrite_audit.steps[0].theorem == basis.theorem
    for env in [{"x": 0, "y": 1, "z": 1}, {"x": 1, "y": 0, "z": 1}]:
        for receipt in [a, b]:
            with pytest.raises(exact_eval.EvalReject, match="log"):
                receipt.artifact.evaluate(env)
    env = {"x": 1, "y": -2, "z": 1 + 1.5j}
    assert complex(a.artifact.evaluate(env)[0]) == pytest.approx(
        complex(b.artifact.evaluate(env)[0])
    )


@live
def test_suite_replans_before_mining():
    programs = [
        ("addition", "scalar", x + y),
        ("second", "scalar", x.exp().log_l().eml(y)),
    ]
    base, optimized = [
        compile_and_mine_suite(programs, verified_rewrites=flag)
        for flag in (False, True)
    ]
    trace = optimized["rewrite_audit"].steps
    assert trace[0].gates_before == base["schedule"].total_dag_gates
    assert trace[-1].gates_after == optimized["schedule"].total_dag_gates
    assert all(
        s.gates_after < s.gates_before and s.depth_after <= s.depth_before
        for s in trace
    )
    assert optimized["commonalities"].overall.joint_dag_size == trace[-1].gates_after
    for model in optimized["commonalities"].catalog:
        r = optimized["receipts"][model.name]
        assert (
            r.verified
            and r.outputs == model.trees
            and r.dag_size == r.schedule.total_dag_gates
        )
