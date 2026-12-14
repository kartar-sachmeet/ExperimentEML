"""Nuisance-eliminating syzygy synthesizer for calibration-free sensor front-ends.

Given M forward equations y_m(theta, nu) the miner looks for observables
S(y) = sum_m c_m log y_m (equivalently prod_m y_m**c_m) with dS/dnu_j == 0
identically, for every nuisance nu_j. The search has two independent arms:

* exact: every entry of the log-derivative matrix d log y_m / d nu_j is split
  into distinct symbolic basis functions with rational coefficients; the
  constant nullspace of that rational coefficient matrix is computed with
  ``sympy.Matrix.nullspace`` (sound: every vector found cancels term by term).
* numeric: the same matrix is sampled at random points of the physical box and
  its singular values are reported; the singular-value gap must give the same
  nullity, and a brute-force integer-exponent lattice scan must find only
  monomials inside the exact nullspace.

Each syzygy is then (1) re-verified with ``sympy.simplify``, (2) checked in
256-bit Arb ball arithmetic (point balls and sub-box enclosures),
(3) rebuilt as an EML tree and evaluated by the native ``DagArenaN`` engine,
and (4) emitted as an ANSI C99 kernel with domain and pole guards.

Grades follow ../../TRUST_BOUNDARY.md: symbolic zero is a CAS result (sympy,
not kernel-checked); Arb results are rigorous only on the enclosures computed.
"""
from __future__ import annotations

import itertools
import math
import random
import sys
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

import flint
import numpy as np
import sympy as sp

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
flint.ctx.prec = 256

U64 = 2.0 ** -53          # unit roundoff, binary64
U32 = 2.0 ** -24          # unit roundoff, binary32
M_SUN_S = 4.925490947641267e-06   # G M_sun / c^3 in seconds

EML_SYZ_OK, EML_SYZ_ERR_DOMAIN, EML_SYZ_ERR_POLE, EML_SYZ_ERR_RANGE, EML_SYZ_WARN_LOW_SNR = 0, 1, 2, 4, 8


# --------------------------------------------------------------------------- models
@dataclass
class SensorModel:
    name: str
    channels: list            # channel names, order = y index
    forward: list             # sympy expressions y_m(theta, nu, protocol)
    target: sp.Symbol         # physical state to recover
    nuisance: list            # unknown nuisance symbols
    box: dict                 # symbol -> (lo, hi) as Fractions, for target and nuisances
    protocol: dict = field(default_factory=dict)   # symbol -> Rational, known acquisition constants
    kernel: str = "log"       # "log": target linear in S; "product": target = K * prod y^c
    preferred: list = field(default_factory=list)  # optional basis to express, must lie in the nullspace
    notes: str = ""

    def numeric_forward(self):
        sub = {k: v for k, v in self.protocol.items()}
        exprs = [sp.sympify(f).subs(sub) for f in self.forward]
        syms = [self.target] + list(self.nuisance)
        return sp.lambdify(syms, exprs, "numpy"), syms


def _F(x):
    return Fraction(x).limit_denominator(10 ** 12) if isinstance(x, float) else Fraction(x)


def mri_model():
    """Two-scan, two-echo spin-echo protocol at low field.

    Scan a (gain G_a) records echoes at TE_a (one refocusing pulse) and 2TE_a
    (two); scan b (gain G_b, drifted) records TE_b and 2TE_b. The excitation
    contributes sin(pi b/2) and each refocusing pulse contributes the refocused
    fraction sin^2(pi b/2), where b is the B1 flip-angle scale. This
    first-order model ignores stimulated-echo (EPG) pathways.
    """
    R2, Ga, Gb, rho, b = sp.symbols("R2 G_a G_b rho b", positive=True)
    TEa, TEb = sp.symbols("TE_a TE_b", positive=True)
    s = sp.sin(sp.pi * b / 2)
    fwd = [Ga * rho * s ** 3 * sp.exp(-TEa * R2),
           Ga * rho * s ** 5 * sp.exp(-2 * TEa * R2),
           Gb * rho * s ** 3 * sp.exp(-TEb * R2),
           Gb * rho * s ** 5 * sp.exp(-2 * TEb * R2)]
    box = {R2: (_F(5), _F(25)), Ga: (_F("0.5"), _F("1.5")), Gb: (_F("0.5"), _F("1.5")),
           rho: (_F("0.6"), _F(1)), b: (_F("0.75"), _F("1.25"))}
    return SensorModel("mri_multiecho_r2", ["A1(TE_a,p=1)", "A2(2TE_a,p=2)", "B1(TE_b,p=1)", "B2(2TE_b,p=2)"],
                       fwd, R2, [Ga, Gb, rho, b], box,
                       protocol={TEa: sp.Rational(1, 50), TEb: sp.Rational(3, 50)}, kernel="log",
                       notes="R2 in 1/s, TE in s; G_a != G_b models inter-scan receiver gain drift")


def ndt_model():
    """Through-transmission harmonic ultrasound with a shared couplant layer.

    y1 fundamental at f_a, y2 its cumulative second harmonic (linear-in-f
    attenuation makes the two-wave attenuation term exactly x*exp(-2 a1 x)),
    y3 time of flight x/c, y4 fundamental at f_b = 2 f_a. Nuisances: couplant
    transmission gamma (both faces), sound speed c and attenuation slope
    alpha0 (both temperature dependent). Target: nonlinearity parameter beta.
    """
    beta, gamma, c, a0 = sp.symbols("beta gamma c alpha0", positive=True)
    fa = sp.Integer(5)                 # MHz
    fb = 2 * fa                        # harmonic-matched second frequency
    x = sp.Rational(1, 50)             # 20 mm path
    A0 = sp.Rational(1, 10 ** 8)       # 10 nm drive displacement at f_a
    A0b = sp.Rational(1, 10 ** 8)
    k = 2 * sp.pi * fa * 10 ** 6 / c
    fwd = [gamma ** 2 * A0 * sp.exp(-a0 * fa * x),
           gamma ** 3 * beta / 8 * k ** 2 * x * A0 ** 2 * sp.exp(-2 * a0 * fa * x),
           x / c,
           gamma ** 2 * A0b * sp.exp(-a0 * fb * x)]
    box = {beta: (_F(3), _F(12)), gamma: (_F("0.3"), _F("0.7")),
           c: (_F(5700), _F(5950)), a0: (_F("0.2"), _F(2))}
    return SensorModel("ndt_harmonic_beta", ["A(f_a)", "A(2f_a harmonic)", "TOF", "A(f_b=2f_a)"],
                       fwd, beta, [gamma, c, a0], box, kernel="product",
                       notes="f_a=5 MHz, x=20 mm, A0=10 nm; alpha0 in Np/(m MHz); c in m/s")


# Berti, Cardoso & Will (2006) fits: M*omega = f1 + f2 (1-j)^f3, Q = q1 + q2 (1-j)^q3.
BERTI = {"220": dict(f=("1.5251", "-1.1568", "0.1292"), q=("0.7000", "1.4187", "-0.4990")),
         "330": dict(f=("1.8956", "-1.3043", "0.1818"), q=("0.9000", "2.3430", "-0.4810"))}


def berti(mode, chi, kind):
    a, b_, c = (sp.Rational(v) for v in BERTI[mode][kind])
    return a + b_ * (1 - chi) ** c


