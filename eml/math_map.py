"""Extended mathematical map over EML: Quaternions (H) and non-elementary
special functions via ``apply`` (``@``) programs and ``Linear`` substitutions.

Plain ``eml(a, b) = exp(a) - Log(b)`` values live in C and commute, so no
plain EML tree equals the quaternion units ``j, k`` or multiplies non-commuting
matrices, and no single finite EML tree computes non-elementary functions such
as Lambert ``W``, ``erf``, ``zeta``, Bessel ``J_n``, or elliptic ``K(m)``.

This module bridges both gaps using the repo's exact certified primitives:
1. **Quaternions (H)**:
   - ``Quat``: 4-component symbolic quaternion over ``eml.operators.Expr``
     (``+``, ``-``, ``*``, ``conj``, ``inv``, ``div``, ``rotate``) compiled
     to 4-output total-real EML circuits;
   - ``quat_exp_tree`` / ``quat_log_tree``: quaternion exponential and logarithm
     compiled directly to EML circuits via ``eml.ladder`` (``sin_z``, ``cos_z``,
     ``arccos``) and ``eml.compact``;
   - ``Q_I, Q_J, Q_K``: quaternion multiplication as non-commuting
     ``eml.operators.Linear`` substitutions (``Q_I @ Q_J = Q_K``,
     ``Q_J @ Q_I = -Q_K``).
2. **Special functions via ``eml.apply.Program``**:
   - ``lambert_w_program`` (Halley iteration for ``W(x)``),
   - ``erf_program`` (term-ratio series),
   - ``zeta_program`` (alternating Dirichlet eta series for ``s > 1`` / ``s > 0``),
   - ``bessel_j_program`` (hypergeometric term-ratio series for ``J_n(x)``),
   - ``elliptic_k_program`` (quadratically convergent AGM for ``K(m)``).
"""
from __future__ import annotations

from dataclasses import dataclass

from eml import compact as C, ladder as LD, operators as O, transformer as T
from eml.apply import Program
from eml.constants import log_template as L
from eml.tree import EML, Leaf, Node

ONE = Leaf(0)
PARAM_LEAF = T.inp(10)
PARAM_ID = PARAM_LEAF.id


# ------------------------------------------------------------------ 1. Quaternions (H)

@dataclass(frozen=True)
class Quat:
    """A quaternion ``q0 + q1*i + q2*j + q3*k`` with ``eml.operators.Expr`` components."""
    q0: O.Expr
    q1: O.Expr
    q2: O.Expr
    q3: O.Expr

    @classmethod
    def vars(cls, prefix: str = "q") -> "Quat":
        return cls(*(O.var(f"{prefix}{i}") for i in range(4)))

    @classmethod
    def const(cls, q0, q1=0, q2=0, q3=0) -> "Quat":
        return cls(*(O.lift(v) for v in (q0, q1, q2, q3)))

    def as_tuple(self) -> tuple[O.Expr, O.Expr, O.Expr, O.Expr]:
        return (self.q0, self.q1, self.q2, self.q3)

    def __add__(self, o: "Quat") -> "Quat":
        return Quat(*(a + b for a, b in zip(self.as_tuple(), o.as_tuple())))

    def __sub__(self, o: "Quat") -> "Quat":
        return Quat(*(a - b for a, b in zip(self.as_tuple(), o.as_tuple())))

    def __neg__(self) -> "Quat":
        return Quat(*(-a for a in self.as_tuple()))

    def __mul__(self, o: "Quat") -> "Quat":
        a0, a1, a2, a3 = self.as_tuple()
        b0, b1, b2, b3 = o.as_tuple()
        return Quat(
            a0 * b0 - a1 * b1 - a2 * b2 - a3 * b3,
            a0 * b1 + a1 * b0 + a2 * b3 - a3 * b2,
            a0 * b2 - a1 * b3 + a2 * b0 + a3 * b1,
            a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0,
        )

    def conj(self) -> "Quat":
        return Quat(self.q0, -self.q1, -self.q2, -self.q3)

    def norm_sq(self) -> O.Expr:
        return self.q0 * self.q0 + self.q1 * self.q1 + self.q2 * self.q2 + self.q3 * self.q3

    def norm(self) -> O.Expr:
        return O.sqrt(self.norm_sq())

    def inv(self) -> "Quat":
        n2 = self.norm_sq()
        c = self.conj()
        return Quat(*(x / n2 for x in c.as_tuple()))

    def __truediv__(self, o: "Quat") -> "Quat":
        return self * o.inv()

    def rotate(self, p: "Quat") -> "Quat":
        """3D rotation ``q * p * q^{-1}``."""
        return self * p * self.inv()


