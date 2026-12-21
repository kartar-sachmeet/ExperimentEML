"""Fixed validation and transfer protocols for the parallel pilot."""

import json
import random
import sys
from pathlib import Path

import torch

from .chain_data import pairs
from .integrated_eval import paired, predictions
from .parallel_memory import (
    Shape,
    Trial,
    checkpoint,
    frame_hash,
    load_pinned_corpus,
    make_data,
    validate,
)


def probes():
    for name, sep, challenge, n in [
        ("adjacent", b"", None, 64),
        ("equals", b"=", None, 64),
        ("mixed", None, None, 64),
        ("new", b" holds ", None, 64),
        ("length", b" holds ", None, 256),
        ("decoy", b"=", "decoy", 64),
        ("repeat", b"=", "repeat", 64),
    ]:
        yield name, make_data(random.Random(523817), 50, sep, n, challenge)


def rule(x, y):
    # Among equally frequent training formats, take the shortest offset.
    rows = x[:, :-2]
    at = (rows == x[:, -1:]).long() * torch.arange(1, rows.size(1) + 1)
    pred = x[torch.arange(len(x)), at.max(1).values]
    return int((pred == y).view(-1, 2).all(1).sum())


def trace(net, hops, spacing=0):
    # Transform the generated clauses to the seen '=' separator, then repeatedly
    # ask the model for one edge. Only the first key is provided.
    prompts = []
    targets = []
    for p, a, q, b in pairs(67120, 50, hops, "train"):
        for text, path in ((p, a), (q, b)):
            facts = text[:-2].replace(b">", b"=").replace(b";", b";" + b" " * spacing)
            prompts.append(list(facts + b"?" + text[-2:-1]))
            targets.append(list(path))
    x, y = torch.tensor(prompts), torch.tensor(targets)
    sequence = []
    for _ in range(hops):
        token = predictions(net, x).argmax(-1)
        sequence.append(token)
        x[:, -1] = token
    ok = torch.stack(sequence, 1) == y
    return {
        "path": int(ok.all(1).view(-1, 2).all(1).sum()),
        "final": int(ok[:, -1].view(-1, 2).all(1).sum()),
    }


@torch.inference_mode()
def evaluate(row, full):
    path = checkpoint(
        *(row[k] for k in ("kind", "read", "seed", "lr", "steps", "depth")),
        large=row.get("large", False),
    )
    saved = torch.load(path, weights_only=True, map_location="cpu")
    if saved["info"] != row:
        raise ValueError("checkpoint metadata mismatch")
    net = Trial(row["kind"], row["read"], row["seed"], Shape(**row["shape"])).eval()
    net.load_state_dict(saved["weights"])
    dev = make_data(random.Random(773125), 40)
    row["dev"] = paired(predictions(net, dev[0]), dev[1])
    if not full:
        return row
    test = tuple(load_pinned_corpus().batches("test", 8192, 4, 73))
    row["test_hash"] = frame_hash(test)
    row["test"] = validate(net, test)
    net.eval()
    row["recall"] = {}
    for name, (x, y) in probes():
        result = paired(predictions(net, x), y)
        result["rule"] = rule(x, y)
        if row["read"] != "none":
            net.active = False
            result["disabled"] = paired(predictions(net, x), y)["both"]
            net.active = True
        row["recall"][name] = result
    row["chains"] = {str(h): trace(net, h) for h in (1, 2, 3)}
    return row


if __name__ == "__main__":
    torch.set_num_threads(1)
    for line in Path(sys.argv[1]).read_text().splitlines():
        print(
            json.dumps(
                evaluate(json.loads(line), sys.argv[2] == "full"), allow_nan=False
            ),
            flush=True,
        )
