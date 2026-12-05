"""Torch integrators and duck-typed molecular dynamics drivers."""
from __future__ import annotations

from eml_integrators import symplectic_step


def _gradient(q, energy_fn, *, create_graph=False):
    import torch

    x = q.detach().requires_grad_(True)
    energy = energy_fn(x)
    # The zero term also supports constant energies.
    return torch.autograd.grad(energy + 0 * x.sum(), x, create_graph=create_graph)[0]


def _fg4a_step(q, p, energy_fn, dt, inv_mass, initial_grad=None):
    import torch

    inv_mass = torch.as_tensor(inv_mass, dtype=q.dtype, device=q.device)
    with torch.enable_grad():
        if initial_grad is None:
            initial_grad = _gradient(q, energy_fn)
        p = p.detach() - (dt / 6) * initial_grad
        midpoint = (q.detach() + (dt / 2) * inv_mass * p).requires_grad_(True)
        energy = energy_fn(midpoint)
        grad = torch.autograd.grad(
            energy + 0 * midpoint.sum(), midpoint, create_graph=True
        )[0]
        squared_force = (grad.square() * inv_mass).sum()
        force_gradient = torch.autograd.grad(
            squared_force + 0 * midpoint.sum(), midpoint
        )[0]
    # The middle kick integrates V - dt²/48 * grad(V)^T M^-1 grad(V).
    p = p - (2 * dt / 3) * grad.detach() + (dt**3 / 72) * force_gradient
    q = midpoint.detach() + (dt / 2) * inv_mass * p
    with torch.enable_grad():
        final_grad = _gradient(q, energy_fn)
    return q, p - (dt / 6) * final_grad, final_grad


def fg4a_step_torch(q, p, energy_fn, dt, inv_mass=1.0):
    """Take one Chin FG-4A step using an autodiff HVP.

    A standalone step evaluates three forces and one HVP. Use the MD driver's
    run method to reuse the endpoint force across consecutive steps.
    Inverse masses are scalar or diagonal, broadcastable to q.
    """
    q, p, _ = _fg4a_step(q, p, energy_fn, dt, inv_mass)
    return q, p


def symplectic_step_torch(q, p, energy_fn, dt, scheme="EML-5S", inv_mass=1.0):
    """Advance Torch positions and momenta with a scalar potential."""
    import torch

    with torch.enable_grad():
        return symplectic_step(
            q.detach(), p.detach(), dt, lambda x: _gradient(x, energy_fn),
            inv_mass=torch.as_tensor(inv_mass, dtype=q.dtype, device=q.device), scheme=scheme,
        )


class EMLMolecularDynamics:
    """Advance unconstrained ASE-style atoms with calculator forces."""

    def __init__(self, atoms, timestep, scheme="EML-5S"):
        self.atoms = atoms
        self.timestep = timestep
        self.scheme = scheme

    def step(self):
        atoms = self.atoms

        def gradient(q):
            atoms.set_positions(q)
            return -atoms.get_forces()

        q, p = symplectic_step(
            atoms.get_positions(), atoms.get_momenta(), self.timestep, gradient,
            inv_mass=1 / atoms.get_masses()[:, None], scheme=self.scheme,
        )
        atoms.set_positions(q)
        atoms.set_momenta(p)

    def run(self, steps):
        for _ in range(steps):
            self.step()


class FG4AMolecularDynamics:
    """Advance ASE-style atoms with a differentiable Torch energy callable.

    A force-only ASE calculator does not expose the HVP required by FG-4A.
    The callable receives CPU float64 positions in the atoms' length units.
    """

    def __init__(self, atoms, timestep, energy_fn):
        self.atoms = atoms
        self.timestep = timestep
        self.energy_fn = energy_fn

    def step(self):
        self.run(1)

    def run(self, steps):
        import torch

        if steps <= 0:
            return
        atoms = self.atoms
        q = torch.as_tensor(atoms.get_positions(), dtype=torch.float64)
        p = torch.as_tensor(atoms.get_momenta(), dtype=torch.float64)
        inv_mass = torch.as_tensor(atoms.get_masses(), dtype=q.dtype).reciprocal()[:, None]
        grad = None
        for _ in range(steps):
            q, p, grad = _fg4a_step(q, p, self.energy_fn, self.timestep, inv_mass, grad)
        atoms.set_positions(q.detach().numpy())
        atoms.set_momenta(p.detach().numpy())
