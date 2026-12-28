"""Repack the pinned R1 v2 vectors, weights and independent mathematical gold."""

import hashlib
import json
import runpy
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
R1 = json.loads((ROOT / "docs/research/R1_ARRAY_V2_LOG_NATIVE.json").read_text())
reference = runpy.run_path(str(ROOT / "tests/test_r1_tile.py"))["reference"]


def tile(source, dest, mode, trace):
    name = ("log8", "int8", "bf16")[mode]
    bits = 16 if mode == 2 else 8

    def read(file, n):
        data = (source / name / trace / file).read_bytes()
        assert (
            hashlib.sha256(data).hexdigest()
            == R1["arrays"][name][trace]["sha256"][file]
        )
        return np.array([line.decode() for line in data.split()]).reshape(-1, n)

    x = read("vectors.hex", 16)
    w = read("weights.hex", 16)
    y = read("golden.hex", 16).reshape(2, 32, 16)
    zero = "0" * (bits * 16)
    with dest.open("w") as f:
        print(
            0,
            0,
            1,
            0,
            0,
            0,
            0,
            "000f",
            zero,
            "0" * bits,
            0,
            0,
            0,
            0,
            0,
            "0000",
            "0000",
            0,
            0,
            file=f,
        )
        for epoch in range(2):
            # First fill, then four different matrices. Load the next during issue.
            for t in range(-16, 85):
                active = 0 <= t < 80
                m, j = divmod(t, 20)
                bank = 1 << (m % 2)
                write = t < 0 or (m < 3 and j < 16)
                issue = active and j % 5 != 4
                ra = j - j // 5 if active and j < 19 else 0
                wa = t + 16 if t < 0 else j if write else 0
                ready = t < 0 or (active and (m == 3 or j < 16 or j == 19)) or t >= 80
                # After the last issue the next bank is already readable.
                xr = 0 <= t < 79
                group = (t - 20) // 20
                valid = 20 <= t and t % 20 < 4
                ctx = t % 20 if valid else 0
                k = epoch * 4 + m
                weights = "".join(w[k * 4 : k * 4 + 4, ra][::-1]) if issue else zero
                inputs = (
                    "".join(x[k * 4 : k * 4 + 4, ra][::-1]) if issue else "0" * bits
                )
                result = (
                    "".join(
                        y[
                            epoch,
                            (epoch * 4 + group) * 4 + ctx,
                            group * 4 : group * 4 + 4,
                        ][::-1]
                    )
                    if valid
                    else "0"
                )
                print(
                    epoch,
                    int(valid),
                    0,
                    int(write),
                    int(issue),
                    1,
                    0,
                    "000f",
                    weights,
                    inputs,
                    int(ready),
                    int(xr),
                    int(valid),
                    (3 - bank) if write else 0,
                    bank if issue else 0,
                    f"{wa:04x}",
                    f"{ra:04x}",
                    ctx,
                    result,
                    file=f,
                )


if __name__ == "__main__":
    source, root = map(Path, sys.argv[1:])
    for mode in range(3):
        for trace in ("real", "uniform"):
            tile(source, root / f"{mode}-{trace}.txt", mode, trace)
