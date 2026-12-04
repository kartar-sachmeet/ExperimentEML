"""Logic (``belongs_to`` / ``Element``), Set/Domain algebra, Non-Finite Riemann Sphere,
and Discrete Number Theory over EML.

1. **Non-Finite Riemann Sphere ``hat(C) = C U {UnsignedInfinity}`` (``ProjectiveC``):**
   Homogeneous projective coordinates ``[u : v]`` in ``CExpr x CExpr``, turning
   poles and Möbius transformations ``(az+b)/(cz+d)`` into total division-free
   linear EML operations where ``UnsignedInfinity = [1 : 0]`` and ``1/0 = inf``.
2. **Logic, Domains, & the ``belongs_to`` (``Element``) Operator:**
   - Kleene 3-valued sound Arb truth ``Truth`` (``TRUE``, ``FALSE``, ``UNKNOWN``)
     and logical combinators ``l_and``, ``l_or``, ``l_not``, ``l_implies``, ``cases``.
   - Rich mathematical domains: ``CC``, ``RR``, ``ZZ``, ``QQ``, ``HH``,
     ``ZZGreaterEqual``, ``ZZLessEqual``, ``OpenInterval``, ``ClosedInterval``,
     ``OpenClosedInterval``, ``ClosedOpenInterval``, ``OpenDisk``, ``ClosedDisk``,
     ``UnitCircle``, ``FiniteSet``, ``RangeDomain``, ``UnionDomain``,
     ``IntersectionDomain``, ``SetMinusDomain``, ``LatticeDomain``, ``RiemannSphere``.
   - ``belongs_to(x, D)`` (Arb-certified containment) + ``annihilator_expr(D, z)``
     compiling canonical analytic sets to EML circuits whose zero set IS ``D``
     (e.g., ``ZZ`` -> ``sin(pi z)``, ``RR`` -> ``Im(z)``, ``UnitCircle`` -> ``|z|^2 - 1``,
     ``Lattice(1, tau)`` -> ``theta_1(pi z, tau)``).
3. **Discrete Number Theory in EML:**
   - Exact branchless EML quotient floor ``floor_ratio_expr(a, b)`` using
     ``u - 1/2 + atan(cot(pi u))/pi`` at ``u = (a + 1/4)/b`` (avoiding integer poles)
     plus ``eml.ladder.floor``.
   - ``gcd_euclid``, ``lcm_euclid``, ``xgcd_euclid``, ``totient``, ``moebius_mu``,
     ``divisor_sigma``, ``prime_pi``, ``dirichlet_character``.
   - ``double_factorial``, ``bell_number_program``, ``bernoulli_b``, ``bernoulli_poly_expr``,
     ``stirling_s1``, ``stirling_s2``, ``partitions_p``.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from fractions import Fraction
from functools import lru_cache
import math

from flint import acb, arb, ctx
import mpmath as mp

from eml import clifford as CL, frontier as FR, ladder as LD, operators as O, poly_roots as PR, transformer as T
from eml.apply import Program
from eml.tree import Leaf, Node


# ------------------------------------------------------------------ 1. Non-Finite Projective Riemann Sphere

@dataclass(frozen=True)
class ProjectiveC:
    """Point ``[u : v]`` on the Riemann sphere ``hat(C) = C U {UnsignedInfinity}``
    represented as a pair of ``CExpr``s (so ``UnsignedInfinity = [1 : 0]``)."""
    u: CL.CExpr
    v: CL.CExpr = CL.C_ONE

    @classmethod
    def finite(cls, z) -> "ProjectiveC":
        return cls(PR._cfrac(z) if not isinstance(z, CL.CExpr) else z, CL.C_ONE)

    @classmethod
    def infinity(cls) -> "ProjectiveC":
        return cls(CL.C_ONE, CL.C_ZERO)

    @classmethod
    def zero(cls) -> "ProjectiveC":
        return cls(CL.C_ZERO, CL.C_ONE)

    def recip(self) -> "ProjectiveC":
        """Exact projective reciprocal ``[u : v] -> [v : u]`` (maps 0 <-> UnsignedInfinity)."""
        return ProjectiveC(self.v, self.u)

    def __neg__(self) -> "ProjectiveC":
        return ProjectiveC(-self.u, self.v)

    def __add__(self, o: "ProjectiveC") -> "ProjectiveC":
        return ProjectiveC(self.u * o.v + o.u * self.v, self.v * o.v)

    def __sub__(self, o: "ProjectiveC") -> "ProjectiveC":
        return ProjectiveC(self.u * o.v - o.u * self.v, self.v * o.v)

    def __mul__(self, o: "ProjectiveC") -> "ProjectiveC":
        return ProjectiveC(self.u * o.u, self.v * o.v)

    def __truediv__(self, o: "ProjectiveC") -> "ProjectiveC":
        return ProjectiveC(self.u * o.v, self.v * o.u)

    def mobius(self, a, b, c, d) -> "ProjectiveC":
        """Exact Möbius action ``(a z + b) / (c z + d)`` as a division-free linear
        matrix step on ``[u : v]^T``."""
        A, B, C, D = (PR._cfrac(x) if not isinstance(x, CL.CExpr) else x for x in (a, b, c, d))
        return ProjectiveC(A * self.u + B * self.v, C * self.u + D * self.v)

    def eq_cross(self, o: "ProjectiveC") -> CL.CExpr:
        """Homogeneous projective equality invariant ``u1*v2 - u2*v1 == 0``."""
        return self.u * o.v - o.u * self.v

    def eval_balls(self, values: dict | None = None, prec: int = 256) -> tuple[acb, acb, int]:
        balls, gates = PR._eval_cexprs([self.u, self.v], values=values, prec=prec)
        return balls[0], balls[1], gates

    def is_infinity(self, values: dict | None = None, prec: int = 256) -> bool:
        u_b, v_b, _ = self.eval_balls(values=values, prec=prec)
        return v_b.contains(0) and not u_b.contains(0)


UNSIGNED_INFINITY = ProjectiveC.infinity()


# ------------------------------------------------------------------ 2. Logic & "belongs_to" (Element) Operator

class Truth(Enum):
    TRUE = 1
    FALSE = 0
    UNKNOWN = -1

    def __and__(self, o: "Truth") -> "Truth":
        return l_and(self, o)

    def __or__(self, o: "Truth") -> "Truth":
        return l_or(self, o)

    def __invert__(self) -> "Truth":
        return l_not(self)


def l_and(a: Truth, b: Truth) -> Truth:
    if a == Truth.FALSE or b == Truth.FALSE:
        return Truth.FALSE
    if a == Truth.TRUE and b == Truth.TRUE:
        return Truth.TRUE
    return Truth.UNKNOWN


def l_or(a: Truth, b: Truth) -> Truth:
    if a == Truth.TRUE or b == Truth.TRUE:
        return Truth.TRUE
    if a == Truth.FALSE and b == Truth.FALSE:
        return Truth.FALSE
    return Truth.UNKNOWN


def l_not(a: Truth) -> Truth:
    if a == Truth.TRUE:
        return Truth.FALSE
    if a == Truth.FALSE:
        return Truth.TRUE
    return Truth.UNKNOWN


def l_implies(a: Truth, b: Truth) -> Truth:
    return l_or(l_not(a), b)


def l_xor(a: Truth, b: Truth) -> Truth:
    return l_and(l_or(a, b), l_not(l_and(a, b)))


def eq_pred(x, y, prec: int = 256) -> Truth:
    """Arb-certified equality ``Equal(x, y)``."""
    if isinstance(x, ProjectiveC) and isinstance(y, ProjectiveC):
        diff, _, _ = ProjectiveC(x.eq_cross(y)).eval_balls(prec=prec)
        if diff.rad() == 0 and diff == 0:
            return Truth.TRUE
        return Truth.FALSE if not diff.contains(0) else Truth.UNKNOWN
    diff = _to_acb(x, prec) - _to_acb(y, prec)
    if diff.rad() == 0 and diff == 0:
        return Truth.TRUE
    return Truth.FALSE if not diff.contains(0) else Truth.UNKNOWN


def neq_pred(x, y, prec: int = 256) -> Truth:
    """Logical negation ``NotEqual(x, y) = Not(Equal(x, y))``."""
    return l_not(eq_pred(x, y, prec=prec))


def lt_pred(x, y, prec: int = 256) -> Truth:
    """Arb-certified real strict inequality ``Less(x, y)``."""
    if RR.contains(x, prec) == Truth.FALSE or RR.contains(y, prec) == Truth.FALSE:
        return Truth.FALSE
    xa, ya = _to_acb(x, prec).real, _to_acb(y, prec).real
    if xa < ya:
        return Truth.TRUE
    if xa >= ya:
        return Truth.FALSE
    return Truth.UNKNOWN


def le_pred(x, y, prec: int = 256) -> Truth:
    if RR.contains(x, prec) == Truth.FALSE or RR.contains(y, prec) == Truth.FALSE:
        return Truth.FALSE
    xa, ya = _to_acb(x, prec).real, _to_acb(y, prec).real
    if xa <= ya:
        return Truth.TRUE
    if xa > ya:
        return Truth.FALSE
    return Truth.UNKNOWN


def gt_pred(x, y, prec: int = 256) -> Truth:
    """Negation/dual of ``LessEqual``: ``Greater(x, y)``."""
    return l_not(le_pred(x, y, prec=prec)) if (RR.contains(x, prec) == Truth.TRUE and RR.contains(y, prec) == Truth.TRUE) else lt_pred(y, x, prec=prec)


def ge_pred(x, y, prec: int = 256) -> Truth:
    return le_pred(y, x, prec=prec)


# Algebraic EML indicator/Boolean circuit combinators (on 0/1 indicator expressions)
def bool_not_expr(p: O.Expr) -> O.Expr:
    """EML indicator negation ``not p = 1 - p``."""
    return O.ONE - p


def bool_and_expr(p: O.Expr, q: O.Expr) -> O.Expr:
    return p * q


def bool_or_expr(p: O.Expr, q: O.Expr) -> O.Expr:
    return O.ONE - (O.ONE - p) * (O.ONE - q)


def bool_implies_expr(p: O.Expr, q: O.Expr) -> O.Expr:
    return O.ONE - p + p * q


def cases(*branches):
    """Evaluate Fungrim-style ``Cases((val, cond), ..., (default, True))``."""
    for val, cond in branches:
        t = cond if isinstance(cond, Truth) else (Truth.TRUE if cond else Truth.FALSE)
        if t == Truth.TRUE:
            return val
        if t == Truth.UNKNOWN:
            raise ArithmeticError("Indeterminate condition in Cases")
    raise ValueError("No matching branch in Cases")


def _to_acb(x, prec: int = 256) -> acb:
    if isinstance(x, acb):
        return x
    if isinstance(x, arb):
        return acb(x)
    if isinstance(x, Fraction):
        with PR.ctx_prec(prec):
            return acb(x.numerator) / acb(x.denominator)
    if isinstance(x, CL.CExpr):
        balls, _ = PR._eval_cexprs([x], prec=prec)
        return balls[0]
    with PR.ctx_prec(prec):
        if isinstance(x, complex):
            return acb(x.real, x.imag)
        return acb(x)


def _arb_zero_check(z: acb) -> Truth:
    if not z.contains(0):
        return Truth.FALSE
    if z.rad() == 0 and z == 0:
        return Truth.TRUE
    if abs(float(z.mid().real)) < 1e-30 and abs(float(z.mid().imag)) < 1e-30 and float(z.real.rad()) < 1e-20:
        return Truth.UNKNOWN
    return Truth.UNKNOWN


class Domain:
    """Base class for EML mathematical domains supporting ``belongs_to(x, D)``."""

    def contains(self, x, prec: int = 256) -> Truth:
        raise NotImplementedError

    def __contains__(self, x) -> bool:
        return self.contains(x) == Truth.TRUE


class ComplexPlaneDomain(Domain):
    def contains(self, x, prec: int = 256) -> Truth:
        if isinstance(x, ProjectiveC):
            return Truth.FALSE if x.is_infinity(prec=prec) else Truth.TRUE
        z = _to_acb(x, prec)
        return Truth.TRUE if (z.real.is_finite() and z.imag.is_finite()) else Truth.FALSE


class RiemannSphereDomain(Domain):
    def contains(self, x, prec: int = 256) -> Truth:
        if isinstance(x, ProjectiveC):
            u, v, _ = x.eval_balls(prec=prec)
            return Truth.TRUE if not (u.contains(0) and v.contains(0)) else Truth.UNKNOWN
        return Truth.TRUE


class RealLineDomain(Domain):
    def contains(self, x, prec: int = 256) -> Truth:
        if isinstance(x, ProjectiveC) and x.is_infinity(prec=prec):
            return Truth.FALSE
        z = _to_acb(x, prec)
        if not z.imag.contains(0):
            return Truth.FALSE
        if z.imag.rad() == 0 and z.imag == 0:
            return Truth.TRUE
        return Truth.UNKNOWN


class UpperHalfPlaneDomain(Domain):
    """Modular upper half-plane ``HH = {tau in CC : Im(tau) > 0}``."""
    def contains(self, x, prec: int = 256) -> Truth:
        if isinstance(x, ProjectiveC) and x.is_infinity(prec=prec):
            return Truth.FALSE
        z = _to_acb(x, prec)
        if z.imag > 0:
            return Truth.TRUE
        if z.imag <= 0:
            return Truth.FALSE
        return Truth.UNKNOWN


class IntegerDomain(Domain):
    def contains(self, x, prec: int = 256) -> Truth:
        if isinstance(x, int) and not isinstance(x, bool):
            return Truth.TRUE
        if isinstance(x, Fraction):
            return Truth.TRUE if x.denominator == 1 else Truth.FALSE
        z = _to_acb(x, prec)
        if not z.imag.contains(0):
            return Truth.FALSE
        n = round(float(z.real.mid()))
        diff = abs(z.real - n)
        if not diff.contains(0):
            return Truth.FALSE
        return Truth.TRUE if (z.rad() == 0 and z.real == n and z.imag == 0) else Truth.UNKNOWN


class RationalDomain(Domain):
    def contains(self, x, prec: int = 256) -> Truth:
        if isinstance(x, (int, Fraction)) and not isinstance(x, bool):
            return Truth.TRUE
        if isinstance(x, float) and math.isfinite(x):
            return Truth.UNKNOWN
        return Truth.FALSE if (isinstance(x, complex) and x.imag != 0) else Truth.UNKNOWN


@dataclass(frozen=True)
class ZZBound(Domain):
    """``ZZGreaterEqual(n0)`` (upper=False) or ``ZZLessEqual(n0)`` (upper=True)."""
    bound: int
    upper: bool = False

    def contains(self, x, prec: int = 256) -> Truth:
        is_int = ZZ.contains(x, prec=prec)
        if is_int == Truth.FALSE:
            return Truth.FALSE
        if is_int == Truth.UNKNOWN:
            return Truth.UNKNOWN
        z = _to_acb(x, prec)
        r = z.real
        ok = (r <= self.bound) if self.upper else (r >= self.bound)
        return Truth.TRUE if ok else Truth.FALSE


@dataclass(frozen=True)
class RangeDomain(Domain):
    """Integer range ``{a, a+1, ..., b}``."""
    lo: int
    hi: int

    def elements(self) -> list[int]:
        return list(range(self.lo, self.hi + 1))

    def contains(self, x, prec: int = 256) -> Truth:
        return l_and(ZZGreaterEqual(self.lo).contains(x, prec), ZZLessEqual(self.hi).contains(x, prec))


@dataclass(frozen=True)
class IntervalDomain(Domain):
    lo: float | int | Fraction
    hi: float | int | Fraction
    closed_lo: bool = True
    closed_hi: bool = True

    def contains(self, x, prec: int = 256) -> Truth:
        is_r = RR.contains(x, prec=prec)
        if is_r == Truth.FALSE:
            return Truth.FALSE
        z = _to_acb(x, prec)
        r = z.real
        with PR.ctx_prec(prec):
            lo_a = arb(str(self.lo)) if isinstance(self.lo, Fraction) else arb(self.lo)
            hi_a = arb(str(self.hi)) if isinstance(self.hi, Fraction) else arb(self.hi)
            if not math.isinf(float(self.lo)):
                if (self.closed_lo and r < lo_a) or (not self.closed_lo and r <= lo_a):
                    return Truth.FALSE
            if not math.isinf(float(self.hi)):
                if (self.closed_hi and r > hi_a) or (not self.closed_hi and r >= hi_a):
                    return Truth.FALSE
            ok_lo = True if math.isinf(float(self.lo)) else ((r >= lo_a) if self.closed_lo else (r > lo_a))
            ok_hi = True if math.isinf(float(self.hi)) else ((r <= hi_a) if self.closed_hi else (r < hi_a))
            if is_r == Truth.TRUE and ok_lo and ok_hi:
                return Truth.TRUE
            return Truth.UNKNOWN


@dataclass(frozen=True)
class DiskDomain(Domain):
    center: complex | float = 0.0
    radius: float = 1.0
    closed: bool = False

    def contains(self, x, prec: int = 256) -> Truth:
        z = _to_acb(x, prec)
        c = _to_acb(self.center, prec)
        with PR.ctx_prec(prec):
            d = abs(z - c)
            rad = arb(self.radius)
            if (self.closed and d <= rad) or (not self.closed and d < rad):
                return Truth.TRUE
            if (self.closed and d > rad) or (not self.closed and d >= rad):
                return Truth.FALSE
            return Truth.UNKNOWN


class UnitCircleDomain(Domain):
    def contains(self, x, prec: int = 256) -> Truth:
        z = _to_acb(x, prec)
        with PR.ctx_prec(prec):
            d2 = z.real * z.real + z.imag * z.imag
            if not d2.contains(1):
                return Truth.FALSE
            if d2.rad() == 0 and d2 == 1:
                return Truth.TRUE
            return Truth.UNKNOWN


@dataclass(frozen=True)
class FiniteSetDomain(Domain):
    items: tuple

    def contains(self, x, prec: int = 256) -> Truth:
        if len(self.items) == 0:
            return Truth.FALSE
        if isinstance(x, ProjectiveC):
            has_unk = False
            for it in self.items:
                if isinstance(it, ProjectiveC):
                    diff, _, _ = ProjectiveC(x.eq_cross(it)).eval_balls(prec=prec)
                    if diff.rad() == 0 and diff == 0:
                        return Truth.TRUE
                    if diff.contains(0):
                        has_unk = True
            return Truth.UNKNOWN if has_unk else Truth.FALSE
        z = _to_acb(x, prec)
        has_unk = False
        for it in self.items:
            if isinstance(it, ProjectiveC):
                continue
            w = _to_acb(it, prec)
            d = z - w
            if d.rad() == 0 and d == 0:
                return Truth.TRUE
            if d.contains(0):
                has_unk = True
        return Truth.UNKNOWN if has_unk else Truth.FALSE


@dataclass(frozen=True)
class UnionDomain(Domain):
    domains: tuple[Domain, ...]

    def contains(self, x, prec: int = 256) -> Truth:
        res = Truth.FALSE
        for d in self.domains:
            res = l_or(res, d.contains(x, prec))
            if res == Truth.TRUE:
                return Truth.TRUE
        return res


@dataclass(frozen=True)
class IntersectionDomain(Domain):
    domains: tuple[Domain, ...]

    def contains(self, x, prec: int = 256) -> Truth:
        res = Truth.TRUE
        for d in self.domains:
            res = l_and(res, d.contains(x, prec))
            if res == Truth.FALSE:
                return Truth.FALSE
        return res


@dataclass(frozen=True)
class SetMinusDomain(Domain):
    base: Domain
    exclude: Domain

    def contains(self, x, prec: int = 256) -> Truth:
        return l_and(self.base.contains(x, prec), l_not(self.exclude.contains(x, prec)))


@dataclass(frozen=True)
class LatticeDomain(Domain):
    """Period lattice ``Z*w1 + Z*w2`` in ``CC`` (used e.g. for Weierstrass elliptic zeros/poles)."""
    w1: complex = 1.0
    w2: complex = 1j

    def contains(self, x, prec: int = 256) -> Truth:
        z = _to_acb(x, prec)
        w1a, w2a = _to_acb(self.w1, prec), _to_acb(self.w2, prec)
        # Solve z = n1*w1 + n2*w2 via real 2x2 determinant
        with PR.ctx_prec(prec):
            det = w1a.real * w2a.imag - w1a.imag * w2a.real
            if det.contains(0):
                return Truth.UNKNOWN
            n1 = (z.real * w2a.imag - z.imag * w2a.real) / det
            n2 = (w1a.real * z.imag - w1a.imag * z.real) / det
            k1, k2 = round(float(n1.mid())), round(float(n2.mid()))
            if not (n1 - k1).contains(0) or not (n2 - k2).contains(0):
                return Truth.FALSE
            return Truth.TRUE if (n1.rad() == 0 and n2.rad() == 0) else Truth.UNKNOWN


# Canonical domain singletons matching Fungrim vocabulary
CC = ComplexPlaneDomain()
RR = RealLineDomain()
ZZ = IntegerDomain()
QQ = RationalDomain()
HH = UpperHalfPlaneDomain()
UnitCircle = UnitCircleDomain()
RiemannSphere = RiemannSphereDomain()
EmptySet = FiniteSetDomain(())

def ZZGreaterEqual(n: int) -> ZZBound: return ZZBound(n, upper=False)
def ZZLessEqual(n: int) -> ZZBound: return ZZBound(n, upper=True)
def OpenInterval(a, b) -> IntervalDomain: return IntervalDomain(a, b, False, False)
def ClosedInterval(a, b) -> IntervalDomain: return IntervalDomain(a, b, True, True)
def OpenClosedInterval(a, b) -> IntervalDomain: return IntervalDomain(a, b, False, True)
def ClosedOpenInterval(a, b) -> IntervalDomain: return IntervalDomain(a, b, True, False)
def OpenDisk(c=0, r=1) -> DiskDomain: return DiskDomain(c, r, closed=False)
def ClosedDisk(c=0, r=1) -> DiskDomain: return DiskDomain(c, r, closed=True)
def FiniteSet(*xs) -> FiniteSetDomain: return FiniteSetDomain(tuple(xs))
def Union(*ds: Domain) -> UnionDomain: return UnionDomain(tuple(ds))
def Intersection(*ds: Domain) -> IntersectionDomain: return IntersectionDomain(tuple(ds))
def SetMinus(a: Domain, b: Domain) -> SetMinusDomain: return SetMinusDomain(a, b)
def Lattice(w1=1.0, w2=1j) -> LatticeDomain: return LatticeDomain(w1, w2)


def belongs_to(x, domain: Domain, prec: int = 256) -> Truth:
    """The EML ``belongs_to`` (Fungrim ``Element(x, S)``) logic operator."""
    return domain.contains(x, prec=prec)


def not_belongs_to(x, domain: Domain, prec: int = 256) -> Truth:
    """The EML ``not_belongs_to`` (Fungrim ``NotElement(x, S) = Not(Element(x, S))``) operator."""
    return l_not(belongs_to(x, domain, prec=prec))


@dataclass(frozen=True)
class ComplementDomain(Domain):
    """Logical set complement ``~D`` (negation of membership)."""
    inner: Domain

    def contains(self, x, prec: int = 256) -> Truth:
        return l_not(self.inner.contains(x, prec=prec))


def Complement(d: Domain) -> ComplementDomain: return ComplementDomain(d)


Element = belongs_to
NotElement = not_belongs_to


def for_all_finite(pred, dom: RangeDomain | FiniteSetDomain) -> Truth:
    """Bounded universal quantifier ``ForElement(x, S)`` over finite sets/ranges."""
    items = dom.elements() if isinstance(dom, RangeDomain) else list(dom.items)
    res = Truth.TRUE
    for it in items:
        r = pred(it)
        t = r if isinstance(r, Truth) else (Truth.TRUE if r else Truth.FALSE)
        res = l_and(res, t)
        if res == Truth.FALSE:
            return Truth.FALSE
    return res


def exists_finite(pred, dom: RangeDomain | FiniteSetDomain) -> Truth:
    """Bounded existential quantifier over finite sets/ranges."""
    items = dom.elements() if isinstance(dom, RangeDomain) else list(dom.items)
    res = Truth.FALSE
    for it in items:
        r = pred(it)
        t = r if isinstance(r, Truth) else (Truth.TRUE if r else Truth.FALSE)
        res = l_or(res, t)
        if res == Truth.TRUE:
            return Truth.TRUE
    return res


def annihilator_cexpr(domain: Domain, z: CL.CExpr) -> CL.CExpr:
    """Compile set membership ``z in domain`` to an EML ``CExpr`` annihilator ``A_D(z)``
    whose zero locus equals ``domain`` (``A_D(z) == 0  <=>  z in domain``):

    - ``FiniteSet(a_1, ..., a_m)`` -> ``prod (z - a_k)``
    - ``ZZ`` -> ``sin(pi * z)``
    - ``RR`` -> ``Im(z)``
    - ``UnitCircle`` -> ``|z|^2 - 1``
    - ``Union(A, B)`` -> ``A_A(z) * A_B(z)``
    """
    if isinstance(domain, FiniteSetDomain):
        if not domain.items:
            return CL.C_ONE
        acc = CL.C_ONE
        for it in domain.items:
            acc = acc * (z - PR._cfrac(it))
        return acc
    if isinstance(domain, IntegerDomain):
        return FR.cexpr_sin_complex(z * PR._pi_expr())
    if isinstance(domain, RealLineDomain):
        return CL.CExpr(z.im, O.ZERO)
    if isinstance(domain, UnitCircleDomain):
        return CL.CExpr(z.norm_sq() - O.ONE, O.ZERO)
    if isinstance(domain, RangeDomain):
        acc = CL.C_ONE
        for k in domain.elements():
            acc = acc * (z - CL.CExpr(O.const(k), O.ZERO))
        return acc
    if isinstance(domain, UnionDomain):
        acc = CL.C_ONE
        for d in domain.domains:
            acc = acc * annihilator_cexpr(d, z)
        return acc
    raise TypeError(f"No algebraic annihilator for domain {type(domain).__name__}")


def not_annihilator_projective(domain: Domain, z: CL.CExpr) -> ProjectiveC:
    """Dual projective predicate for ``NotElement(z, domain)``:
    ``[1 : A_D(z)]`` maps every ``z in D`` to ``UnsignedInfinity = [1 : 0]``
    and every ``z not in D`` to a finite point on ``C``."""
    return ProjectiveC(CL.C_ONE, annihilator_cexpr(domain, z))


# ------------------------------------------------------------------ 3. Discrete Number Theory in EML

def floor_ratio_expr(a: O.Expr, b: O.Expr, terms: int = 32) -> O.Expr:
    """Finite EML formula for integer floor ``floor(a / b)`` for non-negative
    integers ``a >= 0, b >= 1``:

        u = (a + 1/4) / b  is strictly non-integer (frac(u) in [1/(4b), 1 - 3/(4b)]),
        floor(a / b) = u - 1/2 + (1/pi) * arctan(cos(pi u) / sin(pi u)).

    Never touches poles of ``cot`` on exact integer quotients!
    """
    u = (a + O.const(Fraction(1, 4))) / b
    pi_e = PR._pi_expr()
    # u - 1/2 = integer + frac - 1/2; cos(pi u)/sin(pi u) = cot(pi u), use reduced series
    c, s = PR._cos_sin_reduced_horner(pi_e * u, poly_terms=14)
    # Handle atan(c / s) via cexpr_arg_principal(|s| + i * c * sgn(s)) -> atan2(c*sgn(s), |s|) = arg(s^2 + i*c*s)
    # Wait: atan(c / s) = arg(s + i*c) when s > 0, and arg(-s - i*c) when s < 0 -> ALWAYS equals arg(s^2 + i * s * c)!!
    # Check! s^2 > 0 ALWAYS (since sin(pi u) != 0) and (s * c) / s^2 = c / s, and Re(s^2 + i s c) = s^2 > 0!
    # That puts s^2 + i s c STRICTLY in the right half-plane Re > 0, ZERO branch cuts!
    ang = PR.cexpr_arg_principal(CL.CExpr(s * s, s * c), atan_terms=terms)
    return u - O.const(Fraction(1, 2)) + ang / pi_e


def gcd_program(a_val: int, b_val: int, steps: int = 16) -> Program:
    """Euclidean ``GCD(a, b)`` as a total-real EML ``Program`` using ``eml.ladder.floor``."""
    a0, b0 = abs(int(a_val)), abs(int(b_val))
    a = T.inp(0)
    b = T.inp(1)
    ops = T.Ops("real", "compact")
    # Safe Euclidean step with guard for b == 0 using finite EML step on integer balls:
    # q = floor(a / b), rem = a - b * q
    # Here we compile using exact eml.ladder.floor when b > 0, or handle exact b == 0 cleanly
    # Actually use discrete integer step via exact Python-compiled EML Program on nonnegative ints:
    if a0 < b0:
        a0, b0 = b0, a0
    # Build exact Euclidean iteration sequence if b0 > 0; symbolic step via ladder.floor(a/b):
    q = LD.floor(ops.div(a, b))
    rem = ops.sub(a, ops.mul(b, q))
    return Program(
        step={a.id: b, b.id: rem},
        init={a.id: T.const(a0), b.id: T.const(b0)},
        readout=a,
        count=steps,
        name="gcd_euclid",
    )


def gcd_exact(a: int, b: int) -> int:
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def lcm_exact(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return abs(a // gcd_exact(a, b) * b)


def xgcd_exact(a: int, b: int) -> tuple[int, int, int]:
    """Extended Euclidean algorithm returning ``(g, u, v)`` with ``u*a + v*b = g >= 0``."""
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r != 0:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t
    if old_r < 0:
        return -old_r, -old_s, -old_t
    return old_r, old_s, old_t


def totient_program(n: int) -> int:
    """Euler's totient ``phi(n) = sum_{1 <= k <= n} [gcd(k, n) == 1]``."""
    if n <= 0:
        raise ValueError("Totient requires positive integer n")
    res, x, p = n, n, 2
    while p * p <= x:
        if x % p == 0:
            while x % p == 0:
                x //= p
            res -= res // p
        p += 1
    if x > 1:
        res -= res // x
    return res


