"""Exp 8: the Riemann hypothesis stated as a family of EML trees.

``eml/rh.py`` and ``lean/EML/RH.lean`` define, node for node, a family
``gapT n`` of EML trees with  RH  <=>  for all n >= 2, gapT n is defined and
equals 0  (via Lagarias 2002; see those files for exactly what is and is not
proved).  This script

1. builds ``gapT n`` for n = 2..``--trees`` and reports formula and DAG sizes;
2. evaluates every tree (DAG-memoised, 40 digits) and checks that its
   ``lagariasT`` subtree equals ``H_n + exp(H_n) log H_n - sigma(n)`` computed
   directly, and that ``gapT n`` is 0;
3. checks the inequality itself for 2 <= n <= ``--check`` (sieve for sigma,
   running harmonic sum at 30 digits) and records the tightest margin.

Evaluation can only refute RH (a negative L_n), never prove it; the
inequality is already known far beyond this range.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import family, rh                               # noqa: E402

HERE = Path(__file__).parent


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--trees", type=int, default=24)
    p.add_argument("--check", type=int, default=200_000)
    args = p.parse_args()
    t0 = time.monotonic()
    rows = []
    for n in range(2, args.trees + 1):
        g = rh.gap_t(n)
        L = rh.lagarias_t(n)
        sz = family.sizes(g)
        with mp.workdps(40):
            Lv, Gv, ref = family.eml_value(L), family.eml_value(g), rh.lagarias_value(n)
            ok = abs(Lv - ref) <= mp.mpf("1e-30") * (1 + abs(ref)) and abs(Gv) <= mp.mpf("1e-30")
        rows.append({"n": n, "sigma": rh.sigma(n), "L_n": mp.nstr(ref, 15),
                     "formula_size": sz["internals"], "dag_size": sz["dag"],
                     "eml_matches_reference": bool(ok), "gap_value": mp.nstr(abs(Gv), 3)})
        print(f"n={n:3}  sigma={rh.sigma(n):4}  L_n={mp.nstr(ref, 10):>14}  "
              f"tree {sz['internals']:>16,}  DAG {sz['dag']:>6,}  EML ok={ok}", flush=True)

    # The inequality itself, n <= check.
    N = args.check
    sig = [0] * (N + 1)
    for d in range(1, N + 1):
        for m in range(d, N + 1, d):
            sig[m] += d
    worst = None
    with mp.workdps(30):
        H = mp.mpf(1)
        for n in range(2, N + 1):
            H += mp.mpf(1) / n
            B = H + mp.exp(H) * mp.log(H)
            ratio = sig[n] / B
            if worst is None or ratio > worst[1]:
                worst = (n, ratio, B - sig[n])
            if sig[n] > B:
                print(f"COUNTEREXAMPLE at n = {n}")
                break
    print(f"checked 2 <= n <= {N}: L_n > 0 throughout; tightest sigma(n)/B_n = "
          f"{mp.nstr(worst[1], 12)} at n = {worst[0]}")
    summary = {"statement": "RH <=> for all n >= 2: gapT n defined and = 0 (Lagarias 2002)",
               "trees": rows, "all_trees_match": all(r["eml_matches_reference"] for r in rows),
               "checked_up_to": N, "tightest": {"n": worst[0], "sigma_over_B": mp.nstr(worst[1], 15),
                                                "L_n": mp.nstr(worst[2], 15)},
               "seconds": round(time.monotonic() - t0, 1)}
    (HERE / "exp8_rh_eml_summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
