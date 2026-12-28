"""Collect B=2 weight-sharing evidence from local Verilator and Yosys runs.

Every claim is local RTL simulation or standalone Yosys mapping. Nothing here
is routed timing or board performance.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

import numpy as np

from hardware.r1_parallel.direct_report import check

COUNTS = [3107636] * 16 + [2935156] * 8 + [2933616] * 8

LAYER = 1536 * 8
LOGITS = 151936 * 8
VU47P = {"LUT": 1303680, "FF": 2607360, "URAM288": 960, "RAMB36": 2016}
# Combo 1 local qualification (R1_F2_MORNING_RUNBOOK.md, 22 December 2026)
# and the archived v2 trace digest (R1_DIRECT32_LOG8_V2.json).
COMBO1 = {"system": 13465465, "atg": 15322210, "rom": 11, "weight": 13639,
          "trace_sha256": "40d777c4037bbb4bbdde28c6e884883aca1277a82bf32ef2855626e06671f85e"}


def one(pattern, text):
    rows = re.findall("^" + pattern + "$", text, re.M)
    check(len(rows) == 1, pattern)
    return rows[0]


def ports(text, prefix=""):
    rows = [(int(p), int(n)) for p, n in re.findall(rf"^{prefix}port (\d+) beats (\d+)$", text, re.M)]
    check([p for p, _ in rows] == list(range(32)), "port rows")
    return [n for _, n in rows]


def steps(trace, tokens, layers):
    """Split one sim.cpp-format trace into per-step hashes and check argmax."""
    out = []
    check(len(trace) == len(tokens) * (28 * LAYER + LOGITS), "trace length")
    for i, token in enumerate(tokens):
        base = i * (28 * LAYER + LOGITS)
        hashes = [hashlib.sha256(trace[base + j * LAYER: base + (j + 1) * LAYER]).hexdigest()
                  for j in range(28)]
        logits = trace[base + 28 * LAYER: base + 28 * LAYER + LOGITS]
        check(int(np.frombuffer(logits, dtype="<i8").argmax()) == token, "argmax")
        out.append({"token": token, "layers": hashes, "logits": hashlib.sha256(logits).hexdigest(),
                    "cycles": [t for s, _, t in layers if s == i]})
    return out


def reference(folder):
    text = (folder / "full.log").read_text()
    check("fault 1" not in text and "terminate called" not in text, "reference fault")
    cycles, beats, written, read = map(int, one(r"cycles (\d+) weight_beats (\d+) kv_written (\d+) kv_read (\d+)", text))
    tokens = list(map(int, re.findall(r"^token (\d+)$", text, re.M)))
    layers = [tuple(map(int, r)) for r in re.findall(r"^layer (\d+) (\d+) (\d+)$", text, re.M)]
    check([(s, l) for s, l, _ in layers] == [(s, l) for s in range(len(tokens)) for l in range(28)], "layers")
    trace = (folder / "out.bin").read_bytes()
    check(ports(text) and sum(ports(text)) == beats, "reference ports")
    return {"cycles": cycles, "weight_beats": beats, "kv_written": written, "kv_read": read,
            "tokens": tokens, "port_beats": ports(text), "trace": trace,
            "trace_sha256": hashlib.sha256(trace).hexdigest(), "steps": steps(trace, tokens, layers)}


def dual(folder):
    text = (folder / "full.log").read_text()
    check("fault 1" not in text and "terminate called" not in text, "dual fault")
    cycles, beats, starts = map(int, one(r"cycles (\d+) weight_beats (\d+) bank_starts (\d+)", text))
    peak = int(one(r"memory 32 (\d+) drained", text))
    check(0 < peak <= 32, "32-port drain")
    hist = {int(w): int(c) for w, c in re.findall(r"^concurrency (\d+) cycles (\d+)$", text, re.M)}
    check(sum(hist.values()) == cycles and sum(w * c for w, c in hist.items()) == beats, "histogram")
    result = {"cycles": cycles, "weight_beats": beats, "bank_starts": starts, "peak_ports": peak,
              "port_beats": ports(text), "concurrency": hist, "contexts": []}
    check(sum(result["port_beats"]) == beats, "dual ports")
    for c in (0, 1):
        written, read, wait = map(int, one(rf"ctx {c} kv_written (\d+) kv_read (\d+) bank_wait (\d+)", text))
        tokens = list(map(int, re.findall(rf"^ctx {c} token (\d+)$", text, re.M)))
        layers = [tuple(map(int, r)) for r in re.findall(rf"^ctx {c} layer (\d+) (\d+) (\d+)$", text, re.M)]
        check([(s, l) for s, l, _ in layers] == [(s, l) for s in range(len(tokens)) for l in range(28)],
              "dual layers")
        state = {int(s): int(n) for s, n in re.findall(rf"^ctx {c} state (\d+) (\d+)$", text, re.M)}
        check(sum(state.values()) == cycles, "state cycles")
        # START_BANK holds one clock per shared start plus any barrier wait.
        check(state[18] == starts + wait, "barrier accounting")
        trace = (folder / f"out{c}.bin").read_bytes()
        result["contexts"].append({
            "prompt_word": c, "tokens": tokens, "kv_written": written, "kv_read": read,
            "bank_wait": wait, "start_bank": state[18], "run_bank": state[19], "trace": trace,
            "trace_sha256": hashlib.sha256(trace).hexdigest(), "steps": steps(trace, tokens, layers)})
    return result


def compare(run, refs, gold, kv):
    """Bit-compare each context with its B=1 replay. kv is the B=1 KV traffic for this length."""
    for c, (ctx, ref) in enumerate(zip(run["contexts"], refs, strict=True)):
        check(ctx["tokens"] == ref["tokens"][:len(ctx["tokens"])], f"context {c} tokens")
        n = len(ctx["trace"])
        diff = np.frombuffer(ctx["trace"], np.uint8) ^ np.frombuffer(ref["trace"][:n], np.uint8)
        ctx["differing_bits"] = int(np.unpackbits(diff).sum())
        check(ctx["differing_bits"] == 0, f"context {c} differs from B=1")
        # KV traffic depends only on positions, so both contexts repeat B=1 exactly.
        check((ctx["kv_written"], ctx["kv_read"]) == kv, f"context {c} KV traffic")
    # Context 0 is prompt 151646. Its first two steps have the independent BF16 reference.
    for step, ref in zip(run["contexts"][0]["steps"], gold, strict=False):
        check(step["layers"] == ref["layers"] and step["logits"] == ref["logits"]
              and step["token"] == ref["token"], "independent reference")
    check(run["contexts"][0]["trace"] != run["contexts"][1]["trace"], "contexts must differ")
    for ctx in run["contexts"]:
        del ctx["trace"]
    return run


def batch(folder):
    rows = []
    for n in (1, 2, 4):
        for line in (folder / f"b{n}.txt").read_text().splitlines():
            b, d, s, c, beats, issues, dots = map(int, re.fullmatch(
                r"batch (\d+) depth (\d+) stalls (\d+) clocks (\d+) beats (\d+) issues (\d+) dots (\d+)", line).groups())
            rows.append(dict(batch=b, depth=d, stalls=s, clocks=c, beats=beats, issues=issues, dots=dots))
        if n > 1:
            rejected = (folder / f"b{n}.reject.txt").read_text().splitlines()
            check(rejected == [f"batch {n} context {c} short preload rejected" for c in range(1, n)], "reject")
    for row in rows:
        one = next(r for r in rows if r["batch"] == 1 and r["depth"] == row["depth"] and r["stalls"] == row["stalls"])
        check((row["clocks"], row["beats"], row["issues"]) == (one["clocks"], one["beats"], one["issues"])
              and row["dots"] == 32 * row["batch"], "shared weight traffic")
    return rows


def area(path):
    module = next(iter(json.loads(path.read_text())["modules"].values()))
    cells = module["num_cells_by_type"]
    total = {k: sum(n for name, n in cells.items() if name.startswith(k)) for k in ("LUT", "FD", "DSP")}
    return {"LUT": total["LUT"], "FF": total["FD"], "SRL16E": cells.get("SRL16E", 0),
            "URAM288": cells.get("URAM288", 0), "DSP": total["DSP"], "primitives": cells}


def atg_b2(text):
    faults = {k: int(one(rf"PASS {k}-error rejected at (\d+)", text)) for k in ("rom", "weight")}
    one("Log8 tokens 692 151649", text)
    one("B2 peer tokens 92 609", text)
    parallel = int(one(r"weight_peak 32 parallel_clocks (\d+) accepted 96672352", text))
    cycles, lines, stores = map(int, one(r"Log8 cycles (\d+) constant_lines (\d+) KV_stores (\d+)", text))
    check(ports(text) == COUNTS and stores == 2 * 3584 and 0 < parallel <= cycles, "B=2 ATG")
    return dict(cycles=cycles, parallel_clocks=parallel, constant_lines=lines, kv_stores=stores,
                tokens=[[692, 151649], [92, 609]], weight_beats=sum(COUNTS), fault_cycles=faults)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="ref0 ref1 dual2 dual8 atg2 reg_system reg_atg batch maps")
    parser.add_argument("gold", type=Path)
    args = parser.parse_args()
    w, gold = args.work, json.loads(args.gold.read_text())
    refs = [reference(w / f"ref{c}") for c in (0, 1)]
    for c, ref in enumerate(refs):
        check(ref["port_beats"] == [4 * n for n in COUNTS] and ref["weight_beats"] == 4 * sum(COUNTS),
              f"reference {c} traffic")
    # Unchanged B=1 build, wide.sh system and atg: Combo 1 numbers and gold hashes.
    reg = reference(w / "reg_system")
    check(reg["tokens"] == [692, 151649] and reg["port_beats"] == COUNTS, "B=1 regression traffic")
    for step, ref in zip(reg["steps"], gold, strict=True):
        check(step["layers"] == ref["layers"] and step["logits"] == ref["logits"], "B=1 regression hashes")
    text = (w / "reg_atg" / "atg.log").read_text()
    reg_faults = {k: int(one(rf"PASS {k}-error rejected at (\d+)", text)) for k in ("rom", "weight")}
    one("Log8 tokens 692 151649", text)
    reg_atg = int(one(r"Log8 cycles (\d+) constant_lines 237651 KV_stores 3584", text))
    check(ports(text) == COUNTS, "B=1 ATG ports")
    report = {"scope": "Local Verilator RTL replay and standalone Yosys mapping only. "
                       "No routed Vivado timing, AFI or board measurement.",
              "variant": "direct32_log8_v2_b2", "signature": "4c384433",
              "references": [{k: v for k, v in r.items() if k != "trace"} for r in refs]}
    report["b1_regression"] = {
        "system_cycles": reg["cycles"], "atg_cycles": reg_atg, "kv_written": reg["kv_written"],
        "kv_read": reg["kv_read"], "trace_sha256": reg["trace_sha256"], "fault_cycles": reg_faults,
        "matches_combo1": reg["cycles"] == COMBO1["system"] and reg_atg == COMBO1["atg"]
                          and reg["trace_sha256"] == COMBO1["trace_sha256"]
                          and reg_faults == {"rom": COMBO1["rom"], "weight": COMBO1["weight"]}}
    check(report["b1_regression"]["matches_combo1"], "B=1 regression")
    kv = {2: (reg["kv_written"], reg["kv_read"]), 8: (refs[0]["kv_written"], refs[0]["kv_read"])}
    check(kv[8] == (refs[1]["kv_written"], refs[1]["kv_read"]), "reference KV traffic")
    b1_cycles = {2: [reg["cycles"]] * 2, 8: [r["cycles"] for r in refs]}
    b1_beats = {2: [reg["weight_beats"]] * 2, 8: [r["weight_beats"] for r in refs]}
    for name, decisions in (("dual2", 2), ("dual8", 8)):
        run = compare(dual(w / name), refs, gold, kv[decisions])
        check(all(len(c["tokens"]) == decisions for c in run["contexts"]), "decisions")
        # One weight stream for both contexts: the beats of one B=1 context.
        weights = decisions // 2 * sum(COUNTS)
        check(run["weight_beats"] == weights and run["port_beats"] == [decisions // 2 * n for n in COUNTS],
              "1x weight traffic")
        # Two B=1 contexts stream every weight twice; B=2 streams it once.
        run["weight_reuse"] = sum(b1_beats[decisions]) / run["weight_beats"]
        run["b2_cycles_per_decision"] = run["cycles"] / (2 * decisions)
        run["b1_cycles_per_decision"] = [c / decisions for c in b1_cycles[decisions]]
        run["speedup_per_decision"] = [b / run["b2_cycles_per_decision"] for b in run["b1_cycles_per_decision"]]
        report[name] = run
    report["atg"] = atg_b2((w / "atg2" / "atg.log").read_text())
    # B=2 makes four decisions in the time B=1 needs for two.
    report["atg"]["b1_cycles"] = reg_atg
    report["atg"]["speedup_per_decision"] = 2 * reg_atg / report["atg"]["cycles"]
    report["batches"] = batch(w / "batch")
    maps = {k: area(w / f"map_{k}.json") for k in ("k2", "b2", "b4")}
    pristine = {k: area(w / f"pristine_{k}.json") for k in ("k2", "b4")}
    check(maps["k2"] == pristine["k2"], "B=1 bank mapping changed")
    for m in maps.values():
        check(m["DSP"] == 0, "DSP")
    report["mappings"] = maps
    report["pristine_b4"] = {k: v for k, v in pristine["b4"].items() if k != "primitives"}
    report["capacity"] = {f"{k}_{r}": {"banks16": 16 * maps[k][r], "fraction": round(16 * maps[k][r] / VU47P[r], 4)}
                          for k in ("k2", "b2", "b4") for r in ("LUT", "FF", "URAM288")}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
