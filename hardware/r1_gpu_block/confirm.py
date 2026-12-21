"""Randomized repeat of complete steps without the intervening phase probes."""

import hashlib
import json
import random
import sys
import time
from pathlib import Path
from statistics import median

import numpy as np

from .bench import PARAMS, Block, inputs, oracle


def confirm():
    data = inputs(0)
    ref = oracle(data)
    b = Block(data)
    expected = {
        **ref,
        **{"new" + k: data[k].double() - 0.01 * ref["d" + k] for k in PARAMS},
    }
    names = ["dense", "eml", "dense_small", "eml_small", "dense_tiled", "eml_tiled"]
    plans = {name: b.plan(i % 4, i >= 4)[0] for i, name in enumerate(names)}
    samples = {name: [] for name in names}
    order = []
    rng = random.Random(1701)
    fingerprints = {}
    for repetition in range(27):
        this = rng.sample(names, len(names))
        if repetition >= 3:
            order.append(this)
        for name in this:
            t = time.perf_counter_ns()
            b.run(plans[name])
            ms = (time.perf_counter_ns() - t) / 1e6
            if repetition >= 3:
                samples[name].append(ms)
            # Audit all 26 tensors across the block. Keep readback outside timing.
            if repetition in (0, 26):
                digest = hashlib.sha256()
                for key, values in expected.items():
                    flat = values.flatten()
                    for p in (0, flat.numel() // 2, flat.numel() - 128):
                        off = b.idx[key] + p
                        b.run(None, off, 128)
                        observed = b.mem[off : off + 128]
                        np.testing.assert_allclose(
                            observed, flat[p : p + 128].numpy(), atol=0.002, rtol=0.002
                        )
                        digest.update(observed)
                if (
                    fingerprints.setdefault(name, digest.hexdigest())
                    != digest.hexdigest()
                ):
                    raise ValueError("unstable " + name)
    result = {
        "device": b.device,
        "order": order,
        "step_ms": samples,
        "sample_hashes": fingerprints,
    }
    for name, times in samples.items():
        print(name, median(times), flush=True)
    return result


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(
        json.dumps(confirm(), indent=2, allow_nan=False) + "\n"
    )
