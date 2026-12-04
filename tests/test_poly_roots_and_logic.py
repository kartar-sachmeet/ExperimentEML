"""Arb-certified tests for polynomial/transcendental root-finding, logic & belongs_to
with negation, Riemann sphere non-finite points, discrete number theory, and
higher zeta/gamma/Weierstrass/elliptic/Airy/Bessel analogs.
"""
from __future__ import annotations

import mpmath as mp

from eml import (
    clifford as CL,
    higher_specials as HS,
    logic_and_discrete as LD,
    operators as O,
    poly_roots as PR,
    transformer as T,
)


def _acb_err(got, want) -> float:
    return float(abs(complex(got.mid()) - complex(want)))


def test_polynomial_ladder_quadratic_cubic_quartic_to_quintic():
    # Degree 2: x^2 + 2x + 5 = 0 -> -1 +- 2i
    r1, r2 = PR.quadratic_roots_cexpr(1, 2, 5)
    b2, g2 = PR._eval_cexprs([r1, r2], prec=256)
    assert g2 > 0
    assert sorted([round(float(b.imag.mid()), 10) for b in b2]) == [-2.0, 2.0]
    assert all(abs(float(b.real.mid()) + 1.0) < 1e-15 for b in b2)

    # Degree 3 real trigonometric (casus irreducibilis): x^3 - 7x + 6 = (x-1)(x-2)(x+3)
    t3, _ = PR.cubic_roots_trigonometric_real(1, 0, -7, 6)
    b3t, _ = T.Compiled(t3).evaluate({}, 256)
    assert sorted([round(float(b.real.mid()), 12) for b in b3t]) == [-3.0, 1.0, 2.0]

    # Degree 3 complex Cardano: x^3 + x - 10 = (x - 2)(x^2 + 2x + 5)
    c3 = PR.cubic_roots_cardano_cexpr(1, 0, 1, -10)
    b3c, _ = PR._eval_cexprs(list(c3), prec=256)
    for r in b3c:
        assert abs(complex(r.mid()) ** 3 + complex(r.mid()) - 10) < 1e-12

    # Degree 4 Ferrari (both symmetric biquadratic & asymmetric)
    q4, _ = PR._eval_cexprs(list(PR.quartic_roots_ferrari_cexpr(1, -10, 35, -50, 24)), prec=256)
    assert sorted([round(float(b.real.mid()), 12) for b in q4]) == [1.0, 2.0, 3.0, 4.0]

    q4b, _ = PR._eval_cexprs(list(PR.quartic_roots_ferrari_cexpr(1, -11, 41, -61, 30)), prec=256)
    assert sorted([round(float(b.real.mid()), 10) for b in q4b]) == [1.0, 2.0, 3.0, 5.0]

    # Degree 5 (Abel-Ruffini unsolvable quintic x^5 - x - 1 = 0): Aberth-Ehrlich CProgram finds ALL 5 roots!
    r5, prog5 = PR.eval_all_poly_roots([1, 0, 0, 0, -1, -1], steps=9, prec=512)
    assert len(r5) == 5
    with PR.ctx_prec(512):
        max_res = max(float(abs(r ** 5 - r - 1).mid()) for r in r5)
    assert max_res < 1e-40
    assert prog5.description_gates() > 0

    # Real Halley Program on quintic root
    h5, _ = PR.halley_poly_program([1, 0, 0, 0, -1, -1], 1.2, 6).run({}, 256)
    assert abs(float(h5.real.mid()) ** 5 - float(h5.real.mid()) - 1) < 1e-14


def test_chebyshev_and_transcendental_zeros():
    # Closed-form ChebyshevT(5, x) zero cos(pi/10)
    z_expr = PR.chebyshev_t_zero_expr(5, 1)
    balls, cp_t, _ = O.evaluate([z_expr], {}, prec=256)
    assert cp_t.gates > 0
    assert abs(float(balls[0].real.mid()) - float(mp.cos(mp.pi / 10))) < 1e-14

    # BesselJZero(0, 1) and DigammaFunctionZero positive root
    bj, _ = PR.bessel_j0_zero_program(2.4, 16, 5).run({}, 256)
    assert abs(float(bj.real.mid()) - float(mp.besseljzero(0, 1))) < 1e-14

    dz, _ = PR.digamma_zero_program(1.46, 5).run({}, 256)
    assert abs(float(mp.digamma(mp.mpf(dz.real.mid().str(30, radius=False))))) < 1e-12


