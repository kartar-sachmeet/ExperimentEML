"""Exact operations with explicit certificates and conservative fallbacks."""

from algebra import UNDEFINED, UNKNOWN, ZERO, I, Lift, State, s, spectrum, t, tail


def value(z):
    if z is ZERO:
        return s.S.Zero
    if isinstance(z, State):
        return z
    return s.exp(z.log())


def combine(a, b, sign=1):
    """Return exact expression, never infer a continuous log from this alone."""
    if sign not in (-1, 1):
        raise ValueError(sign)
    if UNDEFINED in (a, b):
        return UNDEFINED
    if UNKNOWN in (a, b):
        return UNKNOWN
    if a is ZERO:
        return ZERO if b is ZERO else sign * value(b)
    if b is ZERO:
        return value(a)
    if sign == -1 and (a.F, a.G) == (b.F, b.G):
        return ZERO
    return value(a) * (1 + sign * s.exp(b.log() - a.log()))


def log_sum(a, b, sign=1):
    """Anchor on a. Use the disk |exp(B-A)|<1 or a constant real ratio."""
    result = combine(a, b, sign)
    if result is ZERO:
        return UNDEFINED
    if isinstance(result, State):
        return result
    if b is ZERO:
        return a.log()
    if a is ZERO:
        return b.log() + (I * s.pi if sign < 0 else 0)
    if tail(b.F - a.F) < 0 or (a.F == b.F and a.G == b.G):
        return a.log() + s.log(1 + sign * s.exp(b.log() - a.log()))
    return UNKNOWN


def charge(z):
    """Q on the group of eventually nonzero states."""
    if z is ZERO:
        return UNDEFINED
    return z if isinstance(z, State) else z.F


def log_derivative(z):
    return s.diff(z.log(), t)


def derivative(z):
    return log_derivative(z) * value(z)


def primitive(z):
    """Affine lift only. Return one primitive."""
    k = log_derivative(z)
    if k.has(t):
        return UNKNOWN
    return value(z) / k if k else t * value(z)


def valuation(f, g):
    if abs(tail(g.F)) != s.oo:
        return UNKNOWN
    if not f.F:
        return s.S.Zero
    m, c = spectrum(f.F)[0]
    n, d = spectrum(g.F)[0]
    if m == n:
        return c / d
    return s.sign(c * d) * s.oo if spectrum(m + n)[0][0] == m else s.S.Zero


def clock(z, r):
    """Common power change when expressible in the dictionary."""
    r = s.sympify(r)
    if not r.is_Rational or r <= 0:
        raise ValueError(r)
    try:
        return Lift(*(s.expand_log(x.subs(t, t**r)) for x in (z.F, z.G)), z.turns)
    except ValueError:
        return UNKNOWN


def jet(z, budget):
    """Product signature relative to an amplification budget t**budget."""
    budget = s.sympify(budget)
    if not budget.is_Rational or budget < 0:
        raise ValueError(budget)

    def cut(x):
        return sum(c * m for m, c in spectrum(x) if not (m.is_Pow and m.exp < -budget))

    return Lift(cut(z.F), cut(z.G))


def product(a, b):
    if UNDEFINED in (a, b):
        return UNDEFINED
    if UNKNOWN in (a, b):
        return UNKNOWN
    if ZERO in (a, b):
        return ZERO
    return a * b


def reciprocal(a):
    if a is ZERO:
        return UNDEFINED
    return a if isinstance(a, State) else a.inverse()


def branch(z, choice=0):
    """Integer offset from stored lift or pointwise principal log."""
    if z is ZERO:
        return UNDEFINED
    if isinstance(z, State):
        return z
    if choice == "principal":
        return z.principal()
    if type(choice) is not int:
        raise ValueError(choice)
    return z.log() + 2 * s.pi * I * choice


def spectroscopy(x):
    """Peel exact dictionary terms, keeping oscillatory/unsupported remainder."""
    known = rest = s.S.Zero
    for term in s.Add.make_args(s.expand(x)):
        try:
            spectrum(term)
        except ValueError:
            rest += term
        else:
            known += term
    return spectrum(known), rest


def probe(f, g, budget):
    """Sphere limit of t^budget (f/g-1) on the rational dictionary."""
    delta = jet(f * g.inverse(), budget)
    if delta == Lift():
        return s.S.Zero
    if budget == 0:
        r = delta.limit()
        if r == "zero":
            return -s.S.One
        return r if isinstance(r, str) else r - 1
    if tail(delta.F) != 0:
        return "pole"
    if abs(tail(delta.G)) == s.oo:
        # At phase crossings the real component may still force escape.
        return "pole" if abs(tail(t**budget * delta.F)) == s.oo else "no limit"
    if tail(delta.G) != 0:
        return "pole"
    a, b = tail(t**budget * delta.F), tail(t**budget * delta.G)
    return "pole" if s.oo in (abs(a), abs(b)) else a + I * b
