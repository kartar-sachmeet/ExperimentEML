"""Offline arithmetic, activity and system accounting checks for R2."""

import json
import math
import os
import subprocess
from pathlib import Path

import numpy as np
import pytest

from hardware.r2_tile import reference as ref
from hardware.r2_tile.fixture import R1, ROOT, tile
from hardware.r2_tile.report import digest
from hardware.r2_tile.system_energy import ARTIFACT, MODES, Config, estimate, sweep

DATA = json.loads(ARTIFACT.read_text())
MEASURED = DATA["measured"]
SRC = ROOT / "hardware/r2_tile"


def test_vector_rom_and_uniform(tmp_path):
    assert [int(x, 16) for x in (SRC / "exp.hex").read_text().split()] == ref.TABLE
    assert [int(x, 16) for x in (SRC / "log.hex").read_text().split()] == [
        int(512 * math.log2(1 + i / 512)) for i in range(512)
    ]
    for i in range(-14, 14):
        assert ref.exp(i * 512) == 1 << (16 + i)
        assert ref.log(1 << (16 + i)) == i * 512
    assert ref.exp(ref.log(0)) == 0
    rows = np.random.default_rng(713).uniform(-1, 1, (32, 16)).astype(np.float32)
    f = tmp_path / "v-uniform.txt"
    ref.generate(f, rows)
    assert digest(f) == DATA["fixtures"][f.name]
    assert {int(line.split()[3], 16) for line in f.read_text().splitlines()} == set(
        range(16)
    )


@pytest.mark.parametrize("fmt", ["log8", "int8", "bf16"])
def test_activity(fmt):
    assert DATA["trace_sha256"] == R1["trace_sha256"]
    assert DATA["liberty"] == R1["liberty"]
    pair = MEASURED[fmt]
    a, b = pair["gated"], pair["ungated"]
    assert a["icg"] == 130 and b["icg"] == 0
    assert a["area_um2"] - b["area_um2"] == pytest.approx(130 * 3.458)
    assert a["sha256"]["real.txt"] == b["sha256"]["real.txt"]
    assert a["sha256"]["normalized.vcd"] != b["sha256"]["normalized.vcd"]
    assert pair["savings_pct"] == pytest.approx(100 * (1 - a["mW"][3] / b["mW"][3]))
    for row in (a, b, MEASURED["vector"]):
        assert row["annotated"] > 30000 and not row["unannotated"]
        assert sum(row["mW"][:3]) == pytest.approx(row["mW"][3])
        assert row["pJ_cycle"] == pytest.approx(10 * row["mW"][3])
        if "pJ_dot" in row:
            assert row["pJ_dot"] == pytest.approx(row["mW"][3] * 1010 / 1024)


def test_system_and_sensitivity():
    assert DATA["sweep"] == list(sweep(MEASURED))
    assert len(DATA["sweep"]) == 30
    for mode in MODES:
        r = estimate(MEASURED, mode)
        assert r == DATA["system"][mode]
        assert r["pJ_token"] == sum(r["pJ"].values())
        assert r["pJ"]["dram"] == pytest.approx(
            8 * 3.97 * sum(r["traffic_bytes"].values())
        )
        assert r["area_mm2"] * r["tokens_s_mm2"] == pytest.approx(r["tokens_s"])
        assert r["vector_cycles"] == sum(r["ops"].values())
        assert (
            r["traffic_bytes"]["weights"]
            == 1543569408 * (2 if mode == "bf16" else 1) / 4
        )
        assert (
            estimate(MEASURED, mode, Config(bandwidth_GBs=0.01))["tokens_s"]
            < r["tokens_s"]
        )
        with pytest.raises(ValueError):
            estimate(MEASURED, mode, Config(batch=0))


def test_quartets_and_kv():
    rows = [estimate(MEASURED, "k2", Config(batch=b)) for b in (1, 4, 8, 16, 32)]
    for b, r in zip((1, 4, 8, 16, 32), rows, strict=True):
        assert r["traffic_bytes"]["weights"] * b == 1543569408
        assert r["sram_read_bytes"]["weights"] == 1543569408 / min(4, b)
        assert r["sram_write_bytes"]["weights"] == 1543569408 / b
    center, k2, i, bf = (DATA["system"][m] for m in ("center8", "k2", "int8", "bf16"))
    for r, n in ((center, 2), (k2, 3), (i, 2), (bf, 4)):
        assert r["traffic_bytes"]["kv_write"] == 28 * 2 * 128 * n
        assert r["traffic_bytes"]["kv_read"] == 2047 * 28 * 2 * 128 * n
    assert center["traffic_bytes"]["anchor_read"] == 28672
    first = estimate(MEASURED, "center8", Config(context=1))["traffic_bytes"]
    assert (
        first["anchor_write"] == 28672 and first["anchor_read"] == first["kv_read"] == 0
    )
    assert k2["ops"]["dot_drain"] - center["ops"]["dot_drain"] == 18 * 28 * 12 * 2048


