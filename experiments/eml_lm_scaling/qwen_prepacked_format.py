"""Offline Qwen image writer and striped 32-lane matrix codec."""

import hashlib
import json
import shutil
from pathlib import Path

import numpy as np
import torch

from .qwen_compact import compress, expand, table
from .qwen_integer import SHA, Integer, quant

FORMAT = "qwen-q18-32x14-v1"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def geometry(rows, depth):
    if rows <= 0 or rows % 32 or depth <= 0 or depth % 8:
        raise ValueError("expected complete 32-row groups and 512-bit beats")
    return rows // 32, 2 + depth * 7 // 8


def stripe(code, peaks):
    rows, depth = code.shape
    groups, beats = geometry(rows, depth)
    if peaks.shape != (rows,) or code.min() < 0 or code.max() >= 16384:
        raise ValueError("invalid peaks or codes")
    buf = np.empty((groups, beats * 64), dtype=np.uint8)
    buf[:, :128] = np.asarray(peaks, dtype="<i4").reshape(groups, 32).view("u1")
    # Four lanes occupy seven bytes. Drop only the unused top byte.
    lanes = code.reshape(groups, 32, depth).transpose(0, 2, 1)
    lanes = lanes.reshape(-1, 4).astype("<u8")
    words = lanes[:, 0] | lanes[:, 1] << 14 | lanes[:, 2] << 28 | lanes[:, 3] << 42
    buf[:, 128:] = (
        words.astype("<u8").view("u1").reshape(-1, 8)[:, :7].reshape(groups, -1)
    )
    return tuple(side.tobytes() for side in buf.reshape(-1, 2, 32).transpose(1, 0, 2))


def unstripe(channels, rows, depth):
    groups, beats = geometry(rows, depth)
    if len(channels) != 2 or any(len(c) != groups * beats * 32 for c in channels):
        raise ValueError("incorrect channel sizes")
    buf = np.stack([np.frombuffer(c, "u1").reshape(-1, 32) for c in channels], 1)
    buf = buf.reshape(groups, beats * 64)
    peaks = buf[:, :128].view("<i4").flatten()
    octets = np.zeros((rows * depth // 4, 8), dtype="u1")
    octets[:, :7] = buf[:, 128:].reshape(-1, 7)
    words = octets.view("<u8").ravel()
    lanes = np.empty((len(words), 4), dtype=np.uint16)
    for i in range(4):
        lanes[:, i] = (words >> (14 * i)) & 16383
    code = lanes.reshape(groups, depth, 32).transpose(0, 2, 1)
    return np.ascontiguousarray(code.reshape(rows, depth)), peaks


def convert(folder: Path, dest: Path):
    from safetensors import safe_open

    path = folder / "model.safetensors"
    if digest(path) != SHA:
        raise ValueError("checkpoint")
    lut = table(Integer(3))
    dest.mkdir(parents=True, exist_ok=True)
    entries = {}
    zeros = 0
    with (
        safe_open(path, framework="pt") as src,
        (dest / "channel0.bin").open("wb") as low,
        (dest / "channel1.bin").open("wb") as high,
        (dest / "vectors.bin").open("wb") as vectors,
    ):
        for name in sorted(src.keys()):
            t = src.get_tensor(name)
            if t.dtype != torch.bfloat16 or t.ndim not in (1, 2):
                raise TypeError(name)
            entries[name] = {
                "shape": list(t.shape),
                "offset": (low if t.ndim == 2 else vectors).tell(),
            }
            for chunk in t.split(1024):
                raw = quant(chunk)
                code = compress(raw)
                zeros += int((raw == 0).sum())
                if t.ndim == 1:
                    vectors.write(code.numpy().astype("<u2").tobytes())
                    continue
                peaks = expand(code, lut).amax(1)
                a, b = stripe(code.numpy(), peaks.numpy())
                low.write(a)
                high.write(b)
    files = {
        name: {"bytes": (dest / name).stat().st_size, "sha256": digest(dest / name)}
        for name in ("channel0.bin", "channel1.bin", "vectors.bin")
    }
    shutil.copyfile(folder / "tokenizer.json", dest / "tokenizer.json")
    manifest = {
        "format": FORMAT,
        "checkpoint": SHA,
        "files": files,
        "tensors": entries,
        "zeros": zeros,
    }
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(files, flush=True)
