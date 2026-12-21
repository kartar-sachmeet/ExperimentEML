"""Validate serial and parallel RTL evidence, then model ideal fixed weights."""

import hashlib
import json
import re
import sys
from pathlib import Path

import torch

from hardware.r1_system.evidence import Integer, collect_trace, require, validate

COUNTS = {1536: 28 * 168 + 1187, 8960: 28 * 12}
TERMS = sum(128 * d * count for d, count in COUNTS.items())
LENGTHS = (2, 16, 128, 512)
MODES = ("independent", "fixed_64B", "stalls")


def bank_cycles(records, banks, mode):
    return sum(
        COUNTS[r["depth"]] * r["cycles"]
        for r in records
        if r["banks"] == banks and r["mode"] == mode and not r["warm"]
    )


def hardwire(total, bank, banks):
    # Two decisions. Keep activation prep, attention and the controller unchanged.
    other = total - 2 * bank
    ideal = TERMS // (32 * banks)
    require(0 < ideal <= bank and other > 0, "projection budget")
    return {
        "other_cycles": other,
        "issue_per_decision": ideal,
        "speedup_same_lanes": total / (other + 2 * ideal),
        "speedup_instant_projections": total / other,
    }


def limited_bandwidth(run, rows):
    # Hold the measured non-bank work fixed and swap only the bank schedule.
    fast = bank_cycles(rows, 4, MODES[0])
    slow = bank_cycles(rows, 4, MODES[1])
    total = run["cycles"] + 2 * (slow - fast)
    return {"cycles": total, **hardwire(total, slow, 4)}


