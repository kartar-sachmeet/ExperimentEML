import cmath
import math
from fractions import Fraction

import mpmath as mp
import numpy as np
import pytest
from scipy.linalg import expm

from eml import canonical, compact as C, constants, godel, ruler, tree
from eml import anti_circle as gates
from eml import math_ir as ir


x, y, z = (ir.var(v) for v in "xyz")
X, Y, Z = (tree.var(v) for v in "xyz")
ONE = tree.one()


@pytest.mark.parametrize(
    "expr",
    [
        ir.const_int(-3),
        ir.one(),
        ir.e(),
        ir.i(),
        ir.pi(),
        x.eml(y),
        x + y,
        x - y,
        x * y,
        x / y,
        -x,
        x.inv(),
        x.exp(),
        x.log_l(),
        x.sqr(),
        x.sqrt(),
        x.cosh(),
        x.sinh(),
        x.cos(),
        x.sin(),
        x.lse(y, z),
    ],
    ids=lambda e: e.op,
)
def test_scalar_reference_and_pure_backend(expr):
    env = dict(x=0.41, y=0.65, z=0.8)
    with mp.workdps(80):
        artifact = expr.to_ir().lower()
        (actual,) = artifact.evaluate(env)
        assert complex(actual) == pytest.approx(expr.evaluate(env), abs=1e-11)
        assert artifact.dag_size == godel.dag_size_of_tree(artifact.outputs[0])


@pytest.mark.parametrize(
    "expr",
    [
        x.eml(y),
        x + y,
        x - y,
        x * y,
        x / y,
        -x,
        x.inv(),
        x.exp(),
        x.log_l(),
        x.sqr(),
        x.sqrt(),
        x.cosh(),
        x.sinh(),
        x.cos(),
        x.sin(),
        x.lse(y, z),
    ],
    ids=lambda e: e.op,
)
def test_jet_matches_directional_difference(expr):
    env = dict(x=0.4, y=0.7, z=0.8)
    seed = dict(x=2, y=-1, z=1)
    jets = expr.jet(seed)
    h = 1e-6
    positive, negative = (
        expr.evaluate({k: v + d * h * seed[k] for k, v in env.items()}) for d in (1, -1)
    )
    expected = (positive - negative) / (2 * h)
    assert jets.evaluate(env) == pytest.approx((expr.evaluate(env), expected), abs=1e-8)
    with mp.workdps(80):
        values = jets.to_ir().optimize_2cells(nonzero="xyz").lower().evaluate(env)
        assert tuple(map(complex, values)) == pytest.approx(
            (expr.evaluate(env), expected), abs=1e-8
        )


def test_branch_exact_log_negative_axis():
    with mp.workdps(80):
        for probe in (-1, -3):
            assert complex(
                x.log_l().to_ir().lower().evaluate({"x": probe})[0]
            ) == pytest.approx(complex(math.log(-probe), -math.pi))
    assert x.log_l().evaluate({"x": -1}) == -1j * math.pi


def test_optimizer_and_domain():
    outputs = [
        x.log_l().exp(),
        x.log_l().eml(ir.one()),
        x.eml(ir.one()),
        -(-x),
        x.inv().inv(),
        x + -x,
        x - x,
        x * 1,
        1 * x,
        x / 1,
        x / x,
        ir.one().exp().log_l(),
    ]
    graph = ir.PortGraphIR(*outputs)
    optimized = graph.optimize_2cells(nonzero=["x"])
    assert len(optimized.nodes) < len(graph.nodes)
    assert len(optimized.trace) >= len(outputs)
    assert optimized.outputs == (
        x,
        x,
        x.exp(),
        x,
        x,
        ir.const_int(0),
        ir.const_int(0),
        x,
        x,
        x,
        ir.one(),
        ir.one(),
    )
    assert optimized.lower().outputs[5] == constants.integer_tree(0)
    for invalid in [x / x, x.log_l().exp(), x.inv().inv(), x.inv() - x.inv()]:
        with pytest.raises((ZeroDivisionError, ValueError)):
            invalid.to_ir().optimize_2cells().evaluate({"x": 0})


