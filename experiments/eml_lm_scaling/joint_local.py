"""Matched CPU training on real bytes, paired retrieval and addition modulo ten."""
import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import random
from time import process_time, perf_counter

import torch
from torch.nn import functional as F

from .distance_pilot import batch
from .hybrid_scale import build, frame_hash, load_pinned_corpus, validate, CORPUS_SHA256, ADAM
from .models import ladder

ROOT = Path(__file__).parent / "local_runs"
ARMS = ("transformer", "eml", "hybrid", "mixed", "mixed_pair", "hybrid_lm", "mixed_lm", "transformer_lm")
SEEDS = (7, 31)


class PairEmbedding(torch.nn.Embedding):
    """Keep odd channels from this byte and even channels from its predecessor."""
    left_context = 1

    def forward(self, ids):
        x = super().forward(ids)
        previous = F.pad(x[:, :-1, ::2], (0, 0, 1, 0))
        return torch.stack((previous, x[:, :, 1::2]), -1).flatten(-2)


def make_model(scale, arm, seed):
    if arm not in ARMS or scale not in (2, 3):
        raise ValueError("unsupported arm or scale")
    arm = arm.removesuffix("_lm")
    model = build(ladder()[scale], "hybrid" if arm.startswith("mixed") else arm, seed)
    if arm.startswith("mixed"):
        model.mixed_distance = True
    if arm == "mixed_pair":
        model.embedding = PairEmbedding.from_pretrained(model.embedding.weight, freeze=False)
    return model


def sums(rng, length, count, heldout):
    rows, answers = [], []
    choices = [(a,b) for a in range(10) for b in range(10) if ((a+3*b)%5 == 0) == heldout]
    for a,b in rng.choices(choices, k=count):
        buf = rng.choices(b"abcdefghijklmnopqrstuvwxyz ", k=length-4)
        rows.append(buf + list(f"{a}+{b}=".encode()))
        answers.append(48+(a+b)%10)
    return torch.tensor(rows), torch.tensor(answers)


def stream(corpus, seed):
    rng = random.Random(1000+seed)
    for x,y in corpus.batches("train", 65536, 4, 73):
        recall, labels = batch(rng, 128, 2)
        math, result = sums(rng, 128, 2, False)
        yield torch.cat((x, recall, math)), y, torch.cat((labels, result))


def train(scale, arm, seed, root=ROOT):
    torch.set_num_threads(1)
    root.mkdir(exist_ok=True, parents=True)
    model = make_model(scale, arm, seed)
    corpus = load_pinned_corpus()
    val = tuple(corpus.batches("val", 8192, 4, 73))
    data = list(stream(corpus, seed))
    digest = sha256()
    for tensors in data:
        for t in tensors:
            digest.update(t.byte().numpy().tobytes())
    opt = torch.optim.AdamW(model.parameters(), **{**ADAM, "lr": .003})
    curve = []
    start, cpu = perf_counter(), process_time()
    for i,(x,y,a) in enumerate(data, 1):
        opt.zero_grad(set_to_none=True)
        logits = model(x[:4] if arm.endswith("_lm") else x)
        lm = F.cross_entropy(logits[:4].flatten(0, 1), y.flatten())
        aux = lm.new_zeros(()) if arm.endswith("_lm") else F.cross_entropy(logits[4:, -1], a)
        loss = lm + .5 * aux
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
        opt.step()
        if i % 32 == 0:
            curve.append([i, lm.item(), aux.item()])
    info = dict(scale=scale, shape=asdict(ladder()[scale]), parameters=ladder()[scale].total,
                arm=arm, seed=seed, train_wall_s=perf_counter()-start, train_cpu_s=process_time()-cpu,
                curve=curve, data_hash=digest.hexdigest(), val_hash=frame_hash(val),
                corpus_sha=CORPUS_SHA256, torch_version=str(torch.__version__))
    info["val_nll"] = validate(model, val)
    file = root/f"s{scale}_{arm}_{seed}.pt"
    torch.save(dict(info=info, weights=model.state_dict()), file)
    print(json.dumps(info), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("arm", choices=ARMS)
    args = p.parse_args()
    for seed in SEEDS:
        for scale in (2, 3):
            train(scale, args.arm, seed)
