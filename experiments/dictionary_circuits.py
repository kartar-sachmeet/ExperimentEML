"""Fungrim, the math dictionary, compiled to the smallest EML circuits we can certify.

For every ``Equal`` entry in all 61 Fungrim topics (parsed with ``ast``,
never executed), each side is compiled with the certified gadget library and
the operator ladder, the gadget variants are searched for the smallest
circuit (DAG size) that evaluates correctly at the entry's own sample points,
and the cheaper side is kept (``eml.dictionary``).  Reported: coverage, why
entries need more than a finite circuit, the size distribution, the smallest
circuits, which gadget variants win, and the size of one shared circuit for
the whole dictionary.

    python experiments/dictionary_circuits.py --fungrim <clone> [--topics exp log ...]
"""
from __future__ import annotations

import argparse
import json
import signal
import subprocess
import sys
import time
from collections import Counter
from multiprocessing import get_context
from pathlib import Path

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.setrecursionlimit(200_000)

from eml import crossref, dictionary as D, vocab      # noqa: E402
from eml.tree import pretty                            # noqa: E402

FUNGRIM = None


def show(e, depth=0):
    """Compact infix rendering of a Fungrim expression."""
    if not isinstance(e, tuple):
        return str(e)
    h = e[0]
    if h == "num":
        return str(e[1])
    if h == "sym":
        return {"Pi": "π", "ConstE": "e", "ConstI": "i", "GoldenRatio": "φ"}.get(e[1], e[1])
    a = [show(x, depth + 1) for x in e[1:]]
    op = {"Add": " + ", "Sub": " - ", "Mul": "·", "Div": "/", "Pow": "^"}.get(h)
    if op:
        return "(" + op.join(a) + ")" if depth else op.join(a)
    if h == "Neg":
        return "(-" + a[0] + ")" if depth else "-" + a[0]
    return f"{h}({', '.join(a)})"


class Budget(Exception):
    pass


def _alarm(signum, frame):
    raise Budget()


SECONDS = 30


