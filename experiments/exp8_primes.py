"""Exp 8: a Lean-certified prime detector as a family of EML trees.

``primeT n`` (``eml/primes.py``, ``lean/EML/Primes.lean``) counts the divisors
of ``n`` in ``[2, n)``; Lean proves ``primeT n = 0 <-> Nat.Prime n``.  This
script measures what the certificate does not say: how large the trees are,
and whether a finite-precision evaluator reproduces the certified values.

1. For n = 2..--max, builds ``primeT n``, records formula and DAG sizes, and
   evaluates it at 15 and 40 digits.  A value is read as ``round(Re v)``; the
   run reports every n where that differs from the true count.
2. Negative control: the on-cut variant ``floor(n/d) - floor((n-1)/d)`` (also
   exact in real arithmetic) evaluated the same way, for n = 2..--control.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import family, ladder, primes                   # noqa: E402

HERE = Path(__file__).parent
DPS = (15, 40)


def divisor_count(n: int) -> int:
    return sum(1 for d in range(2, n) if n % d == 0)


def on_cut_t(n: int):
    out = family.nat(0)
    for d in range(2, n):
        out = ladder.add_total(out, ladder.sub_total(primes.floor_quot_t(n, d),
                                                     primes.floor_quot_t(n - 1, d)))
    return out


def read(t, dps: int) -> tuple[int, float]:
    v = mp.mpc(family.eml_value(t, dps=dps))
    k = int(mp.nint(v.real))
    return k, float(abs(v - k))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--max", type=int, default=300)
    p.add_argument("--control", type=int, default=60)
    args = p.parse_args()
    t0 = time.monotonic()

    rows, wrong = [], {d: [] for d in DPS}
    for n in range(2, args.max + 1):
        t, want = primes.prime_t(n), divisor_count(n)
        row = {"n": n, "prime": want == 0, "count": want, **family.sizes(t)}
        for dps in DPS:
            s = time.monotonic()
            k, err = read(t, dps)
            row[f"err_{dps}"] = err
            row[f"sec_{dps}"] = round(time.monotonic() - s, 4)
            if k != want:
                wrong[dps].append(n)
        rows.append(row)
        if n % 50 == 0 or n <= 5:
            print(f"n={n:4}  count={want:3}  internals={row['internals']:>9}  dag={row['dag']:>6}  "
                  f"err15={row['err_15']:.1e}  err40={row['err_40']:.1e}", flush=True)

    control = {d: [] for d in DPS}
    for n in range(2, args.control + 1):
        t, want = on_cut_t(n), divisor_count(n)
        for dps in DPS:
            if read(t, dps)[0] != want:
                control[dps].append(n)

    last = rows[-1]
    summary = {
        "statement": "primeT n = #{d in [2,n) : d | n}; Lean: primeT_eq_zero_iff (n >= 2)",
        "lean": {"module": "EML.Primes", "theorems": ["primeT_spec", "primeT_eq_zero_iff"],
                 "axioms": ["propext", "Classical.choice", "Quot.sound"],
                 "rfl_bound": ["dvdT 4 2", "primeT 3"]},
        "range": [2, args.max],
        "misclassified": {str(d): wrong[d] for d in DPS},
        "max_err": {str(d): max(r[f"err_{d}"] for r in rows) for d in DPS},
        "largest": {k: last[k] for k in ("n", "internals", "dag")},
        "growth": {"internals_over_n2": last["internals"] / last["n"] ** 2,
                   "dag_over_n": last["dag"] / last["n"]},
        "on_cut_control": {"range": [2, args.control],
                           "misclassified": {str(d): control[d] for d in DPS}},
        "wall_seconds": round(time.monotonic() - t0, 1),
        "rows": rows,
    }
    print(f"misclassified (odd-numerator): {summary['misclassified']}")
    print(f"max |v - count|: {summary['max_err']}")
    for d in DPS:
        print(f"on-cut control at {d} digits: {len(control[d])}/{args.control - 1} wrong")
    print(f"largest: {summary['largest']}  growth: {summary['growth']}")
    (HERE / "exp8_primes_summary.json").write_text(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
