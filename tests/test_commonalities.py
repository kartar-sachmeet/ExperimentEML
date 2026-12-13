import cmath
from fractions import Fraction
import math
from time import perf_counter

import pytest

from eml import compact as C
from eml.canonical import serialize
from eml.commonalities import ModelSpec, default_catalog, mine_commonalities
from eml.tree import Leaf
from eml_core_rs import analyze_commonalities_bytes, dag_godel_decode_bytes, eval_tree_exact_bytes


@pytest.mark.parametrize("x,y,z", [(.31, .73, 1.21), (.17, .56, .93), (.48, .81, 1.38)])
def test_all_catalog_outputs(x, y, z):
    exp, sqrt, pi = math.exp, math.sqrt, math.pi
    target = {
        "qm_unitary_phase": cmath.exp(1j*x),
        "qm_bose_planck": 1 / math.expm1(x),
        "qm_fermi_dirac": 1 / (exp(x)+1),
        "qm_gaussian_wavepacket": exp(-x*x/(2*y)),
        "qm_weyl_commutator_phase": cmath.exp(1j*x*y),
        "gr_lorentz_cosh": math.cosh(x), "gr_lorentz_sinh": math.sinh(x),
        "gr_schwarzschild_redshift": sqrt(1-x/y),
        "gr_hawking_thermal": 1 / math.expm1(8*pi*x*y),
        "gr_metric_log_volume": math.log(sqrt(x)),
        "const_planck_length": sqrt(x*y/z**3), "const_planck_mass": sqrt(x*z/y),
        "const_schwarzschild_radius": 2*y*x/z**2, "const_fine_structure": x*x/(y*z),
        "const_hawking_temp": x*z**3/(8*pi*y),
        "quat_basis_I": (1j*x, -1j*y), "quat_basis_J": (y, -x),
        "quat_basis_K": (1j*y, 1j*x), "quat_basis_neg_K": (-1j*y, -1j*x),
        "quat_norm_sq": x*x+y*y+z*z+1, "quat_su2_rotor": (math.cos(x/2), math.sin(x/2)),
        "sm_boltzmann_factor": exp(-x/y), "sm_partition_lse": math.log(exp(x)+exp(y)),
        "sm_logistic_sigmoid": 1/(1+exp(-x)),
        "sm_heat_kernel_1d": exp(-x*x/(4*y))/sqrt(4*pi*y),
    }
    catalog = default_catalog()
    assert {m.name for m in catalog} == target.keys()
    for m in catalog:
        values = []
        for tree in m.trees:
            vals, _, bad, _ = eval_tree_exact_bytes(serialize(tree), [x], [y], [z])
            assert not bad[0], m.name
            values.append(vals[0])
        expected = target[m.name]
        assert values == pytest.approx(expected if isinstance(expected, tuple) else (expected,),
                                       abs=1e-11, rel=1e-10), m.name


def test_compression_domains_and_discovery():
    start = perf_counter()
    r = mine_commonalities(top_k=200)
    assert perf_counter() - start < .2
    assert r.overall.gate_reduction > Fraction(2, 5)
    assert r.overall.individual_dag_size == sum(r.model_dag_sizes)
    assert r.overall.joint_dag_size < sum(d.joint_dag_size for d in r.per_domain.values())
    for a, row in r.domain_matrix.items():
        assert r.per_domain[a].gate_reduction > 0
        for b, metrics in row.items():
            assert metrics == r.domain_matrix[b][a]
            assert 0 < metrics.mean_jaccard < 1
            assert metrics.mean_shared_gates > 0
    for label, models in [
        ("thermal/Fermi/Hawking/Sigmoid occupation", {"gr_hawking_thermal", "qm_bose_planck", "sm_logistic_sigmoid"}),
        ("Wick-rotated rotor/rapidity argument", {"gr_lorentz_sinh", "gr_lorentz_cosh", "qm_unitary_phase", "quat_su2_rotor"}),
        ("Buckingham-Pi power-monomial", {m.name for m in r.catalog if m.domain == "physical_constants"}),
        ("quaternion mirrored-branch spinor factor", {"quat_basis_I", "quat_basis_J", "quat_basis_K", "quat_su2_rotor"}),
    ]:
        assert any(models.issubset(m["interpretations"].get(label, ())) for m in r.motifs), label
    q = r.within_domain_invariants("quaternions")
    assert q["shared_gates"] > 0 and q["kernels"]
    constants = r.within_domain_invariants("physical_constants")
    assert constants["motifs"]
    assert all(set(constants["models"]).issubset(m["model_names"]) for m in constants["motifs"])
    assert r.within_domain_invariants(["quantum_mechanics", "general_relativity"])["shared_gates"] > 0
    assert {"pi", "-1"}.issubset(k["gadget"] for k in r.kernels)
    for k in r.kernels:
        assert dag_godel_decode_bytes(int(k["dag_godel_hex"], 16)).hex() == k["tree_hex"]


