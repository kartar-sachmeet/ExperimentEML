"""Local comparison. Run .venv/bin/python -m experiments.eml_lm_scaling.hybrid_scale"""
import os

if __name__ == "__main__":
    for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[key] = "1"

from dataclasses import asdict
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import mean, stdev
from time import perf_counter

import torch
from torch import nn
from torch.nn import functional as F

from .ablation_factorial import tangent_linear
from .campaign4_paired import CORPUS_SHA256, load_pinned_corpus
from .models import LogMuP_PureEML_LM, Shape, StandardTransformerLM, counts

ARMS = ("eml", "hybrid", "transformer")
SHAPES = (Shape(64, 128, 2, 4), Shape(96, 192, 3, 6))
ADAM = dict(lr=2**-7, betas=(0.875, 0.96875), eps=2**-24, weight_decay=2**-10)


def build(shape, arm, seed):
    if arm not in ARMS:
        raise ValueError("unknown model")
    with torch.random.fork_rng(devices=[]), torch.device("cpu"):
        torch.random.default_generator.manual_seed(seed)
        model = StandardTransformerLM(shape) if arm == "transformer" else LogMuP_PureEML_LM(shape)
        if arm == "hybrid":
            model.output = tangent_linear(model.output)
    if counts(model)["N_total"] != shape.total:
        raise ValueError("parameter count mismatch")
    return model


def frame_hash(batches):
    digest = sha256()
    for x, y in batches:
        digest.update(torch.cat((x[:, :1], y), dim=1).byte().numpy().tobytes())
    return digest.hexdigest()


@torch.no_grad()
def validate(model, batches):
    model.eval()
    total = tokens = 0
    for x, y in batches:
        total += F.cross_entropy(model(x).flatten(0, 1).double(), y.flatten(), reduction="sum").item()
        tokens += y.numel()
    model.train()
    if not math.isfinite(total):
        raise ArithmeticError("nonfinite validation loss")
    return total / tokens


def train(shape, arm, seed, training, validation, budgets, *, mixed_distance=False):
    model = build(shape, arm, seed)
    if mixed_distance:
        if arm == "transformer":
            raise ValueError("mixed distance applies only to the EML body")
        model.mixed_distance = True
    opt = torch.optim.AdamW(model.parameters(), **ADAM)
    seconds = 0.
    consumed = 0
    rows = []
    for step, (x, y) in enumerate(training, 1):
        start = perf_counter()
        opt.zero_grad(set_to_none=True)
        loss = F.cross_entropy(model(x).flatten(0, 1), y.flatten())
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
        opt.step()
        seconds += perf_counter() - start
        consumed += y.numel()
        if consumed in budgets:
            nll = validate(model, validation)
            rows.append(dict(arm=arm, seed=seed, D=consumed, steps=step, train_seconds=seconds,
                             val_nll_nats=nll, bits_per_byte=nll/math.log(2)))
    if [r["D"] for r in rows] != list(budgets):
        raise ValueError("incomplete checkpoints")
    return rows


def summary(rows, seeds, budget):
    cells = {(r["seed"], r["arm"]): r for r in rows if r["D"] == budget}
    means = {a: {k: mean(cells[s, a][k] for s in seeds)
                 for k in ("val_nll_nats", "bits_per_byte", "train_seconds")} for a in ARMS}
    paired = {}
    for other in ("eml", "transformer"):
        gaps = [cells[s, "hybrid"]["val_nll_nats"] - cells[s, other]["val_nll_nats"] for s in seeds]
        paired["hybrid_minus_" + other] = dict(mean=mean(gaps), sample_sd=stdev(gaps), by_seed=gaps)
    return dict(D=budget, means=means, paired_nll_nats=paired)


def run(shapes=SHAPES, seeds=(7, 31, 59), budgets=(16384, 65536), batch=4,
        val_tokens=4096, stream_seed=73):
    if torch.get_num_threads() > 2:
        raise ValueError("set torch CPU threads to at most two")
    corpus = load_pinned_corpus()
    context = corpus.manifest["context"]
    if len(seeds) < 2 or len(set(seeds)) != len(seeds):
        raise ValueError("need multiple distinct seeds")
    if (not budgets or list(budgets) != sorted(set(budgets)) or batch < 1
            or any(d <= 0 or d % (batch*context) for d in budgets)):
        raise ValueError("budgets must increase at batch boundaries")
    # Materialize once so all widths, seeds and arms replay exactly the same tensors.
    training = tuple(corpus.batches("train", budgets[-1], batch, stream_seed))
    validation = tuple(corpus.batches("val", val_tokens, batch, stream_seed))
    hashes = dict(train=frame_hash(training), val=frame_hash(validation))
    scales = []
    for shape in shapes:
        rows = []
        for i, seed in enumerate(seeds):
            offset = i % len(ARMS)
            for arm in ARMS[offset:] + ARMS[:offset]:
                rows.extend(train(shape, arm, seed, training, validation, budgets))
                print(shape.width, seed, arm, rows[-1]["val_nll_nats"], rows[-1]["train_seconds"], flush=True)
        scales.append(dict(shape=asdict(shape), parameters=shape.total, rows=rows,
                           summary=[summary(rows, seeds, d) for d in budgets]))
    if hashes != dict(train=frame_hash(training), val=frame_hash(validation)):
        raise RuntimeError("input batches changed")
    runs = len(shapes)*len(seeds)*len(ARMS)
    return dict(corpus_sha256=CORPUS_SHA256, ordered_frames_sha256=hashes, context=context,
                stream_seed=stream_seed, seeds=seeds, batch=batch, budgets=budgets,
                val_tokens_per_checkpoint=val_tokens, total_train_tokens=runs*budgets[-1],
                total_validation_tokens=runs*len(budgets)*val_tokens, optimizer="AdamW",
                optimizer_options=ADAM, grad_clip=1., torch_version=torch.__version__,
                device="cpu", threads=torch.get_num_threads(), scales=scales,
                initialization="Native LogMuP and StandardTransformerLM. Hybrid replaces only the "
                               "LogMuP readout with its trainable dense linearization at zero.")


if __name__ == "__main__":
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    result = run()
    Path(__file__).with_name("hybrid_scale_metrics.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n")
