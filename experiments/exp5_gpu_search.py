"""Exp 5 GPU frontier-search driver (Stage 1): per-target search with ceiling,
discovery, and rejection logs. Device-agnostic (CPU laptop / A100)."""
from __future__ import annotations

import argparse
import cmath
import json
from pathlib import Path

from eml.gpu_search import (
    DEVICE, Guards, frontier_search, load_atoms, load_oracle,
)
from eml.inverse_search import raw_sig_of_callable
from eml.registry import Registry
from eml.tree import pretty

DB = Path(__file__).parent.parent / "registry.db"
TARGETS = [
    ("x_minus_1", lambda e: e["x"] - 1),   # Gate-1 known target (depth 4)
    ("x_plus_1",  lambda e: e["x"] + 1),
    ("neg_x",     lambda e: -e["x"]),
    ("inv_x",     lambda e: 1 / e["x"]),
    ("x_squared", lambda e: e["x"] ** 2),
    ("sqrt_x",    lambda e: e["x"] ** 0.5),
    ("exp_neg_x", lambda e: cmath.exp(-e["x"])),
]


def run_one(reg, name, fn, max_depth, guards,
            lean_domain=None, lean_lake="lake") -> dict:
    atoms, oracle = load_atoms(reg), load_oracle(reg)
    target = raw_sig_of_callable(fn)
    r = frontier_search(target, atoms, oracle, max_depth, guards)
    out = {"name": name, "found": r.found, "depth": r.depth,
            "verified": r.verified, "tree": pretty(r.tree) if r.tree else None,
            "stats": r.stats, "ceiling": r.ceiling, "num_rejections": len(r.rejections),
            "rejections": r.rejections}
    if lean_domain is not None and r.found and r.verified:
        from dataclasses import asdict
        from eml.lean_verify import verify
        out["formal_proof"] = asdict(verify(r.tree, name, lean_domain, lake=lean_lake))
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--db", default=str(DB))
    p.add_argument("--target", default="x_plus_1")
    p.add_argument("--all", action="store_true")
    p.add_argument("--max-depth", type=int, default=8)
    p.add_argument("--max-frontier-rows", type=int, default=5_000_000)
    p.add_argument("--max-host-ram-mb", type=int, default=12_000)
    p.add_argument("--wall-clock-s", type=float, default=1800.0)
    p.add_argument("--out-dir", default=str(Path(__file__).parent))
    from eml.lean_verify import DOMAINS
    p.add_argument("--lean-domain", choices=DOMAINS,
                   help="Attach a Lean proof check to each numerical find")
    p.add_argument("--lean-lake", default="lake")
    args = p.parse_args()

    guards = Guards(args.max_frontier_rows, args.max_host_ram_mb, args.wall_clock_s)
    targets = TARGETS if args.all else [(n, f) for n, f in TARGETS if n == args.target]
    out_dir = Path(args.out_dir)
    print(f"device={DEVICE}")

    summaries, discoveries, rejections, ceilings = [], [], [], []
    with Registry(Path(args.db)) as reg:
        for name, fn in targets:
            o = run_one(reg, name, fn, args.max_depth, guards,
                        args.lean_domain, args.lean_lake)
            summary = {k: o[k] for k in ("name", "found", "depth", "verified", "tree", "stats")}
            if "formal_proof" in o:
                summary["formal_proof"] = o["formal_proof"]
            summaries.append(summary)
            ceilings.append({"name": name, "ceiling": o["ceiling"]})
            rejections.append({"name": name, "rejections": o["rejections"]})
            formally_accepted = (args.lean_domain is None or
                                 o.get("formal_proof", {}).get("status") == "verified")
            if o["found"] and o["verified"] and formally_accepted:
                discovery = {"name": name, "depth": o["depth"], "tree": o["tree"]}
                if "formal_proof" in o:
                    discovery["formal_proof"] = o["formal_proof"]
                discoveries.append(discovery)
            status = (f"depth {o['depth']} verified={o['verified']}"
                      if o["found"] else f"NOT FOUND (ceiling={o['ceiling']})")
            print(f"{name:12} {status}  rejections={o['num_rejections']} "
                  f"ram={o['stats']['peak_host_ram_mb']:.0f}MB t={o['stats']['wall_clock_s']:.1f}s")
            if "formal_proof" in o:
                print(f"             Lean: {o['formal_proof']['status']} ({args.lean_domain})")

    (out_dir / "exp5_gpu_summary.json").write_text(json.dumps(summaries, indent=2, default=str))
    (out_dir / "exp5_gpu_ceiling.json").write_text(json.dumps(ceilings, indent=2, default=str))
    (out_dir / "exp5_gpu_discovery_log.json").write_text(json.dumps(discoveries, indent=2))
    (out_dir / "exp5_gpu_rejections.json").write_text(json.dumps(rejections, indent=2, default=str))


if __name__ == "__main__":
    main()
