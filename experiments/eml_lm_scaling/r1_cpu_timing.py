"""Measure both complete R1 forward paths on identical CPU inputs."""

import json
import statistics
import sys
import tempfile
import time
from pathlib import Path

import torch

from .deepseek_r1 import SHA, check, load
from .qwen_equivalence import Dot, forward, pack


@torch.inference_mode()
def run(folder):
    check(folder)
    torch.set_num_threads(6)
    model, tok = load(folder, torch.double)
    ids = tok.encode("2+3=")
    batch = pack([ids])
    with tempfile.TemporaryDirectory() as lib:
        dot = Dot(Path(lib), 6)
        dot.capture = lambda x, w: None
        times = {"dense": [], "signed": []}
        gaps = []
        for repeat in range(4):
            outputs = {}
            for name in ("dense", "signed") if repeat % 2 == 0 else ("signed", "dense"):
                start = time.perf_counter()
                outputs[name] = forward(
                    model, batch, dot if name == "signed" else None
                )[0]
                elapsed = time.perf_counter() - start
                print(repeat, name, elapsed, flush=True)
                if repeat:
                    times[name].append(elapsed)
            a, b = outputs.values()
            if (
                int(a.argmax()) != int(b.argmax())
                or int(a.argmax()) != 20
                or not torch.isfinite(b).all()
            ):
                raise ArithmeticError("decision")
            gaps.append(float((a - b).abs().max()))
    return {
        "checkpoint": SHA,
        "inputs": ids,
        "token": 20,
        "threads": 6,
        "seconds": times,
        "median_seconds": {k: statistics.median(v) for k, v in times.items()},
        "max_gap": max(gaps),
    }


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(
        json.dumps(run(Path(sys.argv[1])), indent=2, allow_nan=False) + "\n"
    )
