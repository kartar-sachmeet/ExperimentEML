"""Pin-level replay with an independent Q14 oracle and matched old wrapper."""

from pathlib import Path
import random
import shutil
import subprocess

import pytest

from hardware.r1_chip import host, host_reuse as reuse
from hardware.r1_chip.host import Cycle

ROOT = Path(__file__).resolve().parents[1]
CHIP = ROOT / "hardware/r1_chip"
SOURCES = [
    CHIP.parent / "r1_local/pe.sv",
    CHIP / "tt_um_r1_dot.sv",
    CHIP / "tt_um_r1_log8_reuse.sv",
    CHIP / "smoke_reuse.sv",
]


def write_trace(stream, name, cycles, outputs):
    for cycle, out in zip(cycles, outputs, strict=True):
        fields = (int(name == "baseline"), *cycle.to_pins(), out)
        print(*(f"{v:x}" for v in fields), file=stream)


def workloads(lanes, terms):
    rng = random.Random(713)

    def row():
        return rng.randbytes(terms)

    matrices = [
        [bytes([1 if i % 2 == 0 else 129]) * terms for i in range(lanes)],
        [row() for _ in range(lanes)],
    ]
    vectors = [bytes([x]) * terms for x in (1, 129, 0, 128)] + [row() for _ in range(28)]
    for overlap in (False, True):
        cycles = reuse.encode_batch(matrices, vectors, overlap=overlap)
        outs = reuse.reference(cycles, lanes, terms)
        assert reuse.decode_batch(cycles, outs, lanes, terms) == [
            tuple(host.dot_oracle(0, x, w, exact_len=terms) for w in matrix)
            for matrix in matrices
            for x in vectors
        ]
        assert len(cycles) == 1 + 2 * (
            lanes * terms + 1 + 32 * (terms + 3 + 4 * lanes)
        ) - overlap * lanes * min(terms, 4)
        yield "early" if overlap else "serial", cycles, outs

    # First load, blocked commands, disabled final X, partial and full replacement
    # under backpressure, stale reads, disabled reset and interrupted computation.
    load = [Cycle(w, 3) for row_w in matrices[0] for w in row_w]
    reloads = [Cycle(w, 3) for row_w in matrices[1] for w in row_w]
    start, x, count, loaded = Cycle(0, 1), Cycle(1, 2), Cycle(0, 8), Cycle(0, 9)
    reads = [Cycle(0, i * 16 + b) for i in range(lanes) for b in range(4, 8)]
    cycles = [
        host.cmd_reset(),
        start,
        x,
        Cycle(1, 132),
        loaded,
        *load,
        Cycle(1, 1),
        x,
        count,
        start,
        *([x] * (terms - 1)),
        Cycle(99, 3),
        start,
        Cycle(1, 2, ena=0),
        count,
        Cycle(),
        *reads,
        x,
        *reloads[:1],
        Cycle(),
        start,
        x,
        count,
        *reads,
        Cycle(2, 3, ena=0),
        loaded,
        *reloads[1:],
        *([Cycle()] * 31),
        *reads,
        loaded,
        start,
        *([x] * terms),
        *reads,
        start,
        x,
        host.cmd_reset(ena=0),
        Cycle(),
        count,
        loaded,
        *reads,
        *load[:1],
        host.cmd_reset(),
        loaded,
    ]
    cycles.extend(
        Cycle(rng.randrange(256), rng.randrange(256), rng.randrange(2)) for _ in range(500)
    )
    yield "edges", cycles, reuse.reference(cycles, lanes, terms)


def matched():
    rng = random.Random(417)
    weights = [rng.randbytes(16) for _ in range(2)]
    vectors = [rng.randbytes(16) for _ in range(32)]
    cycles = reuse.encode_tiled(weights, vectors)
    outs = reuse.reference(cycles)
    rows = reuse.combine_tiles(reuse.decode_batch(cycles, outs))
    assert rows == [tuple(host.dot_oracle(0, x, w) for w in weights) for x in vectors]
    assert len(cycles) == 1933
    yield "tiled", cycles, outs
    cycles = [host.cmd_reset()]
    for x in vectors:
        for w in weights:
            cycles.extend(host.encode_dot_transaction(0, x, w, check_count=True))
    assert len(cycles) == 2497
    yield "baseline", cycles, [p.uo_out for p in host.ReferenceChip(with_int8=False).run(cycles)]


@pytest.mark.parametrize("lanes,terms", [(2, 4), (4, 16), (3, 8), (1, 2)])
def test_oracle(lanes, terms):
    list(workloads(lanes, terms))


def test_matched():
    list(matched())


def test_reject():
    cycles = reuse.encode_batch([[bytes(4)] * 2], [bytes(4)])
    outs = reuse.reference(cycles)
    for idx, mask in [(-10, 4), (-10, 1), (-9, 1), (-1, 1)]:
        bad = outs.copy()
        bad[idx] ^= mask
        with pytest.raises(ValueError):
            reuse.decode_batch(cycles, bad)
    for idx in (-10, -9, -1):
        bad = cycles.copy()
        del bad[idx]
        with pytest.raises(ValueError):
            reuse.decode_batch(bad, reuse.reference(bad))
    with pytest.raises(ValueError):
        reuse.encode_batch([[bytes(4)] * 2], [bytes(3)])


@pytest.mark.parametrize("lanes,terms", [(2, 4), (4, 16), (3, 8), (1, 2)])
def test_rtl(tmp_path, lanes, terms):
    if not shutil.which("iverilog") or not shutil.which("vvp"):
        pytest.skip("Icarus required")
    subprocess.run(
        [
            "iverilog",
            "-g2012",
            "-s",
            "smoke_reuse",
            f"-Psmoke_reuse.N_LANES={lanes}",
            f"-Psmoke_reuse.TERMS={terms}",
            "-o",
            "sim",
            *SOURCES,
        ],
        cwd=tmp_path,
        check=True,
    )
    cases = list(workloads(lanes, terms))
    if (lanes, terms) == (2, 4):
        cases.extend(matched())
    for name, cycles, outputs in cases:
        with (tmp_path / "pins.txt").open("w") as stream:
            write_trace(stream, name, cycles, outputs)
        result = subprocess.check_output(["vvp", "sim"], cwd=tmp_path, text=True)
        print(lanes, terms, name, result.splitlines()[0])
        assert f"PASS cycles={len(cycles)}" in result


def test_verilator(tmp_path):
    if not shutil.which("verilator"):
        pytest.skip("Verilator required")
    subprocess.run(
        ["verilator", "--binary", "--timing", "--top-module", "smoke_reuse", *SOURCES],
        cwd=tmp_path,
        check=True,
    )
    with (tmp_path / "pins.txt").open("w") as stream:
        for case in [*workloads(2, 4), *matched()]:
            write_trace(stream, *case)
    result = subprocess.check_output(["obj_dir/Vsmoke_reuse"], cwd=tmp_path, text=True)
    assert "PASS cycles=7006" in result


def test_power_vectors():
    from hardware.r1_chip.reuse_trace import matched as power_vectors

    for (_, cycles, outputs), variant in zip(matched(), ("reuse", "log"), strict=True):
        assert power_vectors(variant) == (cycles, outputs)
    assert power_vectors("paired_log") == power_vectors("log")
    assert len(power_vectors("paired_int")[0]) == 2497
