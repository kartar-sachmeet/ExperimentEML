"""Exp 8 symmetry thread: symmetries of the EML operator and of its laws.

1. Operator symmetries on random points with Arb balls (``eml.symmetry``):
   conjugation off / on the cut, left periodicity, right translation
   covariance (real and complex ``t`` with the unwinding number), the exp/Log
   swap ``dml = -eml o swap``; tree-level conjugation ``T(conj z) =
   conj T_low(z)`` (Lean ``EML.Symmetry.eval_conj``); constants of ``eml``
   versus ``dml``.
2. Symmetries of the law set: conjugation on ``laws/rules_n6_xy.json``
   (other branch) and on ``laws/rules_n6_xi.json`` (``i -> -i``); tree maps
   (renaming, mirror, ``x -> exp x``, ``x -> L x`` and their composites,
   specialisations) applied to every ``{1,x,y}`` rule, each image judged by
   the Exp 8 filter chain and tested for derivability from the basis.
3. Continuous groups: exhaustive U(1) census of ``{1,x}`` trees, diagonal
   U(1) / SO(2) / swap census of ``{1,x,y}`` trees, and the certified-gadget
   SO(2) invariant ``x^2 + y^2``.

Writes ``experiments/exp8_symmetry_summary.json`` and ``_output.log``.
Usage: ``.venv/bin/python experiments/exp8_symmetry.py [--quick]``.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eml import ruler, symmetry as S  # noqa: E402
from eml.lawlib import STRATA  # noqa: E402
from eml.tree import pretty  # noqa: E402

OUT = ROOT / "experiments" / "exp8_symmetry_summary.json"
LOG = ROOT / "experiments" / "exp8_symmetry_output.log"


class Tee:
    def __init__(self, path):
        self.f = open(path, "w")

    def __call__(self, *a):
        msg = " ".join(str(x) for x in a)
        print(msg, flush=True)
        self.f.write(msg + "\n")
        self.f.flush()


def transform_summary(recs: list, rules: list) -> dict:
    out = {}
    for tn in S.TRANSFORMS:
        rs = [r for r in recs if r["transform"] == tn]
        kinds = Counter(r["kind"] for r in rs)
        judged = [r for r in rs if r["kind"] == "judge"]
        alive = [r for r in judged if r.get("image_holds")]
        preserved = [r for r in alive if set(r["image_holds"]) >= set(r["holds"])]
        trans = Counter(f"{r['label']} -> {r.get('image_label')}" for r in judged)
        out[tn] = {
            "rules": len(rs),
            "kinds": dict(kinds),
            "images_judged": len(judged),
            "images_that_are_laws": len(alive),
            "images_not_laws": len(judged) - len(alive),
            "profile_preserved_or_grown": len(preserved),
            "image_is_a_basis_rule": sum(1 for r in rs if r.get("basis_match")
                                         and r["kind"] == "judge"),
            "derivable_from_basis": sum(1 for r in alive if r.get("derivable")),
            "not_derivable_within_budget": [
                {"rule": r["rule"], "lhs": pretty(r["lhs"]), "rhs": pretty(r["rhs"]),
                 "image_holds": r["image_holds"], "stop": r.get("stop")}
                for r in alive if not r.get("derivable")],
            "label_transitions": dict(trans.most_common()),
        }
        if tn == "mirror":
            out[tn]["mirror_laws"] = [
                {"rule": r["rule"], "rule_label": r["label"], "lhs": pretty(r["lhs"]),
                 "rhs": pretty(r["rhs"]), "image_label": r["image_label"],
                 "basis_match": r.get("basis_match")} for r in alive]
            # orbits of the basis under <mirror> (mirror is an involution on trees):
            # connected components of rule -- basis_match(mirror(rule))
            names = [r.name for r in rules]
            parent = {n: n for n in names}

            def find(a):
                while parent[a] != a:
                    a = parent[a]
                return a
            pairs = [(r["rule"], r["basis_match"]) for r in rs if r.get("basis_match")]
            for a, b in pairs:
                parent[find(a)] = find(b)
            comps = Counter(find(n) for n in names)
            out[tn]["basis_pairs"] = pairs
            out[tn]["orbits_on_basis"] = {"orbits": len(comps),
                                          "sizes": dict(Counter(comps.values()))}
    return out


def main(quick: bool = False) -> dict:
    log = Tee(LOG)
    t0 = time.monotonic()
    summary: dict = {"grades": {
        "operator": "probe-true (Arb balls at random points); Lean for the clean statements",
        "law_maps": "probe-true (Exp 8 filter chain) and derivable within budget B",
        "continuous": "exhaustive enumeration with float screen + Arb (200-bit) re-verification"}}

    # ---------------------------------------------------------------- 1. operator
    log("== 1. operator symmetries (Arb, 160 bits)")
    op = S.operator_checks(100 if quick else 1000)
    for k, v in op.items():
        log(f"  {k:40} {v}")
    tc = S.tree_conj_checks(100 if quick else 1000)
    for k, v in tc.items():
        log(f"  tree conj [{k:7}] {v}")
    dual = S.dual_constant_sets(7 if quick else 9)
    log(f"  eml constants new per size: {dual['eml_new_values_per_size']}")
    log(f"  dml constants new per size: {dual['dml_new_values_per_size']}")
    log(f"  shared values: {dual['shared_values']} {dual['examples_shared']}; "
        f"dml = -eml value: {dual['dml_values_that_are_negated_eml_values']}")
    summary["operator"] = {"pointwise": op, "tree_conjugation": tc, "dual_constants": dual}

    # ---------------------------------------------------------------- 2. law set
    log("== 2. symmetries of the law set")
    rules = S.load_rules(ROOT / "laws" / "rules_n6_xy.json")
    rules_i = S.load_rules(ROOT / "laws" / "rules_n6_xi.json")
    cx = S.conj_action_xy(rules)
    log(f"  {{1,x,y}} rules holding with the other branch on all claimed strata: "
        f"{cx['hold_with_low_branch_on_all_claimed_strata']}/{cx['rules']}; "
        f"eval_conj checks {cx['eval_conj_checks']}")
    ci = S.conj_action_xi(rules_i[:200] if quick else rules_i)
    log(f"  {{1,x,i}} rules invariant under i -> -i: {ci['invariant_under_i_to_minus_i']}/"
        f"{ci['sound_at_probes']} (of {ci['rules']}); by label {ci['by_label']}")
    log(f"    -i with the other branch fails (must be 0): "
        f"{ci['rule_strata_failing_with_minus_i_and_low_branch']}")
    for u in ci["unsound_with_plus_i"]:
        log(f"    UNSOUND stored rule (fails with +i): {u['name']} {u['lhs']} = {u['rhs']} "
            f"claimed {u['holds']} fails on {u['fails_with_plus_i']} (Lean {u['lean_status']})")
    for f in ci["failures"][:10]:
        log(f"    not invariant: {f['name']} {f['lhs']} = {f['rhs']} holds {f['holds']} "
            f"fails with -i on {f['fails_with_minus_i']}")

    # concrete swap orbits (without renaming): a rule is swap-fixed if the
    # swapped pair is the same pair up to orientation
    fixed = 0
    for r in rules:
        a, b = S.TRANSFORMS["swap_xy"](r.lhs), S.TRANSFORMS["swap_xy"](r.rhs)
        fixed += {a, b} == {r.lhs, r.rhs}
    orbits = {
        "group": "S2 (x<->y) x Z2 (conjugation)",
        "rules": len(rules),
        "orbits_up_to_renaming": len({S.canonical_rule(r.lhs, r.rhs) for r in rules}),
        "concrete_swap_fixed": fixed,
        "concrete_orbits_under_swap": fixed + (len(rules) - fixed),
        "concrete_identities_in_swap_closure": fixed + 2 * (len(rules) - fixed),
        "conjugation_fixes_rule_statements": cx["hold_with_low_branch_on_all_claimed_strata"],
    }
    log(f"  orbits: {orbits}")

    sub = rules[:20] if quick else rules
    t = time.monotonic()
    recs = S.transform_images(sub)
    log(f"  judged {sum(r['kind'] == 'judge' for r in recs)} images in {time.monotonic() - t:.0f}s")
    t = time.monotonic()
    budget = ruler.Budget()
    S.derivability(recs, rules, budget)
    log(f"  derivability in {time.monotonic() - t:.0f}s, budget {budget.describe()}")
    ts = transform_summary(recs, rules)
    for tn, d in ts.items():
        log(f"  {tn:16} kinds {d['kinds']} laws {d['images_that_are_laws']}/{d['images_judged']} "
            f"profile kept {d['profile_preserved_or_grown']} derivable {d['derivable_from_basis']} "
            f"basis-match {d['image_is_a_basis_rule']}")
        log(f"  {'':16} transitions {d['label_transitions']}")
    log(f"  mirror pairs inside the basis: {ts['mirror']['basis_pairs']}; "
        f"orbits {ts['mirror']['orbits_on_basis']}")
    for m in ts["mirror"]["mirror_laws"]:
        log(f"    mirror law from {m['rule']} ({m['rule_label']} -> {m['image_label']}): "
            f"{m['lhs']} = {m['rhs']}")
    summary["law_set"] = {"conj_xy": cx, "conj_xi": ci, "orbits": orbits,
                          "transforms": ts, "budget": budget.describe(),
                          "rules_file": "laws/rules_n6_xy.json"}

    # ---------------------------------------------------------------- 3. continuous
    log("== 3. continuous groups")
    u1 = S.u1_census(5 if quick else 7)
    log(f"  U(1) on {{1,x}} n<={u1['max_size']}: {u1['classes_with_x_evaluable']} classes; "
        f"{u1['types']}")
    for k, v in u1["smallest_example"].items():
        log(f"    {k:40} size {v[0]}: {v[1]}")
    two = S.two_var_census(4 if quick else 6)
    log(f"  {{1,x,y}} n<={two['max_size']}: {two['classes']} classes")
    log(f"    diagonal U(1) (all): {two['diag_u1']}")
    log(f"    diagonal U(1) (uses x and y): {two['diag_u1_both_vars']}")
    log(f"    SO(2)-invariant non-constant: {two['so2_invariant_nonconstant']} "
        f"(float candidates {two['so2_float_candidates']})")
    log(f"    x<->y symmetric (uses both): {two['swap_symmetric_both_vars']} {two['swap_examples']}")
    so2 = S.check_so2_tree(S.so2_invariant_tree())
    log(f"  x^2 + y^2 from certified gadgets: {so2}")
    summary["continuous"] = {"u1_one_variable": u1, "two_variable": two,
                             "so2_gadget_invariant": so2}
    summary["seconds"] = round(time.monotonic() - t0, 1)
    OUT.write_text(json.dumps(summary, indent=2, default=str))
    log(f"done in {summary['seconds']}s -> {OUT.name}")
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    main(ap.parse_args().quick)
