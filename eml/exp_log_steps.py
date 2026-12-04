"""Exponential steps (Level 2) and Logarithmic steps (Level 3) in EML.

Completes the step-scale hierarchy above arithmetic (``k -> k + 1``) and
geometric (``x -> r * x``, additive in log-space):

1. **Exponential steps (geometric in log-space: ``ell -> p * ell``, i.e. ``x -> x^p``):**
   - ``exp_power_step(x, p)`` & ``iterated_square_power(x, m)``: ``x -> x^{2^m}``;
   - ``pi_borwein_quartic_program(steps=3)``: Borwein's quartic ``pi`` algorithm
     (quadruples digits per step -> > 45 digits in 3 steps);
   - ``jacobi_theta3_program(terms=10)``: quadratic-exponent series ``q^{n^2}``
     (unlocks Fungrim's #1 blocker ``JacobiTheta``);
   - ``dedekind_eta_pentagonal_program(terms=12)``: Euler's pentagonal theorem
     ``q^{1/24} sum (-1)^k q^{k(3k+-1)/2}`` (unlocks ``DedekindEta``);
   - ``carlson_rf_program(steps=8)`` & ``carlson_rc_program(steps=8)``: Carlson
     duplication ``(x,y,z) -> (x+lam, y+lam, z+lam)/4`` with 5th-order readout
     (unlocks ``CarlsonRF`` / ``CarlsonRC``).

2. **Logarithmic steps (dual of exponential steps: ``z -> Log(z)``, tower scale):**
   - ``LogLogReal``: double-logarithmic representation ``x = exp(sgn * exp(lam))``
     so exponential power steps ``x -> x^p`` become **addition** ``lam + ln(p)``
     (able to step through ``2^{2^20}`` without overflow);
   - ``omega_log_program(steps=25)`` & ``golden_log_program(steps=35)``:
     contractive right-slot logarithmic fixed-point steps in EML ``Program`` form.
"""
from __future__ import annotations

from dataclasses import dataclass

from eml import compact as C, geom_step as GS, operators as O, transformer as T
from eml.apply import Program
from eml.constants import log_template as L
from eml.tree import EML, Leaf, Node

ONE = Leaf(0)
PARAM_X = T.inp(10)
PARAM_Y = T.inp(11)
PARAM_Z = T.inp(12)


# ------------------------------------------------------------------ 1. Exponential steps

def exp_power_step(x: Node, p: Node) -> Node:
    """Exponential step ``x^p = exp(p * Log(x))`` (geometric scaling in log-space)."""
    return EML(C.mul_tree(p, L(x)), ONE)


def iterated_square_power(x: Node, m: int) -> Node:
    """``x^{2^m}`` in ``m`` exponential squaring steps (``x -> x^2``)."""
    cur = x
    for _ in range(m):
        cur = GS.geom_double(cur)
    return cur


def pi_borwein_quartic_program(steps: int = 3) -> Program:
    """Borwein's quartic ``pi`` algorithm: quadruples precision per step (3 steps > 45 digits)."""
    ops = T.Ops()
    y, a, p = T.inp(0), T.inp(1), T.inp(2)
    two = T.const(2)
    four = T.const(4)
    y2 = ops.mul(y, y)
    y4 = ops.mul(y2, y2)
    r = ops.sqrt(ops.sqrt(ops.sub(ONE, y4)))
    y_next = ops.div(ops.sub(ONE, r), ops.add(ONE, r))
    op_y = ops.add(ONE, y_next)
    op_y2 = ops.mul(op_y, op_y)
    op_y4 = ops.mul(op_y2, op_y2)
    poly = ops.add(op_y, ops.mul(y_next, y_next))
    a_next = ops.sub(ops.mul(a, op_y4), ops.mul(p, ops.mul(y_next, poly)))
    p_next = ops.mul(four, p)
    s2 = ops.sqrt(two)
    step = {y.id: y_next, a.id: a_next, p.id: p_next}
    init = {
        y.id: ops.sub(s2, ONE),
        a.id: ops.sub(T.const(6), ops.mul(four, s2)),
        p.id: T.const(8),
    }
    readout = ops.div(ONE, a)
    return Program(step, init, readout, steps, params=(), name=f"pi Borwein quartic ({steps} steps)")


def jacobi_theta3_program(terms: int = 10) -> Program:
    """Jacobi theta ``theta_3(0, q) = 1 + 2 * sum_{n=1}^terms q^{n^2}`` for ``0 < q < 1``.

    Uses the quadratic-exponent recurrence ``u_{n+1} = u_n * v_{n+1}``,
    ``v_{n+1} = v_n * q^2`` so terms shrink super-exponentially as ``q^{n^2}``.
    """
    ops = T.Ops()
    acc, u, v = T.inp(0), T.inp(1), T.inp(2)
    q = PARAM_X
    q2 = ops.mul(q, q)
    v_next = ops.mul(v, q2)
    u_next = ops.mul(u, v_next)
    step = {acc.id: ops.add(acc, u_next), u.id: u_next, v.id: v_next}
    init = {acc.id: q, u.id: q, v.id: q}
    readout = ops.add(ONE, ops.mul(T.const(2), acc))
    return Program(step, init, readout, terms - 1, params=(q.id,),
                   name=f"Jacobi theta_3(0, q) ({terms} terms)")