def test_nonfinite_riemann_sphere_and_logic_with_negation():
    # Riemann sphere [u : v] and Mobius action
    assert LD.UNSIGNED_INFINITY.is_infinity()
    assert LD.ProjectiveC.zero().recip().is_infinity()
    m = LD.ProjectiveC.finite(2).mobius(1, 0, 1, -2)  # 2/(2-2) -> UnsignedInfinity
    assert m.is_infinity()

    # Logic truth table, De Morgan negation, belongs_to (Element), NotElement, Complement
    T, F, U = LD.Truth.TRUE, LD.Truth.FALSE, LD.Truth.UNKNOWN
    assert ~T == F and ~F == T and ~U == U
    assert (~(T & F)) == ((~T) | (~F))
    assert LD.belongs_to(3, LD.ZZ) == T
    assert LD.not_belongs_to(0.5, LD.ZZ) == T
    assert LD.NotElement(3, LD.ZZ) == F
    assert LD.belongs_to(0.5, LD.Complement(LD.ZZ)) == T
    assert LD.belongs_to(1j, LD.HH) == T
    assert LD.belongs_to(-1j, LD.HH) == F
    assert LD.belongs_to(LD.UNSIGNED_INFINITY, LD.RiemannSphere) == T
    assert LD.belongs_to(LD.UNSIGNED_INFINITY, LD.CC) == F
    assert LD.neq_pred(2, 3) == T
    assert LD.lt_pred(1, 2) == T and (~LD.lt_pred(2, 1)) == T
    assert LD.for_all_finite(lambda k: LD.belongs_to(k * k, LD.ZZGreaterEqual(0)), LD.RangeDomain(0, 5)) == T

    # EML algebraic annihilator sin(pi z) for ZZ + projective dual [1 : A_S(z)] for NotElement
    z = CL.CExpr(O.var("xr"), O.var("xi"))
    ann = LD.annihilator_cexpr(LD.ZZ, z)
    v_in, _ = PR._eval_cexprs([ann], {"xr": mp.mpf(3), "xi": mp.mpf(0)}, prec=256)
    assert abs(complex(v_in[0].mid())) < 1e-40

    neg_proj = LD.not_annihilator_projective(LD.FiniteSet(1, 2), z)
    assert neg_proj.is_infinity({"xr": 2, "xi": 0})
    assert not neg_proj.is_infinity({"xr": 3, "xi": 0})


def test_discrete_number_theory_and_floor():
    fl_expr = LD.floor_ratio_expr(O.var("a"), O.var("b"))
    fb, _, _ = O.evaluate([fl_expr], {"a": mp.mpf(29), "b": mp.mpf(7)}, prec=256)
    assert abs(float(fb[0].real.mid()) - 4.0) < 1e-14
    assert LD.gcd_exact(252, 105) == 21
    assert LD.lcm_exact(252, 105) == 1260
    g, u, v = LD.xgcd_exact(252, 105)
    assert g == 21 and 252 * u + 105 * v == g
    assert LD.totient_program(36) == 12
    assert LD.moebius_mu(30) == -1
    assert LD.bell_number(5) == 52
    assert LD.partitions_p(10) == 42
    assert LD.bernoulli_b(4) == -LD.Fraction(1, 30)
    assert LD.stirling_s1(5, 3) == 35
    assert LD.stirling_s2(5, 3) == 25
    df, _ = LD.double_factorial_program(7).run({}, 256)
    assert abs(float(df.real.mid()) - 105.0) < 1e-12


