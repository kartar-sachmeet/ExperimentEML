"""Compare fixed and halved learning rates over four times the pilot budget."""
import argparse
import json
from pathlib import Path
from statistics import mean

import torch

from .campaign4_paired import CORPUS_SHA256, EML, load_pinned_corpus
from .campaign4_pilot import DENSE
from .models import ladder
from .run_scaling_sweep import train_run

PILOT = Path(__file__).with_name("results_campaign4_pilot")
BUDGETS = (131072, 262144, 524288)
SEEDS = (7, 31, 59)


def run(seed):
    torch.set_num_threads(1)
    corpus = load_pinned_corpus()
    pilot = json.loads((PILOT / "matched.json").read_text())
    if pilot["corpus_sha256"] != CORPUS_SHA256:
        raise ValueError("pilot corpus changed")
    reference, = [pair for pair in pilot["pairs"] if pair["seed"] == seed and pair["D"] == BUDGETS[0]]
    runs = {}
    for arm, arch in (("dense", DENSE), ("eml", EML)):
        for schedule, points in (("fixed", ()), ("halved", BUDGETS[:-1])):
            rows = train_run(corpus, ladder()[0], arch, BUDGETS, seed=seed, stream_seed=73,
                             batch=16, val_tokens=16384, device="cpu", grad_clip=1.0,
                             fixed_lr=pilot["fixed_lr_overrides"][arch], halve_after=points)
            if abs(rows[0]["val_nll_nats"] - reference[arm]["val_nll_nats"]) > 1e-5:
                raise ValueError("failed to reproduce pilot before schedule change")
            runs[f"{arm}_{schedule}"] = rows
    return dict(seed=seed, corpus_sha256=CORPUS_SHA256, initial_rates=pilot["fixed_lr_overrides"],
                halve_after=BUDGETS[:-1], torch_version=torch.__version__, runs=runs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--seed", type=int, choices=SEEDS)
    args = parser.parse_args()
    out = args.output_dir
    out.mkdir(parents=True, exist_ok=True)
    for seed in SEEDS if args.seed is None else [args.seed]:
        (out / f"seed{seed}.json").write_text(json.dumps(run(seed), indent=2, allow_nan=False) + "\n")
    if args.seed is None:
        results = [json.loads((out / f"seed{s}.json").read_text()) for s in SEEDS]
        for key in results[0]["runs"]:
            print(key, mean(r["runs"][key][-1]["val_nll_nats"] for r in results))


if __name__ == "__main__":
    main()
