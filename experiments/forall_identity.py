"""Where "for all" lives: a Π₁ statement as one EML identity, and why probes
cannot settle it (``lean/EML/ForAll.lean``).

    .venv/bin/python experiments/forall_identity.py

"No integer n has n² = c" is, by ``ForAll.pi1_iff_identity``, the identity
``exp(Log G(x)) = G(x)`` for every real x, i.e. ``G(x) ≠ 0`` everywhere, with

    G(x) = (x² - c)² + frac(x)²

(``frac`` is the Lean-certified ``Ladder.fract`` tree, exact for every real;
``frac(x) = 0`` exactly at the integers, which is the ``sin(πx)`` of the Lean
file in another form).  G is one EML circuit.  For each c the identity is
probed at random reals and at the integers, in Arb.  The statement is false for
c = 4, 9 (n = ±2, ±3), true otherwise; random probes pass in every case.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import ladder as LD, transformer as T      # noqa: E402
from eml.circuit import Circuit                     # noqa: E402

HERE = Path(__file__).resolve().parent
N_RANDOM = 1000


def g_circuit(c: int):
    ops = T.Ops()
    x = T.inp(0)
    p = ops.sub(ops.mul(x, x), T.const(c))
    f = LD.fract(x)
    return ops.add(ops.mul(p, p), ops.mul(f, f))


def nonzero(comp, v) -> bool | None:
    """True: the ball excludes 0 (identity holds at v); False: it contains 0."""
    (b,), _ = comp.evaluate({"v0": v}, 256)
    return not (b.real.contains(0) and b.imag.contains(0))


def main():
    t0 = time.time()
    rng = np.random.default_rng(0)
    xs = rng.uniform(-10, 10, N_RANDOM)
    rows = []
    for c in (2, 3, 4, 5, 9):
        g = g_circuit(c)
        circ = Circuit()
        r = circ.from_tree(g)
        gates = sum(1 for i in circ.reachable(r) if circ.left[i] >= 0)
        comp = T.Compiled([g])
        rand_fail = sum(1 for v in xs if not nonzero(comp, float(v)))
        int_fail = [n for n in range(-10, 11) if not nonzero(comp, n)]
        truth = not any(n * n == c for n in range(-10, 11))
        rows.append({"c": c, "statement": f"no integer n has n^2 = {c}", "true": truth, "gates": gates,
                     "random_probes": N_RANDOM, "random_failures": rand_fail,
                     "integer_probes": 21, "integer_failures": int_fail})
        print(f"  n^2 = {c}: statement {'true ' if truth else 'false'}; G is {gates} gates; "
              f"random probes failing: {rand_fail}/{N_RANDOM}; integer probes failing: {int_fail}", flush=True)
    out = {"rows": rows, "seconds": round(time.time() - t0, 1),
           "lean": "EML.ForAll.pi1_iff_identity, int_forall_iff_real, ne_zero_iff_exp_log",
           "note": "a false Pi_1 identity fails only on a measure-zero set (integer points); "
                   "random probes pass it almost surely"}
    (HERE / "forall_identity_summary.json").write_text(json.dumps(out, indent=1))
    print(f"wrote experiments/forall_identity_summary.json ({out['seconds']} s)")


if __name__ == "__main__":
    main()
