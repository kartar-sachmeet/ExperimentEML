"""Collect the two capped system runs against the archived serial oracle."""

import json
import re
import sys
from pathlib import Path

from hardware.r1_system.evidence import collect_trace, require, validate

DOCS = Path("docs/research")


def read_run(folder, gold):
    record = collect_trace(folder, gold)
    log = (folder / "full.log").read_text()
    memory = re.findall(
        r"^memory (\d+) (\d+) (\d+) (\d+) (\d+) (\d+) drained$", log, re.MULTILINE
    )
    require(len(memory) == 1, "missing drain or memory counters")
    keys = (
        "ports",
        "capped",
        "peak_beats",
        "deferred_cycles",
        "deferred_port_cycles",
        "backpressure_cycles",
    )
    record["memory"] = dict(zip(keys, map(int, memory[0]), strict=True))
    record["states"] = {
        k: int(v) for k, v in re.findall(r"^state (\d+) (\d+)$", log, re.MULTILINE)
    }
    record["emits"] = [
        list(map(int, row))
        for row in re.findall(
            r"^at (\d+) bank (\d+) commands (\d+) attention (\d+) beats (\d+) reads (\d+)$",
            log,
            re.MULTILINE,
        )
    ]
    area = json.loads((folder / "area.json").read_text())
    require(list(area["modules"]) == ["\\r1_system"], "wrong mapped top")
    record["cells"] = area["design"]["num_cells_by_type"]
    return record


def verify(report):
    baseline = json.loads((DOCS / "r1_system.json").read_text())
    validate(baseline)
    prior = json.loads((DOCS / "r1_parallel.json").read_text())
    require(set(report) == {"64", "128"}, "both widths required")
    for width, run in report.items():
        mem, states, cells = run["memory"], run["states"], run["cells"]
        total = run["cycles"]
        require(
            mem["ports"] == int(width) // 16
            and mem["capped"] == 1
            and mem["peak_beats"] == 2,
            "bandwidth",
        )
        require(
            0 < mem["deferred_cycles"] <= total
            and mem["deferred_cycles"]
            <= mem["deferred_port_cycles"]
            <= mem["ports"] * mem["deferred_cycles"]
            and 0 <= mem["backpressure_cycles"] <= total,
            "stall counters",
        )
        require(
            cells.get("LUT6", 0) > 0
            and cells.get("URAM288") == int(width) * 10 // 32
            and not any(v for k, v in cells.items() if k.startswith("DSP")),
            "mapping",
        )
        if width == "128":
            require(
                cells == prior["resources"]["shared_128"], "128 resource provenance"
            )
        require(
            sum(states.values()) == total and min(states.values()) > 0, "state budget"
        )
        for k in ("checkpoint", "prompt", "weight_beats", "kv_written"):
            require(run[k] == baseline[k], k)
        require(run["kv_read"] == 10752, "KV reads")
        require(len(run["steps"]) == len(run["emits"]) == 2, "two decisions")
        prev = bank = 0
        for i, (step, ref, emit) in enumerate(
            zip(run["steps"], baseline["steps"], run["emits"], strict=True), 1
        ):
            for k in (
                "token",
                "layers",
                "logits",
                "reference_layers",
                "reference_logits",
            ):
                require(step[k] == ref[k], k)
            at, busy, commands, attention, beats, reads = emit
            require(len(step["cycles"]) == 28, "layers")
            for tick in [*step["cycles"], at]:
                require(prev < tick < total, "trace order")
                prev = tick
            require(
                commands == 6227 * i
                and beats == 84513584 * i
                and reads == (3584, 10752)[i - 1]
                and attention == (212884, 461328)[i - 1],
                "phase counters",
            )
            require(busy - bank >= 42256792, "projection bandwidth")
            bank = busy
        require(prev + 1 == total and states["18"] + states["19"] == bank, "completion")


if __name__ == "__main__":
    root, gold = map(Path, sys.argv[1:])
    report = {width: read_run(root / width, gold) for width in ("64", "128")}
    verify(report)
    print(json.dumps(report, indent=2))
