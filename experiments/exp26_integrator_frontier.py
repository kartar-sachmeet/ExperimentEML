"""Symmetric splitting search, interval residuals, and reproducible benchmarks."""
import os
import sys

sys.dont_write_bytecode = True
for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import json
from functools import lru_cache
from itertools import product
from math import factorial
from pathlib import Path

import flint
import mpmath as mp
import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.optimize import least_squares, minimize

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "EML-based Products/eml-integrators"))
from benchmark_real_world import _tfim_blocks
from eml_integrators import get_scheme

# A = drift, B = kick, C = [B,[A,B]]. For quadratic kinetic energy C
# kicks by +grad(grad(V)^T M^-1 grad(V)); [B,C]=0.
C = {"BAB": 2, "BBA": -1, "ABB": -1}


@lru_cache(None)
def words(degree):
    return tuple("".join(w) for n in range(degree + 1) for w in product("AB", repeat=n))


@lru_cache(None)
def normal(word):
    """Reduce by [B,[B,[B,A]]]=0. BBBA has no self-overlap."""
    start = word.find("BBBA")
    if start == -1:
        return {word: 1}
    out = {}
    for replacement, sign in (("BBAB", 3), ("BABB", -3), ("ABBB", 1)):
        for key, value in normal(word[:start] + replacement + word[start + 4:]).items():
            out[key] = out.get(key, 0) + sign * value
    return out


@lru_cache(None)
def kick_terms(degree):
    terms = [("", 0, 0, 1)]
    for n in range(1, degree + 1):
        for letters in product("BC", repeat=n):
            nb, nc = letters.count("B"), letters.count("C")
            if nb + 3 * nc > degree:
                continue
            expansion = {"": 1}
            for letter in letters:
                factor = {"B": 1} if letter == "B" else C
                expansion = {w + v: x * y for w, x in expansion.items() for v, y in factor.items()}
            terms.extend((w, nb, nc, value) for w, value in expansion.items())
    return terms


@lru_cache(None)
def operations(degree, kick, fg):
    index = {word: i for i, word in enumerate(words(degree))}
    if kick and fg:
        raw = kick_terms(degree)
    else:
        raw = [(("B" if kick else "A") * n, n, 0, 1) for n in range(degree + 1)]
    groups = {}
    for suffix, b, c, sign in raw:
        if not suffix:
            continue
        src, dst, signs = groups.setdefault((b, c), ([], [], []))
        for prefix in words(degree - len(suffix)):
            src.append(index[prefix])
            dst.append(index[prefix + suffix])
            signs.append(sign)
    return [(b, c, np.array(src), np.array(dst), np.array(signs))
            for (b, c), (src, dst, signs) in groups.items()]


@lru_cache(None)
def projection(degree, fg):
    selected = [word for word in words(degree) if not fg or "BBBA" not in word]
    index = {word: i for i, word in enumerate(selected)}
    matrix = np.zeros((len(selected), len(words(degree))), dtype=int)
    for col, word in enumerate(words(degree)):
        for reduced, value in (normal(word) if fg else {word: 1}).items():
            matrix[index[reduced], col] = value
    return selected, matrix


def residual(scheme, degree, fg=False, scalar=None):
    """Coefficients of product minus exp(h(A+B)), with deg(C)=3.

    All normal words are compared. This tests the entire Lie defect via
    the enveloping algebra (PBW), including even degrees and mixed FG terms.
    """
    a, b, c = scheme
    size = len(words(degree))
    series = [scalar(1)] + [scalar(0)] * (size - 1) if scalar else np.eye(1, size, dtype=np.result_type(*a, *b, *c))[0]
    for i, drift in enumerate(a):
        stages = [(False, drift, 0)]
        if i < len(b):
            stages.append((True, b[i], c[i]))
        for kick, step, gradient in stages:
            updated = series.copy()
            for n, m, src, dst, signs in operations(degree, kick, fg):
                coefficient = step**n * gradient**m / factorial(n + m)
                if scalar:
                    for j, k, sign in zip(src.tolist(), dst.tolist(), signs.tolist()):
                        updated[k] += coefficient * sign * series[j]
                elif m:
                    np.add.at(updated, dst, coefficient * signs * series[src])
                else:
                    updated[dst] += coefficient * series[src]
            series = updated
    selected, matrix = projection(degree, fg)
    if scalar:
        diff = [value - scalar(1) / factorial(len(word)) for value, word in zip(series, words(degree))]
        return [sum(int(row[j]) * diff[j] for j in np.flatnonzero(row)) for row in matrix]
    return matrix @ (series - [1 / factorial(len(word)) for word in words(degree)])


