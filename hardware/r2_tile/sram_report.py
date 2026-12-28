"""Collect OpenROAD results, failing closed on missing or mixed checkpoints."""

import json
import math
import re
import sys
from pathlib import Path

from .report import digest
from .sram_layout import MACROS, PLATFORM, RAM, check_access, render
from .sram_system_compare import RESULT, compare


def power(work, phase):
    log = (work / f"{phase}.log").read_text()
    count = int(re.search(r"Annotated (\d+) pin activities", log)[1])
    assert count > 500000 and re.search(r"^unannotated\s+0$", log, re.MULTILINE)
    sim = (work / f"{phase}.sim").read_text().strip()
    checked = 0 if phase == "issue" else 484
    assert sim == f"PASS cycles=512 checked={checked} gates=138"
    groups = {}
    for group in ("Sequential", "Combinational", "Clock", "Macro", "Pad", "Total"):
        row = re.search(rf"^{group}\s+(.+)$", log, re.MULTILINE)[1]
        values = [1000 * float(x) for x in row.split()[:4]]
        assert math.isclose(sum(values[:3]), values[3], rel_tol=2e-6)
        groups[group] = values
    macros = {}
    for line in (work / f"{phase}.macros").read_text().splitlines():
        if ".ram" in line:
            *mw, name = line.split()
            macros[name] = [1000 * float(x) for x in mw]
    assert len(macros) == 16
    for col in range(4):
        assert math.isclose(
            sum(m[col] for m in macros.values()), groups["Macro"][col], rel_tol=2e-6
        )
    return {
        "annotated": count,
        "unannotated": 0,
        "replay": sim,
        "mW": groups,
        "macro_mW": macros,
        "bank_mW": {
            b: [
                math.fsum(v[i] for k, v in macros.items() if f"banks[{b}]" in k)
                for i in range(4)
            ]
            for b in ("0", "1")
        },
    }


def collect(work):
    def read(file):
        return (work / file).read_text()

    mapped, route, sta = map(read, ("map.log", "route.log", "extract.log"))
    assert "select -assert-none t:$mul t:$macc" in mapped
    assert "select -assert-count 16 t:fakeram45_512x64" in mapped
    assert "select -assert-count 138 t:CLKGATE_X1" in mapped
    assert "Found and reported 0 problems." in mapped
    assert "design_is_routed=1" in sta
    assert (
        not read("drc.rpt")
        and re.findall(r"Number of violations = (\d+)", route)[-1] == "0"
    )
    assert all(f"All shapes on net {n} are connected." in sta for n in ("VDD", "VSS"))
    assert (work / "route.spef").stat().st_size > 1000000
    assert len(re.findall(r"^PASS ", read("verify.log"), re.MULTILINE)) == 3
    plot = RESULT.with_name("r2_sram_layout.png")
    layout = render(work / "route.def", plot)
    assert len(layout["macros"]) == 16 and layout["icg"] == 138
    assert round(layout["cell_area_um2"]) == int(
        re.search(r"Design area (\d+)", sta)[1]
    )
    phases = {p: power(work, p) for p in ("issue", "overlap")}
    files = [
        "map.log",
        "mapped.v",
        "floor.log",
        "place.log",
        "cts.log",
        "global.log",
        "route.log",
        "route.odb",
        "route.def",
        "route.spef",
        "gates.v",
        "drc.rpt",
        "annotation.rpt",
        "antenna.rpt",
        "extract.log",
        "extract.limits",
        "extract.timing",
        "verify.log",
        "0-real.txt",
        "depth512.txt",
    ]
    files.extend(
        f"{p}.{suffix}"
        for p in phases
        for suffix in ("log", "vcd", "txt", "sim", "macros")
    )
    assets = [MACROS / f"{RAM}.{ext}" for ext in ("lef", "lib")]
    assets.extend(
        PLATFORM / name
        for name in (
            "cells.lib",
            "NangateOpenCellLibrary.tech.lef",
            "NangateOpenCellLibrary.macro.mod.lef",
            "setRC.tcl",
            "rcx_patterns.rules",
        )
    )
    limits = [
        line for line in read("extract.limits").splitlines() if "VIOLATED" in line
    ]
    return {
        **layout,
        "image": "ghcr.io/librelane/librelane:3.0.17",
        "yosys": re.search(r"Yosys (0\.62 .+)", mapped)[1],
        "openroad": re.search(r"OpenROAD (\w+)", sta)[1],
        "assets_sha256": {p.name: digest(p) for p in assets},
        "sha256": {name: digest(work / name) for name in files},
        "rtl": read("verify.log").splitlines(),
        "mul_macc": 0,
        "mapped_um2": float(re.search(r"Chip area for module .*: ([\d.]+)", mapped)[1]),
        "cts_buffers": int(
            re.search(r"Total number of Buffers Inserted: (\d+)", read("cts.log"))[1]
        ),
        "routed": True,
        "access": check_access(work / "route.def", layout["macros"]),
        "fmax_MHz": float(re.findall(r"fmax = ([0-9.]+)", sta)[-1]),
        "drc": 0,
        "connected": ["VDD", "VSS"],
        "wire_um": int(re.findall(r"Total wire length = (\d+) um", route)[-1]),
        "vias": int(re.findall(r"Total number of vias = (\d+)", route)[-1]),
        "antenna": {
            k: int(re.search(rf"Found (\d+) {k} violations", sta)[1])
            for k in ("pin", "net")
        },
        "rcx": re.search(r"Extract [^\n]+ nets,.*", sta)[0],
        "annotation": re.findall(
            r"^Found .*drivers\.", read("annotation.rpt"), re.MULTILINE
        ),
        "limits": limits,
        "period_ns": 10,
        "slack_ns": {
            k: float(re.search(rf"worst slack {k} (\S+)", sta)[1])
            for k in ("max", "min")
        },
        "tns_ns": {
            k: float(re.search(rf"tns {k} (\S+)", sta)[1]) for k in ("max", "min")
        },
        "clock_report": sta.split("Register paths\n")[1]
        .split("Design area")[0]
        .strip()
        .splitlines(),
        "timing": read("extract.timing").splitlines(),
        "power": phases,
        "power_columns": ["internal", "switching", "leakage", "total"],
        "system": compare(phases, layout["cell_area_um2"], layout["macro_area_um2"]),
    }


if __name__ == "__main__":
    RESULT.write_text(json.dumps(collect(Path(sys.argv[1])), indent=2) + "\n")
