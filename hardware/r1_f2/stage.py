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
# Canonical "image" from docs/research/R1_DIRECT32_LOG8.json, also used by v2.
LOG8_MANIFEST = "52f4bad142fc9da3dad91d931d9bb6b3faf51ccb1a245dec136842034d0ac8e4"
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


def verify(image, fixture, *, log8=False):
    if log8:
        # Both board revisions consume the same pinned pack32_log8 data.
        manifest = json.loads((image / "log8.json").read_text())
        canonical = json.dumps(manifest, sort_keys=True).encode()
        if hashlib.sha256(canonical).hexdigest() != LOG8_MANIFEST:
            raise ValueError("Log8 manifest mismatch")
        ports = [(f"port{i:02}.bin", "HBM", i << 29, STRIPE >> 3,
                  manifest["ports"][f"port{i:02}.bin"]) for i in range(32)]
        plan = layout([*ports, FILES[-1]])
        for i, item in enumerate(plan["loads"][:32]):
            # The digest covers the entire sparse file. DMA skips every hole.
            item["zero_pad"] = 0
            item["active_bytes"] = 16 * (3107636 if i < 16 else 2935156 if i < 24 else 2933616)
        plan["weight_beats"] = sum(item["active_bytes"] for item in plan["loads"][:32]) // 16
    else:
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
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log8", action="store_true")
    parser.add_argument("image", type=Path)
    parser.add_argument("fixture", type=Path)
    print(json.dumps(verify(**vars(parser.parse_args())), indent=2))
