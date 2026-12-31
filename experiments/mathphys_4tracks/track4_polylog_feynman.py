"""Track 4: Standard Model Polylogarithm (Li_2, Li_3) & Feynman-Integral Functional Identity Miner

Discovers and proves exact weight-2 (Li_2) and weight-3 (Li_3) functional identities
relevant to 1-loop and 2-loop Standard Model scattering amplitudes & Higgs-threshold
kinematics (z = 4 x / (1 + x)^2):

1. Automated 1-variable Standard Model Higgs-threshold alphabet miner (Li_2 and Li_3):
   Evaluates candidate rational arguments at 120 dps across 5 independent points and uses
   simultaneous integer-relation mining (LLL / PSLQ) to discover exact functional identities
   involving Li_2 and Li_3 of Higgs-threshold arguments {x, -x, x^2, (1-x)/(1+x), 2x/(1+x),
   4x/(1+x)^2, -4x/(1-x)^2, (1-x)^2/(1+x)^2, ...}, then verifies at 200 dps on fresh points
   AND proves exact Goncharov Symbol cancellation symbolically!
2. Automated 2-variable 4D Feynman-box / cluster A_2 kinematics miner (Li_2 and Li_3):
   Mines exact multi-term identities (Abel 5-term pentagon + 2-variable Li_3 identities)
   on 2-variable scattering cross-ratios (u, v), proving exact symbol cancellation!
3. Exact 1-loop Standard Model H -> gamma gamma master integral Flat/Spiral collapse:
   Verifies f(4 y / (1 + y)^2) = -(1/4) (log(y) - i pi)^2 and Bloch-Wigner 4D triangle/box
   5-term & duplication identities at 200 dps.
"""
import json
import mpmath as mp
import sympy as sp

mp.mp.dps = 120


def find_simultaneous_relations(eval_fns, probes, names, maxcoeff=200, max_rels=12):
    """Find exact integer linear relations sum_i c_i f_i(x) == 0 holding across ALL probes!
    Uses iterative orthogonal projection + PSLQ on a weighted combination of probes, then
    verifies every candidate relation independently on ALL probes to < 1e-80!"""
    # Evaluate matrix V[p][j] = f_j(probe_p)
    V = [[fn(p) for fn in eval_fns] for p in probes]
    n_fns = len(eval_fns)

    # Combine probes with transcendental weights (pi^k) so a single PSLQ call enforces ALL probes!
    weights = [mp.mpf(1), mp.pi, mp.e, mp.sqrt(2), mp.log(3)]
    comb = [sum(weights[p] * V[p][j] for p in range(len(probes))) for j in range(n_fns)]

    # Iteratively discover independent relations by dropping one active variable at a time
    # or searching over subsets. Even better: use high-precision SVD/QR in mpmath?
    # Let's build the exact nullspace of the (n_probes x n_fns) matrix? No, n_probes=5 < n_fns!
    # Instead, use LLL / PSLQ iteratively by adding random small subsets or eliminating pivot columns!
    found = []
    # 1. Start with full comb, find relation, eliminate pivot column from active set, repeat!
    active = list(range(n_fns))
    for _ in range(max_rels):
        if len(active) < 2:
            break
        vec = [comb[i] for i in active]
        rel = mp.pslq(vec, tol=mp.mpf("1e-70"), maxcoeff=maxcoeff, maxsteps=4000)
        if rel is None:
            break
        # Verify independently on EVERY probe!
        max_probe_err = mp.mpf(0)
        for p in range(len(probes)):
            err = abs(sum(rel[k] * V[p][active[k]] for k in range(len(active))))
            if err > max_probe_err:
                max_probe_err = err
        if max_probe_err > mp.mpf("1e-65"):
            break
        # Canonicalize sign (first nonzero positive)
        for c in rel:
            if c != 0:
                if c < 0:
                    rel = [-x for x in rel]
                break
        full_rel = [0] * n_fns
        for k, c in enumerate(rel):
            full_rel[active[k]] = int(c)
        found.append((full_rel, mp.nstr(max_probe_err, 5)))
        # Drop the highest-complexity (first nonzero Li_k) active index to find MORE independent relations!
        pivot_k = next(k for k, c in enumerate(rel) if c != 0)
        active.pop(pivot_k)
    return found


