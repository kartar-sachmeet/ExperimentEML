"""Collect predeclared gates separately from follow-up diagnostics."""

import json
import sys
from pathlib import Path


def verdict(scores):
    required = ("compact3", "compact5", "send2", "novel3", "reverse3", "count3")
    missed = [k for k in required if scores[k]["both"] < 40]
    for name in ("compact3", "compact5"):
        s = scores[name]
        if s["both"] - s["budgets"][0] < 10:
            missed.append(name + "_gain")
    for name in ("compact1", "compact2", "compact3", "compact5"):
        if scores[name]["right_depth"] < 80:
            missed.append(name + "_depth")
    return missed


def collect(folder):
    rows = []
    for seed in (7, 31):
        for arm in ("answer", "assisted", "strict"):
            for phase in ("core", "language"):
                base = folder / f"{seed}{arm}{phase}"
                row = json.loads(base.with_suffix(".json").read_text())
                if (row["seed"], row["arm"], row["phase"]) != (seed, arm, phase):
                    raise ValueError("checkpoint metadata mismatch")
                row["training"] = [
                    json.loads(line)
                    for line in base.with_suffix(".log").read_text().splitlines()
                ]
                if phase == "language":
                    row["failed_gates"] = verdict(row["scores"])
                rows.append(dict(experiment="main", **row))
        for arm in ("answer", "roles"):
            row = json.loads((folder / f"{seed}{arm}.extra").read_text())
            if arm == "roles":
                row["training"] = [
                    json.loads(line)
                    for line in (folder / f"roles{seed}.log").read_text().splitlines()
                ]
            rows.append(dict(experiment="prose", **row))
    for name, pattern in [
        ("ablate", "*.ablate"),
        ("depth", "depth.jsonl"),
        ("patch", "patch.jsonl"),
        ("scale", "*.scale"),
    ]:
        records = [
            json.loads(l)
            for f in sorted(folder.glob(pattern))
            for l in f.read_text().splitlines()
        ]
        if len(records) != (6 if name == "scale" else 4):
            raise ValueError("incomplete trial")
        if (
            name == "scale"
            and len(
                {(r["text_train"], r["text_test"], r["reason_train"]) for r in records}
            )
            != 1
        ):
            raise ValueError("unmatched inputs")
        rows.extend(dict(experiment=name, **r) for r in records)
    inputs = {}
    for r in rows:
        if r["experiment"] in ("main", "prose", "ablate"):
            for name, s in r["scores"].items():
                if inputs.setdefault(name, s["sha"]) != s["sha"]:
                    raise ValueError("evaluation data changed")
    return rows


if __name__ == "__main__":
    for row in collect(Path(sys.argv[1])):
        print(json.dumps(row, allow_nan=False))
