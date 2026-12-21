"""Offline coefficient synthesis. Each 64-bit row stores base and positive delta."""

import itertools
from math import exp2, log2
from pathlib import Path


def generate():
    for name, fn in [("exp", exp2), ("log", lambda x: log2(1 + x))]:
        endpoints = [round(fn(i / 512) * (1 << 30)) for i in range(513)]
        data = "".join(
            f"{a:08x}{b - a:08x}\n" for a, b in itertools.pairwise(endpoints)
        )
        Path(__file__).with_name(name + ".hex").write_text(data)


if __name__ == "__main__":
    generate()
