"""Separate the readout from hidden projections while retaining sinh attention."""
from pathlib import Path
import json
from statistics import mean
import torch
from .ablation_factorial import load_pinned_corpus, train, CORPUS_SHA256


def run():
    torch.set_num_threads(1)
    corpus = load_pinned_corpus()
    baseline = json.loads(Path(__file__).with_name("factorial_lr32.json").read_text())
    if baseline["corpus_sha256"] != CORPUS_SHA256:
        raise ValueError("mismatched corpus")
    rows = [r for r in baseline["rows"] if r["attention"] == "sinh"]
    for i, seed in enumerate(baseline["seeds"]):
        order = ("dense_output", "dense_body")
        for arm in order if i % 2 == 0 else reversed(order):
            rows.extend(train(corpus, (arm, "sinh"), seed, baseline["budgets"], baseline["batch"],
                              baseline["val_tokens_per_checkpoint"], baseline["stream_seed"], baseline["lr"]))
    means = {arm: mean(r["val_nll_nats"] for r in rows
                       if r["projection"] == arm and r["D"] == baseline["budgets"][-1])
             for arm in ("logmup", "dense_output", "dense_body", "dense")}
    sweep = []
    for rate in (1/16, 1/8):
        for seed in baseline["seeds"]:
            measurements = train(corpus, ("logmup", "sinh"), seed, baseline["budgets"], baseline["batch"],
                                 baseline["val_tokens_per_checkpoint"], baseline["stream_seed"],
                                 baseline["lr"], output_lr=rate)
            sweep.extend(dict(output_lr=rate, **r) for r in measurements)
        means[f"eml_output_lr_{rate}"] = mean(r["val_nll_nats"] for r in sweep
                                               if r["D"] == baseline["budgets"][-1] and r["output_lr"] == rate)
    return dict(output_sweep=sweep, settings_and_controls="factorial_lr32.json", means=means, rows=rows)


if __name__ == "__main__":
    result = run()
    print(result["means"])
    Path(__file__).with_name("projection_results.json").write_text(json.dumps(result, indent=2)+"\n")
