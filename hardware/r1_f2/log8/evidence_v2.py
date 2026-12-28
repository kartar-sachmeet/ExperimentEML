"""Reconcile the two system profiles, full replay hashes and measured bank data."""
import argparse
import json
from pathlib import Path
import re

from hardware.r1_parallel.direct_report import check
from . import report, verify
from .pack32_log8 import digest

OPCODES = ("IDLE EMBED NORM Q K V ROTQ ROTK STORE FETCH ATTN O ADD POST GATE UP "
           "SWIGLU DOWN RESID FINAL_NORM VOCAB MAXIMUM EMIT").split()
BASELINE = Path("docs/research/R1_DIRECT32_LOG8.json")


def profile(folder, total):
    text = (folder / "full.log").read_text()
    op = re.findall(r"^opcode (\d+) (\d+) \d+ \d+$", text, re.M)
    check([int(k) for k, _ in op] == list(range(len(OPCODES))), "opcode coverage")
    counts = {OPCODES[int(k)]: int(n) for k, n in op}
    rows = re.findall(r"^state (\d+) (\d+)$", text, re.M)
    states = {k: int(n) for k, n in rows}
    check(len(states) == len(rows) and sum(states.values()) == sum(counts.values()) == total,
          "cycle partition")
    check(states["18"] == 3226, "wave count")
    buckets = dict(bank=states["18"] + states["19"], preload=states["14"],
                   rms=counts["NORM"] + counts["POST"] + counts["FINAL_NORM"],
                   rope=counts["ROTQ"] + counts["ROTK"], swiglu=counts["SWIGLU"])
    buckets["other"] = total - sum(buckets.values())
    check(min(buckets.values()) > 0, "invalid partition")
    return dict(cycles=total, buckets=buckets, opcode=counts, state=states)


def area(path):
    data = json.loads(path.read_text())
    cells = data["design"]["num_cells_by_type"]
    totals = {prefix: sum(v for k, v in cells.items() if k.startswith(prefix))
              for prefix in ("LUT", "FD", "DSP")}
    check(totals["LUT"] and totals["FD"] and not totals["DSP"], "mapping")
    return dict(**totals, primitives=cells, tool=data["creator"])


def records(path):
    for line in path.read_text().splitlines():
        fields = line.split()
        yield dict(zip(fields[::2], map(int, fields[1::2]), strict=True))


def collect(work, ports, v1, gold):
    saved = json.loads(BASELINE.read_text())
    control = saved["direct32_log8"]
    check(json.loads((ports / "log8.json").read_text()) == saved["image"], "port manifest")
    for name, sha in saved["image"]["ports"].items():
        check(digest(ports / name) == sha, name)
    baseline = report.system(v1, gold)
    check(json.loads(json.dumps(baseline)) == control["system"], "v1 control")
    replay = report.system(work / "system", gold)
    bus = report.atg((work / "atg/atg.log").read_text())
    check(replay["trace_sha256"] == baseline["trace_sha256"], "system trace")
    binary = work / "waves/log8.bin"
    verify.verify(ports, binary)
    check(digest(binary) == control["projection_sha256"], "projection bytes")
    projections = list(records(work / "waves/log8.txt"))
    for job, old in zip(projections, control["projections"], strict=True):
        check(all(job[k] == old[k] for k in ("depth", "rows", "stalls", "ports", "beats")),
              "projection comparison")
    batches = [list(records(work / f"b{n}.txt")) for n in (1, 4)]
    check(len(batches[0]) == 4, "batch coverage")
    for one, four in zip(*batches, strict=True):
        check(four == dict(one, batch=4, dots=128) and one["dots"] == 32 and
              one["issues"]*2 == one["depth"] == one["beats"]-4, "weight reuse")
    mappings = {v: area(work / f"{v}.json") for v in ("direct32", "log8", "k2", "b4", "vector")}
    for target, old in (("direct32", saved["direct32"]), ("log8", control)):
        check(mappings[target]["primitives"] == old["bank"]["primitives"], "control mapping")
    return dict(scope="Local RTL simulation and standalone xcup mappings",
                control=BASELINE.name, tools=saved["tools"],
                profiles=dict(v1=profile(v1, baseline["cycles"]),
                              v2=profile(work / "system", replay["cycles"])),
                system=replay, atg=bus, projections=projections, projection_sha256=digest(binary),
                batches=batches, mappings=mappings)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("work", "ports", "v1", "gold"):
        parser.add_argument(arg, type=Path)
    print(json.dumps(collect(**vars(parser.parse_args())), indent=2))
