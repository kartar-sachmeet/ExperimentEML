"""Campaign IV local paired comparison.

Run with python -m experiments.eml_lm_scaling.campaign4_paired --output /tmp/c4.json
Each seed gives two continuous runs. D and train_seconds are cumulative at
each checkpoint. Timing excludes validation and setup, but can include lazy
kernel compilation. By default both arms retain their B3 optimizer and LR recipes.
"""
import argparse
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
from statistics import mean

import torch

from .assistant_and_100m_campaign import load_corpus_npz
from .models import ladder
from .run_scaling_sweep import MICRO, train_run

CORPUS = Path(__file__).with_name("b3_corpus_ctx128.npz")
CORPUS_SHA256 = "5f868ba2a24c5cbddcd4cf717e0637172d330ed0386659f2cbe7173d0319285f"
DENSE = "StandardTransformerLM_MuP"
EML = "LogMuP_PureEML_LM_ShiftAdamW"


def load_pinned_corpus():
    data = CORPUS.read_bytes()
    if sha256(data).hexdigest() != CORPUS_SHA256:
        raise ValueError("Campaign IV corpus SHA-256 mismatch")
    corpus = load_corpus_npz(BytesIO(data))
    for split in ("train", "val"):
        frames = corpus.frames[split]
        if sha256(frames).hexdigest() != corpus.manifest["splits"][split]["bytes_sha256"]:
            raise ValueError(f"{split} frame hash mismatch")
        frames.flags.writeable = False
    return corpus


def compare(*, shape=MICRO[0], seeds=(7, 31), budgets=(256, 512),
            batch=2, val_tokens=256, stream_seed=73, dense_arch=DENSE,
            dense_lr=None, eml_lr=None, device="cpu"):
    if dense_arch not in (DENSE, "StandardTransformerLM"):
        raise ValueError("unsupported dense architecture")
    if dense_lr is not None and (not math.isfinite(dense_lr) or dense_lr <= 0):
        raise ValueError("dense LR must be finite and positive")
    if eml_lr is not None and eml_lr not in {2.0**-k for k in range(32)}:
        raise ValueError("ShiftAdamW LR must equal 2^-k for k from 0 through 31")
    if device not in ("cpu", "cuda") or (device == "cuda" and not torch.cuda.is_available()):
        raise ValueError(f"unsupported or unavailable device: {device}")
    corpus = load_pinned_corpus()
    context = corpus.manifest["context"]
    if not seeds or len(set(seeds)) != len(seeds) or min(*seeds, stream_seed) < 0:
        raise ValueError("provide distinct nonnegative model seeds and a nonnegative stream seed")
    if batch < 1 or not budgets or list(budgets) != sorted(set(budgets)):
        raise ValueError("need positive batch and strictly increasing budgets")
    if any(d % (batch * context) for d in budgets[:-1]):
        raise ValueError("intermediate budgets must end on a full batch")
    for split, tokens in (("train", budgets[0]), ("train", budgets[-1]), ("val", val_tokens)):
        if tokens <= 0 or tokens % context or tokens > context * len(corpus.frames[split]):
            raise ValueError(f"invalid {split} token budget for context {context}")

    rates = {dense_arch: dense_lr, EML: eml_lr}
    pairs = []
    for index, seed in enumerate(seeds):
        # Alternate first arm to distribute startup effects across seeds.
        order = (dense_arch, EML) if index % 2 == 0 else (EML, dense_arch)
        runs = {
            arch: train_run(corpus, shape, arch, budgets, seed=seed, stream_seed=stream_seed,
                            batch=batch, val_tokens=val_tokens, device=device,
                            fixed_lr=rates[arch], grad_clip=1.0)
            for arch in order
        }
        for d, dense, eml in zip(budgets, runs[dense_arch], runs[EML], strict=True):
            for row in (dense, eml):
                if (row["D"], row["N_total"], row["seed"], row["stream_seed"], row["val_tokens"]) != (
                    d, shape.total, seed, stream_seed, val_tokens
                ):
                    raise ValueError("unmatched Campaign IV checkpoint")
            pairs.append(dict(seed=seed, D=d, dense=dense, eml=eml,
                              eml_minus_dense_nll=eml["val_nll_nats"] - dense["val_nll_nats"],
                              eml_minus_dense_seconds=eml["train_seconds"] - dense["train_seconds"]))

    summary = []
    for d in budgets:
        rows = [p for p in pairs if p["D"] == d]
        summary.append(dict(
            D=d,
            mean_eml_minus_dense_nll=mean(p["eml_minus_dense_nll"] for p in rows),
            **{arm: {metric: mean(p[arm][metric] for p in rows)
                     for metric in ("val_nll_nats", "train_seconds")} for arm in ("dense", "eml")},
        ))
    return dict(campaign="IV", device=device, fixed_lr_overrides=rates,
                corpus_sha256=CORPUS_SHA256, corpus=corpus.manifest,
                seeds=seeds, stream_seed=stream_seed, batch=batch, budgets=budgets,
                val_tokens_per_checkpoint=val_tokens, total_train_tokens=2 * len(seeds) * budgets[-1],
                total_validation_tokens=len(pairs) * 2 * val_tokens,
                cpu_threads=torch.get_num_threads(), torch_version=torch.__version__,
                pairs=pairs, means_by_budget=summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--dense-arch", choices=(DENSE, "StandardTransformerLM"), default=DENSE)
    parser.add_argument("--dense-lr", type=float, help="fixed rate for all dense parameters")
    parser.add_argument("--eml-lr", type=float, help="fixed ShiftAdamW rate (2^-k, k=0..31), no warmup")
    parser.add_argument("--seeds", type=int, nargs="+", default=[7, 31])
    parser.add_argument("--budgets", type=int, nargs="+", default=[256, 512])
    parser.add_argument("--stream-seed", type=int, default=73)
    parser.add_argument("--val-tokens", type=int, default=256)
    parser.add_argument("--batch", type=int, default=2)
    parser.add_argument("--rung", type=int, choices=range(len(ladder())), help="default: micro shape")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    report = compare(shape=MICRO[0] if args.rung is None else ladder()[args.rung],
                     device=args.device, dense_arch=args.dense_arch,
                     dense_lr=args.dense_lr, eml_lr=args.eml_lr,
                     seeds=args.seeds, budgets=args.budgets, stream_seed=args.stream_seed,
                     val_tokens=args.val_tokens, batch=args.batch)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(json.dumps(report["means_by_budget"], indent=2))


if __name__ == "__main__":
    main()
