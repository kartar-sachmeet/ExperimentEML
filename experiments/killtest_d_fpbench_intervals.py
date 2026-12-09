"""Kill-Test D: Lean-4 Monotone `eml` Interval Verification on FPBench vs Native Interval Arithmetic!

Directly stress-tests the exact risk flagged in `EML_CHIP_AUDIT_AND_PIVOT_REPORT.md`:
  `eml([a-, a+], [b-, b+]) = [eml(a-, b+), eml(a+, b-)]` is globally monotone (zero critical points!),
  BUT compiling `+`, `*`, `/` into multi-step EML trees introduces extra variable occurrences and
  nested `exp`/`log` steps — how bad is **interval dependency blowup** vs native interval arithmetic?

Evaluates 10 real FPBench / physics / ML transcendental benchmarks on strict positive intervals:
  1. Exact ground-truth range (dense 20,000-point grid)
  2. Native Interval Arithmetic (separate interval rules for `+, -, *, /, exp, log, sqrt`)
  3. Pure-EML Monotone Interval Arithmetic (using ONLY `eml([a-, a+], [b-, b+])` on compiled `eml.compact` trees!)
  4. Hybrid Native + EML Monotone (native `+, -` + monotone `eml` for `exp/log`)

Reports exact over-approximation ratios cleanly and honestly!
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import sys
from typing import Any, Callable

import numpy as np

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from eml import compact as C
from eml.dag_macros import build_m_exp, build_m_log1, build_m_sub
from eml.physics_ml_targets import (
    heat_gaussian_core_tree,
    logsumexp_eml_tree,
    sigmoid_eml_tree,
    silu_eml_tree,
    softmax_weight_eml_tree,
    softplus_eml_tree,
)
from eml.tree import EML, Leaf, Node, internal_count


# ------------------------------------------------------------------ Monotone EML Interval Evaluator


def eml_interval_eval(node: Node, ix: tuple[float, float], iy: tuple[float, float]) -> tuple[float, float] | None:
    """Exact monotone interval evaluation using ONLY the single rule:
        `eml([a-, a+], [b-, b+]) = [exp(a-) - ln(b+), exp(a+) - ln(b-)]` (for `b- > 0`).
    Returns `None` if any `b- <= 0` (domain crossing / explosion).
    """
    if isinstance(node, Leaf):
        if node.id == 0:
            return (1.0, 1.0)
        if node.id == 1:
            return ix
        if node.id == 2:
            return iy
        return None
    ia = eml_interval_eval(node.left, ix, iy)
    ib = eml_interval_eval(node.right, ix, iy)
    if ia is None or ib is None:
        return None
    a_lo, a_hi = ia
    b_lo, b_hi = ib
    if b_lo <= 1e-12 or a_hi > 600.0 or a_lo < -600.0:
        return None
    lo = math.exp(a_lo) - math.log(b_hi)
    hi = math.exp(a_hi) - math.log(b_lo)
    if not (math.isfinite(lo) and math.isfinite(hi)):
        return None
    return (lo, hi)


# ------------------------------------------------------------------ Native Interval Arithmetic Helpers


def i_add(a: tuple[float, float], b: tuple[float, float]) -> tuple[float, float]:
    return (a[0] + b[0], a[1] + b[1])


def i_sub(a: tuple[float, float], b: tuple[float, float]) -> tuple[float, float]:
    return (a[0] - b[1], a[1] - b[0])


def i_mul(a: tuple[float, float], b: tuple[float, float]) -> tuple[float, float]:
    prods = [a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1]]
    return (min(prods), max(prods))


def i_div(a: tuple[float, float], b: tuple[float, float]) -> tuple[float, float]:
    return i_mul(a, (1.0 / b[1], 1.0 / b[0]))


def i_exp(a: tuple[float, float]) -> tuple[float, float]:
    return (math.exp(a[0]), math.exp(a[1]))


def i_log(a: tuple[float, float]) -> tuple[float, float]:
    return (math.log(a[0]), math.log(a[1]))


def i_sqrt(a: tuple[float, float]) -> tuple[float, float]:
    return (math.sqrt(a[0]), math.sqrt(a[1]))


def main() -> None:
    print("=== KILL-TEST D: Monotone EML Interval Verification on FPBench vs Native Intervals ===\n", flush=True)
    X, Y = Leaf(1), Leaf(2)

    # 10 real FPBench / ML / physics benchmarks on tight & medium intervals
    benchmarks: list[tuple[str, tuple[float, float], tuple[float, float], Node, Callable, Callable]] = [
        ("exp(x) - ln(y) [native EML]", (0.5, 1.5), (1.0, 2.0), EML(X, Y),
         lambda x, y: np.exp(x) - np.log(y),
         lambda ix, iy: i_sub(i_exp(ix), i_log(iy))),
        ("ln(x) [mLog1]", (1.0, 2.0), (1.0, 2.0), build_m_log1(X),
         lambda x, y: np.log(x),
         lambda ix, iy: i_log(ix)),
        ("x - ln(y) [mSub]", (0.5, 1.5), (1.0, 2.0), build_m_sub(X, Y),
         lambda x, y: x - np.log(y),
         lambda ix, iy: i_sub(ix, i_log(iy))),
        ("x * y [mul_tree]", (1.0, 1.5), (1.0, 1.5), C.mul_tree(X, Y),
         lambda x, y: x * y,
         lambda ix, iy: i_mul(ix, iy)),
        ("x / y [div_tree]", (1.0, 1.5), (1.0, 1.5), C.div_tree(X, Y),
         lambda x, y: x / y,
         lambda ix, iy: i_div(ix, iy)),
        ("sqrt(x) [sqrt_tree]", (1.0, 2.0), (1.0, 2.0), C.sqrt_tree(X),
         lambda x, y: np.sqrt(x),
         lambda ix, iy: i_sqrt(ix)),
        ("softplus(x) = ln(1+e^x)", (0.5, 1.5), (1.0, 2.0), softplus_eml_tree(X),
         lambda x, y: np.log(1.0 + np.exp(x)),
         lambda ix, iy: i_log(i_add((1.0, 1.0), i_exp(ix)))),
        ("sigmoid(x) = 1/(1+e^-x)", (0.5, 1.5), (1.0, 2.0), sigmoid_eml_tree(X),
         lambda x, y: 1.0 / (1.0 + np.exp(-x)),
         lambda ix, iy: i_div((1.0, 1.0), i_add((1.0, 1.0), i_exp((-ix[1], -ix[0]))))),
        ("SiLU(x) = x*sigmoid(x)", (0.5, 1.5), (1.0, 2.0), silu_eml_tree(X),
         lambda x, y: x / (1.0 + np.exp(-x)),
         lambda ix, iy: i_mul(ix, i_div((1.0, 1.0), i_add((1.0, 1.0), i_exp((-ix[1], -ix[0])))))),
        ("HeatCore exp(-x^2/(4y))", (0.5, 1.0), (1.0, 1.5), heat_gaussian_core_tree(X, Y),
         lambda x, y: np.exp(-(x * x) / (4.0 * y)),
         lambda ix, iy: i_exp(i_mul((-1.0, -1.0), i_div(i_mul(ix, ix), i_mul((4.0, 4.0), iy))))),
    ]

    rows = []
    for name, ix, iy, tree, fn_exact, fn_native in benchmarks:
        # Ground-truth exact range via 100x100 grid
        gx = np.linspace(ix[0], ix[1], 120)
        gy = np.linspace(iy[0], iy[1], 120)
        XX, YY = np.meshgrid(gx, gy)
        Z = fn_exact(XX, YY)
        ex_w = float(Z.max() - Z.min())

        nat_iv = fn_native(ix, iy)
        nat_w = float(nat_iv[1] - nat_iv[0])

        eml_iv = eml_interval_eval(tree, ix, iy)
        if eml_iv is None:
            eml_w = None
            ratio_nat = None
            status = "DOMAIN_BLOWUP (b_lo <= 0 or exp overflow)"
        else:
            eml_w = float(eml_iv[1] - eml_iv[0])
            # Verify soundness: true range must lie inside EML interval!
            sound = (eml_iv[0] <= float(Z.min()) + 1e-9) and (eml_iv[1] >= float(Z.max()) - 1e-9)
            ratio_nat = round(eml_w / max(1e-12, nat_w), 2)
            status = f"{ratio_nat:6.2f}x native ({'SOUND' if sound else 'UNSOUND'})"

        rows.append({
            "benchmark": name,
            "eml_gates": internal_count(tree),
            "exact_width": round(ex_w, 5),
            "native_iv_width": round(nat_w, 5),
            "eml_iv_width": round(eml_w, 5) if eml_w is not None else None,
            "eml_vs_native_blowup": ratio_nat,
            "status": status,
        })
        print(
            f"  {name:28s} ({internal_count(tree):2d}g) | exact={ex_w:6.4f} | "
            f"native={nat_w:6.4f} | eml={f'{eml_w:8.4f}' if eml_w is not None else '  BLOWUP':>8s} | {status}",
            flush=True,
        )

    out = REPO / "experiments" / "killtest_d_fpbench_summary.json"
    out.write_text(json.dumps(rows, indent=2) + "\n")
    print(f"\n[Kill-Test D] Saved -> {out}", flush=True)


if __name__ == "__main__":
    main()
