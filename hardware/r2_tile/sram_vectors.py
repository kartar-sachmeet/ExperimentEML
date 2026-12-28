"""Replay pinned Log8 slices through an actual load port, independently of reads."""

import hashlib
import json
import sys
from pathlib import Path

from .fixture import reference, tile
from .pipeline import packed, scaled, stream
from .system_energy import ARTIFACT


def matched(path, phase):
    # Preserve the v2 activity windows and expected outputs. The old weights
    # port supplied read data, even during concurrent writes. Fill from that
    # data 128 clocks earlier, then hold the write bus quiet when idle.
    rows = list(stream(path, phase))
    orig = "".join(" ".join(map(str, r)) + "\n" for r in rows)
    key = ("issue", "overlap")[phase]
    expected = json.loads(ARTIFACT.read_text())["v2"]["measured"]["log8"][key]
    assert hashlib.sha256(orig.encode()).hexdigest() == expected["sha256"]["input"]
    for i, row in enumerate(rows):
        prev = rows[max(0, i - 1)]
        r = list(row)
        r[8] = rows[i + 128][8] if row[3] else "0" * 128
        r[1], r[10:12], r[14], r[19:] = prev[1], prev[10:12], prev[14], prev[19:]
        yield r


def full_depth(path):
    # Mix different real slices at each 16-word boundary. Rotating the
    # activation sequence across blocks makes high address bits observable.
    rows = list(stream(path, False))
    beats = [rows[129 + g * 519 : 145 + g * 519] for g in range(8)]
    init = list(rows[0])
    init[7] = "01ff"
    yield init
    words, xs, gold = [], [], {}
    for bank in range(2):
        for i in range(512):
            block, j = divmod(i, 16)
            group = (block + bank * 3 + block // 8) % 8
            words.append(beats[group][j][8])
            xs.append(beats[(block // 4 + bank) % 8][(j + block) % 16][9])
        offset = bank * 512
        for ctx in range(4):
            for pair in range(32):
                results = []
                for lane in range(2):
                    row = pair * 2 + lane
                    dot = reference(
                        0,
                        [
                            (
                                int(xs[i], 16) >> (8 * ctx) & 255,
                                int(words[i], 16) >> (8 * row) & 255,
                            )
                            for i in range(offset, offset + 512)
                        ],
                        False,
                    )
                    y, flag = scaled(dot, -1024, 0)
                    assert not flag
                    results.append(y)
                gold[offset + 514 + ctx * 32 + pair] = packed(results, 32)
    for t in range(-512, 1160):
        w, x = t < 512, 0 <= t < 1024
        valid = t in gold
        done = t - 5 in gold
        ctx, pair = divmod((t - 514) % 512, 32) if valid else (0, 0)
        yield (
            0,
            int(done),
            0,
            int(w),
            int(x),
            0,
            1,
            "01ff",
            words[t + 512] if w else init[8],
            xs[t] if x else init[9],
            "fc00fc00",
            init[11],
            1,
            int(x),
            int(valid),
            (1 if t < 0 else 2) if w else 0,
            1 << (t // 512) if x else 0,
            f"{t % 512 if w else 0:04x}",
            f"{t % 512 if x else 0:04x}",
            ctx,
            f"{pair:02x}",
            int(done),
            0,
            gold.get(t - 5, 0),
        )


def generate(source, work):
    work.mkdir(parents=True, exist_ok=True)
    path = work / "0-real.txt"
    tile(source, path, 0, "real")
    for name, rows in (
        ("issue", matched(path, 0)),
        ("overlap", matched(path, 1)),
        ("depth512", full_depth(path)),
    ):
        with (work / f"{name}.txt").open("w") as f:
            for row in rows:
                print(*row, file=f)


if __name__ == "__main__":
    generate(*map(Path, sys.argv[1:]))
