"""Reconcile controller commands and exact arithmetic against the previous replay."""

import json
import sys
from pathlib import Path

from .qwen_hbm_evidence import require
from .r1_hbm_evidence import collect
from .r1_hbm_evidence import verify as verify_arithmetic


def verify(report, baseline):
    bank = report["arithmetic"]
    verify_arithmetic(bank)
    for field in ("checkpoint", "files", "steps", "stream"):
        require(bank[field] == baseline[field], field)
    area = report["mapping"]
    require(not any(v for k, v in area.items() if "DSP" in k), "DSP")
    require(area["RAMB36E2"] >= 224 and area["LUT6"] > 0, "cache mapping")
    ctrl = report["control"]
    counts = {str(i): 56 if 2 <= i <= 18 else 2 for i in range(1, 23)}
    counts["10"] = 28 * 12 * 6
    require(ctrl["commands"] == counts, "commands")
    # One controller handshake per non-bulk op. FETCH reads all positions.
    single = sum(v for k, v in counts.items() if k not in ("8", "9", "21"))
    accepted = single + 28 * 512 * (6 + 11) + 2 * 151936
    # Reset and start consume two clocks. Insert a stall at clocks 7,14,...
    require(ctrl["cycles"] == accepted + 2 + ctrl["stalls"], "cycles")
    require(ctrl["stalls"] == (ctrl["cycles"] - 1) // 7, "stalls")


if __name__ == "__main__":
    image, build = map(Path, sys.argv[1:])
    result = {
        "arithmetic": collect(image, build),
        "mapping": json.loads((build / "area.json").read_text()),
        "control": json.loads((build / "controller.json").read_text()),
    }
    verify(result, json.loads(Path("docs/research/r1_hbm.json").read_text()))
    print(json.dumps(result, indent=2))
