"""Directed ball checks at integer clocks. No inference from samples."""

import json
from pathlib import Path

from flint import acb, arb, ctx

ctx.prec = 192
rows = []
for n in [2, 8, 32, 128]:
    t = arb(n)
    h = acb(t + 7 / t**3, arb.pi())
    m = 9 * n**3
    w = (h / m).exp()
    z = (w.log() * m).exp()
    assert z.real < 0 and z.imag.contains(0)
    assert z.overlaps(-h.real.exp())
    d = t * ((1 / t).exp() - 1)
    assert 1 < d < 1 + 1 / t
    rows.append({"t": n, "power": str(z), "residual": str(d)})
Path("balls.json").write_text(json.dumps(rows, indent=2) + "\n")
