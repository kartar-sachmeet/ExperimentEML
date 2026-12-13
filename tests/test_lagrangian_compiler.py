import math

import numpy as np
import pytest
import sympy as sp

from eml import lagrangian_compiler as lc


def test_indexed_jets_reverse_forward_and_poisson():
    q, p = lc.var(7, "angle"), lc.var(141, "momentum")
    assert lc.var(141, "momentum") is p
    assert 0 * p is lc.ExprN(0) and q - q is lc.ExprN(0)
    H = p**2 / 2 + q**2 / 2
    assert lc.grad(H, (q, p)) == (q, p)
    assert lc.hessian(H, (q, p)).data.tolist() == [
        [lc.ExprN(1), lc.ExprN(0)],
        [lc.ExprN(0), lc.ExprN(1)],
    ]
    assert lc.poisson_bracket(q, H, [q], [p]) is p
    for f in [
        q.eml(p),
        q.exp(),
        q.log_l(),
        q.sin(),
        q.cos(),
        q.sinh(),
        q.cosh(),
        q.sqrt(),
        q / p,
        q.inv(),
        q.sqr(),
    ]:
        for j, d in zip((q, p), lc.grad(f, (q, p))):
            assert (d - lc.diff(f, j)).simplify() is lc.ExprN(0)
    assert lc.diff(q**4, 7) is 4 * q**3


def test_indexed_wire_format_and_cut_exact_dag_evaluation():
    a, b, c, d, e, f = map(lc.var, [0, 1, 2, 3, 127, 300])
    expr = d.eml(f)
    raw = lc.lower_to_eml_dagn([lc.ExprN(1), a, b, c, d, e, f, expr, expr.eml(expr)])
    assert raw.serialized_outputs[:7] == (
        b"\x00",
        b"\x01",
        b"\x02",
        b"\x03",
        b"\xfe\x03",
        b"\xfe\x7f",
        b"\xfe\xac\x02",
    )
    assert raw.serialized_outputs[7] == b"\xff\xfe\x03\xfe\xac\x02"
    assert raw.dag_size == 2 and raw.tree_internals == 4
    from eml.tree_n import serialize_tree_n

    trees = raw.to_tree_n()
    assert trees[-1].left is trees[-1].right is trees[-2]
    assert tuple(map(serialize_tree_n, trees)) == raw.serialized_outputs
    vals = np.ones((5, 301), complex)
    vals[:, 3] = np.linspace(0.1, 0.6, 5)
    vals[:, 300] = 0.5 + 0.4j
    assert raw.eval_compiled(vals)[:, 7] == pytest.approx(
        np.exp(vals[:, 3]) - np.log(vals[:, 300])
    )
    for j in range(5):
        assert raw.eval_compiled(vals[j]) == pytest.approx(raw.eval_compiled(vals)[j])
    probes = lc.lower_to_eml_dagn([d.log_l(), lc.i(), lc.pi()])
    assert probes.eval_compiled({3: -1}) == pytest.approx(
        [-1j * math.pi, 1j, math.pi], abs=1e-12
    )
    assert probes.eval_compiled({3: [-1, -1]}) == pytest.approx(
        np.tile([-1j * math.pi, 1j, math.pi], (2, 1)), abs=1e-12
    )
    with pytest.raises(KeyError):
        probes.eval_compiled({})
    deep = expr
    for _ in range(20):
        deep = deep.eml(deep)
    dag = lc.lower_to_eml_dagn([deep])
    assert dag.tree_internals == 2**21 - 1 and dag.dag_size == 21


def test_tensors_general_offdiagonal_and_curvature():
    x, y, z = map(lc.var, range(3))
    # Euclidean plane in nonlinear sheared coordinates plus a spectator axis.
    metric = lc.Metric4D(
        [[1 + 4 * x**2, 2 * x, 0], [2 * x, 1, 0], [0, 0, 1]], [x, y, z]
    )
    identity = lc.einsum_n("ij,jk->ik", metric.metric, metric.inverse)
    assert all(
        identity[k].simplify() is lc.ExprN(int(k[0] == k[1]))
        for k in np.ndindex((3, 3))
    )
    assert metric.christoffel[1, 0, 0] is lc.ExprN(2)
    assert metric.kretschmann is lc.ExprN(0)
    diag = lc.einsum_n("ii->i", metric.metric)
    assert diag[0] is 1 + 4 * x**2


