"""Pre-placement resource estimates for eml_lane_array (Yosys only, no P&R).

    .venv/bin/python hardware/eml_array/synth_array.py [N ...]

For each lane count: count $mul cells after elaboration (must be 0), then run
synth_xilinx -family xcup -noiopad and record cell counts. Results go to
hardware/eml_array/results/array_synth.json. These are logic-synthesis cell
counts, not placed-and-routed utilization or timing.
"""

from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import array_sim as A  # noqa: E402

OUT = A.HERE / "results" / "array_synth.json"


def synth(n: int, fifo_depth: int = 8) -> dict:
    (A.HERE / "results").mkdir(exist_ok=True)
    tmp = A.HERE / "results" / f".stat_n{n}.json"
    read = (f"read_verilog -sv {A.LANE_V.relative_to(A.ROOT)} {A.ARRAY_V.relative_to(A.ROOT)}; "
            f"chparam -set N_LANES {n} -set FIFO_DEPTH {fifo_depth} -set FIFO_AW {max(1, fifo_depth.bit_length() - 1)} eml_lane_array; ")
    t = time.time()
    p = A._run([str(A.YOSYS), "-q", "-p", read + "hierarchy -check -top eml_lane_array; proc; flatten; opt -fast; "
                f"tee -q -o {tmp.relative_to(A.ROOT)} stat -json"])
    pre = json.loads(tmp.read_text())["design"]["num_cells_by_type"]
    A._run([str(A.YOSYS), "-q", "-p", read + "synth_xilinx -family xcup -noiopad -flatten -top eml_lane_array; "
            f"tee -q -o {tmp.relative_to(A.ROOT)} stat -json"])
    cells = json.loads(tmp.read_text())["design"]["num_cells_by_type"]
    tmp.unlink()
    luts = sum(v for k, v in cells.items() if re.fullmatch(r"LUT[1-6]", k))
    lutram = sum(v for k, v in cells.items() if k.startswith(("RAM32", "RAM64", "RAM128", "RAM256", "SRL")))
    ffs = sum(v for k, v in cells.items() if re.fullmatch(r"FD[A-Z]{2}", k))
    bram18 = cells.get("RAMB18E2", 0) + 2 * cells.get("RAMB36E2", 0)
    dsp = sum(v for k, v in cells.items() if "DSP" in k)
    return {
        "n_lanes": n, "fifo_depth": fifo_depth, "seconds": round(time.time() - t, 1),
        "mul_cells_after_elaboration": sum(v for k, v in pre.items() if k in ("$mul", "$macc", "$div", "$mod")),
        "lut": luts, "lut_as_ram_or_srl": lutram, "ff": ffs, "carry8": cells.get("CARRY8", 0),
        "bram18_equiv": bram18, "dsp": dsp, "cells": cells,
    }


def main() -> None:
    lanes = [int(a) for a in sys.argv[1:]] or [1, 4, 16]
    data = json.loads(OUT.read_text()) if OUT.exists() else {"runs": []}
    keep = [r for r in data["runs"] if r["n_lanes"] not in lanes]
    for n in lanes:
        r = synth(n)
        print(json.dumps({k: v for k, v in r.items() if k != "cells"}), flush=True)
        keep.append(r)
    keep.sort(key=lambda r: r["n_lanes"])
    data = {
        "tool": "Yosys 0.71 synth_xilinx -family xcup -noiopad -flatten (logic synthesis only; no placement, routing or timing)",
        "runs": keep,
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1) + "\n")


if __name__ == "__main__":
    main()
