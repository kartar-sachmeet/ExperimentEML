"""Append the pipelined study while retaining the published v1 evidence."""

import json
import math
import re
import sys
from pathlib import Path

from .report import digest
from .system_energy import ARTIFACT, V2_MODES, estimate, sweep


def collect(root, mode, phase):
    folder = root / mode
    log = (folder / f"power-{phase}.log").read_text()
    assert "Error" not in log and "Warning" not in log
    assert re.search(r"^unannotated\s+0$", log, re.MULTILINE)
    pins = int(re.search(r"Annotated (\d+) pin activities", log)[1])
    assert pins > 20000
    mw = [
        1000 * float(x)
        for x in re.search(r"^Total +(.+)$", log, re.MULTILINE)[1].split()[:4]
    ]
    assert math.isclose(sum(mw[:3]), mw[3], rel_tol=1e-6)
    scalar = mode == "scalar"
    cycles, checked, gates = (6734, 6734, 0) if scalar else (512, 488 * phase, 138)
    sim = (folder / f"sim-{phase}.log").read_text().strip()
    assert sim == f"PASS cycles={cycles} checked={checked} gates={gates}"
    mapped = (folder / "map.log").read_text()
    assert "check -assert" in mapped and "Found and reported 0 problems." in mapped
    guard = "select -assert-none t:$mul t:$macc;" in mapped
    assert guard == (mode in ("scalar", "c0"))
    kind = "module" if scalar else "top module"
    area = float(re.search(rf"Chip area for {kind} .*: ([0-9.]+)", mapped)[1])
    return {
        "area_um2": area,
        "cycles": cycles,
        "checked_in_window": checked,
        "icg": gates,
        "no_mul_assertion": guard,
        "annotated": pins,
        "unannotated": 0,
        "slack_ns": {
            s: float(re.search(rf"worst slack {s} (\S+)", log)[1])
            for s in ("min", "max")
        },
        "mW": mw,
        "pJ_cycle": 10 * mw[-1],
        "sha256": {
            "input": digest(root / f"{mode}-{phase}.txt"),
            "gates.v": digest(folder / "gates.v"),
            "normalized.vcd": (folder / f"vcd-{phase}.sha").read_text().split()[0],
            "power.log": digest(folder / f"power-{phase}.log"),
        },
    }


def report(root):
    baseline = json.loads(ARTIFACT.read_text())
    rtl = (root / "v2.log").read_text().splitlines()[1:]
    assert rtl == [f"PASS pipeline c{i}-1.txt dots=4096" for i in range(3)] + [
        "PASS scalar cycles=6734",
        "PASS centered QK passes=1056",
        "PASS blocked pairs=256",
    ]
    nll = (root / "verify_nll.log").read_text().splitlines()[-1]
    assert nll == "PASS centered QK passes=28672"
    measured = {"scalar": collect(root, "scalar", 0)}
    for i, name in enumerate(("log8", "int8", "bf16")):
        measured[name] = {
            key: collect(root, f"c{i}", j) for j, key in enumerate(("issue", "overlap"))
        }
    system = {mode: estimate(measured, mode) for mode in V2_MODES}
    src = Path(__file__).parent
    checkpoint = json.loads((ARTIFACT.parent / "R1_Q14_FULL.json").read_text())
    baseline["v2"] = {
        "checkpoint_sha256": checkpoint["plan"]["checkpoint"],
        "sources": {
            f: digest(src / f)
            for f in (
                "tile.sv",
                "cluster.sv",
                "vector.sv",
                "exp.hex",
                "log.hex",
                "quality.py",
                "pipeline.py",
                "vector_trace.py",
                "system_energy.py",
                "replay.cpp",
                "power.tcl",
                "run.sh",
                "measure_v2.sh",
                "v2_tb.sv",
                "../r1_local/pe.sv",
                "../../experiments/eml_lm_scaling/r1_q14_kernel.cpp",
                "../../experiments/eml_lm_scaling/r1_q14_model.py",
                "../../experiments/eml_lm_scaling/r1_full_block_log8.py",
            )
        },
        "rtl": rtl,
        "nll_replay": nll,
        "quality": json.loads((root / "nll.json").read_text()),
        "fixtures": {f: digest(root / f) for f in ("attention.txt", "nll-qk.txt")},
        "measured": measured,
        "system": system,
        "sweep": list(sweep(measured)),
        "idle_saved_pJ": baseline["system"]["k2"]["pJ"]["idle"]
        - system["k2"]["pJ"]["idle"],
    }
    return baseline


if __name__ == "__main__":
    print(json.dumps(report(Path(sys.argv[1])), indent=2))
