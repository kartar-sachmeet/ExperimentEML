"""Law novelty, circuit cost, empirical transfer and pre-search certificates."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from eml.constants import log_template
from eml import godel, lawlib, ruler, tree
from eml.math_ir import (
    Matrix2x2Model,
    PadicRescaledModel,
    ScalarExpr,
    const_int,
    e,
    i,
    pi,
)
from eml.tree import EML, Leaf, Node


def _contexts(lhs, rhs):
    yield lhs, rhs
    while isinstance(lhs, EML) and isinstance(rhs, EML) and lhs != rhs:
        if lhs.left == rhs.left:
            lhs, rhs = lhs.right, rhs.right
        elif lhs.right == rhs.right:
            lhs, rhs = lhs.left, rhs.left
        else:
            break
        yield lhs, rhs


def peel_common_context(lhs, rhs):
    for pair in _contexts(lhs, rhs):
        pass
    return pair


def canonicalize_variables(lhs, rhs):
    names = {}

    def leaf(n):
        return names.setdefault(n, Leaf(len(names) + 1)) if tree.is_var(n) else n

    return tuple(tree.fold(n, leaf, EML) for n in (lhs, rhs))


def is_substitution_instance(lhs, rhs, rule_lhs, rule_rhs):
    for a, b in ((lhs, rhs), (rhs, lhs)):
        sigma = {}
        stack = [(rule_lhs, a), (rule_rhs, b)]
        while stack:
            pattern, term = stack.pop()
            if tree.is_var(pattern):
                if sigma.setdefault(pattern, term) != term:
                    break
            elif isinstance(pattern, Leaf):
                if pattern != term:
                    break
            elif isinstance(term, EML):
                stack.extend(((pattern.left, term.left), (pattern.right, term.right)))
            else:
                break
        else:
            return True
    return False


@dataclass(frozen=True)
class Rule1Verdict:
    admitted: bool
    reason: str
    peeled_lhs: Node
    peeled_rhs: Node
    matched_rule: str | None
    monodromy_lifted: bool


def _rule(item):
    if isinstance(item, ruler.Rule):
        return item
    if len(item) == 3:
        name, lhs, rhs = item
    else:
        lhs, rhs = item
        name = "basis equation"
    return ruler.Rule(lhs, rhs, lawlib.STRATA, name)


def check_rule1_lawvere_quotient(lhs, rhs, basis=(), *, budget=None):
    pairs = list(_contexts(lhs, rhs))
    peeled = canonicalize_variables(*pairs[-1])

    def reject(reason, rule=None, lifted=False):
        return Rule1Verdict(False, reason, *peeled, rule, lifted)

    if lhs == rhs:
        return reject("reflexive")
    rules = [_rule(item) for item in basis]
    # L(exp(u)) differs from u by an integral turn. Recognize the
    # exact template before exponentiating (no numerical phase tolerance).
    for a, b in ((lhs, rhs), (rhs, lhs)):
        if a == log_template(EML(b, tree.one())):
            return reject(
                "generated logarithm unwinding", "exp(L(exp(u))) = exp(u)", True
            )
    if rules:
        points = lawlib.Points.default()
        for a, b in reversed(pairs):
            eg = ruler.EGraph(points.x, points.y, points.z)
            for lifted in (False, True):
                # Exponentiation is a quotient only for the original equation.
                # A peeled right-slot context need not preserve monodromy.
                if lifted and (a, b) != (lhs, rhs):
                    continue
                l, r = (EML(a, tree.one()), EML(b, tree.one())) if lifted else (a, b)
                for rule in rules:
                    if rule.global_ and is_substitution_instance(
                        l, r, rule.lhs, rule.rhs
                    ):
                        return reject("substitution instance", rule.name, lifted)
                left, right = eg.add_tree(l), eg.add_tree(r)
                limit = budget or ruler.Budget(
                    iterations=3, nodes=500, seconds=1, work=4000
                )
                eg.cap = (
                    max(tree.internal_count(l), tree.internal_count(r)) + limit.slack
                )
                ruler.saturate(eg, rules, limit)
                if eg.find(left) == eg.find(right):
                    return reject("derivable within e-graph budget", None, lifted)
    return Rule1Verdict(True, "no basis derivation found", *peeled, None, False)


@dataclass(frozen=True)
class Rule2Verdict:
    admitted: bool
    lhs_dag_size: int
    rhs_dag_size: int
    lhs_tree_size: int
    rhs_tree_size: int
    compression_ratio: float
    reason: str


def check_rule2_dag_complexity(lhs, rhs, budget=64, *, known_macros=()):
    """known_macros are earlier implementations of the same target as lhs."""
    ld, rd = map(godel.dag_size_of_tree, (lhs, rhs))
    lt, rt = map(tree.internal_count, (lhs, rhs))
    reason = "within circuit budget"
    ok = max(ld, rd) <= budget
    if not ok:
        reason = "DAG budget exceeded"
    elif any(ld >= godel.dag_size_of_tree(m) for m in known_macros) and lt > ld:
        ok, reason = False, "duplicated implementation without a DAG improvement"
    return Rule2Verdict(
        ok, ld, rd, lt, rt, (lt + rt) / max(1, ld + rd) if ld + rd else 1.0, reason
    )


@dataclass(frozen=True)
class TransferMatrixReport:
    holds_in: dict[str, bool]
    max_defects: dict[str, float]
    summary: str


def _jet(node, points, directions):
    """Propagate cut-exact primal tags with the tangent on analytic neighborhoods."""

    def leaf(n):
        s = tree.LEAF_SYMBOLS[n.id]
        return (
            lawlib.leaf_values(s, points.x, points.y, points.z),
            directions.get(s, 0),
            False,
        )

    def gate(left, right):
        a, da, cut_a = left
        b, db, cut_b = right
        cut = cut_a | cut_b | ((b[0].real <= 0) & (abs(b[0].imag) < 1e-12))
        return lawlib.step(*a, *b), np.exp(a[0]) * da - db / b[0], cut

    return tree.fold(node, leaf, gate)


def check_rule3_model_transfer(lhs, rhs, *, tol=1e-8):
    """Finite probe observations. Infinity denotes unresolved or divergent probes."""
    holds, defects = {}, {}

    def record(name, errors, scales):
        errors, scales = np.asarray(errors), np.asarray(scales)
        defects[name] = float(np.max(errors)) if errors.size else math.inf
        holds[name] = bool(
            errors.size
            and np.all(np.isfinite(errors))
            and np.all(errors <= tol * (1 + scales))
        )

    pts = lawlib.Points.default()
    a, _, ab, aa = lawlib.vec_eval(lhs, pts.x, pts.y, z=pts.z)
    b, _, bb, ba = lawlib.vec_eval(rhs, pts.x, pts.y, z=pts.z)
    valid = ~(ab | aa | bb | ba)
    record("complex_principal", abs(a[valid] - b[valid]), abs(b[valid]))
    errors, scales = [], []
    with np.errstate(all="ignore"):
        for variable in ("x", "y", "z"):
            _, da, ac = _jet(lhs, pts, {variable: 1})
            _, db, bc = _jet(rhs, pts, {variable: 1})
            mask = (
                valid
                & ~(np.asarray(ac) | np.asarray(bc))
                & np.isfinite(da)
                & np.isfinite(db)
            )
            for u, v in ((a, b), (da, db)):
                u, v = np.broadcast_arrays(u, v, pts.x)[:2]
                errors.extend(abs(u[mask] - v[mask]))
                scales.extend(abs(v[mask]))
    record("dual_nilpotent_jet", errors, scales)

    errors, scales = [], []
    matrix = Matrix2x2Model()
    for t in (0.05, 0.15, 0.3):
        env = dict(
            x=np.array([[0.8, t], [t, 1.4]]),
            y=np.array([[1.4, -0.1], [-0.1, 1.2]]),
            z=np.array([[1.3, 0.05j], [-0.05j, 1.1]]),
        )
        try:
            a, b = (matrix.evaluate(n, env) for n in (lhs, rhs))
        except (ValueError, OverflowError, np.linalg.LinAlgError):
            continue
        errors.append(np.linalg.norm(a - b))
        scales.append(np.linalg.norm(b))
    record("matrix_2x2_noncomm", errors, scales)

    # Compare the scaled real terms along decreasing temperatures. Require
    # stabilisation of each side as well as agreement of the two sides.
    errors, scales = [], []
    stable = True
    for shift in (0.0, 0.15):
        previous = None
        for t in (1 / 32, 1 / 64, 1 / 128, 1 / 256):
            xyz = [np.array([(v + shift) / t], complex) for v in (0.8, 1.1, 0.6)]
            pair = []
            for n in (lhs, rhs):
                v, _, bad, amb = lawlib.vec_eval(n, *xyz[:2], z=xyz[2])
                if bad[0] or amb[0] or abs(v[0].imag) > tol:
                    break
                pair.append(t * v[0].real)
            if len(pair) < 2:
                stable = False
                break
            pair = np.array(pair)
            errors.append(abs(pair[0] - pair[1]))
            scales.append(abs(pair[1]))
            if previous is not None and t == 1 / 256:
                stable &= bool(np.all(abs(pair - previous) < 0.05 * (1 + abs(pair))))
            previous = pair
    record("tropical_dequant_limit", errors, scales)
    if not stable:
        holds["tropical_dequant_limit"] = False
        defects["tropical_dequant_limit"] = math.inf

    residues = []
    for p in (3, 5):
        model = PadicRescaledModel(p, 10)
        sampled = []
        for j in range(1, 7):
            env = dict(x=1 + p * j, y=1 + p * (j + 2), z=1 + p * (2 * j + 1))
            try:
                delta = model.evaluate(lhs, env) - model.evaluate(rhs, env)
            except ValueError:
                continue
            sampled.append(float(delta % model.p**model.prec))
        residues.extend(sampled or [math.inf])
    record("padic_rescaled", residues, np.zeros(len(residues)))
    return TransferMatrixReport(
        holds,
        defects,
        "Passed finite probes in " + ", ".join(k for k, v in holds.items() if v),
    )


@dataclass(frozen=True)
class TargetVerdict:
    status: str
    reason: str
    lower_bound: int | float = 0
    upper_bound: int | float = math.inf
    construction: ScalarExpr | None = None


def _name(s):
    return str(s).lower().replace(" ", "").replace("-", "_")


def check_constant_constructibility(target):
    if isinstance(target, dict):
        group = target.get("galois_group")
        target = group if group is not None else target.get("name")
    name = _name(target)
    impossible = "IMPOSSIBLE_INFINITE_SIZE"
    if name in ("chaitin_omega", "halting_real"):
        return TargetVerdict(impossible, "noncomputable real", math.inf)
    if name in ("bring_quintic_root", "x^5_x_1=0", "s_5", "a_5", "s5", "a5"):
        return TargetVerdict(
            "CONDITIONAL_INFINITE_SIZE",
            "Chow, assuming Schanuel for an unsolvable algebraic root",
        )
    if name in ("euler_gamma", "apery_zeta3", "catalan_g", "feigenbaum_delta"):
        return TargetVerdict("CONJECTURED_INFINITE_SIZE", "EL nonmembership is open")
    two = const_int(2)
    # Cardano example: the real root of x^3+x-1=0, using real cube roots.
    rad = (const_int(31) / 108).sqrt()
    half = ScalarExpr.one() / 2
    builds = {
        "e": e,
        "i": i,
        "pi": pi,
        "sqrt2": two.sqrt,
        "cbrt2": lambda: (two.log_l() / 3).exp(),
        "golden_ratio": lambda: (1 + const_int(5).sqrt()) / 2,
        "gelfond_e_pi": lambda: pi().exp(),
        "cardano_cubic": lambda: (
            ((half + rad).log_l() / 3).exp() - ((rad - half).log_l() / 3).exp()
        ),
    }
    if name in builds:
        expr = builds[name]()
    else:
        try:
            q = Fraction(str(target))
        except (ValueError, ZeroDivisionError):
            return TargetVerdict("UNKNOWN", "unrecognized constant")
        expr = ScalarExpr.lift(q)
    artifact = expr.to_ir().lower()
    return TargetVerdict(
        "FINITE",
        f"construction with {artifact.tree_internals} tree gates",
        0,
        artifact.dag_size,
        expr,
    )


def khovanskii_bound(s):
    if s < 0:
        raise ValueError("negative circuit size")
    return 1 if not s else 2 ** (s * (2 * s - 1)) * (2 * s + 1) ** (2 * s)


def check_rule4_impossibility(
    target, *, language=None, n_positive_real_zeros=None, R=10.0, samples=512
):
    name = _name(target)
    theorem = None
    if name in (
        "erf",
        "erfc",
        "gaussian_integral",
        "ei",
        "li",
        "si",
        "ci",
        "fresnel_s",
        "fresnel_c",
    ):
        theorem = "Liouville elementary-antiderivative obstruction"
    elif name in ("airy_ai", "airy_bi", "bessel_jn") or re.fullmatch(
        r"bessel_j_?\d+", name
    ):
        theorem = "Picard-Vessiot differential Galois group SL(2,C)"
    elif name == "painleve_i":
        theorem = "irreducibility of the first Painlevé equation"
    elif name in ("gamma", "log_gamma", "riemann_zeta"):
        theorem = "Hölder hypertranscendence of Gamma" + (
            " and the zeta functional equation" if name == "riemann_zeta" else ""
        )
    real = language == "real_cut_free_eml" or (
        language is None and (n_positive_real_zeros is not None or callable(target))
    )
    if real and name in ("sin", "cos", "tan"):
        theorem = "unbounded positive real zeros of the global periodic target"
    if theorem:
        return TargetVerdict("IMPOSSIBLE_INFINITE_SIZE", theorem, math.inf)
    if real and (n_positive_real_zeros is not None or callable(target)):
        count = n_positive_real_zeros or 0
        if count < 0:
            raise ValueError("negative zero count")
        observed = callable(target)
        if observed:
            if not math.isfinite(R) or R <= 0 or samples < 2:
                raise ValueError("invalid probe interval")
            previous, changes = None, 0
            for x in np.linspace(0, R, samples + 2)[1:-1]:
                y = float(target(x))
                if not math.isfinite(y):
                    previous = None
                elif y != 0:
                    changes += previous is not None and (previous < 0) != (y < 0)
                    previous = y
            count = max(changes, count)
        size = 0
        while count > khovanskii_bound(size):
            size += 1
        return TargetVerdict(
            "SAMPLED_LOWER_BOUND" if observed else "LOWER_BOUND",
            f"{count} distinct zeros assuming a continuous nonzero target",
            size,
        )
    return check_constant_constructibility(target)


@dataclass(frozen=True)
class LawAudit:
    novelty: Rule1Verdict
    complexity: Rule2Verdict
    transfer: TransferMatrixReport

    @property
    def admitted(self):
        return (
            self.novelty.admitted
            and self.complexity.admitted
            and self.transfer.holds_in["complex_principal"]
        )


class AntiCirclePipeline:
    def __init__(self, basis=(), dag_budget=64):
        self.basis, self.dag_budget = tuple(basis), dag_budget

    def audit_law(self, lhs, rhs, *, known_macros=()):
        return LawAudit(
            check_rule1_lawvere_quotient(lhs, rhs, self.basis),
            check_rule2_dag_complexity(
                lhs, rhs, self.dag_budget, known_macros=known_macros
            ),
            check_rule3_model_transfer(lhs, rhs),
        )

    audit_target = staticmethod(check_rule4_impossibility)