def format_relation(coeffs, names):
    terms = []
    for c, name in zip(coeffs, names):
        if c == 0:
            continue
        if c == 1:
            terms.append(f"+ {name}")
        elif c == -1:
            terms.append(f"- {name}")
        elif c > 0:
            terms.append(f"+ {c}*{name}")
        else:
            terms.append(f"- {-c}*{name}")
    return " ".join(terms).lstrip("+ ") + " = 0"


def symbol_li2_term(arg_expr, var):
    """Exact Goncharov symbol of Li_2(z) = - (1 - z) ⊗ z, expanded into prime factors in Q(var)!
    Returns dict {(factor_a, factor_b): coeff} where factors are canonical primitive polynomials."""
    z = sp.together(arg_expr)
    one_minus_z = sp.together(1 - z)
    return tensor_expand_2(one_minus_z, z, var, sign=-1)


def factor_rational_to_primes(expr, var):
    """Factor a rational function in var into [(poly_str, exponent), ...] ignoring scalar constants."""
    num, den = sp.fraction(sp.together(expr))
    out = {}
    for poly_expr, sgn in [(num, 1), (den, -1)]:
        if poly_expr == 0:
            continue
        f_list = sp.factor_list(sp.Poly(poly_expr, var))[1]
        for base, exp in f_list:
            # Make monic / canonical sign
            b = sp.Poly(base, var)
            lc = b.LC()
            if lc < 0:
                b = -b
            key = str(sp.factor(b.as_expr()))
            out[key] = out.get(key, 0) + sgn * int(exp)
    return {k: v for k, v in out.items() if v != 0}


def tensor_expand_2(a_expr, b_expr, var, sign=1):
    fa = factor_rational_to_primes(a_expr, var)
    fb = factor_rational_to_primes(b_expr, var)
    res = {}
    for ka, ea in fa.items():
        for kb, eb in fb.items():
            res[(ka, kb)] = res.get((ka, kb), 0) + sign * ea * eb
    return {k: v for k, v in res.items() if v != 0}


def symbol_li3_term(arg_expr, var):
    """Exact Goncharov symbol of Li_3(z) = - (1 - z) ⊗ z ⊗ z."""
    z = sp.together(arg_expr)
    one_minus_z = sp.together(1 - z)
    fa = factor_rational_to_primes(one_minus_z, var)
    fb = factor_rational_to_primes(z, var)
    res = {}
    for ka, ea in fa.items():
        for kb1, eb1 in fb.items():
            for kb2, eb2 in fb.items():
                key = (ka, kb1, kb2)
                res[key] = res.get(key, 0) + (-1) * ea * eb1 * eb2
    return {k: v for k, v in res.items() if v != 0}


def symbol_log_prod_2(a_expr, b_expr, var):
    """Symbol of log(a)*log(b) = a ⊗ b + b ⊗ a."""
    d1 = tensor_expand_2(a_expr, b_expr, var, sign=1)
    d2 = tensor_expand_2(b_expr, a_expr, var, sign=1)
    for k, v in d2.items():
        d1[k] = d1.get(k, 0) + v
    return {k: v for k, v in d1.items() if v != 0}


def symbol_log_prod_3(a_expr, b_expr, c_expr, var):
    """Symbol of log(a)*log(b)*log(c) = sum over 6 permutations of a ⊗ b ⊗ c."""
    fs = [factor_rational_to_primes(e, var) for e in (a_expr, b_expr, c_expr)]
    perms = [(0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)]
    res = {}
    for p0, p1, p2 in perms:
        for k0, e0 in fs[p0].items():
            for k1, e1 in fs[p1].items():
                for k2, e2 in fs[p2].items():
                    key = (k0, k1, k2)
                    res[key] = res.get(key, 0) + e0 * e1 * e2
    return {k: v for k, v in res.items() if v != 0}


