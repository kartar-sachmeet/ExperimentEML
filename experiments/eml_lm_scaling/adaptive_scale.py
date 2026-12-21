"""Small-budget CPU scale smoke test. No reuse of trained checkpoints."""

import json
import resource
import sys
from hashlib import sha256
from time import perf_counter

import torch
from torch.nn import functional as F

from .adaptive_data import battery, training
from .adaptive_eval import both
from .adaptive_lm import AdaptiveLM, objective
from .models import ladder
from .parallel_memory import Trial, frame_hash, load_pinned_corpus, validate
from .readout_recovery import FullSinh


def run(index, kind):
    torch.manual_seed(7)
    shape = ladder()[index]
    base = Trial(
        "transformer" if kind == "transformer" else "eml",
        "none" if kind == "transformer" else "joint",
        7,
        shape,
    )
    if kind == "eml":
        base.base.output = FullSinh(base.base.output)
    net = AdaptiveLM(base, shape.width)
    opt = torch.optim.AdamW(net.parameters(), lr=0.002, foreach=False)
    corpus = load_pinned_corpus()
    frames = list(corpus.batches("train", 128 * 32, 1, 73))
    digest = sha256()
    start = perf_counter()
    for i, (tx, ty) in enumerate(frames):
        rows = training(7, "core", 80 + i)
        digest.update(repr(rows).encode())
        x = torch.tensor([list(t) for t, _, _ in rows])
        y = torch.tensor([list(a) for _, a, _ in rows])
        opt.zero_grad(set_to_none=True)
        logits, stop = net(x, 3)
        lm = F.cross_entropy(net.lm(tx).flatten(0, 1), ty.flatten())
        loss = objective(logits, stop, y, "answer") + 0.3 * lm
        loss.backward()
        torch.nn.utils.clip_grad_norm_(
            net.parameters(), 1.0, error_if_nonfinite=True, foreach=False
        )
        opt.step()
        if i == 3:
            warm = perf_counter()
    end = perf_counter()
    test = tuple(corpus.batches("test", 1024, 1, 73))
    nll = validate(net.lm, test)
    net.eval()
    score = {}
    for name, rows in battery():
        if name in ("compact1", "compact3"):
            x = torch.tensor([list(t) for t, _, _ in rows])
            y = torch.tensor([a[-1] for _, a, _ in rows])
            pred = torch.cat([net.predict(z)[0] for z in x.split(10)]).argmax(-1)
            score[name] = both(pred == y)
    return {
        "kind": kind,
        "scale": index,
        "parameters": sum(p.numel() for p in net.parameters()),
        "lm_parameters": sum(p.numel() for p in net.lm.parameters()),
        "steps": len(frames),
        "train_s": end - start,
        "warm_steps_s": 28 / (end - warm),
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "text_train": frame_hash(frames),
        "text_test": frame_hash(test),
        "reason_train": digest.hexdigest(),
        "nll": nll,
        "scores": score,
    }


if __name__ == "__main__":
    torch.set_num_threads(1)
    print(json.dumps(run(int(sys.argv[1]), sys.argv[2]), allow_nan=False))
