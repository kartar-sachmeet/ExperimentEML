"""Exp 8 cross-reference with Fungrim (``eml/crossref.py``).

1. **Audit**: every ``Equal`` entry of Fungrim's elementary topics (exp, log,
   sine, sqrt, powers, atan, pi, imaginary unit) is checked at 30 digits
   under its own assumptions, at random and edge points, mismatches
   re-checked at 80 digits.
2. **EML sizes**: each elementary entry is compiled to EML with certified
   gadgets; formula and DAG sizes of both sides.
3. **Coverage**: entries small enough for the laws pipeline (both sides
   <= 7 internals) are judged and checked for derivability from the
   ``{1,x,y}`` and ``{1,x,i}`` rulebooks.
4. **Novelty screen** of our rules and schemas: does a rule follow from
   ``exp(Log u) = u`` and ``Log(exp u) = u (mod 2 pi i)`` alone?
5. **Conjectures**: Fungrim's statements equivalent to the Riemann
   hypothesis, with the constructs each needs beyond finite EML trees.

Fungrim is read from a local clone (``--fungrim``), parsed, never executed.
Writes ``exp8_crossref_summary.json``.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import crossref, laws, rulebook, ruler           # noqa: E402
from eml.canonical import deserialize                     # noqa: E402
from eml.tree import internal_count, pretty               # noqa: E402

HERE = Path(__file__).parent
ROOT = HERE.parent
SMALL = 7
JUDGE_MAX = 60
ELEMENTARY_HEADS = {"Exp", "Log", "Sqrt", "Pow", "Add", "Sub", "Mul", "Div", "Neg", "Sin", "Cos",
                    "Tan", "Atan", "Sinh", "Cosh", "Equal", "num", "sym", "Re", "Im", "Abs",
                    "Arg", "Conjugate", "And", "Or", "Not", "Element", "Less", "LessEqual",
                    "Greater", "GreaterEqual", "NotEqual", "ForElement", "All", "Exists",
                    "Equivalent", "Where", "Def", "Set", "Interval", "OpenInterval",
                    "ClosedInterval", "ClosedOpenInterval", "OpenClosedInterval", "Tuple",
                    "SetMinus", "ZZGreaterEqual", "str"}


def rules_from(path: Path) -> list:
    """Live rules only (``eml.rulebook.live``): refuted / stale records never
    enter the e-graph basis."""
    return [ruler.rule_from_record(r) for r in rulebook.live(path)]


def heads(e, acc):
    if isinstance(e, tuple) and e:
        if isinstance(e[0], str):
            acc.add(e[0] if e[0] != "sym" else f"sym:{e[1]}")
        for x in e[1:]:
            heads(x, acc)
    return acc


def rh_entries(root: Path) -> list:
    out = []
    for f in sorted((root / "pygrim" / "formulas").glob("*.py")):
        for e in crossref.parse_file(f):
            fm = e["formula"]
            if fm[0] == "Equivalent" and fm[1] == ("sym", "RiemannHypothesis"):
                hs = heads(fm[2], set())
                need = sorted(h for h in hs if not h.startswith("sym:") and h not in ELEMENTARY_HEADS)
                syms = sorted(h[4:] for h in hs if h.startswith("sym:") and h[4:] not in
                              {"s", "n", "x", "t", "k", "z", "Pi", "CC", "RR", "ConstE",
                               "ConstI", "True_", "False_"})
                out.append({"id": e.get("id"), "file": f.stem, "needs": need, "symbols": syms})
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fungrim", type=Path, required=True, help="local clone of fungrim")
    p.add_argument("--points", type=int, default=300)
    args = p.parse_args()
    t0 = time.monotonic()
    commit = subprocess.run(["git", "-C", str(args.fungrim), "log", "-1", "--format=%H %cd"],
                            capture_output=True, text=True).stdout.strip()
    entries = crossref.load(args.fungrim)
    print(f"Fungrim {commit}: {len(entries)} entries in {crossref.ELEMENTARY}")

    # 1. audit
    audits = {}
    for e in entries:
        audits[e["id"]] = crossref.audit(e, n=args.points)
    by_status = Counter(a["status"] for a in audits.values())
    by_topic = {}
    for e in entries:
        by_topic.setdefault(e["topic"], Counter())[audits[e["id"]]["status"]] += 1
    print("audit:", dict(by_status))
    unsupported = Counter(a.get("construct") for a in audits.values() if a["status"] == "unsupported")
    bad = [{"id": e["id"], "topic": e["topic"], **audits[e["id"]]} for e in entries
           if audits[e["id"]]["status"] == "counterexample"]

    # 2-3. EML translations
    xy = rules_from(ROOT / "laws" / "rules_n6_xy.json")
    xi_path = ROOT / "laws" / "rules_n6_xi.json"
    xi = rules_from(xi_path) if xi_path.exists() else []
    trans, why = [], Counter()
    for e in entries:
        try:
            pairs = crossref.translate(e)
        except crossref.Unsupported as u:
            why[str(u)] += 1
            continue
        for lhs, rhs in pairs:
            rec = {"id": e["id"], "topic": e["topic"], "audit": audits[e["id"]]["status"],
                   "lhs": crossref.size_report(lhs), "rhs": crossref.size_report(rhs),
                   "variables": e.get("variables", [])}
            big = max(rec["lhs"]["internals"], rec["rhs"]["internals"])
            if big <= JUDGE_MAX:
                idn = laws.judge(lhs, rhs)
                rec["eml_label"], rec["eml_holds"] = idn.label, list(idn.holds)
                rec["eml_pretty"] = [pretty(lhs), pretty(rhs)]
            if big <= SMALL and rec.get("eml_holds"):
                for name, rs in (("xy", xy), ("xi", xi)):
                    if rs:
                        ok, _ = ruler.derivable(lhs, rhs, tuple(rec["eml_holds"]), rs,
                                                ruler.Budget())
                        rec[f"derivable_{name}"] = ok
            trans.append(rec)
    trans.sort(key=lambda r: max(r["lhs"]["internals"], r["rhs"]["internals"]))
    print(f"translated {len(trans)} identities; not translatable: {dict(why.most_common(8))}")
    for r in trans[:12]:
        print(f"  {r['id']} {r['topic']:14} lhs {r['lhs']['internals']:5} (dag {r['lhs']['dag']:4})  "
              f"rhs {r['rhs']['internals']:5} (dag {r['rhs']['dag']:4})  "
              f"{r.get('eml_label', '')} {r.get('derivable_xy', '')}")

    # 4. novelty screen
    screen = {}
    lists = {"xy_basis": rulebook.live(ROOT / "laws" / "rules_n6_xy.json")}
    if xi_path.exists():
        lists["xi_basis"] = rulebook.live(xi_path)
    for key, summ in (("xy_schemas", HERE / "exp8_laws_n6_xy_summary.json"),
                      ("xi_schemas", HERE / "exp8_laws_n6_xi_summary.json")):
        # Known gap (separate task): schema_rules come from the run summary, which
        # carries no verifier stamp or grade, so they are read unchecked.
        if summ.exists():
            lists[key] = (json.load(open(summ)).get("schemas") or {}).get("schema_rules", [])
    for key, recs in lists.items():
        c, nontriv = Counter(), []
        for r in recs:
            if "lhs_hex" not in r:
                continue
            lhs, rhs = deserialize(bytes.fromhex(r["lhs_hex"])), deserialize(bytes.fromhex(r["rhs_hex"]))
            s = crossref.screen(lhs, rhs)
            c[s] += 1
            if s != "trivial mod 2πi":
                nontriv.append({"lhs": pretty(lhs), "rhs": pretty(rhs), "label": r.get("label"),
                                # exact-tree bindings only
                                "lean": rulebook.lean_status(r),
                                "lean_exp": rulebook.lean_exp_status(r)})
        screen[key] = {"counts": dict(c), "non_trivial": nontriv}
        print(f"screen {key}: {dict(c)}")

    # 5. RH
    rh = rh_entries(args.fungrim)
    print(f"Riemann hypothesis: {len(rh)} equivalent statements in Fungrim")
    for r in rh:
        print(f"  {r['id']} ({r['file']}): needs {r['needs']} {r['symbols']}")

    summary = {"fungrim_commit": commit, "topics": list(crossref.ELEMENTARY),
               "entries": len(entries), "audit": dict(by_status),
               "audit_by_topic": {k: dict(v) for k, v in by_topic.items()},
               "unsupported_constructs": dict(unsupported.most_common()),
               "counterexamples": bad, "translated": trans,
               "not_translatable": dict(why.most_common()),
               "novelty_screen": screen, "riemann_hypothesis": rh,
               "seconds": round(time.monotonic() - t0, 1)}
    (HERE / "exp8_crossref_summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    import threading
    sys.setrecursionlimit(1_000_000)
    threading.stack_size(1 << 29)
    th = threading.Thread(target=main)
    th.start()
    th.join()