def test_dag_sharing_godel_hex_lean():
    shared = x.eml(y)
    for _ in range(35):
        shared = shared.eml(shared)
    artifact = ir.PortGraphIR(shared, shared.args[0]).lower()
    a, b = artifact.outputs
    assert a.left is a.right is b
    assert artifact.dag_size == 36
    assert artifact.tree_internals > 2**35 and artifact.compression_ratio > 100000
    assert godel.dag_godel_decode(artifact.dag_godel_ids[0]) == a
    lean = ir.to_lean_tree(a)
    assert lean.count(".eml") == 36 and "(.var 0)" in lean and "(.var 1)" in lean
    small = z.eml(ir.one()).to_ir().lower()
    assert small.canonical_hex == (canonical.serialize(small.outputs[0]).hex(),)
    assert "(.var 2) .one" in ir.to_lean_tree(small.outputs[0])


def test_quaternion_substitution_norm_and_lowering():
    I, J, K = ir.quat_i(), ir.quat_j(), ir.quat_k()
    u, v = 0.3 + 0.2j, 0.8 - 0.1j
    for pair in (I @ I, J @ J, K @ K, I @ J @ K):
        assert pair.evaluate(u, v) == pytest.approx((-u, -v))
    assert (I @ J).evaluate(u, v) == pytest.approx((-(J @ I)).evaluate(u, v))
    q = ir.quat_from_components(1, 2, 3, -1)
    assert q.scalar_part().evaluate() == pytest.approx(1)
    assert q.norm_sq().evaluate() == pytest.approx(15)
    assert (q + I).evaluate(u, v) == pytest.approx(
        np.add(q.evaluate(u, v), I.evaluate(u, v))
    )
    with mp.workdps(80):
        actual = (I @ J).to_ir().lower().evaluate(dict(x=u, y=v))
        assert tuple(map(complex, actual)) == pytest.approx(K.evaluate(u, v))


@pytest.mark.parametrize("sig", [ir.Signature(3, 0), ir.Signature(1, 3)])
def test_clifford_products_wedge_grade_rotor(sig):
    basis = [ir.CliffordExpr.basis(sig, j) for j in range(sig.n)]
    for j, a in enumerate(basis):
        assert (a * a).evaluate() == {0: sig.square(j)}
        assert not (a ^ a).coeffs
        for b in basis[j + 1 :]:
            assert all(abs(v) < 1e-12 for v in (a * b + b * a).evaluate().values())
            assert (a * b).evaluate() == (a ^ b).grade(2).evaluate()
    blade = ir.CliffordExpr(sig, {3: x})
    rotor = blade.exp_bivector()
    with mp.workdps(80):
        actual = tuple(map(complex, rotor.to_ir().lower().evaluate({"x": 0.4})))
        assert actual == pytest.approx(
            (math.cos(0.4), math.sin(0.4))
            if sig.q == 0
            else (math.cosh(0.4), math.sinh(0.4))
        )


@pytest.mark.parametrize("a,b", [(0.1, 0.2), (0.3, 0.3), (-0.2, -0.1), (100.0, -100.0)])
def test_tropical_single_add_uniform_bound(a, b):
    expr = ir.trop_add(x, y)
    env = dict(x=a, y=b)
    exact = expr.evaluate(env)
    assert exact == max(a, b)
    assert ir.trop_mul(expr, x).evaluate(env) == exact + a
    for temp in (0.3, 0.03, 0.003):
        (smooth,) = expr.to_ir().evaluate(dict(env, z=temp))
        assert -1e-14 <= smooth.real - exact <= temp * math.log(2) + 1e-14
    with mp.workdps(80):
        if abs(a) < 1:
            (actual,) = expr.to_ir(0.5).lower().evaluate(env)
            assert complex(actual) == pytest.approx(expr.smooth(0.5).evaluate(env))


