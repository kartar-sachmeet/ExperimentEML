"""Check saved results and print cost/coverage on comparable output types."""

import json
from collections import Counter
from pathlib import Path
from statistics import median

rows = json.loads(Path("results.json").read_text())
controls = json.loads(Path("controls.json").read_text())
simple = {
    "zero": "0",
    "1": "1",
    "-1": "-1",
    "exp(2)": "exp(2)",
    "+inf": "oo",
    "-inf": "-oo",
    "imaginary pole": "oo*I",
}
assert len(rows) == 112 and len(controls) == 14
assert len({r["expression"] for r in rows + controls}) == 126
assert all(r["result"] == r["expected"] for r in rows)
assert list(Counter(r["form"] for r in rows + controls).values()) == [18] * 7
for key in ("ops", "us", "limit_us", "gruntz_us"):
    values = [r[key] for r in rows]
    print(
        key,
        "total",
        round(sum(values), 1),
        "median",
        median(values),
        "max",
        max(values),
    )
for engine in ("limit", "gruntz"):
    subset = [r for r in rows if r["expected"] in simple]
    misses = [r for r in subset if r[engine] != simple[r["expected"]]]
    print(
        engine,
        "literal matches",
        len(subset) - len(misses),
        "of",
        len(subset),
        "controls",
        sum(r[engine] == r["expected"] for r in controls),
    )
    print(Counter((r["expected"], r[engine]) for r in misses))
    powers = [r for r in subset if "^" in r["form"]]
    print(
        engine,
        "power matches",
        sum(r[engine] == simple[r["expected"]] for r in powers),
        "of",
        len(powers),
    )
