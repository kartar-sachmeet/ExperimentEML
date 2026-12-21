"""Offline R1 two-decision profile. No simulator, checkpoint or device required."""

import argparse
import json
import re
from pathlib import Path

DOCS = Path(__file__).resolve().parents[2] / "docs/research"
OUTPUT = DOCS / "r1_profile.json"
OPS = ("IDLE EMBED NORM Q K V ROTQ ROTK STORE FETCH ATTN O ADD POST GATE UP "
       "SWIGLU DOWN RESID FINAL_NORM VOCAB MAXIMUM EMIT").split()
ROWS = dict(Q=1536, K=256, V=256, O=1536, GATE=8960, UP=8960, DOWN=1536, VOCAB=151936)
BEATS = 169_027_168
TOKENS = [692, 151649]


def check(condition, name):
    if not condition:
        raise ValueError(name)


def hbm32(log):
    ports = re.findall(r"^port (\d+) beats (\d+)$", log, re.M)
    checks = re.findall(r"^weight_peak (\d+) parallel_clocks (\d+) accepted (\d+)$", log, re.M)
    runs = re.findall(r"^PASS cycles (\d+) tokens (\d+) (\d+) HBM_lines 0 "
                      r"constant_lines 237651 KV_stores 3584$", log, re.M)
    check(len(runs) == len(checks) == 1, "HBM32 replay")
    cycles, *tokens = map(int, runs[0])
    peak, parallel, accepted = map(int, checks[0])
    counts = {int(i): int(n) for i, n in ports}
    check(len(ports) == 32 and set(counts) == set(range(32)) and min(counts.values()) > 0
          and sum(counts.values()) == accepted == BEATS, "HBM32 ports")
    check(tokens == TOKENS and peak == 4 and 0 < parallel < cycles
          and 2 * parallel <= accepted <= parallel * peak + cycles - parallel, "HBM32 counters")
    return dict(cycles=cycles, peak_readers=peak, parallel_clocks=parallel,
                weight_beats=accepted, physical_ports=len(counts))


def summarize(run):
    ops, states = run["opcodes"], run["states"]
    check(run["prompt"] == [151646] and [s["token"] for s in run["steps"]] == TOKENS
          and run["weight_beats"] == BEATS, "workload")
    check(set(ops) == set(OPS) and all(0 <= r["issue"] <= r["total"] - r["response"]
          and r["response"] >= 0 for r in ops.values()), "opcode counters")
    check(all(n >= 0 for n in states.values()) and sum(states.values()) == run["cycles"]
          == sum(r["total"] for r in ops.values()), "cycle conservation")
    for state, key in (("5", "issue"), ("6", "response")):
        check(states[state] == sum(r[key] for r in ops.values()), key)
    check(run["wait_cycles"] == states["6"] + states.get("72", 0) + states.get("73", 0),
          "wait counters")
    bank = states["18"] + states["19"]
    outside = sum(ops[name]["total"] for name in OPS if name not in ROWS)
    check(bank + outside <= run["cycles"], "bank budget")
    return dict(cycles=run["cycles"], bank=bank, nonbank=run["cycles"] - bank,
                nonprojection_opcodes=outside, projection_overhead=run["cycles"] - bank - outside,
                wait=run["wait_cycles"])