def gw_model():
    """Ringdown observables (omega_220, 1/tau_220, omega_330, amplitude).

    Frequencies scale as 1/M_z, the amplitude as M_z/D_L. Kerr QNMs come from
    the Berti-Cardoso-Will fits (accurate to a few percent, not exact tables).
    """
    chi, Mz, DL = sp.symbols("chi M_z D_L", positive=True)
    w220 = berti("220", chi, "f") / Mz
    fwd = [w220, w220 / (2 * berti("220", chi, "q")), berti("330", chi, "f") / Mz, sp.Rational(3, 10) * Mz / DL]
    box = {chi: (_F("0.1"), _F("0.9")), Mz: (_F(20 * M_SUN_S), _F(200 * M_SUN_S)), DL: (_F(100), _F(5000))}
    return SensorModel("gw_ringdown_kerr", ["omega_220", "1/tau_220", "omega_330", "amplitude"],
                       fwd, chi, [Mz, DL], box, kernel="product",
                       preferred=[[-1, 1, 0, 0], [-1, 0, 1, 0]],
                       notes="M_z in seconds (G M/c^3), D_L in Mpc")


MODELS = {"mri": mri_model, "ndt": ndt_model, "gw": gw_model}


# --------------------------------------------------------------------------- exact mining
def log_channels(model):
    return [sp.expand_log(sp.log(y), force=True) for y in model.forward]


def coefficient_matrix(model):
    """Rows indexed by (nuisance, basis function), columns by channel."""
    ell = log_channels(model)
    rows, labels = [], []
    for nu in model.nuisance:
        table = {}
        for m, l in enumerate(ell):
            for key, coef in sp.expand(sp.diff(l, nu)).as_coefficients_dict().items():
                if not coef.is_Rational:
                    raise ValueError(f"non-rational coefficient {coef} in {model.name}")
                table.setdefault(key, [sp.Integer(0)] * len(ell))[m] += coef
        for key, row in sorted(table.items(), key=lambda kv: str(kv[0])):
            rows.append(row)
            labels.append(f"d/d{nu} : {key}")
    return sp.Matrix(rows), labels


def _primitive(vec):
    den = sp.ilcm(*[sp.Rational(v).q for v in vec])
    ints = [int(sp.Rational(v) * den) for v in vec]
    g = math.gcd(*[abs(i) for i in ints if i]) or 1
    return [sp.Rational(i, g) for i in ints]


def exact_nullspace(model):
    A, labels = coefficient_matrix(model)
    basis = A.nullspace()
    if basis:
        R = sp.Matrix.hstack(*basis).T.rref()[0]          # canonical reduced basis
        basis = [_primitive(list(R.row(i))) for i in range(R.rows) if any(R.row(i))]
    return A, labels, basis


def _sample(model, n, rng):
    return {s: np.array([rng.uniform(float(lo), float(hi)) for _ in range(n)])
            for s, (lo, hi) in model.box.items()}


def numeric_log_jacobian(model, n_points=48, seed=7):
    """J[p, j, m] = d log y_m / d nu_j at random box points."""
    rng = random.Random(seed)
    pts = _sample(model, n_points, rng)
    ell = [l.subs(model.protocol) for l in log_channels(model)]
    syms = [model.target] + list(model.nuisance)
    J = np.zeros((n_points, len(model.nuisance), len(ell)))
    for j, nu in enumerate(model.nuisance):
        for m, l in enumerate(ell):
            f = sp.lambdify(syms, sp.diff(l, nu), "numpy")
            J[:, j, m] = np.broadcast_to(np.asarray(f(*[pts[s] for s in syms]), float), (n_points,))
    return J


def svd_gap(J, nullity_exact):
    flat = J.reshape(-1, J.shape[2])
    flat = flat / np.maximum(np.linalg.norm(flat, axis=1, keepdims=True), 1e-300)
    sv = np.linalg.svd(flat, compute_uv=False)
    sv = sv / sv[0]
    rank = int(np.sum(sv > 1e-10))
    gap = float(sv[rank - 1] / max(sv[rank], 1e-300)) if rank < len(sv) else float("inf")
    return dict(singular_values=[float(v) for v in sv], numeric_rank=rank,
                numeric_nullity=len(sv) - rank, exact_nullity=nullity_exact,
                gap_ratio=gap, agrees=(len(sv) - rank) == nullity_exact)


def lattice_scan(model, J, A, emax=4):
    """Brute-force integer exponent vectors e in [-emax, emax]^M with e.J == 0."""
    M = J.shape[2]
    E = np.array(list(itertools.product(range(-emax, emax + 1), repeat=M)), float)
    E = E[np.any(E != 0, axis=1)]
    res = np.einsum("vm,pjm->vpj", E, J)
    scale = np.einsum("vm,pjm->vpj", np.abs(E), np.abs(J)) + 1e-300
    ok = np.all(np.abs(res) <= 1e-9 * scale, axis=(1, 2))
    hits = E[ok].astype(int)
    in_null = all(all(v == 0 for v in A * sp.Matrix([int(x) for x in h])) for h in hits)
    l1 = sorted(hits.tolist(), key=lambda h: (sum(map(abs, h)), h))
    return dict(exponent_box=[-emax, emax], candidates=int(len(E)), invariant_monomials=int(len(hits)),
                all_inside_exact_nullspace=bool(in_null), smallest=l1[:4])


# --------------------------------------------------------------------------- verification
def syzygy_expr(model, coeffs, protocol=True):
    S = sum(sp.Rational(c) * sp.log(y) for c, y in zip(coeffs, model.forward))
    return S.subs(model.protocol) if protocol else S


def symbolic_zero(model, coeffs):
    """dS/dnu_j simplified, for every nuisance (CAS check, sympy)."""
    S = syzygy_expr(model, coeffs, protocol=False)
    out = {}
    for nu in model.nuisance:
        d = sp.simplify(sp.expand_log(sp.diff(S, nu), force=True))
        out[str(nu)] = (d == 0)
    dtheta = sp.simplify(sp.expand_log(sp.diff(S, model.target), force=True))
    return out, dtheta


def arb_eval(expr, env):
    """Evaluate a sympy expression in flint.arb ball arithmetic."""
    if expr.is_Symbol:
        return env[expr]
    if expr.is_Integer:
        return flint.arb(int(expr))
    if expr.is_Rational:
        return flint.arb(int(expr.p)) / int(expr.q)
    if expr == sp.pi:
        return flint.arb.pi()
    if expr == sp.E:
        return flint.arb(1).exp()
    if expr.is_Add:
        out = flint.arb(0)
        for a in expr.args:
            out = out + arb_eval(a, env)
        return out
    if expr.is_Mul:
        out = flint.arb(1)
        for a in expr.args:
            out = out * arb_eval(a, env)
        return out
    if expr.is_Pow:
        base, e = expr.args
        bv = arb_eval(base, env)
        if e.is_Integer:
            return bv ** int(e)
        return (arb_eval(e, env) * bv.log()).exp()
    fn = {sp.exp: "exp", sp.log: "log", sp.sin: "sin", sp.cos: "cos", sp.tan: "tan", sp.cot: "cot"}
    for f, name in fn.items():
        if isinstance(expr, f):
            return getattr(arb_eval(expr.args[0], env), name)()
    raise TypeError(f"arb_eval: unsupported node {expr.func}")