def collect_banks(folder):
    records = []
    for banks in (1, 2, 4):
        raw = (folder / f"{banks}.bin").read_bytes()
        require(len(raw) == 12 * 128 * 8, "tile output length")
        for i, line in enumerate((folder / f"{banks}.txt").read_text().splitlines()):
            b, depth, mode, warm, cycles, beats = map(int, line.split())
            require(
                (b, depth, mode, warm)
                == (banks, (1536, 8960)[i // 6], i // 2 % 3, i % 2),
                "tile schedule",
            )
            digest = hashlib.sha256(raw[i * 1024 : (i + 1) * 1024]).hexdigest()
            records.append(
                {
                    "banks": b,
                    "depth": depth,
                    "mode": MODES[mode],
                    "warm": warm,
                    "cycles": cycles,
                    "beats": beats,
                    "sha256": digest,
                }
            )
    return records


def collect_heads(serial, folder):
    model = Integer(1)
    model.head_dim = 128
    records = []
    for n in LENGTHS:

        def sample(i):
            return ((i * 173 + 17) % 401 - 200) * 12345678

        data = sample(torch.arange(n * 512)).reshape(n, 512)
        reference = []
        for h in range(12):
            q = sample(torch.arange(128) + 99 + 137 * (11 - h)).reshape(1, 128)
            j = h // 6 * 128
            reference.append(
                model.attention(
                    q,
                    data[:, j : j + 128],
                    data[:, 256 + j : 384 + j],
                    torch.ones(1, n, dtype=torch.uint8),
                )
            )
        result = torch.cat(reference).flatten()
        record = {
            "length": n,
            "sha256": hashlib.sha256(result.numpy().tobytes()).hexdigest(),
        }
        for name, path in (("serial", serial), ("shared", folder / "all")):
            log = (folder / f"{name}.log").read_text()
            require(
                "read error rejected" in log and "high address 17179751424 OK" in log,
                "history guards",
            )
            ((cycles, reads),) = re.findall(
                rf"^length {n} cycles (\d+) reads (\d+)$", log, re.MULTILINE
            )
            actual = torch.tensor(
                list(map(int, (path / f"heads-{n}.txt").read_text().split()))
            )
            require(torch.equal(result, actual), f"{name} length {n}")
            record[name] = {"cycles": int(cycles), "reads": int(reads)}
        records.append(record)
    return records


def validate_parallel(record, baseline):
    validate(baseline)
    rows = record["tiles"]
    require(
        len(rows) == 36
        and len({(r["banks"], r["depth"], r["mode"], r["warm"]) for r in rows}) == 36,
        "tile count",
    )
    for d in COUNTS:
        require(
            len({r["sha256"] for r in rows if r["depth"] == d}) == 1, "tile mismatch"
        )
    for r in rows:
        require(
            r["banks"] in (1, 2, 4)
            and r["mode"] in MODES
            and r["warm"] in (0, 1)
            and r["depth"] in COUNTS,
            "tile fields",
        )
        require(r["beats"] == 8 * (2 + 7 * r["depth"] // 8), "tile traffic")
        require(r["cycles"] >= 4 * r["depth"] // r["banks"], "issue floor")
        if r["mode"] == "fixed_64B":
            require(2 * r["cycles"] >= r["beats"], "bandwidth floor")
    require(tuple(h["length"] for h in record["heads"]) == LENGTHS, "head coverage")
    for h in record["heads"]:
        prior = h["length"] - 1
        require(
            h["serial"]["reads"] == (1152 if prior == 1 else 3840 * prior),
            "serial beats",
        )
        require(h["shared"]["reads"] == 128 * prior, "shared beats")
        require(0 < h["shared"]["cycles"] < h["serial"]["cycles"], "attention cycles")
    run = record["system"]
    for k in ("checkpoint", "prompt", "weight_beats", "kv_written"):
        require(run[k] == baseline[k], k)
    require(run["kv_read"] == 28 * 3 * 128, "system KV reads")
    require(len(run["emits"]) == len(run["steps"]) == 2, "steps")
    previous = 0
    for i, (s, ref, emit) in enumerate(
        zip(run["steps"], baseline["steps"], run["emits"], strict=True), 1
    ):
        for k in ("token", "layers", "logits", "reference_layers", "reference_logits"):
            require(s[k] == ref[k], k)
        require(len(s["cycles"]) == 28, "layers")
        for c in [*s["cycles"], emit["at"]]:
            require(previous < c < run["cycles"], "cycle order")
            previous = c
        require(emit["attention"] == (212884, 461328)[i - 1], "attention schedule")
        require(emit["commands"] == i * sum(COUNTS.values()), "commands")
        require(emit["bank"] == i * bank_cycles(rows, 4, MODES[0]), "bank budget")
        require(
            emit["beats"] == i * run["weight_beats"] // 2
            and emit["reads"] == (2 * i - 1) * 28 * 128,
            "traffic",
        )
    for b, trace in ((1, baseline), (4, run)):
        require(
            record["hardwire"][str(b)]
            == hardwire(trace["cycles"], bank_cycles(rows, b, MODES[0]), b),
            "model",
        )
    require(set(record["resources"]) == {"serial", "shared_128"}, "mapped designs")
    require(run["cycles"] == run["emits"][-1]["at"] + 1, "final drain")
    require(
        record["limited_bandwidth"] == limited_bandwidth(run, rows), "fixed bandwidth"
    )
    for cells in record["resources"].values():
        require(
            cells.get("LUT6", 0) > 0 and not any("DSP" in name for name in cells),
            "area",
        )


def collect(folder, serial, gold):
    baseline = json.loads(Path("docs/research/r1_system.json").read_text())
    run = collect_trace(folder / "all", gold)
    log = (folder / "all/full.log").read_text()
    pattern = (
        r"^at (\d+) bank (\d+) commands (\d+) attention (\d+) beats (\d+) reads (\d+)$"
    )
    keys = ("at", "bank", "commands", "attention", "beats", "reads")
    run["emits"] = [
        dict(zip(keys, map(int, row), strict=True))
        for row in re.findall(pattern, log, re.MULTILINE)
    ]
    rows = collect_banks(folder / "bank")
    record = {
        "system": run,
        "limited_bandwidth": limited_bandwidth(run, rows),
        "tiles": rows,
        "heads": collect_heads(serial, folder),
        "resources": {
            name: json.loads((path / "area.json").read_text())["design"][
                "num_cells_by_type"
            ]
            for name, path in (("serial", serial), ("shared_128", folder / "all"))
        },
        "hardwire": {
            str(b): hardwire(trace["cycles"], bank_cycles(rows, b, MODES[0]), b)
            for b, trace in ((1, baseline), (4, run))
        },
    }
    validate_parallel(record, baseline)
    return record


if __name__ == "__main__":
    print(json.dumps(collect(*map(Path, sys.argv[1:])), indent=2))
