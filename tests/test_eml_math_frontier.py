"""Track 4: Rust e-graph parity, the Wilkie counter-model, ``EML.Tropical``."""
from __future__ import annotations

import json
import math
import random
import re
import shutil
import sys
from pathlib import Path

import mpmath as mp
import pytest

from eml import ruler
from eml.canonical import deserialize
from eml.exact_eval import evaluate as eml_exact_evaluate
from eml.lawlib import STRATA, Points
from eml.tree import EML, Leaf, internal_count

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "experiments/eml_math_frontier"
sys.path.insert(0, str(HERE))

import check_lean  # noqa: E402
import egraph_jobs as ej  # noqa: E402
import run_egraph  # noqa: E402

N6 = ROOT / "laws/rules_n6_xy.json"
needs_cargo = pytest.mark.skipif(shutil.which("cargo") is None, reason="no cargo")
needs_lake = pytest.mark.skipif(
    shutil.which("lake") is None or not (ROOT / "lean/.lake/packages/mathlib").exists(),
    reason="no built Lean project")

ONE, X, Y = Leaf(0), Leaf(1), Leaf(2)


# ---------------------------------------------------------------- e-graph

@pytest.fixture(scope="module")
def binary():
    return ej.build()


def test_crate_has_no_dependencies():
    toml = (ej.CRATE / "Cargo.toml").read_text()
    assert re.search(r"\[dependencies\]\s*\n\s*(\[|$)", toml)
    assert (ej.CRATE / "Cargo.lock").read_text().count("[[package]]") == 1


@needs_cargo
@pytest.mark.parametrize("unwinding", [False, True])
def test_rust_matches_python_on_n6(binary, tmp_path, unwinding):
    recs, rules = ej.load_rules(N6, unwinding)
    ej.write_jobs(recs, rules, tmp_path / "j")
    which = [0, 1, 6, 9, 12, 20, 47, 80, 115]
    rs = ej.run_rust(tmp_path / "j", "loo", only=",".join(map(str, which)))["jobs"]
    py = ej.python_loo(rules, which, ruler.Budget(seconds=float("inf")))
    assert run_egraph.mismatches(py, rs) == []


@needs_cargo
def test_rust_and_python_derive_a_consequence(binary, tmp_path):
    """``law_9`` at ``x := eml(x, y)`` is derivable from ``law_9`` and not without it."""
    def side(t):
        return EML(EML(ONE, EML(EML(ONE, EML(t, ONE)), ONE)), Y)
    recs, rules = ej.load_rules(N6)
    t = EML(X, Y)
    inst = ruler.Rule(side(t), EML(t, Y), tuple(STRATA), name="inst")
    recs9 = [r for r in recs if r["name"] == "law_9"]
    rule9 = [r for r in rules if r.name == "law_9"]
    for rr, rl, want in ((recs9, rule9, True), ([], [], False)):
        rec = {"size": internal_count(inst.lhs)}
        ej.write_jobs([*rr, rec], [*rl, inst], tmp_path / "j")
        rs = ej.run_rust(tmp_path / "j", "loo", only=len(rl))["jobs"]
        py = ej.python_loo([*rl, inst], [len(rl)], ruler.Budget(seconds=float("inf")))
        assert run_egraph.mismatches(py, rs) == []
        assert rs[0]["derived"] is want


def test_recorded_results():
    d = json.loads((ROOT / "docs/research/EML_MATH_FRONTIER.json").read_text())
    e = d["egraph"]
    for k in ("n6_unwinding", "n6_guarded", "n7_unwinding_sample"):
        assert e["parity"][k]["mismatched_jobs"] == []
    for mode in run_egraph.MODES:
        assert e["select"][mode]["saturated_fraction"] >= 0.9
        assert e["loo"][f"{mode}_large"]["saturated_fraction"] == 1.0
        for stage in ("minimise1", "minimise2"):
            m = e[stage][mode]
            assert m["basis"] + len(m["removed"]) == 1475
            assert m["audit"]["derived"] == [] and m["audit"]["jobs"] == m["basis"]
    assert e["wilkie"]["unwinding"]["same_set_as_recorded"]


# ---------------------------------------------------------------- counter-model

def f(u: int, x: int) -> int:
    if x == 1:
        return u // 4
    if x == u // 4:
        return 1
    return 9 - x if u in (1, 5) and x in (4, 5) else x


