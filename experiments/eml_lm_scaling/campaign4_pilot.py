"""Reproduce the three-seed CPU pilot with separate learning-rate selection."""
import argparse
import json
from pathlib import Path

import torch

from .campaign4_paired import EML, CORPUS_SHA256, compare, load_pinned_corpus
from .models import ladder
from .run_scaling_sweep import train_run

DENSE = "StandardTransformerLM"
BUDGETS = (16384, 65536, 131072)


def calibrate(corpus, arch):
    grid = []
    for exponent in range(-11, -2):
        rate = 2.0**exponent
        row, = train_run(corpus, ladder()[0], arch, [BUDGETS[-1]], seed=101,
                         stream_seed=79, batch=16, val_tokens=16384, device="cpu",
                         fixed_lr=rate, grad_clip=1.0)
        grid.append(dict(lr=rate, **row))
    best = min(grid, key=lambda row: row["val_nll_nats"])
    return dict(corpus_sha256=CORPUS_SHA256, grid=grid, best_lr=best["lr"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    out = parser.parse_args().output_dir
    out.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(1)
    corpus = load_pinned_corpus()

    def save(name, data):
        (out / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")

    kwargs = dict(shape=ladder()[0], seeds=(7, 31, 59), budgets=BUDGETS,
                  batch=16, val_tokens=16384, stream_seed=73)
    rates = {}
    for arm, arch in [("dense", DENSE), ("eml", EML)]:
        result = calibrate(corpus, arch)
        save(f"{arm}_lr_grid.json", result)
        rates[arm] = result["best_lr"]
    save("matched.json", compare(**kwargs, dense_arch=DENSE,
                                 dense_lr=rates["dense"], eml_lr=rates["eml"]))
    save("default.json", compare(**kwargs))


if __name__ == "__main__":
    main()
