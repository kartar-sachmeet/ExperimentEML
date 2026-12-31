"""Reproduce the branch-free audit probe panel on both xy rulebooks."""
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import json
from pathlib import Path

from eml.covering import _MULTI_SHEET_PROBES, wide_probes
from eml.discovery_primitives import verify_law_fsq_and_jet
from experiments.branch_free_primitives.run_audit import _mixed_probes
from experiments.eml_math_frontier import egraph_jobs as ej

HERE = Path(__file__).resolve().parent
PROBES = list(_MULTI_SHEET_PROBES) + wide_probes(96, seed=20261229) + _mixed_probes(16)


def classify(pair):
    v = verify_law_fsq_and_jet(*pair, PROBES, use_scaled=True, mp_confirm_samples=2)
    label = v["rewrite_safety"]
    if label == "ROOT_OR_EXP_ONLY" and not v["log_counterexample"]["shift_2pi_i"]:
        return "UNKNOWN"
    return label


def corpus(n):
    return ej.load_rules(ej.ROOT / f"laws/rules_n{n}_xy.json")


if __name__ == "__main__":
    with ProcessPoolExecutor(16) as pool:
        for n in (6, 7):
            _, rules = corpus(n)
            labels = list(pool.map(classify, [(r.lhs, r.rhs) for r in rules], chunksize=3))
            print(n, Counter(labels), flush=True)
            (HERE / f"labels{n}.json").write_text(json.dumps(dict(zip([r.name for r in rules], labels)), indent=1)+"\n")
