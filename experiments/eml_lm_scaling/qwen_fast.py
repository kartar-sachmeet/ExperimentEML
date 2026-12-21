"""Validate shorter DMA chunks and normalized alignment against queued EML."""

import hashlib
import json
import sys
from pathlib import Path

from .qwen_hbm_evidence import MODES, RESEARCH, require
from .qwen_tile import activity_record, check_fixture, parse, read
from .qwen_wide import single_fixture

ARMS = ("q32", "q64")
# depth -> (chunk, descriptors, ideal single cycles, queued quad cycles by arm)
SCHEDULE = {896: (128, 25, 3794, 14639, 7473), 4864: (320, 54, 19887, 78348, 39438)}


def fixtures(folder, arm):
    records = parse(folder / "tile.txt")
    quad = check_fixture(records, queued=True, wide=arm == "q64")
    singles, baseline = single_fixture(folder)
    for row, ref in zip(singles, baseline, strict=True):
        require(
            row[:3] == ref[:3] and row[5] == ref[5] and row[8:10] == ref[8:10],
            "single work",
        )
        require(
            row[7] == 0 and 0 < row[12] <= 8 and row[10] * 16 >= row[9], "single flow"
        )
        if row[1] == 0:
            chunk, desc, ticks, *_ = SCHEDULE[row[2]]
            require(
                (row[3], row[4], row[6]) == (ticks, chunk + desc + 12, chunk + 7),
                "single schedule",
            )
    for r in records["tile_pass"]:
        if r["mode"] == 0:
            chunk, desc, _, narrow, wide = SCHEDULE[r["depth"]]
            require(
                r["cycles"] == (wide if arm == "q64" else narrow)
                and r["first_issue"] == chunk + desc + 12
                and r["starved"] == chunk + 7,
                "quad schedule",
            )
    require(
        (folder / "shape.txt").read_text().strip()
        == "4 invalid mid-load shape changes rejected",
        "shape",
    )
    return {
        "quad": quad,
        "single_cycles": {
            mode: sum(
                r[3] + 1 + (0 if r[0] % 7 else r[2]) for r in singles if r[1] == i
            )
            for i, mode in enumerate(MODES)
        },
        "passed": len(singles) + len(records["tile_pass"]),
        "trace_sha256": {
            name: hashlib.sha256((folder / name).read_bytes()).hexdigest()
            for name in ("tile.txt", "reuse.txt", "shape.txt")
        },
    }


def verify(report):
    for name, cell_counts in report["aligners"].items():
        require(not any(n for k, n in cell_counts.items() if "DSP" in k), "aligner DSP")
        require(sum(n for k, n in cell_counts.items() if k.startswith("LUT")) > 0, name)
    require(set(report["aligners"]) == {"tile_align", "qf_mshift"}, "aligners")
    previous = read(RESEARCH / "qwen_wide.json")
    for depth, (chunk, count, *_) in SCHEDULE.items():
        require(
            count <= 64 and (count - 1) * chunk + 72 == 4 * (2 + 7 * depth // 8),
            "DMA coverage",
        )
    for arm in ARMS:
        item, old = report[arm], previous[arm]
        cells = item["cells"]
        require(not any(n for k, n in cells.items() if "DSP" in k), "DSP")
        for key in ("RAMB36E2", "URAM288"):
            require(cells[key] == old["cells"][key], key)
        require(sum(n for k, n in cells.items() if k.startswith("LUT")) > 0, "logic")
        f = item["fixtures"]
        require(f["passed"] == 224, "coverage")
        require(
            f["single_cycles"] == report["q32"]["fixtures"]["single_cycles"],
            "single trace",
        )
        require(
            f["single_cycles"]["ideal"] == 14 * (3794 + 19887) + 11520 + 28,
            "single cycles",
        )
        for mode in MODES:
            q = f["quad"][mode]
            for k in ("issues", "loaded", "outputs", "beats"):
                require(q[k] == old["fixtures"]["quad"][mode][k], k)
            require(
                q["including_load_and_start"] == q["cycles"] + q["loaded"] + 28, "loads"
            )
            require((q["blocked"] > 0) == (mode == "blocked_sink"), "blocking")
        idx = 4 if arm == "q64" else 3
        short, long = SCHEDULE[896][idx], SCHEDULE[4864][idx]
        require(f["quad"]["ideal"]["cycles"] == 14 * (short + long), "quad cycles")
        for k in ("commands", "outputs", "beats", "rdata_bit_transitions"):
            require(item["activity"][k] == old["activity"][k], "activity work")
        require(
            item["activity"]["cycles_including_reset"]
            == short + long + 4 * (896 + 4864) + 4,
            "activity duration",
        )
        sim, ref = item["inference"], old["inference"]
        for k in ref.keys() - {"steps"}:
            require(sim[k] == ref[k], k)
        for i, (step, baseline) in enumerate(
            zip(sim["steps"], ref["steps"], strict=True)
        ):
            for k in baseline.keys() - {
                "cycles",
                "command_cycles",
                "starved_cycles",
                "simulation_seconds",
            }:
                require(step[k] == baseline[k], k)
            ticks = (
                24 * (92 * (3794 if i else short) + 7 * (19887 if i else long))
                + 1187 * 3794
            )
            require(
                step["command_cycles"] == ticks
                and step["cycles"] == ticks + step["commands"] + step["load_cycles"],
                "model cycles",
            )
            require(step["starved_cycles"] == 3395 * 135 + 168 * 327, "input stalls")


def collect(folder):
    result = {"aligners": {}}
    for name in ("tile_align", "qf_mshift"):
        design = read(folder / f"{name}.json")["design"]
        require(design["num_port_bits"] == 113, "aligner width")
        result["aligners"][name] = design["num_cells_by_type"]
    for arm in ARMS:
        d = folder / arm
        result[arm] = {
            "fixtures": fixtures(d, arm),
            "cells": read(d / "area.json"),
            "activity": activity_record(d / "activity", True),
            "inference": read(d / "inference.json"),
        }
    verify(result)
    return result


if __name__ == "__main__":
    print(json.dumps(collect(Path(sys.argv[1])), indent=2))
