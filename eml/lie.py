"""Lie groups and their algebras as EML circuits: SO(2), SU(2) -> SO(3), SU(n) up to SU(6).

The group is the *primal* object, its Lie algebra the *dual* (tangent) one, and
the exponential map connects them.  Here the bridge is built from EML circuits
and dual numbers (``eml.dual``):

* **Generators.** ``gell_mann(n)`` gives the ``n^2 - 1`` generalized Gell-Mann
  matrices ``lambda_k`` of ``su(n)`` (Hermitian, traceless, ``tr(l_a l_b) =
  2 delta_ab``): symmetric and antisymmetric off-diagonal pairs and diagonal ones.
* **One-parameter subgroups as EML circuits.** ``U_k(t) = exp(i t lambda_k)`` has
  a closed form for every generator: on the two-level block of an off-diagonal
  generator it is ``cos t`` / ``i sin t`` / ``+-sin t``, and for a diagonal one it
  is ``diag(exp(i c_j t))``.  Every entry is an EML tree in the input ``t``
  (``ladder.cos_z``, ``ladder.sin_z``, ``exp(i c t)``), on the gadgets' domains:
  ``t`` away from 0 and from the isolated zeros of ``cos`` / ``sin``.
* **Algebra from the group by dual numbers.** One forward pass with tangent
  ``dt = 1`` gives ``U_k(t0)`` and ``U_k'(t0)``; since ``U' = (i lambda_k) U``, the
  generator is ``X_k = U_k(t0)^dagger U_k'(t0)``.  The bracket follows from the
  adjoint action: ``d/ds U_a(s) X_b U_a(s)^dagger = U_a [X_a, X_b] U_a^dagger``,
  so ``[X_a, X_b] = U_a^dagger (U_a' X_b U_a^dagger + U_a X_b U_a'^dagger) U_a``,
  all at ``s0 != 0`` from circuit outputs.  Structure constants
  ``f_abc = -(i/4) tr([l_a, l_b] l_c)`` come out of the circuits and are
  compared with the matrices themselves.
* **Group elements.** ``U(theta) = prod_k U_k(theta_k)`` covers a neighbourhood
  of the identity in ``SU(n)`` (coordinates of the second kind); unitarity and
  ``det U = 1`` are checked as Arb balls, and each ``U_k(t)`` against Arb's
  certified matrix exponential.
* **Rotations.** ``SO(2)``: ``R(t) = exp(t J)`` with ``J = [[0, -1], [1, 0]]``.
  ``SO(3)`` as the image of ``SU(2)`` under ``R_ij = tr(sigma_i U sigma_j U^dagger)/2``
  (the double cover), with ``so(3)`` generators and ``[L_i, L_j] = eps_ijk L_k``.

What this is: the group-side entries are exact EML circuits of the parameters;
products of matrices are done in ball arithmetic on the circuit outputs, not
compiled into gates.  The exponential map of a *general* algebra element is not
built as one finite circuit here (it needs eigenvalues or a limit).
"""
from __future__ import annotations

from functools import lru_cache

from eml import compact as C, ladder as LD
from eml.circuit import Circuit
from eml.dual import forward
from eml.dictionary import _int
from eml.tree import EML, Leaf, Node

T_LEAF = 3                       # the variable z stands for the parameter t


# ------------------------------------------------------------------ the algebra

def gell_mann(n: int):
    """``[(name, kind, data)]``: kind ``"S"``/``"A"`` with ``(j, k)``, or ``"D"`` with ``l``."""
    out = []
    for j in range(n):
        for k in range(j + 1, n):
            out.append((f"S{j + 1}{k + 1}", "S", (j, k)))
            out.append((f"A{j + 1}{k + 1}", "A", (j, k)))
    for l in range(1, n):
        out.append((f"D{l}", "D", l))
    return out


def gell_mann_matrix(n: int, gen, prec: int):
    from flint import acb, acb_mat, arb, ctx
    old, ctx.prec = ctx.prec, prec
    try:
        M = [[acb(0)] * n for _ in range(n)]
        _, kind, data = gen
        if kind == "S":
            j, k = data
            M[j][k] = M[k][j] = acb(1)
        elif kind == "A":
            j, k = data
            M[j][k], M[k][j] = acb(0, -1), acb(0, 1)
        else:
            l = data
            c = (arb(2) / (l * (l + 1))).sqrt()
            for j in range(l):
                M[j][j] = acb(c)
            M[l][l] = acb(-l * c)
        return acb_mat(M)
    finally:
        ctx.prec = old


# ------------------------------------------------------------------ one-parameter subgroups as EML circuits

@lru_cache(maxsize=None)
def _diag_coeff(l: int, last: bool) -> Node:
    """``i c`` with ``c = sqrt(2/(l(l+1)))`` (times ``-l`` on the last diagonal slot)."""
    # l = 1 gives c = 1 exactly; sqrt_pos(1) would divide L(1) = 0, a point the
    # division gadget excludes.
    c = Leaf(0) if l == 1 else LD.sqrt_pos(C.div_tree(C.two_nine_tree(), _int(l * (l + 1))))
    if last:
        c = C.mul_tree(C.neg_nat_tree(l), c)
    return C.mul_tree(C.i_compact_tree(), c)


