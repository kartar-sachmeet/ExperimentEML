"""Primal and dual: derivatives of EML circuits, and Lie groups with their algebras.

Part A, primal/dual passes (``eml.dual``) on the transformer circuits
(``eml.transformer``):
  * GELU'(x) by a forward (tangent) pass and by a reverse (adjoint) pass,
    against the analytic derivative of the tanh form;
  * the symbolic derivative tree of the compact GELU circuit (``d/dx`` as an EML
    tree), against the forward pass;
  * softmax Jacobian columns (forward) against ``diag(s) - s s^T``;
  * a whole pre-LN block (44 inputs, total arithmetic): the gradient of
    ``<w, block(x)>`` by one reverse pass, checked against forward passes by the
    transposition identity ``<w, J v> = <J^T w, v>`` for random ``v``.

Part B, groups from circuits and algebras from dual numbers (``eml.lie``):
  * su(n), n = 2..6: every one-parameter subgroup ``exp(i t lambda_k)`` as an EML
    circuit, against Arb's certified matrix exponential; generators recovered as
    ``U^dagger U'``; all structure constants ``f_abc`` recovered from brackets of
    circuits, against the matrices;
  * random SU(n) elements as products of the 35 (for n = 6) circuits: unitarity
    and ``det = 1`` as Arb balls;
  * SO(2) from its circuit; SO(3) from SU(2) by the double cover, its so(3)
    generators by dual numbers, and ``[L_i, L_j] = eps_ijk L_k``.

All values are Arb balls (python-flint); every reported error is an upper bound.

    .venv/bin/python experiments/lie_dual.py
"""
from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.setrecursionlimit(200_000)

from flint import acb, acb_mat, arb, ctx                              # noqa: E402

from eml import dual as DU, lie as Lg, transformer as T              # noqa: E402
from experiments import transformer_circuits as TC                   # noqa: E402

PREC = 200
OUT = Path(__file__).with_name("lie_dual_summary.json")


def ub(z) -> float:
    return float(abs(z).upper())


def at_prec(prec):
    class _P:
        def __enter__(self):
            self.old, ctx.prec = ctx.prec, prec

        def __exit__(self, *a):
            ctx.prec = self.old
    return _P()


# ------------------------------------------------------------------ part A: primal / dual

def gelu_prime(x: arb) -> arb:
    k = (arb(2) / arb.pi()).sqrt()
    c = arb(44715) / 10 ** 6
    u = k * (x + c * x ** 3)
    th = u.tanh()
    return (1 + th) / 2 + x * (1 - th * th) * k * (1 + 3 * c * x * x) / 2


def part_gelu():
    rows = []
    for arith, add in (("compact", "real"), ("total", "total")):
        x = T.inp(0)
        cp = T.Compiled([T.Ops(add, arith).gelu(x)])
        known = cp.constants(PREC)
        r = cp.roots[0]
        worst_f = worst_r = 0.0
        for xv in (-2.5, -0.75, 0.3, 1.1, 3.0):
            with at_prec(PREC):
                xa = acb(arb(xv))
                want = gelu_prime(arb(xv))
            _, dv, _ = DU.forward(cp.c, PREC, {T.INPUT_BASE: xa}, {T.INPUT_BASE: 1}, known=known,
                                  only=cp.dep_nodes)
            _, adj = DU.reverse(cp.c, PREC, {T.INPUT_BASE: xa}, {r: 1}, known=known, only=cp.dep_nodes)
            with at_prec(PREC):
                worst_f = max(worst_f, ub(dv[r] - want))
                worst_r = max(worst_r, ub(adj[T.INPUT_BASE] - want))
        rows.append({"circuit": f"GELU, {arith}", "gates": cp.gates,
                     "forward_vs_analytic": worst_f, "reverse_vs_analytic": worst_r})
    # symbolic derivative tree of the compact GELU circuit
    from eml.circuit import Circuit
    x = T.inp(0)
    g = T.Ops("real", "compact").gelu(x)
    dtree = DU.derivative_tree(g, x.id)
    cg, cd = T.Compiled([g]), T.Compiled([dtree])
    worst = 0.0
    for xv in (-2.5, -0.75, 0.3, 1.1, 3.0):
        with at_prec(PREC):
            xa = acb(arb(xv))
        _, dv, _ = DU.forward(cg.c, PREC, {T.INPUT_BASE: xa}, {T.INPUT_BASE: 1},
                              known=cg.constants(PREC), only=cg.dep_nodes)
        (val,), _ = cd.evaluate({"v0": xv}, PREC)
        with at_prec(PREC):
            worst = max(worst, ub(val - dv[cg.roots[0]]))
    rows.append({"circuit": "d/dx GELU as an EML tree (compact gadgets)", "gates": cd.gates,
                 "source_gates": cg.gates, "tree_vs_forward": worst})
    return rows