def test_macro_union_and_matrix_fast_path():
    i = serialize(C.i_compact_tree())
    inputs = [(i, b'\x08'), (b'\x08',)]
    r = analyze_commonalities_bytes(inputs)
    joint = r["joint_dag_size"]
    assert joint > 2
    assert r["model_dag_sizes"] == [joint]*2
    assert r["model_tree_internals"] == [len(i)-1, (len(i)-1)//2]
    assert r["pairwise_shared"] == [joint]*4
    assert [k["tree_hex"] for k in r["kernels"]] == [i.hex()]
    assert analyze_commonalities_bytes(inputs, top_k=0) == dict(r, motifs=[], kernels=[])


def test_domain_pair_means_and_leaf_only_models():
    from eml.ladder import E

    def model(name, domain, tree):
        return ModelSpec(name, domain, "", "", (tree,))

    x, y = Leaf(1), Leaf(2)
    r = mine_commonalities([model("a", "A", E(x)), model("b", "A", E(E(x))), model("c", "B", E(y))], top_k=0)
    assert r.per_domain["A"].compression_ratio == Fraction(3, 2)
    assert r.domain_matrix["A"]["A"].mean_jaccard == Fraction(1, 2)
    assert r.domain_matrix["A"]["B"].mean_shared_gates == 0
    leaf = mine_commonalities([model("a", "A", x), model("b", "A", y)])
    assert leaf.overall.gate_reduction == 0 and leaf.domain_matrix["A"]["A"].mean_jaccard == 1


@pytest.mark.parametrize("inputs", [[], [[]], [[b'']], [[b'\xff']], [[b'\x09']], [[b'\x01\x02']]])
def test_invalid_inputs(inputs):
    for limit in [0, 3]:
        with pytest.raises(ValueError):
            analyze_commonalities_bytes(inputs, top_k=limit)


def test_distinct_and_repeated_holes_with_disjoint_exact_gates():
    # E(E(x,1),x) shares its skeleton with the y version but no gates.
    repeated_x = bytes([255, 255, 1, 0, 1])
    repeated_y = bytes([255, 255, 2, 0, 2])
    distinct_x = bytes([255, 255, 1, 0, 2])
    distinct_y = bytes([255, 255, 2, 0, 1])
    inputs = [repeated_x, repeated_y, distinct_x, distinct_y]
    r = analyze_commonalities_bytes(inputs)
    assert r["kernels"] == []  # Only one-gate exact kernels would qualify.
    assert r["pairwise_shared"][:4] == [2, 0, 1, 0]
    assert [(m["pattern"], m["models"]) for m in r["motifs"]] == [
        ("E(E(#0,1),#0)", [0, 1]), ("E(E(#0,1),#1)", [2, 3]),
    ]


def test_invariants_survive_top_k_truncation():
    r = mine_commonalities(top_k=0)
    assert not r.motifs and not r.kernels
    both = r.within_domain_invariants(("quantum_mechanics", "general_relativity"))
    assert both["exact_gates"] == [{"tree_hex": "ff0000", "gadget": "e"}]
    assert r.within_domain_invariants("physical_constants")["shared_gates"] == 0
    quaternion = r.within_domain_invariants("quaternions")
    assert {"e", "e^e", "-1"}.issubset(g["gadget"] for g in quaternion["exact_gates"])
