"""Can apply bring down our circuits?  Sums, the Riemann (Lagarias) family, Γ
and integration as one EML step map iterated (``eml.apply.Program``).

    .venv/bin/python experiments/apply_compression.py

For each case: the previous flat circuit (or the expanded program where none
existed), the program's description size (step + init + readout gates + apply
nodes), the gates it executes, and the value, all in Arb.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from flint import arb, ctx                     # noqa: E402

from eml import compact as C, ladder as LD, rh, transformer as T      # noqa: E402
from eml.apply import Program, apply_nodes     # noqa: E402
from eml.circuit import Circuit                # noqa: E402
from eml.operators import substitute_tree      # noqa: E402
from eml.constants import log_template as L    # noqa: E402
from eml.tree import Leaf, var                 # noqa: E402

HERE = Path(__file__).resolve().parent
ONE = Leaf(0)
sys.setrecursionlimit(50_000)     # rh.gap_t builds unary integers (e - k chains) recursively


def gates(t) -> int:
    c = Circuit()
    r = c.from_tree(t)
    return sum(1 for i in c.reachable(r) if c.left[i] >= 0)


def digits(ball, ref) -> float:
    err = abs(ball - ref)
    u = float(err.upper())
    return float("inf") if u == 0 else -math.log10(u)


# ------------------------------------------------------------------ Ramanujan

def ramanujan(K: int) -> Program:
    """Terms by their ratio: t_{k} = t_{k-1} (4k-3)(4k-2)(4k-1)(4k) / (k^4 396^4)."""
    ops = T.Ops("real", "compact")
    s, t, k = T.inp(0), T.inp(1), T.inp(2)          # k is the index of the next term
    num = ops.mul(ops.mul(ops.sub(ops.mul(T.const(4), k), T.const(3)), ops.sub(ops.mul(T.const(4), k), T.const(2))),
                  ops.mul(ops.sub(ops.mul(T.const(4), k), ONE), ops.mul(T.const(4), k)))
    k2 = ops.mul(k, k)
    den = ops.mul(ops.mul(k2, k2), T.const(396 ** 4))
    t_new = ops.mul(t, ops.div(num, den))
    s_new = ops.add(s, ops.mul(t_new, ops.add(T.const(1103), ops.mul(T.const(26390), k))))
    step = {s.id: s_new, t.id: t_new, k.id: ops.add(k, ONE)}
    init = {s.id: T.const(1103), t.id: ONE, k.id: ONE}
    readout = ops.div(T.const(9801), ops.mul(ops.mul(T.const(2), ops.sqrt(T.const(2))), s))
    return Program(step, init, readout, K - 1, name=f"Ramanujan pi_{K}")


def case_ramanujan():
    prev = json.load(open(HERE / "ramanujan_pi_summary.json"))["rows"]
    out = []
    for K in (2, 6, 30):
        p = ramanujan(K)
        t0 = time.time()
        prec = int(8 * K * 3.33 + 200)
        val, _ = p.run({}, prec)
        old, ctx.prec = ctx.prec, prec
        try:
            d = digits(val, arb.pi())
        finally:
            ctx.prec = old
        before = {r["way"]: r for r in prev if r["K"] == K}
        row = {"K": K, "digits_of_pi": round(d, 2), "previous_structural_gates": before["structural"]["dag_gates"],
               "previous_compiler_gates": before["compiler"]["dag_gates"],
               "previous_digits": before["structural"]["digits_of_pi"],
               "step_gates": p.step_gates(), "description": p.description_size(), "apply_nodes": apply_nodes(p.count),
               "executed": p.executed_gates(), "expanded_flat_gates": p.flat_gates(),
               "seconds": round(time.time() - t0, 2)}
        out.append(row)
        print(f"   pi_{K}: {d:.2f} digits (before {row['previous_digits']}); description {row['description']:,} "
              f"(step {row['step_gates']}, {row['apply_nodes']} apply) vs before {row['previous_structural_gates']:,} "
              f"structural / {row['previous_compiler_gates']:,} compiler; executed {row['executed']:,}; "
              f"expanded flat {row['expanded_flat_gates']:,}", flush=True)
    return out


# ------------------------------------------------------------------ Riemann (Lagarias)

N_PARAM = T.inp(10)


def lagarias(n: int) -> Program:
    """sigma(n) = sum_d d [d | n], [d | n] = floor(n/d) - floor((n-1)/d) (exact);
    H_n = sum 1/d.  One step for every n (n is an input); n iterations."""
    ops = T.Ops()
    d, sg, h = T.inp(0), T.inp(1), T.inp(2)
    nl = N_PARAM
    ind = ops.sub(LD.floor(ops.div(nl, d)), LD.floor(ops.div(ops.sub(nl, ONE), d)))
    step = {d.id: ops.add(d, ONE), sg.id: ops.add(sg, ops.mul(d, ind)), h.id: ops.add(h, ops.div(ONE, d))}
    init = {d.id: ONE, sg.id: T.const(0), h.id: T.const(0)}
    readout = ops.sub(ops.add(h, ops.mul(ops.exp(h), L(h))), sg)
    return Program(step, init, readout, n, params=(nl.id,), name=f"Lagarias L_{n}")


def case_riemann():
    out = []
    for n in (4, 8, 16, 32, 64):
        t0 = time.time()
        p = lagarias(n)
        val, _ = p.run({N_PARAM.id: n}, 512)
        want = rh.lagarias_value(n, 60)
        prev_gap = gates(rh.gap_t(n))
        row = {"n": n, "sigma": rh.sigma(n), "L_n": str(val.real.mid().str(15, radius=False)),
               "matches_reference": abs(complex(val.mid()) - complex(want)) < 1e-30,
               "previous_gap_tree_gates": prev_gap, "step_gates": p.step_gates(),
               "description": p.description_size(), "apply_nodes": apply_nodes(n),
               "executed": p.executed_gates(), "seconds": round(time.time() - t0, 2)}
        out.append(row)
        print(f"   n={n}: L_n = {row['L_n']} (matches {row['matches_reference']}); description {row['description']:,} "
              f"vs previous G_n circuit {prev_gap:,}; executed {row['executed']:,}", flush=True)
    return out


# ------------------------------------------------------------------ Gamma

def gamma_program(m: int) -> Program:
    """``ladder.gamma_step`` in (s, n, P) = (x, y, z), moved onto input leaves by apply."""
    S, N, P = T.inp(0), T.inp(1), T.inp(2)
    sigma = {var("x").id: S, var("y").id: N, var("z").id: P}
    step = {P.id: substitute_tree(LD.gamma_step(), sigma), N.id: C.plus_one_tree(N)}
    init = {P.id: C.reciprocal_tree(C.mul_tree(S, C.plus_one_tree(S))), N.id: ONE}
    return Program(step, init, P, m, params=(S.id,), name=f"Gamma, {m} steps")


def case_gamma(s=2.5):
    out = []
    for m in (7, 32, 128, 1024):
        t0 = time.time()
        p = gamma_program(m)
        val, _ = p.run({T.inp(0).id: s}, 256)
        g = complex(val.mid()).real
        # the flat family of the same accuracy: gammaSeq(s, n) = n^s n!/(s(s+1)...(s+n))
        cands = {n: float(mp.mpf(n) ** s * mp.factorial(n) / mp.rf(s, n + 1)) for n in (m, m + 1)}
        match = min(cands, key=lambda n: abs(cands[n] - g))
        # gamma_seq writes n! as a unary integer tree (5 n! - 1 gates): built up to n = 8
        flat = gates(LD.gamma_seq(var("x"), match)) if match <= 8 else None
        row = {"steps": m, "value": g, "gamma": float(mp.gamma(s)), "rel_error_vs_Gamma": abs(g / float(mp.gamma(s)) - 1),
               "equals_gammaSeq_n": match, "gammaSeq_diff": abs(cands[match] - g),
               "previous_flat_gammaSeq_gates": flat, "description": p.description_size(),
               "apply_nodes": apply_nodes(m), "executed": p.executed_gates(), "seconds": round(time.time() - t0, 2)}
        out.append(row)
        fl = f"{flat:,}" if flat else "about 5 n! = {} gates (not built)".format(mp.nstr(5 * mp.factorial(match), 3))
        row["previous_flat_estimate"] = None if flat else float(5 * mp.factorial(match))
        print(f"   {m} steps: {g:.12f} (Gamma({s}) = {row['gamma']:.12f}, rel {row['rel_error_vs_Gamma']:.1e}; "
              f"= gammaSeq({match}) to {row['gammaSeq_diff']:.1e}); description {row['description']:,} vs flat "
              f"gammaSeq {fl}; executed {row['executed']:,}", flush=True)
    return out


# ------------------------------------------------------------------ integration

def simpson(N: int) -> Program:
    """Composite Simpson for the integral of exp(-x^2) over [0, 1], N panels."""
    ops = T.Ops()
    S, x, w = T.inp(0), T.inp(1), T.inp(2)
    f = lambda u: ops.exp(ops.sub(T.const(0), ops.mul(u, u)))      # noqa: E731
    h = T.const(1, N)
    step = {S.id: ops.add(S, ops.mul(w, f(x))), x.id: ops.add(x, h), w.id: ops.sub(T.const(6), w)}
    init = {S.id: ONE, x.id: h, w.id: T.const(4)}
    readout = ops.mul(ops.div(h, T.const(3)), ops.add(S, f(ONE)))
    return Program(step, init, readout, N - 1, name=f"Simpson N={N}")


def case_integral():
    exact = mp.sqrt(mp.pi) / 2 * mp.erf(1)
    out = []
    for N in (8, 32, 128):
        t0 = time.time()
        p = simpson(N)
        val, _ = p.run({}, 512)
        v = mp.mpf(val.real.mid().str(40, radius=False))
        flat = p.flat_gates() if N <= 128 else None
        row = {"N": N, "value": mp.nstr(v, 20), "error_vs_erf": float(abs(v - exact)),
               "description": p.description_size(), "step_gates": p.step_gates(), "apply_nodes": apply_nodes(N - 1),
               "executed": p.executed_gates(), "flat_gates": flat, "arb_bits": p.last_prec,
               "seconds": round(time.time() - t0, 2)}
        out.append(row)
        print(f"   N={N}: {row['value']} (error vs sqrt(pi)/2 erf(1): {row['error_vs_erf']:.1e}); description "
              f"{row['description']:,} vs flat {flat:,}; executed {row['executed']:,}", flush=True)
    return out


def main():
    t0 = time.time()
    print("Ramanujan's series (sum): one term-ratio step")
    r1 = case_ramanujan()
    print("Riemann / Lagarias: sigma by a floor indicator, H_n, one step for every n")
    r2 = case_riemann()
    print("Gamma: the certified recurrent step (ladder.gamma_step)")
    r3 = case_gamma()
    print("Integration: composite Simpson for exp(-x^2) on [0, 1]")
    r4 = case_integral()
    out = {"ramanujan": r1, "riemann_lagarias": r2, "gamma": r3, "integral": r4,
           "description_size": "gates of step + init + readout circuits + apply nodes (binary composition chain)",
           "executed": "count x step gates + init + readout", "seconds": round(time.time() - t0, 1)}
    (HERE / "apply_compression_summary.json").write_text(json.dumps(out, indent=1))
    print(f"wrote {HERE / 'apply_compression_summary.json'} ({out['seconds']} s)")


if __name__ == "__main__":
    main()
