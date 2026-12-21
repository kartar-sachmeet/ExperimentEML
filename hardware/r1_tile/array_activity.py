"""Fail closed on a mismatched routed array, gate trace or activity report."""
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import sys

from hardware.r1_tile.activity_report import audit_vcd

CYCLES = 256 + 32 * 16 + 17
ROWS = 32 * 256


def digest(path):
    with path.open("rb") as stream:
        h = sha256()
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
        return h.hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def coverage(folder, mode, vcd):
    pins = (folder/"pins.txt").read_text().replace(r"\[", "[").replace(r"\]", "]").splitlines()
    expected = set(pins)
    check(len(expected) == len(pins), "ambiguous ODB names")
    ports = sum("/" not in p for p in expected)
    check(ports == (796 if mode == "bf16" else 660), "wrong interface")
    annotated = (folder/"coverage.txt").read_text()
    names = re.findall(r"^\s+vcd (\S+)$", annotated, re.M)
    check(len(names) == len(expected) and set(names) == expected, "VCD pin coverage")
    check(re.search(r"^unannotated\s+0$", annotated, re.M), "unannotated pins")
    check(__debug__, "audit_vcd needs Python assertions")
    sinks, active = audit_vcd(vcd, expected, CYCLES)
    check(sinks == 256*(16*(16 if mode == "bf16" else 8)+64)+19, "clock sink count")
    check(active > sinks, "no data activity")
    return dict(ports=ports, annotated=len(expected), unannotated=0,
                clock_sinks=sinks, toggling_cell_pins=active)


def power(log, count):
    check(f"Annotated {count} pin activities." in log, "annotation count")
    check("Warning" not in log and "Error" not in log, "inspect tool diagnostics")
    for kind in ("max", "min"):
        for label in ("worst slack", "tns"):
            matches = re.findall(rf"^{label} {kind} (\S+)$", log, re.M)
            check(len(matches) == 1 and float(matches[0]) >= 0, f"{label} {kind}")
    rows = re.findall(r"^Total +(.+)$", log, re.M)
    check(len(rows) == 1, "power total")
    mw = [round(1000*float(v), 9) for v in rows[0].split()[:4]]
    check(len(mw) == 4 and all(math.isfinite(v) and v > 0 for v in mw)
          and math.isclose(sum(mw[:3]), mw[3], rel_tol=1e-6), "power breakdown")
    return dict(mW=dict(zip(("internal", "switching", "leakage", "total"), mw)),
                pJ_per_dot16=round(mw[-1]*CYCLES*5/ROWS, 6))


def report(folder, mode, vcd):
    sim = (folder/"sim.log").read_text().splitlines()
    for epoch in (0, 1):
        check(sim.count(f"PASS epoch={epoch} cycles=785 beats=512 rows=8192") == 1,
              "simulation scoreboard")
    check(not (folder/"limits.rpt").stat().st_size, "electrical limits")
    pins = coverage(folder, mode, vcd)
    estimate = power((folder/"power.log").read_text(), pins["annotated"])
    files = ["route.odb", "route.spef", "gates.v", "cells.v", "constraints.tcl",
             "vectors.hex", "weights.hex", "golden.hex", "sim.log", "annotation.rpt",
             "pins.txt", "coverage.txt", "power.log"]
    hashes = {name: digest(folder/name) for name in files}
    hashes["gate.vcd"] = digest(vcd)
    return dict(mode=mode, cycles=CYCLES, rows=ROWS, period_ps=5000,
                **pins, **estimate, sha256=hashes)


if __name__ == "__main__":
    print(json.dumps(report(Path.cwd(), sys.argv[1], Path(sys.argv[2])), indent=2))
