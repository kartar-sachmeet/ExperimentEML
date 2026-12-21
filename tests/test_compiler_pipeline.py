import cmath
import math
from pathlib import Path
import shutil
import subprocess

import mpmath as mp
import pytest

from eml import compact, constants, exact_eval, godel, math_ir as ir
from eml.anti_circle import AntiCirclePipeline
from eml.compiler_pipeline import (
    WavefrontSchedule,
    compile_algebraic_program,
    compile_and_mine_suite,
    schedule_dag_wavefronts,
)
from eml.quat_tree import pure_k_pair
from eml.tree import EML, Leaf, internal_count, one, var


x, y = ir.var("x"), ir.var("y")
X, Y = var("x"), var("y")


def test_wavefronts_intern_structure_across_distinct_roots():
    a, b = EML(X, Y), EML(Y, X)
    root = EML(a, b)
    copy = EML(EML(var("x"), var("y")), EML(var("y"), var("x")))
    schedule = schedule_dag_wavefronts([root, copy, EML(b, b), b])
    assert schedule == WavefrontSchedule(4, 10, 2, (2, 2), 2, 2)


def test_macro_interned_with_explicit_expansion():
    expanded = compact.i_compact_tree()
    data = schedule_dag_wavefronts([Leaf(8), expanded])
    assert data.total_tree_internals == 66
    assert data.total_dag_gates == 24
    assert data.level_widths == schedule_dag_wavefronts([expanded]).level_widths


def test_deep_shared_tree_uses_unbounded_counts_without_unfolding():
    node = X
    for _ in range(1100):
        node = EML(node, node)
    data = schedule_dag_wavefronts([node])
    assert data.level_widths == (1,) * 1100
    assert data.total_tree_internals == 2**1100 - 1


def test_leaf_only_and_invalid_schedule():
    assert schedule_dag_wavefronts([X, one()]) == WavefrontSchedule(0, 0, 0, (), 0, 0.0)
    with pytest.raises(ValueError, match="one output"):
        schedule_dag_wavefronts([])
    with pytest.raises(ValueError, match="structural markers"):
        schedule_dag_wavefronts([Leaf(4)])


def programs():
    boost = ir.CliffordExpr(ir.Signature(1, 3), {3: x}).exp_bivector()
    return [
        ("phase", "quantum_mechanics", (ir.i() * x).exp()),
        ("boost", "general_relativity", (-(-x)).cosh()),
        ("jet", "dual", x.eml(y).jet({"x": 1, "y": 1})),
        ("spinor", "quaternions", ir.quat_i() @ ir.quat_j()),
        ("pair", "quaternions", pure_k_pair()),
        ("rotor", "clifford", boost),
        ("max", "tropical", ir.trop_add(x, y)),
    ]


@pytest.mark.parametrize(
    "name, domain, expr", programs(), ids=[p[0] for p in programs()]
)
def test_compilation_receipt_matches_independent_formula(name, domain, expr):
    receipt = compile_algebraic_program(expr, name=name)
    assert receipt.name == name and receipt.verified
    assert len(receipt.probes) >= 2
    assert all(p.exclusion is None and p.max_abs_error < 1e-10 for p in receipt.probes)
    if name in {"boost", "jet", "spinor"}:
        assert receipt.boxes_before > receipt.boxes_after and receipt.rewrites
    assert receipt.schedule.total_dag_gates == receipt.dag_size
    assert sum(receipt.schedule.level_widths) == receipt.dag_size
    assert (
        receipt.schedule.total_tree_internals
        == receipt.tree_internals
        == sum(map(internal_count, receipt.outputs))
    )
    assert receipt.compression_ratio == pytest.approx(
        receipt.tree_internals / receipt.dag_size
    )
    for root, gid, lean in zip(
        receipt.outputs, receipt.dag_godel_ids, receipt.lean_trees, strict=True
    ):
        assert godel.dag_godel_decode(gid) == root
        assert ": EML.Tree := .eml" in lean
    a, b, t = 0.34, 0.57, 0.23
    expected = {
        "phase": (cmath.exp(1j * a),),
        "boost": (math.cosh(a),),
        "jet": (math.exp(a) - math.log(b), math.exp(a) - 1 / b),
        "spinor": (1j * b, 1j * a),
        "pair": (1j * b, 1j * a),
        "rotor": (math.cosh(a), math.sinh(a)),
        "max": (t * math.log(math.exp(a / t) + math.exp(b / t)),),
    }[name]
    with mp.workdps(80):
        actual = receipt.artifact.evaluate(dict(x=a, y=b, z=t))
    assert tuple(map(complex, actual)) == pytest.approx(expected, abs=1e-11)


def test_receipt_for_sparse_zero_and_repeated_outputs():
    zero = ir.CliffordExpr(ir.Signature(1, 3), {})
    assert compile_algebraic_program(zero).outputs == (constants.integer_tree(0),)
    pair = compile_algebraic_program(ir.DualJetExpr(x.exp(), x.exp()))
    assert pair.outputs[0] is pair.outputs[1]
    assert pair.schedule == WavefrontSchedule(1, 2, 1, (1,), 1, 1.0)


