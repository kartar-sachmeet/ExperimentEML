"""Quantum operators on EML states: the non-commutative layer above ``eml``.

    .venv/bin/python experiments/quantum_operators.py

1. ``[X, d/dx] = -1`` (so ``[X, P] = i``) and the Weyl relation, on states that are
   EML trees, at points including ``x = 0``.
2. The harmonic oscillator: ``psi_n = (x - d/dx)^n exp(-x^2/2)``; checks
   ``H psi_n = (n + 1/2) psi_n``, ``psi_n = H_n(x) exp(-x^2/2)`` (Hermite, 50 digits),
   ``a psi_0 = 0`` and ``[a, a+] = 1``.
3. Qubits: gates are linear substitutions, circuits are compositions (``@``).
   ``XZ = -ZX``, ``HZH = X``, the Bell state from ``CNOT (H (x) I) |00>``, and
   CHSH: ``2 sqrt 2`` with non-commuting observables (Tsirelson), at most 2 with
   commuting ones (the classical bound).
4. ``compile`` is a homomorphism for apply: compiling ``f(g)`` gives the same
   circuit as substituting the compiled ``g`` into the compiled ``f``.

Every number is an Arb ball from the compiled EML circuit (total real
arithmetic, ``Compiled.evaluate``); Lean: ``lean/EML/Operators.lean``.
"""
from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from flint import acb, acb_mat, arb, ctx      # noqa: E402

from eml import operators as O, transformer as T      # noqa: E402
from eml.circuit import Circuit                       # noqa: E402

HERE = Path(__file__).resolve().parent
PREC = 256
POINTS = (-1.7, -0.4, 0.0, 0.9, 2.3)
MAX_PREC_OSC = 1 << 15        # total multiplication exponentiates its factors


def ub(z) -> float:
    return float(abs(z).upper())


def big(z) -> float:
    return max(1.0, float(abs(z).upper()))


def part1():
    x = O.X_VAR
    states = {
        "exp(-x^2/2)": O.GROUND,
        "x^3 - 2x + 1/3": x * x * x - 2 * x + O.const(1) / 3,
        "exp(x) / (1 + x^2)": O.exp(x) / (1 + x * x),
        # a raw gate as the state; exp(e^x) would overflow total multiplication,
        # which exponentiates its factors (e^(e^2.3) ~ 21,000 needs > 2,048 bits)
        "raw gate eml(x, x^2 + 1)": O.gate(x, x * x + 1),
    }
    rows = []
    for name, f in states.items():
        ccr = O.add(O.sub(O.X(O.D(f)), O.D(O.X(f))), f)                     # [X, D] f + f
        a, b = O.var("a"), O.var("b")
        lhs = O.translate(O.boost(f, b), a)                                   # T_a B_b f
        rhs = O.mul(O.exp(O.neg(O.mul(a, b))), O.boost(O.translate(f, a), b))  # e^{-ab} B_b T_a f
        weyl = O.sub(lhs, rhs)
        worst_ccr = worst_weyl = 0.0
        t0 = time.time()
        for xv in POINTS:
            (fv, c, w), cp, _ = O.evaluate([f, ccr, weyl], {"x": xv, "a": 0.3, "b": -0.7})
            worst_ccr = max(worst_ccr, ub(c) / big(fv))
            worst_weyl = max(worst_weyl, ub(w))
        rows.append({"state": name, "ccr_residual": worst_ccr, "weyl_residual": worst_weyl,
                     "gates": cp.gates, "seconds": round(time.time() - t0, 2)})
        print(f"   {name:34s} [X,D]f + f: {worst_ccr:.1e}   T_a B_b - e^(-ab) B_b T_a: {worst_weyl:.1e}"
              f"   ({cp.gates:,} gates)", flush=True)
    return rows


