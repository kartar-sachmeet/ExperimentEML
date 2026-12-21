"""Finite exact logarithmic spectra on t >> 1."""

from dataclasses import dataclass
from enum import Enum, auto

import sympy as s

t = s.Symbol("t", positive=True)
L = s.log(t)
LL = s.log(L)
I = s.I


class State(Enum):
    ZERO = auto()
    UNKNOWN = auto()
    UNDEFINED = auto()


ZERO, UNKNOWN, UNDEFINED = State


def spectrum(x):
    """Return descending (basis, coefficient) pairs or reject."""

    def rank(m):
        if m == s.exp(s.exp(t)):
            return (5, 0)
        if m == s.exp(t):
            return (4, 0)
        if m == L:
            return (2, 0)
        if m == LL:
            return (1, 0)
        if m == 1:
            return (0, 0)
        b, p = m.as_base_exp()
        if b == t and p.is_Rational:
            return (3 if p > 0 else -1, p)
        raise ValueError(m)

    pairs = []
    for term in s.Add.make_args(s.expand(x)):
        c, m = term.as_independent(t, as_Add=False)
        if not c.is_Rational:
            raise ValueError(c)
        if c:
            pairs.append((m, c))
    return sorted(pairs, key=lambda pair: rank(pair[0]), reverse=True)


def tail(x):
    for m, c in spectrum(x):
        if m == 1:
            return c
        if m.is_Pow and m.exp < 0:
            return s.S.Zero
        return s.oo if c > 0 else -s.oo
    return s.S.Zero


@dataclass(frozen=True)
class Lift:
    F: object = 0
    G: object = 0
    turns: int = 0

    def __post_init__(self):
        for key in ("F", "G"):
            x = s.expand(getattr(self, key))
            spectrum(x)
            object.__setattr__(self, key, x)
        if type(self.turns) is not int:
            raise ValueError("integer sheet required")

    def log(self):
        return self.F + I * (self.G + 2 * s.pi * self.turns)

    def principal(self):
        return self.F + I * s.arg(s.exp(I * self.G))

    def __mul__(self, other):
        if other is ZERO:
            return ZERO
        if isinstance(other, State):
            return other
        return Lift(self.F + other.F, self.G + other.G, self.turns + other.turns)

    def inverse(self):
        return Lift(-self.F, -self.G, -self.turns)

    def conjugate(self):
        return Lift(self.F, -self.G, -self.turns)

    def limit(self):
        r = tail(self.F)
        if r == s.oo:
            return "pole"
        if r == -s.oo:
            return "zero"
        a = tail(self.G)
        return "no limit" if abs(a) == s.oo else s.exp(r + I * a)


def logarithm(z):
    if z is ZERO:
        return UNDEFINED
    return z.log() if isinstance(z, Lift) else z


def difference(a, b):
    """Exact subtraction or symbolic factorization, without assuming a lift."""
    if a.F == b.F and a.G == b.G:
        return ZERO
    return s.exp(a.log()) * (1 - s.exp(b.log() - a.log()))


def family(a, p, b, q, c=0, d=0):
    return Lift(a * t**p + c, b * t**q + d)