def test_matrix_jordan_and_spectral_cut():
    model = ir.Matrix2x2Model()
    a, b = np.array([[1, 2], [0, 1]]), np.array([[2, 1], [0, 2]])
    actual = model.evaluate(tree.EML(X, Y), dict(x=a, y=b))
    assert actual == pytest.approx(
        expm(a) - np.array([[math.log(2), 0.5], [0, math.log(2)]])
    )
    with pytest.raises(ValueError, match="cut"):
        model.eml(a, np.diag([-1, 2]))


@pytest.mark.parametrize("p", [3, 5])
def test_padic_integer_series_and_guard_digits(p):
    prec = 10
    model = ir.PadicRescaledModel(p, prec)

    def reduce(q):
        return q.numerator * pow(q.denominator, -1, p**prec) % p**prec

    # Independent rational partial sums of both analytic series.
    def expected(a, b):
        return reduce(
            sum(Fraction((p * a) ** n, math.factorial(n)) for n in range(32))
            - sum(Fraction((-1) ** (n - 1) * (b - 1) ** n, p * n) for n in range(1, 32))
        )

    assert model.eml(2, 1 + 2 * p) == expected(2, 1 + 2 * p)
    nested = tree.EML(X, tree.EML(Y, ONE))
    assert model.evaluate(nested, dict(x=2, y=3)) == (model.eml(2, 1) - 3) % p**prec
    assert model.eml(2, -1) == model.eml(2, 1)
    with pytest.raises(ValueError):
        model.eml(1, p)
    with pytest.raises(ValueError):
        ir.PadicRescaledModel(9)


def test_rule1_substitution_context_symmetry_and_quotient():
    exp = lambda t: tree.EML(t, ONE)
    lhs, rhs = exp(constants.log_template(X)), X
    base = ("exp-L", lhs, rhs)
    # Substitute the nontrivial term y - Log(x) throughout the base law.
    sub = tree.EML(constants.log_template(Y), X)
    a, b = exp(constants.log_template(sub)), sub
    assert gates.is_substitution_instance(b, a, lhs, rhs)
    verdict = gates.check_rule1_lawvere_quotient(tree.EML(Z, b), tree.EML(Z, a), [base])
    assert not verdict.admitted and verdict.matched_rule == "exp-L"
    assert gates.canonicalize_variables(Y, X) == (X, Y)
    assert not gates.is_substitution_instance(tree.EML(X, Y), X, tree.EML(Z, Z), Z)
    lifted = gates.check_rule1_lawvere_quotient(constants.log_template(exp(X)), X)
    assert lifted.monodromy_lifted and not lifted.admitted
    assert gates.check_rule1_lawvere_quotient(X, Y).admitted


def test_rule1_bounded_egraph_derivation():
    exp = lambda t: tree.EML(t, ONE)
    f = lambda t: exp(constants.log_template(t))
    rule = ruler.Rule(f(X), X, gates.lawlib.STRATA, "exp-L")
    result = gates.check_rule1_lawvere_quotient(f(f(X)), X, [rule])
    assert not result.admitted and "e-graph" in result.reason


def test_rule2_cost_and_known_macro():
    n = tree.EML(X, Y)
    for _ in range(4):
        n = tree.EML(n, n)
    v = gates.check_rule2_dag_complexity(n, X, budget=5)
    assert v.admitted and v.lhs_tree_size == 31 and v.lhs_dag_size == 5
    assert not gates.check_rule2_dag_complexity(n, X, budget=4).admitted
    assert not gates.check_rule2_dag_complexity(n, X, known_macros=[n]).admitted


def test_transfer_matrix_and_pipeline():
    exp = lambda t: tree.EML(t, ONE)
    report = gates.check_rule3_model_transfer(
        exp(C.add_global_tree(X, Y)), exp(C.add_tree(X, Y))
    )
    assert (
        report.holds_in["complex_principal"] and report.holds_in["dual_nilpotent_jet"]
    )
    assert (
        not report.holds_in["matrix_2x2_noncomm"]
        and report.max_defects["matrix_2x2_noncomm"] > 1e-4
    )
    assert not report.holds_in["tropical_dequant_limit"]
    audit = gates.AntiCirclePipeline().audit_law(X, X)
    assert not audit.admitted and all(audit.transfer.holds_in.values())
    d = tree.EML(X, Y)
    assert gates.check_rule3_model_transfer(d, d).holds_in["matrix_2x2_noncomm"]


