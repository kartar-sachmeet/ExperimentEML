"""Require complete gate-pin coverage and known values before summarizing power."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import re
import sys


def audit_vcd(file, expected, cycles):
    # Icarus aliases electrically common pins to a VCD code. Check each name,
    # but count transitions only once per code. Ignore internal model variables
    # and unused holes in synthesized buses that are not ODB signal pins.
    scope, pins = [], {}
    with file.open() as stream:
        for line in stream:
            fields = line.split()
            if line.startswith("$scope "):
                scope.append(fields[2])
            elif line.startswith("$upscope"):
                scope.pop()
            elif line.startswith("$var ") and scope[:2] == ["tb", "dut"]:
                width, code, name = int(fields[2]), fields[3], fields[4]
                name = "/".join(scope[2:] + [name])
                bits = [name] if width == 1 else [f"{name}[{k}]" for k in range(width)]
                for pin in bits:
                    if pin in expected:
                        pins[pin] = code
            elif line.startswith("$enddefinitions"):
                break
        if pins.keys() != expected:
            raise ValueError(f"missing VCD pins: {expected - pins.keys()}")
        codes = set(pins.values())
        values, changes = {}, Counter()
        first = last = None
        for line in stream:
            if line[0] == "#":
                last = int(line[1:])
                if first is None:
                    first = last
                continue
            if line[0] == "b":
                value, code = line[1:].split()
            elif line[0] in "01xz":
                value, code = line[0], line[1:].strip()
            else:
                continue
            if code not in codes:
                continue
            if "x" in value or "z" in value:
                raise ValueError(f"unknown at {last} ps, VCD code {code}")
            if code in values and values[code] != value:
                changes[code] += 1
            values[code] = value
    assert values.keys() == codes
    assert first == 0 and last == cycles * 5000
    clocks = [pin for pin in pins if pin.endswith("/CK")]
    assert clocks and all(changes[pins[p]] == cycles * 2 for p in ["clk"] + clocks)
    return len(clocks), sum(changes[pins[p]] > 0 for p in pins if "/" in p)


def report(root, mode, policy):
    folder = root / mode / policy
    cycles = 128 * ((43 if mode == "lse" else 20) + (4 if policy == "reuse4" else 16))
    assert f"PASS {cycles} cycles 128 replies" in (folder / "sim.log").read_text()
    rows = (folder / "cycles.txt").read_bytes()
    expected = set((folder.parent / "pins.txt").read_text().splitlines())
    coverage = (folder / "coverage.txt").read_text()
    annotated = re.findall(r"^\s+vcd (\S+)$", coverage, re.M)
    assert len(annotated) == len(expected) and set(annotated) == expected
    assert re.search(r"^unannotated\s+0$", coverage, re.M)
    clocks, toggling = audit_vcd(folder / "gate.vcd", expected, cycles)
    log = (folder / "power.log").read_text()
    assert f"Annotated {len(expected)} pin activities." in log
    total = next(line for line in log.splitlines() if line.startswith("Total "))
    mw = [round(float(x)*1000, 9) for x in total.split()[1:5]]
    cells = {pin for pin in expected if "/" in pin}
    return dict(cycles=cycles, reductions=128, stimulus_sha256=hashlib.sha256(rows).hexdigest(),
                instances=len({p.split("/")[0] for p in cells}), cell_pins=len(cells),
                ports=len(expected)-len(cells), vcd_pins=len(annotated), unannotated=0,
                clock_sinks=clocks, toggling_cell_pins=toggling,
                mW=dict(zip(["internal", "switching", "leakage", "total"], mw)),
                estimated_pJ_per_reduction=round(mw[-1]*cycles*5/128, 5))


if __name__ == "__main__":
    results = {m: {p: report(Path(sys.argv[1]), m, p) for p in ("reuse4", "reload")}
               for m in (sys.argv[2:] or ["log8", "int8"])}
    print(json.dumps(results, indent=2))
