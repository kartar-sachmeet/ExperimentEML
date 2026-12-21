"""Supplemental checks. Keep the original shared-group ball run unchanged."""
import json
from pathlib import Path

from flint import acb, arb, ctx

OUT = Path(__file__).with_name("eml_review.json")


def recovery_checks():
    rows = []
    with ctx.workprec(256):
        for family, sign in (("cut", -1), ("shifted", 1)):
            leaves = [arb(1), sign * arb(2).sqrt(), sign * arb(3)/5, sign * arb(2)]
            for j, b in enumerate(leaves):
                h = acb(b).log()
                # Real inputs keep the imaginary radius exactly zero on the cut.
                target = acb(abs(b).log(), -arb.pi() if b < 0 else 0)
                if not h.overlaps(target.conjugate()):
                    raise ArithmeticError((family, j, h))
                errors = []
                for a in leaves:
                    u = a.exp()
                    # exp(u - Log b) = exp(u)/b avoids complex rounding across the cut.
                    inner = acb(u.exp()/b)
                    if not inner.imag.is_zero():
                        raise ArithmeticError(inner)
                    diff = acb(u) - inner.log() - target
                    if not diff.contains(0) or not abs(diff) < arb(2)**-200:
                        raise ArithmeticError((family, a, b, diff))
                    errors.append(abs(diff).upper())
                rows.append(dict(family=family, b="1xyz"[j], target=str(target),
                                 comparisons=len(errors), max_error=str(max(errors))))
    return rows


def separation_checks():
    rows = []
    with ctx.workprec(1024):
        e = arb(1).exp()
        expected = acb(-(1 + e*e).log()/2, -e.atan())
        for n in (5, 8, 12, 16):
            t = arb(n)
            d = (-t*t).exp()
            g, f = t, t*d.exp()
            for label, r in (("corrected", (-t*t-1).exp()), ("reused", (-4*t).exp())):
                # Evaluate both EML nodes, including the parameter exponentials.
                u = acb(0, r).log().log()
                v = acb(g.log(), r).log()

                def probe(x):
                    return u.exp() - (v.exp() - acb(x).log()).log()

                base, gap = probe(g), probe(f)
                if not base.contains(0) or not abs(base) < arb(2)**-500:
                    raise ArithmeticError(base)
                if label == "corrected":
                    if not gap.real < -1 or not gap.overlaps(expected):
                        raise ArithmeticError(gap)
                elif not abs(gap) < 2*d/r:
                    raise ArithmeticError(gap)
                rows.append(dict(t=n, scale=label, at_g=base.str(18), at_f=gap.str(18)))
    return rows


def checks():
    return dict(recovery_256=recovery_checks(), separation_1024=separation_checks())


if __name__ == "__main__":
    OUT.write_text(json.dumps(checks(), indent=2) + "\n")