def _ball(lo, hi):
    lo, hi = Fraction(lo), Fraction(hi)
    mid, rad = (lo + hi) / 2, (hi - lo) / 2
    return flint.arb(int(mid.numerator)) / int(mid.denominator) + flint.arb(0, float(rad) * (1 + 1e-15))


def _exact(fr):
    fr = Fraction(fr)
    return flint.arb(int(fr.numerator)) / int(fr.denominator)


def box_enclosures(fn, syms, box, max_cells=4096):
    """Adaptive bisection: split the cell (widest relative extent) until fn's ball is finite."""
    queue = [tuple(box[s_] for s_ in syms)]
    done = []
    while queue:
        cell = queue.pop()
        v = fn({s_: _ball(lo, hi) for s_, (lo, hi) in zip(syms, cell)})
        finite = math.isfinite(float(v.rad())) and math.isfinite(float(v.mid()))
        if finite or len(done) + len(queue) + 2 > max_cells:
            done.append((cell, v, finite))
            continue
        k = max(range(len(cell)), key=lambda i: (cell[i][1] - cell[i][0]) / max(abs(cell[i][0] + cell[i][1]), Fraction(1, 10 ** 30)))
        lo, hi = cell[k]
        mid = (lo + hi) / 2
        for part in ((lo, mid), (mid, hi)):
            queue.append(cell[:k] + (part,) + cell[k + 1:])
    return done


def arb_certify(model, coeffs, n_points=64, max_cells=4096, seed=11):
    """256-bit Arb checks that do not rely on sympy cancelling y'/y.

    * derivative: dS/dnu_j = sum_m c_m (dy_m/dnu_j) / y_m with numerator and
      denominator evaluated as separate Arb balls (point balls and sub-boxes);
    * finite drift: S(theta, nu) - S(theta, nu') for random nuisance pairs,
      with S = sum_m c_m log y_m evaluated from the Arb channel values.
    """
    syms = [model.target] + list(model.nuisance)
    ys = [sp.sympify(f).subs(model.protocol) for f in model.forward]
    cs = [sp.Rational(c) for c in coeffs]
    rng = random.Random(seed)

    def rand_point():
        env = {}
        for s_ in syms:
            lo, hi = model.box[s_]
            env[s_] = _exact(lo + (hi - lo) * Fraction(rng.randrange(1, 10 ** 6), 10 ** 6))
        return env

    def S_at(env):
        tot = flint.arb(0)
        for c, y in zip(cs, ys):
            if c != 0:
                tot = tot + arb_eval(c, {}) * arb_eval(y, env).log()
        return tot

    report = {}
    for nu in model.nuisance:
        dys = [sp.diff(y, nu) for y in ys]

        def D(env):
            tot = flint.arb(0)
            for c, y, dy in zip(cs, ys, dys):
                if c != 0:
                    tot = tot + arb_eval(c, {}) * arb_eval(dy, env) / arb_eval(y, env)
            return tot
        worst_point, all_contain = 0.0, True
        for _ in range(n_points):
            v = D(rand_point())
            all_contain &= bool(v.contains(0))
            worst_point = max(worst_point, float(abs(v).upper()))
        cells = box_enclosures(D, syms, model.box, max_cells)
        report[str(nu)] = dict(point_balls=n_points, point_all_contain_zero=all_contain,
                               point_max_abs_enclosure=worst_point,
                               point_certified=all_contain and worst_point < 1e-60,
                               sub_boxes=len(cells), box_all_finite=all(f for _, _, f in cells),
                               box_all_contain_zero=all(bool(v.contains(0)) for _, v, _ in cells),
                               box_max_radius=max(float(v.rad()) for _, v, _ in cells),
                               box_note="necessary condition only: ball enclosures over cells cannot prove identical zero")
    worst_drift, drift_ok = 0.0, True
    for _ in range(n_points):
        e1 = rand_point()
        e2 = rand_point()
        e2[model.target] = e1[model.target]
        v = S_at(e1) - S_at(e2)
        drift_ok &= bool(v.contains(0))
        worst_drift = max(worst_drift, float(abs(v).upper()))
    report["finite_drift"] = dict(pairs=n_points, all_contain_zero=drift_ok, max_abs_enclosure=worst_drift,
                                  certified=drift_ok and worst_drift < 1e-60)
    return report


def collected_cancellation(A, coeffs):
    """Exact rational check A c == 0: each basis function's coefficient cancels."""
    return all(v == 0 for v in A * sp.Matrix(coeffs))