def test_schwarzschild_connection_curvature_and_killing_quantities():
    model = lc.science_catalog()["gr_schwarzschild_geodesic_4d"]
    t, r, theta, phi, ut, ur, uth, uph, rs, dt = model.variables
    g = model.metric
    assert all(v is lc.ExprN(0) for v in g.ricci.data.flat)
    assert (g.kretschmann - 12 * rs**2 / r**6).simplify() is lc.ExprN(0)
    curvature = lc.lower_to_eml_dagn([g.kretschmann], real=True)
    assert curvature.eval_compiled({"rs": 1, "r": 7})[0] == pytest.approx(
        12 / 7**6, abs=1e-11
    )
    s = model.system
    env = np.array([0.0, 8.0, np.pi / 2, 0, 1.2, 0.01, 0, 0.04, 1.0, 0.01])
    G = s.values("christoffel", env).real.reshape(4, 4, 4)
    assert G[1, 0, 0] == pytest.approx(7 / (2 * 8**3))
    assert G[0, 0, 1] == pytest.approx(1 / (2 * 8 * 7))
    assert G[1, 3, 3] == pytest.approx(-7)
    conserved = lambda: np.array(
        [s.values(k, env)[0].real for k in ("killing_energy", "angular_momentum")]
    )
    start = conserved()
    for _ in range(40):
        env[:8] = s.step(env).real
    np.testing.assert_allclose(conserved(), start, atol=1e-8, rtol=0)
    assert env[2] == pytest.approx(math.pi / 2) and env[6] == 0


def test_relativistic_precession_from_compiled_epicyclic_motion():
    s = lc.science_catalog()["gr_schwarzschild_geodesic_4d"].system
    M, R = 0.5, 8.0
    E = (1 - 2 * M / R) / math.sqrt(1 - 3 * M / R)
    L = math.sqrt(M * R / (1 - 3 * M / R))

    def radial_accel(r):
        env = [0, r, np.pi / 2, 0, E / (1 - 2 * M / r), 0, 0, L / r**2, 2 * M, 0.01]
        return s.values("rates", env)[5].real

    h = 0.001
    kappa = math.sqrt(-(radial_accel(R + h) - radial_accel(R - h)) / (2 * h))
    excess = 2 * math.pi * (L / R**2 / kappa - 1)
    assert excess > 0
    assert excess == pytest.approx(
        2 * math.pi * (1 / math.sqrt(1 - 6 * M / R) - 1), rel=1e-5
    )


def test_grassmann_gaussian_and_even_nilpotent_transfer():
    theta = [lc.GrassmannExpr.theta(4, j) for j in range(4)]
    bar0, psi0, bar1, psi1 = theta
    assert not (bar0 * bar0).coeffs
    assert not (bar0 * psi1 + psi1 * bar0).coeffs
    assert lc.exp_grassmann(bar0).coeffs == (1 + bar0).coeffs
    even = bar0 * psi0 + bar1 * psi1
    a = 1 + even
    assert lc.exp_grassmann(lc.log_grassmann(a)).coeffs == a.coeffs
    assert (lc.log_grassmann(a).eml(a) - (a - lc.log_grassmann(a))).coeffs == {}
    M = np.array([[1 + 2j, 3 - 1j], [2j, 4 + 0.5j]])
    form = sum(
        (
            bar * M[j, k] * psi
            for j, bar in enumerate([bar0, bar1])
            for k, psi in enumerate([psi0, psi1])
        ),
        0,
    )
    result = lc.berezin_integrate(lc.exp_grassmann(-form), [0, 1, 2, 3])
    assert complex(result[0].expr) == pytest.approx(np.linalg.det(M))
    assert lc.berezin_integrate(bar0 * psi0, [0, 1])[0] is lc.ExprN(-1)


