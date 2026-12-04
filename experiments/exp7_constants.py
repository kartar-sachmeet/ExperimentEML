"""Exp 7: exact minimal sizes of EML constants (leaf 1 only).

Enumerates every distinct constant value through ``--n`` internal nodes
(``eml.constlib``) and reports, per named constant, the smallest tree whose
value equals it at 50 digits.  Absence means every tree for that constant has
more than ``--n`` internals, among trees whose intermediates stay below 1e10
in modulus with exp arguments in [-460, 700].

Since Exp 8 Gate 0 the library and the 50-digit check settle the branch of
``Log`` on the negative real axis exactly (``eml.exact_eval``).  A tree whose
value cannot be settled is *ambiguous*: it can neither prove a minimum nor be
excluded, so a lower bound stops at the smallest ambiguous candidate.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import mpmath as mp
import numpy as np

from eml.constlib import ConstLibrary
from eml.exact_eval import exp_exact, log_rows
from eml.spine import Table
from eml.strict_verify import _eval, _Reject
from eml.tree import EML, depth, internal_count, one, pretty

CONSTANTS = {
    "e": lambda: mp.e, "e^e": lambda: mp.exp(mp.e), "e-1": lambda: mp.e - 1,
    "0": lambda: mp.mpf(0), "-1": lambda: mp.mpf(-1), "2": lambda: mp.mpf(2),
    "1/e": lambda: 1 / mp.e, "e^2": lambda: mp.e ** 2, "-i*pi": lambda: -1j * mp.pi,
    "ln 2": lambda: mp.log(2), "-ln 2": lambda: -mp.log(2), "-2": lambda: mp.mpf(-2),
    "3": lambda: mp.mpf(3), "1/2": lambda: mp.mpf(1) / 2, "-1/2": lambda: -mp.mpf(1) / 2,
    "sqrt e": lambda: mp.sqrt(mp.e), "4": lambda: mp.mpf(4), "1/3": lambda: mp.mpf(1) / 3,
    "sqrt 2": lambda: mp.sqrt(2), "i": lambda: mp.mpc(0, 1), "-i": lambda: mp.mpc(0, -1),
    "pi": lambda: mp.pi, "i*pi": lambda: mp.mpc(0, 1) * mp.pi,
}


def _pairs(lib: ConstLibrary, tables: dict, t: complex, mode: str):
    """(cost, a, b) with eml(A, B) = t (mode 'val') or exp(eml(A, B)) = t."""
    with np.errstate(all="ignore"):
        ea = exp_exact(lib.vals, lib.k)[0]
        if mode == "val":
            q, table = ea - t, tables["log"]         # Log B = exp(A) - t
        else:                                         # B = exp(exp A) / t
            q = np.where(np.abs(ea.real) < 700, np.exp(ea), np.nan) / t
            table = tables["val"]
        # |Log B| < 30 and |B| < 1e10 for every entry: larger queries cannot match.
        ok = np.isfinite(q) & (lib.vals.real < 700) & (np.abs(q) < (30 if mode == "val" else 1e10))
    a_rows = np.nonzero(ok)[0]
    qi, b, cb = table.lookup(q[a_rows][:, None])
    a = a_rows[qi]
    b = tables["index"][mode][b]
    return lib.internals[a].astype(np.int64) + cb + 1, a, b


def mitm(lib: ConstLibrary, tables: dict, fn, max_report: int = 3):
    """Verified constant trees for the target, cheapest first, from

    * eml(A, B) with A, B in the library: every tree of size <= n + 1;
    * eml(1, C) and eml(C, 1) with C = eml(A, B): with the above, every tree
      of size <= n + 2.
    """
    with mp.workdps(50):
        want = mp.mpc(fn())
    t = complex(want)
    shapes = [("root", *_pairs(lib, tables, t, "val"))]
    u = np.e - t                                      # t = eml(1, C): Log C = e - t
    if -np.pi < u.imag <= np.pi:
        shapes.append(("one-left", *_pairs(lib, tables, complex(np.exp(u)), "val")))
    shapes.append(("one-right", *_pairs(lib, tables, t, "exp")))   # t = eml(C, 1)
    cand = []
    for shape, cost, a, b in shapes:
        extra = 0 if shape == "root" else 1
        for k in np.argsort(cost, kind="stable")[:3000]:
            cand.append((int(cost[k]) + extra, shape, int(a[k]), int(b[k])))
    cand.sort()
    found, tried, ambiguous = [], set(), None
    for _, shape, ai, bi in cand:
        if (shape, ai, bi) in tried:
            continue
        tried.add((shape, ai, bi))
        tree = EML(lib.tree(ai), lib.tree(bi))
        if shape == "one-left":
            tree = EML(one(), tree)
        elif shape == "one-right":
            tree = EML(tree, one())
        try:
            with mp.workdps(50):
                got = _eval(tree, {})
                exact = abs(got - want) <= mp.mpf("1e-30") * (1 + abs(want))
        except _Reject as exc:
            if str(exc).startswith("cut-ambiguous") and ambiguous is None:
                ambiguous = internal_count(tree)      # cannot be excluded
            continue
        if exact:
            found.append({"internals": internal_count(tree), "K": 2 * internal_count(tree) + 1,
                          "depth": depth(tree), "tree": pretty(tree)})
            if len(found) >= max_report:
                break
    return found, ambiguous


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--n", type=int, default=17)
    p.add_argument("--out", default=str(Path(__file__).parent / "exp7_constants_summary.json"))
    p.add_argument("--mitm", action="store_true",
                   help="one-level MITM for constants missing from the library")
    args = p.parse_args()
    t0 = time.monotonic()
    lib = ConstLibrary.build(args.n, verbose=True)
    print(f"{len(lib)} distinct constants through {args.n} internals "
          f"({time.monotonic() - t0:.0f}s)\n")
    out = {}
    print(f"{int(lib.amb.sum())} ambiguous entries (branch unresolved)\n")
    for name, fn in CONSTANTS.items():
        sc = lib.scan(fn)
        r, amb = sc["min"], sc["ambiguous_at"]
        if amb is not None and (r is None or amb < r[0]):
            print(f"{name:7} unsettled branch at {amb} internals")
        if r is None or (amb is not None and amb < r[0]):
            out[name] = {"min_internals": None,
                         "lower_bound": amb if amb is not None else args.n + 1,
                         "ambiguous_at": amb}
            if r is not None:
                out[name]["best_verified"] = r[0]
            print(f"{name:7} >= {out[name]['lower_bound']}")
            continue
        tree = lib.tree(r[1])
        out[name] = {"min_internals": r[0], "K": 2 * r[0] + 1, "depth": depth(tree),
                     "tree": pretty(tree)}
        print(f"{name:7} {r[0]:3d}   {pretty(tree)}")
    if args.mitm:
        print("\nmeet-in-the-middle for the missing constants (exhaustive to n + 2)")
        with np.errstate(all="ignore"):
            cost = lib.internals.astype(np.int64)
            # Constants are accurate to ~1e-14; a tight tolerance keeps the
            # crowded clusters (values near 1, near -log 2, ...) small.
            G, g_index, _ = log_rows(lib.vals, lib.k)
            tables = {"log": Table(G[:, None], cost[g_index], cap=512, tol=1e-10,
                                   max_abs=np.inf),
                      "val": Table(lib.vals[:, None], cost, cap=512, tol=1e-10, rel=True,
                                   max_abs=np.inf),
                      "index": {"val": g_index, "exp": np.arange(len(lib))}}
        for name, fn in CONSTANTS.items():
            if out[name]["min_internals"] is not None:
                continue
            found, ambiguous = mitm(lib, tables, fn)
            out[name]["mitm"] = found
            prior = out[name].get("ambiguous_at")
            out[name]["ambiguous_at"] = min(x for x in (prior, ambiguous) if x) if (prior or ambiguous) else None
            out[name]["window_overflows"] = tables["log"].overflows + tables["val"].overflows
            amb_at = out[name]["ambiguous_at"]
            if found and found[0]["internals"] <= args.n + 2 and not (amb_at and amb_at < found[0]["internals"]):
                out[name]["min_internals"] = found[0]["internals"]   # sizes <= n + 2 covered
                out[name].pop("lower_bound", None)
            else:
                cap = found[0]["internals"] if found and found[0]["internals"] <= args.n + 2 else args.n + 3
                out[name]["lower_bound"] = min(cap, amb_at) if amb_at else cap
            best = found[0]["internals"] if found else "-"
            print(f"{name:7} best={best}  lower bound={out[name].get('lower_bound', best)}"
                  f"  overflows(cumulative)={out[name]['window_overflows']}",
                  flush=True)
    summary = {"exhaustive_through": args.n,
               "level_sizes": np.bincount(lib.internals).tolist(),
               "ambiguous_level_sizes": np.bincount(lib.internals[lib.amb],
                                                    minlength=args.n + 1).tolist(),
               "branch_exact": True, "constants": out}
    Path(args.out).write_text(json.dumps(summary, indent=2) + "\n")
    print(f"\nwrote {args.out} in {time.monotonic() - t0:.0f}s")


if __name__ == "__main__":
    main()
