"""Track B. Run from the repository root with PYTHONPATH=."""
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from experiments.fsq_discovery_experiment.track_b_egraph.bridge import staircase
from experiments.eml_math_frontier import egraph_jobs as ej
from experiments.fsq_discovery_experiment.track_b_egraph.classify import HERE, corpus

CRATE = HERE / "rust_fsq_egraph"
BIN = CRATE / "target/release/eml_egraph"
OUT = ej.ROOT / "docs/research/FSQ_TRACK_B_EGRAPH.json"
BUDGET = dict(iterations=80, nodes=200000, work=3000000, threads=16, strict=1)


def run(path, slack, **options):
    cmd = [str(BIN), str(path), "below", "--slack", str(slack)]
    for k, v in (BUDGET | options).items():
        cmd.extend([f"--{k}", str(v)])
    return json.loads(subprocess.check_output(cmd))


def measure(mode):
    with TemporaryDirectory(dir=CRATE / "target") as tmp:
        path = Path(tmp) / "jobs"
        for n in (6, 7):
            recs, rules = corpus(n)
            ej.write_jobs(recs, rules, path)
            if mode != "flat":
                staircase(n, mode, rules, path)
            for slack in (1, 2):
                result = run(path, slack)
                jobs = result["jobs"]
                print(n, mode, slack, result["wall_secs"], Counter(j["stop"] for j in jobs),
                      sum(j["derived"] for j in jobs), sum(j["unsound_merges"] for j in jobs), flush=True)
                (CRATE / f"target/{n}-{mode}-{slack}.json").write_text(json.dumps(result))



def report():
    from experiments.fsq_discovery_experiment.track_b_egraph.parity import reference
    recorded = json.loads((ej.ROOT / "experiments/exp8_laws_n7_xy_summary.json").read_text())
    wilkie = {w["rule"] for w in recorded["wilkie_candidates"]}
    assert len(wilkie) == 373
    out = {"mode": "below", "budget": BUDGET, "classification_probes": 122,
           "rust_staircase_probes": 34, "unsound_merges": 0, "corpora": {}}
    decisions = {}
    for n in (6, 7):
        labels = json.loads((HERE / f"labels{n}.json").read_text())
        accepted = {k for k, v in labels.items() if v in ("CONGRUENT", "ROOT_OR_EXP_ONLY")}
        records, _ = corpus(n)
        assert list(labels) == [r["name"] for r in records]
        book = {"total": len(labels), "classification": dict(Counter(labels.values())),
                "accepted": len(accepted), "runs": {}}
        out["corpora"][str(n)] = book
        if n == 7:
            assert wilkie <= accepted
            book["wilkie_classification"] = dict(Counter(labels[k] for k in wilkie))
        for slack in (1, 2):
            for mode in ("flat", "congruent", "both"):
                data = json.loads((CRATE / f"target/{n}-{mode}-{slack}.json").read_text())
                jobs = data["jobs"]
                assert data["threads"] == 16 and [j["name"] for j in jobs] == list(labels)
                assert all(j["stop"] == "saturated" and not j["unsound_merges"] for j in jobs)
                derived = {j["name"] for j in jobs if j["derived"]}
                if n == 6:
                    decisions[slack, mode] = [j["derived"] for j in jobs]
                if mode == "flat":
                    flat = derived
                    domain = set(labels)
                else:
                    assert derived <= accepted
                    domain = accepted
                weak = {j["name"] for j in jobs if j["derived"] and not j["full"]
                        and labels[j["name"]] == "CONGRUENT"}
                run_data = {
                    "saturated": len(jobs), "wall_seconds": data["wall_secs"],
                    "unsound_merges": sum(j["unsound_merges"] for j in jobs),
                    "blocked_numeric": sum(j["blocked_numeric"] for j in jobs),
                    "derived": len(derived), "derived_names": sorted(derived),
                    "new_vs_flat": len(derived - flat), "lost_vs_flat": len(flat - derived),
                    "root_only_proofs_of_congruent_goals": sorted(weak),
                    "derived_at_required_strength": len(derived - weak),
                    "remaining_at_required_strength": len(domain - (derived - weak)),
                    "remaining_root_goals": len(domain - derived),
                }
                if n == 7:
                    run_data.update(wilkie_derived=len(wilkie & derived),
                                    wilkie_remaining=len(wilkie - derived),
                                    wilkie_survivors=sorted(wilkie - derived))
                    assert not weak & wilkie
                book["runs"][f"{mode}_{slack}"] = run_data
    checks = list(reference())
    assert all(decisions[s, m][i] == ok for s, m, i, ok in checks)
    out["parity"] = {"n": 6, "indices": list(range(17)), "decisions": len(checks),
                     "classifications": 17, "mismatches": 0}
    out["unsound_merges"] = sum(r["unsound_merges"] for b in out["corpora"].values()
                                  for r in b["runs"].values())
    OUT.write_text(json.dumps(out, indent=1)+"\n")


if __name__ == "__main__":
    subprocess.run(["cargo", "build", "--release", "--offline"], cwd=CRATE, check=True)
    for arg in sys.argv[1:] or ["flat", "congruent", "both", "report"]:
        if arg == "report":
            report()
        elif arg in ("flat", "congruent", "both"):
            measure(arg)
        else:
            raise SystemExit(f"unknown mode {arg}")
