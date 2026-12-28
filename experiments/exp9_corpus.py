"""Exp 9 step 1: the corpus, in four-token strings, with splits and a tokenizer study.

    .venv/bin/python experiments/exp9_corpus.py

Writes ``corpus/`` (regenerable, git-ignored) and
``experiments/exp9_corpus_summary.json`` (committed):

* ``functions.jsonl.gz``: one record per function class over ``{1, x}`` with a
  tree of at most ``N_MAX`` internal nodes: a minimal tree (tokens), its size,
  the number of minimal trees, the values at the eight ``WIDE_PROBES`` and the
  split.  Grade: *probe* (equal value keys at eight complex probes).
* ``probe_identities.jsonl.gz``: for every training class, each member tree
  ``= `` a minimal tree (the simplification task).  Grade: *probe*.
* ``laws.jsonl.gz``: the Exp 8 basis rules over ``{1,x,y}`` and ``{1,x,i}``
  with domain strata and Lean status.  Grade from ``eml.rulebook.grade``:
  *probes-full* only for rules judged by the current filter chain
  (``eml.laws.VERIFIER_VERSION``) with every flagged point re-checked;
  *probes-sampled* when the re-check cap left some; *stale-unverified* for
  a rulebook without the current stamp.  Grades are probe evidence, never
  proof: each row's ``evidence`` is ``lean(<theorem>)`` where a
  kernel-checked theorem states its exact trees, else the probe grid
  (``eml.rulebook.evidence``).  Rules the current chain refutes are
  left out (counted in the summary).  ``lean_status`` is ``proved`` only
  where a kernel-checked theorem states the row's exact trees
  (``eml.rulebook.lean_fields``), with that theorem's ``lean_hypotheses``
  and ``lean_region`` -- what the proof covers, separate from the
  probe-held ``holds``.
* ``splits.json``: classes by split.

**Split.** Train = classes whose minimal tree has at most ``TRAIN_MAX``
internals.  Test = ``N_TEST`` classes of minimal size 7 and of minimal size 8,
drawn with a fixed seed; nothing in train computes them (their minimal size is
larger than every training tree), so test is both unseen functions and larger
trees, as the CLAUDE.md protocol asks.  Pool = the other size-7/8 classes:
targets without answers, for the generate -> verify -> retrain loop.
"""
from __future__ import annotations

import gzip
import json
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import rulebook                           # noqa: E402
from eml import vocab as VB                        # noqa: E402
from eml.corpus import AllTrees, from_hex, from_tokens  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "corpus"
N_MAX, TRAIN_MAX, N_TEST, SEED = 8, 6, 300, 9
RULEBOOKS = (("1,x,y", ROOT / "laws" / "rules_n6_xy.json"),
             ("1,x,i", ROOT / "laws" / "rules_n6_xi.json"))


def law_records(books=RULEBOOKS) -> tuple:
    """Corpus records for the rulebooks' rules, and counts by
    ``"<leaves> <grade>"``.  Refuted and unverified rules (no held stratum)
    are counted, not written."""
    out, counts = [], Counter()
    for leaves, path in books:
        for r in rulebook.load(path):
            g = rulebook.grade(r)
            counts[f"{leaves} {g}"] += 1
            if g in ("refuted", "unverified"):
                continue
            lt, rt = from_hex(r["lhs_hex"]), from_hex(r["rhs_hex"])
            from_tokens(lt), from_tokens(rt)            # well-formed
            out.append({"leaves": leaves, "lhs": " ".join(lt), "rhs": " ".join(rt),
                        "size": lt.count("E"),  # one token per internal node
                        "holds": r["holds"], "label": r["label"],
                        "name": r.get("name"), "verifier": r.get("verifier"), "grade": g,
                        "evidence": rulebook.evidence(r),
                        # from the exact-tree binding, never the stored status;
                        # the proof's region is a separate field from ``holds``
                        **rulebook.lean_fields(r)})
    return out, counts


def splits(A: AllTrees, seed: int = SEED) -> dict:
    rng = np.random.default_rng(seed)
    train = np.nonzero(A.class_min <= TRAIN_MAX)[0]
    test, pool = [], []
    for n in range(TRAIN_MAX + 1, N_MAX + 1):
        c = np.nonzero(A.class_min == n)[0]
        pick = np.sort(rng.choice(c, N_TEST, replace=False))
        test.append(pick)
        pool.append(np.setdiff1d(c, pick))
    return {"train": train, "test": np.concatenate(test), "pool": np.concatenate(pool)}


def minimal_rows(A: AllTrees) -> dict:
    """class -> rows of its minimal trees."""
    good = A.cls >= 0
    rows = np.nonzero(good & (A.size == A.class_min[np.maximum(A.cls, 0)]))[0]
    order = np.argsort(A.cls[rows], kind="stable")
    rows = rows[order]
    c = A.cls[rows]
    cut = np.flatnonzero(np.diff(c)) + 1
    return {int(g[0]): r for g, r in zip(np.split(c, cut), np.split(rows, cut))}


