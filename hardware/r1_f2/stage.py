"""Offline DMA plan for the one-prompt, two-decision R1 smoke test.

No device or network access. Pin bytes independently of mutable local manifests.
"""

import hashlib
import json
import sys
from pathlib import Path

GIB = 1 << 30
STRIPE = 1352217344
CONSTANTS = 8589941672
FILES = (
    (
        "channel0.bin",
        "HBM",
        0,
        STRIPE,
        "3be70d0c0a74e7f54b1fee6807f99a315e2847a5c60a8425f06b77d43b68d43b",
    ),
    (
        "channel1.bin",
        "HBM",
        2 * GIB,
        STRIPE,
        "bd55b80530d475e45f1246ab4ff63f59f6750f2803552b0067e95c420039429e",
    ),
    (
        "constants.bin",
        "DDR",
        16 * GIB,
        CONSTANTS,
        "6f6417f93a2d0b637378fd2e6f81ce2ef4b3535a4bec1446ea1c195ed4d8c2e3",
    ),
)


def layout(files=FILES):
    limits = {"HBM": 16 * GIB, "DDR": 64 * GIB}
    end = {"HBM": 0, "DDR": 14 * GIB}  # Reserve the full KV aperture.
    loads = []
    for name, space, base, size, digest in files:
        padding = (-size) % 64
        if size <= 0 or base % 64 or base < end[space]:
            raise ValueError(f"overlap or invalid alignment: {name}")
        end[space] = base + size + padding
        if end[space] > limits[space]:
            raise ValueError(f"capacity exceeded: {space}")
        loads.append(
            {
                "file": name,
                "space": space,
                "offset": base,
                "bytes": size,
                "zero_pad": padding,
                "sha256": digest,
            }
        )
    return {
        "loads": loads,
        "kv_bytes": 14 * GIB,
        "expected_tokens": [692, 151649],
        "weight_beats": 169027168,
    }


def verify(image, fixture):
    plan = layout()
    for item in plan["loads"]:
        path = (fixture if item["space"] == "DDR" else image) / item["file"]
        if path.stat().st_size != item["bytes"]:
            raise ValueError(f"size mismatch: {path}")
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != item["sha256"]:
            raise ValueError(f"content mismatch: {path}")
    return plan


if __name__ == "__main__":
    print(json.dumps(verify(*map(Path, sys.argv[1:])), indent=2))