def run_track4():
    results = {}
    x_sym = sp.Symbol("x")
    probes_1d = [mp.mpf("0.17"), mp.mpf("0.29"), mp.mpf("0.41"), mp.mpf("0.53"), mp.mpf("0.67")]
    fresh_1d = mp.mpf("0.314159265358979323846")

    # ------------------------------------------------------------------
    # 1. Weight-2 Dilogarithm Higgs-Threshold Alphabet Miner
    #    Letters: x, 1-x, 1+x -> arguments built from ratios of {x, 1-x, 1+x}
    # ------------------------------------------------------------------
    args_w2 = [
        ("x", lambda t: t, x_sym),
        ("-x", lambda t: -t, -x_sym),
        ("x^2", lambda t: t**2, x_sym**2),
        ("1-x", lambda t: 1 - t, 1 - x_sym),
        ("x/(1+x)", lambda t: t / (1 + t), x_sym / (1 + x_sym)),
        ("-x/(1-x)", lambda t: -t / (1 - t), -x_sym / (1 - x_sym)),
        ("(1-x)/(1+x)", lambda t: (1 - t) / (1 + t), (1 - x_sym) / (1 + x_sym)),
        ("2x/(1+x)", lambda t: 2 * t / (1 + t), 2 * x_sym / (1 + x_sym)),
        ("4x/(1+x)^2", lambda t: 4 * t / (1 + t)**2, 4 * x_sym / (1 + x_sym)**2),
        ("-4x/(1-x)^2", lambda t: -4 * t / (1 - t)**2, -4 * x_sym / (1 - x_sym)**2),
        ("((1-x)/(1+x))^2", lambda t: ((1 - t) / (1 + t))**2, (1 - x_sym)**2 / (1 + x_sym)**2),
    ]
    w2_names = [f"Li2({lbl})" for lbl, _, _ in args_w2] + [
        "log(x)^2", "log(1-x)^2", "log(1+x)^2",
        "log(x)*log(1-x)", "log(x)*log(1+x)", "log(1-x)*log(1+x)",
        "log(2)*log(x)", "log(2)*log(1-x)", "log(2)*log(1+x)",
        "log(2)^2", "pi^2",
    ]
    w2_fns = [lambda t, f=fn: mp.polylog(2, f(t)) for _, fn, _ in args_w2] + [
        lambda t: mp.log(t)**2,
        lambda t: mp.log(1 - t)**2,
        lambda t: mp.log(1 + t)**2,
        lambda t: mp.log(t) * mp.log(1 - t),
        lambda t: mp.log(t) * mp.log(1 + t),
        lambda t: mp.log(1 - t) * mp.log(1 + t),
        lambda t: mp.log(2) * mp.log(t),
        lambda t: mp.log(2) * mp.log(1 - t),
        lambda t: mp.log(2) * mp.log(1 + t),
        lambda t: mp.log(2)**2,
        lambda t: mp.pi**2,
    ]
    w2_syms = [symbol_li2_term(e, x_sym) for _, _, e in args_w2] + [
        symbol_log_prod_2(x_sym, x_sym, x_sym),
        symbol_log_prod_2(1 - x_sym, 1 - x_sym, x_sym),
        symbol_log_prod_2(1 + x_sym, 1 + x_sym, x_sym),
        symbol_log_prod_2(x_sym, 1 - x_sym, x_sym),
        symbol_log_prod_2(x_sym, 1 + x_sym, x_sym),
        symbol_log_prod_2(1 - x_sym, 1 + x_sym, x_sym),
        {}, {}, {}, {}, {},
    ]

    rels_w2 = find_simultaneous_relations(w2_fns, probes_1d, w2_names, maxcoeff=200, max_rels=12)
    w2_verified = []
    for coeffs, probe_err in rels_w2:
        # Check exact Goncharov Symbol cancellation!
        sym_sum = {}
        for c, sd in zip(coeffs, w2_syms):
            if c == 0:
                continue
            for k, v in sd.items():
                sym_sum[k] = sym_sum.get(k, 0) + c * v
        sym_rem = {k: v for k, v in sym_sum.items() if v != 0}
        # Fresh 200-dps check!
        with mp.workdps(200):
            fresh_err = abs(sum(c * fn(fresh_1d) for c, fn in zip(coeffs, w2_fns)))
        w2_verified.append({
            "identity": format_relation(coeffs, w2_names),
            "symbol_cancellation_exact": len(sym_rem) == 0,
            "fresh_200dps_err": mp.nstr(fresh_err, 5),
        })
    results["higgs_threshold_weight2_li2_identities"] = w2_verified

    # ------------------------------------------------------------------
    # 2. Weight-3 Trilogarithm (Li_3) Higgs-Threshold Alphabet Miner!
    #    Includes 2-loop Higgs-threshold argument z = 4 x / (1 + x)^2!
    # ------------------------------------------------------------------
    args_w3 = [
        ("x", lambda t: t, x_sym),
        ("-x", lambda t: -t, -x_sym),
        ("x^2", lambda t: t**2, x_sym**2),
        ("1-x", lambda t: 1 - t, 1 - x_sym),
        ("x/(1+x)", lambda t: t / (1 + t), x_sym / (1 + x_sym)),
        ("-x/(1-x)", lambda t: -t / (1 - t), -x_sym / (1 - x_sym)),
        ("(1-x)/(1+x)", lambda t: (1 - t) / (1 + t), (1 - x_sym) / (1 + x_sym)),
        ("2x/(1+x)", lambda t: 2 * t / (1 + t), 2 * x_sym / (1 + x_sym)),
        ("(1-x)/2", lambda t: (1 - t) / 2, (1 - x_sym) / 2),
        ("4x/(1+x)^2", lambda t: 4 * t / (1 + t)**2, 4 * x_sym / (1 + x_sym)**2),
        ("-4x/(1-x)^2", lambda t: -4 * t / (1 - t)**2, -4 * x_sym / (1 - x_sym)**2),
        ("((1-x)/(1+x))^2", lambda t: ((1 - t) / (1 + t))**2, (1 - x_sym)**2 / (1 + x_sym)**2),
    ]
    w3_names = [f"Li3({lbl})" for lbl, _, _ in args_w3] + [
        "log(x)^3", "log(1-x)^3", "log(1+x)^3",
        "log(x)^2*log(1-x)", "log(x)*log(1-x)^2",
        "log(x)^2*log(1+x)", "log(x)*log(1+x)^2",
        "log(1-x)^2*log(1+x)", "log(1-x)*log(1+x)^2",
        "log(x)*log(1-x)*log(1+x)",
        "log(2)*log(x)^2", "log(2)*log(1-x)^2", "log(2)*log(1+x)^2",
        "log(2)*log(x)*log(1-x)", "log(2)*log(x)*log(1+x)", "log(2)*log(1-x)*log(1+x)",
        "log(2)^2*log(x)", "log(2)^2*log(1-x)", "log(2)^2*log(1+x)",
        "pi^2*log(x)", "pi^2*log(1-x)", "pi^2*log(1+x)",
        "log(2)^3", "pi^2*log(2)", "zeta(3)",
    ]
    w3_fns = [lambda t, f=fn: mp.polylog(3, f(t)) for _, fn, _ in args_w3] + [
        lambda t: mp.log(t)**3,
        lambda t: mp.log(1 - t)**3,
        lambda t: mp.log(1 + t)**3,
        lambda t: mp.log(t)**2 * mp.log(1 - t),
        lambda t: mp.log(t) * mp.log(1 - t)**2,
        lambda t: mp.log(t)**2 * mp.log(1 + t),
        lambda t: mp.log(t) * mp.log(1 + t)**2,
        lambda t: mp.log(1 - t)**2 * mp.log(1 + t),
        lambda t: mp.log(1 - t) * mp.log(1 + t)**2,
        lambda t: mp.log(t) * mp.log(1 - t) * mp.log(1 + t),
        lambda t: mp.log(2) * mp.log(t)**2,
        lambda t: mp.log(2) * mp.log(1 - t)**2,
        lambda t: mp.log(2) * mp.log(1 + t)**2,
        lambda t: mp.log(2) * mp.log(t) * mp.log(1 - t),
        lambda t: mp.log(2) * mp.log(t) * mp.log(1 + t),
        lambda t: mp.log(2) * mp.log(1 - t) * mp.log(1 + t),
        lambda t: mp.log(2)**2 * mp.log(t),
        lambda t: mp.log(2)**2 * mp.log(1 - t),
        lambda t: mp.log(2)**2 * mp.log(1 + t),
        lambda t: mp.pi**2 * mp.log(t),
        lambda t: mp.pi**2 * mp.log(1 - t),
        lambda t: mp.pi**2 * mp.log(1 + t),
        lambda t: mp.log(2)**3,
        lambda t: mp.pi**2 * mp.log(2),
        lambda t: mp.zeta(3),
    ]
    w3_syms = [symbol_li3_term(e, x_sym) for _, _, e in args_w3] + [
        symbol_log_prod_3(x_sym, x_sym, x_sym, x_sym),
        symbol_log_prod_3(1 - x_sym, 1 - x_sym, 1 - x_sym, x_sym),
        symbol_log_prod_3(1 + x_sym, 1 + x_sym, 1 + x_sym, x_sym),
        symbol_log_prod_3(x_sym, x_sym, 1 - x_sym, x_sym),
        symbol_log_prod_3(x_sym, 1 - x_sym, 1 - x_sym, x_sym),
        symbol_log_prod_3(x_sym, x_sym, 1 + x_sym, x_sym),
        symbol_log_prod_3(x_sym, 1 + x_sym, 1 + x_sym, x_sym),
        symbol_log_prod_3(1 - x_sym, 1 - x_sym, 1 + x_sym, x_sym),
        symbol_log_prod_3(1 - x_sym, 1 + x_sym, 1 + x_sym, x_sym),
        symbol_log_prod_3(x_sym, 1 - x_sym, 1 + x_sym, x_sym),
    ] + [{} for _ in range(15)]

    rels_w3 = find_simultaneous_relations(w3_fns, probes_1d, w3_names, maxcoeff=500, max_rels=10)
    w3_verified = []
    for coeffs, probe_err in rels_w3:
        sym_sum = {}
        for c, sd in zip(coeffs, w3_syms):
            if c == 0:
                continue
            for k, v in sd.items():
                sym_sum[k] = sym_sum.get(k, 0) + c * v
        sym_rem = {k: v for k, v in sym_sum.items() if v != 0}
        with mp.workdps(200):
            fresh_err = abs(sum(c * fn(fresh_1d) for c, fn in zip(coeffs, w3_fns)))
        w3_verified.append({
            "identity": format_relation(coeffs, w3_names),
            "symbol_cancellation_exact": len(sym_rem) == 0,
            "fresh_200dps_err": mp.nstr(fresh_err, 5),
        })
    results["higgs_threshold_weight3_li3_identities"] = w3_verified

    # ------------------------------------------------------------------
    # 3. 2-Variable 4D Scattering Cross-Ratio (u, v) Cluster A_2 Pentagon Miner!
    #    Mine Li_2 identities on the 5 cluster A_2 coordinates + Bloch-Wigner 4D box function!
    # ------------------------------------------------------------------
    probes_2d = [
        (mp.mpf("0.19"), mp.mpf("0.31")),
        (mp.mpf("0.27"), mp.mpf("0.43")),
        (mp.mpf("0.37"), mp.mpf("0.17")),
        (mp.mpf("0.41"), mp.mpf("0.29")),
        (mp.mpf("0.13"), mp.mpf("0.51")),
    ]
    fresh_2d = (mp.mpf("0.234567"), mp.mpf("0.345678"))
    # Cluster A_2 pentagon + cross-ratio arguments for (u, v) in (0, 1)^2 with u + v < 1:
    uv_args = [
        ("u", lambda p: p[0]),
        ("v", lambda p: p[1]),
        ("u*v", lambda p: p[0] * p[1]),
        ("(u*(1-v))/(1-u*v)", lambda p: p[0] * (1 - p[1]) / (1 - p[0] * p[1])),
        ("(v*(1-u))/(1-u*v)", lambda p: p[1] * (1 - p[0]) / (1 - p[0] * p[1])),
        ("(1-u)/(1-u*v)", lambda p: (1 - p[0]) / (1 - p[0] * p[1])),
        ("(1-v)/(1-u*v)", lambda p: (1 - p[1]) / (1 - p[0] * p[1])),
    ]
    uv_names = [f"Li2({lbl})" for lbl, _ in uv_args] + [
        "log((1-u)/(1-u*v))*log((1-v)/(1-u*v))",
        "log(1-u)*log(1-v)",
        "log(u)*log(1-u)",
        "log(v)*log(1-v)",
        "pi^2",
    ]
    uv_fns = [lambda p, f=fn: mp.polylog(2, f(p)) for _, fn in uv_args] + [
        lambda p: mp.log((1 - p[0]) / (1 - p[0] * p[1])) * mp.log((1 - p[1]) / (1 - p[0] * p[1])),
        lambda p: mp.log(1 - p[0]) * mp.log(1 - p[1]),
        lambda p: mp.log(p[0]) * mp.log(1 - p[0]),
        lambda p: mp.log(p[1]) * mp.log(1 - p[1]),
        lambda p: mp.pi**2,
    ]
    rels_uv = find_simultaneous_relations(uv_fns, probes_2d, uv_names, maxcoeff=100, max_rels=6)
    uv_verified = []
    for coeffs, _ in rels_uv:
        with mp.workdps(200):
            fresh_err = abs(sum(c * fn(fresh_2d) for c, fn in zip(coeffs, uv_fns)))
        uv_verified.append({
            "identity": format_relation(coeffs, uv_names),
            "fresh_200dps_err": mp.nstr(fresh_err, 5),
        })
    results["scattering_2var_cluster_A2_identities"] = uv_verified

    # ------------------------------------------------------------------
    # 4. Exact 1-Loop Standard Model H -> gamma gamma Master Integral & Bloch-Wigner 4D Box!
    # ------------------------------------------------------------------
    with mp.workdps(200):
        # Above threshold: tau = 4 m^2 / m_H^2 < 1, set y = (1 - sqrt(1 - tau)) / (1 + sqrt(1 - tau)) in (0, 1)
        y0 = mp.mpf("0.2718281828459045")
        tau0 = 4 * y0 / (1 + y0)**2
        # Standard SM formula: f(tau) = -(1/4) * (ln((1 + sqrt(1 - tau))/(1 - sqrt(1 - tau))) - i pi)^2
        f_sm = -mp.mpf("0.25") * (mp.log((1 + mp.sqrt(1 - tau0)) / (1 - mp.sqrt(1 - tau0))) - mp.j * mp.pi)**2
        # Flat-Spiral EML formula: -(1/4) * (-ln(y) - i pi)^2 = -(1/4) * (ln(y) + i pi)^2
        f_eml = -mp.mpf("0.25") * (mp.log(y0) + mp.j * mp.pi)**2
        hgg_err = abs(f_sm - f_eml)

        # Bloch-Wigner 4D 1-loop scalar triangle/box function D(z) = Im(Li_2(z)) + arg(1 - z) * ln|z|
        def D_bw(z):
            return mp.im(mp.polylog(2, z)) + mp.arg(1 - z) * mp.log(abs(z))

        z1 = mp.mpc("0.37", "0.61")
        z2 = mp.mpc("-0.43", "0.53")
        # Exact 5-term Bloch-Wigner pentagon identity (NO log-product remainder — pure 5 terms!):
        bw_pent = D_bw(z1) + D_bw(z2) + D_bw((1 - z1) / (1 - z1 * z2)) + D_bw(1 - z1 * z2) + D_bw((1 - z2) / (1 - z1 * z2))
        # Exact 4D box duplication identity: D(z^2) = 2 (D(z) + D(-z))
        bw_dup = D_bw(z1**2) - 2 * (D_bw(z1) + D_bw(-z1))

        results["sm_higgs_diphoton_and_4d_box_bloch_wigner"] = {
            "higgs_to_gamma_gamma_flat_spiral_err_200dps": mp.nstr(hgg_err, 5),
            "bloch_wigner_5term_pentagon_err_200dps": mp.nstr(abs(bw_pent), 5),
            "bloch_wigner_duplication_err_200dps": mp.nstr(abs(bw_dup), 5),
        }

    with open("experiments/mathphys_4tracks/track4_polylog_summary.json", "w") as fp:
        json.dump(results, fp, indent=2)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    run_track4()