# Left-multiplication by basis quaternions i, j, k as Linear substitutions on R^4.
Q_I = O.Linear.matrix([[0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 0, -1], [0, 0, 1, 0]])
Q_J = O.Linear.matrix([[0, 0, -1, 0], [0, 0, 0, 1], [1, 0, 0, 0], [0, -1, 0, 0]])
Q_K = O.Linear.matrix([[0, 0, 0, -1], [0, 0, -1, 0], [0, 1, 0, 0], [1, 0, 0, 0]])


def eval_quat(q: Quat, values: dict, prec: int = 256):
    """Compile ``q`` into one shared total-real EML circuit and evaluate in Arb balls."""
    balls, cp, _ = O.evaluate(list(q.as_tuple()), values, prec=prec)
    return balls, cp


def quat_exp_trees(q_nodes: tuple[Node, Node, Node, Node]) -> tuple[list[Node], int]:
    """``exp(q0 + v) = exp(q0) * (cos|v| + (sin|v| / |v|) * v)`` as EML trees
    for ``|v| > 0`` (using compact complex-safe trig gadgets and total real ops)."""
    q0, q1, q2, q3 = q_nodes
    ops = T.Ops("real", "compact")
    v2 = ops.add(ops.add(ops.mul(q1, q1), ops.mul(q2, q2)), ops.mul(q3, q3))
    r = ops.sqrt(v2)
    e0 = EML(q0, ONE)
    cr = LD.cos_z(r)
    sr_over_r = ops.div(LD.sin_z(r), r)
    scale = ops.mul(e0, sr_over_r)
    roots = [ops.mul(e0, cr), ops.mul(scale, q1), ops.mul(scale, q2), ops.mul(scale, q3)]
    return roots, T.Compiled(roots).gates


def quat_log_trees(q_nodes: tuple[Node, Node, Node, Node]) -> tuple[list[Node], int]:
    """``log(q0 + v) = ln|q| + (arccos(q0/|q|) / |v|) * v`` as EML trees
    for ``|v| > 0`` and ``|q0| < |q|``."""
    q0, q1, q2, q3 = q_nodes
    ops = T.Ops("real", "compact")
    v2 = ops.add(ops.add(ops.mul(q1, q1), ops.mul(q2, q2)), ops.mul(q3, q3))
    vr = ops.sqrt(v2)
    qnorm = ops.sqrt(ops.add(ops.mul(q0, q0), v2))
    ang = LD.arccos(ops.div(q0, qnorm))
    scale = ops.div(ang, vr)
    roots = [L(qnorm), ops.mul(scale, q1), ops.mul(scale, q2), ops.mul(scale, q3)]
    return roots, T.Compiled(roots).gates


# ------------------------------------------------------------------ 2. Special functions via @

def lambert_w_program(steps: int = 8) -> Program:
    """Principal Lambert ``W(x)`` for ``x > 0`` via Halley's cubic iteration:

        w_{k+1} = w_k - (w_k e^{w_k} - x) / (e^{w_k}(w_k + 1) - (w_k + 2)(w_k e^{w_k} - x)/(2(w_k + 1)))

    Initialized at ``w_0 = log(1 + x)``. Converges to > 50 digits in ~7 steps."""
    ops = T.Ops()
    w = T.inp(0)
    x = PARAM_LEAF
    ew = ops.exp(w)
    f = ops.sub(ops.mul(w, ew), x)
    wp1 = ops.add(w, ONE)
    wp2 = ops.add(w, T.const(2))
    fp = ops.mul(ew, wp1)
    corr = ops.div(ops.mul(wp2, f), ops.mul(T.const(2), wp1))
    denom = ops.sub(fp, corr)
    w_next = ops.sub(w, ops.div(f, denom))
    init = {w.id: L(ops.add(ONE, x))}
    return Program({w.id: w_next}, init, w, steps, params=(x.id,), name=f"Lambert W ({steps} steps)")


