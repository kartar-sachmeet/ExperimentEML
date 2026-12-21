"""Collect matched cold/warm bank measurements. Verification works offline."""

import hashlib
import json
import sys
from pathlib import Path

from .qwen_hbm_evidence import MODES, RESEARCH, require


def read(path):
    return json.loads(path.read_text())


def fixtures(work):
    def parse(name):
        lines = (work / name).read_text().splitlines()
        return sorted(lines)

    cold, warm = parse("cold.txt"), parse("warm.txt")
    misses = sorted(f"cache_reject {d} {i}" for d in (896, 4864) for i in range(5))
    loads = sorted(
        f"preload {i} {m} {0 if i % 7 else (896 if i < 14 else 4864)}"
        for i in range(28)
        for m in range(4)
    )
    require(warm == sorted(cold + misses + loads), "cold/warm trace mismatch")
    baseline = read(RESEARCH / "qwen_hbm.json")
    require(
        [s for s in cold if s.startswith("reject ")]
        == sorted("reject " + " ".join(map(str, r)) for r in baseline["rejections"]),
        "fault cases",
    )
    rows = [
        list(map(int, line.split()[1:])) for line in cold if line.startswith("pass ")
    ]
    require(len(cold) == 126 and len(rows) == 112, "fixture count")
    if work.name == "eml":
        require(sorted(rows) == sorted(baseline["runs"]), "legacy EML regression")
    totals = {}
    for i, mode in enumerate(MODES):
        group = sorted(r for r in rows if r[1] == i)
        ticks = 0
        for r, b in zip(group, baseline["runs"][i::4], strict=True):
            require(
                r[:3] == b[:3] and r[5] == b[5] and r[8:] == b[8:],
                "matched transactions",
            )
            ticks += r[3]
        totals[mode] = {
            "command_cycles": ticks,
            "cold": ticks + 28 + 14 * (896 + 4864),
            "warm": ticks + 28 + 2 * (896 + 4864),
        }
    return {
        "traffic": totals,
        "cache_rejections": len(misses),
        "matched_commands": len(rows),
        "cold_sha256": hashlib.sha256("\n".join(cold).encode()).hexdigest(),
    }


def verify(report):
    legacy = read(RESEARCH / "qwen_hbm.json")["inference"]
    require(report["errors"]["outputs"] == 3584, "fixture outputs")
    for name in ("eml", "mac"):
        arm = report[name]
        require(
            arm["matched_commands"] == 112 and arm["cache_rejections"] == 10,
            "fixture coverage",
        )
        cells = arm["cells"]
        require(cells.get("DSP48E2", 0) == (0 if name == "eml" else 32), "DSP count")
        require(set(arm["traffic"]) == set(MODES), "modes")
        for row in arm["traffic"].values():
            require(
                row["cold"] - row["warm"] == 12 * (896 + 4864)
                and row["warm"] == row["command_cycles"] + 28 + 2 * (896 + 4864),
                "fixture cycles",
            )
        sim = arm["inference"]
        require(sim["reuse"] and sim["arithmetic"] == name, "variant")
        for k in ("files", "checkpoint", "prompt"):
            require(sim[k] == legacy[k], k)
        for i, (s, old, ref) in enumerate(
            zip(sim["steps"], legacy["steps"], report["mac_reference"], strict=True)
        ):
            for k in (
                "phase",
                "input_ids",
                "token_id",
                "matrices",
                "commands",
                "start_cycles",
                "compared_rows",
                "dot_terms",
                "beats",
                "weight_bytes",
                "starved_cycles",
            ):
                require(s[k] == old[k], k)
            oracle = old if name == "eml" else ref
            for k in (
                "phase",
                "token_id",
                "layer_sha256",
                "logits_sha256",
                "compared_rows",
            ):
                require(s[k] == oracle[k], k)
            # Single-token decode shares Q/K/V and gate/up. Prefill visits
            # four distinct positions in each projection before moving on.
            load = 896 + 24 * (4 * (6 * 896 + 4864) if i == 0 else 3 * 896 + 4864)
            require(s["load_cycles"] == load, "preload")
            require(
                s["command_cycles"]
                == old["command_cycles"] + (3 if name == "mac" else 0) * s["commands"],
                "pipeline",
            )
            require(s["cycles"] == s["command_cycles"] + load + s["commands"], "cycles")
            require(
                s["dense"]["decisions"] == s["dense"]["reference"] == [s["token_id"]],
                "decision",
            )


def collect(folder, work):
    import numpy as np
    import torch

    from .qwen_equivalence import forward, pack
    from .qwen_integer import UNIT, comparison, model_and_tokenizer

    report = {
        "errors": read(work / "errors.json"),
        "mac_reference": read(work / "mac/reference.json"),
    }
    torch.set_num_threads(2)
    model, _ = model_and_tokenizer(folder)
    for name in ("eml", "mac"):
        path = work / name
        arm = report[name] = fixtures(path)
        arm["cells"] = read(path / "area.json")
        sim = arm["inference"] = read(path / "inference.json")
        for step in sim["steps"]:
            logits = np.load(path / (step["phase"] + ".npy"))
            require(
                hashlib.sha256(logits.tobytes()).hexdigest() == step["logits_sha256"],
                "saved logits",
            )
            with torch.inference_mode():
                dense, _ = forward(model, pack([step["input_ids"]]))
                step["dense"] = comparison(
                    dense, torch.from_numpy(logits).double() / UNIT
                )
    verify(report)
    return report


if __name__ == "__main__":
    print(json.dumps(collect(*map(Path, sys.argv[1:])), indent=2))