def test_variational_equations_noether_energy_and_integrators():
    q, v, p, m, k, dt, acc = map(lc.var, range(7))
    L = m * v**2 / 2 - k * q**2 / 2
    ls = lc.compile_lagrangian(L, [q], [v], [acc])
    env = [1, 0.3, 0.6, 2.0, 3.0, 0.02, -1.5]
    assert ls.values("momenta", env) == pytest.approx([0.6])
    assert ls.values("forces", env) == pytest.approx([-3])
    assert ls.values("residuals", env) == pytest.approx([0], abs=1e-10)
    assert ls.values("energy", env) == pytest.approx([1.59])
    hs = lc.compile_hamiltonian(p**2 / (2 * m) + k * q**2 / 2, [q], [p], dt)
    p_half = 0.6 - 0.01 * 3
    q_next = 1 + 0.02 * p_half / 2
    assert hs.step(env) == pytest.approx([q_next, p_half - 0.01 * 3 * q_next])
    midpoint = lc.compile_hamiltonian(q * p, [q], [p], dt, method="rk2_midpoint")
    assert midpoint.step(env) == pytest.approx(
        [1 + 0.02 + 0.02**2 / 2, 0.6 * (1 - 0.02 + 0.02**2 / 2)]
    )
    with pytest.raises(ValueError, match="separable"):
        lc.compile_hamiltonian(q * p, [q], [p], dt)


def _roll(name, initial, steps):
    sys = lc.science_catalog()[name].system
    state = np.array(initial, float)
    trajectory = [state[:2].copy()]
    for _ in range(steps):
        state[:2] = sys.step(state).real
        trajectory.append(state[:2].copy())
    return np.array(trajectory)


def test_brusselator_clock_supercritical_cycle_and_turing_band():
    name = "chem_brusselator_clock"
    sys = lc.science_catalog()[name].system
    for b in (1.7, 2, 2.5):
        result = lc.analyze_emergence_bifurcation(
            sys, [1, b, 1, b, 0.04], diffusion=(1, 16)
        )
        assert result["trace"] == pytest.approx(b - 2, abs=1e-11)
        assert result["determinant"] == pytest.approx(1)
        assert result["hopf_candidate"] == (b == 2)
        assert result["oscillatory_instability"] == (b > 2)
        assert result["turing_instability"] == (b == 1.7)
        if b == 1.7:
            k2 = np.mean(result["unstable_k_squared"])
            J = sys.values("jacobian", [1, b, 1, b, 0.04]).real.reshape(2, 2)
            assert np.linalg.eigvals(J - k2 * np.diag([1, 16])).real.max() > 0
    u = _roll(name, [1.1, 2, 1, 2.5, 0.04], 1100)[:, 0]
    peaks = np.where((u[:-2] < u[1:-1]) & (u[1:-1] > u[2:]))[0] + 1
    assert len(peaks) >= 5
    assert np.ptp(u[-300:]) > 1.8
    assert np.ptp(u[peaks[-3:]]) < 0.01
    assert np.ptp(np.diff(peaks[-4:])) <= 2


def test_neuronal_spikes_and_conserved_ecological_hamiltonian():
    v = _roll("bio_fitzhugh_nagumo_neuron", [-1, 1, 0.5, 0.08, 0.7, 0.8, 0.08], 1400)[
        :, 0
    ]
    crossings = np.flatnonzero((v[:-1] < 1) & (v[1:] >= 1))
    assert len(crossings) >= 3 and v.min() < -1.8 and v.max() > 1.8
    assert np.ptp(np.diff(crossings)) <= 3
    env = [1.5, 0.8, 1.0, 1.0, 1.0, 1.0, 0.015]
    track = _roll("bio_lotka_volterra", env, 600)
    matrix = np.column_stack([track, np.tile(env[2:], (len(track), 1))])
    s = lc.science_catalog()["bio_lotka_volterra"].system
    H = s.values("hamiltonian", matrix)[:, 0].real
    np.testing.assert_allclose(
        H, track.sum(axis=1) - np.log(track).sum(axis=1), atol=1e-10
    )
    assert np.ptp(H) < 4e-5 and np.ptp(track[:, 0]) > 0.8


