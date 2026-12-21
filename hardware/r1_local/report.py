"""Check both full integer traces and the shell-facing replay before saving metrics."""
import json
import re
import sys
from pathlib import Path

from hardware.r1_system.evidence import collect_trace, require

DEST = Path("docs/research/r1_local")
OPS = ("IDLE EMBED NORM Q K V ROTQ ROTK STORE FETCH ATTN O ADD POST GATE UP "
       "SWIGLU DOWN RESID FINAL_NORM VOCAB MAXIMUM EMIT FINISH FAILED").split()


def core(folder, gold):
    trace = collect_trace(folder, gold)
    require([s["token"] for s in trace["steps"]] == [692, 151649], "tokens")
    prior = json.loads((DEST.parent / "r1_fixed.json").read_text())["64"]
    for step, old in zip(trace["steps"], prior["steps"], strict=True):
        for key in ("layers", "logits"):
            require(step[key] == old[key] == step.pop("reference_" + key), key)
    require((trace["weight_beats"], trace["kv_written"], trace["kv_read"])
            == (169027168, 7168, 10752), "traffic")
    raw = (folder / "full.log").read_text()
    require(re.search(r"^memory 4 1 2 \d+ \d+ \d+ drained$", raw, re.M), "bandwidth")
    states = {int(k): int(v) for k, v in re.findall(r"^state (\d+) (\d+)$", raw, re.M)}
    ops = {OPS[int(k)]: dict(total=int(t), issue=int(i), response=int(r))
           for k,t,i,r in re.findall(r"^opcode (\d+) (\d+) (\d+) (\d+)$", raw, re.M)}
    require(sum(states.values()) == trace["cycles"] == sum(v["total"] for v in ops.values()), "cycles")
    require(states[6] == sum(v["response"] for v in ops.values()), "responses")
    # Paged shared executor enum, including GROUP_START and GROUP_RUN.
    trace.update(opcodes=ops, states=states, wait_cycles=states[6]+states.get(72,0)+states.get(73,0))
    return trace


def replay(raw):
    for mode in ("weight", "rom"):
        require(f"PASS {mode}-error rejected" in raw, "injection")
    match = re.findall(r"^PASS cycles (\d+) tokens 692 151649 HBM_lines 84513584 "
                       r"constant_lines 237651 KV_stores 3584$", raw, re.M)
    require(len(match)==1, "replay")
    return int(match[0])


def main(root, gold, mapping):
    data = {k: core(root / k, gold) for k in ("base", "short")}
    require((root/"base/out.bin").read_bytes()==(root/"short/out.bin").read_bytes(), "bit mismatch")
    log = (root/"atg.log").read_text()
    matches = re.findall(r"^weight_peak (\d+) parallel_clocks (\d+) accepted 169027168$", log, re.M)
    require(len(matches)==1, "weight monitor")
    peak, parallel = map(int, matches[0])
    require(1 < peak <= 4 and parallel > 0, "serial delivery")
    (DEST/"atg.txt").write_text("".join(line for line in log.splitlines(True) if line.startswith(("cycle ", "PASS ", "weight_peak "))))
    data["bridge"] = dict(serial=replay((DEST.parent/"r1_atg_replay.txt").read_text()),
                          candidate=replay(log), peak=peak, parallel_clocks=parallel)
    cells = json.loads(mapping.read_text())["modules"]["\\r1_f2_atg"]["num_cells_by_type"]
    require(not any(n for k,n in cells.items() if "DSP" in k), "DSP")
    data["xcup_cells"] = cells
    (DEST/"inference.json").write_text(json.dumps(data, indent=2)+"\n")


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
