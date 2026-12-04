"""Exp 8 side study: rational (self-similar) EML trees and the fractal question.

A rational tree ``fix F = F(F(F(...)))`` (``eml.rational``) is an infinite
tree with finitely many distinct subtrees; its value is ``lim F^k(1)``, a limit
of finite constant trees.  This sweeps every one-variable ``F`` over leaves
``{1, x}`` with <= ``--n`` internals and asks:

1. Targets.  Which named constants are the value of a small rational tree?
   Every float hit is re-solved at 50 digits with the branch-exact evaluator
   (near-miss impostors are counted, not accepted).  Omega has no finite tree
   with <= 19 internals (exp8_fixed_constants).
2. Rational vs finite size.  For each distinct limit with rational size
   <= ``--exact-upto``: is it a finite EML constant with <= 17 internals
   (exhaustive library, 50-digit check), and is ``fix`` cheaper?
3. The fractal picture.  Box counts of the finite constant cloud per size,
   and the largest gap among real constants in [0, 4] per size (shrinking
   gaps are evidence that EML constants are dense on the line).

Grades: target hits and finite matches are branch-exact, attracting
(|F'| < 1) fixed points that agree at 50 digits and again at 300 digits
(``rational.confirm``: a 50-digit match alone admitted a fix-tree within
1e-147 of omega); "beyond finite" means no library entry within 1e-9
(float), and covers trees with <= 17 internals only.  Nothing is Lean-proved.
"""
from __future__ import annotations

import argparse
import json
import pickle
import sys
import time
from multiprocessing import get_context
from pathlib import Path

import mpmath as mp
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import rational as R                       # noqa: E402
from eml.constlib import ConstLibrary               # noqa: E402
from eml.tree import pretty                         # noqa: E402

TARGETS = {
    "W(e^e) (sanity)": lambda: mp.lambertw(mp.e ** mp.e).real,
    "omega = W(1)": lambda: mp.lambertw(1).real,
    "golden ratio": lambda: (1 + mp.sqrt(5)) / 2,
    "dottie (cos z = z)": lambda: mp.findroot(lambda t: mp.cos(t) - t, 0.739),
    "sqrt 2": lambda: mp.sqrt(2),
    "1/2": lambda: mp.mpf(1) / 2,
    "ln 2": lambda: mp.log(2),
    "3": lambda: mp.mpf(3),
    "pi": lambda: +mp.pi,
    "i": lambda: mp.mpc(0, 1),
    "-i": lambda: mp.mpc(0, -1),
    "euler gamma": lambda: +mp.euler,
    "zeta(3)": lambda: mp.zeta(3),
    "catalan G": lambda: +mp.catalan,
}
FINITE = {"ln 2": 12, "3": 14, "1/2": 15, "pi": "<= 48 (Lean)", "i": "<= 33 (Lean)",
          "-i": "<= 29 (Lean)", "sqrt 2": ">= 20", "omega = W(1)": "> 19",
          "golden ratio": "> 19", "euler gamma": "> 19", "zeta(3)": "> 19", "catalan G": "> 19"}

_FIDX = None


def _check(args):
    """Refine one sweep row; for an attracting fixed point also find its
    smallest finite equal in the library (if any)."""
    shape, bits, value, want_finite = args
    F = R.tree_of(shape, bits)
    ref = R.refine(F, value)
    out = {"status": ref["status"]}
    if ref["status"] == "ok":
        out["value"] = ref["value"]
        out["deriv"] = ref["deriv"]
        if want_finite and _FIDX is not None:
            from eml.strict_verify import _eval
            out["finite"] = _FIDX.min_internals(
                ref["value"], accept=lambda t: R.confirm(F, ref["value"], lambda: _eval(t, {})))
    return out


def _nstr(z, d=20):
    z = mp.mpc(z)
    return mp.nstr(z.real, d) if z.imag == 0 else mp.nstr(z, d)


def fit_dimension(counts: dict) -> float | None:
    pts = counts["points"]
    lv = [(j, c) for j, c in counts.items() if j != "points" and 30 <= c <= 0.05 * pts]
    if len(lv) < 3:
        return None
    j, c = np.array(lv, dtype=float).T
    return float(np.polyfit(j * np.log(2), np.log(c), 1)[0])


def max_real_gap(vals: np.ndarray, lo=0.0, hi=4.0) -> float:
    r = np.sort(vals.real[(vals.imag == 0) & (vals.real >= lo) & (vals.real <= hi)])
    r = np.concatenate([[lo], r, [hi]])
    return float(np.diff(r).max())


