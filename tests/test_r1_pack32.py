import hashlib
import json
from pathlib import Path
import subprocess

import pytest

from hardware.r1_parallel import pack32


def test_layout():
    short, wide = 43072, 250944
    entries = {
        "a": {"shape": [768, 1536], "offset": 0},
        "b": {"shape": [512, 8960], "offset": 24 * short},
    }
    groups = pack32.layout(entries, 24 * short + 16 * wide)
    assert groups[7][1] == (23 * short, 2 * short, short)
    assert len(groups[8]) == 2
    assert groups[15] == [(15 * short, 0, short), (24 * short + 15 * wide, 3 * short, wide)]
    assert sum(size for group in groups for _, _, size in group) == 24 * short + 16 * wide


@pytest.mark.parametrize("rows,depth,offset", [(33, 1536, 0), (512, 42, 0), (512, 8960, 256)])
def test_bad_matrix(rows, depth, offset):
    with pytest.raises(ValueError, match="invalid matrix"):
        pack32.layout({"a": {"shape": [rows, depth], "offset": offset}}, 16 * 43072)


def test_pack(tmp_path, monkeypatch):
    size = 43072
    files = []
    manifest = {"entries": {"a": {"shape": [768, 1536], "offset": 0}}, "files": {}}
    for c in range(2):
        name = f"channel{c}.bin"
        data = b"".join(bytes([1 + i * 2 + c]) * size for i in range(24))
        (tmp_path / name).write_bytes(data)
        digest = hashlib.sha256(data).hexdigest()
        files.append((name, "HBM", 0, len(data), digest))
        manifest["files"][name] = {"bytes": len(data), "sha256": digest}
    raw = json.dumps(manifest).encode()
    (tmp_path / "manifest.json").write_bytes(raw)
    monkeypatch.setattr(pack32, "MANIFEST_SHA256", hashlib.sha256(raw).hexdigest())
    monkeypatch.setattr(pack32, "FILES", files)
    monkeypatch.setattr(pack32, "STRIPE", 24 * size)
    dest = tmp_path / "ports"
    pack32.pack(tmp_path, dest)
    assert len(list(dest.iterdir())) == 32
    for p in range(32):
        tail = p + 33 if p < 16 else 0
        assert (dest / f"port{p:02d}.bin").read_bytes() == (
            bytes([p + 1]) * size + bytes(size) + bytes([tail]) * size
        )

    path = dest / "port00.bin"
    with (tmp_path / "channel0.bin").open("rb") as source:
        for pos, error in [(size, "hole"), (0, "payload")]:
            with path.open("r+b") as port:
                port.seek(pos)
                port.write(b"x")
            with pytest.raises(ValueError, match=error):
                pack32.verify_port(source, path, [(0, 0, size)], 2 * size)

    (tmp_path / "channel1.bin").write_bytes(bytes(24 * size))
    with pytest.raises(ValueError, match="content mismatch"):
        pack32.pack(tmp_path, dest)
    (tmp_path / "manifest.json").write_bytes(raw + b" ")
    with pytest.raises(ValueError, match="manifest mismatch"):
        pack32.pack(tmp_path, dest)


def test_direct_host_schedule(tmp_path):
    """Compare every C DMA span to Python without needing an SDK or weights."""
    source = r"""
#include <inttypes.h>
#include <stdio.h>
#include "direct32.h"
static void record(void *ctx, unsigned port, uint64_t local, unsigned size){
    uint64_t *offset=ctx;
    printf("%u %" PRIu64 " %" PRIu64 " %u\n",port,*offset,local,size);
    *offset+=size;
}
int main(void){
    for(unsigned c=0;c<2;c++){
        uint64_t offset=0;
        uint64_t total=direct_channel(c,record,&offset);
        if(total!=1352217344 || total!=offset)return 1;
    }
    return 0;
}
"""
    binary = tmp_path / "schedule"
    headers = Path(__file__).resolve().parents[1] / "hardware/r1_f2"
    subprocess.run(
        ["gcc", "-Wall", "-Wextra", "-Werror", "-I", headers, "-x", "c", "-", "-o", binary],
        input=source, text=True, check=True,
    )
    output = subprocess.check_output([binary], text=True)
    ports = [[] for _ in range(32)]
    for line in output.splitlines():
        port, offset, local, size = map(int, line.split())
        ports[port].append((offset, local, size))

    layer = [(1536, 1536), (256, 1536), (256, 1536), (1536, 1536),
             (8960, 1536), (8960, 1536), (1536, 8960)]
    entries = {}
    offset = 0
    for i, (rows, depth) in enumerate(layer * 28 + [(151936, 1536)]):
        entries[i] = {"shape": [rows, depth], "offset": offset}
        offset += (rows // 32) * (64 + 28 * depth)
    groups = pack32.layout(entries, pack32.STRIPE)
    assert ports == [group for group in groups for _ in range(2)]
    beats = [sum(size for _, _, size in spans) // 16 for spans in ports]
    assert beats == [5433524] * 16 + [5132020] * 8 + [5129328] * 8
    assert sum(beats) == 169027168
