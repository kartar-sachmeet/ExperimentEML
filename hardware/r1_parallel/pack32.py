"""Repack the pinned two-channel R1 image for 32 direct RTL readers."""

import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from hardware.r1_f2.stage import FILES, STRIPE

MANIFEST_SHA256 = "bc8f9548710a70a29c12812e1530724d210eb20ef281dce540d21533b5674fb2"
GROUP_BYTES = {1536: 43072, 8960: 250944}


def layout(entries, stripe):
    """Per group, list (channel offset, port offset, length) in source order."""
    groups = [[] for _ in range(16)]
    cursor = 0
    for entry in entries.values():
        rows, depth = entry["shape"]
        base = entry["offset"]
        if base != cursor or base % 256 or rows <= 0 or rows % 32 or depth not in GROUP_BYTES:
            raise ValueError(f"invalid matrix: {entry}")
        size = GROUP_BYTES[depth]
        for first in range(0, rows, 512):
            wave = base + (first // 512) * 16 * size
            local = wave >> 3
            for g in range(min(16, (rows - first) // 32)):
                spans = groups[g]
                if spans and local < spans[-1][1] + spans[-1][2]:
                    raise ValueError("overlapping port ranges")
                if local + size > min(stripe >> 3, 1 << 29):
                    raise ValueError("port overflow")
                spans.append((wave + g * size, local, size))
        cursor += rows // 32 * size
    if cursor != stripe:
        raise ValueError("incomplete channel coverage")
    return groups


def check_source(image):
    raw = (image / "manifest.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != MANIFEST_SHA256:
        raise ValueError("manifest mismatch")
    manifest = json.loads(raw)
    for name, _, _, size, digest in FILES[:2]:
        path = image / name
        if manifest["files"][name] != {"bytes": size, "sha256": digest} or path.stat().st_size != size:
            raise ValueError(f"metadata or size mismatch: {path}")
        with path.open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != digest:
                raise ValueError(f"content mismatch: {path}")
    return layout(manifest["entries"], STRIPE)


def check_zeros(stream, end):
    while stream.tell() < end:
        length = min(end - stream.tell(), 1 << 20)
        if stream.read(length) != bytes(length):
            raise ValueError(f"invalid hole in {stream.name} before {end}")


def verify_port(source, path, spans, length):
    with path.open("rb") as port:
        for offset, local, size in spans:
            check_zeros(port, local)
            source.seek(offset)
            data = port.read(size)
            if len(data) != size or data != source.read(size):
                raise ValueError(f"payload mismatch: {path} at {local}")
        check_zeros(port, length)
        if port.read(1):
            raise ValueError(f"oversized port: {path}")


def pack(image, destination):
    groups = check_source(image)
    destination.mkdir(parents=True, exist_ok=True)
    length = STRIPE >> 3
    # Replace one verified port at a time to bound scratch on repeated runs.
    with TemporaryDirectory(dir=destination) as scratch:
        for c, (name, *_) in enumerate(FILES[:2]):
            with (image / name).open("rb") as source:
                for g, spans in enumerate(groups):
                    path = Path(scratch) / f"port{2*g+c:02d}.bin"
                    with path.open("wb") as port:
                        for offset, local, size in spans:
                            source.seek(offset)
                            port.seek(local)
                            port.write(source.read(size))
                        port.truncate(length)
                    verify_port(source, path, spans, length)
                    path.replace(destination / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    pack(args.image, args.destination)
    print(f"Verified 32 ports, {2 * STRIPE} payload bytes and all holes")