def op(u: int, x: int) -> int:
    v = f(u, x)
    return u // 2 if v == u // 4 else 2 * v


def value(t, x: int, y: int) -> int:
    if isinstance(t, Leaf):
        return {0: 1, 1: x, 2: y}[t.id]
    return op(value(t.left, x, y), value(t.right, x, y))


@pytest.fixture(scope="module")
def laws():
    return {r["name"]: tuple(deserialize(bytes.fromhex(r[k])) for k in ("lhs_hex", "rhs_hex"))
            for r in json.loads(N6.read_text())}


def test_counter_model_separates(laws):
    grid = [(x, y) for x in range(80) for y in range(80)]
    for k in range(1, 6):
        lhs, rhs = laws[f"law_{k}"]
        assert all(value(lhs, *p) == value(rhs, *p) for p in grid), k
    for k, p in {7: (4, 0), 8: (5, 0), 9: (1, 4)}.items():
        assert {value(t, *p) for t in laws[f"law_{k}"]} == {8, 10}, k
    for k in (0, 6):                     # necessarily: either one would give 7-9
        lhs, rhs = laws[f"law_{k}"]
        assert any(value(lhs, *p) != value(rhs, *p) for p in grid), k


def _parse(tok: list):
    """Left-associative ``⋆`` over ``𝟙 X Y`` and parentheses."""
    def atom():
        t = tok.pop(0)
        if t == "(":
            r = expr()
            assert tok.pop(0) == ")"
            return r
        return {"𝟙": ONE, "X": X, "Y": Y}[t]

    def expr():
        r = atom()
        while tok and tok[0] == "⋆":
            tok.pop(0)
            r = EML(r, atom())
        return r
    out = expr()
    assert not tok
    return out


def test_lean_laws_are_the_rulebook_laws(laws):
    """The ``def lawK`` trees in the Lean file are the trees of the rulebook."""
    src = (HERE / "WilkieMagma.lean").read_text()
    defs = re.findall(r"^def law(\d) : Law := \((.*), (.*)\)$", src, re.M)
    assert [int(k) for k, *_ in defs] == list(range(10))
    for k, *sides in defs:
        assert tuple(_parse(re.findall(r"[()⋆𝟙XY]", s)) for s in sides) == laws[f"law_{k}"], k


# ---------------------------------------------------------------- Lean

def test_lean_sources_have_no_escape_hatches():
    for p in (check_lean.MAGMA, check_lean.TROPICAL):
        assert not re.search(r"\b(sorry|admit|axiom|native_decide|unsafe)\b", p.read_text())


@needs_lake
def test_lean_builds_with_standard_axioms():
    res = check_lean.check()
    assert res == json.loads((HERE / "lean_results.json").read_text())
    trop, magma = (res["axioms"][m] for m in ("EML.Tropical", "EML.WilkieMagma"))
    assert {f"EML.Tropical.{t}" for t in (
        "lse_sandwich", "tendsto_lse_max", "tendsto_softplus_relu", "tendsto_layer",
        "lseVarTree_hasReal", "neuronTree_layer")} <= set(trop)
    assert {f"EML.WilkieMagma.{t}" for t in (
        "laws789_of_law1_law6", "laws789_of_law0_law1", "separation", "not_derives")} <= set(magma)


# ---------------------------------------------------------------- R2 adversarial tests

def test_counter_model_10k_and_exact_side_values(laws):
    """Test the infinite magma on >12,000 pairs including large integers, plus exact (LHS, RHS)."""
    rng = random.Random(20261228)
    pairs = [(x, y) for x in range(101) for y in range(101)]
    pairs += [(rng.randint(0, 10**9), rng.randint(0, 10**9)) for _ in range(2000)]
    assert len(pairs) == 12_201
    for k in range(1, 6):
        lhs, rhs = laws[f"law_{k}"]
        assert all(value(lhs, x, y) == value(rhs, x, y) for x, y in pairs), f"law_{k} failed"
    expected_witnesses = {
        "law_7": ((4, 0), (8, 10)),
        "law_8": ((5, 0), (10, 8)),
        "law_9": ((1, 4), (8, 10)),
    }
    for name, ((x, y), (want_l, want_r)) in expected_witnesses.items():
        lhs, rhs = laws[name]
        assert (value(lhs, x, y), value(rhs, x, y)) == (want_l, want_r), name


