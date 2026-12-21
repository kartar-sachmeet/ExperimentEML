"""CPU byte LM factorial. Run python -m experiments.eml_lm_scaling.ablation_factorial."""
import argparse
import json
import math
from dataclasses import asdict
from itertools import product
from pathlib import Path
from statistics import mean
from time import perf_counter

import torch
from torch import nn
from torch.nn import functional as F

from .assistant_and_100m_campaign import evaluate_val_nll
from .campaign4_paired import CORPUS_SHA256, load_pinned_corpus
from .models import (LogMuP_PureEML_LM, LogMuP_Sinh2, Shape, counts,
                     eml_center, eml_sinh_attn)

ARMS = tuple(product(("dense", "logmup"), ("standard", "sinh")))
SHAPE = Shape(32, 64, 1, 2)


@torch.no_grad()
def tangent_linear(layer):
    """Match value and Jacobian at zero, then allow all dense entries to train."""
    dense = nn.Linear(layer.din, layer.dout)
    plus, minus = layer.weights.clamp(-10, 3.3).exp().unbind()
    # d(2 sinh(tanh(x/2)))/dx = 1 at zero. Outputs interleave the two groups.
    left, right = (plus - minus).unbind()
    dense.weight.copy_(torch.block_diag(left, right).view(2, -1, layer.din)
                       .transpose(0, 1).reshape(layer.dout, layer.din))
    dense.bias.copy_(layer.bias)
    return dense


class FactorialBlock(nn.Module):
    def __init__(self, source, attention):
        super().__init__()
        self.heads = source.heads
        self.attention = attention
        for name, layer in source.named_children():
            self.add_module(name, layer)

    def forward(self, x, bias):
        b, t, d = x.shape
        z = eml_center(x)
        q, k, v = [p(z).reshape(b, t, self.heads, -1).transpose(1, 2)
                   for p in (self.q, self.k, self.v)]
        if self.attention == "sinh":
            out = eml_sinh_attn(q, k, v, bias)
        else:
            out = F.scaled_dot_product_attention(q, k, v, attn_mask=bias)
        x = x + self.o(out.transpose(1, 2).reshape(b, t, d))
        return x + self.down(F.softplus(self.up(eml_center(x))))


def build(shape, seed, projection, attention):
    if (projection, attention) not in (*ARMS, ("dense_output", "sinh"), ("dense_body", "sinh")):
        raise ValueError("unknown ablation arm")
    with torch.random.fork_rng(devices=[]), torch.device("cpu"):
        torch.random.default_generator.manual_seed(seed)
        model = LogMuP_PureEML_LM(shape)
        if projection != "logmup":
            parents = {"dense": [*model.blocks, model], "dense_output": [model],
                       "dense_body": list(model.blocks)}[projection]
            for parent in parents:
                for name, layer in list(parent.named_children()):
                    if isinstance(layer, LogMuP_Sinh2):
                        setattr(parent, name, tangent_linear(layer))
        model.blocks = nn.ModuleList(FactorialBlock(b, attention) for b in model.blocks)
    if counts(model)["N_total"] != shape.total:
        raise ValueError("parameter count mismatch")
    return model


def train(corpus, arm, seed, budgets, batch, val_tokens, stream_seed, lr, output_lr=None):
    model = build(SHAPE, seed, *arm)
    params = model.parameters()
    if output_lr is not None:
        params = [{"params": [*model.embedding.parameters(), *model.blocks.parameters()]},
                  {"params": model.output.parameters(), "lr": output_lr, "weight_decay": 2**-17 / output_lr}]
    optimizer = torch.optim.AdamW(params, lr=lr, betas=(0.875, 0.96875),
                                  eps=2**-24, weight_decay=2**-17 / lr)
    elapsed = 0.
    consumed = 0
    rows = []
    for x, y in corpus.batches("train", budgets[-1], batch, stream_seed):
        start = perf_counter()
        optimizer.zero_grad(set_to_none=True)
        loss = F.cross_entropy(model(x).flatten(0, 1), y.flatten())
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
        optimizer.step()
        elapsed += perf_counter() - start
        consumed += y.numel()
        if consumed in budgets:
            nll = evaluate_val_nll(model, corpus, val_tokens, batch, stream_seed, "cpu")
            if not math.isfinite(nll):
                raise ArithmeticError("nonfinite validation loss")
            rows.append(dict(seed=seed, projection=arm[0], attention=arm[1], D=consumed,
                             val_nll_nats=nll, train_seconds=elapsed))
    return rows


def summarize(rows, seeds, budget):
    group = {(r["seed"], r["projection"], r["attention"]): r for r in rows if r["D"] == budget}
    cells = {}
    for arm in ARMS:
        cells["_".join(arm)] = {
            key: mean(group[seed, *arm][key] for seed in seeds)
            for key in ("val_nll_nats", "train_seconds")
        }
    effects = []
    for seed in seeds:
        ds, dh, ls, lh = [group[seed, *arm]["val_nll_nats"] for arm in ARMS]
        effects.append(dict(logmup_minus_dense=((ls-ds)+(lh-dh))/2,
                            sinh_minus_standard=((dh-ds)+(lh-ls))/2,
                            interaction=(lh-ls)-(dh-ds)))
    return dict(D=budget, means=cells,
                paired_nll_effects={k: mean(e[k] for e in effects) for k in effects[0]})


def run(seeds=(7, 31, 59, 97), budgets=(4096, 16384, 65536), batch=4,
        val_tokens=4096, stream_seed=73, lr=2**-9):
    corpus = load_pinned_corpus()
    context = corpus.manifest["context"]
    if not seeds or len(set(seeds)) != len(seeds) or not math.isfinite(lr) or lr <= 0:
        raise ValueError("need distinct seeds and a positive finite LR")
    if (not budgets or list(budgets) != sorted(set(budgets)) or batch <= 0
            or any(d <= 0 or d % (batch * context) for d in budgets)
            or budgets[-1] > len(corpus.frames["train"]) * context
            or not 0 < val_tokens <= len(corpus.frames["val"]) * context or val_tokens % context):
        raise ValueError("invalid batch or token budgets")
    rows = []
    for i, seed in enumerate(seeds):
        offset = i % len(ARMS)
        for arm in ARMS[offset:] + ARMS[:offset]:
            rows.extend(train(corpus, arm, seed, budgets, batch, val_tokens, stream_seed, lr))
            print(seed, *arm, rows[-1]["val_nll_nats"], rows[-1]["train_seconds"], flush=True)
    return dict(corpus_sha256=CORPUS_SHA256, context=context, seeds=seeds, stream_seed=stream_seed,
                shape=asdict(SHAPE), parameters=SHAPE.total, batch=batch, budgets=budgets,
                val_tokens_per_checkpoint=val_tokens, device="cpu", threads=torch.get_num_threads(),
                torch_version=torch.__version__, optimizer="AdamW", lr=lr, grad_clip=1.,
                betas=[0.875, 0.96875], eps=2**-24, weight_decay=2**-17 / lr,
                dense_init="LogMuP Jacobian at zero, trainable full matrix including readout",
                total_train_tokens=len(ARMS)*len(seeds)*budgets[-1],
                total_validation_tokens=len(rows)*val_tokens,
                summary=[summarize(rows, seeds, d) for d in budgets], rows=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("ablation_results.json"))
    parser.add_argument("--lr", type=float, default=2**-9)
    args = parser.parse_args()
    torch.set_num_threads(1)
    report = run(lr=args.lr)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
