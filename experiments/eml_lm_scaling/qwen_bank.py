"""Construct a real layer-21 down-projection tile and check bank simulation counters."""

import hashlib
import json
import sys
from pathlib import Path

import torch

from .qwen_compact import compress
from .qwen_integer import SHA, Integer, quant

LANES = (1, 4, 16, 32, 64, 128)
LINKS = (0, 128, 512, 1024, 2048, 4096)


def fixture(folder):
    from safetensors import safe_open

    records = torch.load(folder / "unseen.dots", weights_only=True, map_location="cpu")
    layer, key, _, _, x, w = records[-2]
    if (layer, key) != (21, "down"):
        raise ValueError("expected layer 21 peak")
    with (folder / "model.safetensors").open("rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != SHA:
            raise ValueError("checkpoint")
    with safe_open(folder / "model.safetensors", framework="pt") as src:
        weights = quant(src.get_tensor("model.layers.21.mlp.down_proj.weight"))
    row = int((weights == w).all(1).nonzero().item())
    start = row // 128 * 128
    tile = weights[start : start + 128]
    e = Integer()

    def pack(t):
        log = e.encode(t).long()
        return (log & 0xFFFFFFFF) | ((t < 0).long() << 32) | ((t == 0).long() << 33)

    f = (
        (59 - 13 - ((e.encode(x).max() + e.encode(tile).amax(1)) >> 18))
        .clamp(0, 62)
        .long()
    )
    expected = e.dot(x[None], tile, "down")
    with (folder / "compact.bin").open("wb") as dest:
        for t in [torch.tensor(tile.shape), pack(x), compress(tile), f, expected]:
            dest.write(t.numpy().astype("<i8").tobytes())
    with (folder / "bank.bin").open("wb") as dest:
        for t in [torch.tensor(tile.shape), pack(x), pack(tile), f, expected]:
            dest.write(t.numpy().astype("<i8").tobytes())
    (folder / "tile.json").write_text(
        json.dumps(
            {
                "checkpoint": SHA,
                "layer": layer,
                "projection": key,
                "peak_row": row,
                "start": start,
                "shape": list(tile.shape),
                "fixture_sha256": hashlib.sha256(
                    (folder / "bank.bin").read_bytes()
                ).hexdigest(),
            }
        )
    )


def report(folder, prefix="bank", weight_bits=34):
    data = json.loads((folder / "tile.json").read_text())
    data["weight_bits"] = weight_bits
    data["fixture_sha256"] = hashlib.sha256(
        (folder / f"{prefix}.bin").read_bytes()
    ).hexdigest()
    rows, width = data["shape"]
    runs = []
    for n in LANES:
        lines = (folder / f"{prefix}{n}.txt").read_text().splitlines()
        for link, line in zip(LINKS, lines, strict=True):
            lanes, bits, cycles, sent, received = map(int, line.split())
            if (lanes, bits, sent, received) != (n, link, rows * width // n, rows):
                raise ValueError(line)
            lower = max(
                sent,
                (rows * (width * weight_bits + 7) + bits - 1) // bits if bits else 0,
            )
            if cycles < lower or cycles > lower + 10:
                raise ValueError(line)
            runs.append(
                {
                    "lanes": n,
                    "bits_per_cycle": link,
                    "cycles": cycles,
                    "issued": sent,
                    "rows_matched": received,
                    "terms_per_cycle": rows * width / cycles,
                }
            )
    data["runs"] = runs
    (folder / f"qwen_{prefix}_bank.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    if sys.argv[2] == "fixture":
        fixture(folder)
    elif sys.argv[2] == "compact":
        report(folder, "compact", 14)
    elif sys.argv[2] == "report":
        report(folder)
    else:
        raise ValueError(sys.argv[2])
