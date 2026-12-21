"""Export layer-21 integer dot fixtures for the independent CXXRTL checker."""

import sys
from pathlib import Path

import torch


def export(source, target):
    records = torch.load(source, map_location="cpu", weights_only=True)
    with target.open("w") as stream:
        for layer, name, f, expected, a, b in records:
            print(f"# layer {layer} {name}", file=stream)
            print("dot", f, file=stream)
            for u, v in zip(a.tolist(), b.tolist(), strict=True):
                print("q", u, v, file=stream)
            print("end", expected, 0, file=stream)


if __name__ == "__main__":
    export(*map(Path, sys.argv[1:]))
