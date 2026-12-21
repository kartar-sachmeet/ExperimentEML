"""Validate the measured paired projections and the replay rejection gates."""

import hashlib
from pathlib import Path

import pytest

from hardware.r1_parallel.direct_report import PORT_BEATS, TOTAL, counters, prefix
from hardware.r1_parallel.pack32 import GROUP_BYTES


def test_matched_projection_evidence():
    path = Path(__file__).resolve().parents[1] / "docs/research/r1_direct32/waves.txt"
    lines = path.read_text().splitlines()
    assert len(lines) == 18
    a, b = (line.split() for line in lines[-2:])
    assert a[0] == b[0] == "3f184fc7eef6d77f87330e97a0503c4ea08f6c44a7a7298db2be91ea4dada0e4"
    assert (a[1], b[1]) == ("2.bin", "16.bin")
    for i, (depth, rows) in enumerate([(1536, 1024), (1536, 256), (1536, 384), (8960, 512)]):
        for stall in (0, 1):
            clocks = []
            for offset, ports in [(0, 4), (8, 32)]:
                fields = lines[offset + 2*i + stall].split()
                assert fields[::2] == "ports depth rows stalls clocks beats peak full".split()
                values = list(map(int, fields[1::2]))
                assert values[:4] == [ports, depth, rows, stall]
                cycles, beats, peak, full = values[4:]
                assert beats == rows // 32 * GROUP_BYTES[depth] // 16
                assert 0 < peak <= min(ports, rows//16)
                assert ports*full <= beats <= cycles*peak
                if not stall:
                    assert peak == min(ports, rows//16)
                    if peak == ports:
                        assert full*ports == beats
                clocks.append(cycles)
            assert clocks[1] < clocks[0]


def test_distribution_not_just_sum():
    assert sum(PORT_BEATS) == TOTAL
    def log(counts):
        return "".join(f"port {p} beats {v}\n" for p, v in enumerate(counts))
    counters(log(PORT_BEATS))
    with pytest.raises(ValueError, match="port distribution"):
        counters(log(PORT_BEATS[::-1]))


def test_partial_hashes(tmp_path):
    block = bytes(1536 * 8)
    gold = [{"layers": [hashlib.sha256(block).hexdigest()]}]
    (tmp_path / "full.log").write_text("layer 0 0 900\n")
    (tmp_path / "out.bin").write_bytes(block)
    assert prefix(tmp_path, gold) == (1, 900)
    (tmp_path / "out.bin").write_bytes(block[:-1])
    with pytest.raises(ValueError, match="layer mismatch"):
        prefix(tmp_path, gold)


def test_atg_rejects_incomplete_or_serial_logs():
    from hardware.r1_parallel.direct_report import atg

    log = ("PASS rom-error rejected at 11\nPASS weight-error rejected at 119303\n"
           + "".join(f"port {p} beats {v}\n" for p, v in enumerate(PORT_BEATS))
           + "weight_peak 32 parallel_clocks 10000000 accepted 169027168\n"
           + "PASS cycles 90000000 tokens 692 151649 HBM_lines 0 constant_lines 237651 KV_stores 3584\n")
    assert atg(log)["peak"] == 32
    for damaged in (log.replace("peak 32", "peak 4"), log.split("\n", 1)[1],
                    log.replace("692", "693"), log.replace("stores 3584", "stores 0")):
        with pytest.raises(ValueError):
            atg(damaged)


def test_vector_first_layer_accounting():
    folder = Path(__file__).resolve().parents[1] / "docs/research/r1_direct32"
    lines = (folder / "vector.txt").read_text().splitlines()
    assert lines[0] == "layer 0 0 509125"
    fields = lines[1].split()[1:]
    counts = dict(zip(fields[::2], map(int, fields[1::2]), strict=True))
    assert counts["commands"] == 47 and counts["peak"] == 32
    assert counts["beats"] == 2561856 and counts["full"] * 32 <= counts["beats"]
    ops = {int(row.split()[1]): int(row.split()[2]) for row in lines[2:]}
    assert len(ops) == 19 and ops[16] == 44815
    # Opcode totals include the last observed rising-edge sample at cycle t.
    assert sum(ops.values()) == counts["cycles"] + 1


def test_scalar_and_vector_issue_same_work():
    folder = Path(__file__).resolve().parents[1] / "docs/research/r1_direct32"
    scalar, vector = [(folder / name).read_text().splitlines()
                      for name in ("scalar.txt", "vector.txt")]
    assert scalar[1].split()[3:] == vector[1].split()[3:]
    assert scalar[0] == "layer 0 0 1022595"
    assert sum(int(s.split()[2]) for s in scalar[2:]) == 1022596
    assert int(scalar[18].split()[2]) == 358404


def test_registered_drain_evidence():
    root = Path(__file__).resolve().parents[1] / "docs/research/r1_direct32"
    prior = (root / "waves.txt").read_text().splitlines()
    drain = (root / "drain_waves.txt").read_text().splitlines()
    assert len(drain) == len(prior) == 18
    assert drain[-2:] == prior[-2:]
    for before, after in zip(prior[:-2], drain[:-2]):
        def parse(line):
            fields = line.split()
            return dict(zip(fields[::2], map(int, fields[1::2]), strict=True))
        old, new = parse(before), parse(after)
        clocks, baseline = new.pop("clocks"), old.pop("clocks")
        assert new == old
        if new["ports"] == 4:
            assert clocks == baseline
        elif not new["stalls"]:
            assert clocks == baseline + 4 * ((new["rows"] + 511) // 512)
        else:
            assert baseline <= clocks <= baseline + 10
