# eml-integrators 1.1.0

The legacy benchmark records the `CERTIFIED_ARB_256B` RKN-4S order-condition residual at the evaluated coefficient enclosure. The float64 BCH checks and the v1.1.0 benchmark results are `BOUNDED_FINITE_CHECK` evidence for the tested schemes and inputs.

Python with optional NumPy (`eml_integrators.py`) and header-only C99/C++ (`eml_integrators.h`) drop-in operator-splitting integrators for:
- **Hamiltonian Monte Carlo (HMC)** (Stan/PyMC/BlackJAX-style leapfrog replacement)
- **N-Body Orbital Mechanics & Molecular Dynamics**
- **Quantum Hamiltonian Simulation** (2D TFIM / Hubbard Trotterization)

## CPU wall time and accuracy

Run `python benchmark_wall_clock.py` with NumPy, SciPy and CPU Torch to regenerate [the measurements](wall_clock.json). Each configuration gets one untimed run and four timed runs in alternating forward and reverse order. Results use median wall seconds on a shared Intel Core i9-9980HK, with one numerical thread and float64 or complex128 arithmetic. The JSON retains all trials. Timing varies with contention.

- The 16 independent quartic oscillators use potential $q^2/2 + q^4/4$ per coordinate. Error is relative Euclidean error in final position and momentum at time 3 against DOP853. Every force, endpoint and autodiff HVP runs inside the timer. FG-4A reuses endpoint forces. HVPs are listed separately and cost real time even on the force-count frontier.
- The six-qubit Heisenberg chain uses spectral error at time 1 against the dense exponential. Timing includes both block eigendecompositions and all merged layers. Schedule construction, references and error scoring are outside the timer. FG-4A requires a force gradient and has no generic two-block schedule here.
- Gaussian HMC uses 16 diagonal precisions from 1 to 100, trajectory length 0.8 and a 31-force ceiling. Timing includes random draws, 64 burn-in transitions, 512 retained states and both endpoint energy evaluations per transition. Endpoint energies need no additional gradients. The minimum coordinate Geyer ESS includes repeats after rejection. ESS estimation is outside the timer. Timing repeats replay one seed, so they give no independent chain uncertainty estimate.

