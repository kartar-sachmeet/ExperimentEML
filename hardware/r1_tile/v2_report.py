"""Collect the matched synthesis replay. Reject incomplete windows or coverage."""
import json
import math
from pathlib import Path
import re
import sys

import numpy as np

from hardware.r1_tile.array_activity import digest, check, CYCLES, ROWS


def activity(folder):
    sim = (folder/"sim.log").read_text()
    for epoch in range(2):
        check(f"PASS epoch={epoch} cycles=785 beats=512 rows=8192" in sim, "scoreboard")
    hashes = {name: h for h, name in (line.split() for line in (folder/"hashes").read_text().splitlines())}
    for name in ("weights.hex", "vectors.hex", "golden.hex"):
        check(hashes[name] == digest(folder/name), name)
    check(hashes["gates.v"] == digest(folder.parent/"gates.v"), "netlist")
    check(hashes["normalized.vcd"] == digest(folder/"normalized.vcd"), "VCD")
    for name in ("sim.log", "power.log"):
        hashes[name] = digest(folder/name)
    log = (folder/"power.log").read_text()
    annotated = int(re.search(r"Annotated (\d+) pin activities", log)[1])
    check(re.search(r"^unannotated\s+0$", log, re.M) and annotated > 800000, "coverage")
    check("Error" not in log and "Warning" not in log, "tool diagnostic")
    mw = [1000*float(x) for x in re.search(r"^Total +(.+)$", log, re.M)[1].split()[:4]]
    check(math.isclose(sum(mw[:3]), mw[3], rel_tol=1e-6), "power sum")
    slack = {kind: float(re.search(rf"worst slack {kind} (\S+)", log)[1]) for kind in ("min","max")}
    groups = {key: 1000*float(re.search(rf"^{key} +(.+)$", log, re.M)[1].split()[3])
              for key in ("Sequential", "Combinational")}
    return dict(group_mW=groups, rows_checked=2*ROWS, annotated=annotated, unannotated=0, mW=mw, pJ_dot=mw[3]*5*CYCLES/ROWS,
                slack_ns=slack, sha256=hashes)


def gating(folder):
    def read(name):
        return np.array(list(bytes.fromhex((folder/name).read_text()))) & 127
    x = read("vectors.hex").reshape(32,1,16)
    w = read("weights.hex").reshape(32,16,16)[16:,:,::-1].transpose(0,2,1).reshape(256,16)
    return {str(c): int(((x+w-2 > c) | (x == 0) | (w == 0)).sum())
            for c in (112,96,88,80,72,64,56)}


def collect(root):
    models = {n: json.loads((root/(n+".json")).read_text()) for n in ("197","225","97")}
    for model in models.values():
        check([r["cut"] for r in model["runs"]] == [None,112,96,88,80,72,64,56], "partial sweep")
        check(model["runs"][0]["nll"] == model["runs"][1]["nll"], "lossless control")
    arrays = {}
    for design in ("log8","int8","bf16","v2"):
        stats = json.loads((root/(design+"-direct.json")).read_text())["design"]
        arrays[design] = dict(area_um2=stats["area"], cells=stats["num_cells"],
                              uniform=activity(root/design/"uniform"), real=activity(root/design/"real"))
    for trace in ("uniform","real"):
        for key in ("weights.hex","vectors.hex"):
            check(arrays["log8"][trace]["sha256"][key] == arrays["v2"][trace]["sha256"][key],
                  "mismatched Log8 inputs")
    return dict(scope="Nangate45 synthesis, ideal clock, no SPEF", cycles=CYCLES, dots=ROWS,
                period_ns=5, cutoff=80, tile_products=ROWS*16,
                trace_source="DeepSeek layer 14 mlp.down_proj, positions 0:32, rows 0:512, columns 0:16",
                trace_sha256=digest(root/"197.npy"), liberty=digest(root/"cells.lib"), models=models,
                trace_gated={t:gating(root/"log8"/t) for t in ("uniform","real")}, arrays=arrays)


if __name__ == "__main__":
    print(json.dumps(collect(Path(sys.argv[1])), indent=2))