def test_static_catalog_and_cross_science_gate_evidence():
    models = lc.science_catalog()
    assert len(models) == 10 and all(m.compiled.dag_size > 0 for m in models.values())

    def value(n, args):
        return models[n].system.values("value", args)[0]

    assert value("phys_maxwell_f2", [1, 2, 3, -1, 0, 0.5]) == pytest.approx(
        (14 - 1.25) / 2
    )
    assert value("chem_eyring_arrhenius", [2, 1]) == pytest.approx(2 * math.exp(-0.5))
    assert value("bio_hill_allosteric_switch", [2, 1, 3]) == pytest.approx(8 / 9)
    morse = models["chem_morse_bond"].system
    assert morse.values("hamiltonian", [1.1, 0.2, 2, 3, 1.5, 1, 0.02]) == pytest.approx(
        [0.01 + 3 * (1 - math.exp(-0.15)) ** 2]
    )
    kepler = models["phys_kepler_2d"].system
    assert kepler.values("hamiltonian", [0.8, 0.6, 0.2, 0.3, 0.01]) == pytest.approx(
        [0.065 - 1]
    )
    report = lc.mine_science_commonalities()
    assert report["separate_dag_size"] == sum(
        m.compiled.dag_size for m in models.values()
    )
    assert (
        max(report["per_domain"].values())
        <= report["joint_dag_size"]
        < report["separate_dag_size"]
    )
    motifs = report["motifs"]
    assert (
        "bio_hill_allosteric_switch"
        in motifs[report["reference_kernels"]["Fermi-Dirac"]]
    )
    assert "bio_lotka_volterra" in motifs["generated logarithm"]
    assert {
        "chem_brusselator_clock",
        "bio_fitzhugh_nagumo_neuron",
        "phys_higgs_mexican_hat",
    } <= motifs["nonlinear square feedback"].keys()


def test_two_distinct_stable_equilibria_required_for_bistability():
    x, y = lc.var(0), lc.var(1)
    flow = lc.compile_ode_flow([x - x**3, -y], [x, y], 0.01)
    check = lc.analyze_emergence_bifurcation
    assert check(flow, [1, 0], equilibria=[[-1, 0]])["bistable"]
    assert not check(flow, [1, 0], equilibria=[[1, 0]])["bistable"]
    with pytest.raises(ValueError, match="equilibrium"):
        check(flow, [0.5, 0])


def test_native_treen_interoperability_and_optional_shared_gate_crosscheck():
    from eml.tree_n import eval_dagn_batch

    model = lc.science_catalog()["chem_eyring_arrhenius"].compiled
    env = np.array([[1.0, 0.5], [2.0, 1.0]])
    np.testing.assert_allclose(
        eval_dagn_batch(model.serialized_outputs, env), model.eval_compiled(env)
    )
    result = lc.mine_science_commonalities(native=True)
    assert result["native_gate_sets"]["joint_dag_size"] == result["joint_dag_size"]
    assert (
        "chem_eyring_arrhenius"
        in result["motifs"][result["reference_kernels"]["thermal Boltzmann weight"]]
    )


def test_higgs_vacua_and_exact_lotka_volterra_first_integral():
    catalog = lc.science_catalog()
    higgs = catalog["phys_higgs_mexican_hat"]
    x, p, mu, lam, dt = higgs.variables
    energy = higgs.system.groups["hamiltonian"][0]
    well = mu / (2 * lam).sqrt()
    restoring = lc.diff(lc.diff(energy, x), x)
    for vacuum in (well, -well):
        assert lc.diff(energy, x).subs({x: vacuum}).simplify() is lc.ExprN(0)
        assert (restoring.subs({x: vacuum}) - 4 * mu**2).simplify() is lc.ExprN(0)
    assert restoring.subs({x: 0}) is -2 * mu**2
    ecology = catalog["bio_lotka_volterra"]
    H = ecology.system.groups["hamiltonian"][0]
    rates = ecology.system.groups["rates"]
    Hdot = sum(a * b for a, b in zip(lc.grad(H, ecology.variables[:2]), rates))
    assert Hdot.simplify() is lc.ExprN(0)