@pytest.mark.skipif(
    "R2_FIXTURES" not in os.environ, reason="set R2_FIXTURES for Docker RTL replay"
)
def test_icarus(tmp_path):
    source = Path(os.environ["R2_FIXTURES"])
    for mode in range(3):
        for trace in ("real", "uniform"):
            tile(source, tmp_path / f"{mode}-{trace}.txt", mode, trace)
    subprocess.run(
        [os.sys.executable, "-m", "hardware.r2_tile.reference", source, tmp_path],
        cwd=ROOT,
        check=True,
    )
    for name, sha in DATA["fixtures"].items():
        assert digest(tmp_path / name) == sha
    run = subprocess.run(
        ["bash", SRC / "flow.sh", tmp_path, "verify"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    assert run.stdout.splitlines()[1:] == DATA["rtl"]


def test_pipeline_schedule():
    from hardware.r2_tile.system_energy import schedule

    timing = schedule(Config(), 2)
    assert timing["stall"] == 0
    assert timing["issue"] == 7405824
    assert timing["drain"] == 1344704
    assert schedule(Config(context=1), 2)["stall"] == 28 * 2 * 3 * 127
    assert schedule(Config(context=128), 1)["stall"] == 0
    assert schedule(Config(batch=1), 2)["drain"] > timing["drain"]


def test_v2_mapped_and_system():
    from hardware.r2_tile.system_energy import V2_MODES

    v2 = DATA["v2"]
    measured = v2["measured"]
    for fmt in ("log8", "int8", "bf16"):
        pair = measured[fmt]
        assert (
            pair["issue"]["sha256"]["gates.v"] == pair["overlap"]["sha256"]["gates.v"]
        )
        assert pair["issue"]["mW"][-1] < pair["overlap"]["mW"][-1]
        for row in pair.values():
            assert row["icg"] == 138 and row["cycles"] == 512
            assert row["no_mul_assertion"] == (fmt == "log8")
            assert row["annotated"] > 500000 and not row["unannotated"]
            assert sum(row["mW"][:3]) == pytest.approx(row["mW"][3])
    assert measured["scalar"]["no_mul_assertion"]
    assert measured["scalar"]["unannotated"] == 0
    assert v2["sweep"] == list(sweep(measured))
    assert len(v2["sweep"]) == 30
    for mode in V2_MODES:
        r = estimate(measured, mode)
        assert r == v2["system"][mode]
        assert r["pJ_token"] == sum(r["pJ"].values())
        assert r["elapsed_cycles"] < r["vector_cycles"] + r["tile_cycles"]
        assert r["overlap_saved_pJ"] > 0
        assert (
            estimate(measured, mode, Config(bandwidth_GBs=0.01))["overlap_saved_pJ"]
            == 0
        )
    combo, k2, i = (v2["system"][m] for m in ("center8+k2", "k2", "int8"))
    assert combo["schedule"] == k2["schedule"]
    assert combo["traffic_bytes"]["anchor_read"] == 28672
    assert combo["traffic_bytes"]["kv_read"] == k2["traffic_bytes"]["kv_read"]
    assert combo["pJ_token"] > k2["pJ_token"] > i["pJ_token"]
    assert v2["idle_saved_pJ"] == DATA["system"]["k2"]["pJ"]["idle"] - k2["pJ"]["idle"]


def test_v2_openings():
    pilot = DATA["v2"]["quality"]
    docs = pilot["documents"]
    assert [d["index"] for d in docs] == [0, 1, 48, 49]
    pinned = json.loads((ARTIFACT.parent / "R1_Q14_FULL.json").read_text())
    assert DATA["v2"]["checkpoint_sha256"] == pinned["plan"]["checkpoint"]
    for path, expected in DATA["v2"]["sources"].items():
        assert digest(SRC / path) == expected
    for d in docs:
        assert d["ids_sha256"] == pinned["documents"][d["index"]]["ids_sha256"]
    assert pilot["projections"] == 197
    assert pilot["clips"] == {"linear": 0, "residual": 0}
    lo, hi = pilot["residual_range"]
    assert -(1 << 24) <= lo < hi < 1 << 24
    for mode, value in pilot["nll"].items():
        assert value == sum(d[mode]["loss"] for d in docs) / 512
    assert pilot["delta"] == pilot["nll"]["rtl"] - pilot["nll"]["bf16"]


@pytest.mark.skipif(
    "R2_FIXTURES" not in os.environ, reason="set R2_FIXTURES for Docker RTL replay"
)
def test_pipeline_icarus(tmp_path):
    from hardware.r2_tile.vector_trace import generate

    source = Path(os.environ["R2_FIXTURES"])
    for mode in range(3):
        tile(source, tmp_path / f"{mode}-real.txt", mode, "real")
    subprocess.run(
        [os.sys.executable, "-m", "hardware.r2_tile.pipeline", tmp_path],
        cwd=ROOT,
        check=True,
    )
    generate(source / "197.npy", tmp_path)
    v2 = DATA["v2"]
    assert digest(tmp_path / "attention.txt") == v2["fixtures"]["attention.txt"]
    assert (
        digest(tmp_path / "scalar-0.txt") == v2["measured"]["scalar"]["sha256"]["input"]
    )
    for i, fmt in enumerate(("log8", "int8", "bf16")):
        for j, phase in enumerate(("issue", "overlap")):
            assert (
                digest(tmp_path / f"c{i}-{j}.txt")
                == v2["measured"][fmt][phase]["sha256"]["input"]
            )
    run = subprocess.run(
        ["bash", SRC / "flow.sh", tmp_path, "verify_v2"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    assert run.stdout.splitlines()[1:] == v2["rtl"]
