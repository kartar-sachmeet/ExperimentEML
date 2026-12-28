"""Read internal timing separately from shell readiness for the pinned Vivado build."""

import hashlib
import json
import re
from pathlib import Path

ARCHIVE = Path("docs/research/r1_vivado")


def report(folder=ARCHIVE):
    def read(name):
        return (folder / name).read_text()

    def one(pattern, data):
        found = list(dict.fromkeys(re.findall(pattern, data, re.MULTILINE)))
        if len(found) != 1:
            raise ValueError(pattern)
        return found[0]

    timing, route, util = map(read, ("timing.rpt", "route.rpt", "util.rpt"))
    inputs = json.loads(read("inputs.json"))
    for name, expected in inputs.items():
        path = folder / name if name == "sources.txt" else Path(name)
        # These sources have changed since the historical timing run.
        # Keep validating the exact bytes used for this historical run.
        if name in ("hardware/r1_exec/r1_exec.sv", "hardware/r1_parallel/bank.sv",
                    "hardware/r1_f2/smoke.sv"):
            path = folder / (Path(name).name + ".snapshot")
        elif name in ("hardware/qwen_fixed/qf_pe.v", "hardware/qwen_stream/bank.sv",
                      "hardware/qwen_hbm/hbm_bank.sv"):
            path = folder / (name.removeprefix("hardware/").replace("/", "_") + ".snapshot")
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"changed build input {name}")
    if "r1_f2_smoke" not in timing or "Design State      : Routed" not in timing:
        raise ValueError("not the routed smoke core")
    row = one(r"^\s*WNS\(ns\)[^\n]*\n[^\n]*\n([^\n]+)", timing)
    fields = row.split()
    if len(fields) != 12:
        raise ValueError("unexpected timing summary")
    result = {
        "clock_ns": float(
            one(r"^\s*core\s+\{[^}]+\}\s+([0-9.]+)\s+[0-9.]+\s*$", timing)
        ),
        "setup_ns": float(fields[0]),
        "hold_ns": float(fields[4]),
        "pulse_ns": float(fields[8]),
        "failed_endpoints": sum(int(fields[i]) for i in (2, 6, 10)),
    }
    for metric in (
        "unconstrained_internal_endpoints",
        "no_input_delay",
        "no_output_delay",
    ):
        result[metric] = int(one(rf"^\d+\. checking {metric} \((\d+)\)\n-+", timing))
    for metric in ("routable nets", "fully routed nets", "nets with routing errors"):
        result[metric] = int(one(rf"# of {metric}\.+ :\s+(\d+)", route))
    for metric in ("CLB LUTs", "CLB Registers", "Block RAM Tile", "URAM", "DSPs"):
        result[metric] = int(
            one(
                rf"^\| {metric} +\| +(\d+) +\| +0 +\| +0 +\| +\d+ +\| +[\d.]+ +\|$",
                util,
            )
        )
    result["drc"] = re.findall(
        r"^\| ([A-Z0-9_-]+) +\| +(Warning|Error|Critical Warning) +\|",
        read("drc.rpt"),
        re.MULTILINE,
    )
    if (
        min(result[k] for k in ("setup_ns", "hold_ns", "pulse_ns")) < 0
        or result["clock_ns"] != 10
        or result["DSPs"]
        or result["failed_endpoints"]
        or result["unconstrained_internal_endpoints"]
        or result["nets with routing errors"]
        or result["fully routed nets"] != result["routable nets"]
        or any(severity != "Warning" for _, severity in result["drc"])
    ):
        raise ValueError("internal implementation gate failed")
    return result


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