def test_verification_disabled_and_failed_checks(monkeypatch):
    invalid = ir.const_int(0).log_l()
    with pytest.raises(ValueError, match="no admissible verification probe"):
        compile_algebraic_program(invalid)
    receipt = compile_algebraic_program(invalid, verify_probes=False)
    assert not receipt.verified and receipt.probes == ()
    monkeypatch.setattr(ir.LoweredEmlArtifact, "evaluate", lambda self, env: (20,))
    with pytest.raises(ValueError, match="wrong: output 0"):
        compile_algebraic_program(x, name="wrong")


def test_mining_and_law_auditing_across_algebras():
    # A known Lawvere substitution, and an apparent equation refuted by probes.
    exp_l = EML(constants.log_template(X), one())
    governance = AntiCirclePipeline(basis=[("exp-L", exp_l, X)], dag_budget=2)
    result = compile_and_mine_suite(
        programs(),
        governance=governance,
        candidate_laws=[("basis", exp_l, X), ("false", X, Y)],
    )
    report = result["commonalities"]
    receipts = result["receipts"]
    assert tuple(receipts) == tuple(m.name for m in report.catalog)
    assert report.model_dag_sizes == [r.dag_size for r in receipts.values()]
    assert report.model_tree_internals == [r.tree_internals for r in receipts.values()]
    assert result["schedule"].total_dag_gates == report.overall.joint_dag_size
    assert report.overall.joint_dag_size < sum(report.model_dag_sizes)
    assert report.domain_matrix["clifford"]["general_relativity"].mean_shared_gates > 0
    assert report.motifs and all(len(m["domains"]) > 1 for m in report.motifs)
    known = result["law_audits"]["basis"]
    assert not known.admitted and known.novelty.matched_rule == "exp-L"
    assert (
        not known.complexity.admitted and known.transfer.holds_in["dual_nilpotent_jet"]
    )
    false = result["law_audits"]["false"]
    assert false.novelty.admitted and false.complexity.admitted and not false.admitted
    assert not false.transfer.holds_in["complex_principal"]


def test_prescreen_before_compiling_and_mining():
    names = ("erf", "bessel_J0", "gamma", "bring_quintic_root")
    suite = [(n, "targets", None) for n in names]
    result = compile_and_mine_suite(suite)
    assert (
        not result["receipts"] and result["commonalities"] is result["schedule"] is None
    )
    for n in names[:3]:
        assert result["target_audits"][n].lower_bound == math.inf
    conditional = result["target_audits"][names[-1]]
    assert (
        conditional.status == "CONDITIONAL_INFINITE_SIZE"
        and "Schanuel" in conditional.reason
    )
    mixed = compile_and_mine_suite(
        [("placeholder", "test", None), ("identity", "test", x)],
        targets={"placeholder": "erf"},
    )
    assert set(mixed["receipts"]) == {"identity"}


def test_suite_rejects_duplicate_labels():
    with pytest.raises(ValueError, match="program names"):
        compile_and_mine_suite([("a", "qm", x), ("a", "gr", y)])


def test_lean_elaborates_emitted_programs():
    project = Path(__file__).resolve().parents[1] / "lean"
    if (
        not shutil.which("lake")
        or not (project / ".lake/build/lib/lean/EML/Basic.olean").exists()
    ):
        pytest.skip("requires built EML.Basic and Lake")
    lines = ["import EML.Basic"]
    for _, _, expr in programs():
        receipt = compile_algebraic_program(expr, verify_probes=False)
        lines.extend("example : EML.Tree := " + code for code in receipt.lean_trees)
    result = subprocess.run(
        ["lake", "env", "lean", "--stdin"],
        cwd=project,
        input="\n".join(lines),
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_miner_byte_limit_checked_on_compact_dag():
    shared = x
    for _ in range(32):
        shared = shared.eml(shared)
    with pytest.raises(ValueError, match="uint32 input limit"):
        compile_and_mine_suite([("shared", "scalar", shared)], verify_probes=False)


def test_verified_joint_workload():
    project = Path(__file__).resolve().parents[1] / "lean"
    if not shutil.which("lake") or not (project / ".lake/packages/mathlib").exists():
        pytest.skip("requires Lake and local mathlib")
    suite = profile_workload()
    before = compile_and_mine_suite(suite)
    after = compile_and_mine_suite(suite, verified_rewrites=True)
    assert len(after["receipts"]) == len(before["receipts"]) == len(suite)
    for name, _, expr in suite:
        original = before["receipts"][name]
        single = compile_algebraic_program(expr, verified_rewrites=True)
        joint = after["receipts"][name]
        assert all(p.exclusion is None for r in (original, single, joint) for p in r.probes)
        print(name, original.dag_size, single.dag_size,
              original.schedule.num_wavefronts, single.schedule.num_wavefronts)
    a, b = before["schedule"], after["schedule"]
    print("joint", a.total_dag_gates, b.total_dag_gates, a.num_wavefronts, b.num_wavefronts)
    print(after["rewrite_audit"])
    assert b.total_dag_gates < a.total_dag_gates and b.num_wavefronts <= a.num_wavefronts


def profile_workload():
    return programs() + [
        ("add", "scalar", x + y),
        ("sub", "scalar", x - y),
        ("mul", "scalar", x * y),
        ("div", "scalar", x / y),
        ("sqrt", "scalar", x.sqrt()),
        ("sin", "scalar", x.sin()),
        ("cos", "scalar", x.cos()),
        ("nested", "scalar", x.exp().log_l().eml(y)),
    ]
