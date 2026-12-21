"""Assemble checked evidence from a local run. Fails on missing or incomplete phases."""

import json
import sys
from pathlib import Path

from .qwen_bank import LANES, LINKS
from .qwen_equivalence import SHA


def require(cond, label):
    if not cond:
        raise ValueError(label)


def verify(data, complete=True):
    counts = {"smoke": 2, "regression": 16, "unseen": 8, "long": 1, "sequences": 28}
    for name, count in counts.items():
        run = data["integer"][name]
        require(
            run["checkpoint"] == SHA and run["mode"] == name and run["overflow"] == 0,
            name,
        )
        require(
            len(run["layer_peak"]) == 24 and run["stats"]["down"]["calls"] == 24, name
        )
        for key in (
            ["hybrid", "full", "hf"] if name == "sequences" else ["hybrid", "full"]
        ):
            c = run[key]
            require(
                c["count"] == count == len(c["decisions"])
                and c["decisions"] == c["reference"]
                and c["changed"] == 0,
                key,
            )
            require(2 * c["max_logit_error"] < c["min_margin"], name)
    require(data["cxxrtl"] == "summary records=70 checked=70 mismatches=0", "CXXRTL")
    compact = data["compact"]
    require(
        compact["weights"] == 494032768
        and compact["changed_codes"] == 0
        and compact["checkpoint"] == SHA,
        "compact",
    )
    for fmt in (14, 34):
        bank = data["banks"][str(fmt)]
        require(
            bank["checkpoint"] == SHA
            and bank["weight_bits"] == fmt
            and bank["shape"] == [128, 4864],
            "tile",
        )
        pairs = {(r["lanes"], r["bits_per_cycle"]) for r in bank["runs"]}
        require(
            pairs == {(n, b) for n in LANES for b in LINKS}
            and len(pairs) == len(bank["runs"]),
            "coverage",
        )
        for r in bank["runs"]:
            n, bits = r["lanes"], r["bits_per_cycle"]
            issued = 128 * 4864 // n
            bound = max(
                issued, (128 * (4864 * fmt + 7) + bits - 1) // bits if bits else 0
            )
            require(
                r["rows_matched"] == 128
                and r["issued"] == issued
                and bound <= r["cycles"] <= bound + 10,
                "cycles",
            )
            require(r["terms_per_cycle"] == 128 * 4864 / r["cycles"], "throughput")
    for name in ("area14", "area34", "area4x14", "area32x14", "synth"):
        cells = data[name]
        require(
            cells.get("RAMB36E2", 0) > 0
            and not any("DSP" in k and v for k, v in cells.items()),
            name,
        )
    if complete:
        cached = data["cached"]
        require(
            cached["checkpoint"] == SHA and len(cached["rows"]) == 4, "cache checkpoint"
        )
        decisions = []
        for row in cached["rows"]:
            require(row["eos"], "end of sequence")
            for score in row["decisions"]:
                require(
                    score["decisions"] == score["reference"] and score["changed"] == 0,
                    "cached decision",
                )
                decisions.extend(score["decisions"])
        require(
            decisions == data["integer"]["sequences"]["hf"]["reference"],
            "cache vs original HF",
        )
        rtl = data["rtl"]
        require(rtl["checkpoint"] == SHA and rtl["prompt"] == "2+3=", "prompt")
        for step, phase in zip(rtl["steps"], ["prefill", "decode"], strict=True):
            require(
                step["phase"] == phase
                and step["faults"] == 0
                and len(step["layer_sha256"]) == 24,
                phase,
            )
            comp = step["comparison"]
            require(
                comp["changed"] == 0 and comp["decisions"] == comp["reference"], phase
            )
            require(step["cycles"] > step["dot_terms"] > 490000000, phase)
        isolated = data["isolated_attention"]
        require(
            isolated["checkpoint"] == SHA and isolated["prompt"] == rtl["prompt"],
            "isolated run",
        )
        for a, b in zip(rtl["steps"], isolated["steps"], strict=True):
            require(b["faults"] == 0 and b["cycles"] > 0, "isolated faults")
            for key in ["ids", "phase", "token", "layer_sha256", "logits_sha256"]:
                require(a[key] == b[key], "isolated " + key)
        first, last = rtl["steps"]
        require(
            last["ids"] == first["ids"] + first["comparison"]["decisions"],
            "continuation",
        )


def collect(folder, complete=True):
    def load(name):
        return json.loads((folder / f"{name}.json").read_text())

    data = {
        name: load(name)
        for name in ("synth", "area14", "area34", "area4x14", "area32x14")
    }
    data["integer"] = {
        name: load("integer-" + name)
        for name in ("smoke", "unseen", "long", "regression", "sequences")
    }
    data["compact"] = load("qwen_compact")
    data["banks"] = {"14": load("qwen_compact_bank"), "34": load("qwen_bank_bank")}
    data["cxxrtl"] = (folder / "vectors.log").read_text().strip().splitlines()[-1]
    if complete:
        data["rtl"] = load("qwen_rtl")
        data["isolated_attention"] = load("qwen_isolated_attention")
        data["cached"] = load("qwen_cached_integer")
    verify(data, complete)
    return data


if __name__ == "__main__":
    print(json.dumps(collect(Path(sys.argv[1])), indent=2, allow_nan=False))
