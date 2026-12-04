"""Exp 8 side study: rational trees for the golden ratio, sqrt 2 and pi.

``fix L(eml(x, H))`` has value ``t`` when ``H(t) = 1``, the iteration from 1
converges to ``t`` and ``t`` is attracting (``eml.rootfind``).  Candidates
``H`` come from the exhaustive one-variable library through ``--lib``
internals (direct) and from pairs ``H = eml(A, B)`` of library functions
(meet in the middle), cheapest ``fix`` first.  Each candidate must pass, in
order: the float iteration of ``fix`` from 1 lands on ``t``; the 50-digit
branch-exact refinement finds an attracting fixed point equal to ``t``; the
300-digit re-solve agrees (``rational.confirm``).

The size found is an upper bound for this shape only (the direct sweep in
``exp8_rational_trees`` is exhaustive through 9 for all shapes).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from multiprocessing import get_context
from pathlib import Path

import mpmath as mp
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import rational as R, rootfind as RF      # noqa: E402
from eml.funclib import FuncLibrary                 # noqa: E402
from eml.tree import EML, internal_count, pretty    # noqa: E402

TARGETS = {
    "golden ratio": lambda: (1 + mp.sqrt(5)) / 2,
    "sqrt 2": lambda: mp.sqrt(2),
    "pi": lambda: +mp.pi,
    "omega (control)": lambda: mp.lambertw(1).real,
    "ln 2 (control)": lambda: mp.log(2),
}

_LIB = None


def _H(c):
    kind, a, b = c
    return _LIB.tree(a) if kind == "d" else EML(_LIB.tree(a), _LIB.tree(b))


def _seed(args):
    c, t = args
    F = RF.fix_tree(_H(c))
    z = RF.seed_one_limit(F)
    return z is not None and abs(z - t) <= 1e-9 * (1 + abs(t))


def _verify(args):
    c, name = args
    F = RF.fix_tree(_H(c))
    want = TARGETS[name]
    ref = R.refine(F, complex(want()))
    if ref["status"] != "ok":
        return {"status": ref["status"]}
    with mp.workdps(60):
        if abs(ref["value"] - want()) > mp.mpf("1e-30"):
            return {"status": "impostor-50"}
    if not R.confirm(F, ref["value"], want):
        return {"status": "impostor-300"}
    return {"status": "ok", "deriv": ref["deriv"]}


def main() -> None:
    global _LIB
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--lib", type=int, default=10)
    p.add_argument("--max-fix", type=int, default=25, help="largest fix size to consider")
    p.add_argument("--batch", type=int, default=4000)
    p.add_argument("--out", default=str(Path(__file__).parent / "exp8_root_fix_summary.json"))
    args = p.parse_args()
    t0 = time.monotonic()
    _LIB = FuncLibrary.build(args.lib, verbose=True)
    print(f"{len(_LIB):,} functions through {args.lib} internals ({time.monotonic() - t0:.0f}s)", flush=True)
    summary = {"lib": args.lib, "max_fix": args.max_fix, "targets": {}}
    for name, fn in TARGETS.items():
        t1 = time.monotonic()
        with mp.workdps(30):
            t = complex(fn())
        V, ok = RF.values_at(_LIB, RF.points_for(t))
        d = RF.direct(V, ok, _LIB.internals)
        m = RF.mitm(V, ok, _LIB.internals, args.max_fix - 4)
        del V, ok
        cands = [(int(_LIB.internals[i]) + 4, ("d", int(i), -1)) for i in d]
        cands += [(int(s) + 4, ("m", int(a), int(b))) for s, a, b in m]
        cands.sort(key=lambda c: c[0])
        print(f"\n{name}: {len(d):,} direct + {len(m):,} pair candidates "
              f"(H(t) = 1 in floats, not locally trivial)", flush=True)
        rec = {"value": mp.nstr(fn(), 20), "candidates": len(cands), "rejected": {}}
        hit = None
        with get_context("fork").Pool() as pool:
            for lo in range(0, len(cands), args.batch):
                batch = cands[lo:lo + args.batch]
                seeds = pool.map(_seed, [(c, t) for _, c in batch], chunksize=16)
                rec["rejected"]["seed-1 elsewhere"] = rec["rejected"].get("seed-1 elsewhere", 0) + seeds.count(False)
                passing = [(s, c) for (s, c), okk in zip(batch, seeds) if okk]
                res = pool.map(_verify, [(c, name) for _, c in passing], chunksize=1)
                for (s, c), r in zip(passing, res):
                    if r["status"] == "ok":
                        hit = (s, c, r)
                        break
                    rec["rejected"][r["status"]] = rec["rejected"].get(r["status"], 0) + 1
                if hit:
                    break
        if hit:
            s, c, r = hit
            F = RF.fix_tree(_H(c))
            rec.update(fix_size=internal_count(F), H=pretty(_H(c)), F=pretty(F), deriv=round(r["deriv"], 6))
            print(f"  FOUND fix size {internal_count(F)}  |F'| = {r['deriv']:.4f}\n"
                  f"    H = {pretty(_H(c))}", flush=True)
        else:
            rec["fix_size"] = f"> {args.max_fix} (this shape, library {args.lib})"
            print(f"  none with fix size <= {args.max_fix} for this shape", flush=True)
        print(f"  rejected: {rec['rejected']}  ({time.monotonic() - t1:.0f}s)", flush=True)
        summary["targets"][name] = rec
    summary["seconds"] = round(time.monotonic() - t0, 1)
    Path(args.out).write_text(json.dumps(summary, indent=1))
    print(f"\nwrote {args.out} ({summary['seconds']}s)")


if __name__ == "__main__":
    main()
