"""Cross-model sharing in pure EML circuits, counted after compact-i expansion."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from pathlib import Path
import sys

from eml import compact as C
from eml import ladder
from eml.canonical import serialize
from eml.circuit import Circuit
from eml.constants import log_template
from eml.quat_tree import pure_i_pair, pure_j_mirror
from eml.tree import Node, Leaf

_native_dir = str(Path(__file__).resolve().parents[1] / "eml-core-rs")
if _native_dir not in sys.path:
    sys.path.insert(0, _native_dir)
from eml_core_rs import analyze_commonalities_bytes


@dataclass(frozen=True)
class ModelSpec:
    name: str
    domain: str
    description: str
    formula_human: str
    trees: tuple[Node, ...]


def default_catalog() -> list[ModelSpec]:
    x, y, z = map(Leaf, (1, 2, 3))
    exp, mul, div = ladder.E, C.mul_tree, C.div_tree
    sqrt, sq, cube = C.sqrt_tree, C.square_tree, C.cube_tree
    inv, pos, neg = C.reciprocal_tree, C.plus_one_tree, C.dec_tree
    one, two, four = Leaf(0), C.two_nine_tree(), C.nat_tree(4)
    pi = C.pi_compact_tree()
    eight_pi = mul(C.nat_tree(8), pi)
    ix = mul(C.i_compact_tree(), x)
    I, J = pure_i_pair(), pure_j_mirror()
    half = div(x, two)
    catalog = []

    def group(domain, rows):
        for name, description, formula, trees in rows:
            outputs = trees if isinstance(trees, tuple) else (trees,)
            catalog.append(ModelSpec(name, domain, description, formula, outputs))

    group("quantum_mechanics", [
        ("qm_unitary_phase", "U(1) time evolution", "exp(i*x)", exp(ix)),
        ("qm_bose_planck", "Bose–Einstein occupation", "1/(exp(x)-1)", inv(neg(exp(x)))),
        ("qm_fermi_dirac", "Fermi–Dirac occupation", "1/(exp(x)+1)", inv(pos(exp(x)))),
        ("qm_gaussian_wavepacket", "Harmonic oscillator envelope", "exp(-x²/(2y))", C.exp_neg_tree(div(sq(x), mul(two, y)))),
        ("qm_weyl_commutator_phase", "Heisenberg–Weyl phase", "exp(i*x*y)", exp(mul(ix, y))),
    ])
    group("general_relativity", [
        ("gr_lorentz_cosh", "Lorentz boost time component", "cosh(x)", C.cosh_tree(x)),
        ("gr_lorentz_sinh", "Lorentz boost space component", "sinh(x)", C.sinh_tree(x)),
        ("gr_schwarzschild_redshift", "Schwarzschild lapse", "sqrt(1-x/y)", sqrt(C.subtract_tree(one, div(x, y)))),
        ("gr_hawking_thermal", "Horizon occupation", "1/(exp(8πxy)-1)", inv(neg(exp(mul(eight_pi, mul(x, y)))))),
        ("gr_metric_log_volume", "Log metric volume density", "ln(sqrt(x))", C.ln_tree(sqrt(x))),
    ])
    group("physical_constants", [
        ("const_planck_length", "Planck length (x=ℏ, y=G, z=c)", "sqrt(x*y/z³)", sqrt(div(mul(x, y), cube(z)))),
        ("const_planck_mass", "Planck mass (x=ℏ, y=G, z=c)", "sqrt(x*z/y)", sqrt(div(mul(x, z), y))),
        ("const_schwarzschild_radius", "Schwarzschild radius (x=M, y=G, z=c)", "2yx/z²", div(mul(two, mul(y, x)), sq(z))),
        ("const_fine_structure", "Fine-structure constant in Gaussian units", "x²/(yz)", div(sq(x), mul(y, z))),
        ("const_hawking_temp", "Hawking temperature (x=ℏ, y=GM, z=c, k_B=1)", "xz³/(8πy)", div(mul(x, cube(z)), mul(eight_pi, y))),
    ])
    pairs = [(name, desc, formula, (p.left, p.right)) for name, desc, formula, p in [
        ("quat_basis_I", "Diagonal spinor action", "(iu,-iv)", I),
        ("quat_basis_J", "Mirrored spinor action", "(v,-u)", J),
        ("quat_basis_K", "Composition I @ J", "(iv,iu)", I @ J),
        ("quat_basis_neg_K", "Composition J @ I", "(-iv,-iu)", J @ I),
    ]]
    group("quaternions", pairs + [
        ("quat_norm_sq", "Hamilton norm with fourth component one", "x²+y²+z²+1", pos(C.add_real_tree(C.add_real_tree(sq(x), sq(y)), sq(z)))),
        ("quat_su2_rotor", "Half-angle SU(2) rotor", "(cos(x/2),sin(x/2))", (ladder.cos_z(half), ladder.sin_z(half))),
    ])
    group("statmech_and_ml", [
        ("sm_boltzmann_factor", "Gibbs weight", "exp(-x/y)", C.exp_neg_tree(div(x, y))),
        ("sm_partition_lse", "Log two-state partition function", "ln(exp(x)+exp(y))", C.ln_tree(C.add_real_tree(exp(x), exp(y)))),
        ("sm_logistic_sigmoid", "Two-level spin occupation", "1/(1+exp(-x))", inv(pos(C.exp_neg_tree(x)))),
        ("sm_heat_kernel_1d", "One-dimensional diffusion propagator", "exp(-x²/(4y))/sqrt(4πy)", div(C.exp_neg_tree(div(sq(x), mul(four, y))), sqrt(mul(mul(four, pi), y)))),
    ])
    return catalog


@dataclass(frozen=True)
class Compression:
    individual_dag_size: int
    joint_dag_size: int

    @property
    def compression_ratio(self):
        """Separate gates per joint gate. Empty (leaf-only) circuits have ratio 1."""
        return Fraction(self.individual_dag_size, self.joint_dag_size) if self.joint_dag_size else Fraction(1)

    @property
    def gate_reduction(self):
        return 1 - 1 / self.compression_ratio


@dataclass(frozen=True)
class DomainOverlap:
    pairs: int
    mean_jaccard: Fraction
    mean_shared_gates: Fraction


@dataclass
class CommonalityReport:
    catalog: tuple[ModelSpec, ...]
    model_dag_sizes: list[int]
    model_tree_internals: list[int]
    pairwise_shared: list[list[int]]
    overall: Compression
    per_domain: dict[str, Compression]
    domain_matrix: dict[str, dict[str, DomainOverlap]]
    kernels: list[dict]
    motifs: list[dict]
    _all_kernels: list[dict]
    _all_motifs: list[dict]
    _gate_sets: list[set[int]]
    _circuit: Circuit

    def ranked_kernels(self):
        """Iterate all ranked exact kernels, including those beyond display top_k."""
        return iter(self._all_kernels)

    def within_domain_invariants(self, domain):
        """Intersection across every model in one domain or a collection of domains."""
        domains = {domain} if isinstance(domain, str) else set(domain)
        if not domains or domains.difference(self.per_domain):
            raise ValueError("expected one or more catalog domains")
        ids = [i for i, m in enumerate(self.catalog) if m.domain in domains]
        names = {self.catalog[i].name for i in ids}
        intersection = set.intersection(*(self._gate_sets[i] for i in ids))
        trees = sorted(serialize(self._circuit.to_tree(i)).hex() for i in intersection)
        shared = [{"tree_hex": tree, "gadget": _constant_names().get(tree)} for tree in trees]
        return dict(models=sorted(names), shared_gates=len(shared), exact_gates=shared,
                    kernels=[k for k in self._all_kernels if names.issubset(k["model_names"])],
                    motifs=[m for m in self._all_motifs if names.issubset(m["model_names"])])


@cache
def _constant_names():
    gadgets = {"i": C.i_compact_tree(), "-i": C.neg_i_tree(), "pi": C.pi_compact_tree(),
               "-1": C.neg_one_tree(), "e": C.e_tree(), "e^e": C.ee_tree()}
    names = {serialize(tree).hex(): name for name, tree in gadgets.items()}
    for two in (C.two_tree(), C.two_nine_tree()):
        names[serialize(two).hex()] = "2"
    return names


def _motif_evidence(catalog):
    """Match whole gadget templates before attaching interpretations to bounded patterns."""
    from eml.macros import expand

    circuit = Circuit()
    gate_sets = []
    for model in catalog:
        roots = [circuit.from_tree(expand(t)) for t in model.trees]
        gate_sets.append({i for i in circuit.reachable(*roots) if not circuit.is_leaf(i)})

    x, y = Leaf(1), Leaf(2)
    exp = ladder.E(x)
    thermal = "thermal/Fermi/Hawking/Sigmoid occupation"
    rotor = "Wick-rotated rotor/rapidity argument"
    power = "Buckingham-Pi power-monomial"
    spinor = "quaternion mirrored-branch spinor factor"
    templates = [
        ("L(#0) log-bridge", log_template(x)), ("reciprocal", C.reciprocal_tree(x)),
        ("div", C.div_tree(x,y)), ("mul", C.mul_tree(x,y)), ("square", C.square_tree(x)),
        ("sqrt", C.sqrt_tree(x)), (thermal, C.reciprocal_tree(C.dec_tree(exp))),
        (thermal, C.reciprocal_tree(C.plus_one_tree(exp))),
        (thermal, C.reciprocal_tree(C.plus_one_tree(C.exp_neg_tree(x)))),
        (power, C.square_tree(x)), (power, C.cube_tree(x)),
        (power, C.div_tree(x,y)), (spinor, C.mul_tree(C.i_compact_tree(), x)),
        (spinor, C.mul_tree(C.neg_i_tree(), x)), (spinor, C.neg_global_tree(x)),
    ]
    def matches(t, i, bindings):
        if isinstance(t, Leaf):
            if t.id:
                return bindings.setdefault(t.id, i) == i
            return circuit.left[i] == -1
        return (not circuit.is_leaf(i) and matches(t.left, circuit.left[i], bindings)
                and matches(t.right, circuit.right[i], bindings))

    def pattern(i, depth, holes):
        left = circuit.left[i]
        if left == -1:
            return "1"
        if left <= -5:
            return f"@{-left-1}"
        if left < 0 or depth == 0:
            return f"#{holes.setdefault(i, len(holes))}"
        return f"E({pattern(left, depth-1, holes)},{pattern(circuit.right[i], depth-1, holes)})"

    nodes = set.union(*gate_sets)
    # A boost at argument t contains exp(t) in its denominator. The same
    # exponential becomes a rotation when the argument is imaginary.
    rotor_roots = set()
    boosts = (C.cosh_tree(x), C.sinh_tree(x))
    ix = C.mul_tree(C.i_compact_tree(), x)
    phases = (ladder.E(ix), ladder.E(C.mul_tree(ix, y)))
    for i in nodes:
        if any(matches(t, i, {}) for t in phases):
            rotor_roots.update((i, circuit.left[i]))
        for t in boosts:
            bindings = {}
            if matches(t, i, bindings):
                rotor_roots.add(circuit.eml(bindings[1], circuit.leaf(0)))
                # Both hyperbolic numerators exponentiate the product 2*t.
                numerator = C.mul_tree(C.two_nine_tree(), circuit.to_tree(bindings[1]))
                rotor_roots.add(circuit.from_tree(numerator))

    evidence = {}
    for i in nodes:
        labels = [label for label, t in templates if matches(t, i, {})]
        if i in rotor_roots:
            labels.append(rotor)
        if not labels:
            continue
        for depth in (2, 3, 4):
            support = evidence.setdefault(pattern(i, depth, {}), {})
            for label in labels:
                # Family labels describe the use of a matched gadget in context.
                names = {m.name for m, gates in zip(catalog, gate_sets) if i in gates
                         and (label != power or m.domain == "physical_constants")
                         and (label != spinor or m.domain == "quaternions")}
                if names:
                    support.setdefault(label, set()).update(names)
    return circuit, gate_sets, evidence


def mine_commonalities(catalog=None, *, top_k=25) -> CommonalityReport:
    """Rank shared kernels and cross-domain motifs. Diagonal means use distinct model pairs.

    Singleton domains have no within-domain pairs and zero means. Two empty
    internal-gate sets have Jaccard similarity one.
    """
    from operator import index
    top_k = index(top_k)
    models = tuple(default_catalog() if catalog is None else catalog)
    if not models or len({m.name for m in models}) != len(models) or top_k < 0:
        raise ValueError("expected nonempty catalog, unique names, and nonnegative top_k")
    inputs = [tuple(map(serialize, m.trees)) for m in models]
    # Retain full support for invariants even when the presentation limit is zero.
    raw = analyze_commonalities_bytes(inputs, top_k=sys.maxsize)
    sizes = raw["model_dag_sizes"]
    n = len(sizes)
    matrix = [raw["pairwise_shared"][i:i+n] for i in range(0, n*n, n)]
    groups = {}
    for i, m in enumerate(models):
        groups.setdefault(m.domain, []).append(i)
    per_domain, domain_matrix = {}, {}
    for domain, ids in groups.items():
        stats = analyze_commonalities_bytes([inputs[i] for i in ids], top_k=0)
        per_domain[domain] = Compression(sum(stats["model_dag_sizes"]), stats["joint_dag_size"])
        row = domain_matrix[domain] = {}
        for other, js in groups.items():
            pairs = combinations(ids, 2) if domain == other else product(ids, js)
            shared = count = 0
            jaccard = Fraction(0)
            for i, j in pairs:
                common = matrix[i][j]
                union = sizes[i] + sizes[j] - common
                count += 1
                shared += common
                jaccard += Fraction(common, union) if union else 1
            row[other] = DomainOverlap(count, jaccard / max(count, 1), Fraction(shared, max(count, 1)))

    circuit, gates, evidence = _motif_evidence(models)
    kernels, motifs = raw["kernels"], raw["motifs"]
    for record in kernels + motifs:
        support = [models[i] for i in record["models"]]
        record["model_names"] = [m.name for m in support]
        record["domains"] = sorted({m.domain for m in support})
    for k in kernels:
        k["gadget"] = _constant_names().get(k["tree_hex"])
    for m in motifs:
        m["interpretations"] = {label: sorted(names) for label, names in
                                 evidence.get(m["pattern"], {}).items()}
    return CommonalityReport(models, sizes, raw["model_tree_internals"], matrix,
                             Compression(sum(sizes), raw["joint_dag_size"]), per_domain,
                             domain_matrix, kernels[:top_k], [m for m in motifs if len(m["domains"]) > 1][:top_k],
                             kernels, motifs, gates, circuit)
