"""Flip each AND-gate input of exp8.aag once. Usage: python3 mutate.py BUILD

Writes bad_gate.aag and bad_port.aag, and muts.txt with a verdict from this file's
own AIG evaluator, which Mutants.lean compares with Lean's.
"""
import sys
from pathlib import Path

d = Path(sys.argv[1])
L = (d / "exp8.aag").read_text().split("\n")
M, I, _, O, A = map(int, L[0].split()[1:])
outs = [int(x) for x in L[1 + I:1 + I + O]]
first = 1 + I + O
ands = [tuple(map(int, x.split())) for x in L[first:first + A]]
FULL = (1 << 256) - 1


def run(gates):
    w = [0] * (M + 1)
    for j in range(I):
        w[j + 1] = sum(1 << x for x in range(256) if x >> j & 1)

    def lit(v):
        return w[v // 2] ^ (FULL if v & 1 else 0)

    for a, b, c in gates:
        w[a // 2] = lit(b) & lit(c)
    return [lit(o) for o in outs]


ref = run(ands)
rtl = [int(x) for x in (d / "exp8.sim").read_text().split()]
assert rtl == [sum((ref[k] >> x & 1) << k for k in range(O)) for x in range(256)], "AIG differs from RTL simulation"
rows = []
for i in range(A):
    for s in (1, 2):
        g = list(ands[i])
        g[s] ^= 1
        rows.append(f"{i} {s} {int(run(ands[:i] + [tuple(g)] + ands[i + 1:]) == ref)}")
(d / "muts.txt").write_text("\n".join(rows))
print(len(rows), "mutants,", sum(r.endswith("1") for r in rows), "equivalent to the original")

bad = list(L)
a, b, c = ands[A // 2]
bad[first + A // 2] = f"{a} {b} {c ^ 1}"
(d / "bad_gate.aag").write_text("\n".join(bad))
swap = {"i0 x[0]": "i0 x[1]", "i1 x[1]": "i1 x[0]"}
(d / "bad_port.aag").write_text("\n".join(swap.get(x, x) for x in L))
