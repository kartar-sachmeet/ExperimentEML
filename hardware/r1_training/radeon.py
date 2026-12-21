"""Time the three resident Vulkan dispatches for each projection SGD update."""

import ctypes as ct
import json
import statistics
import sys
import time
from pathlib import Path

import numpy as np

from .bench import IDS, LR, STEPS, check, inputs, reference


def benchmark():
    gpu = ct.CDLL(str(Path(__file__).resolve().parents[1] / "r1_benchmark/gpu.so"))
    gpu.init.restype = ct.c_char_p
    device = gpu.init().decode()
    if device.startswith("error"):
        raise RuntimeError(device)
    gpu.train.argtypes = [ct.c_int, ct.c_uint, ct.c_void_p]
    hashes = {}
    cases = []
    for name, x, w, bias, target in inputs(hashes):
        n, k = w.shape
        if n not in (256, 1536) or k != 1536 or x.shape != (16, k) or LR != 0.01:
            raise ValueError("shader geometry")
        ref = w
        modes = ("dense", "eml")
        states = {mode: w.copy() for mode in modes}
        results = {mode: [] for mode in modes}
        for i in range(-2, STEPS):
            expected = reference(x, ref, bias, target)
            for mode in modes[:: (-1 if i % 2 else 1)]:
                initial = states[mode]
                data = np.concatenate(
                    [
                        initial.ravel(),
                        x.ravel(),
                        bias,
                        target.ravel(),
                        np.zeros(2 * target.size + x.size + w.size, dtype="f"),
                    ]
                )

                def call(code, n=n, data=data):
                    if gpu.train(code, n, data.ctypes.data):
                        raise RuntimeError("training dispatch")

                call(-1)
                start = time.perf_counter_ns()
                call(modes.index(mode))
                ms = (time.perf_counter_ns() - start) / 1e6
                call(-2)
                offset = w.size + x.size + n + target.size
                y = data[offset : offset + target.size].reshape(target.shape)
                loss = float(np.sum((y.astype(float) - target) ** 2) / (2 * len(x)))
                dx = data[-w.size - x.size : -w.size].reshape(x.shape)
                dw = data[-w.size :].reshape(w.shape)
                updated = data[: w.size].reshape(w.shape)
                errors = check((y, dx, dw, loss, updated), expected)
                if i >= 0:
                    states[mode] = updated.copy()
                    results[mode].append({"ms": ms, "loss": loss, "errors": errors})
            if i >= 0:
                ref = expected[-1]
        medians = {
            mode: statistics.median(s["ms"] for s in samples)
            for mode, samples in results.items()
        }
        print(name, medians, flush=True)
        cases.append({"name": name, "median_ms": medians, "samples": results})
    return {
        "device": device,
        "ids": IDS,
        "learning_rate": LR,
        "bf16_sha256": hashes,
        "cases": cases,
    }


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(
        json.dumps(benchmark(), indent=2, allow_nan=False) + "\n"
    )