def test_higher_specials_barnes_weierstrass_incomplete_elliptic_airy_bessel():
    with mp.workdps(50):
        bg, _ = HS.barnes_g_value(complex(0.4, 0.2), terms=52, prec=512)
        assert _acb_err(bg, mp.barnesg(mp.mpc(1.4, 0.2))) < 1e-12

        li = HS.polylog_cprogram(44).run({"p": complex(2, 1), "z": complex(0.3, -0.2)}, prec=512)
        assert _acb_err(li, mp.polylog(mp.mpc(2, 1), mp.mpc(0.3, -0.2))) < 1e-14

        dl = HS.dirichlet_l_cprogram(4, 3, 60).run({"s": complex(3, 0)}, prec=512)
        assert abs(float(dl.real.mid()) - float(mp.pi ** 3 / 32)) < 1e-5

        eg, _ = HS.eisenstein_g_value(4, complex(0.1, 1.2), terms=16, prec=512)
        q_nome = mp.exp(2 * mp.pi * 1j * mp.mpc(0.1, 1.2))
        e4_ref = 2 * mp.zeta(4) * (1 + 240 * sum((k ** 3) * (q_nome ** k) / (1 - q_nome ** k) for k in range(1, 18)))
        assert _acb_err(eg, e4_ref) < 1e-12

        tau_m, z_m = mp.mpc(0.1, 1.2), mp.mpc(0.25, 0.15)
        q_m = mp.exp(mp.pi * 1j * tau_m)
        th1_0p = mp.jtheta(1, 0, q_m, derivative=1)
        th1_0ppp = mp.jtheta(1, 0, q_m, derivative=3)
        eta1_m = -(mp.pi ** 2 / 6) * (th1_0ppp / th1_0p)
        th1_z = mp.jtheta(1, mp.pi * z_m, q_m)
        th1_zp = mp.jtheta(1, mp.pi * z_m, q_m, derivative=1)
        th1_zpp = mp.jtheta(1, mp.pi * z_m, q_m, derivative=2)
        sigma_ref = mp.exp(eta1_m * z_m ** 2) * th1_z / (mp.pi * th1_0p)
        zeta_ref = 2 * eta1_m * z_m + mp.pi * (th1_zp / th1_z)
        wp_ref = -2 * eta1_m - (mp.pi ** 2) * (th1_zpp / th1_z - (th1_zp / th1_z) ** 2)
        wp = HS.weierstrass_elliptic_values(complex(0.25, 0.15), complex(0.1, 1.2), terms=7, prec=512)
        assert _acb_err(wp["sigma"], sigma_ref) < 1e-14
        assert _acb_err(wp["zeta"], zeta_ref) < 1e-14
        assert _acb_err(wp["wp"], wp_ref) < 1e-14

        f_v = HS.incomplete_elliptic_f(0.6, 0.5, steps=8, prec=512)
        e_v = HS.incomplete_elliptic_e(0.6, 0.5, steps=8, prec=512)
        pi_v = HS.incomplete_elliptic_pi(0.3, 0.6, 0.5, steps=8, prec=512)
        assert abs(float(f_v.real.mid()) - float(mp.ellipf(0.6, 0.5))) < 1e-14
        assert abs(float(e_v.real.mid()) - float(mp.ellipe(0.6, 0.5))) < 1e-14
        assert abs(float(pi_v.real.mid()) - float(mp.ellippi(0.3, 0.6, 0.5))) < 1e-14

        ai, bi, _ = HS.airy_ai_bi_values(complex(0.5, -0.3), terms=24, prec=512)
        assert _acb_err(ai, mp.airyai(0.5 - 0.3j)) < 1e-14
        assert _acb_err(bi, mp.airybi(0.5 - 0.3j)) < 1e-14

        bes = HS.bessel_y_k_hankel(0.35, complex(1.2, 0.4), terms=24, prec=512)
        assert _acb_err(bes["Y"], mp.bessely(0.35, 1.2 + 0.4j)) < 1e-14
        assert _acb_err(bes["K"], mp.besselk(0.35, 1.2 + 0.4j)) < 1e-14

        si_b, _ = HS.sin_integral_program(22).run({110: mp.mpf("1.5")}, 512)
        assert abs(float(si_b.real.mid()) - float(mp.si(mp.mpf("1.5")))) < 1e-14

        ig = HS.gauss_legendre_integral(lambda x: x.exp() * x.cos(), 0.0, 1.0, order=6, prec=512)
        want_ig = float(mp.quad(lambda x: mp.exp(x) * mp.cos(x), [0, 1]))
        assert abs(float(ig.real.mid()) - want_ig) < 1e-10