def test_wilkie_laws_complete_below_size_5():
    """Confirm law_0..law_6 are the complete set of size < 5 rules in rules_n6_xy.json."""
    recs = json.loads(N6.read_text())
    small = [(r["name"], r["size"], r["label"]) for r in recs if r["size"] < 5]
    assert small == [
        ("law_0", 3, "real-line"),
        ("law_1", 4, "global"),
        ("law_2", 4, "global"),
        ("law_3", 4, "global"),
        ("law_4", 4, "global"),
        ("law_5", 4, "global"),
        ("law_6", 4, "strip"),
    ]


@needs_cargo
def test_rust_egraph_soundness_adversarial(binary, tmp_path):
    """Non-commutativity, non-associativity, repeated-var unification, 3-var z, const i, law_7..9."""
    z, i_leaf = Leaf(3), Leaf(8)
    r_z = ruler.Rule(EML(EML(z, EML(EML(z, X), ONE)), ONE), X, tuple(STRATA), name="r_z")
    r_rep = ruler.Rule(EML(EML(X, EML(EML(X, X), ONE)), ONE), X, tuple(STRATA), name="r_rep")
    r_i = ruler.Rule(EML(EML(i_leaf, EML(EML(i_leaf, X), ONE)), ONE), X, tuple(STRATA), name="r_i")

    cases = [
        ("non_comm", [r_z], ruler.Rule(EML(X, Y), EML(Y, X), tuple(STRATA), name="t"), False),
        ("non_assoc", [r_z], ruler.Rule(EML(EML(X, Y), z), EML(X, EML(Y, z)), tuple(STRATA), name="t"), False),
        ("3var_match", [r_z], ruler.Rule(EML(EML(z, EML(EML(z, EML(X, Y)), ONE)), ONE), EML(X, Y), tuple(STRATA), name="t"), True),
        ("rep_var_no_capture", [r_rep], ruler.Rule(EML(EML(Y, EML(EML(Y, X), ONE)), ONE), X, tuple(STRATA), name="t"), False),
        ("rep_var_match", [r_rep], ruler.Rule(EML(EML(EML(X, Y), EML(EML(EML(X, Y), EML(X, Y)), ONE)), ONE), EML(X, Y), tuple(STRATA), name="t"), True),
        ("const_i_match", [r_i], ruler.Rule(EML(EML(i_leaf, EML(EML(i_leaf, EML(X, Y)), ONE)), ONE), EML(X, Y), tuple(STRATA), name="t"), True),
        ("const_i_no_var", [r_i], ruler.Rule(EML(EML(ONE, EML(EML(ONE, X), ONE)), ONE), X, tuple(STRATA), name="t"), False),
    ]
    for label, base, target, want in cases:
        all_rules = [*base, target]
        recs = [{"size": internal_count(r.lhs)} for r in all_rules]
        jf = tmp_path / f"{label}.txt"
        ej.write_jobs(recs, all_rules, jf)
        rs = ej.run_rust(jf, "loo", only=len(base))["jobs"]
        py = ej.python_loo(all_rules, [len(base)], ruler.Budget(seconds=float("inf")))
        assert run_egraph.mismatches(py, rs) == [], label
        assert rs[0]["derived"] is want, label

    for unw in (False, True):
        recs, rules = ej.load_rules(N6, unwinding=unw)
        jf = tmp_path / f"wilkie789_{unw}.txt"
        ej.write_jobs(recs[:10], rules[:10], jf)
        rs = ej.run_rust(jf, "below", only="7,8,9", iterations=80, nodes=200_000, work=3_000_000, slack=2)["jobs"]
        pts = Points.default()
        py = []
        for idx in (7, 8, 9):
            r = rules[idx]
            ok, st = ruler.derivable(r.lhs, r.rhs, r.profile, rules[:7],
                                     ruler.Budget(80, 200_000, float("inf"), 2, 3_000_000), pts)
            py.append({"name": r.name, "derived": ok, "stop": st.stop, "iterations": st.iterations,
                       "applied": st.applied, "applied_lean": st.applied_lean, "work": st.work,
                       "blocked_size": st.blocked_size, "blocked_guard": st.blocked_guard,
                       "blocked_numeric": st.blocked_numeric})
        assert run_egraph.mismatches(py, rs) == []
        assert all(not j["derived"] for j in rs)


