"""EML-Fast-Bilinear v1.1.0: Ring-Generic, FHE/ZK & Block-Matrix Fast Bilinear Kernels.

13 fast bilinear kernels (multiplicative depth == 1).
Epistemic Grade: CERTIFIED_ARB_256B (ExperimentEML / TRUST_BOUNDARY.md).
"""
from __future__ import annotations

from numbers import Integral
from typing import Any, Callable, Sequence

__version__ = "1.1.0"

def _div(val: Any, d: int, div_fn: Callable[[Any, int], Any] | None = None) -> Any:
    if d == 1:
        return val
    if div_fn is not None:
        return div_fn(val, d)
    if isinstance(val, Integral):
        return val // d
    return val / d

def cl20_7mult(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 4
    m0 = ((2 * a[0])) * ((2 * b[0]))
    m1 = (a[0] + a[1] - a[2] + a[3]) * (b[0] + b[2])
    m2 = (a[0] + a[2]) * (- b[0] + b[1] + b[2] - b[3])
    m3 = (a[0] - a[2]) * (- b[0] + b[1] - b[2] + b[3])
    m4 = (a[0] + a[1] + a[2] - a[3]) * (b[0] - b[2])
    m5 = (- a[0] + a[1] - a[2] + a[3]) * (b[0] + b[1] + b[2] - b[3])
    m6 = (- a[0] + a[1] + a[2] - a[3]) * (b[0] + b[1] - b[2] + b[3])
    out[0] = _div((2 * m0) - m1 + m2 + m3 - m4 + m5 + m6, 2, div_fn)
    out[1] = _div(m1 + m2 + m3 + m4, 2, div_fn)
    out[2] = _div(m1 - m2 + m3 - m4 - m5 + m6, 2, div_fn)
    out[3] = _div(m1 - m2 + m3 - m4, 2, div_fn)
    return out

def cl20_7mult_ref(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 4
    out[0] = a[0]*b[0] + a[1]*b[1] + a[2]*b[2] - a[3]*b[3]
    out[1] = a[0]*b[1] + a[1]*b[0] - a[2]*b[3] + a[3]*b[2]
    out[2] = a[0]*b[2] + a[1]*b[3] + a[2]*b[0] - a[3]*b[1]
    out[3] = a[0]*b[3] + a[1]*b[2] - a[2]*b[1] + a[3]*b[0]
    return out

def sym2_matmul_6mult(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 4
    m0 = (a[0] - a[1]) * (b[0] - b[1])
    m1 = (a[1] + a[2]) * (- b[1] - b[2])
    m2 = (- a[1] - a[2]) * (- b[1] + b[2])
    m3 = (- a[0] - a[1]) * (b[0] - b[1])
    m4 = (a[0] + a[1]) * (b[0] + b[1])
    m5 = (a[1] - a[2]) * (b[1] - b[2])
    out[0] = _div(m0 + m4, 2, div_fn)
    out[1] = _div(- m2 + m3 + m4 - m5, 2, div_fn)
    out[2] = _div(- m0 - m1 + m2 - m3, 2, div_fn)
    out[3] = _div(- m1 + m5, 2, div_fn)
    return out

def sym2_matmul_6mult_ref(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 4
    out[0] = a[0]*b[0] + a[1]*b[1]
    out[1] = a[0]*b[1] + a[1]*b[2]
    out[2] = a[1]*b[0] + a[2]*b[1]
    out[3] = a[1]*b[1] + a[2]*b[2]
    return out

def so3_cross_5mult(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 3
    m0 = (- a[1] + a[2]) * (b[0] + b[2])
    m1 = (a[0] + a[2]) * (- b[1] + b[2])
    m2 = (a[0]) * (b[1])
    m3 = (a[1]) * (- b[0])
    m4 = (a[0] - a[1] + a[2]) * (- b[2])
    out[0] = m1 + m2 + m4
    out[1] = m0 - m3 + m4
    out[2] = m2 + m3
    return out

def so3_cross_5mult_ref(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 3
    out[0] = a[1]*b[2] - a[2]*b[1]
    out[1] = - a[0]*b[2] + a[2]*b[0]
    out[2] = a[0]*b[1] - a[1]*b[0]
    return out

def winograd_f23_4mult(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 2
    m0 = ((2 * a[2])) * (b[1] - b[3])
    m1 = (a[0] + a[1] + a[2]) * (- b[1] - b[2])
    m2 = ((-2 * a[0])) * (b[0] - b[2])
    m3 = (- a[0] + a[1] - a[2]) * (- b[1] + b[2])
    out[0] = _div(- m1 - m2 - m3, 2, div_fn)
    out[1] = _div(- m0 - m1 + m3, 2, div_fn)
    return out

def winograd_f23_4mult_ref(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 2
    out[0] = a[0]*b[0] + a[1]*b[1] + a[2]*b[2]
    out[1] = a[0]*b[1] + a[1]*b[2] + a[2]*b[3]
    return out

def winograd_f33_5mult(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 3
    m0 = (a[0]) * ((6 * b[0]) + (-3 * b[1]) + (-6 * b[2]) + (3 * b[3]))
    m1 = (a[0] + a[1] + a[2]) * ((6 * b[1]) + (3 * b[2]) + (-3 * b[3]))
    m2 = (a[0] - a[1] + a[2]) * ((-2 * b[1]) + (3 * b[2]) - b[3])
    m3 = (a[0] + (2 * a[1]) + (4 * a[2])) * (- b[1] + b[3])
    m4 = (a[2]) * ((12 * b[1]) + (-6 * b[2]) + (-12 * b[3]) + (6 * b[4]))
    out[0] = _div(m0 + m1 + m2 + m3, 6, div_fn)
    out[1] = _div(m1 - m2 + (2 * m3), 6, div_fn)
    out[2] = _div(m1 + m2 + (4 * m3) + m4, 6, div_fn)
    return out

def winograd_f33_5mult_ref(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 3
    out[0] = a[0]*b[0] + a[1]*b[1] + a[2]*b[2]
    out[1] = a[0]*b[1] + a[1]*b[2] + a[2]*b[3]
    out[2] = a[0]*b[2] + a[1]*b[3] + a[2]*b[4]
    return out

def rect232_matmul_11mult(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 4
    m0 = (a[1] + (2 * a[4])) * (b[3])
    m1 = (a[4]) * (b[3])
    m2 = (a[3]) * (b[1] + b[5])
    m3 = ((2 * a[0]) - a[1] + a[2] + (2 * a[3]) - a[4] - a[5]) * (b[2] - b[3])
    m4 = (a[2]) * (b[0] + (2 * b[2]) + (-2 * b[3]) + b[4])
    m5 = (a[0] - a[2]) * (b[0] + (2 * b[2]) + (-2 * b[3]))
    m6 = (a[2] - a[5]) * (b[2] - b[3] - b[4] + b[5])
    m7 = (a[2] - a[3]) * (b[0] + (2 * b[2]) + (-2 * b[3]) + b[5])
    m8 = (a[2] + (2 * a[3]) - a[4] - a[5]) * (b[2] - b[3])
    m9 = (a[3] - a[5]) * (b[5])
    m10 = (a[0] - a[3]) * (b[0] - b[1] + (2 * b[2]) + (-2 * b[3]))
    out[0] = m0 + (-2 * m1) - m3 + m4 + m5 + m8
    out[1] = m0 + (-2 * m1) + m2 + m5 + m7 - m10
    out[2] = m1 + m4 + m6 - m7 - m8 - m9
    out[3] = m1 + m2 - m9
    return out

def rect232_matmul_11mult_ref(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 4
    out[0] = a[0]*b[0] + a[1]*b[2] + a[2]*b[4]
    out[1] = a[0]*b[1] + a[1]*b[3] + a[2]*b[5]
    out[2] = a[3]*b[0] + a[4]*b[2] + a[5]*b[4]
    out[3] = a[3]*b[1] + a[4]*b[3] + a[5]*b[5]
    return out

def sym3_matmul_18mult(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 9
    m0 = (a[1] - a[2] - a[3] + a[4]) * (b[1] - b[4])
    m1 = (a[4]) * (b[3] + b[4])
    m2 = (a[1] - a[2]) * (b[1] - b[4])
    m3 = (a[0] + (2 * a[1]) - a[2] + (2 * a[4]) + (-2 * a[5])) * (b[1] + b[2])
    m4 = (a[4] - a[5]) * (b[1] - b[2] - b[4] + b[5])
    m5 = (a[1] - a[3] + a[4]) * (b[1] + b[3] + b[4])
    m6 = (a[2] + (-2 * a[4]) + a[5]) * (b[1] + b[2] - b[4] - b[5])
    m7 = (a[0] + (-2 * a[1]) + a[2] + a[3] - a[4]) * (b[1])
    m8 = (a[0] + a[2]) * (b[0] - b[2])
    m9 = (a[1] - a[2] + a[3] - a[5]) * (b[1] - b[4])
    m10 = (a[1]) * (b[0] - b[2] - b[3] - b[4])
    m11 = (a[2]) * (b[0] + b[1] - b[4] - b[5])
    m12 = (a[0] + a[1] + a[4] - a[5]) * (b[1] + b[2])
    m13 = ((2 * a[0]) + a[1] + (2 * a[2]) + a[4]) * (b[1] + b[2])
    m14 = (a[4]) * (b[1] + b[2] - b[3] + (-2 * b[4]) - b[5])
    m15 = (a[0] + (-2 * a[1]) + (2 * a[2]) + a[3] + (-2 * a[4]) + a[5]) * (b[1])
    m16 = (a[1] - a[2] - a[3] + (2 * a[4]) - a[5]) * (b[1] + (-2 * b[4]))
    m17 = (a[1]) * (b[3] + b[4])
    out[0] = (-2 * m0) + m1 - m3 - m4 + m6 + m8 - m11 + (2 * m12) + m14 - m15 + m16
    out[1] = (4 * m0) + (-3 * m2) + (2 * m9) + m15 - m16 + m17
    out[2] = (-6 * m0) - m1 + (7 * m2) - m3 + m4 - m6 + (-4 * m9) + (2 * m12) - m14 - m15 + m16
    out[3] = (-4 * m0) + (4 * m2) + (2 * m3) + m7 + (-2 * m9) + m10 + (-4 * m12) + m13 - m15 + m16 + m17
    out[4] = (7 * m0) + m1 + (-7 * m2) - m5 + (-2 * m7) + (4 * m9) + (2 * m15) + (-2 * m16) + m17
    out[5] = (-3 * m0) - m1 + (3 * m2) + (2 * m3) + m7 + (-2 * m9) + (-4 * m12) + m13 - m14 - m15 + m16
    out[6] = (-2 * m0) - m1 + (4 * m2) + m3 + m4 - m6 + m7 + (-2 * m9) + m11 + (-3 * m12) + m13 - m14 - m15
    out[7] = m0 + m1 + (-2 * m2) - m7 + m9 + m15
    out[8] = m0 - m1 + (-2 * m2) + m3 - m4 + m7 + m9 + (-3 * m12) + m13 - m14 - m15
    return out

def sym3_matmul_18mult_ref(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 9
    out[0] = a[0]*b[0] + a[1]*b[1] + a[2]*b[2]
    out[1] = a[0]*b[1] + a[1]*b[3] + a[2]*b[4]
    out[2] = a[0]*b[2] + a[1]*b[4] + a[2]*b[5]
    out[3] = a[1]*b[0] + a[3]*b[1] + a[4]*b[2]
    out[4] = a[1]*b[1] + a[3]*b[3] + a[4]*b[4]
    out[5] = a[1]*b[2] + a[3]*b[4] + a[4]*b[5]
    out[6] = a[2]*b[0] + a[4]*b[1] + a[5]*b[2]
    out[7] = a[2]*b[1] + a[4]*b[3] + a[5]*b[4]
    out[8] = a[2]*b[2] + a[4]*b[4] + a[5]*b[5]
    return out

def cl30_21mult(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 8
    m0 = ((2 * a[0])) * ((2 * b[0]))
    m1 = ((2 * a[7])) * ((2 * b[7]))
    m2 = ((2 * a[0]) + (2 * a[7])) * ((2 * b[0]) + (2 * b[7]))
    m3 = (a[0] + a[1] - a[4] + a[5]) * (b[0] + b[4])
    m4 = (a[2] - a[3] + a[6] + a[7]) * (b[3] + b[7])
    m5 = (a[0] + a[1] + a[2] - a[3] - a[4] + a[5] + a[6] + a[7]) * (b[0] + b[3] + b[4] + b[7])
    m6 = (a[0] + a[4]) * (- b[0] + b[1] + b[4] - b[5])
    m7 = (a[3] + a[7]) * (- b[2] + b[3] + b[6] - b[7])
    m8 = (a[0] + a[3] + a[4] + a[7]) * (- b[0] + b[1] - b[2] + b[3] + b[4] - b[5] + b[6] - b[7])
    m9 = (a[0] - a[4]) * (- b[0] + b[1] - b[4] + b[5])
    m10 = (- a[3] + a[7]) * (b[2] - b[3] + b[6] - b[7])
    m11 = (a[0] - a[3] - a[4] + a[7]) * (- b[0] + b[1] + b[2] - b[3] - b[4] + b[5] + b[6] - b[7])
    m12 = (a[0] + a[1] + a[4] - a[5]) * (b[0] - b[4])
    m13 = (- a[2] + a[3] + a[6] + a[7]) * (- b[3] + b[7])
    m14 = (a[0] + a[1] - a[2] + a[3] + a[4] - a[5] + a[6] + a[7]) * (b[0] - b[3] - b[4] + b[7])
    m15 = (- a[0] + a[1] - a[4] + a[5]) * (b[0] + b[1] + b[4] - b[5])
    m16 = (a[2] - a[3] + a[6] - a[7]) * (- b[2] + b[3] + b[6] + b[7])
    m17 = (- a[0] + a[1] + a[2] - a[3] - a[4] + a[5] + a[6] - a[7]) * (b[0] + b[1] - b[2] + b[3] + b[4] - b[5] + b[6] + b[7])
    m18 = (- a[0] + a[1] + a[4] - a[5]) * (b[0] + b[1] - b[4] + b[5])
    m19 = (- a[2] + a[3] + a[6] - a[7]) * (b[2] - b[3] + b[6] + b[7])
    m20 = (- a[0] + a[1] - a[2] + a[3] + a[4] - a[5] + a[6] - a[7]) * (b[0] + b[1] + b[2] - b[3] - b[4] + b[5] + b[6] + b[7])
    out[0] = _div((2 * m0) + (-2 * m1) - m3 + m4 + m6 - m7 + m9 - m10 - m12 + m13 + m15 - m16 + m18 - m19, 2, div_fn)
    out[1] = _div(m3 - m4 + m6 - m7 + m9 - m10 + m12 - m13, 2, div_fn)
    out[2] = _div(- m3 - m4 + m5 + m6 + m7 - m8 - m9 - m10 + m11 + m12 + m13 - m14, 2, div_fn)
    out[3] = _div(- m3 - m4 + m5 + m6 + m7 - m8 - m9 - m10 + m11 + m12 + m13 - m14 + m15 + m16 - m17 - m18 - m19 + m20, 2, div_fn)
    out[4] = _div(m3 - m4 - m6 + m7 + m9 - m10 - m12 + m13 - m15 + m16 + m18 - m19, 2, div_fn)
    out[5] = _div(m3 - m4 - m6 + m7 + m9 - m10 - m12 + m13, 2, div_fn)
    out[6] = _div(- m3 - m4 + m5 - m6 - m7 + m8 - m9 - m10 + m11 - m12 - m13 + m14, 2, div_fn)
    out[7] = _div((-2 * m0) + (-2 * m1) + (2 * m2) + m3 + m4 - m5 - m6 - m7 + m8 - m9 - m10 + m11 + m12 + m13 - m14 - m15 - m16 + m17 - m18 - m19 + m20, 2, div_fn)
    return out

def cl30_21mult_ref(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 8
    out[0] = a[0]*b[0] + a[1]*b[1] + a[2]*b[2] - a[3]*b[3] + a[4]*b[4] - a[5]*b[5] - a[6]*b[6] - a[7]*b[7]
    out[1] = a[0]*b[1] + a[1]*b[0] - a[2]*b[3] + a[3]*b[2] - a[4]*b[5] + a[5]*b[4] - a[6]*b[7] - a[7]*b[6]
    out[2] = a[0]*b[2] + a[1]*b[3] + a[2]*b[0] - a[3]*b[1] - a[4]*b[6] + a[5]*b[7] + a[6]*b[4] + a[7]*b[5]
    out[3] = a[0]*b[3] + a[1]*b[2] - a[2]*b[1] + a[3]*b[0] + a[4]*b[7] - a[5]*b[6] + a[6]*b[5] + a[7]*b[4]
    out[4] = a[0]*b[4] + a[1]*b[5] + a[2]*b[6] - a[3]*b[7] + a[4]*b[0] - a[5]*b[1] - a[6]*b[2] - a[7]*b[3]
    out[5] = a[0]*b[5] + a[1]*b[4] - a[2]*b[7] + a[3]*b[6] - a[4]*b[1] + a[5]*b[0] - a[6]*b[3] - a[7]*b[2]
    out[6] = a[0]*b[6] + a[1]*b[7] + a[2]*b[4] - a[3]*b[5] - a[4]*b[2] + a[5]*b[3] + a[6]*b[0] + a[7]*b[1]
    out[7] = a[0]*b[7] + a[1]*b[6] - a[2]*b[5] + a[3]*b[4] + a[4]*b[3] - a[5]*b[2] + a[6]*b[1] + a[7]*b[0]
    return out

def dual_quat_24mult(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 8
    m0 = (- a[0] + a[1]) * (- b[1] + b[2])
    m1 = (a[0] + a[1]) * (b[0] - b[3])
    m2 = (- a[2] + a[3]) * (b[1] + b[2])
    m3 = (- a[1] + a[2]) * (b[0] + b[1])
    m4 = (a[2] + a[3]) * (b[0] + b[3])
    m5 = (- a[1] - a[2]) * (b[2] - b[3])
    m6 = (a[0] - a[3]) * (- b[2] - b[3])
    m7 = (a[0] + a[3]) * (- b[0] + b[1])
    m8 = (- a[0] + a[1] - a[4] + a[5]) * (- b[1] + b[2] - b[5] + b[6])
    m9 = (a[0] + a[1] + a[4] + a[5]) * (b[0] - b[3] + b[4] - b[7])
    m10 = (- a[2] + a[3] - a[6] + a[7]) * (b[1] + b[2] + b[5] + b[6])
    m11 = (- a[1] + a[2] - a[5] + a[6]) * (b[0] + b[1] + b[4] + b[5])
    m12 = (a[2] + a[3] + a[6] + a[7]) * (b[0] + b[3] + b[4] + b[7])
    m13 = (- a[1] - a[2] - a[5] - a[6]) * (b[2] - b[3] + b[6] - b[7])
    m14 = (a[0] - a[3] + a[4] - a[7]) * (- b[2] - b[3] - b[6] - b[7])
    m15 = (a[0] + a[3] + a[4] + a[7]) * (- b[0] + b[1] - b[4] + b[5])
    m16 = (- a[4] + a[5]) * (- b[5] + b[6])
    m17 = (a[4] + a[5]) * (b[4] - b[7])
    m18 = (- a[6] + a[7]) * (b[5] + b[6])
    m19 = (- a[5] + a[6]) * (b[4] + b[5])
    m20 = (a[6] + a[7]) * (b[4] + b[7])
    m21 = (- a[5] - a[6]) * (b[6] - b[7])
    m22 = (a[4] - a[7]) * (- b[6] - b[7])
    m23 = (a[4] + a[7]) * (- b[4] + b[5])
    out[0] = _div(m0 + m1 + m2 + m3 - m4 + m5 - m6 - m7, 2, div_fn)
    out[1] = _div(m0 + m1 - m2 - m3 + m4 + m5 - m6 + m7, 2, div_fn)
    out[2] = _div(- m0 + m1 + m2 + m3 + m4 - m5 - m6 + m7, 2, div_fn)
    out[3] = _div(m0 - m1 + m2 - m3 + m4 - m5 - m6 - m7, 2, div_fn)
    out[4] = _div(- m0 - m1 - m2 - m3 + m4 - m5 + m6 + m7 + m8 + m9 + m10 + m11 - m12 + m13 - m14 - m15 - m16 - m17 - m18 - m19 + m20 - m21 + m22 + m23, 2, div_fn)
    out[5] = _div(- m0 - m1 + m2 + m3 - m4 - m5 + m6 - m7 + m8 + m9 - m10 - m11 + m12 + m13 - m14 + m15 - m16 - m17 + m18 + m19 - m20 - m21 + m22 - m23, 2, div_fn)
    out[6] = _div(m0 - m1 - m2 - m3 - m4 + m5 + m6 - m7 - m8 + m9 + m10 + m11 + m12 - m13 - m14 + m15 + m16 - m17 - m18 - m19 - m20 + m21 + m22 - m23, 2, div_fn)
    out[7] = _div(- m0 + m1 - m2 + m3 - m4 + m5 + m6 + m7 + m8 - m9 + m10 - m11 + m12 - m13 - m14 - m15 - m16 + m17 - m18 + m19 - m20 + m21 + m22 + m23, 2, div_fn)
    return out

def dual_quat_24mult_ref(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 8
    out[0] = a[0]*b[0] - a[1]*b[1] - a[2]*b[2] - a[3]*b[3]
    out[1] = a[0]*b[1] + a[1]*b[0] + a[2]*b[3] - a[3]*b[2]
    out[2] = a[0]*b[2] - a[1]*b[3] + a[2]*b[0] + a[3]*b[1]
    out[3] = a[0]*b[3] + a[1]*b[2] - a[2]*b[1] + a[3]*b[0]
    out[4] = a[0]*b[4] - a[1]*b[5] - a[2]*b[6] - a[3]*b[7] + a[4]*b[0] - a[5]*b[1] - a[6]*b[2] - a[7]*b[3]
    out[5] = a[0]*b[5] + a[1]*b[4] + a[2]*b[7] - a[3]*b[6] + a[4]*b[1] + a[5]*b[0] + a[6]*b[3] - a[7]*b[2]
    out[6] = a[0]*b[6] - a[1]*b[7] + a[2]*b[4] + a[3]*b[5] + a[4]*b[2] - a[5]*b[3] + a[6]*b[0] + a[7]*b[1]
    out[7] = a[0]*b[7] + a[1]*b[6] - a[2]*b[5] + a[3]*b[4] + a[4]*b[3] + a[5]*b[2] - a[6]*b[1] + a[7]*b[0]
    return out

def cmat2_21mult(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 8
    m0 = (a[0] + a[6]) * (b[0] + b[6])
    m1 = (a[1] + a[7]) * (b[1] + b[7])
    m2 = (a[0] + a[1] + a[6] + a[7]) * (b[0] + b[1] + b[6] + b[7])
    m3 = (a[4] + a[6]) * (b[0])
    m4 = (a[5] + a[7]) * (b[1])
    m5 = (a[4] + a[5] + a[6] + a[7]) * (b[0] + b[1])
    m6 = (a[0]) * (b[2] - b[6])
    m7 = (a[1]) * (b[3] - b[7])
    m8 = (a[0] + a[1]) * (b[2] + b[3] - b[6] - b[7])
    m9 = (a[6]) * (- b[0] + b[4])
    m10 = (a[7]) * (- b[1] + b[5])
    m11 = (a[6] + a[7]) * (- b[0] - b[1] + b[4] + b[5])
    m12 = (a[0] + a[2]) * (b[6])
    m13 = (a[1] + a[3]) * (b[7])
    m14 = (a[0] + a[1] + a[2] + a[3]) * (b[6] + b[7])
    m15 = (- a[0] + a[4]) * (b[0] + b[2])
    m16 = (- a[1] + a[5]) * (b[1] + b[3])
    m17 = (- a[0] - a[1] + a[4] + a[5]) * (b[0] + b[1] + b[2] + b[3])
    m18 = (a[2] - a[6]) * (b[4] + b[6])
    m19 = (a[3] - a[7]) * (b[5] + b[7])
    m20 = (a[2] + a[3] - a[6] - a[7]) * (b[4] + b[5] + b[6] + b[7])
    out[0] = m0 - m1 + m9 - m10 - m12 + m13 + m18 - m19
    out[1] = - m0 - m1 + m2 - m9 - m10 + m11 + m12 + m13 - m14 - m18 - m19 + m20
    out[2] = m6 - m7 + m12 - m13
    out[3] = - m6 - m7 + m8 - m12 - m13 + m14
    out[4] = m3 - m4 + m9 - m10
    out[5] = - m3 - m4 + m5 - m9 - m10 + m11
    out[6] = m0 - m1 - m3 + m4 + m6 - m7 + m15 - m16
    out[7] = - m0 - m1 + m2 + m3 + m4 - m5 - m6 - m7 + m8 - m15 - m16 + m17
    return out

def cmat2_21mult_ref(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 8
    out[0] = a[0]*b[0] - a[1]*b[1] + a[2]*b[4] - a[3]*b[5]
    out[1] = a[0]*b[1] + a[1]*b[0] + a[2]*b[5] + a[3]*b[4]
    out[2] = a[0]*b[2] - a[1]*b[3] + a[2]*b[6] - a[3]*b[7]
    out[3] = a[0]*b[3] + a[1]*b[2] + a[2]*b[7] + a[3]*b[6]
    out[4] = a[4]*b[0] - a[5]*b[1] + a[6]*b[4] - a[7]*b[5]
    out[5] = a[4]*b[1] + a[5]*b[0] + a[6]*b[5] + a[7]*b[4]
    out[6] = a[4]*b[2] - a[5]*b[3] + a[6]*b[6] - a[7]*b[7]
    out[7] = a[4]*b[3] + a[5]*b[2] + a[6]*b[7] + a[7]*b[6]
    return out

def quat_8mult(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 4
    m0 = (- a[0] + a[1]) * (- b[1] + b[2])
    m1 = (a[0] + a[1]) * (b[0] - b[3])
    m2 = (- a[2] + a[3]) * (b[1] + b[2])
    m3 = (- a[1] + a[2]) * (b[0] + b[1])
    m4 = (a[2] + a[3]) * (b[0] + b[3])
    m5 = (- a[1] - a[2]) * (b[2] - b[3])
    m6 = (a[0] - a[3]) * (- b[2] - b[3])
    m7 = (a[0] + a[3]) * (- b[0] + b[1])
    out[0] = _div(m0 + m1 + m2 + m3 - m4 + m5 - m6 - m7, 2, div_fn)
    out[1] = _div(m0 + m1 - m2 - m3 + m4 + m5 - m6 + m7, 2, div_fn)
    out[2] = _div(- m0 + m1 + m2 + m3 + m4 - m5 - m6 + m7, 2, div_fn)
    out[3] = _div(m0 - m1 + m2 - m3 + m4 - m5 - m6 - m7, 2, div_fn)
    return out

def quat_8mult_ref(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 4
    out[0] = a[0]*b[0] - a[1]*b[1] - a[2]*b[2] - a[3]*b[3]
    out[1] = a[0]*b[1] + a[1]*b[0] + a[2]*b[3] - a[3]*b[2]
    out[2] = a[0]*b[2] - a[1]*b[3] + a[2]*b[0] + a[3]*b[1]
    out[3] = a[0]*b[3] + a[1]*b[2] - a[2]*b[1] + a[3]*b[0]
    return out

def sym4_matmul_44mult(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 16
    m0 = (a[0] + (-2 * a[1]) + a[4] + a[7] + (-2 * a[8]) + a[9]) * (b[1] + b[8]);
    m1 = (a[1] + a[8]) * (b[0] + (3 * b[1]) + (2 * b[4]) + b[7] + (3 * b[8]) + (2 * b[9]));
    m2 = (a[1] - a[4] + a[8] - a[9]) * (b[1] + (2 * b[4]) + b[8] + (2 * b[9]));
    m3 = (a[1] - a[4] + a[8] - a[9]) * (b[4] + b[9]);
    m4 = (a[1] + a[8]) * (b[1] + b[4] + b[8] + b[9]);
    m5 = (a[0] + a[7]) * (b[0] + b[1] + b[7] + b[8]);
    m6 = (a[2] + a[3] + a[7] + a[8]) * (b[0] + b[1]);
    m7 = (a[2] + a[3] - a[5] - a[6] + a[7] - a[9]) * (b[1]);
    m8 = (a[5] + (2 * a[6]) + a[8] + (2 * a[9])) * (b[1] + b[4]);
    m9 = (a[2] + a[7]) * (b[0] + b[1]);
    m10 = (a[5] + a[6] + a[8] + a[9]) * (b[1] + b[4]);
    m11 = (a[2] - a[5] + a[7] - a[8]) * (b[1]);
    m12 = (a[0] + a[1]) * (b[3] - b[8]);
    m13 = (a[1] + a[4]) * (b[6] - b[9]);
    m14 = (a[1]) * (b[2] - b[3] - b[5] + b[6] - b[7] + (2 * b[8]) - b[9]);
    m15 = (a[1] + a[4]) * (b[5] - b[6] - b[8] + b[9]);
    m16 = (a[0] + a[1]) * (b[2] + b[3] - b[7] - b[8]);
    m17 = (a[1]) * (b[2] - b[5] - b[7] + b[8]);
    m18 = (a[7] + a[8]) * (- b[1] + b[5]);
    m19 = (a[8] + a[9]) * (- b[4] + b[6]);
    m20 = (a[8]) * (- b[0] + (2 * b[1]) + b[2] - b[3] - b[4] - b[5] + b[6]);
    m21 = (a[8] + a[9]) * (- b[1] + b[3] + b[4] - b[6]);
    m22 = (a[7] + a[8]) * (- b[0] - b[1] + b[2] + b[5]);
    m23 = (a[8]) * (- b[0] + b[1] + b[2] - b[3]);
    m24 = (a[0] + a[1] + a[2] + a[5]) * (b[7] + b[8]);
    m25 = (a[0] + a[2] - a[3] - a[4] + a[5] - a[6]) * (b[8]);
    m26 = (a[1] + a[3] + (2 * a[4]) + (2 * a[6])) * (b[8] + b[9]);
    m27 = (a[0] + a[2]) * (b[7] + b[8]);
    m28 = (a[1] + a[3] + a[4] + a[6]) * (b[8] + b[9]);
    m29 = (a[0] - a[1] + a[2] - a[3]) * (b[8]);
    m30 = (- a[0] + a[2] - a[4] + a[6]) * (b[0] + b[2] + b[4] + b[6]);
    m31 = (- a[1] + a[3] - a[4] + a[6]) * (b[0] + b[2]);
    m32 = (- a[0] + a[2]) * (b[1] + b[3] - b[4] - b[6]);
    m33 = (- a[4] + a[6]) * (- b[0] + b[1] - b[2] + b[5]);
    m34 = (- a[0] - a[1] + a[2] + a[5]) * (b[4] + b[6]);
    m35 = (a[0] - a[1] - a[2] + a[3]) * (b[0] + b[1] + b[2] + b[3]);
    m36 = (- a[1] + a[4] + a[5] - a[6]) * (b[1] + b[4] + b[5] + b[6]);
    m37 = (a[2] + a[6] - a[7] - a[9]) * (b[2] + b[6] + b[7] + b[9]);
    m38 = (a[5] + a[6] - a[8] - a[9]) * (b[2] + b[7]);
    m39 = (a[2] - a[7]) * (b[5] - b[6] + b[8] - b[9]);
    m40 = (a[6] - a[9]) * (- b[2] + b[3] - b[7] + b[8]);
    m41 = (a[2] + a[3] - a[7] - a[8]) * (b[6] + b[9]);
    m42 = (- a[2] + a[5] + a[7] - a[8]) * (b[2] + b[5] + b[7] + b[8]);
    m43 = (a[3] - a[6] - a[8] + a[9]) * (b[3] + b[6] + b[8] + b[9]);
    out[0] = - m0 - m2 + (2 * m3) + m5 - m18 + m22 - m23 - m27 + m29 + m37 + m40 - m41 + m43;
    out[1] = m0 + m2 + (-2 * m3) + m4 + m18 + m20 - m23 + m26 + (-2 * m28) - m29 + m39 + m41;
    out[2] = - m12 + m16 - m17 + m27 - m29;
    out[3] = m12 + m14 - m17 - m26 + (2 * m28) + m29;
    out[4] = m1 - m2 + (2 * m3) + (-2 * m4) + m19 + m21 + m23 - m24 + m25 + m27 - m29 + m38 + m40;
    out[5] = - m3 + m4 + m19 - m20 + m23 - m25 - m26 + m28 + m29 + m37 - m38 + m39 + m42;
    out[6] = m13 + m15 + m17 + m24 - m25 - m27 + m29;
    out[7] = m13 - m14 + m17 + m25 + m26 - m28 - m29;
    out[8] = m9 - m11 - m18 + m22 - m23;
    out[9] = - m8 + (2 * m10) + m11 + m18 + m20 - m23;
    out[10] = - m0 - m2 + (2 * m3) + m5 - m9 + m11 - m12 + m16 - m17 + m30 + m33 - m34 + m36;
    out[11] = m0 + m2 + (-2 * m3) + m4 + m8 + (-2 * m10) - m11 + m12 + m14 - m17 + m32 + m34;
    out[12] = m6 - m7 - m9 + m11 + m19 + m21 + m23;
    out[13] = m7 + m8 - m10 - m11 + m19 - m20 + m23;
    out[14] = m1 - m2 + (2 * m3) + (-2 * m4) - m6 + m7 + m9 - m11 + m13 + m15 + m17 + m31 + m33;
    out[15] = - m3 + m4 - m7 - m8 + m10 + m11 + m13 - m14 + m17 + m30 - m31 + m32 + m35;
    return out


def sym4_matmul_44mult_ref(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 16
    out[0] = a[0]*b[0] + a[1]*b[1] + a[2]*b[2] + a[3]*b[3];
    out[1] = a[0]*b[1] + a[1]*b[4] + a[2]*b[5] + a[3]*b[6];
    out[2] = a[0]*b[2] + a[1]*b[5] + a[2]*b[7] + a[3]*b[8];
    out[3] = a[0]*b[3] + a[1]*b[6] + a[2]*b[8] + a[3]*b[9];
    out[4] = a[1]*b[0] + a[4]*b[1] + a[5]*b[2] + a[6]*b[3];
    out[5] = a[1]*b[1] + a[4]*b[4] + a[5]*b[5] + a[6]*b[6];
    out[6] = a[1]*b[2] + a[4]*b[5] + a[5]*b[7] + a[6]*b[8];
    out[7] = a[1]*b[3] + a[4]*b[6] + a[5]*b[8] + a[6]*b[9];
    out[8] = a[2]*b[0] + a[5]*b[1] + a[7]*b[2] + a[8]*b[3];
    out[9] = a[2]*b[1] + a[5]*b[4] + a[7]*b[5] + a[8]*b[6];
    out[10] = a[2]*b[2] + a[5]*b[5] + a[7]*b[7] + a[8]*b[8];
    out[11] = a[2]*b[3] + a[5]*b[6] + a[7]*b[8] + a[8]*b[9];
    out[12] = a[3]*b[0] + a[6]*b[1] + a[8]*b[2] + a[9]*b[3];
    out[13] = a[3]*b[1] + a[6]*b[4] + a[8]*b[5] + a[9]*b[6];
    out[14] = a[3]*b[2] + a[6]*b[5] + a[8]*b[7] + a[9]*b[8];
    out[15] = a[3]*b[3] + a[6]*b[6] + a[8]*b[8] + a[9]*b[9];
    return out


def mat333_23mult(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 9
    m0 = (a[0] + a[1] + a[2] - a[3] - a[4] - a[7] - a[8]) * (b[4]);
    m1 = (a[0] - a[3]) * (- b[1] + b[4]);
    m2 = (a[4]) * (- b[0] + b[1] + b[3] - b[4] - b[5] - b[6] + b[8]);
    m3 = (- a[0] + a[3] + a[4]) * (b[0] - b[1] + b[4]);
    m4 = (a[3] + a[4]) * (- b[0] + b[1]);
    m5 = (a[0]) * (b[0]);
    m6 = (- a[0] + a[6] + a[7]) * (b[0] - b[2] + b[5]);
    m7 = (- a[0] + a[6]) * (b[2] - b[5]);
    m8 = (a[6] + a[7]) * (- b[0] + b[2]);
    m9 = (a[0] + a[1] + a[2] - a[4] - a[5] - a[6] - a[7]) * (b[5]);
    m10 = (a[7]) * (- b[0] + b[2] + b[3] - b[4] - b[5] - b[6] + b[7]);
    m11 = (- a[2] + a[7] + a[8]) * (b[4] + b[6] - b[7]);
    m12 = (a[2] - a[8]) * (b[4] - b[7]);
    m13 = (a[2]) * (b[6]);
    m14 = (a[7] + a[8]) * (- b[6] + b[7]);
    m15 = (- a[2] + a[4] + a[5]) * (b[5] + b[6] - b[8]);
    m16 = (- a[2] + a[5]) * (- b[5] + b[8]);
    m17 = (a[4] + a[5]) * (- b[6] + b[8]);
    m18 = (a[1]) * (b[3]);
    m19 = (a[5]) * (b[7]);
    m20 = (a[3]) * (b[2]);
    m21 = (a[6]) * (b[1]);
    m22 = (a[8]) * (b[8]);
    out[0] = m5 + m13 + m18;
    out[1] = m0 + m3 + m4 + m5 + m11 + m13 + m14;
    out[2] = m5 + m6 + m8 + m9 + m13 + m15 + m17;
    out[3] = m1 + m2 + m3 + m5 + m13 + m15 + m16;
    out[4] = m1 + m3 + m4 + m5 + m19;
    out[5] = m13 + m15 + m16 + m17 + m20;
    out[6] = m5 + m6 + m7 + m10 + m11 + m12 + m13;
    out[7] = m11 + m12 + m13 + m14 + m21;
    out[8] = m5 + m6 + m7 + m8 + m22;
    return out


def mat333_23mult_ref(a: Sequence[Any], b: Sequence[Any], *, div_fn: Callable[[Any, int], Any] | None = None) -> list[Any]:
    out: list[Any] = [None] * 9
    out[0] = a[0]*b[0] + a[1]*b[3] + a[2]*b[6];
    out[1] = a[0]*b[1] + a[1]*b[4] + a[2]*b[7];
    out[2] = a[0]*b[2] + a[1]*b[5] + a[2]*b[8];
    out[3] = a[3]*b[0] + a[4]*b[3] + a[5]*b[6];
    out[4] = a[3]*b[1] + a[4]*b[4] + a[5]*b[7];
    out[5] = a[3]*b[2] + a[4]*b[5] + a[5]*b[8];
    out[6] = a[6]*b[0] + a[7]*b[3] + a[8]*b[6];
    out[7] = a[6]*b[1] + a[7]*b[4] + a[8]*b[7];
    out[8] = a[6]*b[2] + a[7]*b[5] + a[8]*b[8];
    return out

KERNELS = {
    'cl20_7mult': (cl20_7mult, cl20_7mult_ref, 4, 4, 4, 2),
    'sym2_matmul_6mult': (sym2_matmul_6mult, sym2_matmul_6mult_ref, 3, 3, 4, 2),
    'so3_cross_5mult': (so3_cross_5mult, so3_cross_5mult_ref, 3, 3, 3, 1),
    'winograd_f23_4mult': (winograd_f23_4mult, winograd_f23_4mult_ref, 3, 4, 2, 2),
    'winograd_f33_5mult': (winograd_f33_5mult, winograd_f33_5mult_ref, 3, 5, 3, 6),
    'rect232_matmul_11mult': (rect232_matmul_11mult, rect232_matmul_11mult_ref, 6, 6, 4, 1),
    'sym3_matmul_18mult': (sym3_matmul_18mult, sym3_matmul_18mult_ref, 6, 6, 9, 1),
    'cl30_21mult': (cl30_21mult, cl30_21mult_ref, 8, 8, 8, 2),
    'dual_quat_24mult': (dual_quat_24mult, dual_quat_24mult_ref, 8, 8, 8, 2),
    'cmat2_21mult': (cmat2_21mult, cmat2_21mult_ref, 8, 8, 8, 1),
    'quat_8mult': (quat_8mult, quat_8mult_ref, 4, 4, 4, 2),
    'sym4_matmul_44mult': (sym4_matmul_44mult, sym4_matmul_44mult_ref, 10, 10, 16, 1),
    'mat333_23mult': (mat333_23mult, mat333_23mult_ref, 9, 9, 9, 1),
}