def tokenizer_study(A: AllTrees, mins: dict, sp: dict, n_fit: int = 3000, n_eval: int = 1500) -> dict:
    """Prefix strings vs shared subtrees (DAG) vs learned macros, on minimal trees."""
    rng = np.random.default_rng(SEED)
    fit = rng.choice(sp["train"], min(n_fit, len(sp["train"])), replace=False)
    ev = rng.choice(sp["test"], min(n_eval, len(sp["test"])), replace=False)
    t_fit = [VB.from_tree(A.tree(int(mins[int(c)][0]))) for c in fit]
    t_ev = [VB.from_tree(A.tree(int(mins[int(c)][0]))) for c in ev]
    macros, _, hist = VB.learn(t_fit, steps=16)
    memo: dict = {}
    rew = list(t_ev)
    for m in macros:
        rew = [VB.rewrite(t, m.body, m.k, memo) for t in rew]
        memo = {}
    prefix = [VB.tokens(t) for t in t_ev]
    dag = [VB.dag_size(t) for t in t_ev]
    mac = [VB.tokens(t) for t in rew]
    return {"eval_trees": len(t_ev), "mean_prefix_tokens": float(np.mean(prefix)),
            "mean_dag_internal_nodes": float(np.mean(dag)),
            "mean_macro_tokens": float(np.mean(mac)), "macros_learned": len(macros),
            "macros": [VB.show(m.body, macros) for m in macros],
            "fit_cost_history": hist}


def main():
    t0 = time.time()
    OUT.mkdir(exist_ok=True)
    print(f"every tree over {{1, x}} up to {N_MAX} internals", flush=True)
    A = AllTrees.build(N_MAX, verbose=True)
    sp = splits(A)
    which = np.full(len(A.class_min), "", dtype=object)
    for k, v in sp.items():
        which[v] = k
    mins = minimal_rows(A)
    members = Counter(A.cls[A.cls >= 0].tolist())

    n_fun = 0
    with gzip.open(OUT / "functions.jsonl.gz", "wt") as f:
        for c in range(len(A.class_min)):
            rows = mins[c]
            r = int(rows[0])
            v = A.vals[r]
            f.write(json.dumps({"class": c, "split": which[c], "size": int(A.class_min[c]),
                                "tokens": " ".join(A.tokens(r)), "n_minimal": int(len(rows)),
                                "n_members": members[c],
                                "values": [[round(float(z.real), 12), round(float(z.imag), 12)] for z in v],
                                "grade": "probe"}) + "\n")
            n_fun += 1
    print(f"  {n_fun:,} function classes", flush=True)

    n_pid = 0
    train_set = set(sp["train"].tolist())
    with gzip.open(OUT / "probe_identities.jsonl.gz", "wt") as f:
        for r in np.nonzero((A.cls >= 0) & (A.size <= 6))[0]:
            c = int(A.cls[r])
            if c not in train_set or A.size[r] == A.class_min[c]:
                continue
            f.write(json.dumps({"lhs": " ".join(A.tokens(int(r))), "rhs": " ".join(A.tokens(int(mins[c][0]))),
                                "lhs_size": int(A.size[r]), "rhs_size": int(A.class_min[c]),
                                "grade": "probe"}) + "\n")
            n_pid += 1
    print(f"  {n_pid:,} probe identities (member = minimal) in train classes", flush=True)

    lean = Counter()
    law_recs, law_grades = law_records()
    with gzip.open(OUT / "laws.jsonl.gz", "wt") as f:
        for rec in law_recs:
            f.write(json.dumps(rec) + "\n")
            lean[(rec["leaves"], rec["lean_status"])] += 1
    n_law = len(law_recs)
    print(f"  {n_law:,} Exp 8 basis rules {dict(law_grades)}", flush=True)

    (OUT / "splits.json").write_text(json.dumps({k: v.tolist() for k, v in sp.items()}))
    print("tokenizer study", flush=True)
    tok = tokenizer_study(A, mins, sp)
    print(f"  prefix {tok['mean_prefix_tokens']:.1f} tokens, DAG {tok['mean_dag_internal_nodes']:.1f} nodes, "
          f"macros {tok['mean_macro_tokens']:.1f} tokens ({tok['macros_learned']} macros)", flush=True)

    summary = {
        "trees": len(A), "trees_by_size": [A.n_of_size(n) for n in range(N_MAX + 1)],
        "bad_by_size": [int(A.bad[A.rows_of_size(n)].sum()) for n in range(N_MAX + 1)],
        "ambiguous_by_size": [int(A.amb[A.rows_of_size(n)].sum()) for n in range(N_MAX + 1)],
        "classes": int(len(A.class_min)),
        "classes_by_min_size": [int((A.class_min == n).sum()) for n in range(N_MAX + 1)],
        "split_sizes": {k: int(len(v)) for k, v in sp.items()},
        "train_max_size": TRAIN_MAX, "test_per_size": N_TEST, "seed": SEED,
        "probe_identities": n_pid, "laws": n_law,
        "laws_lean": {f"{a} {b}": n for (a, b), n in sorted(lean.items(), key=str)},
        "laws_grades": dict(sorted(law_grades.items())),
        "tokenizer": tok, "seconds": round(time.time() - t0, 1),
        "grades": {"functions": "probe: equal value keys at 8 complex probes",
                   "probe_identities": "probe",
                   "laws": "eml.rulebook.grade: probes-full / probes-sampled positive (probe "
                           "evidence, not proof; per-row evidence field); "
                           "probes-only / stale-unverified kept with that grade; refuted and "
                           "unverified omitted (counted); lean_status proved only with an "
                           "exact-tree theorem binding, whose hypotheses / region are "
                           "lean_hypotheses / lean_region (not holds)"},
    }
    (ROOT / "experiments" / "exp9_corpus_summary.json").write_text(json.dumps(summary, indent=1))
    print(f"wrote corpus/ and experiments/exp9_corpus_summary.json ({summary['seconds']} s)")


if __name__ == "__main__":
    main()
