"""Non-generated controls, with manually derived references in BENCHMARK_RESULTS."""

import json
import signal
from pathlib import Path

from benchmark import I, L, forms, gruntz, measure, s, t, timeout

u = 1 / t
controls = [
    (0, s.sin(u) / u, 1),
    (0, (s.exp(u) - 1 - u) / u**2, s.S.Half),
    (1, L / s.sqrt(t), 0),
    (1, (t + s.sin(t)) / t, 1),
    (2, u * s.sqrt(t**2 + 1), 1),
    (2, u * s.exp(t), s.oo),
    (3, s.sqrt(t**2 + t) - t, s.S.Half),
    (3, t * s.cos(u) - t, 0),
    (4, s.Pow(u, 1 / L, evaluate=False), s.exp(-1)),
    (4, s.Pow(s.exp(-t), 1 / s.sqrt(t), evaluate=False), 0),
    (5, s.Pow(t, I / L, evaluate=False), s.exp(I)),
    (5, t ** (-1 / s.sqrt(L)), 0),
    (6, (1 + u) ** t, s.E),
    (6, (1 - u) ** (t**2), 0),
]


def main():
    signal.signal(signal.SIGALRM, timeout)
    rows = []
    for i, e, answer in controls:
        row = {"form": forms[i], "expression": str(e), "expected": str(answer)}
        for name, fn in [("limit", s.limit), ("gruntz", gruntz)]:
            row[name], row[name + "_us"] = measure(fn, e, t, s.oo)
        rows.append(row)
    Path("controls.json").write_text(json.dumps(rows, indent=2) + "\n")
    print(
        [
            (name, sum(r[name] == r["expected"] for r in rows))
            for name in ("limit", "gruntz")
        ]
    )


if __name__ == "__main__":
    main()