def run_entry(e):
    """One entry, with a wall-clock budget per side (SIGALRM in the worker)."""
    sys.setrecursionlimit(200_000)
    signal.signal(signal.SIGALRM, _alarm)
    out = {"id": e.get("id"), "topic": e["topic"], "variables": e.get("variables", []),
           "formula": show(e["formula"])}
    f = e["formula"]
    if f[0] != "Equal":
        out["status"] = "not an equality"
        return out
    try:
        pts = D.sample_points(e)
    except Exception as x:                       # noqa: BLE001
        pts = []
        out["sampling"] = str(x)
    sides, why, limits = [], [], set()
    for s in f[1:]:
        limits |= D.limit_needed(s)
        signal.alarm(SECONDS)
        try:
            r = D.smallest(s, e, pts)
        except Budget:
            why.append(f"over {SECONDS}s budget")
            sides.append(None)
            continue
        except (D.Unsupported, crossref.Unsupported) as u:
            why.append(str(u))
            sides.append(None)
            continue
        except RecursionError:
            why.append("recursion limit")
            sides.append(None)
            continue
        finally:
            signal.alarm(0)
        r["expr"] = show(s)
        sides.append(r)
    good = [s for s in sides if s and s.get("dag") is not None]
    out["sides"] = [{k: v for k, v in s.items() if k != "_tree"} if s else None for s in sides]
    if good:
        best = min(good, key=lambda s: (s["dag"], s["tree"]))
        out.update(status="circuit", dag=best["dag"], tree=best["tree"], best_expr=best["expr"],
                   policy=best["policy"], grade=best["grade"],
                   side_saving=max(s["dag"] for s in good) - best["dag"] if len(good) > 1 else 0)
        if "_tree" in best and best["dag"] <= 40:
            out["eml"] = pretty(best["_tree"])
        out["_tree"] = best.get("_tree")
    else:
        out["status"] = "no finite circuit" if limits else (
            "no valid variant" if any(s for s in sides) else "unsupported")
        out["why"] = sorted(set(why)) + (sorted(limits) and [f"needs a limit: {sorted(limits)}"])
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fungrim", type=Path, required=True)
    ap.add_argument("--topics", nargs="*")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--out", default=str(Path(__file__).with_name("dictionary_circuits_summary.json")))
    args = ap.parse_args()
    t0 = time.monotonic()
    commit = subprocess.run(["git", "-C", str(args.fungrim), "log", "-1", "--format=%H %cd"],
                            capture_output=True, text=True).stdout.strip()
    topics = args.topics or sorted(p.stem for p in (args.fungrim / "pygrim" / "formulas").glob("*.py")
                                   if p.stem != "__init__")
    entries = crossref.load(args.fungrim, topics)
    eq = [e for e in entries if e["formula"][0] == "Equal"]
    print(f"Fungrim {commit}: {len(entries)} entries in {len(topics)} topics, {len(eq)} equalities",
          flush=True)
    res = []
    with get_context("fork").Pool(args.workers) as pool:
        for k, r in enumerate(pool.imap_unordered(run_entry, eq, chunksize=2)):
            res.append(r)
            if (k + 1) % 200 == 0:
                print(f"  {k + 1}/{len(eq)} ({time.monotonic() - t0:.0f}s)", flush=True)
    res.sort(key=lambda r: (r["topic"], str(r["id"])))
    status = Counter(r["status"] for r in res)
    print("status:", dict(status), flush=True)
    why = Counter(w for r in res if r["status"] != "circuit" for w in r.get("why", []))
    print("not compiled (top reasons):", why.most_common(12))
    circ = sorted((r for r in res if r["status"] == "circuit"), key=lambda r: (r["dag"], r["tree"]))
    nontriv = [r for r in circ if r["variables"]]
    dags = [r["dag"] for r in circ]
    q = lambda p: sorted(dags)[int(p * (len(dags) - 1))] if dags else None      # noqa: E731
    print("grades:", dict(Counter(r["grade"] for r in circ)))
    print(f"\ncircuits: {len(circ)} entries ({len(nontriv)} with variables); "
          f"DAG size median {q(.5)}, 90% {q(.9)}, max {max(dags) if dags else None}")
    win = Counter()
    for r in circ:
        for s in r["sides"]:
            if s and s.get("dag") == r["dag"] and s.get("expr") == r["best_expr"]:
                for k in s.get("classes", ()):
                    win[(k, s["policy"][k])] += 1
    saved = sum(r["side_saving"] for r in circ)
    chose_rhs = sum(1 for r in circ if r["sides"] and r["sides"][0] and
                    r["sides"][0].get("expr") != r["best_expr"])
    print(f"choosing the cheaper side of the identity saves {saved} gates in total; "
          f"the right-hand side wins in {chose_rhs} entries")
    print("\nsmallest circuits with variables:")
    for r in nontriv[:25]:
        print(f"  {r['dag']:4} gates ({r['tree']:5} as a tree)  {r['id']} {r['topic']:14} "
              f"{r['best_expr'][:60]:60} [{r['grade']}]")
    # one shared circuit for the whole dictionary
    done, union = set(), 0
    total_dag = 0
    for r in circ:
        t = r.pop("_tree", None)
        if t is None:
            continue
        term = vocab.from_tree(t)
        total_dag += vocab.dag_size(term)
        new = vocab._postorder(term, done)
        done.update(new)
        union += sum(1 for u in new if vocab.internal(u))
    for r in res:
        r.pop("_tree", None)
    print(f"\nwhole dictionary: {total_dag} gates as separate circuits, {union} as one shared circuit")
    by_topic = {}
    for r in res:
        by_topic.setdefault(r["topic"], Counter())[r["status"]] += 1
    summary = {"fungrim_commit": commit, "topics": len(topics), "entries": len(entries),
               "equalities": len(eq), "status": dict(status), "not_compiled_reasons": dict(why),
               "dag_quantiles": {"median": q(.5), "p90": q(.9), "max": max(dags) if dags else None},
               "side_choice_saving": saved, "rhs_wins": chose_rhs,
               "variant_wins": {f"{k}={v}": n for (k, v), n in win.most_common()},
               "dictionary_shared_circuit": union, "dictionary_separate_circuits": total_dag,
               "by_topic": {k: dict(v) for k, v in sorted(by_topic.items())},
               "seconds": round(time.monotonic() - t0, 1),
               "entries_detail": res}
    Path(args.out).write_text(json.dumps(summary, indent=1, default=str) + "\n")
    print(f"variant wins: {dict(win.most_common(14))}")
    print(f"wrote {args.out} ({summary['seconds']}s)")


if __name__ == "__main__":
    main()
