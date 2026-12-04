"""SU(n) elements compiled fully into EML gates, and what each reduction saves.

For n = 2, 3, 4, 6 the product ``prod_k exp(i theta_k lambda_k)`` over all
generalized Gell-Mann generators (off-diagonal first, then diagonal) is compiled
by ``eml.lie_compile.GroupCompiler`` with the reductions switched on one at a
time (cumulatively): symbolic signs, merged diagonal phases, multiplication by a
known-positive factor, Gauss's three-multiplication complex product.  Each
circuit is evaluated in Arb with adaptive precision at a random parameter point
(off-diagonal |theta| < pi/2, the domain ``pos_mul`` assumes) and compared with
the Arb product of certified matrix exponentials in the same order.

    .venv/bin/python experiments/lie_compile.py
"""
from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.setrecursionlimit(200_000)

from flint import acb, acb_mat, arb, ctx                         # noqa: E402

from eml import lie as Lg, transformer as T                     # noqa: E402
from eml.lie_compile import GroupCompiler, Options              # noqa: E402

OUT = Path(__file__).with_name("lie_compile_summary.json")
STEPS = [("baseline", Options()),
         ("+ signs", Options(signs=True)),
         ("+ merged diagonal", Options(signs=True, merge_diag=True)),
         ("+ positive multiply", Options(signs=True, merge_diag=True, pos_mul=True)),
         ("+ Gauss complex multiply", Options(signs=True, merge_diag=True, pos_mul=True, gauss=True))]


def reference(n, gens, theta, prec):
    old, ctx.prec = ctx.prec, prec
    try:
        R = acb_mat([[1 if i == j else 0 for j in range(n)] for i in range(n)])
        for g, th in zip(gens, theta):
            R = R * (acb(0, 1) * acb(arb(th)) * Lg.gell_mann_matrix(n, g, prec)).exp()
        return R
    finally:
        ctx.prec = old


def run(n, opt, seed=5):
    t0 = time.perf_counter()
    gc = GroupCompiler(n, opt)
    roots, where = gc.compile()
    cp = T.Compiled(roots)
    t_build = time.perf_counter() - t0
    rng = random.Random(seed)
    theta = [rng.uniform(0.2, 1.3) * rng.choice((-1, 1)) for _ in gc.gens]
    t1 = time.perf_counter()
    balls, sites = cp.evaluate({f"v{k}": th for k, th in enumerate(theta)}, 256, target=1e-30)
    t_eval = time.perf_counter() - t1
    R = reference(n, gc.gens, theta, cp.last_prec)
    old, ctx.prec = ctx.prec, cp.last_prec
    try:
        got = [[acb(0)] * n for _ in range(n)]
        for (i, j, part), z in zip(where, balls):
            got[i][j] += z if part == 0 else acb(0, 1) * z
        err = max(float(abs(got[i][j] - R[i, j]).upper()) for i in range(n) for j in range(n))
    finally:
        ctx.prec = old
    return {"gates": cp.gates, "max_error_vs_arb": err, "bits": cp.last_prec,
            "log_on_cut_sites": len(sites), "sites_inside_exp_L": cp.c.cut_sites_safe(cp.roots, sites),
            "compile_s": round(t_build, 2), "eval_s": round(t_eval, 3)}


def main():
    rows = []
    for n in (2, 3, 4, 6):
        base = None
        for name, opt in STEPS:
            r = {"group": f"SU({n})", "parameters": n * n - 1, "step": name, **run(n, opt)}
            base = base or r["gates"]
            r["vs_baseline"] = round(r["gates"] / base, 3)
            rows.append(r)
            print(f"SU({n}) {name:26} {r['gates']:8,} gates ({100 * r['vs_baseline']:5.1f}%)  "
                  f"err {r['max_error_vs_arb']:.1e}  {r['bits']} bits  cut {r['log_on_cut_sites']}  "
                  f"eval {r['eval_s']} s", flush=True)
            if r["max_error_vs_arb"] > 1e-25:
                raise AssertionError(r)
    OUT.write_text(json.dumps({"rows": rows, "domain": "off-diagonal |theta| < pi/2 once pos_mul is on",
                               "reference": "Arb product of certified matrix exponentials, same order"},
                              indent=1) + "\n")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
