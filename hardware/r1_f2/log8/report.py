"""Validate Direct32 Log8 replay logs before recording measurements."""
import argparse
import json
from pathlib import Path
import re

from hardware.r1_parallel.direct_report import check, prefix
from hardware.r1_system.evidence import collect_trace
from .pack32_log8 import digest

COUNTS = [3107636]*16 + [2935156]*8 + [2933616]*8


def counters(text):
    rows = re.findall(r"^port (\d+) beats (\d+)$", text, re.M)
    check([(int(p), int(n)) for p, n in rows] == list(enumerate(COUNTS)), "port counters")


def system(folder, gold):
    check(prefix(folder, json.loads(gold.read_text()))[0] == 56, "missing layers")
    result = collect_trace(folder, gold)
    check([s["token"] for s in result["steps"]] == [692, 151649], "tokens")
    for step in result["steps"]:
        check(step.pop("reference_layers") == step["layers"] and
              step.pop("reference_logits") == step["logits"], "reference mismatch")
    check((result["weight_beats"], result["kv_written"], result["kv_read"]) ==
          (sum(COUNTS), 7168, 10752), "traffic")
    text = (folder/"full.log").read_text()
    counters(text)
    rows = re.findall(r"^concurrency (\d+) cycles (\d+)$", text, re.M)
    hist = {int(w): int(c) for w, c in rows}
    check(len(hist) == len(rows) and hist.get(32, 0) > 0 and max(hist) == 32, "concurrency")
    check(sum(hist.values()) == result["cycles"] and
          sum(w*c for w, c in hist.items()) == sum(COUNTS), "histogram")
    check(re.search(r"^memory 32 0 32 0 0 \d+ drained$", text, re.M), "drain")
    result.update(port_beats=COUNTS, concurrency=hist, trace_sha256=digest(folder/"out.bin"))
    return result


def atg(text):
    counters(text)

    def match(pattern):
        rows = re.findall("^"+pattern+"$", text, re.M)
        check(len(rows) == 1, pattern)
        return rows[0]

    faults = {k: int(match(rf"PASS {k}-error rejected at (\d+)")) for k in ("rom", "weight")}
    match("Log8 tokens 692 151649")
    parallel = int(match(r"weight_peak 32 parallel_clocks (\d+) accepted 96672352"))
    cycles = int(match(r"Log8 cycles (\d+) constant_lines 237651 KV_stores 3584"))
    check(0 < parallel <= cycles, "parallel clocks")
    return dict(cycles=cycles, parallel_clocks=parallel, peak=32, tokens=[692, 151649],
                weight_beats=sum(COUNTS), port_beats=COUNTS, fault_cycles=faults)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("system_dir", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("atg_log", type=Path)
    args = parser.parse_args()
    print(json.dumps(dict(system=system(args.system_dir, args.reference),
                          atg=atg(args.atg_log.read_text())), indent=2))
