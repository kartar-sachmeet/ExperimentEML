"""Unified benchmarks across the Map of Mathematics, Harmonic/Chip design, Quaternions, and the 99%-useless rule problem.

    .venv/bin/python experiments/map_benchmarks.py
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import (  # noqa: E402
    clifford as CL,
    exp_log_steps as EL,
    frontier as FR,
    geom_step as GS,
    harmonic as H,
    higher_specials as HS,
    logic_and_discrete as LD,
    math_map as MM,
    novelty,
    operators as O,
    poly_roots as PR,
    quat_tree as QT,
)
from eml.canonical import deserialize  # noqa: E402
from eml.tree import EML, Leaf  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent

SYM_RE = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*)\b")
ELEM_HEADS = {
    "Equal", "Parentheses", "Brackets", "Add", "Sub", "Mul", "Div", "Pow", "Neg",
    "Exp", "Log", "Sqrt", "Sin", "Cos", "Tan", "Cot", "Sec", "Csc",
    "Sinh", "Cosh", "Tanh", "Coth", "Atan", "Atan2", "Asin", "Acos", "Acot", "Asinh",
    "Abs", "Sign", "Floor", "Ceil", "Sinc", "Max", "Min",
    "Pi", "ConstE", "ConstI", "GoldenRatio", "e", "i", "π", "φ",
}
CEXPR_HEADS = {"Re", "Im", "Conjugate", "Arg"}
PROG_HEADS = {
    "Gamma", "LogGamma", "Factorial", "DoubleFactorial", "Fibonacci", "EllipticK", "EllipticE", "EllipticPi",
    "IncompleteEllipticF", "IncompleteEllipticE", "IncompleteEllipticPi", "AGM", "AGMSequence",
    "RiemannZeta", "Erf", "Erfc", "Erfi", "SinIntegral", "BesselJ", "BesselI", "BesselY", "BesselK",
    "HankelH1", "HankelH2", "AiryAi", "AiryBi", "LambertW", "ChebyshevT", "ChebyshevU",
    "LegendrePolynomial", "HarmonicNumber", "DigammaFunction", "ConstGamma", "ConstCatalan",
    "HurwitzZeta", "DirichletL", "PolyLog", "BarnesG", "LogBarnesG",
    "Hypergeometric0F1", "Hypergeometric1F1", "Hypergeometric2F1", "Hypergeometric2F1Regularized",
    "Binomial", "BetaFunction", "RisingFactorial", "FallingFactorial",
    "CarlsonRF", "CarlsonRC", "CarlsonRD", "CarlsonRG", "CarlsonRJ",
    "DedekindEta", "JacobiTheta", "EisensteinE", "EisensteinG", "ModularLambda", "ModularJ",
    "WeierstrassP", "WeierstrassZeta", "WeierstrassSigma",
}
LOGIC_DISCRETE_ROOT_HEADS = {
    # Logic, Negation, Domains, & belongs_to (Element / NotElement)
    "Element", "NotElement", "Set", "SetMinus", "Union", "Intersection", "Cases", "Otherwise",
    "And", "Or", "Not", "Implies", "NotEqual", "Less", "LessEqual", "Greater", "GreaterEqual",
    "For", "ForElement", "All", "Exists", "Where", "Def", "Tuple", "Range", "Cardinality",
    "CC", "RR", "ZZ", "QQ", "HH", "ZZGreaterEqual", "ZZLessEqual", "OpenInterval", "ClosedInterval",
    "OpenClosedInterval", "ClosedOpenInterval", "OpenDisk", "ClosedDisk", "UnitCircle", "Lattice",
    # Non-finite projective Riemann sphere, singularities, limits, derivatives, integrals, & zeros
    "Infinity", "UnsignedInfinity", "Zeros", "UniqueZero", "Solutions", "Poles",
    "EssentialSingularities", "BranchCuts", "BranchPoints",
    "BesselJZero", "DigammaFunctionZero", "RiemannZetaZero",
    "Integral", "ComplexDerivative", "Sum", "Product",
    "RealLimit", "ComplexLimit", "SequenceLimit", "RightLimit",
    # Discrete number theory & modular group action
    "GCD", "LCM", "XGCD", "Totient", "MoebiusMu", "DivisorSum", "DivisorSigma", "PrimePi",
    "DirichletCharacter", "BellNumber", "BernoulliB", "BernoulliPolynomial",
    "StirlingS1", "StirlingS2", "StirlingCycle", "PartitionsP",
    "ModularGroupAction", "PSL2Z", "SL2Z",
}


def _split_args(s: str) -> list[str]:
    args, cur, depth = [], [], 0
    for ch in s:
        if ch in "([":
            depth += 1
            cur.append(ch)
        elif ch in ")]":
            depth -= 1
            cur.append(ch)
        elif ch == "," and depth == 0:
            args.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    if cur:
        args.append("".join(cur).strip())
    return args


def _parse_pretty(s: str):
    s = s.strip()
    if s == "1":
        return Leaf(0)
    if s == "x":
        return Leaf(1)
    if s == "y":
        return Leaf(2)
    if s == "z":
        return Leaf(3)
    if s == "i":
        return Leaf(8)
    assert s.startswith("eml(") and s.endswith(")")
    inner = s[4:-1]
    depth = 0
    for idx, ch in enumerate(inner):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == "," and depth == 0:
            return EML(_parse_pretty(inner[:idx]), _parse_pretty(inner[idx + 1:]))
    raise ValueError(s)


def bench_map_of_mathematics() -> dict:
    """Re-score the frozen 2,230-equality Fungrim benchmark side-by-side."""
    d = json.load(open(HERE / "dictionary_circuits_summary.json"))
    entries = d["entries_detail"]
    baseline = 0
    variant_cexpr = 0
    program_layer = 0
    roots_logic_discrete_higher = 0
    still_blocked = Counter()
    unlocked_by_topic = Counter()

    all_extended = CEXPR_HEADS | PROG_HEADS | LOGIC_DISCRETE_ROOT_HEADS
    prior_progs = {
        "Gamma", "Factorial", "Fibonacci", "EllipticK", "EllipticE", "AGM", "AGMSequence",
        "RiemannZeta", "Erf", "Erfc", "Erfi", "BesselJ", "BesselI", "LambertW", "ChebyshevT", "ChebyshevU",
        "LegendrePolynomial", "HarmonicNumber", "DigammaFunction", "ConstGamma", "ConstCatalan",
        "HurwitzZeta", "Hypergeometric2F1", "Binomial", "BetaFunction", "RisingFactorial", "FallingFactorial",
        "CarlsonRF", "CarlsonRC", "CarlsonRD", "CarlsonRG", "CarlsonRJ",
        "DedekindEta", "JacobiTheta", "EisensteinE", "ModularLambda", "ModularJ",
    }

    for e in entries:
        if e["status"] == "circuit":
            baseline += 1
            continue
        f = e["formula"]
        sides = _split_args(f[6:-1])
        vars_set = set(e.get("variables", []))
        nvars = len(vars_set)
        side_unknowns = [
            {t for t in SYM_RE.findall(s) if not t[0].isdigit()} - vars_set - ELEM_HEADS
            for s in sides
        ]
        if nvars <= 3 and any(len(u - CEXPR_HEADS) == 0 for u in side_unknowns):
            variant_cexpr += 1
            unlocked_by_topic[e["topic"]] += 1
        elif nvars <= 3 and any(len(u - (CEXPR_HEADS | prior_progs)) == 0 for u in side_unknowns):
            program_layer += 1
            unlocked_by_topic[e["topic"]] += 1
        elif any(len(u - all_extended) == 0 for u in side_unknowns):
            roots_logic_discrete_higher += 1
            unlocked_by_topic[e["topic"]] += 1
        else:
            best = min(side_unknowns, key=lambda u: len(u - all_extended))
            for tok in (best - all_extended):
                still_blocked[tok] += 1

    # Arb-verify concrete unlocked Fungrim representatives across the newly bridged topics
    checks = []
    with mp.workdps(55):
        # CExpr complex Abs(a*b) == Abs(a)*Abs(b) (Fungrim complex_parts 98efc1)
        za = CL.CExpr(O.var("ar"), O.var("ai"))
        zb = CL.CExpr(O.var("br"), O.var("bi"))
        prod = za * zb
        lhs = O.sqrt(prod.norm_sq())
        rhs = O.sqrt(za.norm_sq()) * O.sqrt(zb.norm_sq())
        balls, cp_abs, _ = O.evaluate([lhs - rhs], {"ar": mp.mpf("1.3"), "ai": mp.mpf("-0.7"),
                                                    "br": mp.mpf("-0.4"), "bi": mp.mpf("2.1")}, prec=256)
        checks.append({"entry": "complex_parts/98efc1 Abs(a*b)=Abs(a)*Abs(b)", "gates": cp_abs.gates,
                       "err": float(abs(balls[0].real.mid()))})

        for label, fn, par, want in [
            ("digamma/psi(2.5)", lambda: H.digamma_geom_program(20, 8), {GS.PARAM_ID: mp.mpf("2.5")}, mp.digamma(mp.mpf("2.5"))),
            ("const_gamma", lambda: H.euler_gamma_geom_program(24, 8), {}, mp.euler),
            ("legendre_elliptic/E(0.5)", lambda: H.elliptic_e_agm_program(8), {GS.PARAM_ID: mp.mpf("0.5")}, mp.ellipe(mp.mpf("0.5"))),
            ("legendre_polynomial/P8(0.6)", lambda: H.legendre_p_program(8), {GS.PARAM_ID: mp.mpf("0.6")}, mp.legendre(8, mp.mpf("0.6"))),
        ]:
            p = fn()
            b, _ = p.run(par, 512)
            got = mp.mpf(b.real.mid().str(45, radius=False))
            checks.append({"entry": label, "desc_gates": p.description_size(),
                           "exec_gates": p.executed_gates(),
                           "err": float(abs(got - want) / max(mp.mpf(1), abs(want)))})

        # Chebyshev T_25(0.7) via O(log n) companion matrix squaring
        x = O.var("x")
        balls_t, cp_t, _ = O.evaluate([H.chebyshev_t_geom(25, x)], {"x": mp.mpf("0.7")}, prec=256)
        got_t = mp.mpf(balls_t[0].real.mid().str(45, radius=False))
        checks.append({"entry": "chebyshev/T_25(0.7) [geom squaring]", "gates": cp_t.gates,
                       "err": float(abs(got_t - mp.chebyt(25, mp.mpf("0.7"))))})

        # Exponential & Logarithmic steps (Level 2 & Level 3)
        for label, fn, par, want in [
            ("pi Borwein quartic (3 steps)", lambda: EL.pi_borwein_quartic_program(3), {}, mp.pi),
            ("jacobi_theta3(0, 0.25)", lambda: EL.jacobi_theta3_program(10), {EL.PARAM_X.id: mp.mpf("0.25")}, mp.jtheta(3, 0, mp.mpf("0.25"))),
            ("dedekind_eta(q=0.2)", lambda: EL.dedekind_eta_pentagonal_program(12), {EL.PARAM_X.id: mp.mpf("0.2")}, (mp.mpf("0.2") ** (mp.mpf(1) / 24)) * mp.qp(mp.mpf("0.2"), mp.mpf("0.2"))),
            ("carlson_RF(1,2,4)", lambda: EL.carlson_rf_program(8), {EL.PARAM_X.id: mp.mpf(1), EL.PARAM_Y.id: mp.mpf(2), EL.PARAM_Z.id: mp.mpf(4)}, mp.elliprf(1, 2, 4)),
            ("carlson_RC(1,2)", lambda: EL.carlson_rc_program(8), {EL.PARAM_X.id: mp.mpf(1), EL.PARAM_Y.id: mp.mpf(2)}, mp.elliprc(1, 2)),
            ("omega_log_contraction(40)", lambda: EL.omega_log_program(40), {}, mp.lambertw(1)),
        ]:
            p = fn()
            b, _ = p.run(par, 512)
            got = mp.mpf(b.real.mid().str(50, radius=False))
            checks.append({"entry": label, "desc_gates": p.description_size(),
                           "exec_gates": p.executed_gates(),
                           "err": float(abs(got - want) / max(mp.mpf(1), abs(want)))})

        ll20 = EL.LogLogReal.from_gt_one(O.const(2)).iterated_square(20)
        b_ll, cp_ll, _ = O.evaluate([ll20.lam], {}, prec=256)
        want_ll = mp.log(mp.mpf(2) ** 20 * mp.log(2))
        checks.append({"entry": "LogLogReal ln(ln(2^(2^20)))", "gates": cp_ll.gates,
                       "err": float(abs(mp.mpf(b_ll[0].real.mid().str(45, radius=False)) - want_ll) / want_ll)})

        # Frontier CPrograms & remaining Carlson / classical functions
        z0 = mp.zetazero(1)
        p_z0 = FR.zeta_complex_program(36)
        b_z0 = p_z0.run({"s": z0}, prec=512)
        checks.append({"entry": "zeta(1/2 + 14.1347i) [first Riemann zero]",
                       "desc_gates": p_z0.description_gates(), "abs_val": float(abs(complex(b_z0.mid())))})

        tau = mp.mpc("0.1", "1.2")
        zv = mp.mpc("0.3", "-0.2")
        q_nome = mp.exp(mp.pi * 1j * tau)
        p_th1 = FR.jacobi_theta_complex_program(1, 12)
        b_th1 = p_th1.run({"z": zv, "tau": tau}, prec=512)
        want_th1 = mp.jtheta(1, zv, q_nome)
        checks.append({"entry": "complex theta_1(0.3-0.2i, 0.1+1.2i)",
                       "desc_gates": p_th1.description_gates(),
                       "err": float(abs(complex(b_th1.mid()) - complex(want_th1)) / abs(complex(want_th1)))})

        lam, j_val = FR.eval_modular_lambda_and_j(tau, prec=512)
        lam_ref = (mp.jtheta(2, 0, q_nome) / mp.jtheta(3, 0, q_nome)) ** 4
        checks.append({"entry": "modular_lambda(0.1+1.2i)",
                       "err": float(abs(complex(lam.mid()) - complex(lam_ref)) / abs(complex(lam_ref)))})

        for label, fn, par, want in [
            ("carlson_RD(1,2,4)", lambda: FR.carlson_rd_program(8), {FR.PARAM_X.id: 1, FR.PARAM_Y.id: 2, FR.PARAM_Z.id: 4}, mp.elliprd(1, 2, 4)),
            ("carlson_RG(1,2,4)", lambda: FR.carlson_rg_program(8), {FR.PARAM_X.id: 1, FR.PARAM_Y.id: 2, FR.PARAM_Z.id: 4}, mp.elliprg(1, 2, 4)),
            ("carlson_RJ(1,2,4,3)", lambda: FR.carlson_rj_program(8, p_gt_max=False), {FR.PARAM_X.id: 1, FR.PARAM_Y.id: 2, FR.PARAM_Z.id: 4, FR.PARAM_P.id: 3}, mp.elliprj(1, 2, 4, 3)),
            ("const_catalan G", lambda: FR.const_catalan_program(48), {}, mp.catalan),
            ("hurwitz_zeta(3, 1.5)", lambda: FR.hurwitz_zeta_program(20, 8), {FR.PARAM_X.id: mp.mpf("3"), FR.PARAM_Y.id: mp.mpf("1.5")}, mp.zeta(3, mp.mpf("1.5"))),
            ("2F1(0.5, 0.5, 1, 0.25)", lambda: FR.hypergeometric_2f1_program(28), {FR.PARAM_X.id: mp.mpf("0.5"), FR.PARAM_Y.id: mp.mpf("0.5"), FR.PARAM_Z.id: mp.mpf("1"), FR.PARAM_P.id: mp.mpf("0.25")}, mp.hyp2f1(mp.mpf("0.5"), mp.mpf("0.5"), 1, mp.mpf("0.25"))),
            ("bessel_I0(1.5)", lambda: FR.bessel_i_program(0, 18), {FR.PARAM_X.id: mp.mpf("1.5")}, mp.besseli(0, mp.mpf("1.5"))),
        ]:
            p = fn()
            b, _ = p.run(par, 512)
            got = mp.mpf(b.real.mid().str(45, radius=False))
            checks.append({"entry": label, "desc_gates": p.description_size(),
                           "exec_gates": p.executed_gates(),
                           "err": float(abs(got - want) / max(mp.mpf(1), abs(want)))})

        # Polynomial root-finders, Logic/belongs_to, Discrete NT, & Higher special analogs
        q4b, q4_g = PR._eval_cexprs(list(PR.quartic_roots_ferrari_cexpr(1, -11, 41, -61, 30)), prec=256)
        q4_err = max(abs(a - b) for a, b in zip(sorted(float(x.real.mid()) for x in q4b), [1.0, 2.0, 3.0, 5.0]))
        checks.append({"entry": "quartic_ferrari (1,2,3,5) [finite CExpr]", "gates": q4_g, "err": q4_err})

        r5, p_q5 = PR.eval_all_poly_roots([1, 0, 0, 0, -1, -1], steps=9, prec=512)
        with PR.ctx_prec(512):
            q5_res = max(float(abs(r ** 5 - r - 1).mid()) for r in r5)
        checks.append({"entry": "quintic x^5-x-1=0 Zeros [Aberth-Ehrlich]", "desc_gates": p_q5.description_gates(),
                       "max_residual": q5_res})

        bj_b, _ = PR.bessel_j0_zero_program(2.4, 16, 5).run({}, 256)
        checks.append({"entry": "BesselJZero(0, 1)", "err": float(abs(float(bj_b.real.mid()) - float(mp.besseljzero(0, 1))))})

        bg_v, p_bg = HS.barnes_g_value(complex(0.4, 0.2), terms=52, prec=512)
        checks.append({"entry": "BarnesG(1.4+0.2i)", "desc_gates": p_bg.description_gates(),
                       "err": float(abs(complex(bg_v.mid()) - complex(mp.barnesg(mp.mpc(1.4, 0.2)))))})

        li_p = HS.polylog_cprogram(44)
        li_v = li_p.run({"p": complex(2, 1), "z": complex(0.3, -0.2)}, prec=512)
        checks.append({"entry": "PolyLog(2+i, 0.3-0.2i)", "desc_gates": li_p.description_gates(),
                       "err": float(abs(complex(li_v.mid()) - complex(mp.polylog(mp.mpc(2, 1), mp.mpc(0.3, -0.2)))))})

        wp_v = HS.weierstrass_elliptic_values(complex(0.25, 0.15), complex(0.1, 1.2), terms=7, prec=512)
        th1p0 = mp.jtheta(1, 0, mp.exp(mp.pi * 1j * tau), derivative=1)
        th1ppp0 = mp.jtheta(1, 0, mp.exp(mp.pi * 1j * tau), derivative=3)
        eta1_ref = -(mp.pi ** 2 / 6) * (th1ppp0 / th1p0)
        zp_ref = mp.jtheta(1, mp.pi * mp.mpc(0.25, 0.15), mp.exp(mp.pi * 1j * tau), derivative=1)
        zpp_ref = mp.jtheta(1, mp.pi * mp.mpc(0.25, 0.15), mp.exp(mp.pi * 1j * tau), derivative=2)
        zv_ref = mp.jtheta(1, mp.pi * mp.mpc(0.25, 0.15), mp.exp(mp.pi * 1j * tau))
        wp_ref = -2 * eta1_ref - (mp.pi ** 2) * (zpp_ref / zv_ref - (zp_ref / zv_ref) ** 2)
        checks.append({"entry": "WeierstrassP(0.25+0.15i, 0.1+1.2i)",
                       "err": float(abs(complex(wp_v["wp"].mid()) - complex(wp_ref)))})

        ai_v, _, _ = HS.airy_ai_bi_values(complex(0.5, -0.3), terms=24, prec=512)
        checks.append({"entry": "AiryAi(0.5-0.3i)", "err": float(abs(complex(ai_v.mid()) - complex(mp.airyai(0.5 - 0.3j))))})

        bes_v = HS.bessel_y_k_hankel(0.35, complex(1.2, 0.4), terms=24, prec=512)
        checks.append({"entry": "BesselK(0.35, 1.2+0.4i)",
                       "err": float(abs(complex(bes_v["K"].mid()) - complex(mp.besselk(0.35, 1.2 + 0.4j))))})

    total = len(entries)
    covered = baseline + variant_cexpr + program_layer + roots_logic_discrete_higher
    return {
        "total_equalities": total,
        "baseline_finite_circuits": baseline,
        "baseline_pct": round(100.0 * baseline / total, 1),
        "unlocked_variant_or_cexpr": variant_cexpr,
        "unlocked_geom_harmonic_programs": program_layer,
        "unlocked_roots_logic_discrete_higher": roots_logic_discrete_higher,
        "total_covered": covered,
        "new_pct": round(100.0 * covered / total, 1),
        "top_unlocked_topics": unlocked_by_topic.most_common(12),
        "top_remaining_blockers": still_blocked.most_common(15),
        "arb_spot_checks": checks,
    }


def bench_harmonic_and_hardware() -> dict:
    """Harmonic steps in math + hardware EmlGate cycle/ROM optimization."""
    hw_rows = []
    cordic_rows = []
    for W, F in [(16, 10), (24, 16), (32, 22)]:
        rng = random.Random(1)
        amax = (W - F - 3) * math.log(2)
        cases = [(rng.uniform(-amax, amax), math.exp(rng.uniform(-(F - 2) * 0.6, (W - F - 3) * 0.6)))
                 for _ in range(60)]
        b = H.simulate_baseline_real_gate(W, F, cases)
        h = H.simulate_harmonic_tail_real_gate(W, F, cases)
        hw_rows.append({
            "W": W, "F": F,
            "baseline_cycles_mean": round(b.cycles_mean, 2), "baseline_cycles_max": b.cycles_max,
            "baseline_rom": b.rom_entries, "baseline_max_ulp": round(b.max_err_ulps, 4),
            "harmonic_cycles_mean": round(h.cycles_mean, 2), "harmonic_cycles_max": h.cycles_max,
            "harmonic_rom": h.rom_entries, "harmonic_max_ulp": round(h.max_err_ulps, 4),
            "cycles_saved_pct": round(100.0 * (1 - h.cycles_mean / b.cycles_mean), 1),
            "rom_saved_pct": round(100.0 * (1 - h.rom_entries / b.rom_entries), 1),
        })
        cordic_rows.append(H.simulate_complex_cordic_tail_gain(W, F))

    with mp.workdps(55):
        b_sq, _ = H.ahm_sqrt_program(7).run({GS.PARAM_ID: mp.mpf("5.0")}, 512)
        ahm_err = float(abs(mp.mpf(b_sq.real.mid().str(45, radius=False)) - mp.sqrt(5)) / mp.sqrt(5))
        b_h64, _ = H.harmonic_asymptotic_program(12, 8).run({GS.PARAM_ID: mp.mpf("64")}, 512)
        want_h64 = sum(mp.mpf(1) / k for k in range(1, 65))
        h64_err = float(abs(mp.mpf(b_h64.real.mid().str(45, radius=False)) - want_h64) / want_h64)

    return {
        "real_gate_comparison": hw_rows,
        "complex_cordic_tail_rom": cordic_rows,
        "ahm_sqrt_5_6steps_rel_err": ahm_err,
        "harmonic_H64_EM_rel_err": h64_err,
    }


def bench_99_percent_filter() -> dict:
    """Quantify the 99% useless-rule problem across Exp 8 and Exp 9 rulebooks."""
    results = {}
    t0 = time.perf_counter()
    total_checked = 0
    for name, rel in (("n6_xy", "laws/rules_n6_xy.json"), ("n6_xi", "laws/rules_n6_xi.json")):
        data = json.load(open(ROOT / rel))
        rules = data.get("rules", data) if isinstance(data, dict) else data
        tiers = Counter()
        for r in rules:
            lhs = deserialize(bytes.fromhex(r["lhs_hex"]))
            rhs = deserialize(bytes.fromhex(r["rhs_hex"]))
            res = novelty.classify_rule_value(lhs, rhs, r.get("label", "generic"))
            tiers[res["tier"]] += 1
            unw = novelty.analyze_mod2pi_cancellation(lhs, rhs)
            if not unw["is_log_cancellation"]:
                raise AssertionError(f"Expected mod-2pi cancellation: {r['lhs']} = {r['rhs']}")
            total_checked += 1
        results[name] = {"total": len(rules), "tiers": dict(tiers)}

    exp9 = json.load(open(ROOT / "experiments/exp9_identities_summary.json"))
    exp9_tiers = Counter()
    for bucket in ("alive_examples", "non_derivable_examples"):
        for ex in exp9.get(bucket, []):
            res = novelty.classify_rule_value(_parse_pretty(ex["lhs"]), _parse_pretty(ex["rhs"]), ex.get("label", "generic"))
            exp9_tiers[res["tier"]] += 1
            total_checked += 1
    dt = time.perf_counter() - t0
    results["exp9_sample_proposals"] = {"total": sum(exp9_tiers.values()), "tiers": dict(exp9_tiers)}
    results["throughput_rules_per_sec"] = round(total_checked / max(dt, 1e-6), 1)
    return results


def main():
    t0 = time.time()
    out = {
        "map_of_mathematics": bench_map_of_mathematics(),
        "harmonic_and_chip": bench_harmonic_and_hardware(),
        "rule_usefulness_filter": bench_99_percent_filter(),
    }
    out["seconds"] = round(time.time() - t0, 2)
    out_path = HERE / "map_benchmarks_summary.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n")

    m = out["map_of_mathematics"]
    print(f"MAP: {m['baseline_finite_circuits']} -> {m['total_covered']}/{m['total_equalities']} "
          f"({m['baseline_pct']}% -> {m['new_pct']}%) "
          f"[+{m['unlocked_variant_or_cexpr']} variant/CExpr, +{m['unlocked_geom_harmonic_programs']} programs, "
          f"+{m['unlocked_roots_logic_discrete_higher']} roots/logic/discrete/higher]")
    for r in out["harmonic_and_chip"]["real_gate_comparison"]:
        print(f"CHIP W={r['W']} F={r['F']}: cyc {r['baseline_cycles_mean']}->{r['harmonic_cycles_mean']} "
              f"(-{r['cycles_saved_pct']}%), ROM {r['baseline_rom']}->{r['harmonic_rom']} (-{r['rom_saved_pct']}%), "
              f"err={r['harmonic_max_ulp']} ulp")
    for k, v in out["rule_usefulness_filter"].items():
        if isinstance(v, dict):
            print(f"FILTER {k}: {v}")
    print(f"wrote {out_path} ({out['seconds']}s)")


if __name__ == "__main__":
    main()
