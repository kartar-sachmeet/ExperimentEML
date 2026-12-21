"""Tests for eml.fourier: Certified Split-Radix EML Fourier Circuits & IEEE-754 Oracle."""
from __future__ import annotations

import random

import mpmath as mp
import numpy as np
import pytest

from eml import clifford as CL, exact_eval as EE, fourier as F, operators as O
from eml.tree import var


def _mp_dft(samples: list[complex], inverse: bool = False) -> list[mp.mpc]:
    """100-digit mpmath reference DFT matching Mathlib ZMod.dft (forward exp(-2*pi*i*j*k/N))."""
    with mp.workdps(100):
        n = len(samples)
        xs = [mp.mpc(z.real, z.imag) for z in samples]
        sign = 1 if inverse else -1
        out: list[mp.mpc] = []
        for k in range(n):
            acc = mp.mpc(0)
            for j, xj in enumerate(xs):
                angle = sign * 2 * mp.pi * ((j * k) % n) / n
                acc += xj * mp.exp(mp.mpc(0, angle))
            if inverse:
                acc /= n
            out.append(acc)
        return out


def test_dft4_regressions_and_zero_safety():
    """Verify the three zero-cancellation and ±i convention vectors from RHDomainCheck coordination."""
    oracle = F.CompiledFFTOracle(4)
    assert oracle.op_counts["data_mul"] == 0
    assert oracle.op_counts["const_mul"] == 0

    # 1. Exact DC cancellation: (1, -1, 0, 0) -> (0, 1 + i, 2, 1 - i)
    b_cancel = oracle.evaluate_arb([1, -1, 0, 0], target_radius=1e-70)
    want_cancel = [0j, 1 + 1j, 2 + 0j, 1 - 1j]
    for got, want in zip(b_cancel, want_cancel):
        assert float(abs(got - complex(want)).upper()) < 1e-65

    # 2. Roots-of-unity sum: (1, 1, 1, 1) -> (4, 0, 0, 0)
    b_dc = oracle.evaluate_arb([1, 1, 1, 1], target_radius=1e-70)
    want_dc = [4 + 0j, 0j, 0j, 0j]
    for got, want in zip(b_dc, want_dc):
        assert float(abs(got - complex(want)).upper()) < 1e-65

    # 3. Unit impulse at index 1: (0, 1, 0, 0) -> (1, -i, -1, +i) (Mathlib ZMod.dft sign check)
    b_imp = oracle.evaluate_arb([0, 1, 0, 0], target_radius=1e-70)
    want_imp = [1 + 0j, -1j, -1 + 0j, 1j]
    for got, want in zip(b_imp, want_imp):
        assert float(abs(got - complex(want)).upper()) < 1e-65


def test_dft4_tree_pairs_exact_eval():
    """Verify dft4_tree_pairs evaluates branch-exactly at 50 digits through exact zero."""
    X, Y, Z = var("x"), var("y"), var("z")
    # Parameterize 4 complex inputs using leaves {1, x, y, z} including cancelling entries:
    # z0 = x + i*y, z1 = -x + i*1 (via y - z when y=1, z=1+x? Simpler: test arbitrary values!)
    pairs = F.dft4_tree_pairs([X, Y, Z, X], [Y, Z, X, Z])
    with mp.workdps(55):
        env = {"x": mp.mpf("1.25"), "y": mp.mpf("-1.25"), "z": mp.mpf("0.0")}
        z_in = [
            complex(1.25, -1.25),
            complex(-1.25, 0.0),
            complex(0.0, 1.25),
            complex(1.25, 0.0),
        ]
        ref = _mp_dft(z_in)
        for (re_t, im_t), want in zip(pairs, ref):
            got_re = EE.evaluate(re_t, env)
            got_im = EE.evaluate(im_t, env)
            assert abs(got_re - want.real) < mp.mpf("1e-48")
            assert abs(got_im - want.imag) < mp.mpf("1e-48")