@pytest.mark.parametrize(
    "name,reason",
    [
        ("erf", "Liouville"),
        ("bessel_J0", "Galois"),
        ("gamma", "Hölder"),
        ("chaitin_omega", "noncomputable"),
        ("painleve_I", "Painlevé"),
        ("riemann_zeta", "functional equation"),
    ],
)
def test_impossible_functions_and_constants(name, reason):
    verdict = gates.AntiCirclePipeline().audit_target(name)
    assert verdict.lower_bound == math.inf and reason in verdict.reason


def test_conditional_and_finite_constructibility():
    v = gates.check_constant_constructibility("x^5 - x - 1 = 0")
    assert v.status == "CONDITIONAL_INFINITE_SIZE" and "Schanuel" in v.reason
    assert (
        gates.check_constant_constructibility("euler_gamma").status
        == "CONJECTURED_INFINITE_SIZE"
    )
    for name, ub in [("e", 1), ("i", 24), ("pi", 28)]:
        assert gates.check_constant_constructibility(name).upper_bound == ub
    for n in [
        0,
        -3,
        Fraction(2, 3),
        "sqrt2",
        "cbrt2",
        "golden_ratio",
        "gelfond_e_pi",
        "cardano_cubic",
    ]:
        v = gates.check_constant_constructibility(n)
        assert (
            v.status == "FINITE"
            and v.construction is not None
            and math.isfinite(v.upper_bound)
        )


def test_real_cut_free_bounds_and_oracle():
    check = lambda target, **kw: gates.check_rule4_impossibility(
        target, language="real_cut_free_eml", **kw
    )
    assert check("sin").lower_bound == math.inf
    assert gates.check_rule4_impossibility("sin").lower_bound != math.inf
    for n, lb in [(1, 0), (2, 1), (18, 1), (19, 2), (40001, 3)]:
        assert check("poly", n_positive_real_zeros=n).lower_bound == lb
    oracle = check(math.sin, R=20 * math.pi, samples=700)
    assert oracle.status == "SAMPLED_LOWER_BOUND" and oracle.lower_bound == 2


def test_substitution_of_y_minus_log_x_on_both_ports():
    def minus_own_log(u):
        return tree.EML(constants.log_template(u), u)

    def exp_l(u):
        return tree.EML(constants.log_template(u), ONE)

    sub = tree.EML(constants.log_template(Y), X)
    lhs = minus_own_log(sub)
    rhs = tree.EML(constants.log_template(sub), exp_l(sub))
    base = (
        "u - log(u)",
        minus_own_log(X),
        tree.EML(constants.log_template(X), exp_l(X)),
    )
    assert gates.check_rule1_lawvere_quotient(lhs, rhs, [base]).matched_rule == base[0]


def test_independent_padic_projection_and_mixed_precision():
    model = ir.PadicRescaledModel(5, 10)
    lifted = ir.PadicRescaledModel(5, 11)
    assert model.eml(0, 2) == (1 + (model.eml(0, 16) - 1) * pow(4, -1, 5**10)) % 5**10
    term = tree.EML(X, tree.EML(Y, Z))
    env = dict(x=4, y=7, z=11)
    assert model.evaluate(term, env) == lifted.evaluate(term, env) % 5**10


def test_symbolic_temperature_and_quintic_descriptor():
    with pytest.raises(ValueError, match="positive"):
        ir.trop_add(x, y).to_ir().evaluate(dict(x=1, y=2, z=-1))
    assert (
        gates.check_rule4_impossibility({"galois_group": "A_5"}).status
        == "CONDITIONAL_INFINITE_SIZE"
    )
