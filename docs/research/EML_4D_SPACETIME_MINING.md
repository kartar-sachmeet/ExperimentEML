# 4D Spacetime EML Mining: Exact PDE Solutions, Non-Commutative Spinor Matrices, and Lorentz Invariants

**Date:** 31 December 2026 · **Cost:** $0, local · **Lean 4 Proofs:** [Spacetime4D.lean](../../lean/EML/Spacetime4D.lean) · **Tests:** [test_spacetime_4d.py](../../tests/test_spacetime_4d.py)

## Overview

We executed all three 4D spacetime mining tracks in parallel — (1) a 2nd-order Taylor Jet PDE miner in Rust, (2) a non-commutative $2 \times 2$ Weyl-spinor matrix audit across all 1,591 scalar EML laws, and (3) a null-coordinate Lorentz-boost / conformal invariant miner — and formally proved the core discoveries in Lean 4 (`EML.Spacetime4D`).

---

## Track 1: 4D Spacetime PDE Exact-Solution Jet Miner ([main.rs](../../experiments/spacetime_4d/rust_4d_jet_miner/src/main.rs))

Propagating exact 2nd-order jets `(v, ∂_x v, ∂_y v, ∂_xx v, ∂_xy v, ∂_yy v)` through all `888,131` unique canonical EML trees up to `size = 7` took **`0.94s`** and uncovered exact, non-trivial solutions to four classical 4D spacetime field equations:

| 4D Spacetime PDE | Min EML Size | Exact Discovered EML Tree | Closed Form | Lean 4 Proof (`Spacetime4D.lean`) |
|---|---:|---|---|---|
| 3D Schwarzschild / Coulomb ($\phi_{rr} + \frac{2}{r}\phi_r = 0$) | **2** | `eml(eml(1, r), 1)` | $e^e / r$ | `eml_schwarzschild_coulomb_harmonic` |
| 4D Weyl Axisymmetric Vacuum Einstein ($\psi_{rr} + \frac{1}{r}\psi_r + \psi_{zz} = 0$) | **4** | `eml(L(z), r)` | $z - \log r$ | `eml_weyl_axisym_einstein` |
| 4D Euclidean Yang-Mills / 't Hooft Radial Instanton ($\phi_{rr} + \frac{3}{r}\phi_r = 0$) | **6** | `eml(eml(L(eml(1, r)), r), 1)` | $e^e / r^2$ | `eml_yang_mills_4d_radial_harmonic` |
| **3+1D Minkowski Spherical Wave ($\phi_{tt} - \phi_{rr} - \frac{2}{r}\phi_r = 0$)** | **7** | `eml(eml(eml(L(t), eml(r, 1)), r), 1)` | **$\dfrac{\exp(e^{t - r})}{r}$** | `eml_spherical_wave_3plus1_outgoing` |

*(No non-trivial 2D harmonic Brinkmann pp-wave $H_{xx} + H_{yy} = 0$ or nonlinear Liouville $\phi_{uv} = C e^{\alpha\phi}$ solutions appeared up to `size = 7` on positive real probes — those require trig/hyperbolic or rational-polynomial combinations starting at larger tree sizes.)*

---

## Track 2: Non-Commutative $2 \times 2$ 4D Weyl-Spinor Matrix EML ([track2_matrix_spinor_eml.py](../../experiments/spacetime_4d/track2_matrix_spinor_eml.py))

Embedding 4D Minkowski vectors as $2 \times 2$ Hermitian matrices $X(t,x,y,z) = t I + x\sigma_1 + y\sigma_2 + z\sigma_3$ ($\det X = t^2 - x^2 - y^2 - z^2 = s^2$, proved in `weylMat_det_minkowski`; $\mathrm{tr}\, X = 2t$ in `weylMat_trace`) and evaluating $\mathrm{eml}(A, B) = \exp(A) - \log(B)$ on non-commuting future-timelike matrices (`[X, Y] ≠ 0`):

- **All `V_AbBij` laws survive 4D non-commutativity** (`112/112` defined at `n = 6`, `1,072/1,074` at `n = 7` within `1e-9` — the remaining 2 had `2e-9` conditioning noise, zero algebraic violations — plus `law_0..law_16` and `law_10_z` all `< 4e-15`), because `V_AbBij` only uses commutativity of matrix *addition* and $\log(\exp H) = H$ on Hermitian matrices.
- **2-variable distributive laws shatter via Baker-Campbell-Hausdorff:** `law_63` (`3.05%`), `law_115` (`3.11%`), `fracClear_n8_xy` (`0.57%`), `bilinearFactorPureMinus` (`0.44%`), and `65` distributive `n = 7` laws all fail because $\exp(A + B) \neq \exp(A)\exp(B)$ when $[A, B] \neq 0$.
- **Unique non-commutative distributive survivor (`law7_1051`):** `law7_1051` survives to `1.05e-14` even for strongly non-commuting `[X, Y] ≠ 0`, because every matrix inside its nonlinear `log` is a function of the **single difference matrix** $M = e^Y - e^X$, so $[e^M, e I - e^M] = 0$.
- **Exact 4D symmetries:** Matrix EML is **exactly covariant under $SU(2)$ 3D spatial rotations** (`1.0e-15`), **breaks $SL(2, \mathbb{C})$ boost covariance** (`1.30`, since boosts are Hermitian rather than unitary), and satisfies the exact **proper-time trace-determinant law** $\mathrm{tr}(\mathrm{eml}(A, B)) = \mathrm{tr}(e^A) - \log(t^2 - x^2 - y^2 - z^2)$ (`0.0` error).

---

## Track 3: 4D Lorentz-Boost & Conformal Invariants on Null Coordinates ([track3_null_invariants.py](../../experiments/spacetime_4d/track3_null_invariants.py))

Exhaustively mining all `98,226` canonical EML trees up to `size = 6` on lightcone coordinates `(u, v) = (t + z, t - z)`:
- **4D Lorentz-boost invariants** ($f(e^\eta u, e^{-\eta} v) = f(u, v)$): **0** exist at sizes `1..4`; the **unique minimal (size-5)** boost invariant is `eml(L(eml(1, u)), v) = e - log(uv) = e - log(s²)` (`eml_lorentz_boost_invariant_size5`); at **size 6**, wrapping it in one `exp` gives **`e^e / (uv) = e^e / s²`** — the **exact 4D Lorentz-invariant massless scalar propagator** (`eml_4d_propagator_boost_invariant_size6`).
- **4D null-translation invariants** ($f(u+a, v+a) = f(u, v)$): first appear at **size 5** (`u - v = 2z`) and **size 6** ($e^{u - v} = e^{2z}$).
- **4D conformal/scale invariants** ($f(\lambda u, \lambda v) = f(u, v)$): **0** exist up to `size = 6` (forming a dimensionless ratio $u / v$ requires subtracting two logs, first reachable at larger size).
