"""Build Direct32 Log8 ports from the pinned BF16 checkpoint, never from 14-bit codes."""
import argparse
import hashlib
import json
from contextlib import ExitStack
from pathlib import Path

import numpy as np

from hardware.r1_parallel.pack32 import MANIFEST_SHA256, layout
from hardware.r1_f2.stage import STRIPE

CHECKPOINT = "58858233513d76b8703e72eed6ce16807b523328188e13329257fb9594462945"


def group(codes, peaks):
    """Split 32 rows into two port streams, header first, even columns on port 0."""
    if codes.shape not in ((32, 1536), (32, 8960)) or codes.dtype != np.uint8 or peaks.shape != (32,):
        raise ValueError("invalid Log8 group")
    header = peaks.astype("<i4").view("u1").reshape(2, 64)
    words = np.concatenate((header, codes.T.reshape(-1, 64)))
    return tuple(words[:, i:i+32].tobytes() for i in (0, 32))


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def pack(checkpoint, manifest, destination):
    import torch
    from safetensors import safe_open
    from experiments.eml_lm_scaling.r1_q14_model import encode

    raw = manifest.read_bytes()
    if hashlib.sha256(raw).hexdigest() != MANIFEST_SHA256 or digest(checkpoint) != CHECKPOINT:
        raise ValueError("unexpected inputs")
    entries = json.loads(raw)["entries"]
    # Retain the old sparse offsets so the executor and DDR constants are shared.
    spans = layout(entries, STRIPE)
    destination.mkdir(parents=True)
    paths = [destination / f"port{i:02}.bin" for i in range(32)]
    with ExitStack() as stack, safe_open(checkpoint, framework="pt") as model:
        ports = [stack.enter_context(p.open("w+b")) for p in paths]
        for p in ports:
            p.truncate(STRIPE >> 3)
        positions = [iter(s) for s in spans]
        for name, entry in entries.items():
            w = model.get_tensor(name)
            if list(w.shape) != entry["shape"]:
                raise ValueError(name)
            for block in w.split(1024):
                codes, scales = encode(block.float(), "Log8")
                peaks = (scales.flatten().log2() * 2**18).round().int().numpy()
                for i in range(0, len(block), 32):
                    g = i // 32 % 16
                    _, offset, _ = next(positions[g])
                    for c, data in enumerate(group(codes[i:i+32].numpy(), peaks[i:i+32])):
                        port = ports[2*g+c]
                        port.seek(offset)
                        port.write(data)
                        port.seek(offset)
                        if port.read(len(data)) != data:
                            raise IOError(port.name)
    report = dict(signature="4c384431", checkpoint=CHECKPOINT,
                  ports={p.name: digest(p) for p in paths})
    (destination / "log8.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkpoint", "manifest", "destination"):
        parser.add_argument(name, type=Path)
    pack(**vars(parser.parse_args()))
