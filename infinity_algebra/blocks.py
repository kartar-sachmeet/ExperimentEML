"""Finite limits of sums c exp(P), c and polynomial coefficients in Q(i)."""

from collections import defaultdict
from enum import Enum, auto

from algebra import ZERO, s, t


class Verdict(Enum):
    NO_FINITE_LIMIT = auto()


def gaussian(x):
    x = s.sympify(x)
    if not all(v.is_Rational for v in x.as_real_imag()):
        raise ValueError(x)
    return x


def finite_limit(terms):
    weights = defaultdict(lambda: s.S.Zero)
    for c, P in terms:
        try:
            poly = s.Poly(P, t)
        except s.PolynomialError as exc:
            raise ValueError(P) from exc
        for coeff in poly.all_coeffs():
            gaussian(coeff)
        weights[poly.as_expr()] += gaussian(c)
    terms = [(c, p) for p, c in weights.items() if c != 0]
    if not terms:
        return ZERO
    result = s.S.Zero
    for c, p in terms:
        real, phase = p.as_real_imag()
        radial = s.Poly(real, t)
        if radial.degree() > 0 and radial.LC() < 0:
            continue
        if radial.degree() > 0 or phase.has(t):
            return Verdict.NO_FINITE_LIMIT
        result += c * s.exp(p)
    return result
