# EML Integrators · Drop-in splitting integrators for quantum and classical simulation

**For computational physics, quantum simulation, molecular dynamics and Bayesian sampling teams · Kartar AI Labs · December 2026**

If your runs are long Trotter circuits, Hamiltonian MD trajectories or HMC chains, the integrator sets how many force evaluations or layers you pay for each unit of accuracy. EML Integrators provides fourth- and sixth-order operator-splitting schemes as drop-in replacements. They come in Python/NumPy, header-only C99/C++, PyTorch/ASE molecular dynamics, and Qiskit/PennyLane product-formula adapters. We benchmark them against the standard alternatives on **your** Hamiltonian, at **your** tolerance, counting all wall time.

## Measured results (shared Intel i9-9980HK, one thread, float64/complex128, median of 4 timed runs)

**6-qubit open Heisenberg chain, spectral error at t = 1, fastest time to tolerance (ms).** Timing includes both block eigendecompositions and every merged layer.

| Tolerance | EML-5S | Suzuki-4 | OMF4 | BM4 | PEFRL | EML-RKN-4S | Fastest |
|---|---:|---:|---:|---:|---:|---:|---|
| 1e-3 | 15.25 | 15.18 | 15.34 | **13.89** | 15.24 | 15.13 | BM4 |
| **1e-4** | **15.25** | 22.41 | 22.66 | 22.89 | 22.62 | 22.35 | **EML-5S: 1.47× vs Suzuki-4, 1.49× vs OMF4** |
| 1e-5 | 44.20 | 45.10 | 44.01 | **43.81** | 47.59 | 43.89 | BM4 |
| 1e-6 | 86.49 | 87.18 | 87.16 | 87.07 | 87.44 | **86.48** | EML-RKN-4S (tie) |

**How to read the 1e-4 row.** Each scheme runs whole steps on a shared layer-cap grid, and target times use the fastest run that meets the tolerance, with no interpolation. At the 81-layer cap, EML-5S error was 9.27e-5, just under 1e-4. Suzuki-4 (2.75e-4), OMF4 (1.84e-4) and BM4 (1.62e-4) missed and needed the 121-layer cap. At the other three tolerances the fourth-order schemes are within about 10% of one another. This is a real measured win at one operating point, and it is partly a step-grid effect. One thing holds at every cap: at the 41, 81, 121, 241 and 481-layer caps, EML-5S had the lowest error of these four schemes, about 3× below Suzuki-4. We'd expect the same pattern on your workload only if your tolerance falls in a similar window, which is why we benchmark at yours.

**16 independent quartic oscillators (V = q²/2 + q⁴/4), relative error at t = 3 against DOP853 (ms).**

| Tolerance | FG-4A | OMF4 | EML-5S | Note |
|---|---:|---:|---:|---|
| 1e-4 | 41.42 | **26.04** | 48.04 | OMF4 fastest |
| 1e-6 | **41.42** | 54.12 | 103.77 | FG-4A 1.31× vs OMF4, with 61 forces + 30 Hessian-vector products |
| 1e-8 | **208.32** | missed | missed | FG-4A the only scheme to reach it |

Every force, endpoint and autodiff Hessian-vector product runs inside the timer.

**Fixed-step accuracy at equal stage count (spectral error, dt = 0.25, 11 layers each):**

| Model | Suzuki-4 | EML-5S | Ratio |
|---|---:|---:|---:|
| 8-qubit 2×4 transverse-field Ising | 3.993457e-3 | 4.518572e-4 | 8.84× lower |
| 6-qubit open Heisenberg chain | 3.357928e-3 | 1.044263e-3 | 3.22× lower |

**ML-potential MD** (64 particles, seeded untrained radial potential, dt = 0.025). EML-5S relative RMS energy error was 6.693e-6, against 5.314e-5 for Suzuki-4 at the same 400 force calls and 1.904e-5 for PEFRL at 320.

**Where it did not win.**
- Gaussian HMC ESS/s: BM4 4.96, OMF4 4.95, EML-5S 4.85. The differences are inside the timing spread. FG-4A was lowest at 3.17.
- Stiff Rosenbrock HMC: Suzuki-4 had the highest ESS per 1k gradients. ESS was low for all six schemes.

## Drop-in usage

```python
from eml_integrators import symplectic_step, hmc_step, trotter_step_matrix
q, p = symplectic_step(q, p, dt=0.02, grad_v=grad_V, scheme="EML-RKN-4S")
q_next, accepted, dH = hmc_step(q, pot_and_grad, step_size=0.3, n_steps=4, scheme="EML-5S")
U = trotter_step_matrix(H_a, H_b, dt=0.25, scheme="EML-5S")
```

```python
from qiskit.circuit.library import PauliEvolutionGate
from trotter_adapters import QiskitEMLProductFormula, PennyLaneEMLTrotter
gate = PauliEvolutionGate([A, B], time=dt, synthesis=QiskitEMLProductFormula(reps=2))
```

```c
#include "eml_integrators.h"
eml_symplectic_step(q, p, grad_buf, dim, dt, inv_mass, my_grad_v, ctx, &EML_SCHEME_RKN_4S);
```

PyTorch/ASE: `EMLMolecularDynamics(atoms, timestep=dt).run(100)`. FG-4A needs an energy function that supports second derivatives.

## Engagement · one workload, one decision

1. **You supply** one expensive workload (Hamiltonian split into commuting blocks, potential, or log-density), the accuracy target, the horizon and your current integrator.
2. **We measure** time to your target error, or effective samples per second, for your baseline, the standard alternatives and the EML schemes. Setup, derivatives and Hessian-vector products are inside the timer, runs alternate in order, and every trial is retained.
3. **You get** a reproducible comparison: JSON with every trial, the script, and a recommendation that names the baseline when it wins.

Scope and price are agreed after a 30-minute call about the workload. The fixed-scope structure follows the [Certify SOW](../eml-certify/OUTREACH_AND_SOW.md).

## Scope boundaries

- **Evidence grade.** The wall-clock and BCH checks are `BOUNDED_FINITE_CHECK` evidence for the tested schemes and inputs. The RKN-4S order-condition residual is `CERTIFIED_ARB_256B` at the evaluated coefficient enclosure. Nothing here proves an advantage on other Hamiltonians.
- **Small systems, one CPU.** These results come from 6 and 8 qubits, 16 oscillators and 64 particles on one shared, contended CPU thread. No GPU, cluster, quantum hardware or production-scale run has been made.
- **One win, at one tolerance.** The EML-5S 1.47× result is at 1e-4 only, as shown above. Accuracy ratios at a fixed step (8.84×) are not wall-clock speedups.
- **Prior art.** Splitting methods build on Yoshida, Suzuki, Omelyan–Mryglod–Folk and Blanes–Moan. We make no novelty claim for the method class. One earlier claim, "EML-4S uses 21.9% fewer forces than PEFRL", was withdrawn as a step-grid artifact ([ERRATA E-006](../../ERRATA.md)).
- **HMC chains replay one seed.** ESS differences carry no independent chain uncertainty.

Reproduce: `python benchmark_wall_clock.py` → [wall_clock.json](wall_clock.json) · `python benchmark_real_world.py` → [benchmark_results.json](benchmark_results.json) · `python benchmark_mlip_and_hmc.py` → [v1_1_benchmark_results.json](v1_1_benchmark_results.json) · [README.md](README.md) · [Trust boundary](../../TRUST_BOUNDARY.md)