def mirror(half, size, total):
    if size % 2:
        return [*half, total - 2 * sum(half), *reversed(half)]
    edge = [*half, total / 2 - sum(half)]
    return [*edge, *reversed(edge)]


def symmetric(x, n, fg=False, outer=True):
    na, nb = (n - 1) // 2, (n - 1) // 2
    if n % 2 == 0:
        na = n // 2
    one = 1 + 0 * x[0]
    a = mirror(x[:na], n + 1, one)
    b = mirror(x[na:na + nb], n, one)
    zero = 0 * one
    c_half = list(x[na + nb:]) if fg else []
    if fg and not outer:
        c_half.insert(0, zero)
    c = (c_half + c_half[:n // 2][::-1]) if fg else [zero] * n
    return a, b, c


def strang(x):
    b = mirror(x, 2 * len(x) + 1, 1 + 0 * x[0])
    return ([b[0] / 2] + [(l + r) / 2 for l, r in zip(b, b[1:])] + [b[-1] / 2],
            b, [0 * x[0]] * len(b))


def odd_defect(build, x, fg=False, scalar=None):
    return [v for w, v in zip(projection(5, fg)[0], residual(build(x), 5, fg, scalar))
            if len(w) in (3, 5)]


def leading(scheme, fg=False):
    return float(np.linalg.norm(residual(scheme, 7, fg)[-sum(len(w) == 7 for w in projection(7, fg)[0]):]))


def polish(build, seed, fg=False):
    """Use the full rectangular Jacobian, then check every coefficient."""
    with mp.workdps(215):
        x = mp.matrix([mp.mpf(str(v)) for v in seed])
        fun = lambda z: mp.matrix(odd_defect(build, list(z), fg, mp.mpf))
        for _ in range(12):
            r = fun(x)
            if mp.norm(r, mp.inf) < mp.mpf("1e-207"):
                return list(x)
            j = mp.matrix(len(r), len(x))
            h = mp.mpf("1e-100")
            for col in range(len(x)):
                xp, xm = x.copy(), x.copy()
                xp[col] += h
                xm[col] -= h
                derivative = (fun(xp) - fun(xm)) / (2 * h)
                for row, value in enumerate(derivative):
                    j[row, col] = value
            x += mp.lu_solve(j.T * j, -j.T * r)
        raise ValueError("Full order conditions did not refine to 200 digits")


def certify(scheme, order, fg=False):
    with flint.ctx.workprec(256):
        enclosed = [[flint.arb(mp.nstr(v, 205)) for v in row] for row in scheme]
        result = residual(enclosed, order, fg, flint.arb)
        by_degree = {}
        for degree in range(1, order + 1):
            values = [v.abs_upper() for w, v in zip(projection(order, fg)[0], result) if len(w) == degree]
            by_degree[str(degree)] = str(max(values).upper())
            assert all(v < flint.arb("1e-65") for v in values)
        return {"grade": "CERTIFIED_ARB_256B", "max_abs_upper_by_degree": by_degree,
                "max_abs_upper": str(max(v.abs_upper() for v in result).upper()),
                "weights_200_digits": [[mp.nstr(v, 201) for v in row] for row in scheme]}


def search_general(rng, yosh, o69):
    rows, candidates = {}, {}
    for n in (7, 8):
        build = lambda x: symmetric(x, n)
        # Split the central kick in two to embed 7 stages in the 8-stage family.
        seeds = []
        for a, b, _ in (strang(yosh), strang(o69)):
            a, b = list(map(float, a)), list(map(float, b))
            seeds.extend([a[:n // 2] + b[:(n - 1) // 2],
                          b[:n // 2] + a[:(n - 1) // 2]])
        seeds += [np.asarray(seeds[0]) + rng.normal(0, s, n - 1)
                  for s in (0.04, 0.2, 0.6) for _ in range(6)]
        fits = [least_squares(lambda x: odd_defect(build, x), seed, jac="cs",
                              max_nfev=130, gtol=1e-15) for seed in seeds]
        ordered = sorted(fits, key=lambda fit: (np.max(np.abs(fit.fun)) > 1e-11,
                                                leading(build(fit.x))))
        certified = []
        for fit in ordered:
            if np.max(np.abs(fit.fun)) > 1e-11:
                continue
            if any(np.linalg.norm(fit.x - old) < 1e-5 for old, _, _ in certified):
                continue
            try:
                refined = polish(build, fit.x)
                scheme = build(refined)
                cert = certify(scheme, 6)
            except (ValueError, ZeroDivisionError, AssertionError):
                continue
            certified.append((fit.x, scheme, cert))
        def effective(scheme):
            return len(scheme[1]) - sum(abs(v) < mp.mpf("1e-100") for v in scheme[1]) - sum(
                abs(v) < mp.mpf("1e-100") for v in scheme[0][1:-1])
        rows[str(n)] = {"starts": len(seeds), "best_float_residual": min(float(np.max(np.abs(f.fun))) for f in fits),
                        "certified_distinct": len(certified), "genuine_stage_candidates": sum(
                            effective(s) == n for _, s, _ in certified)}
        if certified:
            _, scheme, cert = min(certified, key=lambda row: (effective(row[1]) != n, leading(float_scheme(row[1]))))
            rows[str(n)].update(cert, degree7_norm=leading(float_scheme(scheme)),
                                effective_kick_stages=effective(scheme))
            candidates[f"general-{n}"] = float_scheme(scheme)
    return rows, candidates


def search_fg(rng):
    rows = []
    valid = []
    for n, outer in ((4, True), (5, False), (5, True)):
        build = lambda x: symmetric(x, n, True, outer)
        size = n - 1 + (n + 1) // 2 - (not outer)
        starts = [np.r_[rng.uniform(-0.65, 0.7, n - 1), rng.normal(0, 0.025, size - n + 1)]
                  for _ in range(22)]
        fits = [least_squares(lambda x: odd_defect(build, x, True), seed,
                              jac="cs", max_nfev=150, gtol=2e-15) for seed in starts]
        if n == 5 and not outer:
            # Omelyan, Mryglod & Folk, Phys. Rev. E 66, 026701, Eqs. 45 and 47.
            reference = [0, 1.079852426382431, .35995080879414365, -.14371472730265417,
                         -.14371472730265417 * .0971734385636685, -.567527837017021 * .06915436886520256]
            fits.append(least_squares(lambda x: odd_defect(build, x, True), reference, jac="cs"))
        matches = [f for f in fits if np.max(np.abs(f.fun)) < 1e-10]
        rows.append({"kick_stages": n, "outer_gradient": outer, "starts": len(fits),
                     "float_matches": len(matches),
                     "best_float_residual": min(float(np.max(np.abs(f.fun))) for f in fits)})
        for fit in sorted(matches, key=lambda f: leading(build(f.x), True))[:5]:
            if size == 7:
                # Choose six independent residuals locally, optimize the remaining
                # parameter, then pin it and check the full rectangular system.
                from scipy.linalg import qr
                _, _, cols = qr(fit.jac.T, pivoting=True)
                from scipy.optimize._numdiff import approx_derivative
                fun = lambda x: np.asarray(odd_defect(build, x, True))
                opt = minimize(lambda x: leading(build(x), True)**2, fit.x, method="SLSQP",
                               constraints=[{"type": "eq", "fun": lambda x: fun(x)[cols[:6]]}],
                               options={"maxiter": 60, "ftol": 1e-16})
                seed = opt.x if np.max(np.abs(fun(opt.x))) < 1e-10 else fit.x
                jac = approx_derivative(fun, seed, method="cs")
                _, _, pivots = qr(jac, pivoting=True)
                pin = int(pivots[-1])
                p = mp.mpf(str(seed[pin]))
                root_build = lambda x: build([*x[:pin], p, *x[pin:]])
                root_seed = np.delete(seed, pin)
            else:
                root_build, root_seed = build, fit.x
            try:
                scheme = root_build(polish(root_build, root_seed, True))
                cert = certify(scheme, 6, True)
            except (ValueError, ZeroDivisionError, AssertionError):
                continue
            norm = leading(float_scheme(scheme), True)
            cost = n + sum(c != 0 for c in scheme[2])
            valid.append((cost, norm, scheme, cert))
    cost, norm, scheme, cert = min(valid, key=lambda x: x[:2])
    return dict(cert, unit_force_plus_hvp_cost=cost, degree7_quotient_norm=norm, search=rows), float_scheme(scheme)


def float_scheme(scheme):
    return tuple([float(v) for v in row] for row in scheme)


def registered_seed(name):
    scheme = get_scheme(name)
    return scheme.a, scheme.b, (0,) * len(scheme.b)


def order4_equations(scheme, one):
    a, b, _ = scheme
    return (sum(weight * sum(a[:i + 1])**2 / 2 for i, weight in enumerate(b)) - one / 6,
            sum(weight * sum(b[:i])**2 / 2 for i, weight in enumerate(a)) - one / 6)


def polynomial_search(scheme, symbolic=None):
    maxcoeff = 10**24 if symbolic else 10**18
    maxsteps = 1000 if symbolic else 600
    if symbolic:
        formal, variables = symbolic
        basis = sp.groebner(order4_equations(formal, sp.S.One), *variables, domain=sp.QQ)
    entries = []
    for family, values in zip(("a", "b"), scheme[:2]):
        for index, value in enumerate(values[:(len(values) + 1) // 2]):
            entry = {"weight": f"{family}{index}"}
            for degree in range(1, 13):
                relation = mp.pslq([value**p for p in range(degree + 1)],
                                   tol=mp.mpf("1e-175"), maxcoeff=maxcoeff, maxsteps=maxsteps)
                if relation is None or relation[-1] == 0:
                    continue
                coeff = [int(v) * (1 if relation[-1] > 0 else -1) for v in relation]
                with flint.ctx.workprec(256):
                    ball = flint.arb(mp.nstr(value, 205))
                    arb_residual = flint.arb_poly(coeff)(ball)
                    # Bound for the decimal approximation, at the scale of the integer polynomial.
                    bound = str(arb_residual.abs_upper().upper())
                x = sp.Symbol("x")
                poly = sp.Poly.from_list(coeff[::-1], x, domain=sp.QQ)
                proved = False
                if symbolic and poly.is_irreducible:
                    w = formal[family == "b"][index]
                    proved = basis.reduce(poly.as_expr().subs(x, w).expand())[1] == 0
                entry.update(degree=degree, coefficients_ascending=coeff,
                             arb_abs_residual_upper=bound, exact_minimal_polynomial=bool(proved))
                break
            else:
                entry["result"] = "no relation detected through degree 12 within the PSLQ settings"
            entries.append(entry)
    return {"precision_digits": mp.mp.dps, "max_degree": 12, "maxcoeff_exclusive": maxcoeff,
            "maxsteps": maxsteps, "tolerance": "1e-175", "weights": entries}



def certified_strang_slice(pin_text, root, pslq):
    """Exact algebraic degree via multiplication matrices over the slice."""
    u, v, w = variables = sp.symbols("u v w")
    pin = sp.Rational(pin_text)
    formal = strang([u, v, w, pin])
    b = formal[1]
    # In a symmetric Strang composition the cubic and intrinsic quintic
    # logarithm terms scale with these odd powers. Inserting the cubic
    # term into the drift yields the second moment of each stage interval.
    # Its within-stage w**5/12 correction drops out by the quintic condition.
    equations = [
        sum(t**3 for t in b),
        sum(t**5 for t in b),
        sum(t**3 * (sum(b[:i]) + t/2 - sp.Rational(1, 2))**2 for i, t in enumerate(b)),
    ]
    polynomials = [sp.Poly(f, *variables, domain=sp.QQ) for f in equations]

    def interval_value(poly, at):
        return sum(flint.arb(str(c)) * np.prod([x**n for x, n in zip(at, powers)])
                   for powers, c in poly.terms())

    with flint.ctx.workprec(256):
        center = [flint.arb(mp.nstr(x, 205)).mid() for x in root]
        radius = flint.arb("1e-68")
        offsets = flint.arb_mat([[flint.arb(0, radius)] for _ in variables])
        box = [x + offsets[i, 0] for i, x in enumerate(center)]
        jacobian = [[p.diff(x) for x in variables] for p in polynomials]
        at_center = flint.arb_mat([[interval_value(d, center) for d in row] for row in jacobian])
        over_box = flint.arb_mat([[interval_value(d, box) for d in row] for row in jacobian])
        inverse = at_center.inv().mid()
        contraction = flint.arb_mat(np.eye(3, dtype=int).tolist()) - inverse * over_box
        image = contraction * offsets - inverse * flint.arb_mat([[interval_value(p, center)] for p in polynomials])
        assert all(image[i, 0].abs_upper() < radius for i in range(3))
        assert all(sum(contraction[i, j].abs_upper() for j in range(3)) < 1 for i in range(3))
        root_box = {"radius": str(radius), "max_image_offset": str(max(image[i, 0].abs_upper() for i in range(3)))}

    basis = sp.groebner(equations, *variables, domain=sp.QQ, order="grevlex")
    assert basis.is_zero_dimensional
    leading_terms = [p.LM(order=basis.order).exponents for p in basis.polys]
    standard = [(0, 0, 0)]
    for powers in standard:
        for i in range(3):
            monomial = tuple(n + (j == i) for j, n in enumerate(powers))
            if monomial not in standard and not any(all(n >= k for n, k in zip(monomial, lead))
                                                   for lead in leading_terms):
                standard.append(monomial)

    def multiplication_matrix(variable):
        matrix = [[sp.S.Zero for _ in standard] for _ in standard]
        for col, powers in enumerate(standard):
            term = variable * sp.prod(x**n for x, n in zip(variables, powers))
            remainder = sp.Poly(basis.reduce(term)[1], *variables)
            for rows, coefficient in remainder.terms():
                matrix[standard.index(rows)][col] = coefficient
        return matrix

    matrices = [multiplication_matrix(x) for x in variables]
    size = len(standard)
    for entry in pslq["weights"]:
        if entry.get("exact_minimal_polynomial"):
            continue
        name = entry["weight"]
        x = formal[name[0] == "b"][int(name[1:])]
        coeffs = [x.expand().coeff(t) for t in variables]
        constant = x.subs(dict.fromkeys(variables, 0))
        matrix = [[sum(c * m[i][j] for c, m in zip(coeffs, matrices)) + (constant if i == j else 0)
                   for j in range(size)] for i in range(size)]
        possible = set(range(1, size + 1))
        modular = {}
        for p in list(sp.primerange(101, 400)):
            if any(c.q % p == 0 for row in matrix for c in row):
                continue
            reduced = flint.nmod_mat([[int(c.p) * pow(int(c.q), -1, p) % p for c in row]
                                      for row in matrix], p)
            factors = [f.degree() for f, multiplicity in reduced.charpoly().factor()[1]
                       for _ in range(multiplicity)]
            sums = {0}
            for degree in factors:
                sums |= {d + degree for d in sums}
            if not possible <= sums:
                modular[str(p)] = factors
                possible &= sums
            if min(possible) > 12:
                break
        # A rational factor of a monic p-integral polynomial is p-integral.
        # Thus its degree must be a subset sum of each modular factorization.
        entry["proved_degree_lower_bound"] = min(possible)
        entry["modular_factor_degrees"] = modular
        if possible == {size}:
            entry["proved_degree"] = size
    return {"exact_slice_root_enclosure": root_box, "quotient_dimension": size}

def close_registered():
    rows, schemes = {}, {}
    for n, pins in ((5, ("9/32", "-26/203")), (6, ("2/25", "33/167", "-22/201"))):
        name = f"EML-{n}S"
        _, b0, _ = registered_seed(name)
        symbols = sp.symbols("u v")
        formal = symmetric([*map(sp.Rational, pins), *symbols], n)
        build = lambda x: symmetric([*(mp.mpf(p) for p in pins), *x], n)
        root = mp.findroot(lambda u, v: order4_equations(build([u, v]), mp.mpf(1)),
                           tuple(map(mp.mpf, b0[:2])), tol=mp.mpf("1e-210"))
        scheme = build(list(root))
        rows[name] = dict(certify(scheme, 4), pslq=polynomial_search(scheme, (formal, symbols)))
        schemes[name] = float_scheme(scheme)

    name = "EML-O6-9S"
    seed = registered_seed(name)[1][:4]
    # Sixth-order Strang compositions satisfy three independent conditions.
    # The registry identifies a point on a family to float precision. This
    # exact decimal slice fixes the remaining degree of freedom.
    pin_text = str(seed[-1])
    pin = mp.mpf(pin_text)
    build = lambda x: strang([*x, pin])
    root = polish(build, seed[:3])
    scheme = build(root)
    pslq = polynomial_search(scheme)
    pinned = next(row for row in pslq["weights"] if row["weight"] == "b3")
    if pinned.get("degree") == 1:
        r = sp.Rational(pin_text)
        assert pinned["coefficients_ascending"] == [-r.p, r.q]
        pinned["exact_minimal_polynomial"] = True
    print("Checking the exact algebraic degree of the nine-stage slice.", flush=True)
    algebraic_slice = certified_strang_slice(pin_text, root, pslq)
    rows[name] = dict(certify(scheme, 6), pinned_b3=pin_text, pslq=pslq, algebraic_slice=algebraic_slice,
                      degree7_norm=leading(float_scheme(scheme)))
    schemes[name] = float_scheme(scheme)
    return rows, schemes, [*root, pin]


def classical_benchmarks(schemes):
    from math import lcm

    def kepler(q):
        return -1 / np.linalg.norm(q)

    def kepler_grad(q):
        return q / np.linalg.norm(q)**3

    def kepler_fg(q, g):
        r = np.linalg.norm(q)
        return 2 * (g / r**3 - 3 * q * np.dot(q, g) / r**5)

    def anharmonic(q):
        r2 = np.dot(q, q)
        return (np.dot(k * q, q) + 0.5 * r2**2) / 2

    def anharmonic_grad(q):
        return (k + np.dot(q, q)) * q

    def anharmonic_fg(q, g):
        return 2 * ((k + np.dot(q, q)) * g + 2 * q * np.dot(q, g))

    def evolve(n, scheme, system):
        q, p, duration, potential, grad, fg, exact = system
        a, b, c = scheme
        q, p = q.copy(), p.copy()
        h = duration / n
        e0 = np.dot(p, p) / 2 + potential(q)
        max_energy = 0.
        force_calls = hvp_calls = 0
        endpoint = None
        for _ in range(n):
            for i, (ai, bi, ci) in enumerate(zip(a, b, c)):
                q = q + (h * ai) * p
                if bi == 0 and ci == 0:
                    continue
                if i == 0 and ai == 0 and endpoint is not None:
                    g = endpoint
                else:
                    g = grad(q)
                    force_calls += 1
                p = p - (h * bi) * g
                if ci:
                    p = p + (h**3 * ci) * fg(q, g)
                    hvp_calls += 1
                if i == len(b) - 1:
                    endpoint = g
            q = q + (h * a[-1]) * p
            max_energy = max(max_energy, abs(np.dot(p, p) / 2 + potential(q) - e0))
        return dict(steps=n, dt=h, force_calls=force_calls, hvp_calls=hvp_calls,
                    final_phase_error=float(np.linalg.norm(np.r_[q, p] - exact)),
                    max_abs_energy_error=float(max_energy))

    def cost(scheme):
        a, b, c = scheme
        return sum(bi != 0 or ci != 0 for bi, ci in zip(b, c)) + sum(ci != 0 for ci in c) - (a[0] == a[-1] == 0)

    e = 0.6
    q, p = np.array([1-e, 0., 0.]), np.array([0., np.sqrt((1+e)/(1-e)), 0.])
    k = np.array([0.8, 1.1, 1.9])
    qa, pa = np.array([0.8, -0.4, 0.5]), np.array([0.3, 0.2, -0.1])
    duration = 4.
    reference = solve_ivp(lambda _, z: np.r_[z[3:], -anharmonic_grad(z[:3])],
                          (0, duration), np.r_[qa, pa], method="DOP853", rtol=2.3e-14, atol=1e-15)
    assert reference.success
    systems = {
        "kepler_e0.6": (q, p, 2 * np.pi, kepler, kepler_grad, kepler_fg, np.r_[q, p]),
        "anharmonic_3d": (qa, pa, duration, anharmonic, anharmonic_grad, anharmonic_fg, reference.y[:, -1]),
    }
    unit_budget = lcm(*map(cost, schemes.values()))
    output = {}
    for name, system in systems.items():
        methods = {}
        for key, scheme in schemes.items():
            equal = evolve(unit_budget // cost(scheme), scheme, system)
            assert equal["force_calls"] + equal["hvp_calls"] == unit_budget + (scheme[0][0] == scheme[0][-1] == 0)
            sizes = (48, 96, 192, 384) if name.startswith("kepler") else (12, 24, 48, 96)
            refinement = [evolve(n, scheme, system) for n in sizes]
            slopes = [float(np.log2(x["final_phase_error"] / y["final_phase_error"]))
                      for x, y in zip(refinement, refinement[1:])]
            methods[key] = {"equal_cost": equal, "refinement": refinement, "phase_error_slopes": slopes}
        output[name] = {"unit_budget_excluding_initial_endpoint_force": unit_budget, "methods": methods}
    return output


def quantum_benchmark(schemes):
    a, b = _tfim_blocks()
    output = {}
    for t in (0.25, 0.125):
        exact = expm(-1j * t * (a + b))
        rows = {}
        for name, (aa, bb, _) in schemes.items():
            unitary = np.eye(len(a), dtype=complex)
            for drift, kick in zip(aa, bb):
                unitary = unitary @ expm(-1j * t * drift * a) @ expm(-1j * t * kick * b)
            unitary = unitary @ expm(-1j * t * aa[-1] * a)
            rows[name] = {"normalized_frobenius": float(np.linalg.norm(unitary - exact) / np.sqrt(len(a))),
                          "spectral": float(np.linalg.norm(unitary - exact, 2))}
        output[str(t)] = rows
    return output


def main():
    mp.mp.dps = 215
    rng = np.random.default_rng(26)
    registry, baselines, o69 = close_registered()
    yosh = polish(strang, registered_seed("YOSHIDA-6")[1][:3])
    yosh_scheme = strang(yosh)
    print("Refined registered schemes and ran PSLQ.", flush=True)
    fg, fg_scheme = search_fg(rng)
    print("Force-gradient Arb bound:", fg["max_abs_upper"], flush=True)
    general, candidates = search_general(rng, yosh, o69)
    print("Completed seven- and eight-stage searches.", flush=True)
    baselines["YOSHIDA-6"] = float_scheme(yosh_scheme)
    classical = {key: baselines[key] for key in ("EML-5S", "YOSHIDA-6", "EML-O6-9S")}
    classical.update({"EML-FG6": fg_scheme, "PEFRL": registered_seed("PEFRL"),
                      "Chin-FG-4A": ([0., .5, .5, 0.], [1/6, 2/3, 1/6], [0., 1/72, 0.])})
    output = {
        "scope": "RKN uses quadratic kinetic energy and constant inverse mass. General splitting has no quotient.",
        "evidence": {"arb": "bounds at stored decimal coefficients, not existence proofs",
                     "search_and_benchmarks": "OPTIMIZED_EMPIRICAL_FLOAT and finite numerical experiments",
                     "pslq": "failed bounded searches give no unconditional algebraic degree lower bound",
                     "comparison": "degree-7 coefficient Euclidean norm; in the FG quotient use BBBA normal form"},
        "force_gradient": fg,
        "general": general,
        "yoshida6": dict(certify(yosh_scheme, 6), degree7_norm=leading(baselines["YOSHIDA-6"])),
        "registered_closure": registry,
        "classical_benchmarks": classical_benchmarks(classical),
        "tfim_8q_2x4": quantum_benchmark({**candidates, **{key: baselines[key] for key in ("YOSHIDA-6", "EML-O6-9S")}}),
    }
    target = HERE.with_name("exp26_integrator_frontier_summary.json")
    target.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")
    print(f"Wrote {target.name}.", flush=True)


if __name__ == "__main__":
    main()
