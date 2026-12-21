"""Integer MAC reference for the Qwen HBM replay cases."""

import json
import sys
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import torch

from . import qwen_hbm
from .qwen_integer import UNIT, quant
from .qwen_prepacked_format import geometry, unstripe

MASK = (1 << 26) - 1


def mac_codes(x: torch.Tensor) -> torch.Tensor:
    """Pack raw Q32.32 int64 activations into 34-bit words."""
    if x.dtype != torch.int64:
        raise TypeError("expected int64 activations")
    mag = x.abs()
    if (mag < 0).any():
        raise OverflowError("INT64_MIN needs a 64-bit magnitude exponent")
    # Integer bit length keeps values just below powers of two exact.
    top = mag
    ea = (mag != 0).long()
    for bits in (32, 16, 8, 4, 2, 1):
        shift = (top >= 1 << bits).long() * bits
        top = top >> shift
        ea = ea + shift
    ma = (mag >> (ea - 26).clamp_min(0)) << (26 - ea).clamp_min(0)
    return ((x == 0).long() << 33) | ((x < 0).long() << 32) | (ea << 26) | ma


def _scale(magnitude, shift):
    if shift >= 0:
        return magnitude << shift
    return (magnitude + (1 << (-shift - 1))) >> -shift


def mac_dot(codes, weights, peaks):
    """One activation against packed weight rows, with unbounded integer sums."""
    activation = [
        (a >> 32 & 1, a >> 26 & 63, 0 if a >> 33 else a & MASK) for a in codes.tolist()
    ]
    depth = len(activation)
    maxea = max(e for _, e, _ in activation)
    base = (46 if depth == 4864 else 49) - (maxea - 33)
    result = []
    for row, peak in zip(weights, peaks.tolist(), strict=True):
        fraction = min(62, max(0, base - (peak >> 18)))
        total = 0
        for (sign, ea, ma), w in zip(activation, row.tolist(), strict=True):
            ew = (w >> 7) & 63
            if ew and ma:
                term = _scale(ma * (128 + (w & 127)), ea + ew + fraction - 98)
                total += -term if sign ^ (w >> 13) else term
        value = _scale(abs(total), 32 - fraction)
        result.append(-value if total < 0 else value)
    return torch.tensor(result, dtype=torch.int64)


def _errors(samples):
    dense, eml, mac = (torch.cat(column) for column in zip(*samples, strict=True))
    report = {"outputs": dense.numel()}
    for name, values in (("eml", eml), ("mac", mac)):
        delta = values.double() / UNIT - dense
        report[name] = {
            "relative_l2": (delta.norm() / dense.norm()).item(),
            "max_abs": delta.abs().max().item(),
        }
    return report


def fixtures(folder, image, original, out):
    """Verify the original EML replay, then replace only activations and gold."""
    from safetensors import safe_open

    with TemporaryDirectory() as work:
        qwen_hbm.fixtures(folder, image, Path(work))
        for name in ("cases.bin", "cases.json"):
            if (Path(work) / name).read_bytes() != (original / name).read_bytes():
                raise ValueError(f"original fixture mismatch in {name}")

    meta = json.loads((original / "cases.json").read_text())
    words = np.fromfile(original / "cases.bin", dtype="<i8")
    records = torch.load(folder / "unseen.dots", weights_only=True, map_location="cpu")
    samples = []
    groups = []
    pos = 0
    with (
        safe_open(folder / "model.safetensors", framework="pt") as src,
        (image / "channel0.bin").open("rb") as low,
        (image / "channel1.bin").open("rb") as high,
    ):
        for name, cases in groupby(meta, key=lambda c: c["matrix"]):
            op = "q" if name.endswith("q_proj.weight") else "down"
            xs = [a for layer, key, _, _, a, _ in records if layer == 21 and key == op]
            w = quant(src.get_tensor(name))
            depth = w.shape[1]
            blocks, beats = geometry(128, depth)
            for i, tiles in groupby(cases, key=lambda c: c["activation"]):
                x = xs[i]
                codes = mac_codes(x)
                dense = (w.double() / UNIT) @ (x.double() / UNIT)
                batch = []
                for tile in tiles:
                    offset = tile["offset"]
                    if tuple(words[pos : pos + 2]) != (depth, offset):
                        raise ValueError("case header")
                    channels = []
                    for stream in (low, high):
                        stream.seek(offset)
                        channels.append(stream.read(blocks * beats * 32))
                    weights, peaks = unstripe(channels, 128, depth)
                    gold = mac_dot(codes, weights, peaks)
                    pos += 2
                    words[pos : pos + depth] = codes.numpy()
                    pos += depth
                    eml = torch.from_numpy(words[pos : pos + 128].copy())
                    row = tile["row"]
                    batch.append((dense[row : row + 128], eml, gold))
                    words[pos : pos + 128] = gold.numpy()
                    pos += 128
                samples.extend(batch)
                groups.append({"matrix": name, "activation": i, **_errors(batch)})
    if pos != words.size:
        raise ValueError("trailing fixture data")
    report = {"reference": "dense float64 from Q32.32 inputs", **_errors(samples)}
    report["groups"] = groups
    out.mkdir(parents=True, exist_ok=True)
    words.tofile(out / "mac.bin")
    (out / "errors.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    torch.set_num_threads(2)
    fixtures(*map(Path, sys.argv[1:]))
