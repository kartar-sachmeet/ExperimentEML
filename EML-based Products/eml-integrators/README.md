# `eml-integrators` — Drop-In Certified Symplectic & Quantum Trotter Integrators

**Epistemic Grade (`TRUST_BOUNDARY.md`):** `CERTIFIED_ARB_256B` (universal free-algebra BCH order cancellation verified to `< 1e-64` in 256-bit `python-flint` Arb; `EML-4S` closed to exact Cardano radicals).

Zero-dependency Python/NumPy (`eml_integrators.py`) and header-only C99/C++ (`eml_integrators.h`) drop-in operator-splitting integrators for:
- **Hamiltonian Monte Carlo (HMC)** (Stan/PyMC/BlackJAX-style leapfrog replacement)
- **N-Body Orbital Mechanics & Molecular Dynamics**
- **Quantum Hamiltonian Simulation** (2D TFIM / Hubbard Trotterization)

## Verified Real-World Benchmarks (Equal Force / Gradient / Stage Cost)
Reproduce with: `python benchmark_real_world.py` (see `benchmark_results.json`).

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
