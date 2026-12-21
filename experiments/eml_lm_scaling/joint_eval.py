"""Score ALL metrics on the same saved checkpoint for each run."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import random
import math
from statistics import mean

import torch

from .distance_pilot import batch, BINS
from .frozen_binding import pairs
from .joint_local import ARMS, SEEDS, ROOT, make_model, load_pinned_corpus, frame_hash, validate, sums


def load(path):
    state = torch.load(path, map_location="cpu", weights_only=True)
    info = state["info"]
    model = make_model(info["scale"], info["arm"], info["seed"])
    model.load_state_dict(state["weights"])
    return model.eval(), info


def recall(model, length, count):
    scores = []
    for pos in BINS:
        x,y = batch(random.Random(19000 + length + pos), length, count, pos)
        step = max(1, 1024//length)
        last = torch.cat([model(z)[:, -1] for z in x.split(step)])
        pred = last.argmax(-1)
        both = (pred == y).reshape(-1, 2).all(1)
        scores.append(dict(position=pos, pairs=count, both=int(both.sum()), digits=int((pred==y).sum()),
                           changed=int((pred[::2]!=pred[1::2]).sum())))
    return scores


@torch.inference_mode()
def evaluate(path, test):
    model, info = load(path)
    info["checkpoint_sha"] = sha256(path.read_bytes()).hexdigest()
    info["test_nll"] = validate(model, test)
    model.eval()
    info["test_hash"] = frame_hash(test)
    info["retrieval"] = {str(n): recall(model, n, count) for n,count in ((128,20), (512,4), (2048,1))}
    math = {}
    for heldout in (True, False):
        x,y = sums(random.Random(911), 128, 100, heldout)
        pred = torch.cat([model(z)[:, -1].argmax(-1) for z in x.split(8)])
        math["heldout" if heldout else "train_domain"] = int((pred==y).sum())
    info["sum_correct_of_100"] = math
    # Transfer test to natural-language prompts with a supplied answer stem.
    rows = list(pairs(277, 40))
    correct = []
    for i in range(0, len(rows), 8):
        block = rows[i:i+8]
        seqs = [torch.tensor(list(buf)) for buf,_,_ in block]
        out = model(torch.nn.utils.rnn.pad_sequence(seqs, batch_first=True))
        pred = out[torch.arange(len(seqs)), [len(s)-1 for s in seqs]].argmax(-1)
        correct.extend((pred == torch.tensor([y for _,_,y in block])).tolist())
    info["prose_both_of_40"] = int(torch.tensor(correct).view(-1,2).all(1).sum())
    info["prose_digits_of_80"] = sum(correct)
    return info


def report(rows):
    index = {(r["scale"], r["arm"], r["seed"]):r for r in rows}
    if len(rows) != len(index) or len(rows) != len(SEEDS)*len(ARMS)*2:
        raise ValueError("duplicate or incomplete experiment")
    for r in rows:
        if not all(math.isfinite(r[k]) for k in ("val_nll","test_nll","train_cpu_s")):
            raise ValueError("nonfinite metric")
        if r["val_hash"] == r["test_hash"]:
            raise ValueError("validation/test stream reuse")
        for length, count in (("128",20),("512",4),("2048",1)):
            bins = r["retrieval"][length]
            if tuple(b["position"] for b in bins) != BINS or any(
                not (0 <= b["both"] <= b["changed"] <= b["pairs"] == count
                     and 2*b["both"] <= b["digits"] <= count+b["both"]) for b in bins
            ):
                raise ValueError("invalid paired scores")
    for seed in SEEDS:
        for key in ("data_hash", "val_hash", "test_hash", "corpus_sha"):
            if len({r[key] for r in rows if r["seed"]==seed}) != 1:
                raise ValueError(f"unmatched {key}")
    summaries = []
    for scale in (2,3):
        for arm in ARMS:
            group = [index[scale, arm, s] for s in SEEDS]
            rec = {}
            for n in group[0]["retrieval"]:
                bins = [b for r in group for b in r["retrieval"][n]]
                rec[n] = {k:sum(b[k] for b in bins) for k in bins[0] if k!="position"}
            summaries.append(dict(scale=scale,arm=arm,
                                  **{k:mean(r[k] for r in group) for k in
                                     ("test_nll", "val_nll", "train_cpu_s", "prose_both_of_40")},
                                  arithmetic_pct=mean(r["sum_correct_of_100"]["heldout"] for r in group),
                                  retrieval=rec))
    return dict(protocol=dict(steps=128, optimizer="AdamW", lr=.003, language_targets=65536,
                              val_targets=8192, test_targets=8192, context_bytes=128, stream_seed=73,
                              joint_retrieval_pairs=256, joint_arithmetic_examples=256,
                              loss="language CE + 0.5 * auxiliary CE for joint arms", threads=1),
                summary=summaries, rows=sorted(rows, key=lambda r:(r["scale"],r["arm"],r["seed"])))


if __name__ == "__main__":
    torch.set_num_threads(1)
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="*", type=Path)
    args = parser.parse_args()
    if args.paths:
        test = tuple(load_pinned_corpus().batches("test",8192,4,73))
        for path in args.paths:
            result = evaluate(path, test)
            path.with_suffix(".json").write_text(json.dumps(result)+"\n")
            print(path, result["test_nll"], flush=True)
    else:
        rows = []
        for i in (2,3):
            for a in ARMS:
                for s in SEEDS:
                    stem = ROOT/f"s{i}_{a}_{s}"
                    row = json.loads(stem.with_suffix(".json").read_text())
                    if ((row["scale"], row["arm"], row["seed"]) != (i,a,s)
                            or sha256(stem.with_suffix(".pt").read_bytes()).hexdigest() != row["checkpoint_sha"]):
                        raise ValueError(f"stale evaluation for {stem}")
                    rows.append(row)
        Path(__file__).with_suffix(".json").write_text(json.dumps(report(rows), indent=2)+"\n")
