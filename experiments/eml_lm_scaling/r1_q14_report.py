"""Validate the completed --full progress file and export paired document scores."""
import argparse
import json
from pathlib import Path

import numpy as np

from . import r1_q14_model as q

study = q.study
MODES = ("BF16", "INT8-Q14", "Log8-Q14")


def summarize(docs):
    """Resample documents within domains, sharing indices across all formats."""
    rng = np.random.default_rng(study.SEED)
    summary = {}
    for domain in ("wiki", "python", "all"):
        group = [d for d in docs if domain == "all" or d["domain"] == domain]
        sizes = np.array([d["tokens"] for d in group])
        total = int(sizes.sum())
        strata = []
        for label in sorted({d["domain"] for d in group}):
            pool = [i for i, d in enumerate(group) if d["domain"] == label]
            strata.append(rng.choice(pool, size=(study.DRAWS, len(pool))))
        indices = np.concatenate(strata, axis=1)
        denominators = sizes[indices].sum(1)
        scores, samples, losses, paired = {}, {}, {}, {}
        for mode in MODES:
            rows = [doc["scores"][mode] for doc in group]
            score, draws = {}, {}
            for metric, field in (("nll", "loss"), ("agreement", "agree"), ("accuracy", "correct")):
                values = np.array([r[field] for r in rows])
                if field == "loss":
                    losses[mode] = values
                else:
                    score[field] = int(values.sum())
                score[metric] = float(values.sum() / total)
                draws[metric] = values[indices].sum(1) / denominators
            score["perplexity"] = float(np.exp(score["nll"]))
            draws["perplexity"] = np.exp(draws["nll"])
            scores[mode], samples[mode] = score, draws
            for other in samples:
                if other == mode:
                    continue
                comparison = dict(lower_nll_docs=int((losses[mode] < losses[other]).sum()))
                for metric in draws:
                    delta = score[metric] - scores[other][metric]
                    ci = np.quantile(draws[metric] - samples[other][metric], [.025, .975])
                    comparison[metric] = dict(delta=delta, ci95=ci.tolist())
                paired[f"{mode} minus {other}"] = comparison
        summary[domain] = dict(documents=len(group), tokens=total, scores=scores, paired=paired)
    return summary


def report(state):
    plan = state["plan"].copy()
    expected = plan.pop("docs")
    docs, timing = [], []
    size = plan["batch_size"]
    if size != 8 or len(expected) != 64 or set(state["batches"]) != {str(i) for i in range(8)}:
        raise ValueError("incomplete run")
    for i in range(0, 64, size):
        batch = state["batches"][str(i//size)]
        runs = batch["runs"]
        if batch["docs"] != expected[i:i+size] or set(runs) != set(MODES):
            raise ValueError("mismatched documents or missing mode")
        if any(not 0 < r["seconds"] < np.inf for r in runs.values()):
            raise ValueError("invalid timing")
        timing.append({m: dict(seconds=r["seconds"], peak_kib=r["peak_kib"])
                       for m, r in runs.items()})
        for doc, *rows in zip(batch["docs"], *(runs[m]["rows"] for m in MODES), strict=True):
            scores = {}
            for mode, row in zip(MODES, rows, strict=True):
                pred = row["pred"]
                matches = sum(a == b for a, b in zip(pred, rows[0]["pred"], strict=True))
                if (len(pred) != doc["tokens"] or row["agree"] != matches
                        or not 0 <= row["correct"] <= len(pred) or not np.isfinite(row["loss"])):
                    raise ValueError("invalid document scores")
                scores[mode] = {k: row[k] for k in ("loss", "agree", "correct")}
            docs.append(dict(**doc, scores=scores))
    summary = summarize(docs)
    throughput = {}
    for mode in MODES:
        seconds = sum(t[mode]["seconds"] for t in timing)
        throughput[mode] = dict(seconds=seconds, tokens_per_second=summary["all"]["tokens"]/seconds)
    return dict(plan=plan, wiki_revision=study.REV, code_revision=study.COMMIT,
                seed=study.SEED, draws=study.DRAWS, timing=timing, throughput=throughput,
                summary=summary, documents=docs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    study.save(args.output, report(json.loads((q.WORK/"full.json").read_text())))
