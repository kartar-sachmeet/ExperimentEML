"""Extract the test's matched loads and generate the two gate-level schedules."""
from pathlib import Path
import runpy
import hashlib
import json
from unittest.mock import patch

import numpy as np
from hardware.r1_local.accuracy import encode
from activity_reference import Q, forward_lse
import sys


def matched_rows(out):
    # Record values before packing, without duplicating the fixture RNG history.
    normalized = []
    def record(values):
        packed, scale = encode(values)
        normalized.append(values / scale)
        return packed, scale

    with patch("hardware.r1_local.accuracy.encode", record):
        fixture = runpy.run_path("tests/test_r1_tile.py")
    stream = [list(map(int, line.split())) for line in fixture["vectors"](True).splitlines()]
    rows = [[], [], [], []]
    for i, command in enumerate(stream):
        op = command[6]
        if command[1:4] != [1, 1, 15] or op not in (0, 1, 2):
            continue
        writes = stream[i-16:i]
        if [v[1:4] for v in writes] != [[1, 0, j] for j in range(16)]:
            continue
        pairs = [(v[4], v[5]) for v in writes]
        rows[op].append((pairs, fixture["reference"](op, pairs, 0)))
    assert [len(r) for r in rows] == [32, 32, 32, 0] and len(normalized) == 64
    errors = []
    for x, w in zip(normalized[::2], normalized[1::2]):
        pairs = [(round(float(a)*Q), round(float(b)*Q)) for a,b in zip(x,w)]
        value = forward_lse(pairs)
        errors.append(value - fixture["reference"](3, pairs, 0))
        rows[3].append((pairs, value))
    meta = dict(normalized_f32le_sha256=hashlib.sha256(
        np.asarray(normalized, dtype="<f4").tobytes()).hexdigest(),
        lse_minus_rounded_fp64_q22=errors)
    (out / "reference.json").write_text(json.dumps(meta, indent=2)+"\n")
    return rows


def trace(rows, op, reload):
    enabled = 0
    def edge(reset=0, valid=0, run=0, index=0, x=0, w=0, idle=1, response=0, value=0):
        return (enabled, reset, valid, run, index, x, w, op, idle, response, value)

    def reduction(row, load):
        pairs, value = row
        if load:
            for j, (x, w) in enumerate(pairs):
                yield edge(valid=1, index=j, x=x, w=w)
        yield edge(valid=1, run=1, index=15, idle=0)
        for _ in range(40 if op == 3 else 17):
            yield edge(idle=0)
        yield edge(idle=0, response=1, value=value)
        yield edge()

    yield edge(reset=1, idle=0)
    yield from reduction(rows[-1], True)
    enabled = 1
    for row in rows:
        for repetition in range(4):
            yield from reduction(row, reload or repetition == 0)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    for op, rows in enumerate(matched_rows(out)):
        for policy in ("reuse4", "reload"):
            dest = out / ("log8", "int8", "bf16", "lse")[op] / policy
            dest.mkdir(parents=True)
            with (dest / "cycles.txt").open("w") as file:
                for edge in trace(rows, op, policy == "reload"):
                    print(*edge, file=file)
