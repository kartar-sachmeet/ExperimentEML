from pathlib import Path
import subprocess

import numpy as np
import pytest
from scipy.integrate import solve_ivp
import torch

from benchmark_mlip_and_hmc import benchmark_trotter, effective_sample_size, schedule_unitary
from eml_integrators import get_scheme, symplectic_step, trotter_step_matrix, verify_order_float
from mlip_integrator import (
    EMLMolecularDynamics, FG4AMolecularDynamics, fg4a_step_torch, symplectic_step_torch,
)
from trotter_adapters import PennyLaneEMLTrotter, QiskitEMLProductFormula, trotter_schedule


@pytest.mark.parametrize("scheme", ["EML-4S", "EML-RKN-4S", "EML-5S", "EML-6S", "EML-O6-9S"])
def test_bch_order_residual(scheme):
    assert verify_order_float(scheme)["order_residual_f64"] < 5e-15


def _anharmonic(q):
    return (0.5*q.square() + 0.25*q**4).sum()


def test_fg4a_convergence_and_energy():
    q0 = torch.tensor([0.8, -0.6], dtype=torch.float64)
    p0 = torch.tensor([0.2, 0.4], dtype=torch.float64)
    inverse = torch.tensor([0.7, 1.3], dtype=torch.float64)

    def derivative(_, state):
        q, p = np.split(state, 2)
        return np.r_[inverse.numpy() * p, -q - q**3]

    initial = torch.cat((q0, p0)).numpy()
    reference = solve_ivp(derivative, (0, 2), initial, method="DOP853",
                          rtol=3e-14, atol=3e-15).y[:, -1]

    def total_energy(q, p):
        return float(_anharmonic(q) + 0.5 * (inverse * p.square()).sum())

    errors, drifts = [], []
    for steps in (20, 40, 80):
        q, p = q0, p0
        drift = 0
        for _ in range(steps):
            q, p = fg4a_step_torch(q, p, _anharmonic, 2 / steps, inverse)
            drift = max(drift, abs(total_energy(q, p) - total_energy(q0, p0)))
        drifts.append(drift)
        errors.append(np.linalg.norm(torch.cat((q, p)).numpy() - reference))
    assert np.all((np.array(errors[:-1]) / errors[1:] > 15))
    assert np.all((np.array(errors[:-1]) / errors[1:] < 17))
    assert drifts[0] < 1e-6
    assert drifts[-1] < drifts[0] / 200


@pytest.mark.parametrize("scheme", ["EML-5S", "EML-RKN-4S"])
def test_torch_splitting(scheme):
    q = torch.tensor([0.8, -0.6], dtype=torch.float64, requires_grad=True)
    p = torch.tensor([0.2, 0.4], dtype=torch.float64)
    with torch.no_grad():
        result = symplectic_step_torch(q, p, _anharmonic, 0.1, scheme, 0.5)
    expected = symplectic_step(q.detach().numpy(), p.numpy(), 0.1,
                               lambda x: x + x**3, scheme=scheme, inv_mass=0.5)
    np.testing.assert_allclose(np.asarray([x.numpy() for x in result]), expected, atol=1e-15, rtol=0)


class AtomsStub:
    def __init__(self):
        self.positions = np.array([[0.8, 0.2, 0.3], [0.1, -0.2, 0.3]])
        self.momenta = np.full((2, 3), 0.32)
        self.masses = np.array([1., 2.])
        self.force_calls = 0

    def get_positions(self):
        return self.positions.copy()

    def set_positions(self, q):
        self.positions = q.copy()

    def get_momenta(self):
        return self.momenta.copy()

    def set_momenta(self, p):
        self.momenta = p.copy()

    def get_masses(self):
        return self.masses.copy()

    def get_forces(self):
        self.force_calls += 1
        q = self.positions
        return -q - q**3


def test_ase_duck_type():
    atoms = AtomsStub()
    q, p = torch.tensor(atoms.positions), torch.tensor(atoms.momenta)
    inv_mass = 1 / atoms.masses[:, None]
    expected = symplectic_step_torch(q, p, _anharmonic, 0.1, inv_mass=inv_mass)
    EMLMolecularDynamics(atoms, 0.1).step()
    np.testing.assert_allclose(atoms.positions, expected[0])
    np.testing.assert_allclose(atoms.momenta, expected[1])
    assert atoms.force_calls == 5


def test_fg4a_driver_reuses_force():
    atoms = AtomsStub()
    q, p = torch.tensor(atoms.positions), torch.tensor(atoms.momenta)
    inv_mass = torch.tensor(1 / atoms.masses[:, None])
    calls = 0

    def energy(x):
        nonlocal calls
        calls += 1
        return _anharmonic(x)

    FG4AMolecularDynamics(atoms, 0.1, energy).run(4)
    for _ in range(4):
        q, p = fg4a_step_torch(q, p, _anharmonic, 0.1, inv_mass)
    assert calls == 9
    np.testing.assert_allclose(atoms.positions, q, rtol=0, atol=1e-15)
    np.testing.assert_allclose(atoms.momenta, p, rtol=0, atol=1e-15)