def dedekind_eta_pentagonal_program(terms: int = 12) -> Program:
    """``q^{-1/24} eta(tau) = prod_{n>=1} (1 - q^n)`` for ``0 < q < 1`` via Euler's
    pentagonal number theorem ``1 + sum_{k=1}^terms (-1)^k (q^{k(3k-1)/2} + q^{k(3k+1)/2})``.
    """
    ops = T.Ops()
    acc, u_neg, qk, step_q, sgn = (T.inp(i) for i in range(5))
    q = PARAM_X
    # At step k (initially k=1): u_neg = q^{k(3k-1)/2}, qk = q^k, step_q = q^{3k+1}
    # Next step (k -> k+1): u_neg' = u_neg * step_q, qk' = qk * q, step_q' = step_q * q^3
    q3 = ops.mul(q, ops.mul(q, q))
    q4 = ops.mul(q, q3)
    u_plus = ops.mul(u_neg, qk)
    term = ops.mul(sgn, ops.add(u_neg, u_plus))
    step = {
        acc.id: ops.add(acc, term),
        u_neg.id: ops.mul(u_neg, step_q),
        qk.id: ops.mul(qk, q),
        step_q.id: ops.mul(step_q, q3),
        sgn.id: ops.sub(T.const(0), sgn),
    }
    init = {
        acc.id: ONE,
        u_neg.id: q,
        qk.id: q,
        step_q.id: q4,
        sgn.id: C.neg_one_tree(),
    }
    # Full eta(tau) = q^{1/24} * acc
    q_1_24 = ops.exp(ops.div(L(q), T.const(24)))
    readout = ops.mul(q_1_24, acc)
    return Program(step, init, readout, terms, params=(q.id,),
                   name=f"Dedekind eta pentagonal ({terms} terms)")


def carlson_rf_program(steps: int = 8) -> Program:
    """Carlson symmetric elliptic integral ``R_F(x, y, z)`` for ``x, y, z > 0``.

    Duplication step ``lam = sqrt(x*y) + sqrt(y*z) + sqrt(z*x)``,
    ``(x, y, z) -> (x + lam, y + lam, z + lam) / 4`` (error shrinks as ``4^{-steps}``),
    followed by Carlson's 5th-order series correction (error ``< 1e-30`` in 8 steps).
    """
    ops = T.Ops()
    x, y, z = T.inp(0), T.inp(1), T.inp(2)
    px, py, pz = PARAM_X, PARAM_Y, PARAM_Z
    four = T.const(4)
    lam = ops.add(ops.add(ops.sqrt(ops.mul(x, y)), ops.sqrt(ops.mul(y, z))), ops.sqrt(ops.mul(z, x)))
    step = {
        x.id: ops.div(ops.add(x, lam), four),
        y.id: ops.div(ops.add(y, lam), four),
        z.id: ops.div(ops.add(z, lam), four),
    }
    init = {x.id: px, y.id: py, z.id: pz}

    A = ops.div(ops.add(ops.add(x, y), z), T.const(3))
    dx = ops.div(ops.sub(A, x), A)
    dy = ops.div(ops.sub(A, y), A)
    dz = ops.div(ops.sub(A, z), A)
    E2 = ops.sub(ops.mul(dx, dy), ops.mul(dz, dz))
    E3 = ops.mul(ops.mul(dx, dy), dz)
    E2_2 = ops.mul(E2, E2)
    poly = ops.add(
        ops.sub(ONE, ops.div(E2, T.const(10))),
        ops.add(
            ops.div(E3, T.const(14)),
            ops.sub(ops.div(E2_2, T.const(24)), ops.div(ops.mul(T.const(3), ops.mul(E2, E3)), T.const(44))),
        ),
    )
    readout = ops.div(poly, ops.sqrt(A))
    return Program(step, init, readout, steps, params=(px.id, py.id, pz.id),
                   name=f"Carlson R_F ({steps} dup steps)")


def carlson_rc_program(steps: int = 8) -> Program:
    """Carlson degenerate integral ``R_C(x, y) = R_F(x, y, y)`` for ``x >= 0, y > 0``."""
    ops = T.Ops()
    x, y = T.inp(0), T.inp(1)
    px, py = PARAM_X, PARAM_Y
    four = T.const(4)
    lam = ops.add(ops.mul(T.const(2), ops.sqrt(ops.mul(x, y))), y)
    step = {
        x.id: ops.div(ops.add(x, lam), four),
        y.id: ops.div(ops.add(y, lam), four),
    }
    init = {x.id: px, y.id: py}

    A = ops.div(ops.add(x, ops.mul(T.const(2), y)), T.const(3))
    s = ops.div(ops.sub(y, A), A)
    s2 = ops.mul(s, s)
    # 1 + 3*s^2/10 + s^3/7 + 3*s^4/8 + 9*s^5/22
    poly = ops.add(
        ONE,
        ops.mul(
            s2,
            ops.add(
                T.const(3, 10),
                ops.mul(s, ops.add(T.const(1, 7), ops.mul(s, ops.add(T.const(3, 8), ops.mul(s, T.const(9, 22)))))),
            ),
        ),
    )
    readout = ops.div(poly, ops.sqrt(A))
    return Program(step, init, readout, steps, params=(px.id, py.id),
                   name=f"Carlson R_C ({steps} dup steps)")


