"""Guarded power specialization for an EMLC expression builder and binary32 targets."""
import math
import struct
from numbers import Integral, Real

LOW = 0.9980487823486328
HIGH = 1.0
EXPONENT = 4096
MAX_DROP = EXPONENT * (1.0 - LOW)


def guarded(exponent, bounds):
    """Require real binary32 inputs and keep the original n*(1-x) budget.

    On [1/2, 1], -log(x) <= 2*(1-x), keeping exp in the normal
    range. Integers through 2**24 need no binary32 constant rounding.
    Leave trivial powers and squaring to the compiler.
    """
    if (isinstance(exponent, bool) or not isinstance(exponent, Integral)
            or not 3 <= int(exponent) <= 2**24):
        return False
    try:
        lo, hi = bounds
    except (TypeError, ValueError):
        return False
    return (all(isinstance(x, Real) and not isinstance(x, bool) for x in (lo, hi))
            and 0.5 <= lo <= hi <= HIGH and int(exponent) * (1.0 - float(lo)) <= MAX_DROP)


def lower_power(ctx, base, exponent, *, binary32_bounds=None):
    """Use the ordinary compiler power unless binary32 range evidence is supplied."""
    if not guarded(exponent, binary32_bounds):
        return ctx.pow_const(base, exponent)
    neg_log = ctx.eml(-math.inf, base)
    return ctx.exp(ctx.mul(-int(exponent), neg_log))


def round_binary32(x):
    return struct.unpack(">f", struct.pack(">f", x))[0]


def binary32_power(base, exponent, *, fallback=pow):
    """Scalar target with binary32 input, rounded log/exp and rounded scaling."""
    if not guarded(exponent, (base, base)):
        return fallback(base, exponent)

    if round_binary32(base) != base:
        return fallback(base, exponent)
    neg_log = round_binary32(-math.log(base))  # eml(-inf, base)
    scaled = round_binary32(-int(exponent) * neg_log)
    return round_binary32(math.exp(scaled))
