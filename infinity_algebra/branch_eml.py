"""Sound, incomplete EML calculus. Expressions are integer sums of typed atoms."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from functools import cache

from discovery import fold, leaf, trees, pretty, EML  # repository eml.tree via discovery


class Mode(Enum):
    LIFT = "lifted"
    PRINCIPAL = "principal"


class Kind(Enum):
    EXACT = "exact"
    INVALID = "invalid"
    UNKNOWN = "unknown"


@dataclass(frozen=True, order=True)
class Atom:
    op: str
    arg: Expr = ()


Expr = tuple[tuple[Atom, int], ...]
ZERO: Expr = ()
PI = Atom("i*pi")
ONE = Atom("1")


def add(*terms: Expr) -> Expr:
    total = {}
    for term in terms:
        for atom, n in term:
            total[atom] = total.get(atom, 0) + n
    return tuple(sorted((a, n) for a, n in total.items() if n))


def neg(x: Expr) -> Expr:
    return tuple((a, -n) for a, n in x)


def phase(k: int) -> Expr:
    if type(k) is not int:
        raise TypeError("integer multiples of i*pi only")
    return ((PI, k),) if k else ZERO


def split(x: Expr):
    k = dict(x).get(PI, 0)
    return add(x, phase(-k)), k


@cache
def exp(x: Expr) -> Expr:
    # Reduce only top-level integral sums modulo full turns under exp.
    terms = []
    for a, n in x:
        if a.op == "wrap":
            terms.append(tuple((b, n*m) for b, m in a.arg))
        else:
            terms.append(((a, n),))
    if any(a.op == "wrap" for a, _ in x):
        return exp(add(*terms))
    core, k = split(x)
    if not core:
        result = ((ONE, 1),)
    else:
        result = ((Atom("exp", core), 1),)
    return neg(result) if k % 2 else result


@cache
def real(x: Expr) -> bool:
    return all(a == ONE or a.op.startswith("R") or
               (a.op == "exp" and real(a.arg)) for a, _ in x)


@dataclass(frozen=True)
class Result:
    mode: Mode
    kind: Kind
    rule: str
    value: Expr | None = None
    log: Expr | None = None

    def __post_init__(self):
        if (self.kind is Kind.EXACT) != (self.value is not None):
            raise ValueError("only exact results have values")
        if self.log is not None and (not self.value or exp(self.log) != self.value):
            raise ValueError("inconsistent log witness")


def unit(h: Expr, mode: Mode) -> Result:
    v = exp(h)
    if mode is Mode.LIFT:
        return Result(mode, Kind.EXACT, "induced", v, h)
    if mode is not Mode.PRINCIPAL:
        raise ValueError(mode)
    core, k = split(h)
    if real(core):
        return Result(mode, Kind.EXACT, "strip", v, add(core, phase(k % 2)))
    # Pointwise Log of a proven unit, with no continuity or unwrap claim.
    return Result(mode, Kind.EXACT, "wrapped", v, ((Atom("wrap", h), 1),))


def node(a: Result, b: Result, mode: Mode) -> Result:
    if a.mode is not mode or b.mode is not mode:
        raise ValueError("mixed logarithm conventions")
    if Kind.INVALID in (a.kind, b.kind):
        return Result(mode, Kind.INVALID, "invalid-child")
    if b.value == ZERO:
        return Result(mode, Kind.INVALID, "log-zero")
    if Kind.UNKNOWN in (a.kind, b.kind):
        return Result(mode, Kind.UNKNOWN, "unknown-child")
    if b.log is None:
        return Result(mode, Kind.UNKNOWN, "missing-log")
    if b.log == ZERO:
        return unit(a.value, mode)
    v = add(exp(a.value), neg(b.log))
    return Result(mode, Kind.EXACT, "subtract" if v else "cancel", v)


FAMILIES = {
    "free": ("C", (0, 0, 0)),
    "positive": ("R", (0, 0, 0)),
    "shifted": ("R", (2, -4, 6)),
    "cut": ("R", (-1, 1, 3)),
}


def environment(family: str, mode: Mode):
    domain, offsets = FAMILIES[family]
    env = {0: unit(ZERO, mode)}
    for j, k in enumerate(offsets, 1):
        h = add(((Atom(domain + str(j)), 1),), phase(k))
        env[j] = unit(h, mode)
    return env


def evaluate(tree, family: str, mode: Mode) -> Result:
    env = environment(family, mode)
    return fold(tree, lambda x: env.get(x.id, Result(mode, Kind.UNKNOWN, "unsupported")),
                lambda a, b: node(a, b, mode))
