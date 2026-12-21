"""Independent cycle accounting for queue and paired-position EML studies."""

import hashlib
import json
import sys
from pathlib import Path

from .qwen_hbm_evidence import MODES
from .qwen_tile import RESEARCH, activity_record, check_fixture, parse, read, require

ARMS = ("base", "q32", "q64")
DEPTHS = (896, 4864)


def single_fixture(folder):
    lines = (folder / "reuse.txt").read_text().splitlines()
    expected = [
        f"preload {i} {j} {0 if i % 7 else (896 if i < 14 else 4864)}"
        for i in range(28)
        for j in range(4)
    ]
    expected.extend(f"cache_reject {d} {i}" for d in DEPTHS for i in range(5))
    faults = read(RESEARCH / "qwen_hbm.json")["rejections"]
    expected.extend("reject " + " ".join(map(str, r)) for r in faults)
    require(
        sorted(l for l in lines if not l.startswith("pass ")) == sorted(expected),
        "single controls",
    )
    singles = sorted(
        [int(v) for v in l.split()[1:]] for l in lines if l.startswith("pass ")
    )
    baseline = read(RESEARCH / "qwen_hbm.json")["runs"]
    return singles, baseline


def fixtures(folder, arm, prior):
    records = parse(folder / "tile.txt")
    totals = check_fixture(records, queued=arm != "base", wide=arm == "q64")
    original = {(r["sample"], r["mode"]): r for r in prior["fixtures"]["tile_pass"]}
    for row in records["tile_pass"]:
        ref = original[row["sample"], row["mode"]]
        # Fixed sink starts accepting after 9*depth + 1000, then every fourth tick.
        for k in (
            "depth",
            "loaded",
            "issues",
            "outputs",
            "beats",
            "bursts",
            "first_issue",
        ):
            require(row[k] == ref[k], k)
        if arm == "base" and row["mode"] != 3:
            require(row == ref, "prior schedule")
    singles, baseline = single_fixture(folder)
    for row, ref in zip(singles, baseline, strict=True):
        if row[1] != 3:
            require(row == ref, "single trace")
        else:
            require(
                row[:3] == ref[:3]
                and row[5:7] == ref[5:7]
                and row[8:] == ref[8:]
                and (row[7] > 0) == (arm == "base"),
                "single stall",
            )
    require(
        (folder / "shape.txt").read_text().strip()
        == "4 invalid mid-load shape changes rejected",
        "shape guards",
    )
    ideal = {}
    for depth in DEPTHS:
        ticks = {
            r["cycles"]
            for r in records["tile_pass"]
            if r["mode"] == 0 and r["depth"] == depth
        }
        require(len(ticks) == 1, "ideal schedule")
        ideal[str(depth)] = ticks.pop()
    return {
        "ideal_ticks": ideal,
        "quad": totals,
        "single_cycles": {
            m: sum(
                r[3] + 1 + (r[2] if r[0] % 7 == 0 else 0) for r in singles if r[1] == i
            )
            for i, m in enumerate(MODES)
        },
        "passed": len(singles) + len(records["tile_pass"]),
        "trace_sha256": {
            name: hashlib.sha256((folder / name).read_bytes()).hexdigest()
            for name in ("tile.txt", "reuse.txt", "shape.txt")
        },
    }


def verify(report):
    prior = read(RESEARCH / "qwen_tile.json")
    for arm in ARMS:
        item = report[arm]
        fixture = item["fixtures"]
        require(fixture["passed"] == 224, "coverage")
        ideal = fixture["ideal_ticks"]
        for d in DEPTHS:
            # 32-row groups, two header beats per group and four positions.
            # End-of-command cost includes the single-word output drain.
            ticks = (8 if arm == "q64" else 16) * d + (669 if d == 896 else 696)
            ticks += 375 if arm == "base" else 2 if arm == "q64" else 0
            require(ideal[str(d)] == ticks, "ideal command")
        for mode in MODES:
            sweep = fixture["quad"][mode]
            require(
                sweep["beats"] == 564928
                and sweep["issues"] == 1290240
                and sweep["outputs"] == 14336
                and sweep["loaded"] == 46080,
                "matched work",
            )
            require(
                sweep["including_load_and_start"] == sweep["cycles"] + 46080 + 28,
                "loads",
            )
            require(
                sweep["blocked"] > 0
                if mode == "blocked_sink"
                else sweep["blocked"] == (13104 if arm == "base" else 0),
                "blocking",
            )
            if mode != "blocked_sink":
                require(
                    fixture["single_cycles"][mode]
                    == report["base"]["fixtures"]["single_cycles"][mode],
                    "decode trace",
                )
        require(
            fixture["quad"]["ideal"]["cycles"] == 14 * sum(ideal.values()),
            "fixture cycles",
        )
        for mode in ("ideal", "jitter", "blocked_sink"):
            require(
                fixture["quad"][mode]["starved"]
                == report["base"]["fixtures"]["quad"][mode]["starved"],
                "matched input stalls",
            )
        if arm == "base":
            continue
        cells = item["cells"]
        require(not any(n for k, n in cells.items() if "DSP" in k), "DSP")
        require(
            cells["RAMB36E2"] == (32 if arm == "q64" else 16)
            and cells["URAM288"] >= 11,
            "memory",
        )
        trace = item["activity"]
        for key in ("commands", "outputs", "beats", "rdata_bit_transitions"):
            require(trace[key] == prior["activity"]["tile"][key], "activity work")
        require(
            trace["cycles_including_reset"]
            == sum(ideal.values()) + 4 * sum(DEPTHS) + 4,
            "activity duration",
        )
        sim = item["inference"]
        for k in (
            "checkpoint",
            "files",
            "prompt",
            "tile_positions",
            "arithmetic",
            "reuse",
        ):
            require(sim[k] == prior["inference"][k], k)
        for i, (step, ref) in enumerate(
            zip(sim["steps"], prior["inference"]["steps"], strict=True)
        ):
            for k in ref.keys() - {"cycles", "command_cycles", "simulation_seconds"}:
                require(step[k] == ref[k], k)
            cycles = (
                ref["command_cycles"]
                if i
                else 24 * (92 * ideal["896"] + 7 * ideal["4864"]) + 1187 * 4160
            )
            require(
                step["command_cycles"] == cycles
                and step["cycles"] == cycles + step["commands"] + step["load_cycles"],
                "model cycles",
            )


def collect(folder):
    prior = read(RESEARCH / "qwen_tile.json")
    result = {}
    for arm in ARMS:
        directory = folder / arm
        item = result[arm] = {"fixtures": fixtures(directory, arm, prior)}
        if arm != "base":
            item["cells"] = read(directory / "area.json")
            item["inference"] = read(directory / "inference.json")
            item["activity"] = activity_record(directory / "activity", True)
    verify(result)
    return result


if __name__ == "__main__":
    print(json.dumps(collect(Path(sys.argv[1])), indent=2))
