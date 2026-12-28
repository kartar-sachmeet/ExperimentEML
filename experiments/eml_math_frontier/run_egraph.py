"""Run the Rust e-graph on the n = 6 and n = 7 rulebooks and record the counts.

    python experiments/eml_math_frontier/run_egraph.py [STAGE ...]

Stages (default: all) write ``results/<stage>.json``; ``report`` merges them
into ``docs/research/EML_MATH_FRONTIER.json``.  Needs numpy and mpmath.

``unwinding`` is the mode of the recorded n = 7 run (mod-2-pi-i rules also fire
off their held strata; unsound, see ``eml/ruler.py``).  ``guarded`` is the
current default.  No stage has a wall-clock limit, so every count is
deterministic; ``seconds`` fields are timings only.
"""
from __future__ import annotations

import json
import os
import random
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT)]

import egraph_jobs as ej  # noqa: E402
from eml import ruler  # noqa: E402

RESULTS = HERE / "results"
N6, N7 = ROOT / "laws/rules_n6_xy.json", ROOT / "laws/rules_n7_xy.json"
MODES = {"unwinding": True, "guarded": False}
# The per-saturation budget of the recorded run, minus its 60 s clock.
DEFAULT = dict(iterations=8, nodes=20_000, work=300_000, slack=1)
# Same term cap, iterations and work raised until every job saturates.
LARGE = dict(iterations=80, nodes=200_000, work=3_000_000, slack=1)
# One more internal node per term.  With work = 3M this is ``Budget().scaled(10)``,
# the recorded Wilkie budget.
WILKIE = dict(LARGE, slack=2)
# ``strict``: "saturated" means a pass over the whole graph changed nothing
# (``ruler.py`` stops after an incremental pass, a slightly weaker condition).
STRICT1 = dict(LARGE, strict=1)
STRICT2 = dict(WILKIE, work=30_000_000, strict=1)
SAMPLE = 12          # n = 7 jobs also run through Python
SLACK3_SAMPLE = 64


def jobs_file(path: Path, unwinding: bool, tmp: Path):
    recs, rules = ej.load_rules(path, unwinding)
    out = tmp / f"{path.stem}_{unwinding}.txt"
    ej.write_jobs(recs, rules, out)
    return recs, rules, out


def tally(jobs: list[dict]) -> dict:
    return {"jobs": len(jobs), "stops": dict(Counter(j["stop"] for j in jobs)),
            "saturated_fraction": sum(j["stop"] == "saturated" for j in jobs) / len(jobs),
            "derived": sorted(j["name"] for j in jobs if j["derived"]),
            "not_derived": sum(not j["derived"] for j in jobs),
            "hit_term_cap": sum(j["blocked_size"] > 0 for j in jobs),
            "max_iterations": max(j["iterations"] for j in jobs),
            "max_work": max(j["work"] for j in jobs),
            "max_enodes": max(j["enodes"] for j in jobs),
            "unsound_merges": sum(j["unsound_merges"] for j in jobs)}


def mismatches(py: list[dict], rs: list[dict]) -> list[str]:
    return [p["name"] for p, r in zip(py, rs, strict=True)
            if any(p[f] != r[f] for f in ej.PARITY_FIELDS)]


