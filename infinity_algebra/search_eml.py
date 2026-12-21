"""Bounded enumeration, proof DAGs and cross-family partitions."""
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path

from branch_eml import FAMILIES, Mode, environment, node, trees, pretty, EML

BOUND = 4
FILE = Path(__file__).with_name("eml_search.json.gz")


def partition(keys):
    groups = defaultdict(list)
    for i, key in enumerate(keys):
        if key is not None:
            groups[key].append(i)
    return [v for v in groups.values() if len(v) > 1]


def classify(ts, mode, family):
    env = environment(family, mode)
    results = []
    pool = {}
    expressions = []

    def intern(x):
        if x is None:
            return None
        if x not in pool:
            terms = [[a.op, intern(a.arg) if a.op in ("exp", "wrap") else None, n]
                     for a, n in x]
            pool[x] = len(expressions)
            expressions.append(terms)
        return pool[x]

    rows = []
    for t in ts:
        if isinstance(t, int):
            r = env[t]
        else:
            i, j = t
            r = node(results[i], results[j], mode)
        results.append(r)
        rows.append([r.kind.value, r.rule, intern(r.value), intern(r.log)])
    values = [v for _, _, v, _ in rows]
    # Historical record partition includes matching missing-log markers.
    # For certified log matches retain only groups with a non-null log ID.
    states = [(v, w) if v is not None else None for _, _, v, w in rows]
    return dict(expressions=expressions, rows=rows, groups=partition(values),
                states=partition(states), rules=Counter(r.rule for r in results),
                counts=Counter(r.kind.value for r in results))


def search():
    ts = [t for n in range(BOUND + 1) for t in trees(n)]
    ids = {t: i for i, t in enumerate(ts)}
    dag = [[ids[t.left], ids[t.right]] if isinstance(t, EML) else t.id for t in ts]
    runs = {m.value: {f: classify(dag, m, f) for f in FAMILIES} for m in Mode}
    shared = {}
    for name, cases in runs.items():
        cols = [[row[2] for row in case["rows"]] for case in cases.values()]
        shared[name] = partition([key if None not in key else None for key in zip(*cols)])
    return dict(bound=BOUND, trees=dag, runs=runs, shared=shared), ts


def encode(data):
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
    return gzip.compress(raw, mtime=0)


if __name__ == "__main__":
    data, ts = search()
    FILE.write_bytes(encode(data))
    print(len(ts), "trees")
    for m, cases in data["runs"].items():
        for f, case in cases.items():
            print(m, f, case["counts"], len(case["groups"]), len(case["states"]))
        print("shared", len(data["shared"][m]))
        for group in data["shared"][m][:5]:
            print(len(group), *(pretty(ts[i]) for i in group[:2]))
