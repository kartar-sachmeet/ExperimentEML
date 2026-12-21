"""Collect and check local RTL evidence without requiring a checkpoint for review."""

import hashlib
import json
import re
import sys
from pathlib import Path

RESEARCH = Path(__file__).resolve().parents[2] / "docs/research"
COLUMNS = [
    "sample",
    "mode",
    "depth",
    "ticks",
    "first_issue",
    "issues",
    "starved",
    "blocked",
    "rows",
    "beats",
    "bursts",
    "reordered",
    "max_pending",
]
MODES = ["ideal", "jitter", "slow_second_port", "blocked_sink"]


def require(ok, label):
    if not ok:
        raise ValueError(label)


def summarize(rows):
    result = []
    for d in (896, 4864):
        for m, mode in enumerate(MODES):
            records = [r for r in rows if r["depth"] == d and r["mode"] == m]
            ticks = sum(r["ticks"] for r in records)
            count = len(records)
            require(count == 14, mode)
            total = ticks + (d + 1) * count
            terms = count * 128 * d
            result.append(
                {
                    "depth": d,
                    "mode": mode,
                    "cycles": ticks,
                    "cycles_with_load": total,
                    "terms_per_cycle": terms / ticks,
                    "terms_per_cycle_with_load": terms / total,
                    "bytes_per_cycle": sum(r["beats"] * 32 for r in records) / ticks,
                }
            )
    return result


def verify(report):
    rows = [dict(zip(COLUMNS, values, strict=True)) for values in report["runs"]]
    require(report["columns"] == COLUMNS, "columns")
    require(
        [(r["sample"], r["mode"]) for r in rows]
        == [(i, j) for i in range(28) for j in range(4)],
        "coverage",
    )
    for r in rows:
        d = r["depth"]
        require(d == (896 if r["sample"] < 14 else 4864), "depth")
        require(r["rows"] == 128 and r["issues"] == 4 * d, "outputs")
        require(
            r["beats"] == 8 * (2 + 7 * d // 8) and r["bursts"] * 16 >= r["beats"],
            "reads",
        )
        require(0 < r["max_pending"] <= 8 and 0 < r["first_issue"] < r["ticks"], "AXI")
        require((r["mode"] == 3) == (r["blocked"] > 0), "drain")
        require((r["mode"] in (1, 2)) == (r["reordered"] > 0), "out of order")
        require(r["ticks"] >= r["issues"] and r["ticks"] >= r["beats"] // 2, "rate")
    require(report["summary"] == summarize(rows), "summary")
    expected = []
    for d in (896, 4864):
        for mode in range(4, 11):
            invalid = 6 <= mode <= 8
            expected.append(
                [mode, d, 0 if invalid else 128, 0 if invalid else 8 * (2 + 7 * d // 8)]
            )
    require(report["rejections"] == expected, "fault drainage")
    require(report["interpolation_cases"] == 524288, "ROM")
    require(
        report["paths"]["carry_save"][-1] < report["paths"]["baseline"][-1],
        "logic depth",
    )
    cells = report["cells"]
    for mapped in [cells, report.get("native_cells", cells)]:
        require(mapped["URAM288"] == 8 and mapped["RAMB36E2"] == 37, "bank memories")
        require(not any("DSP" in k and v for k, v in mapped.items()), "DSP usage")
    require(
        any(key.startswith("LUT") for key in cells)
        and not any("DSP" in key and v for key, v in cells.items()),
        "synthesis",
    )
    original = json.loads((RESEARCH / "qwen_fixed.json").read_text())["rtl"]
    offline = json.loads((RESEARCH / "qwen_prepacked.json").read_text())
    inf = report["inference"]
    require(
        inf["files"] == offline["files"]
        and inf["checkpoint"] == original["checkpoint"]
        and inf["prompt"] == original["prompt"],
        "identity",
    )
    for i, (step, ref) in enumerate(zip(inf["steps"], original["steps"], strict=True)):
        for field in ("phase", "layer_sha256", "logits_sha256"):
            require(step[field] == ref[field], field)
        require(
            step["input_ids"] == ref["ids"]
            and [step["token_id"]] == ref["comparison"]["decisions"],
            "tokens",
        )
        # 24 blocks. Per input, q,k,v,o,gate,up have 7,1,1,7,38,38 commands,
        # respectively. Down has 7 wide commands. Last position only for the head.
        count = 4 if i == 0 else 1
        narrow = (7 + 1 + 1 + 7 + 38 + 38) * 24 * count + 151936 // 128
        wide = 7 * 24 * count
        require(
            step["matrices"] == 169 and step["commands"] == narrow + wide, "matrices"
        )
        load = 896 * narrow + 4864 * wide
        require(
            step["compared_rows"] == 128 * (narrow + wide)
            and step["dot_terms"] == 128 * load,
            "terms",
        )
        require(
            step["load_cycles"] == load and step["start_cycles"] == wide + narrow,
            "preload",
        )
        require(
            step["weight_bytes"]
            == step["beats"] * 32
            == load * 224 + 512 * (narrow + wide),
            "traffic",
        )
        require(
            step["cycles"] == step["command_cycles"] + load + wide + narrow,
            "total cycles",
        )
        for key, field in (("ticks", "command_cycles"), ("starved", "starved_cycles")):
            by_depth = {r["depth"]: r[key] for r in rows if r["mode"] == 0}
            require(
                step[field] == by_depth[896] * narrow + by_depth[4864] * wide, field
            )


def collect(folder):
    text = (folder / "final.txt").read_bytes()
    require(text == (folder / "csa/final.txt").read_bytes(), "CSA replay")
    data = {
        "columns": COLUMNS,
        "runs": [],
        "rejections": [],
        "paths": {},
        "replay_sha256": hashlib.sha256(text).hexdigest(),
    }
    for line in text.decode().splitlines():
        kind, *values = line.split()
        data[{"pass": "runs", "reject": "rejections"}[kind]].append(
            list(map(int, values))
        )
    data["summary"] = summarize(
        [dict(zip(COLUMNS, r, strict=True)) for r in data["runs"]]
    )
    for variant, filename in [
        ("baseline", "paths.log"),
        ("carry_save", "csa-paths.log"),
    ]:
        data["paths"][variant] = [
            int(x)
            for x in re.findall(
                r"Longest topological path in hbm_bank \(length=(\d+)\)",
                (folder / filename).read_text(),
            )
        ]
        require(len(data["paths"][variant]) == 2, "path report")
    data["interpolation_cases"] = int((folder / "interp.txt").read_text().split()[0])
    if (folder / "native.json").is_file():
        data["native_cells"] = json.loads((folder / "native.json").read_text())
    data["cells"] = json.loads((folder / "area.json").read_text())
    data["inference"] = json.loads((folder / "inference.json").read_text())
    verify(data)
    return data


if __name__ == "__main__":
    print(json.dumps(collect(Path(sys.argv[1])), indent=2, allow_nan=False))