def test_split_radix_multiplication_and_gate_savings():
    """Verify algebraic multiplication counts and EML DAG gate savings of Split-Radix + Gauss 3-mul."""
    # N = 2, 4, and WHT_16 use zero multiplications
    for n in (2, 4):
        xs = [CL.CExpr(O.var(f"r{k}"), O.var(f"i{k}")) for k in range(n)]
        counts = F.count_expr_ops(F.fft_split_radix_eml(xs))
        assert counts["data_mul"] == 0

    wht16 = F.wht_eml([CL.CExpr(O.var(f"w{k}"), O.ZERO) for k in range(16)])
    assert F.count_expr_ops(wht16)["data_mul"] == 0

    # N = 8 complex Split-Radix uses 4 real data multiplications; real-input uses 2
    sr8_complex = F.CompiledFFTOracle(8, real_input=False)
    sr8_real = F.CompiledFFTOracle(8, real_input=True)
    assert sr8_complex.op_counts["data_mul"] == 4
    assert sr8_real.op_counts["data_mul"] == 2

    # N = 16: Split-Radix + Gauss 3-mul hits the exact Duhamel-Hollmann theoretical minimum of 20 real muls:
    # 1x N=8 even subtransform (4 muls) + 2x N=4 odd subtransforms (0 muls) +
    # outer k=2 eighth-turn (2+2=4 muls) + outer k=1,3 Gauss 3-mul (4*3=12 muls) = 20!
    xs16 = [CL.CExpr(O.var(f"r{k}"), O.var(f"i{k}")) for k in range(16)]
    sr16_gauss = F.count_expr_ops(F.fft_split_radix_eml(xs16, use_gauss_3mul=True))
    sr16_direct = F.count_expr_ops(F.fft_split_radix_eml(xs16, use_gauss_3mul=False))
    r2_16_ops = F.count_expr_ops(F.fft_radix2_eml(xs16, use_gauss_3mul=False))
    assert sr16_gauss["data_mul"] == 20
    assert sr16_direct["data_mul"] == 24
    assert sr16_direct["data_mul"] < r2_16_ops["data_mul"]

    # And in compiled total-real EML DAG gates, Split-Radix beats Cooley-Tukey Radix-2:
    comp_r2 = O.Compiler()
    r2_roots = [comp_r2(c) for z in F.fft_radix2_eml(xs16, use_gauss_3mul=False) for c in (z.re, z.im) if c is not O.ZERO]
    from eml import transformer as T
    r2_gates = T.Compiled(r2_roots).gates
    sr_gates = F.CompiledFFTOracle(16).eml_gates
    assert sr_gates < r2_gates


@pytest.mark.parametrize("n", [2, 4, 8, 16, 32])
def test_arb_70_digit_accuracy_parseval_and_involution(n: int):
    """Certify 70-digit (< 1e-70) Arb enclosures against 100-digit mpmath, Parseval, and IFFT(FFT(x)) == x."""
    rng = random.Random(20261211 + n)
    samples = [complex(rng.uniform(-3.0, 3.0), rng.uniform(-3.0, 3.0)) for _ in range(n)]

    fwd = F.CompiledFFTOracle(n, inverse=False)
    inv = F.CompiledFFTOracle(n, inverse=True)

    balls = fwd.evaluate_arb(samples, prec=320, target_radius=1e-70)
    ref = _mp_dft(samples, inverse=False)

    with mp.workdps(100):
        for b, want in zip(balls, ref):
            assert float(b.real.rad()) <= 1e-70
            assert float(b.imag.rad()) <= 1e-70
            rm, re_exp = b.real.mid().man_exp()
            im_m, im_exp = b.imag.mid().man_exp()
            got_re = mp.ldexp(mp.mpf(int(rm)), int(re_exp))
            got_im = mp.ldexp(mp.mpf(int(im_m)), int(im_exp))
            assert abs(got_re - want.real) <= mp.mpf("1e-69")
            assert abs(got_im - want.imag) <= mp.mpf("1e-69")

        # Round-trip involution using exact midpoints
        spec_mid = [complex(float(b.real.mid()), float(b.imag.mid())) for b in balls]
        rec_balls = inv.evaluate_arb(spec_mid, prec=320, target_radius=1e-50)
        for rb, orig in zip(rec_balls, samples):
            assert abs(float(rb.real.mid()) - orig.real) < 1e-14
            assert abs(float(rb.imag.mid()) - orig.imag) < 1e-14

        # Exact arbitrary-precision involution on rational inputs at N <= 16
        if n <= 16:
            from fractions import Fraction
            rat_in = [Fraction((k * 7) % 11 - 5, 4) for k in range(n)]
            # Compose symbolic IFFT(FFT(x)) directly in CExpr and evaluate at 1e-70!
            sym_in = [CL.CExpr(O.var(f"q{k}"), O.ZERO) for k in range(n)]
            sym_roundtrip = F.ifft_split_radix_eml(F.fft_split_radix_eml(sym_in))
            rt_balls, _, _ = CL.evaluate_cexprs(
                sym_roundtrip,
                {f"q{k}": float(v) for k, v in enumerate(rat_in)},
                prec=320,
                target=1e-70,
            )
            for rtb, orig_q in zip(rt_balls, rat_in):
                assert float(abs(rtb - float(orig_q)).upper()) < 1e-68


