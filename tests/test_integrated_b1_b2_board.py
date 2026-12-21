"""Rebuild the trainer in isolation and exercise the raw readback contract."""
import json
import os
from pathlib import Path
import struct
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
HW = ROOT / "hardware/eml_training/integrated_b1_b2"
PYTHON = ROOT / ".venv/bin/python"


@pytest.fixture(scope="module")
def simulation(tmp_path_factory):
    out = tmp_path_factory.mktemp("trainer")
    subprocess.run([PYTHON, HW / "verify.py", "--out", out], check=True)
    for name in ("descriptors.txt", "hbm_init.txt", "expected.txt"):
        assert (out / name).read_bytes() == (HW / name).read_bytes()
    for stage in ("sim", "bench"):
        subprocess.run(["bash", HW / "build.sh", stage, out], cwd=ROOT, check=True)
    trace = out / "trace.bin"
    subprocess.run([out / "bench"], cwd=out, check=True,
                   env=dict(os.environ, B2_TRACE=str(trace), B2LIM="40000"))
    return out


def test_simulated_readback(simulation):
    trace = simulation / "trace.bin"
    assert trace.stat().st_size == 16 << 20
    result = subprocess.check_output([PYTHON, HW / "board.py", "check", trace])
    assert json.loads(result) == dict(steps=16, words_compared=4194304, word_mismatches=0)
    cycles = json.loads((simulation / "cycles.json").read_text())
    ref = json.loads((simulation / "reference.json").read_text())
    assert len(cycles) == 16
    assert [r["loss"] for r in cycles] == pytest.approx(ref["loss"], rel=1e-14, abs=0)
    for row in cycles:
        assert (row["read_beats"], row["write_beats"]) == (110, 76)
        assert row["cycles"] == sum(row[k] for k in
                                    ("compute_cycles", "adamw_cycles", "hbm_stall_cycles"))
        assert row["protocol_violations"] == row["boundary_crossings"] == 0


def test_board_inputs_match_bench(simulation):
    subprocess.run([PYTHON, HW / "board.py", "prepare", simulation], check=True)
    config = json.loads((simulation / "program.json").read_text())
    assert config["descriptors"] == [
        [int(v, 16) for v in line.split()]
        for line in (simulation / "descriptors.txt").read_text().splitlines()]
    image = bytearray(bytes.fromhex("5aa55aa5")) * (1 << 18)
    for line in (simulation / "hbm_init.txt").read_text().splitlines():
        addr, word = (int(v, 16) for v in line.split())
        struct.pack_into("<I", image, addr, word)
    assert (simulation / "initial.bin").read_bytes() == image


@pytest.mark.parametrize("offset,reason", [
    (0, "step 1 address 0x00000000"),
    ((7 << 20) + 0x40fc1, "step 8 address 0x00040fc0"),
    (-1, "step 16 truncated"),
    (16 << 20, "trailing data"),
])
def test_bad_capture(simulation, tmp_path, offset, reason):
    data = bytearray((simulation / "trace.bin").read_bytes())
    if offset == -1:
        data.pop()
    elif offset == len(data):
        data.append(0)
    else:
        data[offset] ^= 1
    path = tmp_path / "bad.bin"
    path.write_bytes(data)
    result = subprocess.run([PYTHON, HW / "board.py", "check", path],
                            text=True, capture_output=True)
    assert result.returncode == 1 and reason in result.stderr


def test_probe_requires_matching_user_device(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(HW))
    import board

    pci = tmp_path / "pci"
    pci.mkdir()
    assert not board.probe(pci, tmp_path)["host_access"]
    device = pci / "0000:01:00.1"
    device.mkdir()
    (device / "vendor").write_text("0x10ee\n")
    (tmp_path / "xocl").mkdir()
    (device / "driver").symlink_to(tmp_path / "xocl")
    (tmp_path / "dri").mkdir()
    (tmp_path / "dri/renderD128").symlink_to("/dev/null")
    assert not board.probe(pci, tmp_path)["host_access"]
    (device / "drm/renderD128").mkdir(parents=True)
    result = board.probe(pci, tmp_path)
    assert result["host_access"] and not result["trainer_verified"]


def test_resident_backward_matches_reloaded_tape(simulation, tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(HW))
    import ref_trainer as ref

    # Same RTL, optimizer, inputs and AXI seeds. Only the command list changes.
    for name in ("hbm_init.txt", "expected.txt"):
        (tmp_path / name).write_bytes((simulation / name).read_bytes())
    legacy = ref.layout(resident=False)[3]
    (tmp_path / "descriptors.txt").write_text(
        "".join(" ".join(f"{field:x}" for field in row) + "\n" for row in legacy))
    trace = tmp_path / "legacy.bin"
    subprocess.run([simulation / "bench"], cwd=tmp_path, check=True,
                   env=dict(os.environ, B2_TRACE=str(trace), B2LIM="40000"))
    assert trace.read_bytes() == (simulation / "trace.bin").read_bytes()
    reload_rows = json.loads((tmp_path / "cycles.json").read_text())
    resident_rows = json.loads((simulation / "cycles.json").read_text())
    assert len(reload_rows) == len(resident_rows) == 16
    for old, new in zip(reload_rows, resident_rows):
        assert old["read_beats"] - new["read_beats"] == 24
        assert old["write_beats"] == new["write_beats"] == 76
        assert old["loss"] == new["loss"]
        assert old["compute_cycles"] - new["compute_cycles"] == 32 * 31 + 24 * 8
        assert new["cycles"] < old["cycles"]
    assert sum(r["hbm_stall_cycles"] for r in resident_rows) < sum(
        r["hbm_stall_cycles"] for r in reload_rows)


@pytest.mark.parametrize("bad_index", [0, 4])
def test_resume_requires_immediately_preceding_forward(simulation, tmp_path, bad_index):
    for name in ("hbm_init.txt", "expected.txt"):
        (tmp_path / name).write_bytes((simulation / name).read_bytes())
    rows = (simulation / "descriptors.txt").read_text().splitlines()
    rows[bad_index] = rows[2]
    (tmp_path / "descriptors.txt").write_text("\n".join(rows) + "\n")
    result = subprocess.run([simulation / "bench"], cwd=tmp_path, text=True,
                            capture_output=True, env=dict(os.environ, B2LIM="40000",
                                                         B2_TRACE=str(tmp_path / "bad.bin")))
    assert result.returncode == 1 and "streamer err=2" in result.stderr
    assert (tmp_path / "bad.bin").stat().st_size == 0
