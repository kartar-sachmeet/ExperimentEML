"""Regression checks for the optional proof-to-DAG path."""

import shutil
from subprocess import TimeoutExpired

import mpmath as mp
import pytest

from eml import exact_eval
from eml import math_ir as ir
from eml import verified_rewrites as vr
from eml.compiler_pipeline import compile_algebraic_program as compile_one
from eml.compiler_pipeline import compile_and_mine_suite, schedule_dag_wavefronts
from eml.quat_tree import PairTree
from eml.tree import EML, Leaf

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


def _subst_leaf(node, mapping):
    if isinstance(node, Leaf):
        return mapping.get(node.id, node)
    return EML(_subst_leaf(node.left, mapping), _subst_leaf(node.right, mapping))


def test_objective_validation_and_width_steps():
    assert vr.parse_objective("gates") == ("gates", None)
    assert vr.parse_objective("depth") == ("depth", None)
    assert vr.parse_objective("width=1") == ("width", 1)
    assert vr.parse_objective("width=64") == ("width", 64)
    for bad in ("", "steps", "width=0", "width=-2", "width=08", "width=abc", 8):
        with pytest.raises(ValueError):
            vr.parse_objective(bad)
    with pytest.raises(ValueError, match="verified_rewrites"):
        compile_one(x + y, objective="depth")
    with pytest.raises(ValueError, match="verified_rewrites"):
        compile_and_mine_suite([("a", "scalar", x + y)], objective="width=8")

    sched = schedule_dag_wavefronts(compile_one(x + y).outputs)
    assert vr.estimated_steps(sched, 1) == sched.total_dag_gates
    assert vr.estimated_steps(sched, None) == sched.num_wavefronts
    assert vr.estimated_steps(sched, 8) == sum((w + 7) // 8 for w in sched.level_widths)


def test_depth_lowers_depth_while_gates_rise_and_gates_rejects():
    # EML.CrackedLaws.law_17 has lhs (6 gates, depth 6) and rhs (6 gates, depth 5).
    # Sharing the inner depth-3 subtree keeps old nodes live: lhs -> rhs cuts depth 6->5
    # while raising shared gates 6->7 (+16.7%, within the +25% cap).
    law17 = vr._candidates()[1]
    shared = law17.lhs.right.left.right.left
    original = compile_one(PairTree(law17.lhs, shared), verify_probes=False).artifact
    sched_before = schedule_dag_wavefronts(original.outputs)
    assert (sched_before.total_dag_gates, sched_before.num_wavefronts) == (6, 6)

    # "gates" rejects the depth-saving rewrite because gate count rises (6 -> 7).
    assert vr._optimize(original, (law17,), objective="gates") == (original, ())

    # "depth" accepts it, lowering depth 6 -> 5 while gates rise 6 -> 7.
    opt_depth, steps_depth = vr._optimize(original, (law17,), objective="depth")
    sched_depth = schedule_dag_wavefronts(opt_depth.outputs)
    assert (sched_depth.total_dag_gates, sched_depth.num_wavefronts) == (7, 5)
    assert len(steps_depth) == 1
    assert steps_depth[0].theorem == law17.theorem and not steps_depth[0].reverse
    assert steps_depth[0].gates_after > steps_depth[0].gates_before
    assert steps_depth[0].depth_after < steps_depth[0].depth_before

    # Respecting max_gate_growth=0.0 blocks the +1 gate increase.
    assert vr._optimize(
        original, (law17,), objective="depth", max_gate_growth=0.0
    ) == (original, ())

    # "width=64" minimizes estimated steps (6 -> 5), while "width=1" minimizes total gates (stays at 6).
    opt_w64, steps_w64 = vr._optimize(original, (law17,), objective="width=64")
    assert len(steps_w64) == 1
    assert vr.estimated_steps(schedule_dag_wavefronts(opt_w64.outputs), 64) == 5
    assert vr._optimize(original, (law17,), objective="width=1") == (original, ())

    # Verify numerical equivalence of the depth-optimized DAG.
    with mp.workdps(100):
        env = {"x": 2, "y": 2}
        assert all(
            mp.almosteq(u, v, rel_eps=mp.mpf("1e-70"))
            for u, v in zip(
                original.evaluate(env), opt_depth.evaluate(env), strict=True
            )
        )


def test_beam_lookahead_crosses_gate_increasing_step():
    # Two depth-6 law_17.lhs paths sharing subtrees (9 gates, depth 6).
    # Rewriting either path alone raises gates 9 -> 11 (+22.2%) with depth STILL 6,
    # so single-step greedy cannot move. Beam lookahead takes both steps -> (9 gates, depth 5).
    law17 = vr._candidates()[1]
    p1 = law17.lhs
    p2 = _subst_leaf(law17.lhs, {1: Leaf(3), 2: Leaf(2)})
    original = ir.LoweredEmlArtifact((p1, p2), 9)
    sched0 = schedule_dag_wavefronts(original.outputs)
    assert (sched0.total_dag_gates, sched0.num_wavefronts) == (9, 6)

    assert vr._optimize(original, (law17,), objective="gates") == (original, ())

    opt_a, steps_a = vr._optimize(original, (law17,), objective="depth", beam_width=4)
    opt_b, steps_b = vr._optimize(original, (law17,), objective="depth", beam_width=4)
    assert opt_a == opt_b and steps_a == steps_b  # deterministic order
    sched_a = schedule_dag_wavefronts(opt_a.outputs)
    assert (sched_a.total_dag_gates, sched_a.num_wavefronts) == (9, 5)
    assert len(steps_a) == 2
    assert steps_a[0].gates_after > steps_a[0].gates_before
    assert steps_a[0].depth_after == steps_a[0].depth_before == 6
    assert steps_a[1].depth_after == 5


@live
def test_depth_and_width_objectives_live_lean_and_audit():
    # Default "gates" keeps original 4-rule allowlist and records objective="gates".
    r_gates = compile_one(x.sin(), verified_rewrites=True)
    assert r_gates.rewrite_audit.objective == "gates"
    assert len(r_gates.rewrite_audit.theorems) == 4
    assert (r_gates.dag_size, r_gates.schedule.num_wavefronts) == (60, 40)

    # "depth" admits law_32 + the 3 Lean-verified 3-variable rebalancing rules
    # (Rebalance3Var.lean) and cuts sin(x) depth 40 -> 34.
    r_depth = compile_one(x.sin(), verified_rewrites=True, objective="depth")
    assert r_depth.rewrite_audit.objective == "depth"
    assert "EML.Laws.law_32" in r_depth.rewrite_audit.theorems
    assert "EML.Laws.rebalance_3var_chain" in r_depth.rewrite_audit.theorems
    assert "EML.Laws.rebalance_3var_exp_swap" in r_depth.rewrite_audit.theorems
    assert "EML.Laws.rebalance_3var_sum_outer" in r_depth.rewrite_audit.theorems
    assert len(r_depth.rewrite_audit.theorems) == 8
    assert r_depth.schedule.num_wavefronts == 34
    assert r_depth.verified and all(p.exclusion is None for p in r_depth.probes)

    # Suite wiring records the objective in the joint audit and lowers depth below 38.
    suite_res = compile_and_mine_suite(
        [("sin", "scalar", x.sin()), ("nested", "scalar", x.exp().log_l().eml(y))],
        verified_rewrites=True,
        objective="width=8",
    )
    assert suite_res["rewrite_audit"].objective == "width=8"
    assert suite_res["schedule"].num_wavefronts <= 36
    assert all(r.verified for r in suite_res["receipts"].values())
