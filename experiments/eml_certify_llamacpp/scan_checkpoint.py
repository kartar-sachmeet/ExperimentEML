"""How often does finding F1 touch real weights? Scans safetensors files for 256-weight super-blocks with a tiny
maximum and quantizes exactly those with upstream's Q6_K. Usage: scan_checkpoint.py model.safetensors ..."""
import json
import struct
import sys

import numpy as np

from common import Lib


def tensors(path):
    with open(path, "rb") as f:
        n = struct.unpack("<Q", f.read(8))[0]
        header = json.loads(f.read(n))
    mm = np.memmap(path, np.uint8, "r")
    for name, v in header.items():
        if name != "__metadata__":
            a, b = v["data_offsets"]
            yield name, v["dtype"], v["shape"], mm[8 + n + a:8 + n + b]


def as_f32(dt, raw):
    if dt == "BF16":
        return (np.frombuffer(raw, np.uint16).astype(np.uint32) << 16).view(np.float32)
    return np.frombuffer(raw, {"F16": np.float16, "F32": np.float32}[dt]).astype(np.float32)


def scan(path, lib):
    rows = {}
    total = 0
    for name, dt, shape, raw in tensors(path):
        if len(shape) < 2 or shape[-1] % 256 or dt not in ("BF16", "F16", "F32"):
            continue
        w = as_f32(dt, raw).reshape(-1, 256)
        amax = np.abs(w).max(1)
        total += len(w)
        idx = np.flatnonzero((amax > 0) & (amax < 1.25e-4))
        if not idx.size:
            continue
        erased = {}
        for q in ("q6_K", "q4_K", "q2_K"):
            y = lib.roundtrip(q, w[idx].ravel()).reshape(-1, 256)
            erased[q] = int((~y.any(1)).sum())
        rows[name] = {"superblocks": len(w), "tiny": int(idx.size), "erased": erased,
                      "matrix_rows_touched": int(len(np.unique(idx // (shape[-1] // 256)))),
                      "median_superblock_max": float(np.median(amax)), "tiny_max": float(amax[idx].max())}
    return {"superblocks": total, "tensors": rows}


if __name__ == "__main__":
    lib = Lib()
    for p in sys.argv[1:]:
        print(p.rsplit("/", 2)[-2:], json.dumps(scan(p, lib), indent=1))
