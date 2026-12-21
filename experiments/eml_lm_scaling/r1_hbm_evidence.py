"""Reconcile R1 hardware counters, equality against CPU and separate mappings."""

import hashlib
import json
import sys
from pathlib import Path

from .deepseek_r1 import SHA
from .qwen_hbm_evidence import require
from .r1_hbm import compare


def digest(value):
    return hashlib.sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def valid_hash(value):
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(c in "0123456789abcdef" for c in value)
    )


def verify(report):
    require(report["checkpoint"] == SHA and report["workers"] in (1, 5), "checkpoint")
    stream = report["stream"]
    require(stream["errors"] == 0 and stream["cycles"] > 0, "stream")
    require(stream["terms"] == 28 * 1536 * 2 * (15 + 6), "causal attention")
    for cells in (report["hbm_area"], report["stream_area"]):
        require(not any(v for k, v in cells.items() if "DSP" in k), "DSP")
        require(cells["RAMB36E2"] > 0 and cells["LUT6"] > 0, "mapping")
    for name in ("channel0.bin", "channel1.bin"):
        require(valid_hash(report["files"][name]["sha256"]), "image digest")
        require(report["files"][name]["bytes"] == 1352217344, "packed length")
    for step, n, token in zip(report["steps"], (5, 1), (20, 11), strict=True):
        require(
            step["token"] == token and step["cpu_digest"] == step["rtl_digest"], "state"
        )
        require(valid_hash(step["logits"]) and valid_hash(step["rtl_digest"]), "digest")
        ticks, starved, beats, issues, loads, commands = step["metrics"]
        short = 28 * 168 * n + 1187
        long = 28 * 12 * n
        require(commands == short + long and step["rows"] == commands * 128, "commands")
        require(issues == 4 * (1536 * short + 8960 * long), "issues")
        require(beats == 2 * (5384 * short + 31368 * long), "beats")
        require(
            issues + starved <= ticks and starved == 135 * short + 519 * long, "stalls"
        )
        if report["workers"] == 5 or n == 1:
            require(loads == n * 28 * (3 * 1536 + 8960) + 1536, "loads")
        require(step["bank_cycles"] == ticks + loads + commands, "cycles")


def collect(image, build):
    report = json.loads((build / "replay.json").read_text())
    reference = json.loads((image / "reference.json").read_text())
    compare(report["steps"], reference)
    for key in ("hbm_area", "stream_area"):
        report[key] = json.loads((build / (key + ".json")).read_text())
    for s, c in zip(report["steps"], reference, strict=True):
        s["rows"] = sum(m * n for _, (m, n), _ in s["projections"])
        s["bank_cycles"] = s["metrics"][0] + sum(s["metrics"][-2:])
        keys = ("layers", "cache", "projections", "logits")
        s["cpu_digest"] = digest([c[k] for k in keys])
        s["rtl_digest"] = digest([s[k] for k in keys])
        for key in keys[:-1]:
            del s[key]
    verify(report)
    return report


if __name__ == "__main__":
    print(json.dumps(collect(Path(sys.argv[1]), Path(sys.argv[2])), indent=2))
