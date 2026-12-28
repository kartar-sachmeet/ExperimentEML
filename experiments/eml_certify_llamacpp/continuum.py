"""What only interval arithmetic gives: bounds over a whole interval instead of at sampled points.

ggml_v_expf (vec.h:1287-1323, also behind silu, gelu_quick and soft_max) evaluates e^b as 1 + p(b) on the reduced range.
Upstream's comment claims a maximum error of 1.45358 + 0.5 ulp for the whole routine. Here Arb proves an upper bound on
the polynomial's own error for every real b with |b| <= ln2/2 + 1e-6 (coefficients exact, fp32 rounding not included)."""
from flint import arb

# hex constants copied from vec.h:1300-1304
C1, C2, C3, C4, C5 = (arb(float.fromhex(h)) for h in ("0x1.ffffecp-1", "0x1.fffdb6p-2", "0x1.555e66p-3", "0x1.573e2ep-5", "0x1.0e4020p-7"))


def expf_polynomial_bound(cells=1 << 15):
    """Mean value form on each cell: |f(b)| <= |f(mid)| + sup|f'| * radius, f = (1 + p(b)) e^-b - 1."""
    p = lambda b: b * (C1 + b * (C2 + b * (C3 + b * (C4 + b * C5))))
    dp = lambda b: C1 + b * (2 * C2 + b * (3 * C3 + b * (4 * C4 + b * 5 * C5)))
    hi = arb(2).log() / 2 + arb("1e-6")
    step = 2 * hi / cells
    rad = step / 2
    worst = lower = ulps = 0.0
    for i in range(cells):
        m = -hi + step * i + rad
        e = (-m).exp()
        at_mid = abs((1 + p(m)) * e - 1)
        ball = m + arb(0, float(rad.upper()) * 1.0000001)
        slope = abs((dp(ball) - 1 - p(ball)) * (-ball).exp())
        cell = at_mid + slope * rad
        worst = max(worst, float(cell.upper()))
        top = ball.exp()  # results in [0.5, 1) have ulp 2^-24, results in [1, 2) have ulp 2^-23
        ulps = max(ulps, float((cell * top).upper()) * 2.0 ** (23 if float(top.lower()) >= 1 else 24))
        lower = max(lower, float(at_mid.lower()))
    return {"interval": "|b| <= ln2/2 + 1e-6", "cells": cells, "proved_upper_bound_rel": worst, "attained_lower_bound_rel": lower,
            "proved_upper_bound_fp32_ulp": ulps, "upstream_claimed_max_ulp": 1.95358, "excludes": "fp32 rounding of the polynomial and of the range reduction"}


if __name__ == "__main__":
    print(expf_polynomial_bound())