def test_trotter_schedule():
    a = np.diag([1., -1.])
    b = np.array([[0., 1.], [1., 0.]])
    scheme, dt, reps = "EML-5S", 0.25, 3
    schedule = trotter_schedule(scheme, dt, reps)
    assert len(schedule) == 2 * reps * get_scheme(scheme).stages + 1
    assert all(left[0] != right[0] for left, right in zip(schedule, schedule[1:]))
    assert schedule[10] == ("A", 2 * get_scheme(scheme).a[0] / reps * dt)
    expected = np.linalg.matrix_power(trotter_step_matrix(a, b, dt / reps, scheme=scheme), reps)
    assert np.linalg.norm(schedule_unitary(a, b, schedule) - expected, ord=2) < 1e-13
    with pytest.raises(ValueError):
        trotter_schedule(scheme, dt, 0)


def test_quantum_matrix_errors():
    rows = {(row["model"], row["scheme"]): row["spectral_norm_err"] for row in benchmark_trotter()}
    assert 0 < rows["tfim_8q_2x4", "EML-5S"] < rows["tfim_8q_2x4", "SUZUKI-4"]
    assert 0 < rows["heisenberg_6q_open", "EML-5S"] < 0.01
    assert 0 < rows["heisenberg_6q_open", "SUZUKI-4"] < 0.02


def test_ess():
    rng = np.random.default_rng(5)
    iid = rng.normal(size=8000)
    correlated = iid.copy()
    for i in range(1, len(iid)):
        correlated[i] += 0.9 * correlated[i-1]
    assert 7000 < effective_sample_size(iid) <= 8000
    assert 250 < effective_sample_size(correlated) < 650
    assert effective_sample_size(np.ones(100)) == 0


def test_c99(tmp_path):
    source = tmp_path / "check.c"
    source.write_text("""
#include <math.h>
#include "eml_integrators.h"
static void gradient(const double *q, double *out, size_t n, void *ctx) {
    (void)ctx;
    for (size_t i = 0; i < n; ++i) out[i] = q[i];
}
int main(void) {
    const eml_splitting_scheme_t *schemes[] = {
        &EML_SCHEME_4S, &EML_SCHEME_RKN_4S, &EML_SCHEME_5S,
        &EML_SCHEME_6S, &EML_SCHEME_O6_9S
    };
    for (size_t s = 0; s < sizeof schemes / sizeof *schemes; ++s) {
        double q = 1, p = 0, buffer;
        for (int i = 0; i < 100; ++i)
            eml_symplectic_step(&q, &p, &buffer, 1, 0.05, 1, gradient, NULL, schemes[s]);
        if (fabs(q - cos(5.0)) + fabs(p + sin(5.0)) > 1e-6) return 1;
    }
    return 0;
}
""")
    binary = tmp_path / "check"
    compiled = subprocess.run(
        ["gcc", "-O2", "-std=c99", "-Wall", "-Wextra", "-I", str(Path(__file__).parent),
         str(source), "-lm", "-o", str(binary)], check=True, capture_output=True, text=True,
    )
    assert not compiled.stderr
    subprocess.run([str(binary)], check=True)


def test_qiskit_adapter():
    pytest.importorskip("qiskit")
    from qiskit.circuit.library import PauliEvolutionGate
    from qiskit.quantum_info import Operator, SparsePauliOp

    a = SparsePauliOp(["ZI", "IZ", "II"], [0.7, -0.2, 0.3])
    b = SparsePauliOp(["XX"], [0.8])
    gate = PauliEvolutionGate([a, b], time=0.25, synthesis=QiskitEMLProductFormula(reps=2))
    expected = schedule_unitary(a.to_matrix(), b.to_matrix(), trotter_schedule("EML-5S", 0.25, 2))
    np.testing.assert_allclose(Operator(gate.definition).data, expected, rtol=0, atol=1e-13)


def test_pennylane_adapter():
    qml = pytest.importorskip("pennylane")
    with qml.queuing.AnnotatedQueue() as queue:
        a, b = qml.Z(0), qml.X(0)
        operation = PennyLaneEMLTrotter(reps=2)(a, b, 0.25)
    assert list(queue.queue) == [operation]
    expected = schedule_unitary(qml.matrix(a), qml.matrix(b), trotter_schedule("EML-5S", -0.25, 2))
    np.testing.assert_allclose(qml.matrix(operation), expected, rtol=0, atol=1e-13)



def test_real_ase_atoms():
    ase = pytest.importorskip("ase")
    from ase.calculators.calculator import Calculator, all_changes

    class Anharmonic(Calculator):
        implemented_properties = ["forces"]

        def calculate(self, atoms=None, properties=("forces",), system_changes=all_changes):
            super().calculate(atoms, properties, system_changes)
            q = atoms.get_positions()
            self.results["forces"] = -q - q**3

    stub = AtomsStub()
    atoms = ase.Atoms("He2", positions=stub.positions, masses=stub.masses,
                     momenta=stub.momenta, calculator=Anharmonic())
    EMLMolecularDynamics(stub, 0.1).run(2)
    EMLMolecularDynamics(atoms, 0.1).run(2)
    np.testing.assert_allclose(atoms.get_positions(), stub.positions, rtol=0, atol=1e-15)
    np.testing.assert_allclose(atoms.get_momenta(), stub.momenta, rtol=0, atol=1e-15)
