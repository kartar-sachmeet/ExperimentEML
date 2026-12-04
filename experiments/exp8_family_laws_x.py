"""Discover finite sum/product laws with free variable ``x`` and classify novelty.

Runs ``eml.family_laws.search_with_x`` up to ``--max-body`` / ``--max-closed``,
verifies every hit at 50 digits across multiple ``x`` and ``n`` values, and
tags each with ``eml.novelty.classify_family_law`` (telescoping vs
hypergeometric/Gosper vs non-hypergeometric).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import family_laws as FL, novelty          # noqa: E402

HERE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-body", type=int, default=3)
    ap.add_argument("--max-closed", type=int, default=4)
    ap.add_argument("--cap", type=int, default=4000)
    ap.add_argument("--out", default=str(HERE / "exp8_family_laws_x_summary.json"))
    args = ap.parse_args()

    t0 = time.time()
    cands = FL.search_with_x(args.max_body, args.max_closed, cap=args.cap)
    verified = []
    tags = Counter()
    for law in cands:
        if not FL.verify(law, 25, x_vals=(0.71, 1.37, 2.19)):
            continue
        cls = novelty.classify_family_law(law, x_val=1.37)
        tags[cls["classification"]] += 1
        verified.append({
            "kind": law.kind,
            "body": FL.pretty(law.body),
            "closed": FL.pretty(law.closed),
            "body_ops": FL.size(law.body),
            "closed_ops": FL.size(law.closed),
            **cls,
        })
    summary = {
        "max_body": args.max_body,
        "max_closed": args.max_closed,
        "cap": args.cap,
        "candidates": len(cands),
        "verified": len(verified),
        "classifications": dict(tags),
        "seconds": round(time.time() - t0, 2),
        "laws": verified[:100],
    }
    Path(args.out).write_text(json.dumps(summary, indent=2) + "\n")
    print(f"family_laws_x: {len(cands)} candidates -> {len(verified)} verified "
          f"({dict(tags)}) in {summary['seconds']}s")


if __name__ == "__main__":
    main()
