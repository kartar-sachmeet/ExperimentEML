"""Validate the four-position multiplier-free bank against the tagged EML bank."""

import hashlib
import json
import re
import sys
from pathlib import Path

from .qwen_hbm_evidence import MODES, RESEARCH, require


def read(path):
    return json.loads(path.read_text())


def parse(path):
    records = {}
    for line in path.read_text().splitlines():
        kind, *pairs = line.split()
        record = {}
        for pair in pairs:
            key, value = pair.split("=")
            record[key] = int(value) if value.isdecimal() else value
        records.setdefault(kind, []).append(record)
    return records


def check_fixture(records, *, queued=False, wide=False):
    require(not wide or queued, "wide requires a queue")
    require(
        records["tile_mixed"] == [{"depth": d, "commands": 4} for d in (896, 4864)],
        "mixed widths",
    )
    rows = records["tile_pass"]
    require(
        len(rows) == 112
        and {(r["sample"], r["mode"]) for r in rows}
        == {(i, j) for i in range(28) for j in range(4)},
        "coverage",
    )
    require(
        [(r["depth"], r["order"], r["first_sample"]) for r in records["tile_order"]]
        == [(896, "AABB", 0), (896, "BABA", 7), (4864, "AABB", 14), (4864, "BABA", 21)],
        "ordering",
    )
    require(
        [
            (r["depth"], r["cached_N"], r["requested_N"])
            for r in records["tile_cache_reject"]
        ]
        == [(d, n, 5 - n) for d in (896, 4864) for n in (1, 4)],
        "stale shape",
    )
    require(
        [(r["depth"], r["mode"]) for r in records["tile_reject"]]
        == [(d, m) for d in (896, 4864) for m in range(4, 11)],
        "fault coverage",
    )
    for r in rows + records["tile_reject"]:
        d = r["depth"]
        invalid = 6 <= r["mode"] <= 8
        require(
            d in (896, 4864)
            and r["N"] == 4
            and r["outputs"] == (0 if invalid else 512),
            "outputs",
        )
        require(r["beats"] == (0 if invalid else 8 * (2 + 7 * d // 8)), "memory reads")
        require(
            r["loaded"] == (0 if r.get("reuse") else 4 * d - int(r["mode"] == 7)),
            "load",
        )
    for r in rows:
        d = r["depth"]
        require(
            d == (896 if r["sample"] < 14 else 4864)
            and r["reuse"] == int(r["sample"] % 7 != 0),
            "reuse",
        )
        require(
            r["issues"] == 16 * d
            and (
                r["blocked"] >= 468
                if not queued
                else (r["blocked"] > 0) == (r["mode"] == 3)
            )
            and r["cycles"]
            >= r["issues"] // (2 if wide else 1) + r["blocked"] + r["starved"],
            "schedule",
        )
        require(0 < r["max_pending"] <= 8 and r["bursts"] * 16 >= r["beats"], "AXI")
        require((r["mode"] in (1, 2)) == (r["reordered"] > 0), "interleaving")
    totals = {}
    for i, mode in enumerate(MODES):
        group = [r for r in rows if r["mode"] == i]
        totals[mode] = {
            k: sum(r[k] for r in group)
            for k in [
                "cycles",
                "loaded",
                "outputs",
                "issues",
                "starved",
                "blocked",
                "beats",
            ]
        }
        totals[mode]["including_load_and_start"] = (
            totals[mode]["cycles"] + totals[mode]["loaded"] + len(group)
        )
    return totals


def verify(report):
    baseline = read(RESEARCH / "qwen_reuse.json")["eml"]
    cells = report["cells"]
    require(not any(k.startswith("DSP") and v for k, v in cells.items()), "DSP usage")
    require(
        cells.get("URAM288", 0) > 0
        and sum(v for k, v in cells.items() if k.startswith("LUT")) > 0,
        "mapping",
    )
    require(report["single_sha256"] == baseline["cold_sha256"], "single command trace")
    require(report["summary"] == check_fixture(report["fixtures"]), "traffic totals")
    sim = report["inference"]
    require(
        sim["tile_positions"] == 4 and sim["reuse"] and sim["arithmetic"] == "eml",
        "variant",
    )
    for key in ("prompt", "checkpoint", "files"):
        require(sim[key] == baseline["inference"][key], key)
    for i, (step, original) in enumerate(
        zip(sim["steps"], baseline["inference"]["steps"], strict=True)
    ):
        for key in (
            "phase",
            "input_ids",
            "token_id",
            "layer_sha256",
            "logits_sha256",
            "compared_rows",
            "dot_terms",
            "matrices",
        ):
            require(step[key] == original[key], key)
        decode = baseline["inference"]["steps"][1]
        for key in (
            "weight_bytes",
            "beats",
            "commands",
            "start_cycles",
            "starved_cycles",
        ):
            require(step[key] == decode[key], key)
        require(
            step["load_cycles"] == 896 + 24 * (3 * 896 + 4864) * (1 if i else 4),
            "vector loads",
        )
        ticks = decode["command_cycles"]
        if i == 0:
            # Four positions per non-head command. Three waits per 32-row group.
            ticks += 24 * (3 * 4 * (92 * 896 + 7 * 4864) + 99 * 468)
        require(
            step["command_cycles"] == ticks
            and step["cycles"] == ticks + step["load_cycles"] + step["commands"],
            "cycle accounting",
        )
    for variant, commands in (("default", 8), ("tile", 2)):
        activity = report["activity"][variant]
        require(
            activity["cycles_including_reset"]
            == (119926 if variant == "default" else 117319),
            "activity cycles",
        )
        require(
            0 < activity["rdata_bit_transitions"] <= activity["beats"] * 256,
            "activity data",
        )
        require(
            activity["outputs"] == 1024 and activity["commands"] == commands,
            "activity work",
        )
        require(activity["beats"] == (6288 + 34064) * (commands // 2), "activity beats")


def activity_record(path, tile):
    """Compare port transitions, never equate unweighted toggles with power."""
    if tile:
        jobs = parse(path / "activity.txt")["tile_pass"]
        outputs = sum(r["outputs"] for r in jobs)
        beats = sum(r["beats"] for r in jobs)
        cycles = sum(r["cycles"] + r["loaded"] + 1 for r in jobs)
    else:
        jobs = [
            list(map(int, line.split()[1:]))
            for line in (path / "activity.txt").read_text().splitlines()
        ]
        outputs = sum(r[8] for r in jobs)
        beats = sum(r[9] for r in jobs)
        cycles = sum(r[3] + r[2] + 1 for r in jobs)
    cycles += 2  # synchronous reset
    raw = (path / "bank.saif").read_bytes()
    header, scope, body = raw.decode().partition("(INSTANCE hbm_bank")
    require(scope and body and "(INSTANCE TOP" in header, "SAIF hierarchy")
    require(
        "(TIMESCALE 1ps)" in header and f"(DURATION {4000 * cycles})" in header,
        "SAIF period",
    )
    require(
        f"(clk (T0 {2000 * cycles}) (T1 {2000 * cycles}) (TZ 0) (TX 0) (TB 0) (TC {2 * cycles}))"
        in header,
        "clock transitions",
    )
    counts = [
        int(re.search(r"\(TC (\d+)\)", line)[1])
        for line in header.splitlines()
        if line.strip().startswith("(rdata[")
    ]
    require(len(counts) == 512 and sum(counts) > 0, "rdata ports")
    return {
        "commands": len(jobs),
        "outputs": outputs,
        "beats": beats,
        "cycles_including_reset": cycles,
        "rdata_bit_transitions": sum(counts),
        "saif_sha256": hashlib.sha256(raw).hexdigest(),
    }


def collect(work):
    single = (work / "single.txt").read_text().splitlines()
    loads = sorted(
        f"preload {i} {m} {0 if i % 7 else (896 if i < 14 else 4864)}"
        for i in range(28)
        for m in range(4)
    )
    rejects = sorted(f"cache_reject {d} {i}" for d in (896, 4864) for i in range(5))
    require(
        sorted(s for s in single if s.startswith(("preload ", "cache_reject ")))
        == sorted(loads + rejects),
        "single vector controls",
    )
    original = sorted(s for s in single if s.startswith(("pass ", "reject ")))
    records = parse(work / "tile.txt")
    report = {
        "single_sha256": hashlib.sha256("\n".join(original).encode()).hexdigest(),
        "fixtures": records,
        "summary": check_fixture(records),
        "cells": read(work / "area.json"),
        "inference": read(work / "inference.json"),
        "activity": {
            name: activity_record(work / f"trace{i}", i)
            for i, name in enumerate(("default", "tile"))
        },
    }
    verify(report)
    return report


if __name__ == "__main__":
    print(json.dumps(collect(Path(sys.argv[1])), indent=2))
