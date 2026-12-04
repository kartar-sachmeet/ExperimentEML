"""Evaluation speed: nested trees + ``exact_eval`` vs ``eml.circuit`` with mpmath or Arb.

Same trees (Ramanujan partial sums, structural and compiled), best of three runs,
100 digits (353 bits for Arb).  ``exact_eval`` is the Gate 0 symbolic evaluator; it
rejects ``exp`` arguments above its overflow cap, which these trees exceed from K = 2
(structural).  Run: ``.venv/bin/python experiments/circuit_benchmark.py``.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import mpmath as mp

from eml.circuit import Circuit
from eml.exact_eval import evaluate as exact
from experiments.ramanujan_pi import Builder, compile_partial

OUT = Path(__file__).resolve().parent / "circuit_benchmark_summary.json"


def best(f, n=3):
    ts = []
    for _ in range(n):
        t = time.perf_counter()
        try:
            f()
        except Exception as e:                      # noqa: BLE001 - recorded as the result
            return type(e).__name__
        ts.append(time.perf_counter() - t)
    return round(min(ts) * 1e3, 2)


def main():
    Circuit().evaluate_ball(64)                     # load flint before timing
    b, rows = Builder(), []
    for way in ("structural", "compiler"):
        for K in (1, 2, 6, 30):
            t = b.pi(K) if way == "structural" else compile_partial(K)
            c = Circuit()
            c.from_tree(t)

            def ex():
                with mp.workdps(100):
                    exact(t)
            r = {"way": way, "K": K, "circuit_nodes": len(c),
                 "import_ms": best(lambda: Circuit().from_tree(t)),
                 "exact_eval_ms": best(ex, 1) if K <= 2 else None,
                 "circuit_mpmath_ms": best(lambda: c.evaluate(100)),
                 "circuit_arb_ms": best(lambda: c.evaluate_ball(353))}
            rows.append(r)
            print(r)
    OUT.write_text(json.dumps({"dps": 100, "arb_bits": 353, "rows": rows}, indent=1))
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
