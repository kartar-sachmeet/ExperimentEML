"""Exp 6 sweep: meet-in-the-middle over the registry, graded by domain.

Round 1 searches the registry alone.  Round 2 adds the Lean-certified compact
gadgets and every round-1 find (plus x->1, x->y substitutions) to the
in-memory library and searches again.  Nothing is minted; registry.db is
opened read-only.

Per target: cheapest verified construction, cheapest *global* construction,
domain description, wrong-branch flags, and the search's lower bound.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import mpmath as mp
import numpy as np

from eml import compact
from eml.mitm import Library, search, substitute
from eml.signature import PROBES
from eml.tree import one, var
from eml.tree import pretty

ROOT = Path(__file__).resolve().parent.parent

TARGETS = {
    "x_plus_1": lambda x, y: x + 1,
    "neg_x": lambda x, y: -x,
    "inv_x": lambda x, y: 1 / x,
    "x_squared": lambda x, y: x * x,
    "sqrt_x": lambda x, y: mp.sqrt(x),
    "exp_neg_x": lambda x, y: mp.exp(-x),
    "neg_1": lambda x, y: mp.mpc(-1),
    "two": lambda x, y: mp.mpc(2),
    "inv_e": lambda x, y: mp.exp(-1),
    "x_plus_y": lambda x, y: x + y,
    "x_times_y": lambda x, y: x * y,
    "x_minus_y": lambda x, y: x - y,
    "x_div_y": lambda x, y: x / y,
    "two_x": lambda x, y: 2 * x,
    "neg_ln_x": lambda x, y: -mp.log(x),
    "ln_x_plus_1": lambda x, y: mp.log(x + 1),
    "exp_x_plus_1": lambda x, y: mp.exp(x) + 1,
    "x_minus_2": lambda x, y: x - 2,
    "sinh_x": lambda x, y: mp.sinh(x),
    "cosh_x": lambda x, y: mp.cosh(x),
}

# Prior upper bounds in internal nodes: paper K column ((K-1)/2) and the
# repo's Lean-certified real-arithmetic recipes (function_proofs/*.json).
PRIOR = {
    "neg_x": {"paper": 8, "lean_recipe": 12},
    "x_plus_y": {"paper": 13, "lean_recipe": 17},
    "x_times_y": {"paper": 20, "lean_recipe": 2831},
    "x_minus_y": {"lean_recipe": 29},
    "inv_x": {"lean_recipe": 22},
    "x_div_y": {"lean_recipe": 52},
}


def target_sig(fn) -> np.ndarray:
    with mp.workdps(30):
        return np.array([complex(fn(mp.mpc(p["x"]), mp.mpc(p["y"]))) for p in PROBES])


def gadgets():
    x, y = var("x"), var("y")
    return [compact.mul_tree(x, y), compact.square_tree(x), compact.reciprocal_tree(x),
            compact.neg_tree(x), compact.neg_global_tree(x), compact.add_tree(x, one()),
            compact.add_global_tree(x, y), compact.neg_one_tree(), compact.neg_log_tree(x)]


def run_round(lib: Library, names, levels: int, small_max: int) -> dict:
    out = {}
    for name in names:
        fn = TARGETS[name]
        r = search(lib, target_sig(fn), fn, levels=levels, small_max=small_max,
                   want_global=True)
        best_any = r.nonglobal[0] if r.nonglobal else None
        rec = {
            "found_global": r.tree is not None,
            "global": None if r.tree is None else {
                "internals": r.internals, "K": 2 * r.internals + 1, "depth": r.depth,
                "tree": pretty(r.tree), "domain": r.domain.describe()},
            "cheapest_nonglobal": best_any,
            "exhaustive_below": r.exhaustive_below,
            "hash_hits": r.hash_hits, "float_passed": r.float_passed,
            "strict_rejected": r.strict_rejected,
            "branch_flags": r.branch_flags[:5], "num_branch_flags": len(r.branch_flags),
            "seconds": round(r.seconds, 1),
            "_tree": r.tree,
        }
        best = rec["global"]["internals"] if rec["global"] else None
        cheap = best_any["internals"] if best_any else None
        line = (f"{name:13} global={best if best is not None else '-':>3}"
                f"  any={cheap if cheap is not None else (best if best is not None else '-'):>3}"
                f"  lb={r.exhaustive_below}  flags={len(r.branch_flags)}  {r.seconds:5.0f}s")
        print(line, flush=True)
        out[name] = rec
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", default=str(ROOT / "registry.db"))
    p.add_argument("--levels", type=int, default=2)
    p.add_argument("--small-max", type=int, default=3)
    p.add_argument("--targets", nargs="+", choices=TARGETS, default=list(TARGETS))
    p.add_argument("--out", default=str(Path(__file__).parent / "exp6_mitm_summary.json"))
    args = p.parse_args()

    t0 = time.monotonic()
    lib = Library.from_registry(args.db)
    print(f"library: {len(lib)} classes, assumed complete to {lib.complete_up_to} internals")

    print("\n== round 1: registry only")
    r1 = run_round(lib, args.targets, args.levels, args.small_max)

    added = 0
    for t in gadgets() + [rec["_tree"] for rec in r1.values() if rec["_tree"] is not None]:
        for variant in (t, substitute(t, "x", one()), substitute(t, "x", var("y"))):
            added += lib.add(variant)
    print(f"\n== round 2: + {added} certified gadgets / round-1 finds / substitutions")
    r2 = run_round(lib, args.targets, args.levels, args.small_max)

    summary = {}
    for name in args.targets:
        a, b = r1[name], r2[name]
        for rec in (a, b):
            rec.pop("_tree")
        # Round 2 reuses library entries; its bound is not exhaustive.
        best = min((r for r in (a, b) if r["global"]),
                   key=lambda r: r["global"]["internals"], default=None)
        summary[name] = {"best_global": best["global"] if best else None,
                         "lower_bound_internals": a["exhaustive_below"],
                         "prior_upper_bounds": PRIOR.get(name, {}),
                         "round1": a, "round2": b}
    Path(args.out).write_text(json.dumps(summary, indent=2, default=str) + "\n")
    print(f"\nwrote {args.out} in {time.monotonic() - t0:.0f}s")


if __name__ == "__main__":
    main()
