"""Exp 7 sweep: spine search with an exhaustive deep constant library.

Libraries (all in memory; registry.db is opened read-only, nothing is minted):
  * function library: the Exp 4 registry (<= 6 internals) plus the certified
    compact gadgets of ``EML.Compact`` and their x->1 / x->y substitutions;
  * constant library: every 1-only tree up to ``--const-max`` internals,
    deduplicated by value;
  * siblings: registry classes with <= ``--sib-max`` internals over the
    target's variables, plus the gadgets.

Per target: cheapest verified global construction in the spine class, the
cheapest verified non-global ones (with their cuts), the Exp 6 best for
comparison, and search statistics.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import mpmath as mp
import numpy as np

from eml import compact
from eml.constlib import ConstLibrary
from eml.inverse_search import raw_sig_of_tree
from eml.mitm import Library, substitute
from eml.signature import PROBES
from eml.spine import Libraries, real_line_ok, spine_search
from eml.tree import EML, Leaf, LEAF_IDS, internal_count, one, pretty, var

ROOT = Path(__file__).resolve().parent.parent

TARGETS = {
    "x_plus_1": (lambda x, y: x + 1, "x"),
    "neg_x": (lambda x, y: -x, "x"),
    "two_x": (lambda x, y: 2 * x, "x"),
    "half_x": (lambda x, y: x / 2, "x"),
    "sqrt_x": (lambda x, y: mp.sqrt(x), "x"),
    "ln_x": (lambda x, y: mp.log(x), "x"),
    "ln_x_plus_1": (lambda x, y: mp.log(x + 1), "x"),
    "exp_x_minus_1": (lambda x, y: mp.exp(x) - 1, "x"),
    "x_minus_2": (lambda x, y: x - 2, "x"),
    "x_plus_2": (lambda x, y: x + 2, "x"),
    "sinh_x": (lambda x, y: mp.sinh(x), "x"),
    "cosh_x": (lambda x, y: mp.cosh(x), "x"),
    "tanh_x": (lambda x, y: mp.tanh(x), "x"),
    "x_cubed": (lambda x, y: x ** 3, "x"),
    "x_pow_x": (lambda x, y: mp.exp(x * mp.log(x)), "x"),
    "neg_1": (lambda x, y: mp.mpc(-1), ""),
    "two": (lambda x, y: mp.mpc(2), ""),
    "half": (lambda x, y: mp.mpc(0.5), ""),
    "ln_2": (lambda x, y: mp.log(2), ""),
    "i": (lambda x, y: mp.mpc(0, 1), ""),
    "pi": (lambda x, y: mp.pi, ""),
    "x_plus_y": (lambda x, y: x + y, "xy"),
    "x_minus_y": (lambda x, y: x - y, "xy"),
}

# Targets with their own branch cut: the argument of that cut's logarithm.
CUTS = {
    "sqrt_x": (lambda x, y: x,), "ln_x": (lambda x, y: x,), "x_pow_x": (lambda x, y: x,),
    "ln_x_plus_1": (lambda x, y: x + 1,), "neg_ln_x": (lambda x, y: x,),
}

# Best global constructions from Exp 6 (internal nodes), for comparison.
EXP6 = {"x_plus_1": 13, "neg_x": 16, "x_minus_2": 18, "neg_1": 8, "two": 13,
        "x_plus_y": 37}


def target_sig(fn) -> np.ndarray:
    with mp.workdps(30):
        return np.array([complex(fn(mp.mpc(p["x"]), mp.mpc(p["y"]))) for p in PROBES])


def gadgets() -> list:
    x, y = var("x"), var("y")
    base = [compact.mul_tree(x, y), compact.square_tree(x), compact.reciprocal_tree(x),
            compact.neg_tree(x), compact.neg_global_tree(x), compact.add_tree(x, one()),
            compact.add_global_tree(x, y), compact.neg_one_tree(), compact.neg_log_tree(x),
            compact.div_tree(x, y), compact.exp_neg_tree(x), compact.inv_e_tree(),
            compact.exp_plus_one_tree(x), compact.two_tree(), compact.minus_two_tree(x),
            compact.plus_one_tree(x)]
    base += [compact.two_nine_tree(), compact.dec_tree(compact.dec_tree(x)),
             compact.ln_two_tree(), compact.half_tree(), compact.ln_tree(x),
             compact.mul_tree(compact.two_nine_tree(), x), compact.div_tree(x, compact.two_nine_tree())]
    out = []
    for t in base:
        out += [t, substitute(t, "x", one()), substitute(t, "x", var("y"))]
    return out


def unary_gadgets() -> list:
    """Exact (Lean-certified) one-argument gadgets."""
    two = compact.two_nine_tree()
    return [compact.neg_log_tree, compact.reciprocal_tree, lambda t: EML(t, one()),
            compact.exp_neg_tree, compact.plus_one_tree, compact.dec_tree,
            compact.neg_global_tree, compact.ln_tree, compact.square_tree,
            lambda t: compact.mul_tree(two, t), lambda t: compact.div_tree(t, two),
            lambda t: EML(t, compact.e_tree()), compact.exp_plus_one_tree]


def compositions() -> list:
    """u(v(x)) and x * v(x), v(x) * x for exact unary gadgets u, v."""
    x = var("x")
    us = unary_gadgets()
    first = [u(x) for u in us]
    out = [u(v) for u in us for v in first]
    out += [compact.mul_tree(x, v) for v in first] + [compact.mul_tree(v, x) for v in first]
    return out


def _leaves(t) -> set:
    return {t.id} if isinstance(t, Leaf) else _leaves(t.left) | _leaves(t.right)


def build(variables: str, sib_max: int, sib_max_y: int, const_max: int, flib=None,
          clib=None, compose: bool = False):
    flib = flib or Library.from_registry(ROOT / "registry.db")
    extra = [g for g in gadgets() if raw_sig_of_tree(g) is not None]
    if not getattr(flib, "gadgets_added", False):
        for g in extra + (compositions() if compose else []):
            flib.add(g)
        flib.gadgets_added = True
    clib = clib or ConstLibrary.build(const_max)
    allowed = {LEAF_IDS["1"]} | {LEAF_IDS[v] for v in variables}
    sib = []
    for i in np.nonzero(flib.internals <= max(sib_max, sib_max_y))[0]:
        t = flib.tree(int(i))
        lv = _leaves(t)
        if not lv <= allowed:
            continue
        if LEAF_IDS["y"] in lv and flib.internals[i] > sib_max_y:
            continue
        if flib.internals[i] > sib_max:
            continue
        sib.append(int(i))
    sib_trees = [flib.tree(i) for i in sib]
    sib_sigs, sib_cost = [flib.sigs[sib]], [flib.internals[sib]]
    for g in extra:
        if _leaves(g) <= allowed and internal_count(g) > sib_max:
            sib_trees.append(g)
            sib_sigs.append(np.array(raw_sig_of_tree(g))[None, :])
            sib_cost.append(np.array([internal_count(g)]))
    libs = Libraries(flib, clib, sib_trees, np.vstack(sib_sigs), np.concatenate(sib_cost))
    return libs, flib, clib


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--targets", nargs="+", choices=TARGETS, default=list(TARGETS))
    p.add_argument("--cmax", type=int, default=7, help="max spine cost (internals)")
    p.add_argument("--cmax-xy", type=int, default=6)
    p.add_argument("--sib-max", type=int, default=3)
    p.add_argument("--sib-max-y", type=int, default=2)
    p.add_argument("--const-max", type=int, default=16)
    p.add_argument("--minutes", type=float, default=30.0, help="per-target wall clock")
    p.add_argument("--mitm-cmax", type=int, default=-1,
                   help="run function x function MITM at states up to this spine cost")
    p.add_argument("--compose", action="store_true",
                   help="add u(v(x)) gadget compositions to the function library")
    p.add_argument("--out", default=str(Path(__file__).parent / "exp7_spine_summary.json"))
    args = p.parse_args()

    t0 = time.monotonic()
    flib = clib = None
    cache: dict = {}
    summary = {}
    for name in args.targets:
        fn, variables = TARGETS[name]
        key = "xy" if "y" in variables else "x"
        if key not in cache:
            libs, flib, clib = build(key, args.sib_max, args.sib_max_y, args.const_max,
                                     flib, clib, args.compose)
            cache[key] = libs
            print(f"[{key}] function library {len(flib)}, constants {len(clib)}, "
                  f"siblings {len(libs.sib_cost)}", flush=True)
        cmax = args.cmax_xy if key == "xy" else args.cmax
        r = spine_search(cache[key], target_sig(fn), fn, cmax=cmax, cuts=CUTS.get(name, ()),
                         mitm_cmax=args.mitm_cmax,
                         deadline=time.monotonic() + 60 * args.minutes)
        rec = {
            "found_global": r.tree is not None,
            "global": None if r.tree is None else {
                "internals": r.internals, "K": 2 * r.internals + 1, "depth": r.depth,
                "tree": pretty(r.tree),
                "domain": r.domain},
            "nonglobal": r.nonglobal,
            "best_real_line": next((n for n in r.nonglobal if n["real_line"]), None),
            "global_real_line": None if r.tree is None else real_line_ok(r.tree, fn),
            "exp6_best_global": EXP6.get(name),
            "spine_cmax": r.spine_cmax, "states_per_cost": r.states,
            "hits": r.hits, "float_passed": r.float_passed,
            "strict_rejected": r.strict_rejected, "truncated": r.truncated,
            "seconds": round(r.seconds, 1),
        }
        summary[name] = rec
        ng = r.nonglobal[0]["internals"] if r.nonglobal else "-"
        rl = rec["best_real_line"]["internals"] if rec["best_real_line"] else "-"
        print(f"{name:14} global={r.internals if r.tree else '-':>3}  "
              f"cut-limited={ng:>3}  real-line={rl:>3}  exp6={EXP6.get(name, '-'):>3}  "
              f"states={sum(r.states):>9}  {r.seconds:6.1f}s"
              f"{'  TRUNCATED' if r.truncated else ''}", flush=True)
        Path(args.out).write_text(json.dumps(summary, indent=2) + "\n")
    print(f"\nwrote {args.out} in {time.monotonic() - t0:.0f}s")


if __name__ == "__main__":
    main()