def one_parameter(n: int, gen) -> list:
    """``U(t) = exp(i t lambda)`` as an ``n x n`` table of EML trees in ``t``
    (``None`` for an exact 0, ``Leaf(0)`` for an exact 1)."""
    t = Leaf(T_LEAF)
    U = [[Leaf(0) if r == s else None for s in range(n)] for r in range(n)]
    _, kind, data = gen
    if kind in ("S", "A"):
        j, k = data
        cos, sin = LD.cos_z(t), LD.sin_z(t)
        U[j][j] = U[k][k] = cos
        if kind == "S":
            U[j][k] = U[k][j] = C.mul_tree(C.i_compact_tree(), sin)      # i sin t
        else:
            U[j][k] = sin                                              # sin t
            U[k][j] = C.mul_tree(C.neg_one_tree(), sin)                # -sin t
    else:
        l = data
        for j in range(l):
            U[j][j] = EML(C.mul_tree(_diag_coeff(l, False), t), Leaf(0))
        U[l][l] = EML(C.mul_tree(_diag_coeff(l, True), t), Leaf(0))
    return U


def rotation2() -> list:
    """``SO(2)``: ``R(t) = [[cos t, -sin t], [sin t, cos t]] = exp(t J)``."""
    t = Leaf(T_LEAF)
    cos, sin = LD.cos_z(t), LD.sin_z(t)
    return [[cos, C.mul_tree(C.neg_one_tree(), sin)], [sin, cos]]


class MatrixCircuit:
    """A table of EML trees compiled into one shared circuit."""

    def __init__(self, table: list):
        self.n = len(table)
        self.c = Circuit()
        memo: dict = {}
        self.ids = [[None if e is None else self.c.from_tree(e, memo) for e in row] for row in table]

    def gates(self) -> int:
        roots = [i for row in self.ids for i in row if i is not None]
        return sum(1 for i in self.c.reachable(*roots) if self.c.left[i] >= 0)

    def at(self, t0, prec: int):
        """``(U(t0), U'(t0))`` as Arb matrices, from one dual-number pass.  ``t0`` is
        taken exactly (a float is a dyadic rational; pass floats or ints)."""
        from flint import acb, acb_mat, arb, ctx
        old, ctx.prec = ctx.prec, prec
        try:
            t = acb(arb(t0))                    # exact at this precision
        finally:
            ctx.prec = old
        vals, dvals, _ = forward(self.c, prec, {T_LEAF: t}, {T_LEAF: 1})
        old, ctx.prec = ctx.prec, prec
        try:
            U = acb_mat([[acb(0) if i is None else vals[i] for i in row] for row in self.ids])
            dU = acb_mat([[acb(0) if i is None else dvals[i] for i in row] for row in self.ids])
            return U, dU
        finally:
            ctx.prec = old


def dagger(M):
    return M.conjugate().transpose()


def max_abs(M) -> float:
    return max(float(abs(M[i, j]).upper()) for i in range(M.nrows()) for j in range(M.ncols()))


# ------------------------------------------------------------------ algebra from the group

def generator(mc: MatrixCircuit, t0, prec: int):
    """``X = U(t0)^dagger U'(t0)``: the Lie-algebra element of the subgroup."""
    from flint import ctx
    U, dU = mc.at(t0, prec)
    old, ctx.prec = ctx.prec, prec           # flint rounds at the global precision
    try:
        return dagger(U) * dU, U, dU
    finally:
        ctx.prec = old


def bracket(a, b, t0, prec: int):
    """``[X_a, X_b]`` from the circuits only: ``X_b`` by dual numbers, then the
    derivative of the adjoint action of ``U_a`` at ``s0 = t0``."""
    from flint import ctx
    Xb, _, _ = generator(b, t0, prec)
    Ua, dUa = a.at(t0, prec)
    old, ctx.prec = ctx.prec, prec
    try:
        D = dUa * Xb * dagger(Ua) + Ua * Xb * dagger(dUa)
        return dagger(Ua) * D * Ua
    finally:
        ctx.prec = old


def structure_constants(n: int, t0, prec: int, pairs=None):
    """``f_abc`` from the circuits and from the matrices, with the largest
    difference; ``pairs`` restricts which ``(a, b)`` are computed."""
    from flint import acb, ctx
    gens = gell_mann(n)
    lam = [gell_mann_matrix(n, g, prec) for g in gens]
    circ = [MatrixCircuit(one_parameter(n, g)) for g in gens]
    pairs = pairs if pairs is not None else [(a, b) for a in range(len(gens)) for b in range(a + 1, len(gens))]
    old, ctx.prec = ctx.prec, prec
    try:
        quarter_i = acb(0, 1) / 4
        f_circ, f_mat, worst = {}, {}, 0.0
        for a, b in pairs:
            br = bracket(circ[a], circ[b], t0, prec)          # [X_a, X_b] = -[l_a, l_b]
            comm = lam[a] * lam[b] - lam[b] * lam[a]
            for cidx in range(len(gens)):
                fc = (quarter_i * (br * lam[cidx]).trace())       # -(i/4) tr(-[..] l_c)
                fm = -(quarter_i * (comm * lam[cidx]).trace())
                key = (gens[a][0], gens[b][0], gens[cidx][0])
                worst = max(worst, float(abs(fc - fm).upper()))
                if not fm.contains(0) or not fc.contains(0):
                    f_circ[key], f_mat[key] = fc, fm
        return f_circ, f_mat, worst
    finally:
        ctx.prec = old


# ------------------------------------------------------------------ SU(2) -> SO(3)

def adjoint_so3(U, prec: int):
    """``R_ij = tr(sigma_i U sigma_j U^dagger) / 2`` for ``U`` in ``SU(2)``."""
    from flint import acb, acb_mat, ctx
    old, ctx.prec = ctx.prec, prec
    try:
        s = [acb_mat([[0, 1], [1, 0]]), acb_mat([[0, acb(0, -1)], [acb(0, 1), 0]]),
             acb_mat([[1, 0], [0, -1]])]
        Ud = dagger(U)
        return acb_mat([[(s[i] * U * s[j] * Ud).trace() / 2 for j in range(3)] for i in range(3)])
    finally:
        ctx.prec = old
