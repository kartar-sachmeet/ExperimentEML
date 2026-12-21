"""Validate direct32 progress and completed runs against the pinned R1 oracle."""

import argparse
import hashlib
import json
from pathlib import Path
import re

PORT_BEATS = [5433524] * 16 + [5132020] * 8 + [5129328] * 8
TOTAL = 169027168


def check(ok, what):
    if not ok:
        raise ValueError(what)


def prefix(folder, gold):
    # sim.cpp flushes a whole layer before printing its completion line.
    log = (folder / "full.log").read_text()
    check("fault 1" not in log and "terminate called" not in log, "system fault")
    rows = re.findall(r"^layer (\d+) (\d+) (\d+)$", log, re.M)
    check(len(rows) <= 56, "extra layer")
    last = 0
    with (folder / "out.bin").open("rb") as f:
        for i, fields in enumerate(rows):
            step, layer, cycle = map(int, fields)
            check((step, layer) == divmod(i, 28) and cycle > last, "out of order")
            if i == 28:
                check(hashlib.sha256(f.read(151936 * 8)).hexdigest() == gold[0]["logits"], "first logits")
            digest = hashlib.sha256(f.read(1536 * 8)).hexdigest()
            check(digest == gold[step]["layers"][layer], f"layer mismatch {step}/{layer}")
            last = cycle
    return len(rows), last


def counters(log):
    ports = re.findall(r"^port (\d+) beats (\d+)$", log, re.M)
    check([(int(i), int(n)) for i, n in ports] == list(enumerate(PORT_BEATS)), "port distribution")
    check(sum(PORT_BEATS) == TOTAL, "port total")


def system(folder, reference):
    from hardware.r1_system.evidence import collect_trace

    check(prefix(folder, json.loads(reference.read_text()))[0] == 56, "partial layers")
    report = collect_trace(folder, reference)
    check([s["token"] for s in report["steps"]] == [692, 151649], "tokens")
    for s in report["steps"]:
        check(s["layers"] == s["reference_layers"] and s["logits"] == s["reference_logits"], "arithmetic")
    check((report["weight_beats"], report["kv_written"], report["kv_read"]) ==
          (TOTAL, 7168, 10752), "traffic")
    log = (folder / "full.log").read_text()
    counters(log)
    rows = re.findall(r"^concurrency (\d+) cycles (\d+)$", log, re.M)
    hist = {int(width): int(n) for width, n in rows}
    check(len(hist) == len(rows) and hist and max(hist) == 32 and hist[32] > 0, "peak")
    check(sum(hist.values()) == report["cycles"] and
          sum(i*n for i, n in hist.items()) == TOTAL, "concurrency")
    check(re.search(r"^memory 32 0 32 0 0 \d+ drained$", log, re.M), "drain")
    report.update(concurrency=hist, port_beats=PORT_BEATS)
    return report


def atg(log):
    counters(log)
    for fault in ["rom", "weight"]:
        check(re.search(rf"^PASS {fault}-error rejected at \d+$", log, re.M), fault)
    peak = re.findall(r"^weight_peak 32 parallel_clocks (\d+) accepted 169027168$", log, re.M)
    result = re.findall(r"^PASS cycles (\d+) tokens 692 151649 HBM_lines 0 constant_lines 237651 KV_stores 3584$", log, re.M)
    check(len(result) == len(peak) == 1 and 0 < int(peak[0]) <= int(result[0]), "ATG completion")
    return dict(cycles=int(result[0]), parallel_clocks=int(peak[0]), peak=32, port_beats=PORT_BEATS)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("--progress", action="store_true")
    args = parser.parse_args()
    if args.progress:
        print("Verified layers and last clock", *prefix(args.folder, json.loads(args.reference.read_text())))
    else:
        print(json.dumps(dict(system=system(args.folder, args.reference),
                              atg=atg((args.folder / "atg.log").read_text())), indent=2))
