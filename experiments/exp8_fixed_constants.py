"""Exp 8: is the omega constant (a fixed point) an EML number of small size?

Omega = W(1) = 0.5671432904... solves t = exp(-t): it is the fixed point of a
two-node EML map.  As a *function*, the fixed-point operator leaves EML
(Lambert W is not elementary: Bronstein, Corless, Davenport & Jeffrey 2008).
Whether the single *number* Omega equals some EML tree is not known to us.
This measures it: the exhaustive branch-exact constant library through
``--n`` internals plus the Exp 7 meet-in-the-middle step (every tree of size
<= n + 2), reusing ``exp7_constants`` unchanged.

Targets: Omega; controls ln 2 (known 12) and the golden ratio (algebraic,
hence some EML tree, size unknown); and three classic "is it closed form?"
constants, Euler's gamma, zeta(3) and Catalan's G.

A miss is a lower bound ("no EML tree with <= n + 2 internal nodes"),
valid modulo branch-ambiguous entries, which are reported.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import mpmath as mp
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml.constlib import ConstLibrary                 # noqa: E402
from eml.exact_eval import log_rows                   # noqa: E402
from eml.spine import Table                           # noqa: E402
from eml.tree import depth, pretty                    # noqa: E402
from experiments.exp7_constants import mitm           # noqa: E402

TARGETS = {
    "omega": lambda: mp.lambertw(1).real,
    "ln2 (control)": lambda: mp.log(2),
    "golden ratio": lambda: (1 + mp.sqrt(5)) / 2,
    "euler gamma": lambda: mp.euler,
    "zeta(3)": lambda: mp.zeta(3),
    "catalan G": lambda: mp.catalan,
}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--n", type=int, default=17)
    p.add_argument("--out", default=str(Path(__file__).parent / "exp8_fixed_constants_summary.json"))
    args = p.parse_args()
    t0 = time.monotonic()
    lib = ConstLibrary.build(args.n, verbose=True)
    print(f"{len(lib):,} distinct constants through {args.n} internals", flush=True)
    with np.errstate(all="ignore"):
        cost = lib.internals.astype(np.int64)
        G, g_index, _ = log_rows(lib.vals, lib.k)
        tables = {"log": Table(G[:, None], cost[g_index], cap=512, tol=1e-10, max_abs=np.inf),
                  "val": Table(lib.vals[:, None], cost, cap=512, tol=1e-10, rel=True,
                               max_abs=np.inf),
                  "index": {"val": g_index, "exp": np.arange(len(lib))}}
    out = {}
    for name, fn in TARGETS.items():
        with mp.workdps(50):
            value = mp.nstr(fn(), 20)
        sc = lib.scan(fn)
        rec = {"value": value, "exhaustive_through": args.n, "ambiguous_at": sc["ambiguous_at"]}
        if sc["min"] is not None:
            tree = lib.tree(sc["min"][1])
            rec.update(min_internals=sc["min"][0], depth=depth(tree), tree=pretty(tree))
        else:
            found, amb = mitm(lib, tables, fn)
            rec["mitm"] = found
            rec["window_overflows"] = tables["log"].overflows + tables["val"].overflows
            amb_at = min(x for x in (sc["ambiguous_at"], amb) if x) if (sc["ambiguous_at"] or amb) else None
            rec["ambiguous_at"] = amb_at
            if found and found[0]["internals"] <= args.n + 2:
                rec["min_internals"] = found[0]["internals"]
                rec["tree"] = found[0]["tree"]
            else:
                rec["lower_bound"] = min(args.n + 3, amb_at) if amb_at else args.n + 3
        out[name] = rec
        print(f"{name:14} {value:>24}  "
              + (f"FOUND at {rec['min_internals']}: {rec.get('tree', '')[:80]}"
                 if "min_internals" in rec else
                 f"no tree with <= {rec['lower_bound'] - 1} internals"
                 f" (branch-ambiguous from {rec['ambiguous_at']})"), flush=True)
    summary = {"exhaustive_through": args.n, "mitm_through": args.n + 2,
               "constants": out, "seconds": round(time.monotonic() - t0)}
    Path(args.out).write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
