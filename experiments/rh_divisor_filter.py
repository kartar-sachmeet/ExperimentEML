"""Count integers requiring the full Lagarias gap after the Lean sufficient tests.

Run from the root with .venv/bin/python -m experiments.rh_divisor_filter.
"""
from collections import Counter
import argparse

from flint import arb, ctx
import numpy as np

from eml.circuit import Circuit
from eml.constants import log_template
from eml.tree import EML, Leaf


def run(stop, record_start=None):
    # sigma(n) <= n*H_n, safely within int64 over the supported sieve range.
    sigma = np.zeros(stop + 1, dtype=np.int64)
    for d in range(1, stop + 1):
        sigma[d::d] += d

    x = Leaf(1)
    log, exp = Circuit(), Circuit()
    log_root = log.from_tree(log_template(x))
    exp_root = exp.from_tree(EML(x, Leaf(0)))

    def gate(circuit, root, arg):
        vals, cuts = circuit.evaluate_ball(ctx.prec, env={1: arg})
        z = vals[root]
        if cuts or not z.imag.is_zero():
            raise ArithmeticError("Expected a real gate output away from the branch cut")
        return z.real

    with ctx.workprec(160):
        gamma = arb.const_euler()
        coeff = gate(exp, exp_root, gamma)
        if record_start is not None:
            record = None
            passed, unresolved = [], []
            for n in range(record_start, stop + 1):
                # Compare exact fractions by cross multiplication before invoking EML.
                if record is None or int(sigma[n])*record > int(sigma[record])*n:
                    record = n
                    threshold = coeff*gate(log, log_root, gate(log, log_root, arb(n)) + gamma)
                    if threshold*n > int(sigma[n]):
                        passed.append(n)
                    else:
                        unresolved.append(n)
            print("Passing interval records:", passed)
            print("Records requiring a separate interval check:", unresolved)
            return
        counts = Counter()
        remaining = []
        for n in range(2, stop + 1):
            s = int(sigma[n])
            if n >= 1024 and s <= 3*n:
                counts["three_times"] += 1
                continue
            arg = gate(log, log_root, arb(n)) + gamma
            if arg + coeff*n*gate(log, log_root, arg) > s:
                counts["shifted_log"] += 1
                continue
            remaining.append(n)

        # Evaluate the actual gap only where neither sufficient test succeeded.
        harmonic = arb(0)
        previous = 0
        for n in remaining:
            for k in range(previous+1, n+1):
                harmonic += arb(1)/k
            previous = n
            gap = harmonic + gate(exp, exp_root, harmonic)*gate(log, log_root, harmonic) - int(sigma[n])
            if not gap > 0:
                raise ArithmeticError(f"Strict sign unresolved at n={n}: {gap}")
        print(dict(counts), "full_gap_positive", len(remaining))
        print("Full-gap inputs:", remaining if len(remaining) <= 40 else remaining[:40])
        assert sum(counts.values()) + len(remaining) == stop-1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stop", type=int, default=1_000_000)
    parser.add_argument("--record-start", type=int, help="test running ratio records starting at this integer")
    args = parser.parse_args()
    if not 2 <= args.stop <= 10_000_000:
        parser.error("The supported maximum lies between 2 and 10,000,000.")
    if args.record_start is not None and not 2 <= args.record_start <= args.stop:
        parser.error("Record start must lie between 2 and the sieve limit.")
    run(args.stop, args.record_start)