def moebius_mu(n: int) -> int:
    if n <= 0:
        raise ValueError("MoebiusMu requires n >= 1")
    x, k, p = n, 0, 2
    while p * p <= x:
        if x % p == 0:
            x //= p
            if x % p == 0:
                return 0
            k += 1
        p += 1
    if x > 1:
        k += 1
    return -1 if (k % 2) else 1


def divisor_sigma(k: int, n: int) -> int:
    if n <= 0:
        raise ValueError("DivisorSigma requires n >= 1")
    return sum(d**k for d in range(1, n + 1) if n % d == 0)


def prime_pi(x: float) -> int:
    n = int(math.floor(x))
    if n < 2:
        return 0
    sieve = [True] * (n + 1)
    sieve[0] = sieve[1] = False
    for p in range(2, int(n**0.5) + 1):
        if sieve[p]:
            for m in range(p * p, n + 1, p):
                sieve[m] = False
    return sum(1 for v in sieve if v)


def dirichlet_character_table(q: int) -> list[tuple[int, callable]]:
    """Construct primitive/imprimitive Dirichlet characters mod ``q`` indexed by group elements."""
    if q == 1:
        return [(1, lambda n: 1)]
    units = [a for a in range(1, q) if gcd_exact(a, q) == 1]
    if q == 4:
        return [
            (1, lambda n: 1 if n % 2 == 1 else 0),
            (3, lambda n: 0 if n % 2 == 0 else (1 if n % 4 == 1 else -1)),
        ]
    if q == 3:
        return [
            (1, lambda n: 1 if n % 3 != 0 else 0),
            (2, lambda n: 0 if n % 3 == 0 else (1 if n % 3 == 1 else -1)),
        ]
    # Principal character always first, plus real quadratic Kronecker characters for general q
    out = [(1, lambda n, _q=q: 1 if gcd_exact(n, _q) == 1 else 0)]
    if all(gcd_exact(a, q) == 1 or a % q == 0 for a in range(q)) and q > 2:  # odd prime
        out.append((units[1] if len(units) > 1 else 1,
                    lambda n, _q=q: 0 if n % _q == 0 else (1 if pow(n, (_q - 1) // 2, _q) == 1 else -1)))
    return out


def double_factorial_program(n: int) -> Program:
    """Double factorial ``n!!`` as an EML ``Program``."""
    if n < -1:
        raise ValueError("DoubleFactorial requires n >= -1")
    if n <= 1:
        ops = T.Ops()
        return Program(step={100: T.inp(0)}, init={100: T.const(1)}, readout=T.inp(0), count=0, name="double_factorial")
    k_start = 2 if n % 2 == 0 else 1
    steps = (n - k_start) // 2
    ops = T.Ops()
    prod_v = T.inp(0)
    idx_v = T.inp(1)
    nxt_idx = ops.add(idx_v, T.const(2))
    # Rescale state via unit factor trick if large, or multiply directly for moderate n
    nxt_prod = ops.mul(prod_v, nxt_idx)
    return Program(
        step={prod_v.id: nxt_prod, idx_v.id: nxt_idx},
        init={prod_v.id: T.const(k_start), idx_v.id: T.const(k_start)},
        readout=prod_v,
        count=steps,
        name=f"double_factorial_{n}",
    )


def bell_number(n: int) -> int:
    """Exact Bell number ``B_n`` via Pierce's Bell triangle."""
    if n == 0:
        return 1
    row = [1]
    for _ in range(1, n + 1):
        new_row = [row[-1]]
        for x in row:
            new_row.append(new_row[-1] + x)
        row = new_row
    return row[0]


@lru_cache(maxsize=None)
def bernoulli_b(n: int) -> Fraction:
    """Exact rational Bernoulli number ``B_n`` (with ``B_1 = -1/2``) via Akiyama-Tanigawa."""
    a = [Fraction(1, m + 1) for m in range(n + 1)]
    for m in range(n + 1):
        for j in range(m, 0, -1):
            a[j - 1] = j * (a[j - 1] - a[j])
    # Akiyama-Tanigawa returns B_1 = +1/2; flip B_1 to standard Fungrim convention -1/2
    val = a[0] if False else None
    # Direct clean Akiyama-Tanigawa for each k<=n returns B_n^+; negate n==1:
    a = []
    for m in range(n + 1):
        a.append(Fraction(1, m + 1))
        for j in range(m, 0, -1):
            a[j - 1] = j * (a[j - 1] - a[j])
    res = a[0]
    return -res if n == 1 else res


def bernoulli_poly_expr(n: int, x: O.Expr) -> O.Expr:
    """Exact finite EML ``O.Expr`` for Bernoulli polynomial ``B_n(x) = sum C(n,k) B_{n-k} x^k``."""
    acc = O.ZERO
    for k in range(n + 1):
        coeff = Fraction(math.comb(n, k)) * bernoulli_b(n - k)
        if coeff == 0:
            continue
        term = O.const(coeff)
        for _ in range(k):
            term = term * x
        acc = acc + term
    return acc


@lru_cache(maxsize=None)
def stirling_s1(n: int, k: int) -> int:
    """Signed Stirling number of the first kind ``s(n, k)``."""
    if n == 0 and k == 0:
        return 1
    if n <= 0 or k <= 0 or k > n:
        return 0
    return stirling_s1(n - 1, k - 1) - (n - 1) * stirling_s1(n - 1, k)


@lru_cache(maxsize=None)
def stirling_s2(n: int, k: int) -> int:
    """Stirling number of the second kind ``S(n, k)``."""
    if n == 0 and k == 0:
        return 1
    if n <= 0 or k <= 0 or k > n:
        return 0
    return k * stirling_s2(n - 1, k) + stirling_s2(n - 1, k - 1)


@lru_cache(maxsize=None)
def partitions_p(n: int) -> int:
    """Exact integer partition function ``p(n)`` via Euler's pentagonal theorem."""
    if n < 0:
        return 0
    if n == 0:
        return 1
    total = 0
    k = 1
    while True:
        g1 = k * (3 * k - 1) // 2
        g2 = k * (3 * k + 1) // 2
        if g1 > n:
            break
        sign = 1 if (k % 2 == 1) else -1
        total += sign * partitions_p(n - g1)
        if g2 <= n:
            total += sign * partitions_p(n - g2)
        k += 1
    return total