def main() -> None:
    global _FIDX
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--n", type=int, default=9, help="max internals of F")
    p.add_argument("--exact-upto", type=int, default=7,
                   help="50-digit finite comparison for rational sizes <= this")
    p.add_argument("--lib", type=int, default=17, help="finite constant library depth")
    p.add_argument("--cache", default=None, help="directory for the constant library .npz")
    p.add_argument("--out", default=str(Path(__file__).parent / "exp8_rational_trees_summary.json"))
    args = p.parse_args()
    mp.mp.dps = 60          # compare and print refined values at full precision
    t0 = time.monotonic()
    summary = {"n": args.n, "exact_upto": args.exact_upto, "lib": args.lib}

    with mp.workdps(60):
        tvals = {k: mp.mpc(f()) for k, f in TARGETS.items()}
    print(f"Sweep: every F over {{1, x}} with <= {args.n} internals, value = lim F^k(1)", flush=True)
    sc = Path(args.cache) / f"rational_sweep_{args.n}.pkl" if args.cache else None
    if sc and sc.exists():
        rows, stats, near = pickle.loads(sc.read_bytes())
        print(f"  (sweep loaded from {sc})")
    else:
        rows, stats, near = R.sweep(args.n, verbose=True, targets=[complex(v) for v in tvals.values()])
        if sc:
            sc.parent.mkdir(parents=True, exist_ok=True)
            sc.write_bytes(pickle.dumps((rows, stats, near)))
    summary["sweep"] = stats
    summary["distinct_limits"] = len(rows)
    print(f"{len(rows):,} distinct limits at float resolution ({time.monotonic() - t0:.0f}s)\n", flush=True)

    print(f"Finite constant library through {args.lib} internals", flush=True)
    lib = (ConstLibrary.cached(args.lib, args.cache, verbose=True) if args.cache
           else ConstLibrary.build(args.lib, verbose=True))
    _FIDX = R.FiniteIndex(lib)

    with get_context("fork").Pool() as pool:
        # 1. Targets: refine near rows in size order until a 50-digit hit.
        print("\nTargets (rational size = internals of F; 50-digit, branch-exact, attracting)", flush=True)
        tsum = {}
        for ti, (name, want) in enumerate(tvals.items()):
            cands = near[ti]
            res = pool.map(_check, [(r.shape, r.bits, r.value, False) for r in cands], chunksize=1)
            hit, impostors, deep, closest = None, 0, [], None
            for r, c in zip(cands, res):
                if c["status"] != "ok":
                    continue
                err = abs(c["value"] - want)
                if err <= mp.mpf("1e-30") * (1 + abs(want)):
                    if R.confirm(r.tree(), c["value"], TARGETS[name]):
                        hit = (r, c)
                        break
                    deep.append({"size": r.size, "F": pretty(r.tree())})   # equal to 30+ digits, not 280
                    continue
                impostors += 1
                if closest is None or err < closest[0]:
                    closest = (err, r)
            rec = {"value": _nstr(want), "finite": FINITE.get(name), "float_candidates": len(cands),
                   "impostors_before_hit": impostors, "deep_impostors": deep}
            if closest:
                rec["closest_impostor"] = {"size": closest[1].size, "F": pretty(closest[1].tree()),
                                           "error": mp.nstr(closest[0], 3)}
            if hit:
                r, c = hit
                rec.update(rational_size=r.size, F=pretty(r.tree()), deriv=round(c["deriv"], 6))
                line = f"FOUND at {r.size}: fix {pretty(r.tree())}   |F'|={c['deriv']:.4f}"
            else:
                rec["rational_size"] = f"> {args.n}"
                line = f"none with <= {args.n}"
                if closest:
                    line += f"   (closest impostor {mp.nstr(closest[0], 2)} at size {closest[1].size})"
            if deep:
                line += f"   [{len(deep)} deep impostor(s) rejected at {R.CONFIRM_DPS} digits]"
            print(f"  {name:20s} finite {str(FINITE.get(name, '?')):14s} {line}", flush=True)
            tsum[name] = rec
        summary["targets"] = tsum

        # 2. Rational vs finite size, exact for small F.
        print(f"\nRational vs finite (rational size <= {args.exact_upto}: 50-digit; larger: float)", flush=True)
        per = {}
        beyond, cheaper = [], []
        for n in range(1, args.n + 1):
            rs = [r for r in rows if r.size == n]
            hasc = [len(_FIDX.candidates(r.value)) > 0 for r in rs]
            rec = {"limits": len(rs), "real": sum(r.value.imag == 0 for r in rs),
                   "robust": sum(r.robust for r in rs), "float_finite_match": sum(hasc)}
            if n <= args.exact_upto:
                res = pool.map(_check, [(r.shape, r.bits, r.value, h) for r, h in zip(rs, hasc)],
                               chunksize=8)
                st = {}
                for r, h, c in zip(rs, hasc, res):
                    st[c["status"]] = st.get(c["status"], 0) + 1
                    if c["status"] != "ok":
                        continue
                    fin = c.get("finite")
                    if fin is None and not h:
                        beyond.append((r, c))
                    elif fin is not None and fin[0] > r.size:
                        cheaper.append((r, c, fin[0]))
                rec["refine"] = st
                rec["finite_exact"] = sum(1 for c in res if c.get("finite"))
            per[n] = rec
            print(f"  size {n}: {rec['limits']:>8,} limits  {rec['real']:>7,} real  "
                  f"{rec['float_finite_match']:>7,} match a finite constant <= {args.lib}"
                  + (f"  (50-digit {rec['finite_exact']:,}; refine {rec['refine']})" if 'refine' in rec else ""),
                  flush=True)
        summary["by_size"] = per

    print(f"\nfix cheaper than any finite tree (exact, rational size <= {args.exact_upto}): {len(cheaper)}")
    cheaper.sort(key=lambda t: (t[0].size - t[2], t[0].size))
    for r, c, f in cheaper[:12]:
        print(f"  {_nstr(c['value'], 16):>28s}  rational {r.size} < finite {f}:  fix {pretty(r.tree())}")
    summary["cheaper"] = {"count": len(cheaper), "examples": [
        {"value": _nstr(c["value"]), "rational": r.size, "finite": f, "F": pretty(r.tree())}
        for r, c, f in cheaper[:40]]}

    beyond.sort(key=lambda t: (t[0].size, t[0].value.imag != 0, abs(t[0].value)))
    nreal = sum(1 for r, _ in beyond if r.value.imag == 0)
    print(f"\nBeyond finite <= {args.lib} (attracting, unambiguous, rational size <= {args.exact_upto}): "
          f"{len(beyond)} ({nreal} real).  Smallest:")
    for r, c in beyond[:15]:
        print(f"  size {r.size}  {_nstr(c['value'], 20):>44s}  fix {pretty(r.tree())}")
    summary["beyond_finite"] = {"count": len(beyond), "real": nreal, "examples": [
        {"value": _nstr(c["value"]), "rational": r.size, "deriv": round(c["deriv"], 6),
         "F": pretty(r.tree())} for r, c in beyond[:60]]}

    # 3. Fractal picture: box counts and real-line gaps of the finite cloud.
    print("\nFinite constant cloud, |Re|,|Im| <= 4: points, boxes at side 8/2^j, fitted dimension, "
          "largest real gap in [0,4]")
    cloud = {}
    for n in range(5, args.lib + 1):
        v = lib.vals[lib.internals <= n]
        bc = R.box_counts(v)
        dim = fit_dimension(bc)
        gap = max_real_gap(v)
        cloud[n] = {"boxes": bc, "dimension_fit": dim, "max_real_gap_0_4": gap}
        print(f"  <= {n:2d}: {bc['points']:>10,} pts  j=4:{bc[4]:>5} j=8:{bc[8]:>7} j=12:{bc[12]:>9}  "
              f"dim~{dim if dim is None else round(dim, 3)}  gap {gap:.3g}")
    rv = np.array([r.value for r in rows])
    rsz = np.array([r.size for r in rows])
    rcloud = {}
    for n in range(3, args.n + 1):
        bc = R.box_counts(rv[rsz <= n])
        rcloud[n] = {"boxes": bc, "dimension_fit": fit_dimension(bc), "max_real_gap_0_4": max_real_gap(rv[rsz <= n])}
    print("Rational limits cloud:", {n: (c["boxes"]["points"], c["dimension_fit"] and round(c["dimension_fit"], 3),
                                         round(c["max_real_gap_0_4"], 4)) for n, c in rcloud.items()})
    summary["cloud_finite"] = cloud
    summary["cloud_rational"] = rcloud
    summary["seconds"] = round(time.monotonic() - t0, 1)
    Path(args.out).write_text(json.dumps(summary, indent=1, default=str))
    print(f"\nwrote {args.out}  ({summary['seconds']}s)")


if __name__ == "__main__":
    main()
