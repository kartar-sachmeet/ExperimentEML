"""Cross-reference fixed-point limits of small rational trees against known constants.

Enumerates attracting fixed points ``fix F`` up to ``--max-size`` internals
(``eml.rational``), refines at 50 digits, matches against ``eml.rootfind.constants_table``,
and confirms matches at 300 digits (``rational.confirm``). Also records the smallest
unmatched attracting constants as novel fixed-point constant candidates.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import rational as R, rootfind as RF      # noqa: E402
from eml.tree import pretty                        # noqa: E402

HERE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-size", type=int, default=6)
    ap.add_argument("--limit-samples", type=int, default=300)
    ap.add_argument("--out", default=str(HERE / "exp8_constant_discovery_summary.json"))
    args = ap.parse_args()

    t0 = time.time()
    table = RF.constants_table()
    names = list(table.keys())
    with mp.workdps(30):
        target_vals = [table[nm]() for nm in names]
    rows, stats, near = R.sweep(args.max_size, targets=target_vals)
    matches = []
    seen_match = set()
    for t_idx, hit_rows in near.items():
        cname = names[t_idx]
        for sr in hit_rows:
            F = sr.tree()
            key = (cname, pretty(F))
            if key in seen_match:
                continue
            ref = R.refine(F, complex(target_vals[t_idx]))
            if ref["status"] == "ok" and R.confirm(F, ref["value"], table[cname]):
                seen_match.add(key)
                matches.append({
                    "constant": cname,
                    "size": sr.size,
                    "expr": pretty(F),
                    "value_50d": mp.nstr(ref["value"], 30),
                    "deriv": round(ref["deriv"], 6),
                })
                break

    unmatched = []
    for sr in rows:
        if not sr.robust:
            continue
        if RF.identify_constant(sr.value, tol=1e-9) is not None:
            continue
        if len(unmatched) >= args.limit_samples:
            break
        F = sr.tree()
        ref = R.refine(F, complex(sr.value))
        if ref["status"] == "ok":
            unmatched.append({
                "size": sr.size,
                "expr": pretty(F),
                "value_50d": mp.nstr(ref["value"], 30),
                "deriv": round(ref["deriv"], 6),
            })
    summary = {
        "max_size": args.max_size,
        "stats": stats,
        "matched_constants": matches,
        "unmatched_refined_sample": unmatched[:50],
        "seconds": round(time.time() - t0, 2),
    }
    Path(args.out).write_text(json.dumps(summary, indent=2) + "\n")
    print(f"constant_discovery (<= {args.max_size}): {len(matches)} 300-digit matches, "
          f"{len(unmatched)} unmatched refined constants ({summary['seconds']}s)")
    for m in matches[:15]:
        print(f"  MATCH [{m['constant']}] size={m['size']} |F'|={m['deriv']}: {m['expr']}")


if __name__ == "__main__":
    main()