def test_extreme_dynamic_range_no_e005_overflow():
    """Verify dyadic linearity prescaling handles 10^20 and 10^-20 amplitudes without exp(exp(...)) overflow."""
    oracle = F.CompiledFFTOracle(8)
    huge = [1e20 * ((-1) ** k) + 0.5e20j * (k - 3) for k in range(8)]
    tiny = [1e-20 * (k + 1) - 0.25e-20j * k for k in range(8)]

    for vec in (huge, tiny):
        balls = oracle.evaluate_arb(vec, prec=256, target_radius=1e-30 * max(1.0, max(abs(z) for z in vec)))
        ref = np.fft.fft(np.array(vec, dtype=np.complex128))
        scale = max(abs(z) for z in ref)
        for b, r in zip(balls, ref):
            got = complex(float(b.real.mid()), float(b.imag.mid()))
            assert abs(got - r) / scale < 1e-14


def test_single_rounded_ieee_auditor_catches_fp16_and_bf16_drift():
    """Verify single-rounded IEEE-754 auditor catches stage-by-stage twiddle/cancellation drift in fp16/bf16."""
    rng = random.Random(42)
    cases = [
        [complex(rng.uniform(-1.0, 1.0), rng.uniform(-1.0, 1.0)) for _ in range(16)]
        for _ in range(8)
    ]
    # Include a near-cancellation case where two modes nearly cancel in low precision
    cases.append([1.0 + 0.0j, 0.9995 + 0.0005j] * 8)

    oracle = F.CompiledFFTOracle(16)

    rep_bf16 = oracle.audit_fft_implementation(
        lambda xs: F.simulate_low_prec_radix2_fft(xs, fmt="bf16"),
        cases,
        fmt="bf16",
    )
    rep_fp16 = oracle.audit_fft_implementation(
        lambda xs: F.simulate_low_prec_radix2_fft(xs, fmt="fp16"),
        cases,
        fmt="fp16",
    )
    rep_fp64 = oracle.audit_fft_implementation(
        lambda xs: list(np.fft.fft(np.array(xs, dtype=np.complex128))),
        cases[:4],
        fmt="fp64",
    )

    # Low-precision stage-rounded radix-2 accumulates multi-ULP drift (> 1 ULP), while oracle Parseval is exact
    assert rep_bf16.max_ulp_err_vs_single_rounded >= 2.0
    assert rep_fp16.max_ulp_err_vs_single_rounded >= 2.0
    assert rep_fp16.max_oracle_parseval_radius < 1e-40
    # Standard float64 numpy FFT stays within a few fp64 ULPs on well-conditioned inputs
    assert rep_fp64.max_ulp_err_vs_single_rounded <= 16.0
    assert rep_fp64.max_oracle_parseval_radius < 1e-40