def part_softmax(n=4):
    xs = [T.inp(i) for i in range(n)]
    cp = T.Compiled(T.Ops("total", "total").softmax(xs))
    known = cp.constants(PREC)
    vals = [0.3, -1.2, 2.0, 0.5][:n]
    env = {T.INPUT_BASE + i: v for i, v in enumerate(vals)}
    with at_prec(PREC):
        enva = {k: acb(arb(v)) for k, v in env.items()}
        e = [arb(v).exp() for v in vals]
        s = sum(e[1:], e[0])
        sm = [ei / s for ei in e]
    worst = 0.0
    for j in range(n):
        _, dv, _ = DU.forward(cp.c, PREC, enva, {T.INPUT_BASE + j: 1}, known=known, only=cp.dep_nodes)
        with at_prec(PREC):
            for i, r in enumerate(cp.roots):
                want = sm[i] * ((1 if i == j else 0) - sm[j])
                worst = max(worst, ub(dv[r] - want))
    return {"circuit": f"softmax, n = {n}, total", "gates": cp.gates, "jacobian_vs_analytic": worst}


def part_block(trials=3):
    rng = random.Random(11)
    I = TC.Inputs()
    roots, _ = TC.build_block(I, rng, T.Ops("total", "total"))
    roots = TC.flat(roots)
    cp = T.Compiled(roots)
    prec = 512                                 # the total block needs > 256 bits (deep exp/Log chains)
    known = cp.constants(prec)
    with at_prec(prec):
        env = {T.INPUT_BASE + int(k[1:]): acb(arb(float(v))) for k, v in I.env.items()}
    w = [rng.uniform(-1, 1) for _ in roots]
    t0 = time.perf_counter()
    _, grad = DU.reverse(cp.c, prec, env, {r: wi for r, wi in zip(cp.roots, w)}, known=known,
                         only=cp.dep_nodes)
    t_rev = time.perf_counter() - t0
    worst, t_fwd = 0.0, 0.0
    for _ in range(trials):
        v = {k: rng.uniform(-1, 1) for k in env}
        t0 = time.perf_counter()
        _, dv, _ = DU.forward(cp.c, prec, env, v, known=known, only=cp.dep_nodes)
        t_fwd += time.perf_counter() - t0
        with at_prec(prec):
            jv = sum((wi * dv[r] for wi, r in zip(w, cp.roots)), acb(0))
            jtw = sum((grad.get(k, acb(0)) * v[k] for k in env), acb(0))
            worst = max(worst, ub(jv - jtw))
    return {"circuit": "pre-LN block, seq 2, d 2, d_ff 4, total", "gates": cp.gates, "inputs": len(env),
            "gradient_entries": len(grad), "transposition_identity_max_diff": worst,
            "reverse_pass_s": round(t_rev, 3), "forward_pass_s": round(t_fwd / trials, 3), "prec_bits": prec}


# ------------------------------------------------------------------ part B: groups and algebras

def part_sun(n, t0=0.7, seed=5):
    t = time.perf_counter()
    gens = Lg.gell_mann(n)
    circ = [Lg.MatrixCircuit(Lg.one_parameter(n, g)) for g in gens]
    lam = [Lg.gell_mann_matrix(n, g, PREC) for g in gens]
    worst_u = worst_x = 0.0
    for mc, l in zip(circ, lam):
        X, U, _ = Lg.generator(mc, t0, PREC)
        with at_prec(PREC):
            ref = (acb(0, 1) * acb(arb(t0)) * l).exp()
            worst_u = max(worst_u, Lg.max_abs(U - ref))
            worst_x = max(worst_x, Lg.max_abs(X - acb(0, 1) * l))
    fc, fm, worst_f = Lg.structure_constants(n, t0, PREC)
    # a random group element as the product of every one-parameter circuit
    rng = random.Random(seed)
    with at_prec(PREC):
        U = acb_mat([[1 if i == j else 0 for j in range(n)] for i in range(n)])
    for mc in circ:
        Uk, _ = mc.at(rng.uniform(0.2, 1.3), PREC)
        with at_prec(PREC):
            U = U * Uk
    with at_prec(PREC):
        eye = acb_mat([[1 if i == j else 0 for j in range(n)] for i in range(n)])
        unit = Lg.max_abs(U * Lg.dagger(U) - eye)
        det = ub(U.det() - 1)
    gates = sum(mc.gates() for mc in circ)
    return {"group": f"SU({n})", "generators": len(gens), "circuit_gates_total": gates,
            "subgroup_vs_arb_expm": worst_u, "generator_recovery": worst_x,
            "structure_constants_max_diff": worst_f, "nonzero_f_ordered_a_lt_b": len(fm),
            "random_element_unitarity": unit, "random_element_det_minus_1": det,
            "seconds": round(time.perf_counter() - t, 2)}


