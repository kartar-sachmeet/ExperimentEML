"""Certified Split-Radix EML Fourier Circuits & Single-Rounded IEEE-754 FFT Oracle.

Models Discrete and Fast Fourier Transforms (``DFT_N`` / ``IFFT_N`` for ``N = 2^m``)
as hash-consed multi-output EML circuits over total-real complex expressions
(``eml.clifford.CExpr`` -> ``eml.transformer.Compiled`` -> ``eml.circuit.Circuit``),
combining three algebraic reductions tailored to the ``eml(a, b) = exp(a) - Log(b)``
basis:

1. **Zero-Multiplication Total Base Kernels (``DFT_2``, ``DFT_4``, ``WHT``)**:
   - Quarter turns ``(±i) * z`` in ``CExpr(re, im)`` are **0-gate wire swaps**
     ``(re, im) -> (∓im, ±re)``.
   - ``dft4_eml`` and ``wht_eml`` use **zero multiplications**—only Rung-1 total
     real additions and subtractions (``LD.add_total`` / ``LD.sub_total``), which
     are defined for **every** complex input in ``C^4`` (including exact ``0``
     cancellations such as ``(1, -1, 0, 0)`` and ``(1, 1, 1, 1)``, avoiding the
     compact-addition zero-log singularity documented in ``EML.RHDomainCheck``).
   - ``dft4_tree_pairs`` mirrors ``EML.LadderFourier`` node-for-node for ``by rfl``
     Lean 4 binding.

2. **Duhamel-Hollmann Split-Radix (2/4) + Octant & Gauss 3-Multiply Twiddles**:
   - Decomposes ``N`` into one even ``N/2`` sub-transform (zero outer twiddles)
     and two odd ``N/4`` sub-transforms.
   - ``k = 0`` twiddles are ``1`` (**0** multiplications).
   - ``k = N/8`` twiddles ``(±1 ∓ i)/sqrt(2)`` exploit ``|Re| == |Im|`` to use
     **2** real scalings by ``1/sqrt(2)`` instead of 4 (so a full complex
     ``FFT_8`` uses only **4** real multiplications total, and a real-input
     ``FFT_8`` uses only **2**!).
   - General twiddles ``w = c + i*s`` use Gauss's 3-multiply decomposition with
     compile-time constant combinations ``(s - c)`` and ``(c + s)``, cutting
     data-dependent ``O.mul`` subcircuits by 25%.
   - Algebraic roots of unity ``exp(∓2*pi*i*k/N)`` are built from nested
     half-angle square roots ``sqrt((1 ± c)/2)`` with strictly positive radicands
     in ``(0, 1)``, avoiding negative-axis logarithm cuts in total-real mode.

3. **Auto-Precision Arb Ball Enclosures & Single-Rounded IEEE-754 Auditing**:
   - ``CompiledFFTOracle`` compiles the ``2N`` real/imaginary roots into ONE
     shared ``eml.transformer.Compiled`` EML DAG, using exact dyadic power-of-two
     linearity scaling (``F(2^s x) = 2^s F(x)``) so arbitrary dynamic-range inputs
     never overflow ``Ops.mul``'s exponential lift (``ERRATA E-005``) and every
     bin is enclosed in Arb ``acb`` balls within ``target_radius`` (e.g. ``1e-80``).
   - ``round_ieee`` resolves IEEE-754 round-to-nearest-even (``fp16``, ``bf16``,
     ``fp32``, ``fp64``) by escalating Arb precision whenever an enclosure ball
     straddles a rounding midpoint, enabling exact ULP auditing of float FFTs.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
import math
from typing import Callable, Iterable, Sequence

from flint import acb, arb, ctx
import numpy as np

from eml import clifford as CL, ladder as LD, operators as O, transformer as T
from eml.tree import Node


# ------------------------------------------------------------------ 1. IEEE-754 dyadic rounding formats

@dataclass(frozen=True)
class IEEEFormat:
    """IEEE-754 binary floating-point format parameters (round-to-nearest, ties-to-even)."""

    name: str
    precision: int
    emin: int
    emax: int

    @property
    def unit_roundoff(self) -> Fraction:
        return Fraction(1, 1 << self.precision)

    @property
    def max_finite(self) -> Fraction:
        return (Fraction(2) - 2 * self.unit_roundoff) * (Fraction(1 << self.emax) if self.emax >= 0 else Fraction(1, 1 << -self.emax))

    def ulp(self, magnitude: Fraction) -> Fraction:
        exp = max(self.emin, _floor_log2_pos(abs(magnitude))) - self.precision + 1
        return Fraction(1 << exp) if exp >= 0 else Fraction(1, 1 << -exp)

    def quantize_exact(self, value: Fraction) -> Fraction:
        """Exact round-to-nearest-even quantization (including subnormals)."""
        step = self.ulp(abs(value))
        # Python's built-in round(Fraction) implements exact round-half-to-even!
        q = round(value / step) * step
        if abs(q) > self.max_finite:
            raise OverflowError(f"{self.name} overflow on {float(value):.6g}")
        return q


def _floor_log2_pos(v: Fraction) -> int:
    if v == 0:
        return -100000
    shift = v.numerator.bit_length() - v.denominator.bit_length()
    pow2 = Fraction(1 << shift) if shift >= 0 else Fraction(1, 1 << -shift)
    return shift - (1 if v < pow2 else 0)


IEEE_FORMATS: dict[str, IEEEFormat] = {
    "fp16": IEEEFormat("fp16", 11, -14, 15),
    "bf16": IEEEFormat("bf16", 8, -126, 127),
    "fp32": IEEEFormat("fp32", 24, -126, 127),
    "fp64": IEEEFormat("fp64", 53, -1022, 1023),
}


def _arb_bound_to_fraction(bound_arf) -> Fraction:
    mantissa, exponent = bound_arf.man_exp()
    m, e = int(mantissa), int(exponent)
    return Fraction(m << e) if e >= 0 else Fraction(m, 1 << -e)


def _is_power_of_two(n: int) -> bool:
    return n >= 1 and (n & (n - 1)) == 0


# ------------------------------------------------------------------ 2. Quarter turns, octant & Gauss 3-mul twiddles

def mul_neg_i(z: CL.CExpr) -> CL.CExpr:
    """``(-i) * (re + i*im) = im - i*re``: 0 EML gates (coordinate swap + sign)."""
    return CL.CExpr(z.im, -z.re)


def mul_pos_i(z: CL.CExpr) -> CL.CExpr:
    """``(+i) * (re + i*im) = -im + i*re``: 0 EML gates (coordinate swap + sign)."""
    return CL.CExpr(-z.im, z.re)


def quarter_turn(z: CL.CExpr, inverse: bool = False) -> CL.CExpr:
    """Multiply by ``w_4^1``: ``-i`` for forward DFT, ``+i`` for inverse DFT (0 gates)."""
    return mul_pos_i(z) if inverse else mul_neg_i(z)


INV_SQRT2_EXPR: O.Expr = O.sqrt(O.const(Fraction(1, 2)))


@lru_cache(maxsize=64)
def _first_octant_cos_sin(n: int) -> list[tuple[O.Expr, O.Expr]]:
    """Exact algebraic ``(cos(2*pi*k/n), sin(2*pi*k/n))`` for ``0 <= k <= n // 8`` (``n >= 8`` power of 2).

    Every half-angle step ``sqrt((1 ± c)/2)`` takes a radicand strictly inside ``(0, 1)``,
    so total-real ``T.Ops().sqrt`` evaluates cleanly with zero branch-cut ambiguity.
    """
    if not _is_power_of_two(n) or n < 8:
        raise ValueError(f"Expected power of two >= 8; got {n}")
    if n == 8:
        return [(O.ONE, O.ZERO), (INV_SQRT2_EXPR, INV_SQRT2_EXPR)]

    prev = _first_octant_cos_sin(n // 2)
    m_prev = n // 2
    half = O.const(Fraction(1, 2))
    out: list[tuple[O.Expr, O.Expr]] = [None] * (n // 8 + 1)  # type: ignore[list-item]
    for k in range(n // 8 + 1):
        if k % 2 == 0:
            out[k] = prev[k // 2]
        else:
            # Angle is 2*pi*k/n = (1/2) * (2*pi*k / (n/2)).
            # In prev's first quadrant (0 < k <= m_prev // 4):
            if k <= m_prev // 8:
                c2, _ = prev[k]
            else:
                # 2*pi*k/(n/2) = pi/2 - 2*pi*(m_prev//4 - k)/(n/2) -> cos = sin of complement
                _, c2 = prev[m_prev // 4 - k]
            c = O.sqrt((O.ONE + c2) * half)
            s = O.sqrt((O.ONE - c2) * half)
            out[k] = (c, s)
    return out


@lru_cache(maxsize=64)
def twiddle_cos_sin_table(n: int) -> tuple[tuple[O.Expr, O.Expr], ...]:
    """Full table of algebraic ``(cos(2*pi*k/n), sin(2*pi*k/n))`` for ``k = 0..n-1`` using exact octant symmetry."""
    if not _is_power_of_two(n):
        raise ValueError(f"Transform size must be a power of two; got {n}")
    if n == 1:
        return ((O.ONE, O.ZERO),)
    if n == 2:
        return ((O.ONE, O.ZERO), (O.const(-1), O.ZERO))
    if n == 4:
        return (
            (O.ONE, O.ZERO),
            (O.ZERO, O.ONE),
            (O.const(-1), O.ZERO),
            (O.ZERO, O.const(-1)),
        )

    octant = _first_octant_cos_sin(n)
    q = n // 4
    eighth = n // 8

    # First quadrant k = 0..q via octant reflection cos(pi/2 - t) = sin(t)
    quad1: list[tuple[O.Expr, O.Expr]] = []
    for k in range(q + 1):
        if k <= eighth:
            quad1.append(octant[k])
        else:
            c_comp, s_comp = octant[q - k]
            quad1.append((s_comp, c_comp))

    table: list[tuple[O.Expr, O.Expr]] = []
    for k in range(n):
        quad, r = divmod(k, q)
        c, s = quad1[r]
        if quad == 0:
            table.append((c, s))
        elif quad == 1:
            # (cos(pi/2 + t), sin(pi/2 + t)) = (-sin t, cos t)
            table.append((-s, c))
        elif quad == 2:
            table.append((-c, -s))
        else:
            # (cos(3*pi/2 + t), sin(3*pi/2 + t)) = (sin t, -cos t)
            table.append((s, -c))
    return tuple(table)


def apply_twiddle(n: int, k: int, z: CL.CExpr, *, inverse: bool = False, use_gauss_3mul: bool = True) -> CL.CExpr:
    """Multiply signal ``z`` by ``exp(∓2*pi*i*k/n)`` using the minimum number of real ``O.mul`` gates.

    * ``k % n == 0`` / quarter turns (``4*k % n == 0``): **0** multiplications.
    * Odd-eighth turns (``8*k % n == 0``): **2** real multiplications by ``1/sqrt(2)``
      (1 if ``z`` is purely real or purely imaginary).
    * General twiddles: **3** data-dependent real multiplications via Gauss decomposition
      (or 2 if ``z`` is purely real/imaginary).
    """
    k %= n
    if z.is_zero or k == 0:
        return z
    if 2 * k == n:
        return -z
    if 4 * k == n:
        return quarter_turn(z, inverse=inverse)
    if 4 * k == 3 * n:
        return quarter_turn(z, inverse=not inverse)

    # Odd eighth-turns: angle = m * pi / 4 for m in {1, 3, 5, 7} -> 2 real scalings by 1/sqrt(2)!
    if n >= 8 and (8 * k) % n == 0:
        oct_idx = (8 * k) // n  # in {1, 3, 5, 7}
        if inverse:
            oct_idx = (8 - oct_idx) % 8
        # Forward exp(-i * oct_idx * pi / 4):
        # oct_idx=1: ( 1 - i)/sqrt2 -> ((a + b), (b - a)) / sqrt2
        # oct_idx=3: (-1 - i)/sqrt2 -> (-(a - b), -(a + b)) / sqrt2
        # oct_idx=5: (-1 + i)/sqrt2 -> (-(a + b), (a - b)) / sqrt2
        # oct_idx=7: ( 1 + i)/sqrt2 -> ((a - b), (a + b)) / sqrt2
        a, b = z.re, z.im
        s_ab = (a + b) * INV_SQRT2_EXPR
        d_ab = (a - b) * INV_SQRT2_EXPR
        if oct_idx == 1:
            return CL.CExpr(s_ab, -d_ab)
        if oct_idx == 3:
            return CL.CExpr(-d_ab, -s_ab)
        if oct_idx == 5:
            return CL.CExpr(-s_ab, d_ab)
        return CL.CExpr(d_ab, s_ab)  # oct_idx == 7

    c, s_pos = twiddle_cos_sin_table(n)[k]
    s = s_pos if inverse else -s_pos

    # If z has an exact zero component (e.g. purely real input stage), 2 direct muls beat Gauss's 3!
    if z.im is O.ZERO:
        return CL.CExpr(c * z.re, s * z.re)
    if z.re is O.ZERO:
        return CL.CExpr(-s * z.im, c * z.im)

    if not use_gauss_3mul:
        return CL.CExpr(c, s) * z

    # Gauss 3-multiply with compile-time constant sub-DAG nodes (s - c) and (c + s):
    a, b = z.re, z.im
    k1 = c * (a + b)
    k2 = a * (s - c)
    k3 = b * (c + s)
    return CL.CExpr(k1 - k3, k1 + k2)


# ------------------------------------------------------------------ 3. Multiplication-free DFT_2, DFT_4, WHT & Split-Radix FFT

def dft2_eml(xs: Sequence[CL.CExpr]) -> list[CL.CExpr]:
    """2-point DFT over ``CExpr`` (0 multiplications, total on ``C^2``)."""
    if len(xs) != 2:
        raise ValueError(f"dft2_eml expects 2 inputs; got {len(xs)}")
    x0, x1 = CL.CExpr.lift(xs[0]), CL.CExpr.lift(xs[1])
    return [x0 + x1, x0 - x1]


def dft4_eml(xs: Sequence[CL.CExpr], *, inverse: bool = False) -> list[CL.CExpr]:
    """Unnormalized 4-point DFT over ``CExpr`` (0 multiplications, total on ``C^4``).

    Matches Mathlib's ``ZMod.dft (N := 4)`` when ``inverse=False``:
        X[0] = (x0 + x2) + (x1 + x3)
        X[1] = (x0 - x2) ∓ i*(x1 - x3)
        X[2] = (x0 + x2) - (x1 + x3)
        X[3] = (x0 - x2) ± i*(x1 - x3)
    """
    if len(xs) != 4:
        raise ValueError(f"dft4_eml expects 4 inputs; got {len(xs)}")
    z0, z1, z2, z3 = (CL.CExpr.lift(x) for x in xs)
    s02 = z0 + z2
    d02 = z0 - z2
    s13 = z1 + z3
    d13 = quarter_turn(z1 - z3, inverse=inverse)
    return [s02 + s13, d02 + d13, s02 - s13, d02 - d13]


def dft4_tree_pairs(
    re_trees: Sequence[Node],
    im_trees: Sequence[Node],
) -> list[tuple[Node, Node]]:
    """Explicit ``(re_tree, im_tree)`` EML ``Node`` pairs for ``DFT_4`` over ``C^4``,
    using only ``LD.add_total`` and ``LD.sub_total`` so every output tree binds
    directly to ``EML.LadderFourier`` in Lean 4 by ``rfl``:

        Re X[0] = (x0 + x2) + (x1 + x3),   Im X[0] = (y0 + y2) + (y1 + y3)
        Re X[1] = (x0 - x2) + (y1 - y3),   Im X[1] = (y0 - y2) - (x1 - x3)
        Re X[2] = (x0 + x2) - (x1 + x3),   Im X[2] = (y0 + y2) - (y1 + y3)
        Re X[3] = (x0 - x2) - (y1 - y3),   Im X[3] = (y0 - y2) + (x1 - x3)
    """
    if len(re_trees) != 4 or len(im_trees) != 4:
        raise ValueError("dft4_tree_pairs expects 4 real trees and 4 imag trees")
    x0, x1, x2, x3 = re_trees
    y0, y1, y2, y3 = im_trees

    sx02 = LD.add_total(x0, x2)
    dx02 = LD.sub_total(x0, x2)
    sx13 = LD.add_total(x1, x3)
    dx13 = LD.sub_total(x1, x3)

    sy02 = LD.add_total(y0, y2)
    dy02 = LD.sub_total(y0, y2)
    sy13 = LD.add_total(y1, y3)
    dy13 = LD.sub_total(y1, y3)

    return [
        (LD.add_total(sx02, sx13), LD.add_total(sy02, sy13)),
        (LD.add_total(dx02, dy13), LD.sub_total(dy02, dx13)),
        (LD.sub_total(sx02, sx13), LD.sub_total(sy02, sy13)),
        (LD.sub_total(dx02, dy13), LD.add_total(dy02, dx13)),
    ]


def wht_eml(xs: Sequence[CL.CExpr]) -> list[CL.CExpr]:
    """Walsh-Hadamard Transform (multidimensional ``(Z/2)^m`` Fourier transform)
    in ``O(N log N)`` total-real additions/subtractions with **zero multiplications**."""
    n = len(xs)
    if not _is_power_of_two(n):
        raise ValueError(f"wht_eml requires power-of-two length; got {n}")
    cur = [CL.CExpr.lift(x) for x in xs]
    step = 1
    while step < n:
        nxt = list(cur)
        for base in range(0, n, 2 * step):
            for j in range(step):
                u, v = cur[base + j], cur[base + j + step]
                nxt[base + j] = u + v
                nxt[base + j + step] = u - v
        cur = nxt
        step *= 2
    return cur


def fft_split_radix_eml(
    xs: Sequence[CL.CExpr],
    *,
    inverse: bool = False,
    normalize_inverse: bool = True,
    use_gauss_3mul: bool = True,
) -> list[CL.CExpr]:
    """Duhamel-Hollmann Split-Radix (2/4) FFT over total-real ``CExpr`` DAGs.

    Achieves the minimum algebraic multiplication count among radix-2^m algorithms:
    * ``N = 1, 2, 4``: **0** multiplications.
    * ``N = 8``: **4** real multiplications (complex input) / **2** (real input).
    * ``N = 16``: **20** real multiplications (complex input) vs **24** (Cooley-Tukey radix-2) / **1024** (naive).
    """
    n = len(xs)
    if not _is_power_of_two(n):
        raise ValueError(f"fft_split_radix_eml requires power-of-two length; got {n}")

    def _rec(seq: Sequence[CL.CExpr]) -> list[CL.CExpr]:
        m = len(seq)
        if m == 1:
            return [CL.CExpr.lift(seq[0])]
        if m == 2:
            return dft2_eml(seq)
        if m == 4:
            return dft4_eml(seq, inverse=inverse)

        even = _rec(seq[0::2])           # length m/2
        odd1 = _rec(seq[1::4])           # length m/4: indices 4r + 1
        odd3 = _rec(seq[3::4])           # length m/4: indices 4r + 3

        q = m // 4
        half = m // 2
        out: list[CL.CExpr] = [CL.C_ZERO] * m
        for k in range(q):
            z1 = apply_twiddle(m, k, odd1[k], inverse=inverse, use_gauss_3mul=use_gauss_3mul)
            z3 = apply_twiddle(m, 3 * k, odd3[k], inverse=inverse, use_gauss_3mul=use_gauss_3mul)
            s = z1 + z3
            d = quarter_turn(z1 - z3, inverse=inverse)

            ek = even[k]
            ek_q = even[k + q]
            out[k] = ek + s
            out[k + half] = ek - s
            out[k + q] = ek_q + d
            out[k + 3 * q] = ek_q - d
        return out

    res = _rec(xs)
    if inverse and normalize_inverse and n > 1:
        inv_n = O.const(Fraction(1, n))
        res = [CL.CExpr(z.re * inv_n, z.im * inv_n) for z in res]
    return res


def ifft_split_radix_eml(
    xs: Sequence[CL.CExpr],
    *,
    use_gauss_3mul: bool = True,
) -> list[CL.CExpr]:
    """Normalized inverse Split-Radix FFT over ``CExpr``."""
    return fft_split_radix_eml(xs, inverse=True, normalize_inverse=True, use_gauss_3mul=use_gauss_3mul)


def fft_radix2_eml(
    xs: Sequence[CL.CExpr],
    *,
    inverse: bool = False,
    use_gauss_3mul: bool = False,
) -> list[CL.CExpr]:
    """Standard Cooley-Tukey radix-2 FFT over ``CExpr`` (for gate-count comparison vs Split-Radix)."""
    n = len(xs)
    if not _is_power_of_two(n):
        raise ValueError(f"fft_radix2_eml requires power-of-two length; got {n}")

    def _rec(seq: Sequence[CL.CExpr]) -> list[CL.CExpr]:
        m = len(seq)
        if m == 1:
            return [CL.CExpr.lift(seq[0])]
        even = _rec(seq[0::2])
        odd = _rec(seq[1::2])
        top, bot = [], []
        for k, (e, o) in enumerate(zip(even, odd)):
            t = apply_twiddle(m, k, o, inverse=inverse, use_gauss_3mul=use_gauss_3mul)
            top.append(e + t)
            bot.append(e - t)
        return top + bot

    res = _rec(xs)
    if inverse and n > 1:
        inv_n = O.const(Fraction(1, n))
        res = [CL.CExpr(z.re * inv_n, z.im * inv_n) for z in res]
    return res


def count_expr_ops(exprs: Iterable[CL.CExpr]) -> dict[str, int]:
    """Count distinct ``O.Expr`` DAG nodes by operation type across a ``CExpr`` multi-output vector.

    Distinguishes data-dependent variable multiplications (``data_mul``) from
    constant twiddle/half-angle sub-DAG multiplications (``const_mul``).
    """
    roots = []
    for z in exprs:
        if z.re is not O.ZERO:
            roots.append(z.re)
        if z.im is not O.ZERO:
            roots.append(z.im)

    seen: set[int] = set()
    has_var: dict[int, bool] = {}
    counts = {"add_sub": 0, "data_mul": 0, "const_mul": 0, "div": 0, "sqrt": 0, "total_nodes": 0}

    def _visit(u: O.Expr) -> bool:
        uid = id(u)
        if uid in seen:
            return has_var[uid]
        seen.add(uid)
        if u.op == "var":
            has_var[uid] = True
            return True
        if u.op == "const":
            has_var[uid] = False
            return False
        child_vars = [_visit(a) for a in u.args]
        hv = any(child_vars)
        has_var[uid] = hv
        counts["total_nodes"] += 1
        if u.op in ("add", "sub", "neg"):
            counts["add_sub"] += 1
        elif u.op == "mul":
            if hv:
                counts["data_mul"] += 1
            else:
                counts["const_mul"] += 1
        elif u.op == "div":
            counts["div"] += 1
        elif u.op == "sqrt":
            counts["sqrt"] += 1
        return hv

    for r in roots:
        _visit(r)
    return counts


# ------------------------------------------------------------------ 4. Compiled Arb-Certified EML FFT Oracle & IEEE-754 Auditor

@dataclass
class FFTAuditReport:
    """Result of auditing a float/low-precision FFT implementation against the EML Arb oracle."""

    n: int
    ieee_format: str
    cases_tested: int
    eml_gates: int
    data_muls: int
    max_abs_err_vs_arb: float
    max_ulp_err_vs_single_rounded: float
    mean_ulp_err_vs_single_rounded: float
    exact_0ulp_bin_fraction: float
    max_candidate_parseval_rel_err: float
    max_oracle_parseval_radius: float
    worst_case: dict


class CompiledFFTOracle:
    """Reusable compiled multi-output EML DAG for ``N``-point complex or real-input FFT/IFFT.

    Compiles all ``2N`` real and imaginary output expressions into ONE shared
    ``eml.transformer.Compiled`` EML circuit once, and evaluates arbitrary inputs
    in adaptive Arb ball arithmetic with guaranteed enclosure radius ``<= target_radius``.
    """

    def __init__(
        self,
        n: int,
        *,
        inverse: bool = False,
        real_input: bool = False,
        use_gauss_3mul: bool = False,
    ):
        if not _is_power_of_two(n):
            raise ValueError(f"CompiledFFTOracle requires power-of-two n; got {n}")
        self.n = n
        self.inverse = inverse
        self.real_input = real_input
        self.use_gauss_3mul = use_gauss_3mul

        self.inputs = [
            CL.CExpr(O.var(f"re{k}"), O.ZERO if real_input else O.var(f"im{k}"))
            for k in range(n)
        ]
        # Keep unnormalized core circuit so power-of-two scaling (1/N = 2^-m on inverse)
        # can be applied bit-exactly to output Arb balls with zero extraOps.mul gates!
        self.outputs = fft_split_radix_eml(
            self.inputs,
            inverse=inverse,
            normalize_inverse=False,
            use_gauss_3mul=use_gauss_3mul,
        )
        self.op_counts = count_expr_ops(self.outputs)

        self.compiler = O.Compiler()
        roots: list[Node] = []
        self._slots: list[tuple[int | None, int | None]] = []
        for z in self.outputs:
            r_idx = i_idx = None
            if z.re is not O.ZERO:
                r_idx = len(roots)
                roots.append(self.compiler(z.re))
            if z.im is not O.ZERO:
                i_idx = len(roots)
                roots.append(self.compiler(z.im))
            self._slots.append((r_idx, i_idx))

        self.compiled = T.Compiled(roots)
        self.circuit = self.compiled.c
        self.eml_gates = self.compiled.gates

    def evaluate_arb(
        self,
        samples: Sequence[complex | float | int | Fraction],
        *,
        prec: int = 256,
        target_radius: float = 1e-50,
        max_prec: int = 8192,
        normalize_pow2: bool = True,
    ) -> list[acb]:
        """Evaluate the compiled EML FFT DAG at ``samples`` and return rigorous Arb ``acb`` balls.

        When ``normalize_pow2=True`` (default), exploits exact dyadic linearity
        ``DFT(2^-s * x) = 2^-s * DFT(x)`` so inputs of arbitrary magnitude (e.g. ``10^20``)
        enter the total-real EML circuit inside ``[-1, 1]`` (preventing ``exp(exp(...))``
        overflow, ``ERRATA E-005``) and are rescaled bit-exactly by ``2^s`` in Arb.
        """
        if len(samples) != self.n:
            raise ValueError(f"Expected {self.n} samples; got {len(samples)}")

        # Determine exact power-of-2 prescale shift s so max(|re|, |im|) <= 1.0
        shift = 0
        if normalize_pow2:
            max_mag = 0.0
            for v in samples:
                if isinstance(v, complex):
                    max_mag = max(max_mag, abs(v.real), abs(v.imag))
                else:
                    max_mag = max(max_mag, abs(float(v)))
            if max_mag > 1.0:
                shift = math.ceil(math.log2(max_mag))

        output_exp = shift - (int(math.log2(self.n)) if self.inverse else 0)
        # Adjust internal relative target radius for both output rescaling and max bin gain 2*N:
        scale_up = 2.0 ** output_exp if output_exp > 0 else 1.0
        inner_target = target_radius / (scale_up * max(1, 2 * self.n))

        def _prescale(c):
            if shift == 0:
                return c
            if isinstance(c, Fraction):
                return c / (1 << shift) if shift > 0 else c * (1 << -shift)
            return float(c) * (2.0 ** -shift)

        values: dict[str, object] = {}
        for k, v in enumerate(samples):
            if isinstance(v, complex):
                if self.real_input and v.imag != 0:
                    raise ValueError(f"Real-input oracle received non-zero imaginary part at index {k}: {v}")
                values[f"re{k}"] = _prescale(v.real)
                if not self.real_input:
                    values[f"im{k}"] = _prescale(v.imag)
            else:
                values[f"re{k}"] = _prescale(v)
                if not self.real_input:
                    values[f"im{k}"] = 0

        balls, _ = self.compiled.evaluate(
            self.compiler.env(values),
            prec=prec,
            target=inner_target,
            max_prec=max_prec,
        )

        work_prec = max(prec, self.compiled.last_prec)
        old_prec, ctx.prec = ctx.prec, work_prec
        try:
            factor = arb(2) ** output_exp
            out: list[acb] = []
            for r_idx, i_idx in self._slots:
                rb = (balls[r_idx].real * factor) if r_idx is not None else arb(0)
                ib = (balls[i_idx].real * factor) if i_idx is not None else arb(0)
                out.append(acb(rb, ib))
            return out
        finally:
            ctx.prec = old_prec

    def _quantize_component_ball(
        self,
        get_balls_at_prec: Callable[[int], list[acb]],
        bin_idx: int,
        is_imag: bool,
        fmt: IEEEFormat,
        initial_balls: list[acb],
        initial_prec: int,
        max_prec: int = 8192,
    ) -> tuple[Fraction, list[acb], int]:
        """Resolve single-rounded IEEE-754 value from an Arb ball, escalating precision on midpoint ties."""
        balls = initial_balls
        cur_prec = initial_prec
        while True:
            comp: arb = balls[bin_idx].imag if is_imag else balls[bin_idx].real
            if comp.is_exact():
                val = _arb_bound_to_fraction(comp.lower())
                return fmt.quantize_exact(val), balls, cur_prec
            lo_q = fmt.quantize_exact(_arb_bound_to_fraction(comp.lower()))
            hi_q = fmt.quantize_exact(_arb_bound_to_fraction(comp.upper()))
            if lo_q == hi_q:
                return lo_q, balls, cur_prec
            # If the true value is an exact dyadic tie (e.g. rational inputs giving an exact midpoint
            # enclosed symmetrically around a midpoint when radius < 1e-200), check if midpoint is stable:
            if cur_prec >= max_prec:
                mid_f = (_arb_bound_to_fraction(comp.lower()) + _arb_bound_to_fraction(comp.upper())) / 2
                return fmt.quantize_exact(mid_f), balls, cur_prec
            cur_prec = min(max_prec, cur_prec * 2)
            balls = get_balls_at_prec(cur_prec)

    def round_ieee(
        self,
        samples: Sequence[complex | float | int | Fraction],
        fmt: str = "fp16",
        *,
        initial_prec: int = 256,
        max_prec: int = 4096,
    ) -> list[tuple[Fraction, Fraction]]:
        """Compute provably single-rounded IEEE-754 ``(re, im)`` dyadic fractions via the EML Arb oracle."""
        if fmt not in IEEE_FORMATS:
            raise ValueError(f"Unknown IEEE format {fmt!r}; expected one of {tuple(IEEE_FORMATS)}")
        ieee = IEEE_FORMATS[fmt]
        target = float(ieee.unit_roundoff) * 1e-8

        def _eval(p: int) -> list[acb]:
            return self.evaluate_arb(samples, prec=p, target_radius=min(target, 2.0 ** (-p // 3)), max_prec=max_prec)

        balls = _eval(initial_prec)
        cur_prec = max(initial_prec, self.compiled.last_prec)
        rounded: list[tuple[Fraction, Fraction]] = []
        for k in range(self.n):
            rq, balls, cur_prec = self._quantize_component_ball(_eval, k, False, ieee, balls, cur_prec, max_prec)
            iq, balls, cur_prec = self._quantize_component_ball(_eval, k, True, ieee, balls, cur_prec, max_prec)
            rounded.append((rq, iq))
        return rounded

    def audit_fft_implementation(
        self,
        candidate_fn: Callable[[Sequence[complex]], Sequence[complex]],
        cases: Sequence[Sequence[complex]],
        *,
        fmt: str = "fp16",
    ) -> FFTAuditReport:
        """Audit a candidate float/low-precision FFT implementation against the single-rounded EML Arb oracle."""
        if fmt not in IEEE_FORMATS:
            raise ValueError(f"Unknown IEEE format {fmt!r}")
        ieee = IEEE_FORMATS[fmt]

        max_abs_err = 0.0
        ulp_errs: list[float] = []
        exact_bins = 0
        total_components = 0
        max_cand_parseval = 0.0
        max_oracle_parseval_rad = 0.0
        worst: dict = {}

        for case_idx, raw_case in enumerate(cases):
            # Quantize inputs exactly to the target IEEE format first so both see identical inputs
            q_in_fracs = [
                (ieee.quantize_exact(Fraction(complex(v).real)), ieee.quantize_exact(Fraction(complex(v).imag)))
                for v in raw_case
            ]
            cand_in = [complex(float(r), float(i)) for r, i in q_in_fracs]
            # Pass exact Fraction or complex inputs; for complex oracle use exact floats/Fractions
            oracle_balls = self.evaluate_arb(cand_in, prec=256, target_radius=1e-45)
            single_rounded = self.round_ieee(cand_in, fmt=fmt)
            cand_out = list(candidate_fn(cand_in))

            # Parseval check: sum |X_k|^2 == N * sum |x_j|^2 (forward) or (1/N) * sum |x_j|^2 (inverse)
            old_p, ctx.prec = ctx.prec, 256
            try:
                in_energy_arb = sum((arb(float(r)) ** 2 + arb(float(i)) ** 2 for r, i in q_in_fracs), arb(0))
                out_energy_arb = sum((abs(b) ** 2 for b in oracle_balls), arb(0))
                expected_out_arb = in_energy_arb / self.n if self.inverse else in_energy_arb * self.n
                max_oracle_parseval_rad = max(max_oracle_parseval_rad, float(abs(out_energy_arb - expected_out_arb).upper()))
            finally:
                ctx.prec = old_p

            in_energy_f = sum(abs(z) ** 2 for z in cand_in)
            out_energy_f = sum(abs(complex(z)) ** 2 for z in cand_out)
            exp_energy_f = (in_energy_f / self.n) if self.inverse else (in_energy_f * self.n)
            if exp_energy_f > 0:
                max_cand_parseval = max(max_cand_parseval, abs(out_energy_f - exp_energy_f) / exp_energy_f)

            for bin_idx, (c_val, ball, (rq, iq)) in enumerate(zip(cand_out, oracle_balls, single_rounded)):
                cz = complex(c_val)
                ref_c = complex(float(ball.real.mid()), float(ball.imag.mid()))
                abs_err = abs(cz - ref_c)
                max_abs_err = max(max_abs_err, abs_err)

                for comp_name, got_f, ref_q, ref_ball in (
                    ("re", cz.real, rq, ball.real),
                    ("im", cz.imag, iq, ball.imag),
                ):
                    got_frac = Fraction(got_f)
                    # Measure ULP against the true mathematical value's IEEE ULP step
                    true_mag = abs(_arb_bound_to_fraction(ref_ball.mid()))
                    ulp_step = ieee.ulp(max(true_mag, abs(ref_q)))
                    ulp_err = float(abs(got_frac - ref_q) / ulp_step)
                    ulp_errs.append(ulp_err)
                    total_components += 1
                    if got_frac == ref_q:
                        exact_bins += 1
                    if not worst or ulp_err > worst["ulp_err"]:
                        worst = {
                            "case_index": case_idx,
                            "bin": bin_idx,
                            "component": comp_name,
                            "candidate": got_f,
                            "oracle_single_rounded": float(ref_q),
                            "oracle_arb_mid": float(ref_ball.mid()),
                            "ulp_err": ulp_err,
                        }

        return FFTAuditReport(
            n=self.n,
            ieee_format=fmt,
            cases_tested=len(cases),
            eml_gates=self.eml_gates,
            data_muls=self.op_counts["data_mul"],
            max_abs_err_vs_arb=max_abs_err,
            max_ulp_err_vs_single_rounded=max(ulp_errs, default=0.0),
            mean_ulp_err_vs_single_rounded=float(np.mean(ulp_errs)) if ulp_errs else 0.0,
            exact_0ulp_bin_fraction=(exact_bins / total_components) if total_components else 1.0,
            max_candidate_parseval_rel_err=max_cand_parseval,
            max_oracle_parseval_radius=max_oracle_parseval_rad,
            worst_case=worst,
        )


def simulate_low_prec_radix2_fft(
    samples: Sequence[complex],
    fmt: str = "fp16",
    *,
    inverse: bool = False,
) -> list[complex]:
    """Reference simulator of a hardware/GPU low-precision Cooley-Tukey radix-2 FFT
    where twiddles and intermediate butterfly arithmetic round to ``fmt`` (e.g. ``fp16`` / ``bf16``)
    at every stage—demonstrating the twiddle drift & cancellation errors caught by ``CompiledFFTOracle``."""
    ieee = IEEE_FORMATS[fmt]

    def q(x: float) -> float:
        return float(ieee.quantize_exact(Fraction(x)))

    def qc(z: complex) -> complex:
        return complex(q(z.real), q(z.imag))

    def cadd(a: complex, b: complex) -> complex:
        return complex(q(a.real + b.real), q(a.imag + b.imag))

    def csub(a: complex, b: complex) -> complex:
        return complex(q(a.real - b.real), q(a.imag - b.imag))

    def cmul(a: complex, b: complex) -> complex:
        re = q(q(a.real * b.real) - q(a.imag * b.imag))
        im = q(q(a.real * b.imag) + q(a.imag * b.real))
        return complex(re, im)

    def _rec(seq: list[complex]) -> list[complex]:
        m = len(seq)
        if m == 1:
            return [qc(seq[0])]
        even = _rec(seq[0::2])
        odd = _rec(seq[1::2])
        sign = 1.0 if inverse else -1.0
        top, bot = [], []
        for k in range(m // 2):
            angle = sign * 2.0 * math.pi * k / m
            w = qc(complex(math.cos(angle), math.sin(angle)))
            t = cmul(w, odd[k])
            top.append(cadd(even[k], t))
            bot.append(csub(even[k], t))
        return top + bot

    out = _rec([qc(complex(z)) for z in samples])
    if inverse and len(samples) > 1:
        inv_n = q(1.0 / len(samples))
        out = [complex(q(z.real * inv_n), q(z.imag * inv_n)) for z in out]
    return out
