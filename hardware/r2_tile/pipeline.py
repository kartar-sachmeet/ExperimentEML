"""Expand each real v1 burst to two identical depth-128 banks for paired VCDs."""

import sys
from pathlib import Path

from .reference import TABLE


def packed(values, bits):
    return "".join(f"{x & ((1 << bits) - 1):0{bits // 4}x}" for x in reversed(values))


def signed(x):
    return x - (1 << 32) if x >= 1 << 31 else x


def scaled(dot, scale, base):
    shift = 13 - (scale >> 9)
    x = abs(dot) * TABLE[scale & 511]
    x = (x + (1 << (shift - 1))) >> shift if shift > 0 else x << -shift
    term = -x if dot < 0 else x
    clipped = max(-(1 << 31), min((1 << 31) - 1, term))
    total = clipped + base
    y = max(-(1 << 31), min((1 << 31) - 1, total))
    return y, int(term != clipped or y != total)


def stream(path, concurrent):
    lines = [line.split() for line in path.read_text().splitlines()]
    zero, zx = lines[0][8:10]
    yield (
        0,
        0,
        1,
        0,
        0,
        0,
        0,
        "007f",
        zero,
        zx,
        "00000000",
        "0000000000000000",
        0,
        0,
        0,
        0,
        0,
        "0000",
        "0000",
        0,
        "00",
        0,
        0,
        0,
    )
    for group in range(8):
        start = 1 + (group // 4) * 101 + 16 + (group % 4) * 20
        beats = [r[8:10] for r in lines[start : start + 20] if r[4] == "1"]
        sums = [int(r[-1], 16) for r in lines[start + 20 : start + 24]]
        assert len(beats) == 16 and all(sums)
        gold = {}
        bases = {}
        for t in range(-128, 391):
            issue = 0 <= t < 256
            write = t < 128
            w, x = beats[t % 16] if issue else (zero, zx)
            valid = 129 <= t < 385
            ctx, pair = divmod((t - 129) % 128, 32) if valid else (0, 0)
            scales = [0, 0]
            if valid:
                values, flags, prior = [], 0, []
                for lane in range(2):
                    row = 2 * pair + lane
                    dot = 8 * signed((sums[ctx] >> (32 * row)) & 0xFFFFFFFF)
                    # Independent Q9 peaks. Second bank exercises scratch accumulation.
                    scale = (row * 73 + ctx * 41 + group * 7) % 1024 - 1536
                    if t >= 257:
                        scale -= 2017
                    if group == 0 and row < 4:
                        scale = [32767, -32768, 0, 6656][row]
                    scales[lane] = scale
                    base = bases.get((ctx, row), 0)
                    y, flag = scaled(dot, scale, base)
                    prior.append(base)
                    bases[ctx, row] = y
                    flags |= flag << lane
                    values.append(y)
                gold[t] = packed(prior, 32), flags, packed(values, 32)
            base = gold[t - 4][0] if t - 4 in gold else "0000000000000000"
            done = t - 5 in gold
            flags, result = gold[t - 5][1:] if done else (0, 0)
            active = group >= 4 and (128 if concurrent else 0) <= t < (
                256 if concurrent else 128
            )
            yield (
                int(active),
                int(done),
                0,
                int(write),
                int(issue),
                0,
                1,
                "007f",
                w,
                x,
                packed(scales, 16),
                base,
                1,
                int(issue),
                int(valid),
                (1 if t < 0 else 2) if write else 0,
                1 << (t // 128) if issue else 0,
                f"{t % 128 if write else 0:04x}",
                f"{t % 128 if issue else 0:04x}",
                ctx,
                f"{pair:02x}",
                int(done),
                flags,
                result,
            )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    for mode in range(3):
        for overlap in (0, 1):
            with (root / f"c{mode}-{overlap}.txt").open("w") as f:
                for row in stream(root / f"{mode}-real.txt", overlap):
                    print(*row, file=f)
