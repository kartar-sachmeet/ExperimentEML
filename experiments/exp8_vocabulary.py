"""Exp 8 vocabulary: shared subtrees and learned macros (``eml/vocab.py``).

Questions:
1. How much do the certified constructions shrink when every repeated exact
   subtree is stored once (DAG / straight-line program size vs formula size)?
2. Learning macros (fragments with holes) by pure compression, with no hint
   of what the "right" buttons are: does it rediscover the calculator ladder
   (exp, Log, subtraction, ...) that the paper and the Numberphile video
   build by hand?
3. Which macros are the laws (basis rules and schemas) made of?

Corpora:
* **certified**: the 50 Lean-verified constructions in ``function_proofs/``
  plus the Lean trees for ``i`` (33), ``-i`` (29), ``pi`` (48);
* **certified, small**: the same, trees with at most 60 internal nodes
  (the multiplication, sin, cos and ix constructions run to hundreds or
  thousands of nodes and dominate the counts);
* **laws**: both sides of every basis rule and schema in
  ``laws/rules_n6_xy.json`` and ``exp8_laws_n6_xy_summary.json``.

Writes ``exp8_vocabulary_summary.json`` and prints a report.
"""
from __future__ import annotations

import argparse
import glob
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import compact, vocab                          # noqa: E402
from eml.canonical import deserialize                   # noqa: E402
from eml.tree import internal_count                     # noqa: E402

HERE = Path(__file__).parent
ROOT = HERE.parent


def certified() -> dict:
    trees = {}
    for f in sorted(glob.glob(str(ROOT / "function_proofs" / "*.json"))):
        d = json.load(open(f))
        trees[d["label"]] = deserialize(bytes.fromhex(d["tree_hex"]))
    trees["const_i (Lean 33)"] = compact.i_compact_tree()
    trees["const_neg_i (Lean 29)"] = compact.neg_i_tree()
    trees["const_pi (Lean 48)"] = compact.pi_compact_tree()
    return trees


def law_trees() -> dict:
    trees = {}
    from eml import rulebook
    for k, r in enumerate(rulebook.live(ROOT / "laws" / "rules_n6_xy.json")):
        trees[f"law_{k} lhs"] = deserialize(bytes.fromhex(r["lhs_hex"]))
        trees[f"law_{k} rhs"] = deserialize(bytes.fromhex(r["rhs_hex"]))
    s = json.load(open(HERE / "exp8_laws_n6_xy_summary.json"))
    # Known gap (separate task): schema_rules come from the run summary, which
    # carries no verifier stamp or grade, so they are read unchecked.
    for k, r in enumerate((s.get("schemas") or {}).get("schema_rules", [])):
        if "lhs_hex" in r:
            trees[f"schema_{k} lhs"] = deserialize(bytes.fromhex(r["lhs_hex"]))
            trees[f"schema_{k} rhs"] = deserialize(bytes.fromhex(r["rhs_hex"]))
    return trees


def learn_report(name: str, trees: dict, steps: int) -> dict:
    corpus = [vocab.from_tree(t) for t in trees.values()]
    t0 = time.monotonic()
    macros, rewritten, history = vocab.learn(corpus, steps=steps, cost="tokens")
    out = []
    for m in macros:
        m.name = vocab.formula_name(m.pure)
        out.append({"macro": f"M{m.k}", "arity": m.arity, "uses": m.uses, "saving": m.saving,
                    "body": vocab.show(m.body), "meaning": m.name,
                    "expanded_tokens": vocab.tokens(m.pure)})
    before = history[0]
    print(f"\n== {name}: {len(corpus)} trees, {before} tokens; "
          f"after {len(macros)} macros {history[-1]} tokens incl. definitions "
          f"({history[-1] / before:.1%}) in {time.monotonic() - t0:.0f}s")
    for r in out:
        print(f"  {r['macro']:>4} ar{r['arity']} uses {r['uses']:>5} save {r['saving']:>5}  "
              f"{r['meaning'][:70]:70}  {r['body'][:60]}")
    return {"trees": len(corpus), "tokens": before, "history_tokens": history,
            "compressed_fraction": history[-1] / before, "macros": out}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--steps", type=int, default=20)
    args = p.parse_args()
    cert = certified()

    rows = []
    for nm, t in cert.items():
        term = vocab.from_tree(t)
        rows.append({"construction": nm, "formula_size": internal_count(t),
                     "dag_size": vocab.dag_size(term), "tokens": vocab.tokens(term),
                     "meaning": vocab.formula_name(t) if internal_count(t) <= 60 else ""})
    rows.sort(key=lambda r: r["formula_size"])
    tot_f = sum(r["formula_size"] for r in rows)
    tot_d = sum(r["dag_size"] for r in rows)
    print(f"== shared subtrees: {len(rows)} certified constructions, formula size {tot_f}, "
          f"DAG size {tot_d} ({tot_d / tot_f:.1%})")
    for r in rows:
        print(f"  {r['construction']:28} tree {r['formula_size']:5}  DAG {r['dag_size']:4}"
              f"  ({r['dag_size'] / max(1, r['formula_size']):.0%})")

    summary = {
        "dag": {"constructions": rows, "formula_total": tot_f, "dag_total": tot_d},
        "certified": learn_report("certified constructions", cert, args.steps),
        "certified_small": learn_report(
            "certified constructions <= 60 nodes",
            {k: t for k, t in cert.items() if internal_count(t) <= 60}, args.steps),
        "laws": learn_report("laws (n<=6 {1,x,y} basis + schemas)", law_trees(), args.steps),
    }
    (HERE / "exp8_vocabulary_summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