# --------------------------------------------------------------------------- DagArenaN
def dagn_crosscheck(model, coeffs, n_frames=256, seed=5):
    """Evaluate N*S = sum n_m log y_m as an EML tree on the native DagArenaN engine."""
    try:
        if str(REPO) not in sys.path:
            sys.path.insert(0, str(REPO))
        from eml.tree_n import VarN, add_n, eval_dagn_batch, log_n, neg_n, sub_n
    except Exception as exc:  # pragma: no cover - depends on local build
        return dict(available=False, reason=repr(exc))
    scale = int(sp.ilcm(*[sp.Rational(c).q for c in coeffs]))
    ints = [int(sp.Rational(c) * scale) for c in coeffs]
    tree = None
    for m, n in enumerate(ints):
        for _ in range(abs(n)):
            leaf = log_n(VarN(m))
            if tree is None:
                tree = leaf if n > 0 else neg_n(leaf)
            else:
                tree = add_n(tree, leaf) if n > 0 else sub_n(tree, leaf)
    f, syms = model.numeric_forward()
    rng = np.random.default_rng(seed)
    pts = {s: rng.uniform(float(model.box[s][0]), float(model.box[s][1]), n_frames) for s in syms}
    # hold the target fixed in blocks of 16 frames while nuisances vary
    pts[model.target] = np.repeat(pts[model.target][: n_frames // 16], 16)
    Y = np.column_stack([np.broadcast_to(np.asarray(v, float), (n_frames,)) for v in f(*[pts[s] for s in syms])])
    try:
        out = np.asarray(eval_dagn_batch([tree], Y))[:, 0]
    except Exception as exc:  # pragma: no cover
        return dict(available=False, reason=repr(exc))
    direct = sum(n * np.log(Y[:, m]) for m, n in enumerate(ints))
    dev = float(np.max(np.abs(out.real - direct) / np.maximum(1.0, np.abs(direct))))
    blocks = out.real.reshape(-1, 16)
    spread = float(np.max(np.ptp(blocks, axis=1) / np.maximum(1.0, np.abs(blocks).mean(axis=1))))
    return dict(available=True, scale=scale, integer_coeffs=ints, tree_bytes=len(_serialize(tree)),
                frames=n_frames, max_rel_dev_vs_numpy=dev, max_imag=float(np.max(np.abs(out.imag))),
                max_rel_spread_under_nuisance_drift=spread)


def _serialize(tree):
    from eml.tree_n import serialize_tree_n
    return serialize_tree_n(tree)


# --------------------------------------------------------------------------- mining driver
def _orient(model, basis):
    """Choose a normalization so the syzygy reads naturally."""
    if len(basis) != 1:
        return basis
    c = basis[0]
    S = syzygy_expr(model, c, protocol=False)
    if model.kernel == "product":
        k = sp.simplify(sp.diff(S, model.target) * model.target)
        if k.is_number and k != 0:
            return [[sp.Rational(v) / k for v in c]]
    d = sp.diff(S, model.target).subs(model.protocol)
    mid = {s: sp.Rational((lo + hi) / 2) for s, (lo, hi) in model.box.items()}
    val = float(d.subs(mid))
    if val < 0:
        c = [-v for v in c]
    return [c]


def _target_sensitivity_bounds(model, coeffs, n_points=32, seed=13):
    """Evaluate |dS/dtarget| over the physical box to reject constant/vanishing syzygies."""
    S = syzygy_expr(model, coeffs, protocol=True)
    dtheta = sp.simplify(sp.expand_log(sp.diff(S, model.target), force=True))
    if dtheta == 0:
        return 0.0, 0.0
    syms = [model.target] + list(model.nuisance)
    fn = sp.lambdify(syms, dtheta, "numpy")
    rng = random.Random(seed)
    pts = _sample(model, n_points, rng)
    # Include box midpoint explicitly
    for s, (lo, hi) in model.box.items():
        pts[s] = np.append(pts[s], float((lo + hi) / 2))
    vals = np.abs(np.broadcast_to(np.asarray(fn(*[pts[s] for s in syms]), float), (n_points + 1,)))
    return float(np.min(vals)), float(np.max(vals))


def pretty_product(model, coeffs):
    num, den = [], []
    for name, c in zip(model.channels, coeffs):
        c = sp.Rational(c)
        if c == 0:
            continue
        p = abs(c)
        term = name if p == 1 else f"{name}^{p}"
        (num if c > 0 else den).append(term)
    return f"({' * '.join(num) or '1'}) / ({' * '.join(den) or '1'})"


def mine_model(model, sensitivity_eps=1e-12):
    A, labels, basis = exact_nullspace(model)
    J = numeric_log_jacobian(model)
    gap = svd_gap(J, len(basis))
    lattice = lattice_scan(model, J, A)
    span_check = None
    if model.preferred:
        P = [[sp.Rational(v) for v in vec] for vec in model.preferred]
        inside = [collected_cancellation(A, vec) for vec in P]
        same_dim = sp.Matrix(P).rank() == len(basis)
        span_check = dict(preferred=[[str(v) for v in vec] for vec in P], each_in_nullspace=all(inside),
                          spans_full_nullspace=bool(same_dim))
        if all(inside) and same_dim:
            basis = P
    basis = _orient(model, basis)
    syzygies = []
    rejected_trivial = []
    for c in basis:
        zero, dtheta = symbolic_zero(model, c)
        min_sens, max_sens = _target_sensitivity_bounds(model, c)
        is_nontrivial = bool(dtheta != 0 and min_sens > sensitivity_eps)
        entry = dict(
            coefficients=[str(v) for v in c],
            product_form=pretty_product(model, c),
            symbolic_dS_dnu_zero=zero,
            dS_dtarget=str(dtheta),
            target_sensitivity=dict(min_abs_dS_dtarget=min_sens, max_abs_dS_dtarget=max_sens,
                                    threshold=sensitivity_eps),
            nontrivial=is_nontrivial,
            exact_rational_cancellation=collected_cancellation(A, c),
            arb=arb_certify(model, c),
            dagn=dagn_crosscheck(model, c))
        if is_nontrivial:
            syzygies.append(entry)
        else:
            rejected_trivial.append(entry)
    return dict(model=model.name, channels=model.channels, target=str(model.target),
                nuisances=[str(v) for v in model.nuisance], notes=model.notes,
                coefficient_matrix=dict(shape=list(A.shape), rows=labels,
                                        entries=[[str(v) for v in A.row(i)] for i in range(A.rows)]),
                nullity=len(basis), svd=gap, lattice=lattice, preferred_basis=span_check,
                syzygies=syzygies, rejected_trivial_syzygies=rejected_trivial)


# --------------------------------------------------------------------------- physics side results
def ndt_calibration(model, coeffs):
    """beta = K * prod y^c with K exact (sympy) and rounded from a 256-bit Arb ball."""
    S = syzygy_expr(model, coeffs)
    K = sp.simplify(model.target / sp.exp(sp.expand_log(S, force=True)))
    assert not (K.free_symbols & set([model.target] + list(model.nuisance))), K
    ball = arb_eval(K, {})
    return K, ball


def mri_calibration(model, coeffs):
    """R2 = S / den with den = -sum c_m te_m, te_m = -d log y_m / dR2."""
    te = [sp.simplify(-sp.diff(l, model.target)) for l in log_channels(model)]
    den = sp.simplify(-sum(sp.Rational(c) * t for c, t in zip(coeffs, te)))
    S = syzygy_expr(model, coeffs, protocol=False)
    resid = sp.simplify(sp.expand_log(S, force=True) - den * model.target)
    return te, den, resid


def black_bounce_eikonal():
    """Light ring and Lyapunov exponent of the Simpson-Visser metric (static).

    ds^2 = -f dt^2 + dr^2/f + (r^2+b^2) dOmega^2, f = 1 - 2M/sqrt(r^2+b^2).
    Returns (Omega_c ratio, lambda^2 ratio) relative to Schwarzschild.
    """
    r, M, b = sp.symbols("r M b", positive=True)
    h = r ** 2 + b ** 2
    f = 1 - 2 * M / sp.sqrt(h)
    u = f / h
    rc = sp.sqrt(9 * M ** 2 - b ** 2)
    assert sp.simplify(sp.diff(u, r).subs(r, rc)) == 0
    # null geodesics: rdot^2 = E^2 - L^2 u (g_rr = 1/f); lambda^2 = -h f u''/2 at r_c
    lam2 = sp.simplify((-h * f * sp.diff(u, r, 2) / 2).subs(r, rc))
    omega = sp.simplify(sp.sqrt(u).subs(r, rc))
    lam2_s = sp.simplify(lam2.subs(b, 0))
    return sp.simplify(omega / omega.subs(b, 0)), sp.simplify(lam2 / lam2_s), (r, M, b)


def mine_all():
    out = {}
    models = {k: f() for k, f in MODELS.items()}
    for key, model in models.items():
        out[key] = mine_model(model)
    mri, ndt = models["mri"], models["ndt"]
    c_mri = [sp.Rational(v) for v in out["mri"]["syzygies"][0]["coefficients"]]
    te, den, resid = mri_calibration(mri, c_mri)
    out["mri"]["calibration"] = dict(te_coefficients=[str(t) for t in te], denominator=str(den),
                                     residual_after_linear_map=str(resid))
    c_ndt = [sp.Rational(v) for v in out["ndt"]["syzygies"][0]["coefficients"]]
    K, ball = ndt_calibration(ndt, c_ndt)
    out["ndt"]["calibration"] = dict(K_exact=str(K), K_arb=str(ball), K_double=float(ball.mid()))
    om, lam, _ = black_bounce_eikonal()
    out["gw"]["black_bounce_eikonal"] = dict(omega_ratio=str(om), lyapunov_sq_ratio=str(lam),
                                             grade="SYMBOLIC_EXACT_SYMPY (static eikonal limit)")
    return out


# --------------------------------------------------------------------------- kernel plans
def plan_from_mining(mined):
    """Everything the C and Python kernels need, as plain numbers."""
    def fr(v):
        return Fraction(str(v))
    mri = mined["mri"]["syzygies"][0]
    ndt = mined["ndt"]["syzygies"][0]
    gw = [[fr(v) for v in s["coefficients"]] for s in mined["gw"]["syzygies"]]
    assert mined["gw"]["preferred_basis"]["spans_full_nullspace"], "GW preferred basis not certified"
    p_vec, r_vec = gw          # (1/tau)/omega_220 = 1/(2Q) and omega_330/omega_220
    consts = {f"{m}_{k}{i + 1}": float(v) for m, d in BERTI.items() for k in ("f", "q")
              for i, v in enumerate(d[k])}
    return dict(mri=dict(coeffs=[float(fr(v)) for v in mri["coefficients"]]),
                ndt=dict(exponents=[fr(v) for v in ndt["coefficients"]],
                         K=float(mined["ndt"]["calibration"]["K_double"])),
                gw=dict(P=p_vec, R1=r_vec, berti=consts))


def product_steps(exponents):
    """Ordered operation list for prod y^e, shared by C emitter and Python reference."""
    num, den = [], []
    for m, e in enumerate(exponents):
        e = Fraction(e)
        if e == 0:
            continue
        if e.denominator not in (1, 2):
            raise ValueError("only integer and half-integer exponents are emitted")
        (num if e > 0 else den).append((m, abs(e.numerator), e.denominator == 2))
    return num, den


# --------------------------------------------------------------------------- Python reference kernels
def ref_product(y, exponents):
    num_l, den_l = product_steps(exponents)

    def part(lst):
        acc = 1.0
        for m, p, half in lst:
            base = math.sqrt(y[m]) if half else y[m]
            v = base
            for _ in range(p - 1):
                v = v * base
            acc = acc * v
        return acc
    return part(num_l) / part(den_l)


def ref_mri(plan, s, te, s_floor):
    c = plan["mri"]["coeffs"]
    if not math.isfinite(s_floor):
        return math.nan, EML_SYZ_ERR_DOMAIN
    for v in s:
        if not (math.isfinite(v) and v > 0.0):
            return math.nan, EML_SYZ_ERR_DOMAIN
    for v in te:
        if not math.isfinite(v):
            return math.nan, EML_SYZ_ERR_DOMAIN
    for v in s:
        if not (v > s_floor):
            return math.nan, EML_SYZ_ERR_POLE
    den = 0.0
    for k in range(4):
        den = den + c[k] * te[k]
    den = -den
    if not (math.isfinite(den) and abs(den) >= MRI_DEN_MIN):
        return math.nan, EML_SYZ_ERR_POLE
    acc = 0.0
    for k in range(4):
        acc = acc + c[k] * math.log(s[k])
    r2 = acc / den
    if not math.isfinite(r2):
        return math.nan, EML_SYZ_ERR_POLE
    return r2, (EML_SYZ_ERR_RANGE if r2 < 0.0 else EML_SYZ_OK)


def ref_mri_rician(plan, s, te, sigma, snr_min=4.0):
    """SNR-gated MRI R2 syzygy protecting against Rician noise-floor collapse.

    Note: for Rician magnitude R = |S + n|, E[log R] = log S + O((sigma/S)^4) because
    the +2*sigma^2 Rician power bias cancels the -2*sigma^2 log-Jensen curvature at
    O((sigma/S)^2). Subtracting 2*sigma^2 inside log() would *introduce* O((sigma/S)^2)
    bias. Instead, we reject pure noise-floor collapses (s_k <= sqrt(2)*sigma -> POLE |
    WARN_LOW_SNR, NAN) and flag low-SNR frames (s_k < snr_min*sigma -> WARN_LOW_SNR).
    """
    c = plan["mri"]["coeffs"]
    if not (math.isfinite(sigma) and sigma >= 0.0 and math.isfinite(snr_min) and snr_min > 0.0):
        return math.nan, EML_SYZ_ERR_DOMAIN
    for v in s:
        if not (math.isfinite(v) and v > 0.0):
            return math.nan, EML_SYZ_ERR_DOMAIN
    for v in te:
        if not math.isfinite(v):
            return math.nan, EML_SYZ_ERR_DOMAIN
    den = 0.0
    for k in range(4):
        den = den + c[k] * te[k]
    den = -den
    if not (math.isfinite(den) and abs(den) >= MRI_DEN_MIN):
        return math.nan, EML_SYZ_ERR_POLE
    flags = EML_SYZ_OK
    sig2 = 2.0 * sigma * sigma
    acc = 0.0
    for k in range(4):
        if sigma > 0.0:
            if s[k] * s[k] <= sig2:
                return math.nan, EML_SYZ_ERR_POLE | EML_SYZ_WARN_LOW_SNR
            if s[k] < snr_min * sigma:
                flags |= EML_SYZ_WARN_LOW_SNR
        acc = acc + c[k] * math.log(s[k])
    r2 = acc / den
    if not math.isfinite(r2):
        return math.nan, flags | EML_SYZ_ERR_POLE
    if r2 < 0.0:
        flags |= EML_SYZ_ERR_RANGE
    return r2, flags


def ref_ndt(plan, y, floor):
    if not math.isfinite(floor):
        return math.nan, EML_SYZ_ERR_DOMAIN
    for v in y:
        if not (math.isfinite(v) and v > 0.0):
            return math.nan, EML_SYZ_ERR_DOMAIN
    num_l, den_l = product_steps(plan["ndt"]["exponents"])
    for m, _, _ in den_l:
        if not (y[m] > floor):
            return math.nan, EML_SYZ_ERR_POLE
    val = plan["ndt"]["K"] * ref_product(y, plan["ndt"]["exponents"])
    if not math.isfinite(val):
        return math.nan, EML_SYZ_ERR_POLE
    return val, EML_SYZ_OK


def ref_gw(plan, w220, inv_tau, w330):
    nan4 = (math.nan,) * 4
    y = (w220, inv_tau, w330, 1.0)
    for v in y[:3]:
        if not (math.isfinite(v) and v > 0.0):
            return nan4, EML_SYZ_ERR_DOMAIN
    B = plan["gw"]["berti"]
    P = ref_product(y, plan["gw"]["P"])
    R1 = ref_product(y, plan["gw"]["R1"])
    if not (math.isfinite(P) and P > GW_P_MIN and math.isfinite(R1)):
        return nan4, EML_SYZ_ERR_POLE
    Q = 0.5 / P
    u = (Q - B["220_q1"]) / B["220_q2"]
    if not (math.isfinite(u) and u > GW_U_MIN):
        return (R1, Q, math.nan, math.nan), EML_SYZ_ERR_POLE | EML_SYZ_ERR_RANGE
    t = math.pow(u, 1.0 / B["220_q3"])
    chi = 1.0 - t
    f220 = B["220_f1"] + B["220_f2"] * math.pow(t, B["220_f3"])
    if not (math.isfinite(f220) and abs(f220) > GW_F_MIN):
        return (R1, Q, math.nan, math.nan), EML_SYZ_ERR_POLE | EML_SYZ_ERR_RANGE
    r1k = (B["330_f1"] + B["330_f2"] * math.pow(t, B["330_f3"])) / f220
    res = R1 - r1k
    if not math.isfinite(res):
        return (R1, Q, math.nan, math.nan), EML_SYZ_ERR_POLE | EML_SYZ_ERR_RANGE
    flag = EML_SYZ_OK if (chi >= 0.0 and chi <= GW_CHI_MAX) else EML_SYZ_ERR_RANGE
    return (R1, Q, chi, res), flag


MRI_DEN_MIN = 1e-3     # s: |TE_b - TE_a| below 1 ms is treated as a pole
GW_P_MIN = 1e-12
GW_U_MIN = 1e-12
GW_F_MIN = 1e-9        # guards hidden Berti f220(t) == 0 pole near Q ~ 1.1878
GW_CHI_MAX = 0.99


# --------------------------------------------------------------------------- Arb running-error backends
class ArbOps:
    """Exact (u=0) or rounding-inflated Arb arithmetic mirroring the C kernels.

    With u > 0 every operation result x is widened by |x|*u (correctly rounded
    ops) or |x|*2u (libm log/pow, assumed <= 1 ulp). The final ball then
    contains the exact value and every floating-point result allowed by the
    standard model, so |fp - exact| <= 2*radius.
    """

    def __init__(self, u=0.0):
        self.u = u

    def _r(self, x, k=1.0):
        if self.u == 0.0:
            return x
        return x + flint.arb(0, float(abs(x).upper()) * self.u * k)

    def c(self, v):
        return flint.arb(v)

    def add(self, a, b):
        return self._r(a + b)

    def sub(self, a, b):
        return self._r(a - b)

    def mul(self, a, b):
        return self._r(a * b)

    def div(self, a, b):
        return self._r(a / b)

    def sqrt(self, a):
        return self._r(a.sqrt())

    def log(self, a):
        return self._r(a.log(), 2.0)

    def pow(self, a, e):
        return self._r((flint.arb(e) * a.log()).exp(), 2.0)


def arb_product(ops, y, exponents):
    num_l, den_l = product_steps(exponents)

    def part(lst):
        acc = ops.c(1.0)
        for m, p, half in lst:
            base = ops.sqrt(y[m]) if half else y[m]
            v = base
            for _ in range(p - 1):
                v = ops.mul(v, base)
            acc = ops.mul(acc, v)
        return acc
    return ops.div(part(num_l), part(den_l))


def arb_mri(ops, plan, s, te):
    c = plan["mri"]["coeffs"]
    den = ops.c(0.0)
    for k in range(4):
        den = ops.add(den, ops.mul(ops.c(c[k]), ops.c(te[k])))
    acc = ops.c(0.0)
    for k in range(4):
        acc = ops.add(acc, ops.mul(ops.c(c[k]), ops.log(ops.c(s[k]))))
    return ops.div(acc, -den)


def arb_ndt(ops, plan, y):
    return ops.mul(ops.c(plan["ndt"]["K"]), arb_product(ops, [ops.c(v) for v in y], plan["ndt"]["exponents"]))


def arb_gw(ops, plan, w220, inv_tau, w330):
    B = plan["gw"]["berti"]
    y = [ops.c(w220), ops.c(inv_tau), ops.c(w330), ops.c(1.0)]
    P = arb_product(ops, y, plan["gw"]["P"])
    R1 = arb_product(ops, y, plan["gw"]["R1"])
    Q = ops.div(ops.c(0.5), P)
    u = ops.div(ops.sub(Q, ops.c(B["220_q1"])), ops.c(B["220_q2"]))
    t = ops.pow(u, 1.0 / B["220_q3"])
    chi = ops.sub(ops.c(1.0), t)
    num = ops.add(ops.c(B["330_f1"]), ops.mul(ops.c(B["330_f2"]), ops.pow(t, B["330_f3"])))
    den = ops.add(ops.c(B["220_f1"]), ops.mul(ops.c(B["220_f2"]), ops.pow(t, B["220_f3"])))
    res = ops.sub(R1, ops.div(num, den))
    return R1, Q, chi, res


def mri_box_fp_bound(model, plan, u, n_sub=3):
    """A-priori rounding bound for R2 over the whole physical box (Arb sup of sum|log s|).

    |S_hat - S| <= (2u + g3 (1+2u)) L, L = sup sum_m |log s_m|;
    |R2_hat - R2| <= [(e_S + R2max * e_den) / dmin] (1 + g4) + u R2max (1 + g4),
    with e_den = g3 * sum|te|; g_n = n u / (1 - n u). Assumes libm log <= 1 ulp.
    """
    g = lambda n: n * u / (1 - n * u)
    syms = [model.target] + list(model.nuisance)
    fwd = [sp.sympify(f).subs(model.protocol) for f in model.forward]
    grids = [[(model.box[s][0] + (model.box[s][1] - model.box[s][0]) * Fraction(i, n_sub),
               model.box[s][0] + (model.box[s][1] - model.box[s][0]) * Fraction(i + 1, n_sub))
              for i in range(n_sub)] for s in syms]
    L = 0.0
    for cell in itertools.product(*grids):
        env = {s: _ball(lo, hi) for s, (lo, hi) in zip(syms, cell)}
        tot = flint.arb(0)
        for f in fwd:
            tot = tot + abs(arb_eval(f, env).log())
        L = max(L, float(tot.upper()))
    te_vals = [float(sp.sympify(t).subs(model.protocol)) for t in mri_calibration(model, plan["mri"]["coeffs"])[0]]
    dmin = abs(sum(c * t for c, t in zip(plan["mri"]["coeffs"], te_vals)))
    r2max = float(model.box[model.target][1])
    e_s = (2 * u + g(3) * (1 + 2 * u)) * L
    e_den = g(3) * sum(te_vals)
    bound = ((e_s + r2max * e_den) / dmin) * (1 + g(4)) + u * r2max * (1 + g(4))
    return dict(sup_sum_abs_log=L, abs_bound_R2=bound, sub_boxes=n_sub ** len(syms), unit_roundoff=u,
                assumption="libm log within 1 ulp; protocol TE_a=20 ms, TE_b=60 ms")


def ndt_box_fp_bound(plan, u):
    """Relative rounding bound, input independent: g_n with n = op count (+1 for K, +1 for K's rounding)."""
    num_l, den_l = product_steps(plan["ndt"]["exponents"])
    ops = 0
    for lst in (num_l, den_l):
        for _, p, half in lst:
            ops += (p - 1) + (1 if half else 0) + 1     # power mults, sqrt, accumulate (1.0*v is exact: counted anyway)
    ops += 1 + 1 + 1                                    # final divide, multiply by K, K's own rounding
    return dict(op_count=ops, rel_bound=ops * u / (1 - ops * u), unit_roundoff=u,
                assumption="correctly rounded +,*,/,sqrt; K rounded once from a 256-bit Arb ball")


# --------------------------------------------------------------------------- C99 header emission
def _c_product(var, exponents, ytype, names, sqrt_fn):
    num_l, den_l = product_steps(exponents)
    lines = []

    def part(lst, acc):
        lines.append(f"    {acc} = ({ytype})1.0;")
        for m, p, half in lst:
            base = f"{sqrt_fn}({names[m]})" if half else names[m]
            lines.append(f"    b_ = {base};")
            lines.append("    v_ = b_;")
            for _ in range(p - 1):
                lines.append("    v_ = v_ * b_;")
            lines.append(f"    {acc} = {acc} * v_;")
    part(num_l, "num_")
    part(den_l, "den_")
    lines.append(f"    {var} = num_ / den_;")
    return "\n".join(lines)


def _guard_list(exponents, names):
    _, den_l = product_steps(exponents)
    return [names[m] for m, _, _ in den_l]


def emit_header(plan, path):
    def d(v):
        return repr(float(v))

    c = plan["mri"]["coeffs"]
    ndt_e = plan["ndt"]["exponents"]
    B = plan["gw"]["berti"]
    yn = ["y1", "y2", "y3", "y4"]
    gwn = ["w220", "inv_tau", "w330", "amplitude_unused"]
    ndt_guard = " || ".join(f"!({n} > floor_)" for n in _guard_list(ndt_e, yn))
    ndt_guard_f = " || ".join(f"!({n} > floor_)" for n in _guard_list(ndt_e, yn))
    mri_m, ndt_m, gw_m = mri_model(), ndt_model(), gw_model()
    pretty_mri = pretty_product(mri_m, c)
    pretty_ndt = pretty_product(ndt_m, ndt_e)
    pretty_p = pretty_product(gw_m, plan["gw"]["P"])
    pretty_r1 = pretty_product(gw_m, plan["gw"]["R1"])
    berti_defs = "\n".join(f"#define EML_GW_{k.upper()} {d(v)}" for k, v in sorted(B.items()))
    src = f"""/*
 * eml_syzygy_sensor.h -- calibration-free sensor kernels (ANSI C99, header only).
 * GENERATED by syzygy_miner.py from exact sympy nullspaces; do not edit by hand.
 *
 * Every kernel evaluates a syzygy S(y) whose derivative with respect to each
 * modeled nuisance is identically zero (sympy-simplified, Arb point-checked).
 * Validity is limited to the forward models documented in README.md.
 *
 * Return value: bit mask of EML_SYZ_* flags. Outputs are NAN whenever a
 * DOMAIN or POLE flag is raised. RANGE means "computed, but outside the
 * modeled physical box" and the value is still written.
 */
#ifndef EML_SYZYGY_SENSOR_H
#define EML_SYZYGY_SENSOR_H

#include <float.h>
#include <math.h>

#define EML_SYZ_OK           0
#define EML_SYZ_ERR_DOMAIN   1  /* non-finite or non-positive input */
#define EML_SYZ_ERR_POLE     2  /* log/denominator argument at or below its guard, or overflow/underflow */
#define EML_SYZ_ERR_RANGE    4  /* result outside the modeled physical box */
#define EML_SYZ_WARN_LOW_SNR 8  /* echo/channel SNR below threshold (Rician bias / variance warning) */

/* ---- Vertical 1: low-field MRI, two-scan two-echo R2 syzygy ------------
 * channels s[0..3] = A1(TE_a,1 refocus), A2(2TE_a,2), B1(TE_b,1), B2(2TE_b,2)
 * syzygy  S = {pretty_mri}  (log form), nuisances G_a, G_b, rho, B1 scale b
 * R2 = S / den,  den = -sum_m c_m te_m  (= TE_b - TE_a for the reference protocol)
 */
#define EML_MRI_DEN_MIN {d(MRI_DEN_MIN)}
static const double EML_MRI_C[4] = {{{', '.join(d(v) for v in c)}}};
static const float  EML_MRI_CF[4] = {{{', '.join(d(v) + 'f' for v in c)}}};

static inline int eml_mri_r2_syzygy(const double s[4], const double te[4], double s_floor, double *r2_out)
{{
    double acc = 0.0, den = 0.0, r2;
    int k;
    *r2_out = NAN;
    if (!isfinite(s_floor)) return EML_SYZ_ERR_DOMAIN;
    for (k = 0; k < 4; ++k)
        if (!(isfinite(s[k]) && s[k] > 0.0 && isfinite(te[k]))) return EML_SYZ_ERR_DOMAIN;
    for (k = 0; k < 4; ++k)
        if (!(s[k] > s_floor)) return EML_SYZ_ERR_POLE;
    for (k = 0; k < 4; ++k) den = den + EML_MRI_C[k] * te[k];
    den = -den;
    if (!(isfinite(den) && fabs(den) >= EML_MRI_DEN_MIN)) return EML_SYZ_ERR_POLE;
    for (k = 0; k < 4; ++k) acc = acc + EML_MRI_C[k] * log(s[k]);
    r2 = acc / den;
    if (!isfinite(r2)) return EML_SYZ_ERR_POLE;
    *r2_out = r2;
    return (*r2_out < 0.0) ? EML_SYZ_ERR_RANGE : EML_SYZ_OK;
}}

static inline int eml_mri_r2_syzygy_f32(const float s[4], const float te[4], float s_floor, float *r2_out)
{{
    float acc = 0.0f, den = 0.0f, r2;
    int k;
    *r2_out = (float)NAN;
    if (!isfinite(s_floor)) return EML_SYZ_ERR_DOMAIN;
    for (k = 0; k < 4; ++k)
        if (!(isfinite(s[k]) && s[k] > 0.0f && isfinite(te[k]))) return EML_SYZ_ERR_DOMAIN;
    for (k = 0; k < 4; ++k)
        if (!(s[k] > s_floor)) return EML_SYZ_ERR_POLE;
    for (k = 0; k < 4; ++k) den = den + EML_MRI_CF[k] * te[k];
    den = -den;
    if (!(isfinite(den) && fabsf(den) >= (float)EML_MRI_DEN_MIN)) return EML_SYZ_ERR_POLE;
    for (k = 0; k < 4; ++k) acc = acc + EML_MRI_CF[k] * logf(s[k]);
    r2 = acc / den;
    if (!isfinite(r2)) return EML_SYZ_ERR_POLE;
    *r2_out = r2;
    return (*r2_out < 0.0f) ? EML_SYZ_ERR_RANGE : EML_SYZ_OK;
}}

/* Rician noise-floor SNR-gated MRI R2 syzygy: rejects noise-floor collapses
 * (s_k^2 <= 2*sigma^2 -> POLE | WARN_LOW_SNR, NAN) and flags low-SNR echoes
 * (s_k < snr_min*sigma -> WARN_LOW_SNR). Avoids naive sqrt(s^2 - 2*sigma^2)
 * inside log(), which would introduce O((sigma/S)^2) Jensen over-correction.
 */
static inline int eml_mri_r2_syzygy_rician(const double s[4], const double te[4],
                                           double sigma, double snr_min, double *r2_out)
{{
    double acc = 0.0, den = 0.0, sig2, r2;
    int k, flags = EML_SYZ_OK;
    *r2_out = NAN;
    if (!(isfinite(sigma) && sigma >= 0.0 && isfinite(snr_min) && snr_min > 0.0))
        return EML_SYZ_ERR_DOMAIN;
    for (k = 0; k < 4; ++k)
        if (!(isfinite(s[k]) && s[k] > 0.0 && isfinite(te[k]))) return EML_SYZ_ERR_DOMAIN;
    for (k = 0; k < 4; ++k) den = den + EML_MRI_C[k] * te[k];
    den = -den;
    if (!(isfinite(den) && fabs(den) >= EML_MRI_DEN_MIN)) return EML_SYZ_ERR_POLE;
    sig2 = 2.0 * sigma * sigma;
    for (k = 0; k < 4; ++k) {{
        if (sigma > 0.0) {{
            if (!(s[k] * s[k] > sig2)) return EML_SYZ_ERR_POLE | EML_SYZ_WARN_LOW_SNR;
            if (s[k] < snr_min * sigma) flags |= EML_SYZ_WARN_LOW_SNR;
        }}
        acc = acc + EML_MRI_C[k] * log(s[k]);
    }}
    r2 = acc / den;
    if (!isfinite(r2)) return flags | EML_SYZ_ERR_POLE;
    *r2_out = r2;
    if (r2 < 0.0) flags |= EML_SYZ_ERR_RANGE;
    return flags;
}}

static inline int eml_mri_r2_syzygy_rician_f32(const float s[4], const float te[4],
                                               float sigma, float snr_min, float *r2_out)
{{
    float acc = 0.0f, den = 0.0f, sig2, r2;
    int k, flags = EML_SYZ_OK;
    *r2_out = (float)NAN;
    if (!(isfinite(sigma) && sigma >= 0.0f && isfinite(snr_min) && snr_min > 0.0f))
        return EML_SYZ_ERR_DOMAIN;
    for (k = 0; k < 4; ++k)
        if (!(isfinite(s[k]) && s[k] > 0.0f && isfinite(te[k]))) return EML_SYZ_ERR_DOMAIN;
    for (k = 0; k < 4; ++k) den = den + EML_MRI_CF[k] * te[k];
    den = -den;
    if (!(isfinite(den) && fabsf(den) >= (float)EML_MRI_DEN_MIN)) return EML_SYZ_ERR_POLE;
    sig2 = 2.0f * sigma * sigma;
    for (k = 0; k < 4; ++k) {{
        if (sigma > 0.0f) {{
            if (!(s[k] * s[k] > sig2)) return EML_SYZ_ERR_POLE | EML_SYZ_WARN_LOW_SNR;
            if (s[k] < snr_min * sigma) flags |= EML_SYZ_WARN_LOW_SNR;
        }}
        acc = acc + EML_MRI_CF[k] * logf(s[k]);
    }}
    r2 = acc / den;
    if (!isfinite(r2)) return flags | EML_SYZ_ERR_POLE;
    *r2_out = r2;
    if (r2 < 0.0f) flags |= EML_SYZ_ERR_RANGE;
    return flags;
}}

/* ---- Vertical 2: harmonic ultrasonic NDT, couplant/temperature-free beta --
 * channels y1 = A(f_a), y2 = A(2 f_a harmonic), y3 = time of flight, y4 = A(f_b = 2 f_a)
 * syzygy  beta = K * {pretty_ndt}; nuisances gamma (couplant), c, alpha0
 * K for f_a = 5 MHz, x = 20 mm, A0 = A0b = 10 nm: {plan['ndt']['K']!r}
 */
#define EML_NDT_K {d(plan['ndt']['K'])}

static inline int eml_ndt_beta_syzygy(double y1, double y2, double y3, double y4, double floor_, double *beta_out)
{{
    double num_, den_, b_, v_, s_, res_;
    *beta_out = NAN;
    if (!(isfinite(floor_) && isfinite(y1) && y1 > 0.0 && isfinite(y2) && y2 > 0.0 &&
          isfinite(y3) && y3 > 0.0 && isfinite(y4) && y4 > 0.0)) return EML_SYZ_ERR_DOMAIN;
    if ({ndt_guard}) return EML_SYZ_ERR_POLE;
{_c_product("s_", ndt_e, "double", yn, "sqrt")}
    if (!(isfinite(den_) && den_ > DBL_MIN && isfinite(s_))) return EML_SYZ_ERR_POLE;
    res_ = EML_NDT_K * s_;
    if (!isfinite(res_)) return EML_SYZ_ERR_POLE;
    *beta_out = res_;
    return EML_SYZ_OK;
}}

static inline int eml_ndt_beta_syzygy_f32(float y1, float y2, float y3, float y4, float floor_, float *beta_out)
{{
    float num_, den_, b_, v_, s_, res_;
    *beta_out = (float)NAN;
    if (!(isfinite(floor_) && isfinite(y1) && y1 > 0.0f && isfinite(y2) && y2 > 0.0f &&
          isfinite(y3) && y3 > 0.0f && isfinite(y4) && y4 > 0.0f)) return EML_SYZ_ERR_DOMAIN;
    if ({ndt_guard_f}) return EML_SYZ_ERR_POLE;
{_c_product("s_", ndt_e, "float", yn, "sqrtf")}
    if (!(isfinite(den_) && den_ > FLT_MIN && isfinite(s_))) return EML_SYZ_ERR_POLE;
    res_ = (float)EML_NDT_K * s_;
    if (!isfinite(res_)) return EML_SYZ_ERR_POLE;
    *beta_out = res_;
    return EML_SYZ_OK;
}}

/* ---- Vertical 3: GW ringdown, mass- and distance-free Kerr consistency ----
 * invariants P = {pretty_p} = 1/(2Q),  R1 = {pretty_r1}
 * chi_hat from Q via the Berti-Cardoso-Will 220 fit (closed form), then
 * residual = R1 - R1_Kerr(chi_hat). Zero for Kerr (within fit accuracy).
 */
{berti_defs}
#define EML_GW_P_MIN {d(GW_P_MIN)}
#define EML_GW_U_MIN {d(GW_U_MIN)}
#define EML_GW_F_MIN {d(GW_F_MIN)}
#define EML_GW_CHI_MAX {d(GW_CHI_MAX)}

static inline int eml_gw_kerr_syzygy(double w220, double inv_tau, double w330,
                                     double *r1_out, double *q_out, double *chi_out, double *res_out)
{{
    double num_, den_, b_, v_, p_, r1_, q_, u_, t_, chi_, f220_, r1k_, res_;
    *r1_out = NAN; *q_out = NAN; *chi_out = NAN; *res_out = NAN;
    if (!(isfinite(w220) && w220 > 0.0 && isfinite(inv_tau) && inv_tau > 0.0 &&
          isfinite(w330) && w330 > 0.0)) return EML_SYZ_ERR_DOMAIN;
{_c_product("p_", plan['gw']['P'], "double", gwn, "sqrt")}
{_c_product("r1_", plan['gw']['R1'], "double", gwn, "sqrt")}
    if (!(isfinite(p_) && p_ > EML_GW_P_MIN && isfinite(r1_))) return EML_SYZ_ERR_POLE;
    q_ = 0.5 / p_;
    *r1_out = r1_; *q_out = q_;
    u_ = (q_ - EML_GW_220_Q1) / EML_GW_220_Q2;
    if (!(isfinite(u_) && u_ > EML_GW_U_MIN)) return EML_SYZ_ERR_POLE | EML_SYZ_ERR_RANGE;
    t_ = pow(u_, 1.0 / EML_GW_220_Q3);
    chi_ = 1.0 - t_;
    f220_ = EML_GW_220_F1 + EML_GW_220_F2 * pow(t_, EML_GW_220_F3);
    if (!(isfinite(f220_) && fabs(f220_) > EML_GW_F_MIN)) return EML_SYZ_ERR_POLE | EML_SYZ_ERR_RANGE;
    r1k_ = (EML_GW_330_F1 + EML_GW_330_F2 * pow(t_, EML_GW_330_F3)) / f220_;
    res_ = r1_ - r1k_;
    if (!isfinite(res_)) return EML_SYZ_ERR_POLE | EML_SYZ_ERR_RANGE;
    *chi_out = chi_;
    *res_out = res_;
    return (chi_ >= 0.0 && chi_ <= EML_GW_CHI_MAX) ? EML_SYZ_OK : EML_SYZ_ERR_RANGE;
}}

#endif /* EML_SYZYGY_SENSOR_H */
"""
    Path(path).write_text(src)
    return path


if __name__ == "__main__":
    import json
    mined = mine_all()
    plan = plan_from_mining(mined)
    emit_header(plan, HERE / "eml_syzygy_sensor.h")
    print(json.dumps({k: [s["product_form"] for s in v["syzygies"]] for k, v in mined.items()}, indent=1))
