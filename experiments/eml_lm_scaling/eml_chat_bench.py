"""Compare the original and prepared native decoder on one fixed prefix."""

import copy
import json
import statistics
import time

import torch

from .eml_chat import native, native_load, prepare


@torch.inference_mode()
def benchmark(limit=180):
    torch.set_num_threads(3)
    base, digest = native_load()
    candidate = copy.deepcopy(base)
    start = time.perf_counter()
    prepared = prepare(candidate)
    setup = time.perf_counter() - start
    times = {"original": [], "prepared": []}
    models = {"original": base, "prepared": prepared}
    for model in models.values():
        native(model, "hi", 2)
    results = []
    for i in range(4):
        order = list(models) if i % 2 == 0 else list(reversed(models))
        for name in order:
            start = time.perf_counter()
            r = native(models[name], "hi", limit)
            times[name].append(time.perf_counter() - start)
            results.append(r)
    if any(r != results[0] for r in results):
        raise ArithmeticError("reply changed")
    return {
        "checkpoint": digest,
        "threads": torch.get_num_threads(),
        "prompt": "hi",
        "limit": limit,
        "reply": results[0],
        "setup_seconds": setup,
        "seconds": times,
        "median_ratio": statistics.median(times["original"])
        / statistics.median(times["prepared"]),
    }


if __name__ == "__main__":
    print(json.dumps(benchmark(), indent=2))
