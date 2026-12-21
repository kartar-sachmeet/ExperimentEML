"""Certify the numerical premises of the (2, 3) prime-block example.

Run with .venv/bin/python -m experiments.rh_prime_blocks from the repository root.
"""
from flint import arb, ctx

from eml.circuit import Circuit
from eml.constants import log_template
from eml.rh import sigma
from eml.tree import EML, Leaf


def real_gate(tree):
    circuit = Circuit()
    root = circuit.from_tree(tree)

    def evaluate(value):
        values, cuts = circuit.evaluate_ball(ctx.prec, env={1: value})
        result = values[root]
        if cuts or not result.imag.is_zero():
            raise ArithmeticError("Uncertified real EML gate")
        return result.real

    return evaluate


def run():
    with ctx.workprec(160):
        x = Leaf(1)
        log = real_gate(log_template(x))
        coeff = real_gate(EML(x, Leaf(0)))(arb.const_euler())

        def margin(n, k, d):
            gain = arb(sigma(k*d)) / (k*sigma(d))
            y = log(log(arb(k*n)))
            return coeff*(gain*log(log(arb(n))) - y) - arb(6483)/(10000*y)

        # The numerical budget is defined even at bases outside the factorization class.
        for n, k, d, positive in [(5303, 6, 12, False), (5304, 6, 12, True),
                                   (5316, 2, 4, False), (5316, 3, 3, False),
                                   (5316, 6, 12, True)]:
            enclosure = margin(n, k, d)
            if not (enclosure > 0 if positive else enclosure < 0):
                raise ArithmeticError(f"Unresolved or unexpected sign at n={n}, k={k}")
            print(f"n={n} k={k} d={d} margin={enclosure}")


if __name__ == "__main__":
    run()