def part2(nmax=7):
    psi = O.oscillator_states(nmax)
    rows = []
    for n, p in enumerate(psi):
        t0 = time.time()
        res = O.sub(O.hamiltonian(p), O.mul(O.const(n) + O.const(1) / 2, p))
        comm = O.sub(O.sub(O.lower(O.raise_(p)), O.raise_(O.lower(p))), p)     # [a, a+] p - p
        worst_h = worst_c = worst_herm = 0.0
        bits = 0
        for xv in POINTS:
            (v, r, c), cp, _ = O.evaluate([p, res, comm], {"x": xv}, max_prec=MAX_PREC_OSC)
            bits = max(bits, cp.last_prec)
            worst_h = max(worst_h, ub(r) / big(v))
            worst_c = max(worst_c, ub(c) / big(v))
            with mp.workdps(60):
                want = mp.hermite(n, xv) * mp.exp(-mp.mpf(xv) ** 2 / 2)
                got = mp.mpf(v.real.mid().str(55, radius=False))
                worst_herm = max(worst_herm, float(abs(got - want) / max(1, abs(want))))
        rows.append({"n": n, "H_residual": worst_h, "commutator_residual": worst_c, "hermite_diff": worst_herm,
                     "expr_ops": O.size(p), "gates_psi": T.Compiled([O.Compiler()(p)]).gates,
                     "max_arb_bits": bits, "seconds": round(time.time() - t0, 2)})
        print(f"   n={n}: H psi - (n+1/2) psi {worst_h:.1e}; [a,a+] psi - psi {worst_c:.1e}; "
              f"vs Hermite (60 digits) {worst_herm:.1e}; psi_n {rows[-1]['gates_psi']:,} gates; "
              f"up to {bits:,} bits; {rows[-1]['seconds']} s", flush=True)
    low = O.lower(O.GROUND)
    worst = max(ub(O.evaluate([low], {"x": xv})[0][0]) for xv in POINTS)
    print(f"   a psi_0 = 0: |a psi_0| <= {worst:.1e} at {len(POINTS)} points (x = 0 included)")
    return rows, worst


def lin_value(L: O.Linear):
    """The matrix of a linear map, read off by differentiation and evaluated in EML."""
    coeffs = [c for row in L.coefficients() for c in row]
    vals, _, _ = O.evaluate(coeffs, {})
    n = L.n
    return [[vals[i * n + j] for j in range(n)] for i in range(n)]


def max_diff(A, B):
    return max(ub(a - b) for ra, rb in zip(A, B) for a, b in zip(ra, rb))