# ------------------------------------------------------------------ 2. Logarithmic steps & tower scale

@dataclass(frozen=True)
class LogLogReal:
    """Double-logarithmic tower representation ``x = exp(sgn_outer * exp(lam))``.

    In ``LogLogReal``, taking an exponential power step ``x -> x^p`` (``p > 0``)
    is **addition** ``lam -> lam + ln(p)``, allowing EML circuits to represent and
    advance super-exponential magnitudes like ``2^{2^20}`` without overflow.
    """
    sgn_outer: O.Expr  # +1 for |x| >= 1, -1 for 0 < |x| < 1
    lam: O.Expr        # ln(|ln(|x|)|)

    @classmethod
    def from_log_real(cls, ell: O.Expr, positive_ell: bool = True) -> "LogLogReal":
        return cls(O.ONE if positive_ell else O.const(-1), O.log(ell if positive_ell else -ell))

    @classmethod
    def from_gt_one(cls, x: O.Expr) -> "LogLogReal":
        return cls(O.ONE, O.log(O.log(x)))

    def pow_positive(self, p: O.Expr) -> "LogLogReal":
        """Exponential power step ``x -> x^p`` as addition ``lam + log(p)``."""
        return LogLogReal(self.sgn_outer, self.lam + O.log(p))

    def iterated_square(self, m: int) -> "LogLogReal":
        """``x -> x^{2^m}`` in one addition ``lam + m * log(2)``."""
        if m == 0:
            return self
        m_log2 = O.from_tree(C.mul_tree(T.const(m), L(T.const(2))))
        return LogLogReal(self.sgn_outer, self.lam + m_log2)

    def to_log_magnitude(self) -> O.Expr:
        """Return ``ln(|x|) = sgn_outer * exp(lam)`` (remains finite even for ``2^{2^20}``)."""
        return self.sgn_outer * O.exp(self.lam)


def omega_log_program(steps: int = 30) -> Program:
    """Contractive logarithmic right-slot step ``w_{k+1} = log(e^{w_k} - log(w_k) - w_k)``
    converging from ``w_0 = 1`` to ``Omega = W(1)`` (same fixed-point tree proved in
    ``EML.Rational.omega_fixed``).
    """
    ops = T.Ops()
    w = T.inp(0)
    # Wait: w_next = L(exp(w) - L(w) - w)? Careful: at w = 1, e - 0 - 1 = e - 1 > 0.
    # At w = Omega, exp(w) = 1/w, wait: in EML.Rational, omega_fixed is log(exp(z) - log(z) - z)?
    # No! Let's check: exp(Omega) - log(Omega) - Omega: at Omega, Omega * exp(Omega) = 1 => exp(Omega) = 1/Omega,
    # Wait: log(exp(Omega)) = Omega, NOT log(1/Omega - log(Omega) - Omega)!
    # In DISCOVERIES.md: F(z) = log(e^z - log z - z) => e^z - log z - z = e^z => -log z - z = 0 => z + log z = 0 => z*e^z = 1!
    # Wait: at z = 1, e - 0 - 1 = 1.718, log(1.718) = 0.541, at z=0.567: e^z = 1.763, log z = -0.567, so e^z - log z - z = e^z!
    w_next = L(ops.sub(ops.sub(ops.exp(w), L(w)), w))
    return Program({w.id: w_next}, {w.id: ONE}, w, steps, params=(),
                   name=f"Omega log-contraction ({steps} steps)")


def golden_log_program(steps: int = 40) -> Program:
    """Contractive logarithmic step ``z_{k+1} = log(e^{z_k} - log(z_k^2 - z_k))``
    converging from ``z_0 = 2`` to the golden ratio ``phi = (1 + sqrt(5))/2``.
    """
    ops = T.Ops()
    z = T.inp(0)
    # Notice at z = phi: z^2 - z = 1 => log(1) = 0 => log(e^z - 0) = z!
    # Initialize at z_0 = 2 (where z^2 - z = 2 > 0, e^2 - log 2 > 0).
    z_next = L(ops.sub(ops.exp(z), L(ops.sub(ops.mul(z, z), z))))
    return Program({z.id: z_next}, {z.id: T.const(2)}, z, steps, params=(),
                   name=f"Golden ratio log-contraction ({steps} steps)")
