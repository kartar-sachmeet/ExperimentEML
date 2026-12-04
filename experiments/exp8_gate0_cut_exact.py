"""Exp 8 Gate 0: cut-exact evaluation, and the re-audit of the Exp 7 bounds.

1. Evaluator checks (spec check 1): ``L(-1) = -pi*i``; the Lean-certified
   ``-i`` (29), ``i`` (33), ``pi`` (48) trees; 10^4 random trees agree with
   plain 50-digit mpmath wherever no exact-cut site occurs.
2. Evaluator audit: which evaluators in the repo get the cut cases right.
3. Re-audit (spec check 2): compare the Exp 7 summaries with the branch-exact
   reruns of the same scripts (``exp8_gate0_constants_summary.json`` from
   ``exp7_constants.py --n 17 --mitm``, ``exp8_gate0_bounds_summary.json``
   from ``exp7_exhaustive_bounds.py --n 10``) and list every change.

Writes ``exp8_gate0_summary.json``.
"""
from __future__ import annotations

import cmath
import json
import random
from pathlib import Path

import mpmath as mp
import numpy as np

from eml import compact
from eml.constlib import _snap
from eml.exact_eval import Ambiguous, EvalReject, evaluate
from eml.tree import EML, one, pretty, var

HERE = Path(__file__).parent

CASES = {
    "L(-1) = -pi*i (11)": (compact.neg_pi_i_tree(), lambda: -1j * mp.pi),
    "-i (29)": (compact.neg_i_tree(), lambda: mp.mpc(0, -1)),
    "i (33)": (compact.i_compact_tree(), lambda: mp.mpc(0, 1)),
    "pi (48)": (compact.pi_compact_tree(), lambda: mp.pi),
}


def _plain_mp(t, x=None):
    if isinstance(t, EML):
        a = _plain_mp(t.left, x)
        if abs(a.real) > 1e4:
            raise OverflowError
        return mp.exp(a) - mp.log(_plain_mp(t.right, x))
    return mp.mpc(1) if t == one() else x


def _cmath(t):
    if isinstance(t, EML):
        return cmath.exp(_cmath(t.left)) - cmath.log(_cmath(t.right))
    return 1 + 0j


def _numpy(t, snap):
    if isinstance(t, EML):
        with np.errstate(all="ignore"):
            v = np.exp(np.array([_numpy(t.left, snap)])) - np.log(np.array([_numpy(t.right, snap)]))
        return complex((_snap(v) if snap else v)[0])
    return 1 + 0j


def evaluator_checks() -> dict:
    out = {}
    for name, (tree, fn) in CASES.items():
        with mp.workdps(50):
            err = abs(evaluate(tree) - fn())
        out[name] = {"exact_eval_error": mp.nstr(err, 3), "ok": bool(err < mp.mpf("1e-40"))}
    rng = random.Random(0)
    x = mp.mpc("0.37", "0.81")
    agree = cut_trees = skipped = 0
    disagree = []

    def rand(n):
        if n == 0:
            return rng.choice([one, lambda: var("x")])()
        k = rng.randrange(n)
        return EML(rand(k), rand(n - 1 - k))

    for _ in range(10_000):
        t = rand(rng.randrange(1, 9))
        with mp.workdps(50):
            try:
                # Same underflow guard as strict_verify: exp(tiny) - 1 style
                # cancellation is precision loss, not a branch question.
                got, cut = evaluate(t, {"x": x}, return_cut_sites=True,
                                    underflow=mp.mpf("1e-200"))
                ref = _plain_mp(t, x)
            except (Ambiguous, EvalReject, ZeroDivisionError, ValueError, OverflowError):
                skipped += 1
                continue
            if not (mp.isfinite(ref.real) and mp.isfinite(ref.imag)) or abs(ref) > 1e10:
                skipped += 1
                continue
            same = abs(got - ref) < mp.mpf("1e-35") * (1 + abs(ref))
        if cut:
            cut_trees += 1
        elif same:
            agree += 1
        else:
            disagree.append(pretty(t))
    out["random_trees"] = {"agree_off_cut": agree, "disagree_off_cut": len(disagree),
                           "examples": disagree[:5], "trees_with_exact_cut_sites": cut_trees,
                           "skipped": skipped}
    return out


def evaluator_audit() -> dict:
    rows = {}
    for name, (tree, fn) in CASES.items():
        with mp.workdps(50):
            want = complex(fn())
            plain = complex(_plain_mp(tree))
            exact = complex(evaluate(tree))
        got = {"cmath": _cmath(tree), "numpy": _numpy(tree, False),
               "numpy + constlib snap": _numpy(tree, True), "mpmath 50 (plain)": plain,
               "exact_eval": exact}
        rows[name] = {k: ("ok" if abs(v - want) < 1e-9 else f"WRONG ({v.real:+.3g}{v.imag:+.3g}j)")
                      for k, v in got.items()}
    return rows


def compare_constants() -> dict:
    old = json.loads((HERE / "exp7_constants_summary.json").read_text())["constants"]
    new_all = json.loads((HERE / "exp8_gate0_constants_summary.json").read_text())
    new = new_all["constants"]
    changes = {}
    for name in old:
        a, b = old[name], new.get(name, {})
        fields = ("min_internals", "lower_bound", "ambiguous_at", "best_verified")
        pa = {f: a.get(f) for f in fields if a.get(f) is not None}
        pb = {f: b.get(f) for f in fields if b.get(f) is not None}
        if pa != pb:
            changes[name] = {"exp7": pa, "gate0": pb}
    return {"changes": changes, "ambiguous_level_sizes": new_all.get("ambiguous_level_sizes")}


def compare_bounds() -> dict:
    old = json.loads((HERE / "exp7_bounds_summary.json").read_text())["targets"]
    new_all = json.loads((HERE / "exp8_gate0_bounds_summary.json").read_text())
    new = new_all["targets"]
    changes = {}
    for name in old:
        a, b = old[name], new.get(name, {})
        fields = ("min_internals_wide", "min_internals_exact", "window_overflows")
        pa = {f: a.get(f) for f in fields}
        pb = {f: b.get(f) for f in fields}
        if b.get("ambiguous_at") is not None:
            pb["ambiguous_at"] = b["ambiguous_at"]
        if pa != pb:
            changes[name] = {"exp7": pa, "gate0": pb}
    return {"changes": changes,
            "lower_bounds": {n: new[n].get("lower_bound") for n in new},
            "library_ambiguous_sizes": new_all.get("library_ambiguous_sizes"),
            "library_level_sizes": new_all.get("library_level_sizes")}


def main() -> None:
    summary = {"evaluator_checks": evaluator_checks(), "evaluator_audit": evaluator_audit()}
    for key, fn, f in (("constants", compare_constants, "exp8_gate0_constants_summary.json"),
                       ("bounds", compare_bounds, "exp8_gate0_bounds_summary.json")):
        summary[key] = fn() if (HERE / f).exists() else f"missing {f}"
    print(json.dumps(summary, indent=2))
    (HERE / "exp8_gate0_summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
