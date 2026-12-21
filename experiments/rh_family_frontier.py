"""Exhaust the 2,3 valuation pairs for Axler's Corollary 2 multiplier test.

The published prefix covers 5040 < n <= exp(10^12) (Morrill--Platt,
as quoted in Axler, doi:10.1007/s11139-022-00683-0, section 2).
For n >= exp(10^12), X=log log n >= 1 and
log log(kn) <= X + log(k)/log(n) <= X*(1 + log(k)/10^12).
Thus gain > (1+epsilon)*(1+log(k)/10^12) suffices. All comparisons
use exact rational arithmetic and a rigorous EML enclosure for log(k).
"""
from fractions import Fraction

from flint import arb, ctx

from eml.constants import log_template
from eml.tree import Leaf
from experiments.rh_prime_blocks import real_gate


def prime_gain(p, a, r):
    # r=None gives the limiting gain as the number of added factors tends to infinity.
    q = p**(a+1)
    return Fraction(q, q-1) if r is None else Fraction(q*p**r-1, (q-1)*p**r)


def run():
    factor = 1 + Fraction(315367, 10**12)
    with ctx.workprec(160):
        log = real_gate(log_template(Leaf(1)))
        for a, b, r, s in [(20, 0, 8, 0), (0, 12, 0, 6), (22, 13, 8, 6)]:
            k = 2**r * 3**s
            gain = prime_gain(2, a, r)*prime_gain(3, b, s)
            # Compare the exact gain with the upper endpoint of the cost ball.
            margin = (arb(gain.numerator)/gain.denominator -
                      (arb(factor.numerator)/factor.denominator)*(1+log(arb(k))/10**12))
            if not margin > 0:
                raise ArithmeticError(f"Unresolved rectangle at {(a, b)}")
            print(f"k={k}, exponents <= {a if r else 'any'}, {b if s else 'any'}, margin={margin}")

    # These minimal excluded corners generate the whole complement. Gain decreases
    # in each original exponent and increases with each added exponent.
    for a, b in [(21, 14), (23, 13)]:
        supremum = prime_gain(2, a, None)*prime_gain(3, b, None)
        if not supremum < factor:
            raise ArithmeticError(f"Unresolved upper bound at {(a, b)}")
        print(f"No powers of 2 and 3 reach the published factor at ({a}, {b}) or above")


if __name__ == "__main__":
    run()
