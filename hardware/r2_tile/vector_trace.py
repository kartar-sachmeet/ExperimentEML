"""Exercise the pilot's tensor math on the pinned MLP slice and directed edges."""

import hashlib
import sys
from pathlib import Path

import numpy as np
import torch

from .fixture import R1, reference
from .pipeline import packed
from .quality import Decoder, Q, correction, drain, encode, exp, fixed, log


def program(x):
    decoder = Decoder(None)
    logs = log(x)
    angles = torch.arange(len(x))[:, None].double() / 10000 ** (
        torch.arange(8).double() / 8
    )
    cos, sin = (fixed(z.repeat(1, 2)) for z in (angles.cos(), angles.sin()))
    rotated = decoder.rotate(x, cos, sin)
    other = torch.cat((-x[:, 8:], x[:, :8]), -1)
    residual = decoder.residual(x + rotated) >> 6
    for i, row in enumerate(x):
        for a, lg in zip(row, logs[i]):
            yield 11, a, 0, 0, lg
        yield 0, 1, 0, 0, None
        for lg in logs[i]:
            yield 1, lg, 0, 0, None
        offset = (2048 - log(exp(2 * logs[i]).sum() + 1)) >> 1
        for j, a in enumerate(row):
            yield 2, logs[i, j], 2048, 0, logs[i, j] + offset
            yield 3, logs[i, j], log(cos[i, j]), a * cos[i, j] < 0, None
            r = rotated[i, j]
            yield 4, log(other[i, j]), log(sin[i, j]), other[i, j] * sin[i, j] < 0, r
            yield 5, r, rotated[0, j], 0, r - rotated[0, j]
            yield 6, a, r, 0, residual[i, j]
            yield 7, a, r, 0, a + r
            t = (a * 739) >> 16
            yield 12, a, 0, 0, t
            b = logs[i, j] + logs[i, j ^ 8]
            yield 10, t, b, 0, b + t.clamp_max(0) - log(Q + exp(-t.abs()))
        scores = ((row - row.max()) * 739) >> 16
        yield 0, 0, 0, 0, None
        for t in scores:
            yield 8, t, 0, 0, None
        denom = log(exp(scores).sum())
        for t in scores:
            yield 9, t, 0, 0, t - denom
            yield 13, t - denom, 0, 0, exp(t - denom)
    # RMS reduction above the old 32-bit magnitude limit.
    yield 0, 101, 0, 0, None
    yield 1, 6144, 0, 0, None
    yield 2, 0, 0, 0, -6144
    for a in (-33, -32, 31, 32, -(1 << 31), (1 << 31) - 1):
        yield (
            6,
            a,
            a if abs(a) > 33 else 0,
            0,
            decoder.residual(torch.tensor(a * 2 if abs(a) > 33 else a)) >> 6,
            0,
            int(abs(a) > 33),
        )
    yield 5, -(1 << 31), 1, 0, -(1 << 31), 1, 0
    yield 7, (1 << 31) - 1, 1, 0, (1 << 31) - 1, 1, 0
    yield 13, 8192, 0, 0, (1 << 31) - 1, 1, 0
    yield 1, 8192, 0, 0, None, 1, 0


def attention(x, path):
    # Synthetic 16-wide causal QK from real inputs. Caller handles byte encoding.
    keys = x - x[:1]
    a, pa = encode(x)
    b, pb = encode(keys)
    db, sb = correction(keys, b, pb)
    with path.open("w") as f:
        for i in range(len(x)):
            for j in range(i + 1):
                base = 0
                for k, peak in ((b, pb), (db, sb)):
                    dot = reference(0, zip(a[i].tolist(), k[j].tolist()), 0)
                    scale = (pa[i] + peak[j] - 1024).clamp_min(-32768)
                    y = base + int(drain(torch.tensor(dot), scale))
                    print(
                        packed([dot], 32),
                        packed([int(scale)], 16),
                        packed([base], 32),
                        packed([y], 32),
                        file=f,
                    )
                    base = y


def generate(source, root):
    assert hashlib.sha256(source.read_bytes()).hexdigest() == R1["trace_sha256"]
    x = fixed(torch.from_numpy(np.load(source)[:32]))
    attention(x, root / "attention.txt")
    with (root / "scalar-0.txt").open("w") as f:
        print("0 0 1 0 00000000 00000000 00000000 0 0 0", file=f)
        y = ov = clip = 0
        for op, a, b, c, new, *flags in program(x):
            print(
                1,
                1,
                0,
                f"{op:x}",
                *(packed([int(n)], 32) for n in (a, b, c)),
                ov,
                clip,
                packed([y], 32),
                file=f,
            )
            if new is not None:
                y = int(new)
            ov, clip = flags or (0, 0)
        print("1 1 0 0 00000000 00000000 00000000", ov, clip, packed([y], 32), file=f)


if __name__ == "__main__":
    generate(Path(sys.argv[1]) / "197.npy", Path(sys.argv[2]))
