"""Reproducible algebra, finite counter-model, and FSQ e-graph analysis for the EML Wilkie frontier.

Run from the repository root with:
    PYTHONPATH=. .venv/bin/python experiments/wilkie_frontier/run_wilkie_frontier.py
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = Path(__file__).resolve().parent
REPORT_JSON = ROOT / "docs/research/EML_WILKIE_FINITE_BASIS.json"

LAW10Z_LHS = "eml(eml(1, eml(eml(1, eml(z, y)), 1)), x)"
LAW10Z_RHS = "eml(eml(1, eml(eml(1, eml(z, x)), 1)), y)"
UNDECIDED_W6 = [
    "law_48", "law_53", "law_55", "law_58", "law_59",
    "law_60", "law_61", "law_77", "law_80", "law_111",
]
DISTRIBUTIVE_N6 = ["law_63", "law_114", "law_115"]
AFF_DIST_N7 = [
    "law7_739", "law7_740", "law7_1135", "law7_1136", "law7_1137", "law7_1138",
    "law7_1139", "law7_1140", "law7_1141", "law7_1142", "law7_1167", "law7_1168",
    "law7_1169", "law7_1170", "law7_1171", "law7_1172", "law7_1173",
]
UNDERFLOW_PHANTOMS_N7 = ["law7_1222", "law7_1223", "law7_1224", "law7_1225"]
LEAN_DIST_N7_TARGETS = ["law7_638", "law7_739", "law7_1135", "law7_1167"]


def parse_term(s: str) -> Any:
    s = s.strip()
    if s in ("1", "x", "y", "z"):
        return s
    if not (s.startswith("eml(") and s.endswith(")")):
        raise ValueError(f"Unexpected term: {s}")
    inner = s[4:-1]
    depth = 0
    for i, ch in enumerate(inner):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == "," and depth == 0:
            return ("eml", parse_term(inner[:i]), parse_term(inner[i + 1 :]))
    raise ValueError(f"Unbalanced term: {s}")


# --- Exact free-algebra normalizer for V_AbBij (Abelian group + free bijection h) ---

def _norm_lin(d: dict[Any, int]) -> tuple[tuple[Any, int], ...]:
    return tuple(
        sorted(
            ((k, v) for k, v in d.items() if v != 0),
            key=lambda kv: (0, kv[0]) if isinstance(kv[0], str) else (1, repr(kv[0])),
        )
    )


def _add_lin(a: tuple, b: tuple, sign: int = 1) -> tuple:
    d = dict(a)
    for k, v in b:
        d[k] = d.get(k, 0) + sign * v
    return _norm_lin(d)


def _apply_h(e: tuple) -> tuple:
    if len(e) == 1 and e[0][1] == 1 and isinstance(e[0][0], tuple) and e[0][0][0] == "hi":
        return e[0][0][1]
    return ((("h", e), 1),)


def _apply_hi(e: tuple) -> tuple:
    if len(e) == 1 and e[0][1] == 1 and isinstance(e[0][0], tuple) and e[0][0][0] == "h":
        return e[0][0][1]
    return ((("hi", e), 1),)


def eval_abbij(node: Any) -> tuple:
    """Exact normal form in the free algebra of V_AbBij: a * b = h^{-1}(h(h(a)) - b), 1 = 0."""
    if node == "1":
        return ()
    if isinstance(node, str):
        return ((node, 1),)
    return _apply_hi(_add_lin(_apply_h(_apply_h(eval_abbij(node[1]))), eval_abbij(node[2]), -1))


def is_abbij_identity(lhs: str, rhs: str) -> bool:
    return eval_abbij(parse_term(lhs)) == eval_abbij(parse_term(rhs))


# --- Exact free-algebra normalizer for V_AbBij + Partial Homogeneity Hom(h) ---

def _atom_exp(atom: Any) -> tuple:
    if isinstance(atom, tuple) and atom[0] == "h":
        return atom[1]
    return ((("hi", ((atom, 1),)), 1),)


def _shift_atom_hom(atom: Any, s: tuple) -> tuple:
    if not s:
        return ((atom, 1),)
    if isinstance(atom, tuple) and atom[0] == "h":
        return _apply_h_hom(_add_lin(atom[1], s, 1))
    return ((("h", _add_lin(s, ((("hi", ((atom, 1),)), 1),), 1)), 1),)


def _apply_h_hom(e: tuple) -> tuple:
    if len(e) == 1 and e[0][1] == 1 and isinstance(e[0][0], tuple) and e[0][0][0] == "hi":
        return e[0][0][1]
    for k, v in e:
        if v == 1 and isinstance(k, tuple) and k[0] == "hi":
            inner = k[1]
            s = _add_lin(e, ((k, 1),), -1)
            if len(inner) >= 2:
                res: tuple = ()
                for ak, av in inner:
                    term = _shift_atom_hom(ak, s)
                    res = _add_lin(res, tuple((tk, tv * av) for tk, tv in term), 1)
                return res
    return ((("h", e), 1),)


def _apply_hi_hom(e: tuple) -> tuple:
    if len(e) == 1 and e[0][1] == 1 and isinstance(e[0][0], tuple) and e[0][0][0] == "h":
        return e[0][0][1]
    if len(e) >= 2:
        exps = [_atom_exp(k) for k, _ in e]
        best = None
        for A0 in exps:
            negA0 = tuple((ak, -av) for ak, av in A0)
            shifted: tuple = ()
            for k, v in e:
                term = _shift_atom_hom(k, negA0)
                shifted = _add_lin(shifted, tuple((tk, tv * v) for tk, tv in term), 1)
            key = repr(shifted)
            if best is None or key < best[0]:
                best = (key, A0, shifted)
        assert best is not None
        _, A0, shifted = best
        return _add_lin(A0, ((("hi", shifted), 1),), 1)
    return ((("hi", e), 1),)


def eval_abbij_hom(node: Any) -> tuple:
    """Exact normal form in V_AbBij + partial scaling homogeneity Hom(h)."""
    if node == "1":
        return ()
    if isinstance(node, str):
        return ((node, 1),)
    return _apply_hi_hom(_add_lin(_apply_h_hom(_apply_h_hom(eval_abbij_hom(node[1]))), eval_abbij_hom(node[2]), -1))


def is_abbij_hom_identity(lhs: str, rhs: str) -> bool:
    return eval_abbij_hom(parse_term(lhs)) == eval_abbij_hom(parse_term(rhs))


def build_z2_id_magma() -> list[list[int]]:
    """Order-2 affine-bijection magma on (Z/2Z, +, 0) with h = id: op(y, x) = y ^ x."""
    return [[y ^ x for x in range(2)] for y in range(2)]


def verify_lean_distributive_parity(r7_map: dict[str, dict]) -> dict[str, Any]:
    lean_text = (ROOT / "lean/EML/DistributiveFrontier.lean").read_text()
    norm_lean = re.sub(r"\s+", " ", lean_text)
    checked = []
    mismatches = []
    for name in LEAN_DIST_N7_TARGETS:
        r = r7_map[name]
        lhs_s = term_to_lean(parse_term(r["lhs"]))
        rhs_s = term_to_lean(parse_term(r["rhs"]))
        lhs_top = lhs_s[1:-1] if (lhs_s.startswith("(") and lhs_s.endswith(")")) else lhs_s
        rhs_top = rhs_s[1:-1] if (rhs_s.startswith("(") and rhs_s.endswith(")")) else rhs_s
        expected = f"def {name} : Law := ({lhs_top}, {rhs_top})"
        if expected in norm_lean:
            checked.append(name)
        else:
            mismatches.append({"rule": name, "expected": expected})
    return {"checked": len(checked), "mismatches": mismatches}


# --- Finite magma evaluator & counter-models ---

def eval_magma(node: Any, env: dict[str, int], op: list[list[int]], c1: int = 0) -> int:
    if node == "1":
        return c1
    if isinstance(node, str):
        return env[node]
    return op[eval_magma(node[1], env, op, c1)][eval_magma(node[2], env, op, c1)]


def holds_2var(lhs: Any, rhs: Any, op: list[list[int]], c1: int = 0) -> tuple[bool, tuple[int, int] | None]:
    n = len(op)
    for x in range(n):
        for y in range(n):
            env = {"x": x, "y": y}
            if eval_magma(lhs, env, op, c1) != eval_magma(rhs, env, op, c1):
                return False, (x, y)
    return True, None


def holds_3var(lhs: Any, rhs: Any, op: list[list[int]], c1: int = 0) -> tuple[bool, tuple[int, int, int] | None]:
    n = len(op)
    for x in range(n):
        for y in range(n):
            for z in range(n):
                env = {"x": x, "y": y, "z": z}
                if eval_magma(lhs, env, op, c1) != eval_magma(rhs, env, op, c1):
                    return False, (x, y, z)
    return True, None


def build_sts9_loop() -> list[list[int]]:
    """Order-10 Steiner loop on {0} U AG(2, 3)."""
    pts = [(a, b) for a in range(3) for b in range(3)]
    pt_idx = {p: i + 1 for i, p in enumerate(pts)}
    L = [[0] * 10 for _ in range(10)]
    for i in range(10):
        L[0][i] = i
        L[i][0] = i
        L[i][i] = 0
    for i, p in enumerate(pts):
        for j, q in enumerate(pts):
            if i != j:
                L[i + 1][j + 1] = pt_idx[((-p[0] - q[0]) % 3, (-p[1] - q[1]) % 3)]
    return L


def build_sts9_magma(h: list[int] | None = None) -> list[list[int]]:
    L = build_sts9_loop()
    if h is None:
        h = [1, 0, 3, 2, 4, 5, 6, 7, 8, 9]
    assert all(h[h[i]] == i for i in range(10)), "h must be an involution"
    return [[h[L[y][x]] for x in range(10)] for y in range(10)]


def build_z4_swap_magma() -> list[list[int]]:
    """Order-4 Abelian-Inversion magma on (Z/4Z, +, 0) with transposition swap23 = (2 3)."""
    swap23 = [0, 1, 3, 2]
    return [[swap23[(y - x) % 4] for x in range(4)] for y in range(4)]


def term_to_lean(node: Any) -> str:
    if node == "1":
        return ".one"
    if node == "x":
        return "(.var 0)"
    if node == "y":
        return "(.var 1)"
    if node == "z":
        return "(.var 2)"
    return f"(.eml {term_to_lean(node[1])} {term_to_lean(node[2])})"


def verify_lean_law_parity(r6_map: dict[str, dict]) -> dict[str, Any]:
    """Verify every law definition in lean/EML/WilkieFrontier.lean matches laws/rules_n6_xy.json."""
    lean_text = (ROOT / "lean/EML/WilkieFrontier.lean").read_text()
    # Collapse whitespace for canonical comparison
    norm_lean = re.sub(r"\s+", " ", lean_text)
    checked = []
    mismatches = []
    targets = [f"law_{i}" for i in range(17)] + UNDECIDED_W6 + DISTRIBUTIVE_N6
    for name in targets:
        r = r6_map[name]
        lean_name = name.replace("_", "")
        lhs_s = term_to_lean(parse_term(r["lhs"]))
        rhs_s = term_to_lean(parse_term(r["rhs"]))
        # Strip outer parens on top-level .eml or .var matching our Lean file formatting
        lhs_top = lhs_s[1:-1] if (lhs_s.startswith("(") and lhs_s.endswith(")")) else lhs_s
        rhs_top = rhs_s[1:-1] if (rhs_s.startswith("(") and rhs_s.endswith(")")) else rhs_s
        expected = f"def {lean_name} : Law := ({lhs_top}, {rhs_top})"
        if expected in norm_lean:
            checked.append(name)
        else:
            mismatches.append({"rule": name, "expected": expected})
    # Also check law10z
    l10z_l = term_to_lean(parse_term(LAW10Z_LHS))[1:-1]
    l10z_r = term_to_lean(parse_term(LAW10Z_RHS))[1:-1]
    exp_10z = f"def law10z : Law := ({l10z_l}, {l10z_r})"
    if exp_10z in norm_lean:
        checked.append("law_10_z")
    else:
        mismatches.append({"rule": "law_10_z", "expected": exp_10z})
    return {"checked": len(checked), "mismatches": mismatches}


def main() -> None:
    r6 = json.loads((ROOT / "laws/rules_n6_xy.json").read_text())
    r7 = json.loads((ROOT / "laws/rules_n7_xy.json").read_text())
    wfc = json.loads((ROOT / "docs/research/WILKIE_FINITE_COUNTERMODELS.json").read_text())
    tb = json.loads((ROOT / "docs/research/FSQ_TRACK_B_EGRAPH.json").read_text())

    r6_map = {r["name"]: r for r in r6}
    r7_map = {r["name"]: r for r in r7}
    w6_all = [item["rule"] for item in wfc["results"]]
    b6_derived = set(tb["corpora"]["6"]["runs"]["both_2"]["derived_names"])
    surv123 = tb["corpora"]["7"]["runs"]["both_2"]["wilkie_survivors"]

    # 1. V_AbBij exact free-algebra classification
    n6_abbij = [r["name"] for r in r6 if is_abbij_identity(r["lhs"], r["rhs"])]
    n6_dist = [r["name"] for r in r6 if not is_abbij_identity(r["lhs"], r["rhs"])]
    n7_abbij = [r["name"] for r in r7 if is_abbij_identity(r["lhs"], r["rhs"])]
    n7_dist = [r["name"] for r in r7 if not is_abbij_identity(r["lhs"], r["rhs"])]
    w6_abbij = [n for n in w6_all if is_abbij_identity(r6_map[n]["lhs"], r6_map[n]["rhs"])]
    w7_abbij = [n for n in surv123 if is_abbij_identity(r7_map[n]["lhs"], r7_map[n]["rhs"])]

    # 2. STS(9) h=(0 1)(2 3) counter-model verification
    op_sts2 = build_sts9_magma([1, 0, 3, 2, 4, 5, 6, 7, 8, 9])
    op_sts3 = build_sts9_magma([1, 0, 3, 2, 5, 4, 6, 7, 8, 9])

    sts2_le5_fails = [
        r["name"] for r in r6 if r["size"] <= 5 and not holds_2var(parse_term(r["lhs"]), parse_term(r["rhs"]), op_sts2)[0]
    ]
    sts2_l10z_ok, sts2_l10z_wit = holds_3var(parse_term(LAW10Z_LHS), parse_term(LAW10Z_RHS), op_sts2)
    sts2_w6_witnesses = {}
    for name in UNDECIDED_W6:
        ok, wit = holds_2var(parse_term(r6_map[name]["lhs"]), parse_term(r6_map[name]["rhs"]), op_sts2)
        assert not ok and wit is not None
        sts2_w6_witnesses[name] = list(wit)
    sts2_n6_size6_fails = [
        r["name"] for r in r6 if r["size"] == 6 and not holds_2var(parse_term(r["lhs"]), parse_term(r["rhs"]), op_sts2)[0]
    ]
    sts2_w7_fails = [
        n for n in surv123 if not holds_2var(parse_term(r7_map[n]["lhs"]), parse_term(r7_map[n]["rhs"]), op_sts2)[0]
    ]
    sts3_w7_fails = [
        n for n in surv123 if not holds_2var(parse_term(r7_map[n]["lhs"]), parse_term(r7_map[n]["rhs"]), op_sts3)[0]
    ]
    sts2_n7_all_fails = sum(
        1 for r in r7 if not holds_2var(parse_term(r["lhs"]), parse_term(r["rhs"]), op_sts2)[0]
    )
    sts3_n7_all_fails = sum(
        1 for r in r7 if not holds_2var(parse_term(r["lhs"]), parse_term(r["rhs"]), op_sts3)[0]
    )

    # 3. ZMod 4 swap23 counter-model verification
    op_z4 = build_z4_swap_magma()
    z4_abbij_n6_fails = [
        n for n in n6_abbij if not holds_2var(parse_term(r6_map[n]["lhs"]), parse_term(r6_map[n]["rhs"]), op_z4)[0]
    ]
    z4_dist_n6_witnesses = {}
    for n in n6_dist:
        ok, wit = holds_2var(parse_term(r6_map[n]["lhs"]), parse_term(r6_map[n]["rhs"]), op_z4)
        assert not ok and wit is not None
        z4_dist_n6_witnesses[n] = list(wit)
    z4_abbij_n7_fails = sum(
        1 for n in n7_abbij if not holds_2var(parse_term(r7_map[n]["lhs"]), parse_term(r7_map[n]["rhs"]), op_z4)[0]
    )
    z4_dist_n7_falsified = sum(
        1 for n in n7_dist if not holds_2var(parse_term(r7_map[n]["lhs"]), parse_term(r7_map[n]["rhs"]), op_z4)[0]
    )

    # 4. Summarize saved FSQ e-graph runs
    egraph_summary = {}
    for fname in [
        "n6_both_below_s3.json",
        "n6_both_below_s4.json",
        "n6_both_loo_s2.json",
        "n6_both_loo_s3.json",
        "n6_both_minimise_s2.json",
        "n6_both_minimise_s3.json",
        "n7_wilkie123_below_s3.json",
        "n7_wilkie123_plus_l10z_s2.json",
        "n7_wilkie123_plus_l10z_s3.json",
    ]:
        p = OUT_DIR / fname
        if p.exists():
            d = json.loads(p.read_text())
            jobs = d.get("jobs", [])
            entry = {
                "wall_secs": round(d.get("wall_secs", 0.0), 3),
                "jobs": len(jobs),
                "derived": sum(1 for j in jobs if j.get("derived")),
                "unsound_merges": sum(j.get("unsound_merges", 0) for j in jobs),
                "stops": dict(Counter(j.get("stop") for j in jobs)),
            }
            if "wilkie123" in fname:
                wjobs = [j for j in jobs if j["name"] in set(surv123)]
                entry["wilkie_derived_of_123"] = sum(1 for j in wjobs if j.get("derived"))
                entry["wilkie_remaining_of_123"] = sum(1 for j in wjobs if not j.get("derived"))
                entry["wilkie_total_collapsed_of_373"] = 250 + entry["wilkie_derived_of_123"]
                entry["wilkie_stops"] = dict(Counter(j.get("stop") for j in wjobs))
            egraph_summary[fname.replace(".json", "")] = entry

    # 5. Lean law syntactic parity check
    parity = verify_lean_law_parity(r6_map)
    dist_parity = verify_lean_distributive_parity(r7_map)

    # 6. Distributive frontier exact classification (V_AbBij + Hom(h), V_AffBij, Z2Id, underflow phantoms)
    all_dist = [r6_map[n] for n in n6_dist] + [r7_map[n] for n in n7_dist]
    hom_proved = [r["name"] for r in all_dist if is_abbij_hom_identity(r["lhs"], r["rhs"])]
    hom_escaped = [r["name"] for r in all_dist if not is_abbij_hom_identity(r["lhs"], r["rhs"])]
    op_z2 = build_z2_id_magma()
    z2_holds_aff17 = [n for n in AFF_DIST_N7 if holds_2var(parse_term(r7_map[n]["lhs"]), parse_term(r7_map[n]["rhs"]), op_z2)[0]]
    schema_b_names = [r["name"] for r in all_dist if r["name"] not in set(AFF_DIST_N7) and r["name"] not in set(UNDERFLOW_PHANTOMS_N7)]
    z2_falsifies_schema_b = [
        n for n in schema_b_names
        if not holds_2var(
            parse_term((r6_map[n] if n in r6_map else r7_map[n])["lhs"]),
            parse_term((r6_map[n] if n in r6_map else r7_map[n])["rhs"]),
            op_z2,
        )[0]
    ]

    summary = {
        "date": "2026-12-30",
        "variety_V_AbBij": {
            "axioms": ["law_0", "law_1", "law_6", "law_10_z"],
            "law_10_z": {"lhs": LAW10Z_LHS, "rhs": LAW10Z_RHS, "size": 5, "variables": 3, "complex_scope": "global_flat_nonzero"},
            "n6_total": len(r6),
            "n6_in_V_AbBij": len(n6_abbij),
            "n6_escaping_V_AbBij": n6_dist,
            "n6_wilkie29_in_V_AbBij": len(w6_abbij),
            "n7_total": len(r7),
            "n7_in_V_AbBij": len(n7_abbij),
            "n7_escaping_V_AbBij_count": len(n7_dist),
            "n7_escaping_V_AbBij_labels": dict(Counter(r7_map[n]["label"] for n in n7_dist)),
            "n7_wilkie123_in_V_AbBij": len(w7_abbij),
        },
        "countermodel_STS9": {
            "order": 10,
            "h_twist": [1, 0, 3, 2, 4, 5, 6, 7, 8, 9],
            "holds_all_17_size_le5": len(sts2_le5_fails) == 0,
            "size_le5_fails": sts2_le5_fails,
            "law_10_z_holds": sts2_l10z_ok,
            "law_10_z_witness": list(sts2_l10z_wit) if sts2_l10z_wit else None,
            "undecided_w6_falsified_count": len(sts2_w6_witnesses),
            "undecided_w6_witnesses": sts2_w6_witnesses,
            "size6_total_falsified": len(sts2_n6_size6_fails),
            "n7_wilkie123_falsified_h2swap": len(sts2_w7_fails),
            "n7_wilkie123_falsified_h3swap": len(sts3_w7_fails),
            "n7_all_falsified_h2swap": sts2_n7_all_fails,
            "n7_all_falsified_h3swap": sts3_n7_all_fails,
        },
        "countermodel_Z4Swap": {
            "order": 4,
            "swap23": [0, 1, 3, 2],
            "n6_V_AbBij_fails": z4_abbij_n6_fails,
            "n7_V_AbBij_fails": z4_abbij_n7_fails,
            "n6_distributive_falsified_count": len(z4_dist_n6_witnesses),
            "n6_distributive_witnesses": z4_dist_n6_witnesses,
            "n7_distributive_falsified_count": z4_dist_n7_falsified,
            "n7_distributive_total": len(n7_dist),
        },
        "size6_wilkie29_resolution": {
            "law_7_8_9": "Independent of smaller global {law_1..law_5} via infinite N magma (WilkieMagma.lean); derived from {law_0, law_1} or {law_1, law_6} and in every finite magma.",
            "law_12_13": "Independent of {law_0..law_6} via k=3 magma (WILKIE_FINITE_COUNTERMODELS.md); law_13 is proved implied by {law_0, law_1, law_6, law_10} (EML.WilkieFrontier).",
            "law_32_to_45": f"All {len([n for n in b6_derived if int(n.split('_')[1]) in range(32, 46)])}/14 derived from size<=5 in FSQ dual-partition e-graph (both_1/both_2, 0 unsound merges) and valid in V_AbBij.",
            "law_48_to_111_undecided10": "All 10/10 proved independent of ALL 17 size<=5 rules (law_0..law_16, even unconditionally) via STS(9) Fin 10 counter-model in EML.WilkieFrontier, AND all 10/10 proved entailed by the 4 axioms {law_0, law_1, law_6, law_10_z}.",
        },
        "fsq_egraph_runs": egraph_summary,
        "distributive_frontier": {
            "total_escaping_V_AbBij": len(all_dist),
            "true_distributive_proved_by_V_AbBij_plus_Hom": len(hom_proved),
            "escaping_V_AbBij_plus_Hom": hom_escaped,
            "underflow_phantoms_n7": UNDERFLOW_PHANTOMS_N7,
            "schema_A_V_AffBij_count": len(AFF_DIST_N7),
            "schema_B_Hom_count": len(schema_b_names),
            "z2_id_holds_schema_A": len(z2_holds_aff17),
            "z2_id_falsifies_schema_B": len(z2_falsifies_schema_b),
            "total_true_rules_classified_n6_plus_n7": f"{len(n6_abbij) + len(n7_abbij) + len(hom_proved)} / {len(r6) + len(r7) - len(UNDERFLOW_PHANTOMS_N7)}",
        },
        "lean_law_parity": parity,
        "lean_distributive_parity": dist_parity,
    }

    REPORT_JSON.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
