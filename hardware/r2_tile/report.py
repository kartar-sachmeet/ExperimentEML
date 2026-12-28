"""Collect matched OpenROAD estimates and replayable system assumptions."""

import hashlib
import json
import math
import re
import sys
from dataclasses import asdict
from pathlib import Path

from hardware.r2_tile.fixture import R1
from hardware.r2_tile.system_energy import DRAM, MODES, SRAM, Config, estimate, sweep


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def collect(folder):
    log = (folder / "power.log").read_text()
    assert "Error" not in log and "Warning" not in log
    assert re.search(r"^unannotated\s+0$", log, re.MULTILINE)
    annotated = int(re.search(r"Annotated (\d+) pin activities", log)[1])
    assert annotated > 30000
    mw = [
        1000 * float(x)
        for x in re.search(r"^Total +(.+)$", log, re.MULTILINE)[1].split()[:4]
    ]
    assert math.isclose(sum(mw[:3]), mw[3], rel_tol=1e-6)
    vector = folder.name == "vector"
    cycles, checked = (6849, 6849) if vector else (101, 16)
    gates = 130 if folder.name.endswith("1") else 0
    assert (
        folder / "sim.log"
    ).read_text().strip() == f"PASS cycles={cycles} checked={checked} gates={gates}"
    assert digest(folder / "real.txt") == digest(
        folder.parent / (folder.name[0] + "-real.txt")
    )
    mapped = (folder / "map.log").read_text()
    kind = "module" if vector else "top module"
    area = float(re.search(rf"Chip area for {kind} .*: ([0-9.]+)", mapped)[1])
    slack = {
        s: float(re.search(rf"worst slack {s} (\S+)", log)[1]) for s in ("min", "max")
    }
    return {
        "area_um2": area,
        "cycles": cycles,
        "icg": gates,
        "annotated": annotated,
        "unannotated": 0,
        "slack_ns": slack,
        "mW": mw,
        "pJ_cycle": mw[-1] * 10,
        "sha256": {
            n: digest(folder / n)
            for n in ("real.txt", "normalized.vcd", "gates.v", "power.log", "sim.log")
        },
    }


def report(root):
    rtl = (root / "rtl.log").read_text()
    assert "PASS depth=8960 dots=768" in rtl
    assert "PASS direct Q14 drain" in rtl
    for trace in ("real", "uniform"):
        assert re.search(rf"PASS vector v-{trace}.txt cycles= +6849", rtl)
    measured = {"vector": collect(root / "vector")}
    for i, name in enumerate(("log8", "int8", "bf16")):
        pair = {}
        for j, label in enumerate(("ungated", "gated")):
            for trace in ("real", "uniform"):
                assert re.search(
                    rf"PASS tile {i}-{trace}.txt gated= +{j} dots= +2048", rtl
                )
            row = collect(root / f"{i}{j}")
            row["pJ_dot"] = row["pJ_cycle"] * row["cycles"] / 1024
            pair[label] = row
        pair["savings_pct"] = 100 * (
            1 - pair["gated"]["pJ_dot"] / pair["ungated"]["pJ_dot"]
        )
        measured[name] = pair
    return {
        "scope": "Nangate45 synthesis, zero-delay, ideal 10 ns, no SPEF. System projection only.",
        "trace": R1["trace_source"],
        "trace_sha256": R1["trace_sha256"],
        "liberty": R1["liberty"],
        "rtl": rtl.splitlines()[1:],
        "fixtures": {p.name: digest(p) for p in sorted(root.glob("?-*.txt"))},
        "power_order": ["internal", "switching", "leakage", "total"],
        "measured": measured,
        "defaults": asdict(Config()),
        "sram_pJ_bit": SRAM,
        "dram_pJ_bit": DRAM,
        "system": {k: estimate(measured, k) for k in MODES},
        "sweep": list(sweep(measured)),
    }


if __name__ == "__main__":
    print(json.dumps(report(Path(sys.argv[1])), indent=2))