def part_rotations(t0=0.7):
    out = {}
    mc = Lg.MatrixCircuit(Lg.rotation2())
    R, dR = mc.at(t0, PREC)
    with at_prec(PREC):
        J = Lg.dagger(R) * dR                         # R^T R' for real R
        out["SO(2)"] = {"gates": mc.gates(), "generator_vs_J": Lg.max_abs(J - acb_mat([[0, -1], [1, 0]])),
                        "orthogonality": Lg.max_abs(R * R.transpose() - acb_mat([[1, 0], [0, 1]]))}
    # SO(3) from SU(2): R(t) = Ad(U_k(t)); generators L_k = R^T R' from dual numbers
    Ls, worst_o = [], 0.0
    for g in Lg.gell_mann(2):
        mc2 = Lg.MatrixCircuit(Lg.one_parameter(2, g))
        U, dU = mc2.at(t0, PREC)
        Rk = Lg.adjoint_so3(U, PREC)
        with at_prec(PREC):
            # d/dt Ad(U) = tr(s_i (U' s_j U^dag + U s_j U'^dag))/2
            from flint import acb_mat as M
            s = [M([[0, 1], [1, 0]]), M([[0, acb(0, -1)], [acb(0, 1), 0]]), M([[1, 0], [0, -1]])]
            dR = M([[(s[i] * (dU * s[j] * Lg.dagger(U) + U * s[j] * Lg.dagger(dU))).trace() / 2
                     for j in range(3)] for i in range(3)])
            Ls.append(Rk.transpose() * dR)
            worst_o = max(worst_o, Lg.max_abs(Rk * Rk.transpose() - M([[1, 0, 0], [0, 1, 0], [0, 0, 1]])))
    with at_prec(PREC):
        from flint import acb_mat as M
        eps = lambda i, j, k: ((i - j) * (j - k) * (k - i)) // 2          # noqa: E731  Levi-Civita on 0..2
        G = [M([[-eps(k, i, j) for j in range(3)] for i in range(3)]) for k in range(3)]
        c = Ls[0][2, 1] / G[0][2, 1]                                     # the scale, read off the data
        scale_dev = max(Lg.max_abs(Ls[k] - c * G[k]) for k in range(3))
        worst_b = 0.0
        for i in range(3):
            for j in range(3):
                br = Ls[i] * Ls[j] - Ls[j] * Ls[i]
                want = sum((c * eps(i, j, k) * Ls[k] for k in range(3)), M(3, 3))
                worst_b = max(worst_b, Lg.max_abs(br - want))
    out["SO(3) via SU(2)"] = {"orthogonality": worst_o, "scale_c": c.real.str(12, radius=False),
                              "L_k_minus_c_G_k": scale_dev, "bracket_identity": worst_b,
                              "note": "L_k = R^T R' from dual numbers on the SU(2) circuits; R = Ad(exp(i t sigma_k)) "
                                      "turns by 2t, so L_k = c G_k with |c| = 2 and [L_i, L_j] = c eps_ijk L_k"}
    return out, Ls


def main():
    t0 = time.monotonic()
    report = {"precision_bits": PREC}
    print("Part A: primal and dual passes", flush=True)
    report["gelu"] = part_gelu()
    for r in report["gelu"]:
        print("  ", r, flush=True)
    report["softmax"] = part_softmax()
    print("  ", report["softmax"], flush=True)
    report["block"] = part_block()
    print("  ", report["block"], flush=True)
    print("Part B: groups from circuits, algebras from dual numbers", flush=True)
    report["sun"] = []
    for n in range(2, 7):
        r = part_sun(n)
        report["sun"].append(r)
        print(f"   {r['group']}: {r['generators']} generators, {r['circuit_gates_total']:,} gates; "
              f"|U - expm| {r['subgroup_vs_arb_expm']:.1e}; |X - i lambda| {r['generator_recovery']:.1e}; "
              f"f_abc diff {r['structure_constants_max_diff']:.1e} ({r['nonzero_f_ordered_a_lt_b']} nonzero); "
              f"random element |UU*-I| {r['random_element_unitarity']:.1e}, |det-1| "
              f"{r['random_element_det_minus_1']:.1e}  ({r['seconds']} s)", flush=True)
    rot, Ls = part_rotations()
    report["rotations"] = rot
    print("  ", rot, flush=True)
    report["seconds"] = round(time.monotonic() - t0, 1)
    OUT.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
