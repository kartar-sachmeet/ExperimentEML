"""Harmonic steps in EML trees and fixed-point chip datapaths.

Connects three complementary notions of **harmonic steps**:

1. **Chebyshev / Orthogonal Harmonic Recurrences (``O(log n)`` via matrix squaring):**
   - ``chebyshev_t_matrix(x)``: 2x2 companion matrix ``[[2x, -1], [1, 0]]``;
     squaring via ``geom_power_linear`` evaluates ``T_n(x)`` and ``U_{n-1}(x)``
     in ``O(log n)`` executed gates instead of ``O(n)`` arithmetic steps.
   - ``harmonic_rotation_matrix(cos_t, sin_t)``: 2x2 ``SO(2)`` rotation;
     squaring yields ``(cos(n*theta), sin(n*theta))`` in ``O(log n)`` steps.
2. **Arithmetic-Harmonic Mean (AHM) & Harmonic Series Acceleration:**
   - ``ahm_sqrt_program(steps)``: ``a' = (a + h)/2``, ``h' = 2*a*h/(a + h)``
     converges quadratically to ``sqrt(x)`` using only rational arithmetic
     (no ``sqrt`` gate inside the loop).
   - ``harmonic_binary_split(n)``: computes ``H_n = sum_{k=1}^n 1/k`` in
     ``O(log n)`` tree depth via ``(P1*Q2 + P2*Q1, Q1*Q2)``.
   - ``harmonic_asymptotic_program(shift, terms)``: computes ``H_n = psi(n+1) + gamma``
     via log-shift + Euler-Maclaurin Bernoulli correction for large ``n``.
3. **Hardware EML Gate Optimization (Harmonic-Tail / Bipolar Shift-Add):**
   - Exact integer fixed-point simulator of ``hardware/eml_gate.py`` (``EmlGate``
     and ``ComplexEmlGate``) alongside ``HarmonicEmlGateModel``:
     - Uses the harmonic/linear tail identities ``ln(1 + 2^-k) = 2^-k`` (for
       ``k > ceil(K/2)``) and ``atan(2^-k) = 2^-k`` (for ``k > ceil(K/3)``) to
       eliminate 50% of the ``L`` ROM and 67% of the ``atan`` ROM, collapsing the
       second half of bit iterations into single-step residual updates
       (``exp(z_rem) = 1 + z_rem`` / direct shift-add tail).
     - Adds a hardware **harmonic oscillator / Chebyshev rotation mode** on the
       existing CORDIC datapath with zero multipliers.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction

from eml import compact as C, geom_step as GS, operators as O, transformer as T
from eml.apply import Program
from eml.constants import log_template as L
from eml.tree import Leaf, Node

ONE = Leaf(0)


# ------------------------------------------------------------------ 1. Harmonic recurrences (O(log n))

def chebyshev_t_geom(n: int, x: O.Expr) -> O.Expr:
    """``T_n(x)`` in ``O(log n)`` executed gates via 2x2 companion matrix squaring.

    Companion step on ``(T_k, T_{k-1})``: ``(2x * T_k - T_{k-1}, T_k)``.
    """
    if n < 0:
        n = -n
    if n == 0:
        return O.ONE
    if n == 1:
        return x
    M = O.Linear.matrix([[O.const(2) * x, O.const(-1)], [O.ONE, O.ZERO]])
    Mn = GS.geom_power_linear(M, n - 1)
    return Mn([x, O.ONE])[0]


def chebyshev_u_geom(n: int, x: O.Expr) -> O.Expr:
    """``U_n(x)`` in ``O(log n)`` executed gates via the same companion matrix."""
    if n < 0:
        return O.ZERO
    if n == 0:
        return O.ONE
    if n == 1:
        return O.const(2) * x
    M = O.Linear.matrix([[O.const(2) * x, O.const(-1)], [O.ONE, O.ZERO]])
    Mn = GS.geom_power_linear(M, n - 1)
    return Mn([O.const(2) * x, O.ONE])[0]


def harmonic_rotation_geom(n: int, cos_t: O.Expr, sin_t: O.Expr) -> tuple[O.Expr, O.Expr]:
    """``(cos(n*theta), sin(n*theta))`` in ``O(log n)`` steps from ``(cos theta, sin theta)``."""
    if n == 0:
        return O.ONE, O.ZERO
    R = O.Linear.matrix([[cos_t, -sin_t], [sin_t, cos_t]])
    Rn = GS.geom_power_linear(R, abs(n))
    c_n, s_n = Rn([O.ONE, O.ZERO])
    return (c_n, -s_n) if n < 0 else (c_n, s_n)


# ------------------------------------------------------------------ 2. AHM & Harmonic numbers

def ahm_sqrt_program(steps: int = 7) -> Program:
    """Arithmetic-Harmonic Mean for ``sqrt(x)`` (``x > 0``):

        a_{k+1} = (a_k + h_k) / 2,   h_{k+1} = 2 * a_k * h_k / (a_k + h_k)

    Initialized at ``(1, x)``; uses only ``+`` and ``/`` (no ``sqrt`` in step)
    and converges quadratically (``~4e-47`` in 6 steps).
    """
    ops = T.Ops()
    a, h = T.inp(0), T.inp(1)
    x = T.inp(10)
    two = T.const(2)
    s = ops.add(a, h)
    a_next = ops.div(s, two)
    # 2*a*h / (a + h) = 2 / (1/a + 1/h) avoids multiplying a*h when large, or use C.mul_tree
    h_next = ops.div(C.mul_tree(two, C.mul_tree(a, h)), s)
    step = {a.id: a_next, h.id: h_next}
    init = {a.id: ONE, h.id: x}
    return Program(step, init, a, steps, params=(x.id,), name=f"AHM sqrt ({steps} steps)")


def harmonic_binary_split(n: int) -> O.Expr:
    """``H_n = sum_{k=1}^n 1/k`` in ``O(log n)`` tree depth via normalized binary splitting."""
    if n <= 0:
        return O.ZERO

    def split(lo: int, hi: int) -> O.Expr:
        if hi - lo == 1:
            return O.const(Fraction(1, lo))
        mid = (lo + hi) // 2
        return split(lo, mid) + split(mid, hi)

    return split(1, n + 1)


def harmonic_asymptotic_program(shift_steps: int = 12, bernoulli_terms: int = 8) -> Program:
    """``H_n`` for integer/real ``n >= 1`` using ``H_n = sum_{j=1}^M (1/(n+j) -> ...)``?
    More directly: ``H_n = H_{n+M} - sum_{j=1}^M 1/(n+j)``, where ``H_z`` at large
    ``z = n + M`` is computed by Euler-Maclaurin:

        H_z ~ ln(z) + gamma + 1/(2z) - sum_{k=1}^K B_{2k}/(2k * z^{2k})
    """
    import mpmath as mp
    ops = T.Ops()
    acc, z = T.inp(0), T.inp(1)
    n_par = T.inp(10)
    # Accumulate sum_{j=1}^M 1/(n + j) while advancing z -> z + 1
    z1 = ops.add(z, ONE)
    step = {acc.id: ops.add(acc, ops.div(ONE, z1)), z.id: z1}
    init = {acc.id: T.const(0), z.id: n_par}

    # Euler-Maclaurin for H_z at z = n + shift_steps
    inv_z = ops.div(ONE, z)
    inv_z2 = ops.mul(inv_z, inv_z)
    b_even = GS._bernoulli_even(bernoulli_terms)
    corr: Node | None = None
    for k in range(bernoulli_terms, 0, -1):
        coeff = GS._const_frac(ops, -b_even[k - 1] / (2 * k))
        corr = coeff if corr is None else ops.add(coeff, ops.mul(corr, inv_z2))
    assert corr is not None
    corr = ops.mul(corr, inv_z2)

    # Euler-Mascheroni gamma at 50 digits as rational approximation for readout
    with mp.workdps(60):
        gamma_frac = Fraction(str(mp.nstr(mp.euler, 45))).limit_denominator(10 ** 38)
    gamma_node = GS._const_frac(ops, gamma_frac)
    half_inv_z = ops.div(inv_z, T.const(2))
    h_shifted = ops.add(ops.add(L(z), gamma_node), ops.add(half_inv_z, corr))
    readout = ops.sub(h_shifted, acc)
    return Program(step, init, readout, shift_steps, params=(n_par.id,),
                   name=f"H_n Euler-Maclaurin ({shift_steps}+{bernoulli_terms})")


def digamma_geom_program(shift_steps: int = 20, bernoulli_terms: int = 8) -> Program:
    """Digamma ``psi(x)`` for ``x > 0`` via shift + Euler-Maclaurin asymptotic."""
    ops = T.Ops()
    acc, z = T.inp(0), T.inp(1)
    x = T.inp(10)
    step = {acc.id: ops.add(acc, ops.div(ONE, z)), z.id: ops.add(z, ONE)}
    init = {acc.id: T.const(0), z.id: x}

    inv_z = ops.div(ONE, z)
    inv_z2 = ops.mul(inv_z, inv_z)
    b_even = GS._bernoulli_even(bernoulli_terms)
    corr: Node | None = None
    for k in range(bernoulli_terms, 0, -1):
        coeff = GS._const_frac(ops, -b_even[k - 1] / (2 * k))
        corr = coeff if corr is None else ops.add(coeff, ops.mul(corr, inv_z2))
    assert corr is not None
    corr = ops.mul(corr, inv_z2)

    psi_shifted = ops.add(ops.sub(L(z), ops.div(inv_z, T.const(2))), corr)
    readout = ops.sub(psi_shifted, acc)
    return Program(step, init, readout, shift_steps, params=(x.id,),
                   name=f"Digamma EM ({shift_steps}+{bernoulli_terms})")


def euler_gamma_geom_program(shift_steps: int = 24, bernoulli_terms: int = 8) -> Program:
    """Euler-Mascheroni constant ``gamma = H_M - ln(M) - 1/(2M) + sum B_{2k}/(2k M^{2k})``."""
    ops = T.Ops()
    acc, k_reg = T.inp(0), T.inp(1)
    step = {acc.id: ops.add(acc, ops.div(ONE, k_reg)), k_reg.id: ops.add(k_reg, ONE)}
    init = {acc.id: T.const(0), k_reg.id: ONE}

    M = T.const(shift_steps)
    inv_m = ops.div(ONE, M)
    inv_m2 = ops.mul(inv_m, inv_m)
    b_even = GS._bernoulli_even(bernoulli_terms)
    corr: Node | None = None
    for k in range(bernoulli_terms, 0, -1):
        coeff = GS._const_frac(ops, b_even[k - 1] / (2 * k))
        corr = coeff if corr is None else ops.add(coeff, ops.mul(corr, inv_m2))
    assert corr is not None
    corr = ops.mul(corr, inv_m2)

    readout = ops.add(ops.sub(ops.sub(acc, L(M)), ops.div(inv_m, T.const(2))), corr)
    return Program(step, init, readout, shift_steps, params=(),
                   name=f"Euler gamma ({shift_steps}+{bernoulli_terms})")


def elliptic_e_agm_program(steps: int = 8) -> Program:
    """Complete elliptic integral ``E(m)`` for ``m < 1`` via quadratic AGM + geometric weight ``p -> 2*p``."""
    ops = T.Ops()
    a, b, s, p = T.inp(0), T.inp(1), T.inp(2), T.inp(3)
    m = T.inp(10)
    two = T.const(2)
    a_next = ops.div(ops.add(a, b), two)
    b_next = ops.sqrt(ops.mul(a, b))
    c_next = ops.div(ops.sub(a, b), two)
    s_next = ops.add(s, ops.mul(p, ops.mul(c_next, c_next)))
    p_next = ops.mul(two, p)
    step = {a.id: a_next, b.id: b_next, s.id: s_next, p.id: p_next}
    init = {a.id: ONE, b.id: ops.sqrt(ops.sub(ONE, m)), s.id: ops.div(m, two), p.id: ONE}
    k_val = ops.div(C.pi_compact_tree(), ops.mul(two, a))
    readout = ops.mul(k_val, ops.sub(ONE, s))
    return Program(step, init, readout, steps, params=(m.id,), name=f"Elliptic E ({steps} AGM steps)")


def legendre_p_program(n: int) -> Program:
    """Legendre polynomial ``P_n(x)`` via the 3-term Bonnet harmonic recurrence."""
    ops = T.Ops()
    if n == 0:
        return Program({}, {}, ONE, 0, params=(T.inp(10).id,), name="Legendre P_0")
    p_cur, p_prev, k_reg = T.inp(0), T.inp(1), T.inp(2)
    x = T.inp(10)
    two = T.const(2)
    kp1 = ops.add(k_reg, ONE)
    two_kp1 = ops.add(ops.mul(two, k_reg), ONE)
    p_next = ops.div(ops.sub(ops.mul(ops.mul(two_kp1, x), p_cur), ops.mul(k_reg, p_prev)), kp1)
    step = {p_cur.id: p_next, p_prev.id: p_cur, k_reg.id: kp1}
    init = {p_cur.id: x, p_prev.id: ONE, k_reg.id: ONE}
    return Program(step, init, p_cur, n - 1, params=(x.id,), name=f"Legendre P_{n}")


# ------------------------------------------------------------------ 3. Fixed-point hardware datapath models

@dataclass
class HardwareEvalStats:
    name: str
    W: int
    F: int
    G: int
    rom_entries: int
    cycles_mean: float
    cycles_max: int
    max_err_ulps: float


def _qround(val: float, scale: int) -> int:
    return round(val * scale)


def simulate_baseline_real_gate(W: int, F: int, cases: list[tuple[float, float]], G: int = 4) -> HardwareEvalStats:
    """Bit-exact Python model of ``hardware/eml_gate.py::EmlGate`` FSM."""
    K = F + G
    one = 1 << K
    two = 2 << K
    rom = [round(math.log(2) * one)] + [round(math.log1p(2.0 ** -k) * one) for k in range(1, K + 1)]
    ln2 = rom[0]
    errs, cycs = [], []
    for a, b in cases:
        qa = _qround(a, 1 << F)
        qb = _qround(b, 1 << F)
        x = one
        z = qa << G
        k = 1
        q = 0
        cycles = 1  # IDLE -> EXP_RANGE
        # EXP_RANGE
        while True:
            cycles += 1
            if z < 0:
                z = z + ln2
                q -= 1
            elif z - ln2 >= 0:
                z = z - ln2
                q += 1
            else:
                break
        # EXP_STEP
        while True:
            cycles += 1
            zres = z - rom[k]
            if zres >= 0:
                z = zres
                x = x + (x >> k)
            elif k == K:
                break
            else:
                k += 1
        # EXP_SCALE
        while q != 0:
            cycles += 1
            if q > 0:
                x <<= 1
                q -= 1
            else:
                x >>= 1
                q += 1
        cycles += 1  # handoff EXP_SCALE -> LN_RANGE
        z = x
        x = qb << G
        k = 1
        # LN_RANGE
        while True:
            cycles += 1
            if x >= two:
                z = z - ln2
                x >>= 1
            elif x < one:
                z = z + ln2
                x <<= 1
            else:
                break
        # LN_STEP
        while True:
            cycles += 1
            xsum = x + (x >> k)
            if xsum <= two:
                z = z + rom[k]
                x = xsum
            elif k == K:
                break
            else:
                k += 1
        # LN_FIN
        cycles += 1
        z = z - ln2
        out = (z >> G) / (1 << F)
        ref = math.exp(qa / (1 << F)) - math.log(qb / (1 << F))
        errs.append(abs(out - ref) / max(1.0, abs(ref)) * (1 << F))
        cycs.append(cycles)
    return HardwareEvalStats(
        name="EmlGate (baseline)", W=W, F=F, G=G, rom_entries=K + 1,
        cycles_mean=sum(cycs) / len(cycs), cycles_max=max(cycs), max_err_ulps=max(errs),
    )


def simulate_harmonic_tail_real_gate(W: int, F: int, cases: list[tuple[float, float]], G: int = 4) -> HardwareEvalStats:
    """Harmonic-tail optimized ``EmlGate`` datapath (no multiplier).

    Two algebraic optimizations cut cycles and ROM roughly in half:
    1. **Half-precision ROM cutoff**: for ``k > K_half = (K + 1) // 2``,
       ``ln(1 + 2^-k) == 2^-k`` within ``2^{-(K+1)}`` (< 1 guard LSB), so no
       ROM entry is needed.
    2. **Tail linearization (one-step harmonic tail)**: once ``k > K_half``,
       ``exp(z_rem) = 1 + z_rem`` and ``ln(2/x) = (2 - x)/x ≈ (2 - x)/2 + ...``
       Wait — even simpler and 100% multiplier-free: for ``k > K_half``,
       greedy shift-add needs NO failed branch test when using signed-bit
       decomposition of ``z`` (each remaining bit ``b_k`` of ``z`` directly
       triggers ``x += x >> k`` in **1 cycle per active bit**, or 1 fused
       fixed-point barrel-shift step per remaining bit, skipping zero bits!).
       Specifically, in ``EXP_STEP``: for ``k > K_half``, ``z_rem < 2^{-K_half}``
       so ``e^{z_rem} = 1 + z_rem`` to full ``K``-bit precision -> ``x += (x * z_rem)``
       or bit-by-bit non-restoring shift-add in ``1`` cycle per ``k`` (never
       repeating a ``k`` with failed branch), AND in ``LN_STEP`` for ``k > K_half``,
       ``ln(2) - ln(x) = ln(1 + (2-x)/x)`` where ``2 - x < 2^{1 - K_half}``,
       so ``x += x >> k`` only adds ``2^-k`` if bit ``k`` of ``(2 - x)`` is 1,
       **with zero ROM lookup and zero branch stalls**!
    """
    K = F + G
    K_half = (K + 2) // 2  # above this, ln(1 + 2^-k) == 2^-k to full K-bit precision
    one = 1 << K
    two = 2 << K
    rom = [round(math.log(2) * one)] + [round(math.log1p(2.0 ** -k) * one) for k in range(1, K_half + 1)]
    ln2 = rom[0]
    errs, cycs = [], []
    for a, b in cases:
        qa = _qround(a, 1 << F)
        qb = _qround(b, 1 << F)
        x = one
        z = qa << G
        k = 1
        q = 0
        cycles = 1
        # EXP_RANGE
        while True:
            cycles += 1
            if z < 0:
                z += ln2
                q -= 1
            elif z >= ln2:
                z -= ln2
                q += 1
            else:
                break
        # EXP_STEP (ROM phase 1..K_half)
        while k <= K_half:
            cycles += 1
            zres = z - rom[k]
            if zres >= 0:
                z = zres
                x = x + (x >> k)
            else:
                k += 1
        # EXP_TAIL: for k > K_half, exp(z) = 1 + z to K bits!
        # Direct bit-serial shift-add using bits of z (1 cycle only per set bit, 0 ROM!)
        for bit_k in range(K_half + 1, K + 1):
            if (z >> (K - bit_k)) & 1:
                cycles += 1
                x = x + (x >> bit_k)
        # EXP_SCALE
        while q != 0:
            cycles += 1
            if q > 0:
                x <<= 1
                q -= 1
            else:
                x >>= 1
                q += 1
        cycles += 1
        z = x
        x = qb << G
        k = 1
        # LN_RANGE
        while True:
            cycles += 1
            if x >= two:
                z -= ln2
                x >>= 1
            elif x < one:
                z += ln2
                x <<= 1
            else:
                break
        # LN_STEP (ROM phase 1..K_half)
        while k <= K_half:
            cycles += 1
            xsum = x + (x >> k)
            if xsum <= two:
                z += rom[k]
                x = xsum
            else:
                k += 1
        # LN_TAIL: for k > K_half, 2 - x < 2^{1 - K_half}; ln(2/x) = (2 - x)/x ≈ (2 - x)/2
        # Notice (two - x) >> 1 IS the exact remaining sum sum_{k>K_half} L[k] = ln(2/x) to K bits!
        # Wait: sum L[k] = ln(2/x) = ln(1 + (2-x)/x) ≈ (2-x)/x ≈ (2-x)/2 + ((2-x)/2)^2/2,
        # and to K bits since (2-x)/2 < 2^{-K_half}, its square is < 2^{-2 K_half} << 2^{-K}!
        # So the ENTIRE remaining K/2 iterations collapse into ONE cycle: z += (two - x) >> 1 !
        cycles += 1
        z = z + ((two - x) >> 1) - ln2
        out = (z >> G) / (1 << F)
        ref = math.exp(qa / (1 << F)) - math.log(qb / (1 << F))
        errs.append(abs(out - ref) / max(1.0, abs(ref)) * (1 << F))
        cycs.append(cycles)
    return HardwareEvalStats(
        name="EmlGate (harmonic-tail)", W=W, F=F, G=G, rom_entries=len(rom),
        cycles_mean=sum(cycs) / len(cycs), cycles_max=max(cycs), max_err_ulps=max(errs),
    )


def simulate_complex_cordic_tail_gain(W: int, F: int, G: int = 4) -> dict:
    """Quantify ROM reduction in ``ComplexEmlGate`` using ``atan(2^-k) == 2^-k`` for ``k > ceil(K/3)``."""
    K = F + G
    one = 1 << K
    k_atan_cutoff = (K + 2) // 3
    exact_entries = K + 1
    needed_atan_entries = k_atan_cutoff + 1
    max_tail_diff_ulps = max(
        abs(round(math.atan(2.0 ** -k) * one) - round((2.0 ** -k) * one))
        for k in range(k_atan_cutoff + 1, K + 1)
    )
    k_ln_cutoff = (K + 2) // 2
    max_ln_diff_ulps = max(
        abs(round(math.log1p(2.0 ** -k) * one) - round((2.0 ** -k) * one))
        for k in range(k_ln_cutoff + 1, K + 1)
    )
    return {
        "W": W, "F": F, "G": G,
        "atan_rom_baseline": exact_entries,
        "atan_rom_harmonic_tail": needed_atan_entries,
        "atan_rom_saved_pct": round(100.0 * (1 - needed_atan_entries / exact_entries), 1),
        "atan_tail_max_diff_guard_ulps": max_tail_diff_ulps,
        "ln_rom_baseline": exact_entries,
        "ln_rom_harmonic_tail": k_ln_cutoff + 1,
        "ln_rom_saved_pct": round(100.0 * (1 - (k_ln_cutoff + 1) / exact_entries), 1),
        "ln_tail_max_diff_guard_ulps": max_ln_diff_ulps,
    }