def erf_program(terms: int = 24) -> Program:
    """``erf(x) = (2/sqrt(pi)) * sum_{k=0}^{N-1} (-1)^k x^{2k+1} / (k! (2k+1))``
    by term ratio ``u_{k+1} = -u_k * x^2 / (k + 1)``, ``s_{k+1} = s_k + u_{k+1} / (2k + 3)``."""
    ops = T.Ops()
    s, u, k = T.inp(0), T.inp(1), T.inp(2)
    x = PARAM_LEAF
    x2 = ops.mul(x, x)
    kp1 = ops.add(k, ONE)
    u_next = ops.sub(T.const(0), ops.div(ops.mul(u, x2), kp1))
    two_kp3 = ops.add(ops.mul(T.const(2), k), T.const(3))
    s_next = ops.add(s, ops.div(u_next, two_kp3))
    step = {s.id: s_next, u.id: u_next, k.id: kp1}
    init = {s.id: x, u.id: x, k.id: T.const(0)}
    readout = ops.mul(ops.div(T.const(2), ops.sqrt(C.pi_compact_tree())), s)
    return Program(step, init, readout, terms, params=(x.id,), name=f"erf ({terms} terms)")


def zeta_program(terms: int = 50) -> Program:
    """Riemann zeta ``zeta(s)`` for real ``s > 1`` via partial Dirichlet sum
    ``sum_{k=1}^N k^{-s}`` plus Euler-Maclaurin tail
    ``N^{1-s}/(s - 1) - N^{-s}/2 + s / (12 * N^{s+1})``."""
    ops = T.Ops()
    acc, k = T.inp(0), T.inp(1)
    s_par = PARAM_LEAF
    term = ops.exp(ops.sub(T.const(0), ops.mul(s_par, L(k))))
    step = {
        acc.id: ops.add(acc, term),
        k.id: ops.add(k, ONE),
    }
    init = {acc.id: T.const(0), k.id: ONE}
    N = T.const(terms)
    lnN = L(N)
    n_neg_s = ops.exp(ops.sub(T.const(0), ops.mul(s_par, lnN)))
    n_1ms = ops.exp(ops.mul(ops.sub(ONE, s_par), lnN))
    n_smp1 = ops.div(n_neg_s, N)
    tail = ops.add(
        ops.sub(ops.div(n_1ms, ops.sub(s_par, ONE)), ops.div(n_neg_s, T.const(2))),
        ops.div(ops.mul(s_par, n_smp1), T.const(12)),
    )
    readout = ops.add(acc, tail)
    return Program(step, init, readout, terms, params=(s_par.id,), name=f"zeta EM ({terms} terms)")


def bessel_j_program(order: int = 0, terms: int = 20) -> Program:
    """Bessel function ``J_n(x)`` via its hypergeometric power series."""
    ops = T.Ops()
    s, u, k = T.inp(0), T.inp(1), T.inp(2)
    x = PARAM_LEAF
    half_x = ops.div(x, T.const(2))
    hx2 = ops.mul(half_x, half_x)
    kp1 = ops.add(k, ONE)
    den = ops.mul(kp1, ops.add(kp1, T.const(order)) if order else kp1)
    u_next = ops.sub(T.const(0), ops.div(ops.mul(u, hx2), den))
    step = {s.id: ops.add(s, u_next), u.id: u_next, k.id: kp1}
    # u_0 = (x/2)^order / order!
    u0 = ONE
    fact = 1
    for j in range(1, order + 1):
        u0 = ops.mul(u0, half_x)
        fact *= j
    if fact > 1:
        u0 = ops.div(u0, T.const(fact))
    init = {s.id: u0, u.id: u0, k.id: T.const(0)}
    return Program(step, init, s, terms, params=(x.id,), name=f"Bessel J_{order} ({terms} terms)")


def elliptic_k_program(steps: int = 8) -> Program:
    """Complete elliptic integral of the first kind ``K(m) = pi / (2 * AGM(1, sqrt(1 - m)))``
    for ``m < 1`` via quadratic AGM iteration."""
    ops = T.Ops()
    a, b = T.inp(0), T.inp(1)
    m = PARAM_LEAF
    step = {
        a.id: ops.div(ops.add(a, b), T.const(2)),
        b.id: ops.sqrt(ops.mul(a, b)),
    }
    init = {a.id: ONE, b.id: ops.sqrt(ops.sub(ONE, m))}
    readout = ops.div(C.pi_compact_tree(), ops.mul(T.const(2), a))
    return Program(step, init, readout, steps, params=(m.id,), name=f"Elliptic K ({steps} AGM steps)")
