"""Exp 7 lower bounds: exhaustive single-variable search to ``N + 2`` internals.

1. ``FuncLibrary.build(N)``: every x-function signature (at wide probes) with
   its cheapest tree, up to N internals.  A target present at size m has
   probe-minimal size m.
2. One-level meet-in-the-middle at the root over that library: every tree
   ``eml(A, B)`` with both children <= N, which includes every tree of size
   N + 1 and every size-(N + 2) tree whose children are both non-leaves.
3. Leaf sibling + meet-in-the-middle: ``eml(s, C)`` / ``eml(C, s)`` with ``s``
   a leaf and ``C = eml(A, B)`` of size N + 1, which completes size N + 2.

If none of these produce a tree whose signature matches, every tree computing
the target (on any domain containing the probes) has >= N + 3 internals.
Every match is then checked at 50 digits (``strict_verify``), graded for
branch cuts, and reported; a match that fails the 50-digit gate is a probe
coincidence and does not count.

Since Exp 8 Gate 0 the library and the 50-digit gate settle the branch of
``Log`` on the negative real axis exactly (``eml.exact_eval``).  A matching
tree whose branch cannot be settled ("cut-ambiguous") is neither a proof nor
a coincidence: the lower bound stops at the smallest one (``ambiguous_at``).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import mpmath as mp
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp7_spine_search import CUTS  # noqa: E402

from eml.domain import classify
from eml.exact_eval import exp_exact, log_rows
from eml.funclib import FuncLibrary, target_signature
from eml.spine import STRIP_EPS, Table, cuts_are_targets, dense_ok, real_line_ok
from eml.strict_verify import strict_verify
from eml.tree import EML, internal_count, one, pretty, var

TARGETS = {
    "x_minus_1": lambda x: x - 1,
    "x_plus_1": lambda x: x + 1,
    "neg_x": lambda x: -x,
    "inv_x": lambda x: 1 / x,
    "x_squared": lambda x: x * x,
    "exp_neg_x": lambda x: mp.exp(-x),
    "two_x": lambda x: 2 * x,
    "half_x": lambda x: x / 2,
    "x_minus_2": lambda x: x - 2,
    "x_plus_2": lambda x: x + 2,
    "exp_x_plus_1": lambda x: mp.exp(x) + 1,
    "neg_ln_x": lambda x: -mp.log(x),
    "ln_x": lambda x: mp.log(x),
    "sqrt_x": lambda x: mp.sqrt(x),
    "ln_x_plus_1": lambda x: mp.log(x + 1),
    "x_cubed": lambda x: x ** 3,
    "x_pow_x": lambda x: mp.exp(x * mp.log(x)),
    "sinh_x": lambda x: mp.sinh(x),
    "cosh_x": lambda x: mp.cosh(x),
}

QUERY_CHUNK = 1_000_000


def grade(tree, fn2, cuts) -> dict:
    res = strict_verify(tree, fn2)
    if not res.ok:
        return {"verified": False, "reason": res.reason}
    dom = classify(tree)
    g = ("global" if dom.is_global else
         "principal" if cuts_are_targets(tree, dom, cuts) and dense_ok(tree, fn2) else
         "cut-limited")
    return {"verified": True, "grade": g, "domain": dom.describe(),
            "real_line": real_line_ok(tree, fn2)}


class Mitm:
    """eml(A, B) = target over a FuncLibrary, every A against every B."""

    def __init__(self, lib: FuncLibrary):
        self.lib = lib
        cost = lib.internals.astype(np.int64)
        with np.errstate(all="ignore"):
            # max_abs=inf: the library already bounds values (1e10); the
            # spine default (1e8) would silently drop rows.
            G, self.log_index, _ = log_rows(lib.vals, lib.k)
            self.log_table = Table(G, cost[self.log_index], cap=4096, max_abs=np.inf)
        self.val_table = Table(lib.vals, cost, cap=4096, max_abs=np.inf)
        ok = ((lib.vals.real > -460) & (lib.vals.real < 700)).all(1)
        self.rows_a = np.nonzero(ok)[0]

    def pairs(self, target: np.ndarray, mode: str, max_cost: int):
        """(cost, a, b) with eml(A,B) = target (mode 'val') or exp(eml(A,B)) =
        target (mode 'exp'), cost <= max_cost."""
        out = []
        lib = self.lib
        for lo in range(0, len(self.rows_a), QUERY_CHUNK):
            a = self.rows_a[lo:lo + QUERY_CHUNK]
            budget = max_cost - 1 - lib.internals[a].astype(np.int64)
            a = a[budget >= 0]
            with np.errstate(all="ignore"):
                eA = exp_exact(lib.vals[a], lib.k[a])[0]
                if mode == "val":
                    qi, b, cb = self.log_table.lookup(eA - target[None, :])
                    b = self.log_index[b]
                else:
                    ee = np.where(np.abs(eA.real) < 700, np.exp(eA), np.nan)
                    qi, b, cb = self.val_table.lookup(ee / target[None, :])
            cost = lib.internals[a[qi]].astype(np.int64) + cb + 1
            keep = cost <= max_cost
            out.append((cost[keep], a[qi][keep], b[keep]))
        cost, a, b = (np.concatenate(x) for x in zip(*out))
        order = np.argsort(cost, kind="stable")
        return cost[order], a[order], b[order]


def analyse(lib: FuncLibrary, mitm: Mitm, name: str, fn, max_report: int = 4) -> dict:
    N = len(lib.level_sizes) - 1
    fn2 = lambda x, y: fn(x)
    cuts = CUTS.get(name, ())
    T = target_signature(fn, lib.probes)
    found = []
    overflow0 = mitm.log_table.overflows + mitm.val_table.overflows

    def consider(tree, how):
        g = grade(tree, fn2, cuts)
        found.append({"internals": internal_count(tree), "how": how,
                      "tree": pretty(tree), **g})

    # 1. exhaustive library
    i = lib.find(T)
    if i is not None:
        consider(lib.tree(i), "library")
    j = lib.find_ambiguous(T)
    if j is not None:
        consider(lib.tree(j), "library-ambiguous")
    # 2. root meet-in-the-middle (sizes up to N + 2 with non-leaf children)
    cost, a, b = mitm.pairs(T, "val", N + 2)
    for k in range(min(len(cost), 50)):
        consider(EML(lib.tree(int(a[k])), lib.tree(int(b[k]))), "root-mitm")
    # 3. leaf sibling + meet-in-the-middle for C of size N + 1
    for s_tree, s_val in ((one(), np.ones(len(T), complex)), (var("x"), lib.probes)):
        with np.errstate(all="ignore"):
            U = np.exp(s_val) - T                      # T = eml(s, C): Log C = U
        if ((U.imag > -np.pi + STRIP_EPS) & (U.imag <= np.pi + STRIP_EPS)).all():
            cost, a, b = mitm.pairs(np.exp(U), "val", N + 1)
            for k in range(min(len(cost), 20)):
                consider(EML(s_tree, EML(lib.tree(int(a[k])), lib.tree(int(b[k])))), "leaf-R")
        with np.errstate(all="ignore"):
            W = T + np.log(s_val)                      # T = eml(C, s): exp(C) = W
        cost, a, b = mitm.pairs(W, "exp", N + 1)
        for k in range(min(len(cost), 20)):
            consider(EML(EML(lib.tree(int(a[k])), lib.tree(int(b[k]))), s_tree), "leaf-L")

    ok = sorted((f for f in found if f["verified"]), key=lambda f: f["internals"])
    E = N + 2                       # every tree up to this size was examined
    amb = [f["internals"] for f in found
           if not f["verified"] and f["reason"].startswith("cut-ambiguous")]
    ambiguous_at = min(amb) if amb else None
    any_min = ok[0]["internals"] if ok and ok[0]["internals"] <= E else None
    exact = [f for f in ok if f["grade"] in ("global", "principal")]
    exact_min = exact[0]["internals"] if exact and exact[0]["internals"] <= E else None
    return {
        "exhaustive_through": E,
        # Minimal size of any tree matching the target at the wide probes and
        # at the 50-digit held-out points (strip-limited look-alikes fail the
        # wide probes); None means >= E + 1.
        "min_internals_wide": any_min,
        "min_internals_exact": exact_min,
        # One representative per signature is kept, so an exact tree that
        # shares its wide-probe signature with a cheaper cut-limited one would
        # be hidden; flag when that situation can arise.
        "exact_min_hidden_possible": any_min is not None and (exact_min is None or any_min < exact_min),
        "best_exact": exact[0] if exact else None,
        "verified_matches": ok[:max_report],
        "probe_coincidences": sum(not f["verified"] for f in found) - len(amb),
        # Smallest matching tree whose branch on the negative real axis could
        # not be settled; no lower bound can pass it.
        "ambiguous_at": ambiguous_at,
        "lower_bound": min(x for x in (E + 1, ambiguous_at, any_min) if x is not None),
        # Lookups whose tolerance window exceeded the candidate cap; the
        # exhaustiveness claim holds only when this is 0.
        "window_overflows": mitm.log_table.overflows + mitm.val_table.overflows - overflow0,
    }


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--n", type=int, default=10, help="exhaustive library size")
    p.add_argument("--targets", nargs="+", choices=TARGETS, default=list(TARGETS))
    p.add_argument("--out", default=str(Path(__file__).parent / "exp7_bounds_summary.json"))
    args = p.parse_args()
    t0 = time.monotonic()
    lib = FuncLibrary.build(args.n, verbose=True)
    print(f"library: {len(lib)} x-function classes through {args.n} internals "
          f"({time.monotonic() - t0:.0f}s)", flush=True)
    mitm = Mitm(lib)
    print(f"tables ready ({time.monotonic() - t0:.0f}s)", flush=True)
    summary = {"library_level_sizes": lib.level_sizes,
               "library_ambiguous_sizes": np.bincount(lib.internals[lib.amb],
                                                      minlength=args.n + 1).tolist(),
               "branch_exact": True,
               "probes": [str(z) for z in lib.probes], "targets": {}}
    for name in args.targets:
        t1 = time.monotonic()
        r = analyse(lib, mitm, name, TARGETS[name])
        summary["targets"][name] = r
        be = r["best_exact"]
        lb = ">=" + str(r["exhaustive_through"] + 1)
        print(f"{name:13} wide-probe min={r['min_internals_wide'] or lb:>5}"
              f"  exact min={r['min_internals_exact'] or lb:>5}"
              f"  ({be['grade'] if be else '-'})  coincidences={r['probe_coincidences']}"
              f"  overflows={r['window_overflows']}  ambiguous_at={r['ambiguous_at']}"
              f"  {time.monotonic() - t1:5.1f}s", flush=True)
        Path(args.out).write_text(json.dumps(summary, indent=2) + "\n")
    print(f"wrote {args.out} in {time.monotonic() - t0:.0f}s")


if __name__ == "__main__":
    main()
