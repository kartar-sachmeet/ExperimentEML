"""Tests for Sheet-vs-Flat Log-site classification and staircase integration
in eml/covering.py, eml/ruler.py, eml/certify_laws.py, and lean/EML/CoveringLaws.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

import pytest

from eml import certify_laws, lean_laws, ruler
from eml.compact import i_compact_tree, neg_i_tree
from eml.constants import log_template as L
from eml.covering import (
    SEMANTICS_FLAT,
    SEMANTICS_STAIRCASE,
    classify_log_sites,
    eval_covering,
    flat_log_sites,
    infer_tree_sort,
    parse_prefix,
    sheet_log_sites,
    summarize_law_log_sites,
)
from eml.lawlib import STRATA
from eml.tree import EML, Leaf, one, var

ROOT = Path(__file__).resolve().parent.parent
x, y, ONE, I_LEAF = var("x"), var("y"), one(), Leaf(8)
ALL_FLAT = tuple(STRATA)

E007_LAWS = [
    ("law_63",    "E y E E y x E E E y 1 1 1", "E 1 E E 1 x E E E 1 1 1 1"),
    ("lawi_932",  "E x E E x x E E E x 1 1 1", "E 1 E E 1 x E E E 1 1 1 1"),
    ("lawi_960",  "E x E E x i E E E x 1 1 1", "E 1 E E 1 i E E E 1 1 1 1"),
    ("law_114",   "E y E E y 1 E E E y x 1 1", "E x E E x 1 E E E x x 1 1"),
    ("lawi_1156", "E i E E i 1 E E E i i 1 1", "E x E E x 1 E E E x i 1 1"),
    ("law_115",   "E y E E y x E E E y y 1 1", "E x E E x x E E E x y 1 1"),
    ("lawi_1172", "E i E E i x E E E i i 1 1", "E x E E x x E E E x i 1 1"),
]

FOUR_FLAT_ZERO_LAWS = [
    ("lawi_86",   "E 1 E x E E x E i 1 1",     "E 1 i"),
    ("lawi_1161", "E 1 E E i i E E E i i x 1", "E 1 E E i x E E E i x x 1"),
    ("lawi_1162", "E x E E i i E E E i i x 1", "E x E E i x E E E i x x 1"),
    ("lawi_1165", "E i E E i i E E E i i x 1", "E i E E i x E E E i x x 1"),
]


# ------------------------------------------------------------------ Log-site classification

def test_infer_tree_sort_sheet_vs_flat():
    assert infer_tree_sort(ONE) == "sheet"
    assert infer_tree_sort(I_LEAF) == "sheet"
    assert infer_tree_sort(EML(x, ONE)) == "sheet"
    assert infer_tree_sort(x) == "flat"
    assert infer_tree_sort(x, var_sorts={"x": "sheet"}) == "sheet"
    assert infer_tree_sort(EML(ONE, x)) == "flat"


def test_log_site_classification_sheet_needs_no_guard():
    # L(exp(x)) = E 1 (E (E 1 (E x 1)) 1): both Log sites are Sheet (sheet_exp)
    tree = L(EML(x, ONE))
    sites = classify_log_sites(tree)
    assert len(sites) == 2
    assert all(s.sort == "sheet" and s.kind == "sheet_exp" and not s.needs_guard for s in sites)
    assert len(sheet_log_sites(tree)) == 2
    assert len(flat_log_sites(tree)) == 0

    # L(x) = E 1 (E (E 1 x) 1): inner Log site is x (Flat unless x typed Sheet), outer is Sheet
    lx = L(x)
    assert len(sheet_log_sites(lx)) == 1
    assert len(flat_log_sites(lx)) == 1
    assert len(flat_log_sites(lx, var_sorts={"x": "sheet"})) == 0


def test_law_log_site_summary_matched_vs_unmatched_flat_sites():
    # law_0: R(y, x) = L(x) -> only Sheet exp sites + matched var x site
    s0 = summarize_law_log_sites(parse_prefix("E y E E y x 1"), parse_prefix("E 1 E E 1 x 1"))
    assert s0["sheet_log_sites"] == 2
    assert s0["flat_additive_sites"] == 0
    assert not s0["guards_needed_at_flat_sites"]

    # law_56: flat additive site (E 1 x) appears identically on both sides -> cancels syntactically
    s56 = summarize_law_log_sites(
        parse_prefix("E y E E x E E 1 E 1 x 1 1"),
        parse_prefix("E 1 E E x E E y E 1 x 1 1"),
    )
    assert s56["flat_additive_sites"] == 2
    assert len(s56["unmatched_flat_additive_sites"]) == 0
    assert not s56["guards_needed_at_flat_sites"]

    # The 4 accidental-sheet-zero laws have unmatched Flat additive sites with may_hit_sheet_zero=True
    for name, l, r in FOUR_FLAT_ZERO_LAWS:
        summ = summarize_law_log_sites(parse_prefix(l), parse_prefix(r))
        assert summ["guards_needed_at_flat_sites"], name
        assert len(summ["accidental_sheet_zero_sites"]) >= 1, name

    # All 7 E-007 laws have unmatched Flat additive sites
    for name, l, r in E007_LAWS:
        summ = summarize_law_log_sites(parse_prefix(l), parse_prefix(r))
        assert summ["guards_needed_at_flat_sites"], name
        assert len(summ["unmatched_flat_additive_sites"]) >= 1, name


def test_i_tree_covering_duality():
    """Under Tree.evalR, neg_i_tree evaluates to Sheet(+i*pi/2) (+i),
    while flat-plane i_compact_tree wraps to Sheet(-i*pi/2) (-i)."""
    tr_pos = eval_covering(neg_i_tree(), {})
    tr_neg = eval_covering(i_compact_tree(), {})
    assert tr_pos.value.is_sheet and tr_neg.value.is_sheet
    assert abs(tr_pos.value.val - 1j * (math.pi / 2.0)) < 1e-12
    assert abs(tr_pos.value.proj() - 1j) < 1e-12
    assert abs(tr_neg.value.val - (-1j * (math.pi / 2.0))) < 1e-12
    assert abs(tr_neg.value.proj() - (-1j)) < 1e-12


# ------------------------------------------------------------------ Ruler separation & guards

def test_ruler_strictly_separates_flat_and_staircase_semantics():
    lhs, rhs = L(EML(x, ONE)), x
    flat_rule = ruler.Rule(lhs, rhs, ("strip", "pos_real", "neg_real"), name="flat_k2", semantics=SEMANTICS_FLAT)
    stair_rule = ruler.Rule(lhs, rhs, ruler.STAIRCASE_STRATA, name="stair_k2", semantics=SEMANTICS_STAIRCASE)

    # Flat rule cannot run in staircase e-graph
    with pytest.raises(ValueError, match="must stay separate"):
        ruler.derivable_staircase(lhs, rhs, [flat_rule], ruler.Budget())

    # Staircase rule cannot run in flat e-graph
    with pytest.raises(ValueError, match="must stay separate"):
        ruler.derivable(lhs, rhs, ALL_FLAT, [stair_rule], ruler.Budget())

    # Flat Lean theorem (kind="eq") cannot bind a staircase rule
    flat_lean = lean_laws.lookup(lhs, rhs)
    if flat_lean is not None:
        with pytest.raises(ValueError, match="staircase"):
            ruler.Rule(lhs, rhs, ruler.STAIRCASE_STRATA, lean=flat_lean, semantics=SEMANTICS_STAIRCASE)


def test_staircase_sheet_sites_require_no_guard_in_ruler():
    # law_6: L(exp(x)) = x. Flat needs strip guard; staircase has 0 Flat sites -> free=True!
    lhs, rhs = L(EML(x, ONE)), x
    flat_k2 = ruler.Rule(lhs, rhs, ("strip", "pos_real", "neg_real"), semantics=SEMANTICS_FLAT)
    stair_k2, meta = ruler.staircase_rule_from_trees(lhs, rhs, name="cov_law_6", flat_label="strip", wide=30)

    assert not flat_k2.free
    assert stair_k2.semantics == SEMANTICS_STAIRCASE
    assert stair_k2.free
    assert stair_k2.sheet_log_sites == 2
    assert not stair_k2.guards_needed_at_flat_sites
    assert meta["flat_label"] == "strip"
    assert meta["staircase_label"] == "staircase_lifted_global"

    # Flat fails to derive L(exp(L(x))) = L(x) on ALL_FLAT due to missing strip/imag guard
    ok_flat, st_flat = ruler.derivable(L(EML(L(x), ONE)), L(x), ALL_FLAT, [flat_k2], ruler.Budget())
    assert not ok_flat and st_flat.blocked_guard > 0 and st_flat.semantics == SEMANTICS_FLAT

    # Staircase derives L(exp(L(x))) = L(x) globally with zero branch guards!
    ok_st, st_st = ruler.derivable_staircase(L(EML(L(x), ONE)), L(x), [stair_k2], ruler.Budget())
    assert ok_st and st_st.semantics == SEMANTICS_STAIRCASE and st_st.sheet_sites_unguarded > 0

    # law_0: R(y, x) = L(x) lifts to free staircase rule and derives R(exp(x), y) = L(y)
    l0, r0 = parse_prefix("E y E E y x 1"), parse_prefix("E 1 E E 1 x 1")
    stair_r0, meta0 = ruler.staircase_rule_from_trees(l0, r0, name="cov_law_0", flat_label="real-line", wide=30)
    assert stair_r0.free and meta0["flat_label"] == "real-line" and meta0["staircase_label"] == "staircase_lifted_global"
    ex = EML(x, ONE)
    ok0, st0 = ruler.derivable_staircase(EML(ex, EML(EML(ex, y), ONE)), L(y), [stair_r0], ruler.Budget())
    assert ok0 and st0.semantics == SEMANTICS_STAIRCASE


def test_e007_seven_laws_stay_rejected_in_ruler():
    for name, l_str, r_str in E007_LAWS:
        lhs, rhs = parse_prefix(l_str), parse_prefix(r_str)
        rule, meta = ruler.staircase_rule_from_trees(lhs, rhs, name=name, flat_label="real-line", wide=600)
        assert rule.profile == (), name
        assert not rule.free, name
        assert rule.dirs == (), name
        assert str(meta["staircase_label"]).startswith("staircase_rejected:"), (name, meta)
        ok, _ = ruler.derivable_staircase(lhs, rhs, [rule], ruler.Budget())
        assert not ok, name


# ------------------------------------------------------------------ Certify & Lean artifact checks

def test_certify_laws_staircase_emits_guards_only_at_flat_sites():
    # Sheet-only law_6 emits 0 guards in staircase mode
    src6, desc6, summ6 = certify_laws.theorem_staircase("cov_law_6", L(EML(x, ONE)), x, allow_flat_zero_guards=True)
    assert "Tree.evalR" in src6
    assert "(g0 :" not in src6
    assert "0 guards" in desc6
    assert summ6["sheet_log_sites"] == 2

    # Unmatched Flat-site accidental-zero lawi_86 emits 1 Flat-site guard only when allowed
    l86, r86 = parse_prefix("E 1 E x E E x E i 1 1"), parse_prefix("E 1 i")
    src86_u, _, _ = certify_laws.theorem_staircase("cov_lawi_86", l86, r86, allow_flat_zero_guards=False)
    src86_g, desc86_g, _ = certify_laws.theorem_staircase("cov_lawi_86", l86, r86, allow_flat_zero_guards=True)
    assert "(g0 :" not in src86_u
    assert "(g0 :" in src86_g and "Flat-site" in desc86_g


def test_lean_covering_laws_artifact_and_audit_json():
    cov_index = ROOT / "lean" / "EML" / "CoveringLaws.lean"
    cov_dir = ROOT / "lean" / "EML" / "CoveringLaws"
    audit_path = ROOT / "docs" / "research" / "STAIRCASE_LAW_ENGINE.json"
    if not cov_index.exists() or not audit_path.exists():
        pytest.skip("CoveringLaws artifact not yet generated")

    basic_src = (cov_dir / "Basic.lean").read_text(encoding="utf-8")
    assert "theorem iStaircaseTree_evalR" in basic_src
    assert "theorem lawi_86_unconditional_false" in basic_src
    assert not re.search(r"\bsorry\b|\badmit\b", basic_src)

    part_files = sorted(cov_dir.glob("Part*.lean"))
    assert len(part_files) >= 1
    proved_names: set[str] = set()
    for pf in part_files:
        txt = pf.read_text(encoding="utf-8")
        assert not re.search(r"\bsorry\b|\badmit\b", txt), pf.name
        assert "Tree.evalR" in txt
        for m in re.finditer(r"^theorem (cov_\S+)\b", txt, re.M):
            proved_names.add(m.group(1))

    assert len(proved_names) == 668
    for name, _, _ in E007_LAWS:
        assert f"cov_{name}" not in proved_names, f"E-007 law {name} must stay rejected!"

    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    assert audit["probe_lifted_laws"] == 668
    assert audit["lean_evalR_unconditional"]["proved"] == 664
    assert audit["lean_evalR_unconditional"]["failed"] == 4
    assert audit["lean_evalR_flat_site_guarded"]["proved"] == 668
    assert audit["lean_evalR_flat_site_guarded"]["proved_unconditional"] == 664
    assert audit["lean_evalR_flat_site_guarded"]["proved_flat_guarded"] == 4
    assert audit["lean_evalR_flat_site_guarded"]["failed"] == 0
    assert audit["e007_lean_rejection_check"]["unconditional_proved"] == 0
    assert audit["e007_lean_rejection_check"]["unconditional_rejected"] == 7
    assert audit["e007_lean_rejection_check"]["flat_guarded_proved"] == 0
    assert audit["e007_lean_rejection_check"]["flat_guarded_rejected"] == 7
    assert set(audit["lean_evalR_flat_site_guarded"]["axioms_used"]) <= certify_laws.ALLOWED_AXIOMS
