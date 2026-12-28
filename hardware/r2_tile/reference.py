"""Integer oracle for the R2 vector instruction stream."""

import hashlib
import math
import sys
from pathlib import Path

import numpy as np

from hardware.r1_local.accuracy import encode
from hardware.r2_tile.fixture import R1, ROOT, reference

Q = 65536
TABLE = [
    32768 + ((int(x, 16) >> 15) & 32767)
    for x in (ROOT / "hardware/qwen_hbm/exp36.hex").read_text().split()
]


def log(x):
    if not x:
        return -Q
    n = abs(x).bit_length() - 1
    fraction = (abs(x) << 9) >> n
    return (n - 16) * 512 + int(512 * math.log2(fraction / 512))


def exp(x):
    return (TABLE[x % 512] << max(0, 1 + x // 512)) >> max(0, -1 - x // 512)


def program(rows):
    # op, a, b, c, expected output after edge (None holds previous y).
    for i, row in enumerate(rows):
        xs = list(map(int, np.rint(row * Q)))
        logs = list(map(log, xs))
        for x, l in zip(xs, logs):
            yield 11, x, 0, 0, l
        yield 0, 1, 0, 0, None
        total = 1
        for l in logs:
            yield 1, l, 0, 0, None
            total += exp(2 * l)
        for l in logs:
            yield 2, l, 2048, 0, l + ((2048 - log(total)) // 2)
        for j, (x, l) in enumerate(zip(xs, logs)):
            k = j ^ 8
            angle = (i + 1) / (10000 ** ((j % 8) / 8))
            u, v = math.cos(angle), math.sin(angle)
            p, r = log(round(u * Q)), log(round(v * Q))
            neg, flip = int(x * u < 0), int((xs[k] * v < 0) ^ (j < 8))
            yield 3, l, p, neg, None
            rot = (-1) ** neg * exp(l + p) + (-1) ** flip * exp(logs[k] + r)
            yield 4, logs[k], r, flip, rot
            if not i:
                if not j:
                    base = []
                base.append(rot)
            yield 5, rot, base[j], 0, rot - base[j]
            t = (x * 739) // Q
            yield 12, x, 0, 0, t
            yield 10, t, l + logs[k], 0, l + logs[k] + min(t, 0) - log(Q + exp(-abs(t)))
        scores = [(x - max(xs)) * 739 // Q for x in xs]
        yield 0, 0, 0, 0, None
        for t in scores:
            yield 8, t, 0, 0, None
        denom = log(sum(map(exp, scores)))
        for t in scores:
            yield 9, t, 0, 0, t - denom
            yield 13, t - denom, 0, 0, exp(t - denom)

        # Two independent PE dots with separate peak scales.
        def coded(a):
            peak = max(abs(a))
            codes = (np.frombuffer(encode(a)[0], dtype=np.uint32) >> 8) & 255
            recon = (
                np.array(
                    [
                        0
                        if not (z & 127)
                        else (-1 if z & 128 else 1) * 2 ** ((1 - (z & 127)) / 8)
                        for z in codes.tolist()
                    ]
                )
                * peak
            )
            return codes.tolist(), log(round(float(peak) * Q)), recon

        query, qp, _ = coded(rows[(i + 1) % len(rows)])
        key, kp, recon = coded(row)
        delta, dp, _ = coded((row - recon).astype(np.float32))
        result = 0
        for op, w, scale in [(14, key, qp + kp - 1024), (15, delta, qp + dp - 1024)]:
            dot = reference(0, zip(query, w), 0)
            yield 6, dot, scale, 0, None
            for _ in range(16):
                yield 7, 0, 0, 0, None
            shift = 13 - scale // 512
            result += (-1 if dot < 0 else 1) * (
                (abs(dot) * TABLE[scale % 512] + (1 << (shift - 1))) >> shift
            )
            yield op, 0, 0, 0, result


def generate(path, rows):
    with path.open("w") as f:
        print("0 0 1 0 00000000 00000000 00000000 0", file=f)
        y = 0
        for op, a, b, c, new in program(rows):
            print(
                1,
                1,
                0,
                f"{op:x}",
                *(f"{n & 0xFFFFFFFF:08x}" for n in (a, b, c, y)),
                file=f,
            )
            if new is not None:
                y = new
        print("1 1 0 0 00000000 00000000 00000000", f"{y & 0xFFFFFFFF:08x}", file=f)


if __name__ == "__main__":
    src, out = map(Path, sys.argv[1:])
    assert (
        hashlib.sha256((src / "197.npy").read_bytes()).hexdigest() == R1["trace_sha256"]
    )
    generate(out / "v-real.txt", np.load(src / "197.npy")[:32])
    generate(
        out / "v-uniform.txt",
        np.random.default_rng(713).uniform(-1, 1, (32, 16)).astype(np.float32),
    )
