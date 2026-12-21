"""Select the readout by validation and replay the reader on the full-sinh embeddings."""

import json
import sys
from pathlib import Path

import torch

from .parallel_eval import paired, predictions, probes
from .readout_recovery import build, file, frame_hash, load_pinned_corpus, validate
from .recurrent_eval import score, suites
from .recurrent_memory import load, train


def evaluate(folder, seed):
    test = tuple(load_pinned_corpus().batches("test", 8192, 4, 73))
    selected = []
    for kind in ("dense", "grouped", "full"):
        rows = [
            json.loads(line)
            for line in (folder / f"E{seed}{kind}.log").read_text().splitlines()
        ]
        if {r["lr"] for r in rows} != {0.008, 0.032, 0.08} or any(
            r["kind"] != kind or r["seed"] != seed for r in rows
        ):
            raise ValueError("incomplete sweep")
        info = min(rows, key=lambda r: r["val"])
        net = build(seed, kind)
        net.load_state_dict(
            torch.load(
                file(seed, kind, info["lr"]), weights_only=True, map_location="cpu"
            )
        )
        info["test"] = validate(net, test)
        info["test_hash"] = frame_hash(test)
        net.eval()
        with torch.inference_mode():
            info["recall"] = {
                n: paired(predictions(net, x), y)["both"]
                for n, (x, y) in probes()
                if n in ("mixed", "new", "decoy", "repeat")
            }
        selected.append(info)
    if len({(r["train"], r["validation"], r["params"]) for r in selected}) != 1:
        raise ValueError("unmatched training")
    print(json.dumps({"seed": seed, "selected": selected}), flush=True)
    # Last arm is always the new output design. Refit the scorer in its coordinate system.
    history = [train(seed, "A", net.base.embedding.weight, "full_")]
    for stage in ("D", "C"):
        history.append(train(seed, stage, prefix="full_"))
    reader = load(seed, "full_C")
    print(
        json.dumps(
            {
                "seed": seed,
                "stage": "full_C",
                "history": history,
                "scores": {k: score(reader, v) for k, v in suites()},
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    torch.set_num_threads(1)
    evaluate(Path(sys.argv[1]), int(sys.argv[2]))
