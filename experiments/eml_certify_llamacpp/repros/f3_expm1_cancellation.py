"""F3: CPU ggml_expm1 is expf(x) - 1, so small inputs give 0. ELU in the same file uses expm1f. Tracked: PR #34819."""
import math

from _lib import lib, np, verdict

x = np.float32([2.9e-8, -2.9e-8, 1e-6, -1e-4])
y, elu = lib.unary("expm1", x), lib.unary("elu", x)
for a, b, c in zip(x, y, elu):
    print(f"x = {a: .3e}  ggml_expm1 = {b: .6e}  exact = {math.expm1(float(a)): .6e}" + (f"  ggml_elu = {c: .6e}" if a < 0 else ""))
verdict(y[0] == 0 and y[1] == 0 and elu[1] != 0 and abs(y[2] / 1e-6 - 1) > 0.02, "ggml_expm1 lost every digit of small inputs")