Each method fits as many whole steps as possible under each shared ceiling. Compare actual counts in the rows. Velocity Verlet and [OMF4 (4MN5FV)](https://arxiv.org/abs/hep-lat/0505020) merge adjacent kicks. [BM4](https://doi.org/10.1016/S0377-0427(01)00492-7) uses six kicks. Quantum Strang uses the existing ABA split. Each Pareto flag compares error against one cost across the whole workload. Target times are the fastest measured medians meeting each tolerance, with `null` for misses and no interpolation.

| Scheme | Oscillator ≤ 1e-6 (ms) | Heisenberg ≤ 1e-4 (ms) | Gaussian ESS/s |
| --- | ---: | ---: | ---: |
| Velocity Verlet | missed | — | 4.78 |
| Strang | — | 86.98 | — |
| PEFRL | 101.30 | 22.62 | 4.58 |
| OMF4 | 54.12 | 22.66 | 4.95 |
| BM4 | 101.15 | 22.89 | 4.96 |
| Suzuki-4 | — | 22.41 | — |
| EML-5S | 103.77 | 15.25 | 4.85 |
| EML-RKN-4S | 113.43 | 22.35 | 4.63 |
| FG-4A | 41.42 | — | 3.17 |

Dashes indicate untested combinations. FG-4A reached the oscillator target with 61 forces and 30 HVPs. EML-5S reached the quantum target with 81 layers. The quantum sweep was extended from 121 to 481 layers after all schemes missed 1e-5 at 121. Minimum ESS ranged from 20.74 to 21.23. Small throughput differences are inconclusive given the short chain and timing spread.

## Legacy benchmark results
Run `python benchmark_real_world.py` to reproduce [the legacy results](benchmark_results.json). HMC uses 18 gradient stages for Yoshida-4 and 20 for the other listed HMC schemes, excluding endpoint evaluations.

| Scheme | Order / Stages | Kepler $e=0.6$ (12k force evals, max $\|\Delta E/E_0\|$) | 20D Gaussian HMC (20 grad evals/traj, accept / mean $\|\Delta H\|$) | 8q 2D TFIM ($dt=0.25$, $\|U - U_{\text{exact}}\|_2$) |
| :--- | :---: | :---: | :---: | :---: |
| Velocity Verlet | 2 / 1 | `8.90e-5` | `98.5%` / `4.53e-2` | `1.90e-1` |
| Yoshida-4 | 4 / 3 | `1.58e-5` | `4.0%` / `8.59e+1` | `5.47e-2` |
| Suzuki-4 ($S_4$) | 4 / 5 | `3.29e-6` | `88.0%` / `2.44e-1` | `3.99e-3` |
| Omelyan PEFRL | 4 / 4 | `5.73e-6` | `99.5%` / `2.58e-2` | `4.15e-3` |
| **`EML-4S`** | **4 / 4** | `8.67e-6` | **`99.5%` / `2.42e-2`** | **`4.08e-3`** |
| **`EML-RKN-4S`** (`a0=47/250`) | **4 / 4** | **`4.25e-6`** *(1.35× vs PEFRL)* | **`99.5%` / `2.81e-2`** | `4.90e-3` |
| **`EML-5S`** | **4 / 5** | **`3.25e-6`** | **`100.0%` / `2.09e-2`** *(2.17× vs Verlet)* | **`4.52e-4`** *(8.84× vs Suzuki-4)* |
| Yoshida-6 | 6 / 7 | `1.36e-6` | — | `1.99e-3` |
| **`EML-O6-9S`** | **6 / 9** | **`6.69e-7`** *(2.04× vs Yoshida-6)* | — | **`9.74e-4`** *(2.04× vs Yoshida-6)* |

## Quick Start

### Python
```python
from eml_integrators import symplectic_step, hmc_step, trotter_step_matrix

# Classical N-body / MD
q, p = symplectic_step(q, p, dt=0.02, grad_v=grad_V, scheme="EML-RKN-4S")

# Hamiltonian Monte Carlo
q_next, accepted, dH = hmc_step(q, pot_and_grad, step_size=0.3, n_steps=4, scheme="EML-5S")

# Quantum Trotter step
U = trotter_step_matrix(H_a, H_b, dt=0.25, scheme="EML-5S")
```

### C99 / C++
```c
#include "eml_integrators.h"
eml_symplectic_step(q, p, grad_buf, dim, dt, inv_mass, my_grad_v, ctx, &EML_SCHEME_RKN_4S);
```

## PyTorch molecular dynamics

Install the Python modules with `pip install .`, or use `pip install '.[torch,ase]'` for Torch and ASE. The Torch functions take a callable that maps positions to a scalar potential energy. Inverse mass can be a scalar or a diagonal array broadcastable to the shape of the positions. The steps return numerical states without retaining an autograd trajectory.

```python
from mlip_integrator import (
    EMLMolecularDynamics, FG4AMolecularDynamics,
    fg4a_step_torch, symplectic_step_torch,
)

q_next, p_next = symplectic_step_torch(q, p, energy_fn, dt, scheme="EML-5S")
q_next, p_next = fg4a_step_torch(q, p, energy_fn, dt)
EMLMolecularDynamics(atoms, timestep=dt).run(100)
FG4AMolecularDynamics(atoms, timestep=dt, energy_fn=energy_fn).run(100)
```

The drivers accept unconstrained ASE-style atoms. EML uses calculator forces. FG-4A takes a Torch energy callable that must support second derivatives and use the same units as the atoms. A standalone FG-4A step evaluates three forces and one HVP. A continuous run of `n` steps evaluates `2n+1` forces and `n` HVPs by reusing each endpoint force as the next initial force.

Run `python benchmark_mlip_and_hmc.py` with NumPy, SciPy, and Torch to reproduce [the v1.1.0 results](v1_1_benchmark_results.json). The MLIP fixture uses a seeded, untrained radial neural potential with a smooth cutoff and 64 particles in a periodic 3D box. Runs cover total simulated time 2 at step sizes 0.1, 0.05, and 0.025. Energy samples are taken every step. Wall times include these samples, and the force counts exclude them.

| Scheme at `dt=0.025` | Force calls | HVPs | Relative RMS energy error |
| --- | ---: | ---: | ---: |
| Verlet | 80 | 0 | 2.955e-3 |
| PEFRL | 320 | 0 | 1.904e-5 |
| Suzuki-4 | 400 | 0 | 5.314e-5 |
| EML-5S | 400 | 0 | 6.693e-6 |
| FG-4A autodiff | 161 | 80 | 2.294e-5 |

EML-5S had the smallest energy error at `dt=0.025`. FG-4A used fewer forces and incurred the cost of 80 HVPs. Verlet was unstable at `dt=0.1` on this fixture.

## Stiff HMC

Each row uses a seeded chain of 2,400 draws after 400 warm-up transitions. Each proposal uses 20 integration gradients and two endpoint gradients. ESS uses the minimum across coordinates, including rejected states, with Geyer's initial-positive, initial-monotone autocorrelation estimate.

| Scheme | Rosenbrock accept rate | Mean abs. ΔH | ESS / 1k grads | Gaussian accept rate | Mean abs. ΔH | ESS / 1k grads |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Verlet | 98.125% | 0.02248 | 0.20125 | 98.792% | 0.02483 | 9.56124 |
| PEFRL | 88.750% | 0.54317 | 0.11313 | 99.375% | 0.01279 | 9.30608 |
| Suzuki-4 | 90.333% | 4.381e114 | 0.72421 | 94.000% | 0.12420 | 8.69191 |
| EML-4S | 85.167% | 75.81665 | 0.09007 | 99.417% | 0.01202 | 9.31570 |
| EML-RKN-4S | 94.458% | 0.36517 | 0.20076 | 99.333% | 0.01390 | 9.30891 |
| EML-5S | 97.167% | 8.46117 | 0.20104 | 99.500% | 0.01035 | 9.87960 |

The Gaussian precision has condition number 100. The Rosenbrock result has low ESS across all six schemes. Suzuki-4 had the highest measured ESS on that chain and an extreme proposal energy error, while EML-5S had the highest measured ESS on the Gaussian.

## Quantum product formulas

`trotter_schedule("EML-5S", dt, reps=2)` returns the ordered A/B layers for total time `dt`. Each repetition advances by `dt / reps`, and adjacent A layers are merged.

```python
from qiskit.circuit.library import PauliEvolutionGate
from trotter_adapters import PennyLaneEMLTrotter, QiskitEMLProductFormula

# A and B are SparsePauliOp blocks whose terms commute within each block.
gate = PauliEvolutionGate([A, B], time=dt, synthesis=QiskitEMLProductFormula(reps=2))

# h_a and h_b are PennyLane operators. Use -dt for exp(-i dt H).
operation = PennyLaneEMLTrotter(reps=2)(h_a, h_b, -dt)
```

Each SDK is imported when its adapter is used. Qiskit uses the negative-sign time convention. PennyLane uses the positive-sign convention. [PauliEvolutionGate](https://github.com/qiskit/qiskit/blob/main/qiskit/circuit/library/pauli_evolution.py), [TrotterProduct](https://docs.pennylane.ai/en/stable/code/api/pennylane.TrotterProduct.html)

| Model at `dt=0.25` | Suzuki-4 spectral error | EML-5S spectral error |
| --- | ---: | ---: |
| 8-qubit 2×4 transverse-field Ising model | 3.993457e-3 | 4.518572e-4 |
| 6-qubit open Heisenberg chain, even/odd bond blocks | 3.357928e-3 | 1.044263e-3 |

Both schemes use 11 layers per single step. The benchmark computes the spectral norm of the difference from a float64 matrix exponential of the full Hamiltonian.