def compare(rules, jobs: Path, which: list[int]) -> dict:
    """Same jobs through ``ruler.derivable`` and the Rust engine, one thread each."""
    budget = ruler.Budget(seconds=float("inf"))
    rs = ej.run_rust(jobs, "loo", threads=1, only=",".join(map(str, which)), **DEFAULT)["jobs"]
    py = ej.python_loo(rules, which, budget)
    tp, tr = sum(p["secs"] for p in py), sum(r["secs"] for r in rs)
    ratios = sorted(p["secs"] / r["secs"] for p, r in zip(py, rs))
    return {"jobs": len(which), "fields": list(ej.PARITY_FIELDS), "mismatched_jobs": mismatches(py, rs),
            "stops": dict(Counter(r["stop"] for r in rs)), "python_seconds": round(tp, 2),
            "rust_seconds": round(tr, 3), "speedup_total": round(tp / tr, 1),
            "speedup_median_job": round(ratios[len(ratios) // 2], 1)}


def stage_parity(tmp: Path) -> dict:
    out = {"budget": DEFAULT}
    for mode, unw in MODES.items():
        _, rules, jobs = jobs_file(N6, unw, tmp)
        out[f"n6_{mode}"] = compare(rules, jobs, list(range(len(rules))))
    _, rules, jobs = jobs_file(N7, True, tmp)
    out["n7_unwinding_sample"] = compare(
        rules, jobs, sorted(random.Random(20261228).sample(range(len(rules)), SAMPLE)))
    return out


def stage_loo(tmp: Path) -> dict:
    out = {}
    for mode, unw in MODES.items():
        _, _, jobs = jobs_file(N7, unw, tmp)
        for label, budget in (("default", DEFAULT), ("large", LARGE), ("strict", STRICT1)):
            r = ej.run_rust(jobs, "loo", **budget)
            out[f"{mode}_{label}"] = {"budget": budget, **tally(r["jobs"]),
                                      "wall_seconds": r["wall_secs"], "threads": r["threads"]}
    return out


def stage_select(tmp: Path) -> dict:
    out = {"budget": DEFAULT, "chunk": 256}
    for mode, unw in MODES.items():
        _, _, jobs = jobs_file(N7, unw, tmp)
        r = ej.run_rust(jobs, "select", chunk=256, **DEFAULT)
        n = sum(r["stops"].values())
        out[mode] = {"basis": len(r["basis"]), "derived": r["derived"], "saturations": n,
                     "stops": r["stops"], "saturated_fraction": r["stops"].get("saturated", 0) / n,
                     "wall_seconds": r["wall_secs"]}
    return out


def _minimise(tmp: Path, budget: dict) -> dict:
    out = {"budget": budget}
    for mode, unw in MODES.items():
        recs, _, jobs = jobs_file(N7, unw, tmp)
        r = ej.run_rust(jobs, "minimise", **budget)
        basis = [j["name"] for j in r["audit"]]
        assert not any(j["derived"] for j in r["audit"]), "kept rule derivable from the others"
        size = {x["name"]: x["size"] for x in recs}
        out[mode] = {"basis": len(basis), "removed": sorted(set(size) - set(basis), key=lambda s: int(s[5:])),
                     "basis_by_size": dict(sorted(Counter(size[b] for b in basis).items())),
                     "rounds": r["rounds"], "prepass": tally(r["jobs"]), "audit": tally(r["audit"]),
                     "wall_seconds": r["wall_secs"]}
    return out


def stage_minimise1(tmp: Path) -> dict:
    return _minimise(tmp, STRICT1)


def stage_minimise2(tmp: Path) -> dict:
    return _minimise(tmp, STRICT2)


def stage_wilkie(tmp: Path) -> dict:
    recorded = {w["rule"] for w in json.loads(
        (ROOT / "experiments/exp8_laws_n7_xy_summary.json").read_text())["wilkie_candidates"]}
    out = {"budget": WILKIE, "recorded_python_candidates": len(recorded)}
    for mode, unw in MODES.items():
        recs, _, jobs = jobs_file(N7, unw, tmp)
        r = ej.run_rust(jobs, "below", **WILKIE)
        ok = {x["name"] for x in recs if x["size"] >= 5 and x["lean_status"] == "proved"}
        cands = {j["name"] for j in r["jobs"] if j["name"] in ok and not j["derived"]}
        out[mode] = {"eligible": len(ok), "candidates": len(cands),
                     "same_set_as_recorded": cands == recorded,
                     "only_here": sorted(cands - recorded), "only_recorded": sorted(recorded - cands),
                     "names": sorted(cands, key=lambda s: int(s[5:])),
                     **{k: v for k, v in tally(r["jobs"]).items() if k != "derived"},
                     "wall_seconds": r["wall_secs"]}
    return out


def stage_slack3(tmp: Path) -> dict:
    """Is the slack-2 basis stable?  A random sample of it, one more term size up,
    against the rest of that basis."""
    budget = dict(STRICT2, slack=3, work=300_000_000, nodes=2_000_000)
    prev = json.loads((RESULTS / "minimise2.json").read_text())
    out = {"budget": budget}
    for mode, unw in MODES.items():
        recs, rules = ej.load_rules(N7, unw)
        gone = set(prev[mode]["removed"])
        keep = [(x, r) for x, r in zip(recs, rules) if x["name"] not in gone]
        ej.write_jobs(*zip(*keep), tmp / "s3")
        which = sorted(random.Random(3).sample(range(len(keep)), SLACK3_SAMPLE))
        r = ej.run_rust(tmp / "s3", "loo", only=",".join(map(str, which)), **budget)
        out[mode] = {"basis": len(keep), **tally(r["jobs"]), "wall_seconds": r["wall_secs"]}
    return out


STAGES = {"parity": stage_parity, "loo": stage_loo, "select": stage_select,
          "minimise1": stage_minimise1, "minimise2": stage_minimise2, "slack3": stage_slack3,
          "wilkie": stage_wilkie}


def report() -> None:
    old = json.loads((ROOT / "experiments/exp8_laws_n7_xy_summary.json").read_text())["saturations"]
    out = {"date": "2026-12-28", "generated_by": "experiments/eml_math_frontier/run_egraph.py",
           "recorded_python_n7_run": {
               "saturations": old["saturations"], "stops": old["stops"],
               "saturated_fraction": old["stops"]["saturated"] / old["saturations"]},
           "egraph": {s: json.loads((RESULTS / f"{s}.json").read_text()) for s in STAGES},
           "lean": json.loads((HERE / "lean_results.json").read_text())}
    (ROOT / "docs/research/EML_MATH_FRONTIER.json").write_text(json.dumps(out, indent=1) + "\n")


def main(argv: list[str]) -> None:
    ej.build()
    RESULTS.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        for s in argv or [*STAGES, "report"]:
            if s == "report":
                report()
                continue
            res = STAGES[s](Path(d))
            res["cpus"] = os.cpu_count()
            (RESULTS / f"{s}.json").write_text(json.dumps(res, indent=1) + "\n")
            print(s, "done", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
