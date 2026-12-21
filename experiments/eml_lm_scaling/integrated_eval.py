"""Evaluate each matched trial on CPU, including a same-weight memory ablation."""

import json
import random
import sys
from hashlib import sha256
from pathlib import Path

import torch
from torch.nn import functional as F

from .frozen_binding import pairs
from .integrated_trial import ARMS, build_arm, filename
from .joint_local import batch, frame_hash, load_pinned_corpus, sums, validate


def predictions(model, x):
    return torch.cat([model(z)[:, -1] for z in x.split(max(1, 1024 // x.size(1)))])


def paired(out, y):
    pred = out.argmax(-1)
    good = pred == y
    return {
        "pairs": y.numel() // 2,
        "both": int(good.reshape(-1, 2).all(1).sum()),
        "correct": int(good.sum()),
        "changed": int((pred[::2] != pred[1::2]).sum()),
        "nll": F.cross_entropy(out, y).item(),
    }


def metrics(model, test):
    scores = {"text_nll": validate(model, test)}
    for n, count in [(128, 100), (512, 20)]:
        x, y = batch(random.Random(149271 + n), n, count)
        scores[f"recall{n}"] = paired(predictions(model, x), y)
    x, y = sums(random.Random(911), 128, 100, True)
    scores["heldout_addition"] = int((predictions(model, x).argmax(-1) == y).sum())
    rows = list(pairs(277, 40))
    outputs = []
    for start in range(0, len(rows), 8):
        seq = [torch.tensor(list(z)) for z, _, _ in rows[start : start + 8]]
        out = model(torch.nn.utils.rnn.pad_sequence(seq, batch_first=True))
        outputs.append(out[torch.arange(len(seq)), [len(s) - 1 for s in seq]])
    scores["bindings"] = paired(
        torch.cat(outputs), torch.tensor([y for _, _, y in rows])
    )
    return scores


@torch.inference_mode()
def evaluate(device, seed, arm):
    test = tuple(load_pinned_corpus().batches("test", 8192, 4, 73))
    path = filename(device, seed, arm)
    state = torch.load(path, map_location="cpu", weights_only=True)
    model = build_arm(arm, seed).eval()
    model.load_state_dict(state["weights"])
    info = state["info"]
    if (info["device"], info["seed"], info["arm"]) != (device, seed, arm):
        raise ValueError("checkpoint mismatch")
    info["checkpoint_sha"] = sha256(path.read_bytes()).hexdigest()
    info["test_hash"] = frame_hash(test)
    info["scores"] = metrics(model, test)
    if arm == "memory":
        model.enabled = False
        info["disabled"] = metrics(model, test)
    return info


def collect(folder):
    records = []
    for device, seed in [("cpu", 7), ("cpu", 31), ("cuda", 7)]:
        group = [
            json.loads((folder / f"{device}{seed}{arm}.json").read_text())
            for arm in ARMS
        ]
        if [(r["device"], r["seed"], r["arm"]) for r in group] != [
            (device, seed, a) for a in ARMS
        ]:
            raise ValueError("wrong group")
        for row in group:
            path = folder / f"{device}{seed}{row['arm']}.transfer"
            row["transfer"] = json.loads(path.read_text())
            if row["steps"] != 128 or any(
                row["transfer"][k]["pairs"] != 50 for k in ("adjacent", "equals")
            ):
                raise ValueError("unexpected evaluation or training budget")
        records.extend(group)
    for seed in (7, 31):
        if len({r["data_hash"] for r in records if r["seed"] == seed}) != 1:
            raise ValueError("unmatched training data")
    if len({(r["steps"], r["test_hash"], r["corpus"]) for r in records}) != 1:
        raise ValueError("mismatched steps or corpus")
    return records


if __name__ == "__main__":
    torch.set_num_threads(1)
    if len(sys.argv) == 2:
        for row in collect(Path(sys.argv[1])):
            print(json.dumps(row, allow_nan=False))
        sys.exit(0)
    else:
        result = evaluate(sys.argv[1], int(sys.argv[2]), sys.argv[3])
    print(json.dumps(result, allow_nan=False))