def part3():
    Xg, Zg, Hg = O.Linear.matrix(O.X1), O.Linear.matrix(O.Z1), O.Linear.matrix(O.H1)
    XZ, ZX = lin_value(Xg @ Zg), lin_value(Zg @ Xg)
    anti = max(ub(a + b) for ra, rb in zip(XZ, ZX) for a, b in zip(ra, rb))
    comm = max(ub(a - b) for ra, rb in zip(XZ, ZX) for a, b in zip(ra, rb))
    HZH = lin_value(Hg @ Zg @ Hg)
    hzh = max_diff(HZH, [[acb(0), acb(1)], [acb(1), acb(0)]])
    print(f"   XZ + ZX = 0 to {anti:.1e} (XZ - ZX has an entry of size {comm:.3f});  HZH = X to {hzh:.1e}")

    prep = O.Linear.matrix(O.CNOT) @ O.Linear.matrix(O.kron(O.H1, O.I1))
    bell = prep([O.ONE, O.ZERO, O.ZERO, O.ZERO])
    bv, _, _ = O.evaluate(bell, {})
    old, ctx.prec = ctx.prec, PREC
    try:
        s2 = 1 / arb(2).sqrt()
        bell_err = max(ub(z - w) for z, w in zip(bv, (s2, 0, 0, s2)))
    finally:
        ctx.prec = old
    print(f"   CNOT (H x I) |00> = (|00> + |11>)/sqrt2 to {bell_err:.1e}")

    r = O.SQRT2 / 2
    Bp = [[r, r], [r, -r]]                       # (Z + X)/sqrt2
    Bm = [[r, -r], [-r, -r]]                     # (Z - X)/sqrt2
    quantum = (O.Z1, O.X1, Bp, Bm)
    classical = (O.Z1, O.Z1, O.Z1, O.Z1)        # one commuting (diagonal) family
    out = {}
    amps = [O.var(f"a{k}") for k in range(4)]
    for label, obs in (("non-commuting (Z, X; (Z+X)/sqrt2, (Z-X)/sqrt2)", quantum),
                       ("commuting (all Z)", classical)):
        S_bell = O.chsh(bell, *obs)
        (sb,), cp, _ = O.evaluate([S_bell], {})
        S_sym = O.chsh(amps, *obs)
        # the CHSH operator's matrix: S(psi) = psi^T B psi, B_jk = d^2 S / da_j da_k / 2
        second = [[O.derivative(O.derivative(S_sym, f"a{j}"), f"a{k}") for k in range(4)] for j in range(4)]
        bv2, _, _ = O.evaluate([e for row in second for e in row], {})
        old, ctx.prec = ctx.prec, PREC
        try:
            B = acb_mat([[bv2[4 * j + k] / 2 for k in range(4)] for j in range(4)])
            try:
                eig = sorted((float(e.real.mid()) for e in B.eig(multiple=True)), reverse=True)
                eig_how = "Arb (certified enclosures)"
            except ValueError:            # exact ties (a diagonal operator): Arb cannot isolate them
                M = mp.matrix([[mp.mpf(B[j, k].real.mid().str(40, radius=False)) for k in range(4)] for j in range(4)])
                eig = sorted((float(e) for e in mp.eigsy(M)[0]), reverse=True)
                eig_how = "mpmath eigsy on the ball midpoints (Arb cannot isolate repeated eigenvalues)"
        finally:
            ctx.prec = old
        rng = random.Random(11)
        best = -9.0
        comp = O.Compiler()
        cpS = T.Compiled([comp(S_sym)])
        for _ in range(200):
            v = [rng.gauss(0, 1) for _ in range(4)]
            nrm = sum(t * t for t in v) ** 0.5
            (val,), _ = cpS.evaluate(comp.env({f"a{k}": v[k] / nrm for k in range(4)}), PREC, target=1e-30)
            best = max(best, float(val.real.mid()))
        out[label] = {"S_bell": str(sb.real.mid().str(20, radius=False)), "S_bell_radius": float(sb.rad()),
                      "max_eigenvalue": eig[0], "eigenvalues": eig, "eigenvalues_by": eig_how,
                      "best_of_200_random_states": best, "gates_S": cpS.gates}
        print(f"   {label}: S(Bell) = {sb.real.mid().str(18, radius=False)}; largest eigenvalue of the CHSH "
              f"operator {eig[0]:.12f}; best of 200 random states {best:.6f}; S circuit {cpS.gates:,} gates")
    old, ctx.prec = ctx.prec, PREC
    print(f"   2 sqrt 2 = {(2 * arb(2).sqrt()).mid().str(18, radius=False)}")
    ctx.prec = old
    return {"XZ_plus_ZX": anti, "HZH_minus_X": hzh, "bell_state_error": bell_err, "chsh": out}


def part4():
    x, y = O.X_VAR, O.var("y")
    f = O.exp(x * x / 2) * x + O.log(x * x + 1)
    g = y * y + 3 * y + 1
    comp = O.Compiler()
    fused = comp(O.substitute(f, {"x": g}))
    ft, gt = comp(f), comp(g)
    composed = O.substitute_tree(ft, {comp.leaves["x"].id: gt})
    c = Circuit()
    same = c.from_tree(fused) == c.from_tree(composed)
    print(f"   compile(f(g)) and compiled f with compiled g substituted are the same circuit: {same}")
    return same


def main():
    t0 = time.time()
    print("1. [X, d/dx] = -1 and the Weyl relation (real form, boost B_b = exp(b x))")
    r1 = part1()
    print("2. Harmonic oscillator, psi_n = (x - d/dx)^n exp(-x^2/2)")
    r2, a0 = part2()
    print("3. Qubits: gates are substitutions, circuits are compositions")
    r3 = part3()
    print("4. apply is a homomorphism")
    r4 = part4()
    out = {"points": POINTS, "arithmetic": "eml.transformer.Ops() total real (exact at 0)",
           "evaluator": "eml.transformer.Compiled.evaluate (Arb, adaptive precision, constants audited)",
           "lean": "lean/EML/Operators.lean: hasDerivAt_eval, ccr, ccr_momentum, weyl, phase_is_gate, ground_state",
           "ccr_weyl": r1, "oscillator": r2, "a_psi0": a0, "qubits": r3, "apply_homomorphism": r4,
           "seconds": round(time.time() - t0, 1)}
    (HERE / "quantum_operators_summary.json").write_text(json.dumps(out, indent=1))
    print(f"wrote {HERE / 'quantum_operators_summary.json'} ({out['seconds']} s)")


if __name__ == "__main__":
    main()
