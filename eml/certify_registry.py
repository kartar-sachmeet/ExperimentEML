"""Rebuild local dashboard proof records from actual Lean checks.

The registry is read-only. A certificate may describe a construction that has
not been minted into the numerical registry, and domains remain explicit.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3

from eml.canonical import deserialize
from eml.lean_verify import TARGETS, verify
from eml.tree import EML, Leaf, depth, node_count


def log_tree(tree):
    one = Leaf(0)
    return EML(one, EML(EML(one, tree), one))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("registry.db"))
    parser.add_argument("--out-dir", type=Path, default=Path("proofs"))
    parser.add_argument("--lake", default="lake")
    args = parser.parse_args()
    with sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True) as conn:
        rows = conn.execute("SELECT token_id,name,canonical_bytes FROM tokens WHERE name IS NOT NULL ORDER BY depth,name").fetchall()
    domains = {"ln(x)": "x_positive", "ln(y)": "off_cut", "x_minus_1": "off_cut", "ln_ln_x": "x_gt_one"}
    candidates = [(deserialize(raw), name, domains.get(name, "all_complex"), str(token_id))
                  for token_id, name, raw in rows if name in TARGETS]
    x, one = Leaf(1), Leaf(0)
    double = log_tree(log_tree(x))
    candidates += [
        (log_tree(double), "ln_ln_ln_x", "x_gt_e", None),
        (EML(log_tree(EML(x, one)), one), "exp(x)", "x_real", None),
        (log_tree(EML(log_tree(EML(x, one)), one)), "x", "x_real", None),
        (double, "ln_ln_x", "all_complex", None),
        (log_tree(double), "ln_ln_ln_x", "x_gt_one", None),
    ]
    args.out_dir.mkdir(parents=True, exist_ok=True)
    counts = {}
    for tree, target, domain, token_id in candidates:
        result = verify(tree, target, domain, lake=args.lake)
        record = asdict(result)
        record.update(token_id=token_id, depth=depth(tree), node_count=node_count(tree),
                      created_at=datetime.now(timezone.utc).isoformat(), producer="eml.certify_registry")
        key = hashlib.sha256((result.tree_hex + "\0" + target + "\0" + domain).encode()).hexdigest()[:24]
        (args.out_dir / (key + ".json")).write_text(json.dumps(record, indent=2) + "\n")
        counts[result.status] = counts.get(result.status, 0) + 1
        print(f"{target:20} {domain:15} {result.status}", flush=True)
    print(json.dumps(counts), flush=True)


if __name__ == "__main__":
    main()
