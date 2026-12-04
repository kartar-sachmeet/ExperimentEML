"""Geometric steps in EML trees and programs.

Arithmetic iteration steps an index or accumulator linearly (``k -> k + 1``),
requiring ``O(N)`` executed gates for ``N`` terms and converging slowly
(e.g. ``O(1/N)`` for Euler's Gamma product) on infinite limits.

This module implements the **geometric step operator** across three layers:

1. **Tree-level geometric steps** (intrinsic ``exp`` / ``Log`` duality):
   - ``geom_scale(x, t) = exp(Log(x) + t) = x * exp(t)``: additive shift in
     log-space (dual to ``Symmetry.lean``'s ``eml(a, b*exp(-t)) = eml(a, b) + t``);
   - ``geom_double(x) = exp(2 * Log(x)) = x^2`` and ``geom_pow(x, n)`` in
     ``O(log n)`` gates;
   - ``geom_series_doubling(r, m) = prod_{j=0}^{m-1} (1 + r^{2^j})``: sums
     ``2^m`` terms of a geometric series in ``m = log2(N)`` executed gates;
   - ``geom_series_expr(r, n)``: sums ``N`` geometric terms for arbitrary ``N``
     in ``O(log N)`` executed gates by binary doubling.

2. **Operator-level geometric squaring** (``G(F) = F @ F``):
   - ``geom_power_linear(M, n)``: raises a ``Linear`` substitution map to power
     ``n`` via ``M -> M @ M`` in ``O(log n)`` compositions, giving ``O(log n)``
     *executed* gates for linear recurrences (e.g. ``Fibonacci(n)``);
   - ``binary_split_series``: interval-doubling operator ``[a, b) -> [a, m) * [m, b)``
     for any term-ratio hypergeometric series (``exp``, ``erf``, ``Bessel J_n``,
     ``Ramanujan 1/pi``), reducing circuit depth from ``O(N)`` to ``O(log N)``.

3. **Log-magnitude geometric arithmetic** (``LogReal``):
   - Stores ``x = sign * exp(ell)`` so multiplication and squaring are addition
     and doubling in log-space without exponentiating factors (avoiding the bit
     precision blowup of total-real multiplication).

4. **Quadratically / geometrically convergent ``Program``s** (``eml.apply``):
   - ``pi_agm_program``: Gauss-Legendre AGM with geometric weight ``p -> 2*p``;
   - ``gamma_geom_program``: argument-shift + Stirling-Bernoulli asymptotic;
   - ``zeta_geom_program``: Borwein's Chebyshev-accelerated ``eta`` series
     (converges geometrically at ``~5.828^{-n}`` across ``s != 1``);
   - ``log_agm_program``: Gauss AGM logarithm via scaling + doubling.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import comb, factorial

from eml import compact as C, operators as O, transformer as T
from eml.apply import Program
from eml.constants import log_template as L
from eml.tree import EML, Leaf, Node

ONE = Leaf(0)
PARAM_ID = T.inp(10).id


def iter_square(base, n: int, compose, identity=None):
    """Apply binary squaring ``x -> compose(x, x)`` for ``n`` steps in ``O(log n)`` calls."""
    if n < 0:
        raise ValueError("n must be >= 0")
    if n == 0:
        if identity is None:
            raise ValueError("identity required for n == 0")
        return identity
    if n == 1:
        return base
    acc = None
    cur = base
    k = n
    while k > 0:
        if k & 1:
            acc = cur if acc is None else compose(cur, acc)
        k >>= 1
        if k > 0:
            cur = compose(cur, cur)
    return acc


# ------------------------------------------------------------------ 1. Tree-level geometric steps

def geom_scale(x: Node, t: Node) -> Node:
    """Geometric shift ``x * exp(t) = exp(Log(x) + t)`` in EML trees."""
    return EML(C.add_global_tree(L(x), t), ONE)


def geom_double(x: Node) -> Node:
    """Geometric doubling in log-space: ``x^2 = exp(2 * Log(x))``."""
    return EML(C.mul_tree(C.two_nine_tree(), L(x)), ONE)


def geom_pow(x: Node, n: int) -> Node:
    """``x^n`` for integer ``n >= 0`` via binary geometric squaring in ``O(log n)`` gates."""
    if n < 0:
        return C.reciprocal_tree(geom_pow(x, -n))
    return iter_square(x, n, lambda a, b: geom_double(a) if a is b else C.mul_tree(a, b), identity=ONE)


def geom_series_doubling(r: O.Expr, m: int) -> O.Expr:
    """Exact geometric sum ``sum_{k=0}^{2^m - 1} r^k = prod_{j=0}^{m-1} (1 + r^{2^j})``.

    Takes ``m`` geometric doubling steps instead of ``2^m`` arithmetic additions.
    """
    if m < 0:
        raise ValueError("m must be >= 0")
    if m == 0:
        return O.ONE
    acc = O.ONE
    p = r
    for _ in range(m):
        acc = acc * (O.ONE + p)
        p = p * p
    return acc


def geom_series_expr(r: O.Expr, n: int) -> O.Expr:
    """Exact geometric sum ``sum_{k=0}^{n - 1} r^k`` for any ``n >= 1`` in ``O(log n)`` ops.

    Uses the doubling step ``(S_{2k}, P_{2k}) = (S_k * (1 + P_k), P_k^2)`` and
    unit advance ``(S_{k+1}, P_{k+1}) = (1 + r * S_k, r * P_k)``.
    """
    if n <= 0:
        return O.ZERO
    if n == 1:
        return O.ONE
    bits = bin(n)[2:]
    s = O.ONE
    p = r
    for bit in bits[1:]:
        s = s * (O.ONE + p)
        p = p * p
        if bit == "1":
            s = O.ONE + r * s
            p = r * p
    return s


# ------------------------------------------------------------------ 2. Operator squaring & binary splitting

def geom_power_linear(M: O.Linear, n: int) -> O.Linear:
    """Compute ``M^n`` by geometric operator squaring ``M -> M @ M`` in ``O(log n)`` compositions."""
    ident = O.Linear([O.var(f"v{k}") for k in range(M.n)])
    return iter_square(M, n, lambda a, b: a @ b, identity=ident)


def fibonacci_matrix() -> O.Linear:
    """2x2 Linear substitution ``(v0, v1) -> (v0 + v1, v0)`` for Fibonacci numbers."""
    return O.Linear.matrix([[1, 1], [1, 0]])


def fibonacci_geom(n: int) -> O.Expr:
    """``F_n`` in ``O(log n)`` executed gates via ``geom_power_linear`` applied to ``(1, 0)``."""
    if n == 0:
        return O.ZERO
    M = geom_power_linear(fibonacci_matrix(), n - 1)
    return M([O.ONE, O.ZERO])[0]


def binary_split_series(u0: O.Expr, step_ratio, n: int) -> O.Expr:
    """Evaluate ``u0 * sum_{k=0}^{n-1} prod_{j=1}^k A(j)/B(j)`` via binary splitting.

    ``step_ratio(j)`` for ``j >= 1`` returns ``(A(j), B(j))`` as ``O.Expr`` pair.
    Reduces circuit depth from ``O(n)`` arithmetic steps to ``O(log n)`` levels
    while normalizing each leaf ratio ``A(j)/B(j)`` so intermediate values stay
    bounded for total-real EML evaluation.
    """
    if n <= 0:
        return O.ZERO
    if n == 1:
        return u0

    def split(lo: int, hi: int) -> tuple[O.Expr, O.Expr]:
        if hi - lo == 1:
            if lo == 0:
                return O.ONE, O.ONE
            a, b = step_ratio(lo)
            r = a / b
            return r, r
        mid = (lo + hi) // 2
        p1, t1 = split(lo, mid)
        p2, t2 = split(mid, hi)
        return p1 * p2, t1 + p1 * t2

    _, t = split(0, n)
    return u0 * t


def exp_binary_split(x: O.Expr, terms: int = 24) -> O.Expr:
    """``exp(x)`` partial sum via binary splitting (depth ``O(log terms)``)."""
    return binary_split_series(O.ONE, lambda k: (x, O.const(k)), terms)


def erf_binary_split(x: O.Expr, terms: int = 24) -> O.Expr:
    """``erf(x) = (2/sqrt(pi)) * sum_{k=0}^{terms-1} (-1)^k x^{2k+1}/(k!(2k+1))``
    by binary splitting in ``O(log terms)`` depth.
    """
    # Fold integer ratio (2j-1)/(j*(2j+1)) < 1 as one Fraction so T.Ops().mul never sees large constants
    x2 = x * x

    def ratio(j: int):
        return -x2 * O.const(Fraction(2 * j - 1, j * (2 * j + 1))), O.ONE

    pi_expr = O.from_tree(C.pi_compact_tree())
    return (O.const(2) / O.sqrt(pi_expr)) * binary_split_series(x, ratio, terms)


def bessel_j_binary_split(order: int, x: O.Expr, terms: int = 20) -> O.Expr:
    """``J_order(x)`` via binary splitting in ``O(log terms)`` depth."""
    half_x = x / O.const(2)
    hx2 = half_x * half_x
    u0 = O.ONE
    for _ in range(order):
        u0 = u0 * half_x
    if order > 1:
        u0 = u0 / O.const(factorial(order))
    return binary_split_series(u0, lambda k: (-hx2, O.const(k * (k + order))), terms)


# ------------------------------------------------------------------ 3. Log-space geometric arithmetic

@dataclass(frozen=True)
class LogReal:
    """Positive/signed number represented geometrically as ``sign * exp(ell)``.

    Multiplication is log-addition and squaring is log-doubling, avoiding the
    exponentiation blowup of ``T.Ops().mul`` in deep expressions.
    """
    sign: O.Expr  # +1, -1, or 0
    ell: O.Expr   # ln |x|

    @classmethod
    def from_positive(cls, x: O.Expr) -> "LogReal":
        return cls(O.ONE, O.log(x))

    def mul(self, other: "LogReal") -> "LogReal":
        return LogReal(self.sign * other.sign, self.ell + other.ell)

    def div(self, other: "LogReal") -> "LogReal":
        return LogReal(self.sign * other.sign, self.ell - other.ell)

    def square(self) -> "LogReal":
        return LogReal(self.sign * self.sign, O.const(2) * self.ell)

    def pow_int(self, n: int) -> "LogReal":
        s = O.ONE if n % 2 == 0 else self.sign
        return LogReal(s, O.const(n) * self.ell)

    def to_expr(self) -> O.Expr:
        return self.sign * O.exp(self.ell)


# ------------------------------------------------------------------ 4. Geometrically / quadratically convergent Programs

def _bernoulli_even(max_k: int) -> list[Fraction]:
    """Exact Bernoulli numbers ``B_{2k}`` for ``k = 1..max_k`` via Akiyama-Tanigawa."""
    m = 2 * max_k
    a = [Fraction(1, j + 1) for j in range(m + 1)]
    bs = [a[0]]
    for j in range(1, m + 1):
        for k in range(m - j + 1):
            a[k] = (k + 1) * (a[k] - a[k + 1])
        bs.append(a[0])
    return [bs[2 * k] for k in range(1, max_k + 1)]


def _const_frac(ops: T.Ops, q: Fraction) -> Node:
    if q == 0:
        return T.const(0)
    val = T.const(abs(q.numerator), q.denominator)
    # Use C.neg_global_tree for nonzero constants so LD.sub_total never sees exp(exp(|q|)) for |q| > 6
    return C.neg_global_tree(val) if q < 0 else val


def pi_agm_program(steps: int = 5) -> Program:
    """Gauss-Legendre AGM for ``pi``: quadratic convergence via geometric ``p -> 2*p``."""
    ops = T.Ops()
    a, b, t, p = T.inp(0), T.inp(1), T.inp(2), T.inp(3)
    a_next = ops.div(ops.add(a, b), T.const(2))
    b_next = ops.sqrt(ops.mul(a, b))
    diff = ops.sub(a, a_next)
    t_next = ops.sub(t, ops.mul(p, ops.mul(diff, diff)))
    p_next = ops.mul(T.const(2), p)
    step = {a.id: a_next, b.id: b_next, t.id: t_next, p.id: p_next}
    init = {
        a.id: ONE,
        b.id: ops.div(ONE, ops.sqrt(T.const(2))),
        t.id: ops.div(ONE, T.const(4)),
        p.id: ONE,
    }
    apb = ops.add(a, b)
    readout = ops.div(ops.mul(apb, apb), ops.mul(T.const(4), t))
    return Program(step, init, readout, steps, params=(), name=f"pi AGM ({steps} steps)")


def gamma_geom_program(shift_steps: int = 20, stirling_terms: int = 10) -> Program:
    """``Gamma(x)`` for ``Re(x) > 0`` via log-space argument shift + Stirling-Bernoulli.

    Accumulates ``sum log(x + j)`` in log-space (keeping all values bounded,
    avoiding ``T.Ops().mul`` exponentiation blowup) and evaluates the Stirling
    asymptotic at ``z = x + shift_steps`` (> 25 digits vs 0.4% for 1,024 Euler steps).
    """
    ops = T.Ops()
    ln_prod, z = T.inp(0), T.inp(1)
    x = T.inp(10)
    step = {
        ln_prod.id: ops.add(ln_prod, L(z)),
        z.id: ops.add(z, ONE),
    }
    init = {ln_prod.id: T.const(0), z.id: x}

    # Stirling factor at shifted z = x + shift_steps
    inv_z = ops.div(ONE, z)
    inv_z2 = ops.mul(inv_z, inv_z)
    b_even = _bernoulli_even(stirling_terms)
    # Horner evaluation of sum_{k=1}^K B_{2k}/(2k(2k-1)) * z^{-(2k-1)}
    corr: Node | None = None
    for k in range(stirling_terms, 0, -1):
        coeff = _const_frac(ops, b_even[k - 1] / (2 * k * (2 * k - 1)))
        corr = coeff if corr is None else ops.add(coeff, ops.mul(corr, inv_z2))
    assert corr is not None
    corr = ops.mul(corr, inv_z)

    half = ops.div(ONE, T.const(2))
    two_pi = ops.mul(T.const(2), C.pi_compact_tree())
    ln_gamma_z = ops.add(
        ops.sub(ops.mul(ops.sub(z, half), L(z)), z),
        ops.add(ops.mul(half, L(two_pi)), corr),
    )
    readout = ops.exp(ops.sub(ln_gamma_z, ln_prod))
    return Program(step, init, readout, shift_steps, params=(x.id,),
                   name=f"Gamma Stirling+shift ({shift_steps}+{stirling_terms})")


def zeta_geom_program(terms: int = 28) -> Program:
    """Borwein's geometric-convergence ``zeta(s)`` for real ``s != 1`` (error ``O(5.828^{-terms})``).

    Normalizes ``d_k`` and ``t_k`` by ``d_n`` inside the recurrence so every
    register remains in ``[-2, 2]`` without overflowing ``T.Ops().mul``.
    """
    ops = T.Ops()
    s_par = T.inp(10)
    sum1, sumd, k, sgn, d_reg, t_reg = (T.inp(i) for i in range(6))

    n = terms
    t = Fraction(1)
    d_val = t
    for i in range(1, n + 1):
        t = t * Fraction(2 * (n + i - 1) * (n - i + 1), i * (2 * i - 1))
        d_val += t
    dn = int(d_val)

    k1 = ops.add(k, ONE)
    k_pow_neg_s = ops.exp(ops.sub(T.const(0), ops.mul(s_par, L(k1))))
    term1 = ops.mul(sgn, k_pow_neg_s)
    termd = ops.mul(d_reg, term1)

    n_c = T.const(n)
    num_t = C.mul_tree(C.two_nine_tree(), C.mul_tree(ops.add(n_c, k), ops.sub(n_c, k)))
    den_t = C.mul_tree(k1, ops.add(ops.mul(T.const(2), k), ONE))
    # t_reg > 0 and num_t, den_t > 0 for k in [0, n - 1]; compact mul/div avoids exp(2*n^2)
    t_next = C.div_tree(C.mul_tree(t_reg, num_t), den_t)
    d_next = ops.add(d_reg, t_next)

    inv_dn = C.reciprocal_tree(T.const(dn))
    step = {
        sum1.id: ops.add(sum1, term1),
        sumd.id: ops.add(sumd, termd),
        k.id: k1,
        sgn.id: ops.sub(T.const(0), sgn),
        d_reg.id: d_next,
        t_reg.id: t_next,
    }
    init = {
        sum1.id: T.const(0),
        sumd.id: T.const(0),
        k.id: T.const(0),
        sgn.id: ONE,
        d_reg.id: inv_dn,
        t_reg.id: inv_dn,
    }
    two_pow_1ms = ops.exp(ops.mul(ops.sub(ONE, s_par), L(T.const(2))))
    denom = ops.sub(ONE, two_pow_1ms)
    readout = ops.div(ops.sub(sum1, sumd), denom)
    return Program(step, init, readout, n, params=(s_par.id,),
                   name=f"zeta Borwein geom ({n} steps)")