@needs_cargo
def test_rust_egraph_slack2_index_join_parity(binary, tmp_path):
    """Parity at slack=2 on branching n=6 rules exercising congruence closure and INDEX_JOIN."""
    recs, rules = ej.load_rules(N6, unwinding=False)
    jf = tmp_path / "n6_s2.txt"
    ej.write_jobs(recs, rules, jf)
    which = [7, 8, 9, 10, 45, 70]
    rs = ej.run_rust(jf, "loo", threads=1, only=",".join(map(str, which)),
                     iterations=12, nodes=50_000, work=500_000, slack=2)["jobs"]
    py = ej.python_loo(rules, which, ruler.Budget(12, 50_000, float("inf"), 2, 500_000))
    assert run_egraph.mismatches(py, rs) == []
    assert all(not j["derived"] for j in rs)


@needs_cargo
def test_unwinding_slack2_nonmonotonicity_is_unsound_merge(binary, tmp_path):
    """The 5 non-prepass removals in unwinding slack-2 minimisation are caused by unsound_merges=1."""
    d = json.loads((ROOT / "docs/research/EML_MATH_FRONTIER.json").read_text())
    m2u = d["egraph"]["minimise2"]["unwinding"]
    extra = sorted(set(m2u["removed"]) - set(m2u["prepass"]["derived"]))
    assert extra == ["law7_750", "law7_751", "law7_752", "law7_753", "law7_754"]

    recs, rules = ej.load_rules(ROOT / "laws/rules_n7_xy.json", unwinding=True)
    gone = set(m2u["removed"]) - {"law7_750"}
    keep = [(r, ru) for r, ru in zip(recs, rules) if r["name"] not in gone]
    idx = next(i for i, (r, _) in enumerate(keep) if r["name"] == "law7_750")
    jf = tmp_path / "m2u_750.txt"
    ej.write_jobs(*zip(*keep), jf)
    res = ej.run_rust(jf, "loo", only=idx, **run_egraph.STRICT2)["jobs"][0]
    assert res["derived"] is True
    assert res["unsound_merges"] >= 1


def test_tropical_lse_var_tree_numerical():
    """Verify exact gate count (2,592) and mpmath evaluation of EML.Tropical.lseVarTree."""
    t_leaf, a_leaf, b_leaf = Leaf(1), Leaf(2), Leaf(3)

    def exp_t(t): return EML(t, ONE)
    def log_t(t): return EML(ONE, EML(EML(ONE, t), ONE))
    def diff_t(a, b): return EML(EML(ONE, EML(EML(ONE, a), ONE)), EML(b, ONE))
    def neg_r(v): return diff_t(diff_t(exp_t(v), v), exp_t(v))
    def add_r(u, v): return diff_t(exp_t(u), diff_t(diff_t(exp_t(u), u), v))
    def mul_pos(p, q): return exp_t(add_r(log_t(p), log_t(q)))
    def recip_pos(q): return exp_t(neg_r(log_t(q)))
    def scale_t(p, u): return diff_t(mul_pos(p, exp_t(u)), mul_pos(p, diff_t(exp_t(u), u)))
    def boltz_t(t, a): return exp_t(scale_t(recip_pos(t), a))
    def lse_t(t, a, b): return scale_t(t, log_t(add_r(boltz_t(t, a), boltz_t(t, b))))

    tree = lse_t(t_leaf, a_leaf, b_leaf)
    assert internal_count(tree) == 2592

    old_dps = mp.mp.dps
    try:
        mp.mp.dps = 50
        for tv, av, bv in [(1.0, 2.0, -3.0), (0.5, 0.0, 0.0), (0.25, -2.5, -1.0), (0.5, -1.25, 0.75)]:
            val = eml_exact_evaluate(tree, {"x": mp.mpf(tv), "y": mp.mpf(av), "z": mp.mpf(bv)})
            ref = tv * math.log(math.exp(av / tv) + math.exp(bv / tv))
            assert abs(float(val.imag)) < 1e-30
            assert abs(float(val.real) - ref) < 1e-12
            m = max(av, bv)
            assert m - 1e-12 <= float(val.real) <= m + tv * math.log(2) + 1e-12
    finally:
        mp.mp.dps = old_dps