def projection_model(tiles):
    # Same 128-row tile measurements as r1_parallel.evidence.bank_cycles.
    def tile(depth, banks, mode):
        matches = [r for r in tiles if (r["depth"], r["banks"], r["mode"], r["warm"])
                   == (depth, banks, mode, 0)]
        check(len(matches) == 1 and matches[0]["cycles"] >= depth, "tile timing")
        return matches[0]

    result = {}
    for name, rows in ROWS.items():
        depth = 8960 if name == "DOWN" else 1536
        calls = 2 if name == "VOCAB" else 56
        commands = calls * (rows // 128)
        waves = calls * ((rows + 511) // 512)  # no packing across dependent commands
        measured = tile(depth, 4, "independent")
        beats = commands * measured["beats"]
        check(beats == commands * 8 * (2 + 7 * depth // 8), "tile traffic")
        result[name] = dict(
            calls=calls, rows=rows, depth=depth, tiles128=commands, waves512=waves,
            weight_beats=beats, busiest_reader_beats=waves * (2 + 7 * depth // 8),
            issue_floor=waves * depth, ordered_writes=rows * calls,
            fixed_bank_proxy=commands * tile(depth, 2, "fixed_64B")["cycles"],
            # Four-bank timing plus extra ordered writes at one result per clock.
            drain_scenario=waves * measured["cycles"] + (commands - waves) * 128,
            encode=12 * depth * calls,
            # IDLE, ROW_BEGIN, ROM_WAIT, MATRIX, NEXT_ROW, ACK plus QKV bias.
            nonbank_min=calls * (12 * depth + 6 + (7 * rows if name in ("Q", "K", "V") else 0)),
        )
    return result


def bounds(ops, serial, bank, replay):
    """Amdahl lower cycle limits for the serial schedule, holding other work fixed."""
    def total(*names):
        return sum(ops[n]["total"] for n in names)

    hot = dict(swiglu=total("SWIGLU"), rms=total("NORM", "POST", "FINAL_NORM"),
               rotary=total("ROTQ", "ROTK"), encode=sum(r["encode"] for r in ops.values()))
    reuse = sum(ops[n]["encode"] for n in ("K", "V", "UP"))
    targets = dict(**hot, hot_combined=sum(hot.values()), reuse_inputs=reuse,
                   maximum=total("MAXIMUM"),
                   attention=total("ATTN"), waits=sum(r["response"] + r["pair_wait"]
                                                     for r in ops.values()), all_nonbank=serial)
    baseline = serial + bank
    results = {}
    for name, cost in targets.items():
        check(0 < cost <= serial, "target budget")
        scenarios = {}
        for factor in (2, 4, 8, 16, 32, None):
            remaining = (cost + factor - 1) // factor if factor else 0
            cycles = baseline - cost + remaining
            scenarios[str(factor or "instant")] = dict(
                cycles=cycles, vs_modeled_16=round(baseline / cycles, 6),
                vs_hbm32=round(replay / cycles, 6))
        results[name] = dict(target_cycles=cost, scenarios=scenarios)
    return results


def build(docs=DOCS):
    local = json.loads((docs / "r1_local/inference.json").read_text())
    tiles = json.loads((docs / "r1_parallel.json").read_text())["tiles"]
    replay = hbm32((docs / "r1_hbm32/atg.txt").read_text())
    base, short = local["base"], local["short"]
    summary = {key: summarize(local[key]) for key in ("base", "short")}
    for a, b in zip(base["steps"], short["steps"], strict=True):
        check(len(a["layers"]) == 28 and a["layers"] == b["layers"]
              and a["logits"] == b["logits"], "output identity")
    check(base["checkpoint"] == short["checkpoint"], "checkpoint")
    proj = projection_model(tiles)
    states = short["states"]
    pairs = dict(SWIGLU=56 * 8960, ROTQ=2 * 56 * 1536, ROTK=2 * 56 * 256)
    check(states["42"] == states["71"] == states["73"] == sum(pairs.values())
          and states["72"] == 5 * states["73"], "paired log states")
    ops = {}
    for name in OPS:
        counters = short["opcodes"][name]
        pair_wait = 6 * pairs.get(name, 0)
        other = counters["total"] - counters["issue"] - counters["response"] - pair_wait
        check(other >= 0, "op partition")
        ops[name] = dict(base_total=base["opcodes"][name]["total"], **counters,
                         pair_wait=pair_wait, other=other,
                         encode=proj[name]["encode"] if name in proj else 0)

    def aggregate(key):
        return sum(r[key] for r in proj.values())

    check(aggregate("tiles128") == states["18"] and aggregate("weight_beats") == BEATS,
          "projection counts")
    check(all(states[str(i)] * 12 == aggregate("encode") for i in range(14, 18))
          and sum(ops[n]["response"] for n in ROWS) == aggregate("encode") // 2, "encoding")
    serial = summary["short"]["nonbank"]
    # One compulsory ROM_WAIT per prompt ID, embedding, matrix, bias, RMS
    # weight and rotary coefficient. Drop all extra waits and external KV work.
    lookups = sum(states[str(i)] for i in (9, 11, 13, 22, 33, 37, 64))
    extra_rom = states["4"] - lookups
    matrix_slack = summary["short"]["projection_overhead"] - aggregate("nonbank_min")
    check(0 <= matrix_slack <= extra_rom, "ROM budget")
    omitted = ["IDLE", "STORE", "FETCH", "ATTN", "EMIT"]
    optimistic = serial - extra_rom - sum(ops[n]["total"] for n in omitted)
    floor = aggregate("issue_floor")
    traffic = (BEATS + 31) // 32
    busiest = aggregate("busiest_reader_beats")
    # First output follows the last input column. Waves cannot overlap.
    ordered = floor + aggregate("ordered_writes")
    check(traffic <= busiest <= floor < ordered <= aggregate("drain_scenario"), "projection floors")
    by_op = {}
    for name, row in ops.items():
        if name in proj:
            matrix = proj[name]
            by_op[name] = matrix["nonbank_min"] + matrix["issue_floor"] + matrix["ordered_writes"]
        else:
            by_op[name] = row["total"]
    check(sum(by_op.values()) + matrix_slack == serial + ordered, "modeled opcode sum")
    return dict(
        checkpoint=short["checkpoint"], prompt=short["prompt"], tokens=TOKENS,
        units="simulated clocks for both decisions unless specified",
        legacy_core=dict(source="r1_local/inference.json", banks=2, peak_beats_per_clock=2,
                         summary=summary, short_opcodes=ops,
                         bank_minus_fixed_tile_proxy=summary["short"]["bank"] - aggregate("fixed_bank_proxy")),
        hbm32_atg=dict(source="r1_hbm32/atg.txt", banks=2, opcode_trace=False, **replay),
        hypothetical_16_bank=dict(
            tile_source="r1_parallel.json", banks=16, lanes_per_bank=32, readers=32,
            assumptions=["Serial commands, short core nonbank cycles held fixed",
                         "One column per bank per clock, independent 32-byte readers",
                         "Issue floor ignores startup, stalls and drain",
                         "Speedup bounds include serialized output writes after issue"],
            matrices=proj, weight_transfer_floor=traffic, busiest_reader_floor=busiest,
            packed_issue_floor=sum(r["rows"] * r["depth"] * r["calls"] for r in proj.values()) // 512,
            waves=aggregate("waves512"), issue_floor=floor, ordered_bank_floor=ordered,
            nonbank=serial, encoding=aggregate("encode"),
            projection_overhead_except_encoding=summary["short"]["projection_overhead"] - aggregate("encode"),
            serial_floor_by_opcode=by_op, unallocated_matrix_extra_rom=matrix_slack,
            issue_only_serial_floor=serial + floor, serial_floor=serial + ordered,
            drain_scenario=serial + aggregate("drain_scenario"),
            optimistic_sensitivity=dict(
                omitted_opcodes=omitted,
                omitted_extra_rom=extra_rom, nonbank=optimistic, cycles=optimistic + ordered,
                vs_hbm32=round(replay["cycles"] / (optimistic + ordered), 6)),
            vs_hbm32_ceiling=round(replay["cycles"] / (serial + ordered), 6),
            vs_hbm32_instant_bank=round(replay["cycles"] / serial, 6),
            speedup_bounds=bounds(ops, serial, ordered, replay["cycles"])))


def render():
    return json.dumps(build(), indent=2) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved profile")
    if parser.parse_args().check:
        if render() != OUTPUT.read_text():
            raise SystemExit("stale r1_profile.json")
    else:
        print(render(), end="")
