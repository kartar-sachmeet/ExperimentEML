"""The operator ladder: every operator from + to the Fourier transform, certified.

For each rung this builds the Python tree (``eml.ladder`` / ``eml.compact``),
binds it to its Lean definition by ``rfl`` (one generated Lean file), records
its size (internal nodes) and DAG size (shared subtrees counted once), and
checks it at 50 digits against mpmath with the branch-exact evaluator at
random points of its stated domain.  The Lean theorem named in each row proves
``Defined ∧ eval = target`` on that domain; the numeric check only guards the
Python/Lean binding and the domain statement against typos.

    python experiments/ladder_operators.py [--points 40] [--no-lean]
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import compact as C, ladder as LD, vocab          # noqa: E402
from eml.exact_eval import Ambiguous, evaluate, evaluate_branches  # noqa: E402
from eml.lean_verify import LEAN_PROJECT, lean_tree          # noqa: E402
from eml.tree import internal_count, one                     # noqa: E402

X, Y = LD.X, LD.Y
CX, CY = "EML.Compact.xTree", "EML.Compact.yTree"
EE = mp.e ** mp.e


def real(lo=-5.0, hi=5.0, avoid=()):
    def gen(rng):
        while True:
            v = rng.uniform(lo, hi)
            if all(abs(v - a) > 1e-3 for a in avoid):
                return mp.mpf(v)
    return gen


def cplx(r=2.0, im=None):
    def gen(rng):
        while True:
            z = mp.mpc(rng.uniform(-r, r), rng.uniform(-(im or r), im or r))
            if abs(z) > 1e-3:
                return z
    return gen


def unit_open(rng):
    while True:
        v = rng.uniform(-0.999, 0.999)
        if abs(v) > 1e-3:
            return mp.mpf(v)


def gamma_seq(s, n):
    return mp.power(n, s) * mp.factorial(n) / mp.fprod(s + j for j in range(n + 1))


# rung, label, tree, Lean expr, Lean theorem, domain, target(x, y), samplers (x, y)
ROWS = [
    (1, "x + y", LD.add_total(X, Y), f"EML.Ladder.addTotalTree {CX} {CY}",
     "EML.Ladder.add_xy_total", "all real x, y", lambda x, y: x + y, (real(), real())),
    (1, "x - y", LD.sub_total(X, Y), f"EML.Ladder.subTotalTree {CX} {CY}",
     "EML.Ladder.sub_xy_total", "all real x, y", lambda x, y: x - y, (real(), real())),
    (1, "x + y (compact)", C.add_real_tree(X, Y), f"EML.Compact.addRealTree {CX} {CY}",
     "EML.Compact.add_xy_real", "real x, y; y != e", lambda x, y: x + y, (real(), real())),
    (1, "x - y (compact)", C.subtract_tree(X, Y), f"EML.Arithmetic.differenceTree {CX} {CY}",
     "EML.Ladder.sub_xy", "complex x != 0; -pi < Im y <= pi", lambda x, y: x - y,
     (cplx(), cplx(3, 3))),
    (1, "x + y (complex)", C.add_global_tree(X, Y), f"EML.Compact.addGlobalTree {CX} {CY}",
     "EML.Compact.add_xy_global", "complex; x, y, x+y != 0; x, y != e^e",
     lambda x, y: x + y, (cplx(), cplx())),
    (2, "-x", C.neg_global_tree(X), f"EML.Compact.negGlobalTree {CX}",
     "EML.Compact.neg_x_global", "complex x != 0", lambda x, y: -x, (cplx(), None)),
    (2, "x * y", C.mul_tree(X, Y), f"EML.Compact.mulTree {CX} {CY}", "EML.Compact.mul_xy",
     "complex x, y != 0; x != e^e", lambda x, y: x * y, (cplx(), cplx())),
    (2, "x / y", C.div_tree(X, Y), f"EML.Compact.divTree {CX} {CY}", "EML.Compact.div_xy",
     "complex x, y != 0; y != e^e", lambda x, y: x / y, (cplx(), cplx())),
    (2, "1 / x", C.reciprocal_tree(X), f"EML.Compact.reciprocalTree {CX}",
     "EML.Compact.reciprocal_x", "complex x != 0, e^e", lambda x, y: 1 / x, (cplx(), None)),
    (3, "exp x", LD.E(X), f"Tree.eml {CX} .one", "EML.Ladder.exp_eval", "all complex x",
     lambda x, y: mp.exp(x), (cplx(), None)),
    (3, "ln x", C.ln_tree(X), f"EML.Compact.lnTree {CX}", "EML.Compact.ln_x",
     "complex x != 0, 1; log x != e", lambda x, y: mp.log(x), (cplx(), None)),
    (3, "x^2", C.square_tree(X), f"EML.Compact.squareTree {CX}", "EML.Compact.square_x",
     "complex x != 0, e^e", lambda x, y: x ** 2, (cplx(), None)),
    (3, "sqrt x", C.sqrt_tree(X), f"EML.Compact.sqrtTree {CX}", "EML.Compact.sqrt_x",
     "complex x != 0, 1; log x != e", lambda x, y: mp.sqrt(x), (cplx(), None)),
    (3, "x^y", LD.pow_tree(X, Y), f"EML.Ladder.powTree {CX} {CY}", "EML.Ladder.pow_xy",
     "x off (-inf, 0], x != 1; y != 0, e^e", lambda x, y: mp.power(x, y),
     (cplx(), cplx())),
    (3, "x^(1/y)", LD.root_tree(X, Y), f"EML.Ladder.rootTree {CX} {CY}",
     "EML.Ladder.root_xy", "x off (-inf, 0], x != 1; y != 0, e^e",
     lambda x, y: mp.power(x, 1 / y), (cplx(), cplx())),
    (3, "log_y x", LD.logb_tree(X, Y), f"EML.Ladder.logbTree {CX} {CY}", "EML.Ladder.logb_xy",
     "real x, y > 0; x, y != 1; log y != e^e", lambda x, y: mp.log(x) / mp.log(y),
     (real(0.01, 9, (1,)), real(0.01, 9, (1,)))),
    (3, "|x|", LD.abs_tree(X), f"EML.Ladder.absTree {CX}", "EML.Ladder.abs_x",
     "real x != 0, +-1, e^e", lambda x, y: abs(x), (real(-5, 5, (0, 1, -1)), None)),
    (4, "sin x", LD.sin_z(X), f"EML.Ladder.sinZTree {CX}", "EML.Ladder.sinZ_spec",
     "complex x != 0, sin x != 0; 2e^{ix} != e^e", lambda x, y: mp.sin(x), (cplx(4, 2), None)),
    (4, "cos x", LD.cos_z(X), f"EML.Ladder.cosZTree {CX}", "EML.Ladder.cosZ_spec",
     "complex x != 0, cos x != 0; 2e^{ix} != e^e", lambda x, y: mp.cos(x), (cplx(4, 2), None)),
    (4, "tan x", LD.tan_z(X), f"EML.Ladder.tanZTree {CX}", "EML.Ladder.tanZ_spec",
     "complex x != 0; sin x, cos x != 0; e^{2ix}+1 != e^e", lambda x, y: mp.tan(x),
     (cplx(4, 2), None)),
    (4, "cot x", LD.cot_z(X), f"EML.Ladder.cotZTree {CX}", "EML.Ladder.cotZ_spec",
     "complex x != 0; sin x, cos x != 0; ...", lambda x, y: mp.cot(x), (cplx(4, 2), None)),
    (4, "sec x", LD.sec_z(X), f"EML.Ladder.secZTree {CX}", "EML.Ladder.secZ_spec",
     "complex x != 0; cos x != 0, e^e; ...", lambda x, y: mp.sec(x), (cplx(4, 2), None)),
    (4, "csc x", LD.csc_z(X), f"EML.Ladder.cscZTree {CX}", "EML.Ladder.cscZ_spec",
     "complex x != 0; sin x != 0, e^e; ...", lambda x, y: mp.csc(x), (cplx(4, 2), None)),
    (4, "sinh x", C.sinh_tree(X), f"EML.Compact.sinhTree {CX}", "EML.Compact.sinh_x",
     "complex x not in i*pi*Z; log(2e^x) != e", lambda x, y: mp.sinh(x), (cplx(), None)),
    (4, "cosh x", C.cosh_tree(X), f"EML.Compact.coshTree {CX}", "EML.Compact.cosh_x",
     "complex x != 0, cosh x != 0; ...", lambda x, y: mp.cosh(x), (cplx(), None)),
    (4, "tanh x", C.tanh_tree(X), f"EML.Compact.tanhTree {CX}", "EML.Compact.tanh_x",
     "complex x != 0; sinh x, cosh x != 0; ...", lambda x, y: mp.tanh(x), (cplx(), None)),
    (5, "arctan x", LD.arctan(X), f"EML.Ladder.arctanTree {CX}", "EML.Ladder.arctan_real",
     "real x != 0", lambda x, y: mp.atan(x), (real(-8, 8, (0,)), None)),
    (5, "arcsin x", LD.arcsin(X), f"EML.Ladder.arcsinTree {CX}", "EML.Ladder.arcsin_real",
     "real 0 < |x| < 1", lambda x, y: mp.asin(x), (unit_open, None)),
    (5, "arccos x", LD.arccos(X), f"EML.Ladder.arccosTree {CX}", "EML.Ladder.arccos_real",
     "real 0 < |x| < 1", lambda x, y: mp.acos(x), (unit_open, None)),
    (5, "arsinh x", LD.arsinh(X), f"EML.Ladder.arsinhTree {CX}", "EML.Ladder.arsinh_real",
     "real x != 0, e^e", lambda x, y: mp.asinh(x), (real(-8, 8, (0,)), None)),
    (6, "fract x", LD.fract(X), f"EML.Ladder.fracTree {CX}", "EML.Ladder.fract_real",
     "all real x", lambda x, y: x - mp.floor(x), (real(-7, 7), None)),
    (6, "floor x", LD.floor(X), f"EML.Ladder.floorTree {CX}", "EML.Ladder.floor_real",
     "all real x", lambda x, y: mp.floor(x), (real(-7, 7), None)),
]
for n in (2, 3, 4, 5):
    ROWS.append((7, f"GammaSeq_{n}(x)", LD.gamma_seq(X, n),
                 f"EML.LadderGamma.gammaSeqTree {CX} {n}", "EML.LadderGamma.gamma_limit",
                 "s not in -N; n^s, s(s+1)...(s+n) != e^e",
                 (lambda n: lambda x, y: gamma_seq(x, n))(n), (cplx(3, 1), None)))
ROWS += [
    (8, "DFT_2 (x,y)[0]", LD.add_total(X, Y), f"EML.Ladder.addTotalTree {CX} {CY}",
     "EML.LadderFourier.dft_two", "all real x, y", lambda x, y: x + y, (real(), real())),
    (8, "DFT_2 (x,y)[1]", LD.sub_total(X, Y), f"EML.Ladder.subTotalTree {CX} {CY}",
     "EML.LadderFourier.dft_two", "all real x, y", lambda x, y: x - y, (real(), real())),
    (8, "DFT_4 (1,x,y,x)[0].re", LD.dft4_re0(one(), X, Y, X),
     f"EML.LadderFourier.dft4Re0Tree .one {CX} {CY} {CX}",
     "EML.LadderFourier.dft_four_complex", "all complex z in C^4 (0 muls)",
     lambda x, y: (1 + y) + (x + x), (real(), real())),
    (8, "DFT_4 (1+ix,y+i,x,y)[1].re", LD.dft4_re1(one(), X, one(), Y),
     f"EML.LadderFourier.dft4Re1Tree .one {CX} .one {CY}",
     "EML.LadderFourier.dft_four_complex", "all complex z in C^4 (0 muls)",
     lambda x, y: (1 - x) + (1 - y), (real(), real())),
    (8, "DFT_4 (1+ix,y+i,x,y)[1].im", LD.dft4_im1(Y, Y, X, one()),
     f"EML.LadderFourier.dft4Im1Tree {CY} {CY} {CX} .one",
     "EML.LadderFourier.dft_four_complex", "all complex z in C^4 (0 muls)",
     lambda x, y: (x - 1) - (y - y), (real(), real())),
    (8, "DFT_4 (1,x,y,x)[2].re", LD.dft4_re2(one(), X, Y, X),
     f"EML.LadderFourier.dft4Re2Tree .one {CX} {CY} {CX}",
     "EML.LadderFourier.dft_four_real_1xyz", "all real (1, x, y, z) (0 muls)",
     lambda x, y: (1 + y) - (x + x), (real(), real())),
    (8, "exp(-pi x^2) = F[itself]", LD.gauss(), "EML.LadderFourier.gaussTree",
     "EML.LadderFourier.gauss_fourier_fixed", "real x != 0, e^e; pi x^2 != e (a null set)",
     lambda x, y: mp.exp(-mp.pi * x ** 2), (real(-3, 3, (0,)), None)),
]


def check(tree, target, samplers, points, rng):
    """Max relative error at 50 digits.  Where the evaluator cannot settle a
    cut site it returns every branch; the point counts as ``amb`` and passes
    only if *every* branch matches (else ``amb_bad``)."""
    worst, amb, amb_bad, fails = mp.mpf(0), 0, 0, 0
    for _ in range(points):
        x = samplers[0](rng)
        y = samplers[1](rng) if samplers[1] else mp.mpf(1)
        want = target(x, y)
        try:
            got = [evaluate(tree, {"x": x, "y": y})]
        except Ambiguous:
            amb += 1
            got = evaluate_branches(tree, {"x": x, "y": y})
        except (ValueError, ZeroDivisionError, OverflowError):
            fails += 1
            continue
        errs = [abs(g - want) / (1 + abs(want)) for g in got]
        if len(got) > 1 and max(errs) > mp.mpf("1e-40"):
            amb_bad += 1
            continue
        worst = max([worst] + errs)
    return worst, amb, amb_bad, fails


def lean_bindings(rows, lake):
    lines = ["import EML", "set_option maxRecDepth 100000", "set_option maxHeartbeats 4000000",
             "open EML"]
    where = {}
    for i, (_, label, tree, expr, thm, *_rest) in enumerate(rows):
        where[len(lines) + 1] = i
        lines.append(f"example : ({lean_tree(tree)}) = {expr} := by rfl")
        lines.append(f"#check @{thm}")
    src = "\n".join(lines) + "\n"
    with tempfile.TemporaryDirectory(prefix="Ladder-", dir=LEAN_PROJECT) as td:
        path = Path(td) / "LadderBind.lean"
        path.write_text(src)
        proc = subprocess.run([lake, "env", "lean", str(path)], cwd=LEAN_PROJECT,
                              capture_output=True, text=True, timeout=3600)
    out = proc.stdout + proc.stderr
    bad = {where.get(int(m[1]), where.get(int(m[1]) - 1)) for m in
           re.finditer(r"LadderBind\.lean:(\d+):\d+: error", out)}
    return ["verified" if (proc.returncode == 0 or i not in bad) else "FAILED"
            for i in range(len(rows))], out if proc.returncode else ""


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--points", type=int, default=40)
    p.add_argument("--no-lean", action="store_true")
    p.add_argument("--lake", default=os.environ.get("EML_LAKE", os.path.expanduser("~/.elan/bin/lake")))
    p.add_argument("--out", default=str(Path(__file__).with_name("ladder_operators_summary.json")))
    args = p.parse_args()
    mp.mp.dps = 50
    sys.setrecursionlimit(200_000)
    rng = random.Random(20261119)
    t0 = time.monotonic()
    status, diag = (["skipped"] * len(ROWS), "") if args.no_lean else lean_bindings(ROWS, args.lake)
    out = []
    print(f"{'rung':>4}  {'operator':28} {'tree':>6} {'DAG':>5}  {'max rel err':>11}  "
          f"{'amb':>3}  binding   domain")
    for (rung, label, tree, expr, thm, dom, target, samplers), st in zip(ROWS, status):
        worst, amb, amb_bad, fails = check(tree, target, samplers, args.points, rng)
        size, dag = internal_count(tree), vocab.dag_size(vocab.from_tree(tree))
        out.append(dict(rung=rung, operator=label, internals=size, dag=dag, lean_expr=expr,
                        lean_theorem=thm, domain=dom, max_rel_err=mp.nstr(worst, 3),
                        ambiguous_all_branches_agree=amb - amb_bad,
                        ambiguous_disagree=amb_bad, eval_failures=fails, binding=st))
        print(f"{rung:>4}  {label:28} {size:>6} {dag:>5}  {mp.nstr(worst, 3):>11}  {amb:>3}  "
              f"{st:9} {dom}" + (f"  [{amb_bad} amb-bad, {fails} fail]" if amb_bad or fails else ""),
              flush=True)
    sizes = {n: internal_count(LD.gamma_seq(X, n)) for n in range(2, 7)}
    summary = dict(points=args.points, seconds=round(time.monotonic() - t0, 1),
                   gamma_family_sizes=sizes, rows=out)
    Path(args.out).write_text(json.dumps(summary, indent=1) + "\n")
    if diag:
        print(diag[-4000:])
    print(f"\nwrote {args.out} ({summary['seconds']}s)")


if __name__ == "__main__":
    main()
