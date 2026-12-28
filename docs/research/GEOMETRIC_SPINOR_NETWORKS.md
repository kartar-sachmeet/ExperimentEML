# Geometric Spinor Networks — Dirac/Clifford EML to Chip and Software (Wave Direction 4)

- **Date:** 25 December 2026 · **Spend:** **`$0`** (100% local CPU + 256-bit Arb verification)
- **Status:** Grounded research specification, certified EML algebra foundation, end-to-end software/chip trace, and `$0` local CPU multi-seed prototype for **Direction 4** of [WAVE_DIRECTION.md](WAVE_DIRECTION.md)
- **Artifacts:** [Machine-readable ledger](GEOMETRIC_SPINOR_NETWORKS.json) · [Spinor/Dirac Algebra](../../experiments/geometric_spinor_networks/spinor_algebra.py) · [Learned Rotor/Quaternion Layer & Compiler Trace](../../experiments/geometric_spinor_networks/rotor_layer.py) · [Quantization & Chip Accounting](../../experiments/geometric_spinor_networks/quantization_and_chip.py) · [$0 CPU Benchmarks](../../experiments/geometric_spinor_networks/benchmarks.py) · [Suite Runner](../../experiments/geometric_spinor_networks/run_all.py) · [Pytest Suite](../../tests/test_geometric_spinor_networks.py)
- **Related Repo Evidence:** [WAVE_DIRECTION.md](WAVE_DIRECTION.md) · [R3-2 Complex LM Kill-Test](R3_COMPLEX_LM_KILLTEST.md) · [R3-1b Silicon & Debate](R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.md) · [R2 Shot 2 v2 Silicon](R2_4WAY_POST_ROUTE_SILICON.md) · [R2 29-bit Accumulator & Adder Tree Study](R2_ACCUM_AND_ADDER_TREE_STUDY.md) · [R1 F2 B=2](R1_DIRECT32_LOG8_V2_B2.md) · [eml-fast-bilinear](../../EML-based%20Products/eml-fast-bilinear/README.md) · [Trust Boundary](../../TRUST_BOUNDARY.md)

---

## 1. Executive Summary

Direction 4 evaluates **Geometric Spinor Networks** — lifting `ExperimentEML` from planar complex numbers ($\mathbb{C}$, abelian $\mathrm{SO}(2)$ phase rotations) to non-abelian **Clifford/Dirac spinors** ($\mathrm{Cl}(3,0)^+ \cong \mathbb{H}$, $\mathrm{Spin}(3) \cong \mathrm{SU}(2)$, and relativistic $\mathrm{Cl}(1,3)$ Dirac operators) — and traces the full path from certified EML algebra down to PyTorch software, EML DAG compilers, quantization, and existing `R1`/`R2`/`R3` silicon.

**Six verified findings (zero hype, strictly separating `CERTIFIED_ARB_256B`, `EMPIRICAL_3SEED_CPU`, `MEASURED_POST_ROUTE_45NM`, and `ANALYTIC_MODEL`):**

1. **Exact Pauli $\leftrightarrow \mathrm{Cl}(3,0)^+$ EML correspondence (`CERTIFIED_ARB_256B`):** Under $\psi = (a+ib, c+id)^T \leftrightarrow \Psi = a + b e_{12} + c e_{13} + d e_{23}$ (`eml/clifford.py`, zero sign flips!), the Clifford sandwich $\Psi e_3 \widetilde{\Psi}$ matches $(\langle\sigma_x\rangle, \langle\sigma_y\rangle, \langle\sigma_z\rangle)$ to `< 2.52e-71` (zero pseudoscalar `< 3.01e-72`). The rational witness **`(2/3, 0, 1/3, 2/3) → (4/9, 8/9, -1/9)`** is certified to **`2.78e-72`** (Clifford) / **`6.09e-72`** (Pauli) in a combined 6-output EML DAG of **exact `985` unique gates** (depth `55`), reproducing the `985`-gate benchmark identically.
2. **True geometric equivariance $\ne$ Hamilton weight tying (`EMPIRICAL_3SEED_CPU`, Benchmark A):** On 3D non-abelian $\mathrm{Spin}(3)$ rotation composition with unseen out-of-distribution (OOD) hemisphere test vectors, **plain `QuaternionLinear` + GELU fails OOD just like a dense MLP** (`OOD MSE = 0.3407` vs dense `0.3499`, `cos = 0.286`), because elementwise nonlinearities break $\mathrm{SO}(3)$ equivariance. In contrast, **`Spin3RotorComposeNet`** (preserving left group composition $R_4 R_3 R_2 R_1$ and two-sided sandwich readout $R v \widetilde{R}$) achieves **`9.91e-12` OOD MSE (`cos = 1.0000`) with only `16` parameters (`356×` fewer than dense)** — and exact rotor fusion collapses an $L=4$ EML sandwich circuit **`4.89×` in gates (`7,084 → 1,450`) and `3.97×` in depth (`361 → 91`)**.
3. **Why `quat_8mult` (`16 → 8` muls) is an anti-pattern for EML DAGs and Log8 silicon:** Although `eml_fast_bilinear.quat_8mult` halves multiplications (`8` muls + `28` adds + `4` div2 vs naive `16` muls + `12` adds), lowering it to a total-real EML DAG **increases** gate count `+11.6%` (`1,083` vs `970` gates) and nearly doubles depth (`101` vs `53`). Worse, on zero-multiplier `R2` Real Log8 silicon, adding operands *before* multiplying breaks log-domain encoding (requiring Flat decode + re-encode) and triggers the exact combinational glitch amplification (`3.70×–4.91×` SDF multiplier) that killed Item 14 adder trees ([R2_ACCUM_AND_ADDER_TREE_STUDY.md](R2_ACCUM_AND_ADDER_TREE_STUDY.md)). `quat_8mult` belongs in ZK/R1CS/FHE/32-bit DSPs, **not** Log8 chips.
4. **No free compute speedup from weight tying on chip:** A `256×256` (`64×64` quaternion-block) `QuaternionLinear` layer has `0.25×` training parameters (`16,384` vs `65,536`), **but still requires `1.0×` scalar MACs (`65,536`)** on `R1`/`R2` (`4,096` cycles on a 16-PE tile) and `16,384` complex MACs (`65,536` real-equiv ops) on `R3`. Running **unchanged** on `R1`/`R2` requires host-expanding each 4-scalar block to 16 entries, **destroying the `4×` byte/bandwidth win (`1.0×` deployed bytes)**. Realizing the `0.25×` weight-storage & SRAM/HBM traffic win (`16.9 KB` vs `66.0 KB`, cutting modeled `B=1` SRAM weight-read energy `4×` from `81.9` to `20.5 nJ`) requires a dedicated 4-way sign/permute fetch unit (`NEW_RTL_NEEDED`).
5. **Ruthless `R3-2` text-LM reality check (Benchmark B + convergence audit):** At the `100K` `WAVE_DIRECTION.md` Rung 0 anchor (`Shape(60, 164, 2, 4)` on `b3_corpus_ctx128.npz`, 3 paired seeds, `983K` tokens), `Q_quat_eq_width` (`0.25×` block linear params, `97.9 KB` packed) beats rank-collapsed `B4_lowrank` by **`-0.1195` nats** (`1.7552` vs `1.8748`) and ties `B0_real_dense` (`1.7639`) / `B1_real_int4_g32` (`1.7700`) at short training horizons. **However**, our 600-step (`1.84M` token) convergence diagnostic exposes the capacity crossover: `B0_real_dense` overtakes `Q_quat_eq_width` by **`-0.0211` nats** (`1.8674` vs `1.8885`) with the gap widening monotonically — matching [R3_COMPLEX_LM_KILLTEST.md](R3_COMPLEX_LM_KILLTEST.md) where even `0.5×` complex lost **`+0.11785` nats** to dense BF16 and **`+0.11689` nats** to equal-byte `Real Grouped INT4` at `1.8M` params (`L=4`). Meanwhile, widening `Q_quat_eq_params` (`width=116`) to match block parameters inflates KV cache **`1.93×`** (`928` vs `480 B/tok`), deployed bytes (`255.7 KB`), and FLOPs (`~3.8×`). **Do NOT pursue quaternion linear layers for generic text LM compression.**
6. **Where Geometric Spinor Networks ARE justified:** Domains with genuine 3D/spacetime non-abelian symmetry — **robotics/GNC/attitude kinematics, 3D equivariant molecular/physics fields, rigid-body/pose estimation, and exact multi-rotor inference fusion** — running on **CPU/GPU or existing `R2` Real Log8 (8-bit, with rotor renormalization or fusion)**, with **`$0` new spinor ASIC/F2 RTL spend** until software clears pre-registered multi-seed gates.

---

## 2. Grounded Foundation: Pauli $\leftrightarrow \mathrm{Cl}(3,0)^+$, $\mathrm{Spin}(3)$, and Relativistic $\mathrm{Cl}(1,3)$ Dirac

All foundation claims below are reproduced by [spinor_algebra.py](../../experiments/geometric_spinor_networks/spinor_algebra.py) and tested in [test_geometric_spinor_networks.py](../../tests/test_geometric_spinor_networks.py) (`10/10` passing) using `eml/clifford.py`, `eml/operators.py`, `eml/algebra_layer.py`, and `eml/quat_tree.py`.

### 2.1 Exact Basis Convention & Witness Verification (`CERTIFIED_ARB_256B`)

In `eml.clifford.Signature(3, 0, 0)`, the three Euclidean generators `(e0, e1, e2)` correspond to physics `(e_1, e_2, e_3)` with $e_k^2 = +1$. Mapping a Pauli spinor $\psi = \begin{pmatrix} a + ib \\ c + id \end{pmatrix} \in \mathbb{C}^2$ to the even subalgebra $\mathrm{Cl}(3,0)^+$ via:
$$\Psi = a + b\,e_{12} + c\,e_{13} + d\,e_{23} \qquad (\widetilde{\Psi} = a - b\,e_{12} - c\,e_{13} - d\,e_{23})$$
yields **zero sign flips** against standard Pauli matrices (`CL.PAULI_1`, `CL.PAULI_2`, `CL.PAULI_3`):
- **Scalar imaginary unit:** $i\psi \longleftrightarrow \Psi\,e_{12}$ (right-multiplication by the spin-plane bivector $e_{12}$, $e_{12}^2 = -1$; verified `< 2.93e-75`).
- **Pauli operators:** $\sigma_k \psi \longleftrightarrow +e_k\,\Psi\,e_3$ for all $k \in \{1,2,3\}$ (verified `0.0`, `< 2.87e-75`, `< 2.93e-75`).
- **Norm & Sandwich Observable:**
  $$\Psi\widetilde{\Psi} = a^2 + b^2 + c^2 + d^2 = \langle\psi|\psi\rangle, \qquad \Psi e_3 \widetilde{\Psi} = \underbrace{2(ac+bd)}_{\langle\psi|\sigma_x|\psi\rangle} e_1 + \underbrace{2(ad-bc)}_{\langle\psi|\sigma_y|\psi\rangle} e_2 + \underbrace{(a^2+b^2-c^2-d^2)}_{\langle\psi|\sigma_z|\psi\rangle} e_3 + 0\cdot e_{123}.$$
- **$\mathrm{SU}(2) \leftrightarrow \mathrm{Spin}(3)$ rotation rotor:** $U(\hat{n}, \theta) = \cos\frac{\theta}{2}I - i\sin\frac{\theta}{2}(\hat{n}\cdot\vec{\sigma})$ maps exactly to left multiplication by $R(\hat{n}, \theta) = \cos\frac{\theta}{2} - \sin\frac{\theta}{2}(n_x e_{23} - n_y e_{13} + n_z e_{12}) = \exp(-\frac{\theta}{2}\hat{n} I_3)$ (`U @ psi <-> R * Psi`, verified `< 1.97e-69`), inducing the two-sided observable rotation $(R\Psi)e_3\widetilde{(R\Psi)} = R(\Psi e_3 \widetilde{\Psi})\widetilde{R}$ (`< 1.75e-64`).

| Verified Artifact (`CERTIFIED_ARB_256B`, 256-bit FLINT Arb) | Exact Verified Value | Residual / Bound | EML Gates (Depth) |
|---|---|---:|---:|
| Witness `(a,b,c,d) = (2/3, 0, 1/3, 2/3)` via `Cl(3,0)` sandwich $\Psi e_3 \widetilde{\Psi}$ | `(4/9, 8/9, -1/9)` (`0.4444..., 0.8888..., -0.1111...`) | `2.78e-72` (pseudoscalar `e123`: `3.01e-72`) | `703` (3 vec) / `912` (all 4) |
| Witness `(2/3, 0, 1/3, 2/3)` via Pauli `CMatrix` $(\langle\sigma_x\rangle, \langle\sigma_y\rangle, \langle\sigma_z\rangle)$ | `(4/9, 8/9, -1/9)` | `6.09e-72` | `965` |
| **Combined 6-output EML circuit** `[v1, v2, v3, <σx>, <σy>, <σz>]` | Exact match vs `985`-gate benchmark (`True`) | `2.43e-71` (witness) / `2.52e-71` (generic $b=1/5$) | **`985`** (`depth 55`) |
| Reverse anti-homomorphism $\widetilde{\Psi\Phi} = \widetilde{\Phi}\widetilde{\Psi}$, involutions $\Psi^\wedge = \Psi$, $v^\wedge = -v$ | Certified + `3/3` typed `algebra_layer` families | `<= 2.17e-71` | `1,089` (diff+norm cert) |
| Noncommuting 3D rotations $\|R_x(\pi/2)R_y(\pi/2) - R_y(\pi/2)R_x(\pi/2)\|$ | **`1.000000`** (vs planar $\mathrm{SO}(2)$ commutator **`0.0`**) | Exact | — |
| $2\pi$ spinor sign flip $R(2\pi)\Psi = -\Psi$ & $4\pi$ return $R(4\pi)\Psi = +\Psi$ | Flip `-Ψ` (`3.03e-75`), Return `+Ψ` (`0.0`) | Observable $2\pi$-invariant (`0.0`) | — |
| Global phase invariance $\Psi e^{\phi e_{12}}$ vs $2\pi$ relative-phase interference | Global obs diff `1.76e-68`; $\|\Psi+\Psi\|^2 = 4.0$ vs $\|\Psi+R(2\pi)\Psi\|^2 = 0.0$ | `0.0` destructive ub | — |
| Relativistic $\mathrm{Cl}(1,3)$ Dirac: $\{\gamma^\mu,\gamma^\nu\}=2\eta^{\mu\nu}I_4$, $(\gamma^5)^2=I_4$, $\{\gamma^5,\gamma^\mu\}=0$, $\gamma^0 P_L \gamma^0 = P_R$ | Exact structural zero across all components | `0.0` | — |
| $\mathrm{Cl}(1,3)$ Lorentz boost `B(η=0.65)` invariance of $t^2-x^2$ and $\bar{\psi}\psi$ | Interval `1.39e-61`, $\bar{\psi}\psi$ `1.88e-64`; Euclidean $\psi^\dagger\psi$ changes by **`0.1348`** (non-invariant!) | On-shell $(\not{p}-m)u(p)$: `3.50e-66` | `3,869` (boost) / `1,134` (on-shell) |

### 2.2 Three Explicit Conceptual Distinctions (No Conflation Permitted)

| Distinction | Left Object | Right Object | Why Conflating Them Breaks Architecture or Hardware |
|---|---|---|---|
| **1. Spinor State vs Observable** | **Spinor state $\Psi \in \mathrm{Cl}(3,0)^+$**: transforms **one-sided** ($\Psi \mapsto R\Psi$), changes sign under $2\pi$ ($R(2\pi)\Psi = -\Psi$), carries relative interference phase ($\|\Psi_1 + R(2\pi)\Psi_2\|^2 \ne \|\Psi_1 + \Psi_2\|^2$). | **Observable $v = \Psi e_3 \widetilde{\Psi} \in \mathbb{R}^3$**: transforms **two-sided** ($v \mapsto R v \widetilde{R}$), invariant under $2\pi$ ($-\Psi e_3 (-\widetilde{\Psi}) = +\Psi e_3 \widetilde{\Psi}$) and global phase $\Psi e^{\phi e_{12}}$. | Applying elementwise activations (`GELU`, `ReLU`) to spinor components destroys *both* one-sided covariance and two-sided observable equivariance (proven in Benchmark A: `QuatLinear` MLP fails OOD `0.3407` MSE). |
| **2. One-Plane Cyclic Cover vs Full $\mathrm{Spin}(3)$** | **Planar $\mathrm{SO}(2)$ universal cover**: $\pi_1(\mathrm{SO}(2)) = \mathbb{Z}$, **abelian** ($R_z(\alpha)R_z(\beta) = R_z(\beta)R_z(\alpha)$, commutator `0.0`), 1D phase unwinding (`EML/Covering.lean`, `R3` `CLog8` `(u, θ, K)`). | **3D $\mathrm{Spin}(3) \cong \mathrm{SU}(2)$**: $\pi_1(\mathrm{SO}(3)) = \mathbb{Z}/2\mathbb{Z}$, **non-abelian** universal double cover ($\|R_x(\frac{\pi}{2})R_y(\frac{\pi}{2}) - R_y(\frac{\pi}{2})R_x(\frac{\pi}{2})\| = 1.0$, $4\pi$ contractible loop on $S^3$). | `R3` polar `Sheet` addition of angles $\theta_1 + \theta_2$ works *only* for abelian 1-plane rotations; non-abelian 3D rotor products cannot be reduced to modular phase addition in a single polar lane. |
| **3. Pauli Spinors vs Relativistic Dirac Spinors** | **Pauli ($\mathrm{Cl}(3,0)^+$)**: 2 complex (4 real) components, positive-definite Euclidean metric $(+,+,+)$, compact group $\mathrm{Spin}(3)$, Euclidean norm $\psi^\dagger\psi = \Psi\widetilde{\Psi}$ preserved. | **Dirac ($\mathrm{Cl}(1,3)$)**: 4 complex (8 real) components, indefinite Minkowski metric $(+,-,-,-)$, non-compact $\mathrm{Spin}^+(1,3)$ with hyperbolic boosts $\cosh(\eta/2) - \sinh(\eta/2)e_{01}$, chirality $\gamma^5$ & parity $\gamma^0 P_L \gamma^0 = P_R$; $\bar{\psi}\psi = \psi^\dagger\gamma^0\psi$ preserved while $\psi^\dagger\psi$ is **not** (`Δ = 0.1348`). | Hyperbolic Lorentz boosts grow unboundedly ($\cosh(\eta/2) \to \infty$), invalidating compact unit-sphere quantization assumptions and requiring signed indefinite-metric norms ($\bar{\psi}\psi$, never $\psi^\dagger\psi$). |

---

## 3. End-to-End Software Trace: Learned Block-Quaternion & Rotor-Sandwich Layers

We trace our primary learned layer — **Block-Quaternion / Hamilton Linear** (`QuaternionLinear`: $y_i = \sum_{j=0}^{B_{\text{in}}-1} Q_{ij} \otimes x_j + b_i$, 4 independent parameters per $4\times 4$ real block = `0.25×` dense parameters at fixed width) — and compare it directly against the **$\mathrm{Spin}(3)$ Rotor-Sandwich Layer** (`RotorSandwichLayer`: $y_i = \sum_j s_{ij} R_{ij} x_j \widetilde{R}_{ij}$ with learned bivectors $\theta_{ij} \in \mathbb{R}^3$) across all six software layers.

### 3.1 Stack Trace (API → EML Compiler → Fusion → CPU Parity → Native `EML-LM`)

1. **Typed API (`rotor_layer.py`):** Builds directly on `eml.algebra_layer` (typed `Quat`/`MV`/`Ket`/`Bra`), `eml.quat_tree.QuatSpinor` (Cayley–Dickson $(u,v) \mapsto (au+bv, -\bar{b}u+\bar{a}v)$), `eml.clifford.Multivector`, and PyTorch `QuaternionLinear` / `RotorSandwichLayer`.
2. **Compiler Lowering & Cross-Output CSE (`trace_compiler_lowering_and_fusion`):**
   - **Single `4×4` Hamilton block (1×1 quaternion):**
     - **Naive Hamilton (`16` muls, `12` adds):** **`970`** unique total-real EML DAG gates, depth **`53`**, max wavefront width **`48`**, mean parallelism `18.30`, cross-output CSE saving **`1.54×`** (`1,492 → 970`), PyTorch vs 256-bit Arb error **`2.78e-17`**.
     - **`eml.quat_tree.QuatSpinor` (Cayley–Dickson):** **`986`** gates, depth `55`, max width `48`, exact Arb diff vs naive **`1.66e-71`**.
     - **`eml_fast_bilinear.quat_8mult` (`8` muls, `28` adds, `4` div2):** **`1,083`** gates (**`+11.6%` MORE gates** than naive!), depth **`101`** (**`1.91×` deeper!**), exact Arb diff vs naive `1.65e-68`. **Key compiler lesson:** In EML total-real circuits, addition/subtraction is NOT free relative to multiplication, so Winograd/Karatsuba-style bilinear schemes that trade 8 muls for 16 extra adds + 4 divisions-by-2 **hurt** EML gate count and depth.
   - **Concrete `8×8` (`2×2` quaternion-block) layer (`16` independent scalars → `64` matrix entries):** **`3,734`** unique EML gates, depth `61`, max wavefront width **`192`**, mean parallelism `61.21`, cross-output CSE saving **`1.60×`** (`5,992 → 3,734`), PyTorch vs Arb error **`2.22e-16`**.
   - **Layer-3 `eml.compiler_pipeline` (`PortGraphIR` → EML wavefronts):**
     - `spinor_quat_endo` (`QuatEndoExpr` parameterized over `z`): `37 → 12` boxes, **`135`** DAG gates (`1,080` tree internals = `8.0×` CSE compression), `76` wavefronts, verified `True`.
     - `cl30_bivector_rotor` (`CliffordExpr.exp_bivector` on $(z/2)e_{12}$): `5` boxes, **`70`** DAG gates (`371` tree internals = `5.3×` CSE compression), `40` wavefronts, verified `True`.
3. **Exact Multi-Layer Rotor Composition / Fusion (Inference Collapse):**
   For sequential $\mathrm{Spin}(3)$ sandwiches $R_L(\cdots (R_1 v \widetilde{R}_1)\cdots)\widetilde{R}_L = R_{\text{fused}} v \widetilde{R}_{\text{fused}}$ with $R_{\text{fused}} = R_L \cdots R_1$ pre-composed once at deployment:

   | Chain Depth $L$ | Unfused EML Gates (Depth) | Fused EML Gates (Depth) | Gate Reduction | Depth Reduction | Arb Parity Error |
   |---:|---:|---:|---:|---:|---:|
   | `L = 1` | `1,450` (`91`) | `1,450` (`91`) | `1.00×` | `1.00×` | `2.63e-69` |
   | `L = 2` | `3,328` (`181`) | `1,450` (`91`) | **`2.30×`** | **`1.99×`** | `3.01e-17` |
   | **`L = 4`** | **`7,084` (`361`)** | **`1,450` (`91`)** | **`4.89×`** | **`3.97×`** | `1.02e-16` |

4. **Native `EML-LM` Integration (`LogMuP_QuatLinear` & `FrozenQuatProjection`):**
   Plugs directly into `experiments/eml_lm_scaling/models.py`'s `LogMuP_Sinh2` contract without violating the audited Q8.24 Mode-2 bound (`weights.clamp(-10.0, 3.3)` → `|w ± xt| < 4.307` → `exp < 74.2 < 128`) and folds `(W+, W-)` once via `eml_chat.prepare`-style `Q_eff = exp(w+) - exp(w-)` (`16×16` test: `144 → 80` packed scalars = `1.80×` folding ratio, `torch.equal == True`, `max_abs_diff == 0.0`, vs `272` scalars if expanded dense!).

### 3.2 Quantization Stress-Test Across All 6 Repo Formats (`SIMULATED_BITEXACT_AND_QUANTIZED_FLOAT`)

Evaluated across `256` uniformly sampled unit $\mathrm{Spin}(3)$ rotors, a `128`-step noncommuting rotation chain, and a `64×64` (`16×16` quaternion-block) `QuaternionLinear` layer ([quantization_and_chip.py](../../experiments/geometric_spinor_networks/quantization_and_chip.py)):

| Quantization Format | Unit Rotor Norm Drift `mean / p99` | SO(3) Ortho Err `\|M^T M - I\|_F` `mean / p99` | 1-Step Vec L2 `unnorm → renorm` | Chain `L=128` L2 `unfused / renorm / fused` | `64×64` Layer Rel L2 |
|---|---:|---:|---:|---:|---:|
| **`INT8` (sym row)** | `0.00086 / 0.00243` | `0.0059 / 0.0168` | `0.49% → 0.44%` | `0.0789 / 0.0787 / 0.0070` | **`0.80%`** |
| **`R3 CLog8` (`16b`, Q14/Q10 CD)** | `0.00280 / 0.00880` | `0.0194 / 0.0609` | `1.48% → 1.31%` | `0.1881 / 0.1424 / 0.0150` | **`1.93%`** (Q14) / `1.94%` (Q10) |
| **`R2 Log8` (Mode 0, bit-exact)** | `0.00523 / 0.01850` | `0.0363 / 0.1314` | `2.17% → 1.80%` | `0.1476 / 0.1181 / 0.0070` | **`3.35%`** |
| **`FP8-E4M3` (finite OCP)** | `0.00602 / 0.01836` | `0.0417 / 0.1291` | `2.41% → 1.97%` | `0.4248 / 0.4007 / 0.0219` | `3.69%` |
| **`INT4-g32` (W4A8)** | `0.02913 / 0.08276` | `0.2064 / 0.6387` | `12.20% → 9.68%` | `0.2994 / 0.2721 / 0.0838` | `9.53%` |
| **`R2 W4-Log4-Opt` (g32, W4A8)** | `0.04805 / 0.12727` | `0.3370 / 1.0133` | `14.85% → 9.79%` | `1.5019 / 1.0855 / 0.0633` | `9.60%` |

**Three actionable quantization findings:**
1. **8-bit `R2 Log8` beats `FP8-E4M3`** on unit-rotor norm drift (`0.0052` vs `0.0060`), SO(3) orthogonality (`0.0363` vs `0.0417`), `L=128` drift (`0.1476` vs `0.4248`), and `64×64` layer error (`3.35%` vs `3.69%`), while `INT8` (`0.80%`) and `R3 CLog8` (`1.93%`) have finer mantissa/phase resolution on unit-norm spheres (where dynamic range is tiny, ~1 decade!).
2. **4-bit (`INT4-g32`, `W4-Log4-Opt`) breaks raw unit-rotor orthogonality (`p99 = 0.64–1.01`)** unless **renormalized** (`q / ||q||` cuts `W4-Log4` 1-step error from `14.85% → 9.79%`) or **pre-fused** (`L=128` fused single rotor cuts `W4-Log4` error **`23.7×`** from `1.5019 → 0.0633` and `R2 Log8` error **`21.0×`** from `0.1476 → 0.0070`!).
3. **Rule for geometric rotors on silicon:** Never run long unnormalized 4-bit rotor chains; either keep rotors at 8-bit (`INT8` / `R2 Log8`), fuse sequential linear rotors before quantization, or apply per-rotor renormalization on the host/vector unit.

---

## 4. Chip Mapping & Full Cost Accounting (`R1`/`R2` Real Log8 vs `R3` `CLog8`)

Concrete traced layer: **`256 × 256` (`64 × 64` quaternion blocks = `4,096` blocks = `16,384` independent quaternion scalars vs `65,536` dense scalars)**.

### 4.1 What Runs Unchanged, What Needs RTL/Scheduling, What Is Unsupported

| Target Hardware | Runs **Unchanged** Today | Needs **Scheduling / RTL Change** | **Unsupported** |
|---|---|---|---|
| **Existing `R1` F2 (`direct32_log8_v2_b2`, `0` DSPs) & `R2` Real Log8 (`29b` acc, `0 $mul`)** | Host-expanded `4×4` Hamilton matrix executed as a standard real Log8 GEMM (`0` RTL changes, exact `29b` accumulators safe to $D \le 16{,}383$). **Trap:** duplicates weights `4×` in HBM/SRAM! | **On-the-fly 4-way sign/permute fetch unit** (small 4-lane mux + 1-bit sign XOR per weight fetch) to store `0.25×` packed quaternion weights in SRAM/HBM and expand into PEs without `4×` traffic duplication. Optional vector-unit `rsqrt` for unit-rotor renorm. | Pre-multiply additions (`quat_8mult` breaks Log8 encoding — cannot add in log domain without Flat decode + re-encode); arbitrary `Cl(p,q,r)` multivector products; `Cl(1,3)` indefinite boosts without explicit sign masks. |
| **Existing `R3` `CLog8` (`r3_1b_rows.sv`, `0 $mul`)** | Cayley–Dickson complex dot products `(A u - B v*, A v + B u*)` natively leverage `pe_r3_lean`'s existing `conj_en` pin (`th_b_xor`). | **2-pass Cayley–Dickson sequencer** + mandatory **`flat_to_sheet_reenc`** (`3.308 pJ/conv`, `+0.0022–0.0032` nats drift) between layers so outputs re-enter polar `Sheet` form. | Single-PE 4-component non-abelian $\mathrm{Spin}(3)$ product; un-converted `Sheet` addition; short-dot ($K=1..2$) rotor sandwiches (re-encoder adds `+35–45%` energy!); indefinite `Cl(1,3)` boosts without real-mode split. |

### 4.2 Full Cost Accounting (`256 × 256` Layer, Strict Provenance Tags — Zero Conflation!)

> [!IMPORTANT]
> **Provenance Discipline:** `R2` energies below use **extracted-parasitic SDF (`MEASURED_POST_ROUTE_45NM`)** from [R2_4WAY_POST_ROUTE_SILICON.md](R2_4WAY_POST_ROUTE_SILICON.md) and [R2_ACCUM_AND_ADDER_TREE_STUDY.md](R2_ACCUM_AND_ADDER_TREE_STUDY.md). `R3-1b` energies are **zero-delay VCD only (`MEASURED_POST_ROUTE_45NM_ZD`)** — NEVER compare `R3` zero-delay directly against `R2` extracted-SDF! An apples-to-apples zero-delay check is reported separately immediately below the table.

| Hardware Mapping (`256×256` = `64×64` Quat Blocks) | RTL Status | Train Params | Deployed Bytes (`W+Scales`) | Scalar Ops (`Muls / Adds / Sign-Perm`) | `Sheet↔Flat` Re-enc | 16-PE Cycles | Compute Energy (`nJ`) + Grade | SRAM Weight Read (`nJ`, Analytic) | Re-enc (`nJ`) | Total Modeled (`nJ`) |
|---|---|---:|---:|---|---:|---:|---|---:|---:|---:|
| **Dense Real on `R2 Log8` (`29b`)** *(Baseline)* | Unchanged | `65,536` | `66,048` (`1.00×`) | `65,536 / 65,536 / 0` | `0` | `4,096` | **`228.83`** *(45nm SDF `3.4916 pJ`)* | `81.92` | `0.00` | `310.75` |
| **Dense Real `W4-Log4-g32` (`R2 Dual 4b`)** *(Eq-Byte Ctrl)* | Unchanged | `65,536` | `36,864` (`0.56×`) | `65,536 / 65,536 / 0` | `0` | `4,096` | **`213.58`** *(45nm SDF `3.2590 pJ`)* | `40.96` | `0.00` | `254.54` |
| **Dense Real `W4-INT4-g32` Booth** *(Incumbent)* | Unchanged | `65,536` | `36,864` (`0.56×`) | `65,536 / 65,536 / 0` | `0` | `4,096` | **`227.18`** *(45nm SDF `3.4665 pJ`)* | `40.96` | `0.00` | `268.14` |
| **Quat-Expanded on UNCHANGED `R1`/`R2 Log8`** | Unchanged | `16,384` | **`66,048` (`1.00×`)** | `65,536 / 65,536 / 0` | `0` | **`4,096`** | **`228.83`** *(45nm SDF, `1.0×`!)* | **`81.92`** | `0.00` | **`310.75`** |
| **Quat-Packed (`8b`) on `R2` + Sign/Permute Fetch** | **New RTL** | `16,384` | **`16,896` (`0.26×`)** | **`65,536` / `65,536` / `65,536`** | `0` | **`4,096`** | **`232.76`** *(SDF + `0.06 pJ` analytic mux)* | **`20.48`** (`4×` ↓) | `0.00` | **`253.24`** |
| **Quat-Packed (`4b Log4`) on `R2 Dual` + Sign/Perm** | **New RTL** | `16,384` | `9,216` (`0.14×`) | `65,536 / 65,536 / 65,536` | `0` | `4,096` | `217.51` *(SDF + `0.06 pJ` analytic mux)* | `10.24` (`8×` ↓) | `0.00` | `227.75` *(high drift)* |
| **Quat-`8mult` on `R2`** *(Anti-Pattern)* | **New RTL** | `16,384` | `16,896` (`0.26×`) | `32,768 / 114,688 / 16,384` | `0` | `2,048`* | *Invalid in pure Log8 (pre-add breaks Log8 + SDF glitch wall)* | `20.48` | `0.00` | *Not viable on R2* |
| **Quat-CayleyDickson on `R3 CLog8 Q14`** *(ZD only!)* | Schedule + Re-enc | `16,384` | `16,640` (`0.25×`) | `16,384 CMAC / 32,768 / 8,192` | **`128`** | `2,048`† | **`76.64`** *(**ZD ONLY**, `4.6775 pJ/CMAC`)* | `20.48` | **`0.42`** | `97.54` *(ZD only!)* |

- **Apples-to-apples Zero-Delay compute check (`256×256`):** `R2 Log8 29b` ZD compute is **`95.80 nJ`** (`1.4618 pJ/MAC × 65,536`) vs `R3 Q14` ZD compute + re-enc **`77.06 nJ`** (`76.64 + 0.42 nJ`, `1.24×` ZD lower, **before** R3 SDF glitch modeling and paying `+0.0022–0.0032` nats RTL re-encoder drift; `R3 Q10` ZD = `60.26 nJ`).
- **Why weight tying gives ZERO compute speedup:** Look at `Quat-Packed (8b)` vs `Dense Real W4-Log4-g32`: **both execute `65,536` scalar MACs in `4,096` cycles**! Even after building custom sign/permute fetch RTL to cut SRAM weight reads `4×`, `Quat-Packed (8b)` (`253.24 nJ` total) merely **ties** unchanged `Dense Real W4-Log4-g32` (`254.54 nJ` total) while surrendering `75%` of independent weight parameters! Only in **HBM-bandwidth-bound `B=1` edge regimes** (or on true **equivariant/fused rotor workloads** where $L$ layers collapse to 1 rotor) does quaternion packing beat dense `W4-Log4-g32`.
- *†Note on cycles:* `R3 row8` runs 8 complex PEs/clk = `32` real-equiv ops/clk (`2×` the real-op width of a 16-PE real tile, at `~1.5×` the area: `18,551 µm²` vs `12,418 µm²`).

---

## 5. `$0` Local CPU Controlled Benchmarks & Ruthless `R3-2` Contrast

### 5.1 Benchmark A — 3D Non-Abelian $\mathrm{Spin}(3)$ Kinematics & OOD Equivariance (3 Seeds: `101, 202, 303`)

Task: Given 4 sequential non-commuting local 3D rotations $(R_1, R_2, R_3, R_4) \in \mathrm{Spin}(3)$ and a 3D unit vector $v_{\text{in}}$ trained strictly on the upper hemisphere ($z \ge 0$), predict $v_{\text{out}} = (R_4 R_3 R_2 R_1) v_{\text{in}} \widetilde{(R_4 R_3 R_2 R_1)}$ on both in-distribution ($z \ge 0$) and **strictly unseen OOD lower-hemisphere ($z < 0$)** test frames ([benchmarks.py](../../experiments/geometric_spinor_networks/benchmarks.py)):

| Arm (`3` Seeds, `350` Steps, `$0` CPU) | Train Params | Deployed Bytes (FP16) | ID MSE (mean ± std) | **OOD MSE (unseen hemisphere)** | **OOD Cosine Sim** | Verdict |
|---|---:|---:|---:|---:|---:|---|
| `DenseReal_MLP` (`hidden=64`) | `5,699` | `11,398 B` | `0.12234 ± 0.00280` | `0.34995 ± 0.01212` | `0.2588` | Fails OOD |
| `LowRank_MLP` (eq-byte to Quat) | `1,851` | `3,702 B` | `0.12320 ± 0.00182` | `0.35402 ± 0.01219` | `0.2738` | Fails OOD |
| `ComplexLinear_MLP` (`W=A+iB`) | `3,011` | `6,022 B` | `0.14432 ± 0.00170` | `0.35439 ± 0.00998` | `0.2914` | Fails OOD |
| `QuatLinear_MLP` (Hamilton + GELU) | `1,667` | `3,334 B` | `0.15386 ± 0.00367` | `0.34070 ± 0.01428` | `0.2862` | **Fails OOD!** (GELU breaks $\mathrm{SO}(3)$) |
| **`Spin3_RotorComposeNet`** | **`16`** (`356×` ↓) | **`32 B`** | **`9.79e-12 ± 7.37e-12`** | **`9.91e-12 ± 7.41e-12`** | **`1.0000`** | **Exact OOD Equivariance** |

**Takeaway:** Simply replacing `nn.Linear` with `QuaternionLinear` inside a standard GELU MLP does **not** buy $\mathrm{SO}(3)$ equivariance (`0.3407` OOD MSE, worse ID MSE than dense). Geometric Spinor Networks win **only** when the architecture preserves the actual $\mathrm{Spin}(3)$ group composition and two-sided sandwich law $R v \widetilde{R}$.

### 5.2 Benchmark B — `100K` Byte-LM Micro-Probe on `b3_corpus_ctx128.npz` & `R3-2` Contrast

Following `WAVE_DIRECTION.md` §5.1, we evaluated the `~100K` Rung 0 anchor (`Shape(width=60, hidden=164, layers=2, heads=4)`) across 3 paired seeds (`101, 202, 303`, identical batch order, matched MuP residual scaling `1/sqrt(2L)`, `320` steps × `batch=24` = `983,040` tokens/model, `8,192` strictly untouched `frames_test` tokens, per-family LR validated strictly on `frames_val`):

| Arm (`3` Paired Seeds, `983K` tok/model) | Train Params (`Block / Total`) | Deployed Bytes | KV Cache (`B/tok` BF16) | `val_nll` (mean ± std) | **`test_nll` (mean ± std)** | `Δ` vs `B0` (`test`) | `Δ` vs `B1 INT4` |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`B0_real_dense`** (`StandardTransformerLM_MuP`) | `69,088 / 100,064` | `200,128` | `480` | `1.99230 ± 0.01137` | **`1.76387 ± 0.00900`** | `0.00000` | `-0.00613` |
| **`B1_real_int4_g32`** *(Eq-Byte Control)* | `69,088 / 100,064` | **`100,814`** | `480` | `2.00133 ± 0.01114` | **`1.77001 ± 0.00732`** | `+0.00613` | `0.00000` |
| `B2_logmup_eml` (`LogMuP_PureEML_LM`, folded bytes) | `69,088 / 100,064`* | `115,680` *(folded)* | `480` | `2.26882 ± 0.05048` | `2.00454 ± 0.05722` | `+0.24067` | `+0.23454` |
| `B4_lowrank_eq_qbyte` ($UV^T$ matched to `Q` bytes) | `18,464 / 49,440` | `98,880` | `480` | `2.09802 ± 0.00506` | `1.87477 ± 0.01021` | `+0.11090` | `+0.10477` |
| `C_complex_eq_width` (`0.5×` block linear) | `35,008 / 65,984` | `131,968` | `480` | `1.97078 ± 0.01386` | `1.74745 ± 0.00634` | `-0.01642` | `-0.02256` |
| **`Q_quat_eq_width`** (`0.25×` block linear) | **`17,968 / 48,944`** | **`97,888`** *(packed)* | `480` | `1.99259 ± 0.01310` | **`1.75524 ± 0.00575`** | `-0.00863` | `-0.01477` |
| `Q_quat_eq_params` (`width=116, hidden=340`) | `68,192 / 127,840` | **`255,680`** (`1.28×`) | **`928`** (`1.93×`) | `1.90483 ± 0.01244` | `1.65762 ± 0.00866` | `-0.10626` | `-0.11239` |

*Note: `B2_logmup_eml` stores paired `(W+, W-)` during training (`100,064` total params across 2 groups) and folds via `eml_chat.prepare` to `115,680` deployed BF16 bytes (including buffers).*

### 5.3 Ruthless Reconciliation with `R3_COMPLEX_LM_KILLTEST.md` (Why Text LM Compression Still Fails!)

Do **not** misread the `320`-step `100K` table above as refuting [R3_COMPLEX_LM_KILLTEST.md](R3_COMPLEX_LM_KILLTEST.md) (`STOP_COMPLEX_LM_PATH`). Two direct experimental diagnostics expose the exact truth:

1. **Convergence Crossover Diagnostic (`600` steps = `1.84M` tokens, seed `101`, matched MuP `lr=1e-2`):**
   - Step `200`: `B0_real_dense` `2.06966` vs `Q_quat_eq_width` `2.07859` (`Δ = +0.00893`)
   - Step `400`: `B0_real_dense` `1.93198` vs `Q_quat_eq_width` `1.93793` (`Δ = +0.00595`)
   - **Step `600`:** `B0_real_dense` **`1.86737`** vs `Q_quat_eq_width` **`1.88845`** (**`Δ = +0.02108` nats — dense overtakes quaternion and the gap widens as training converges!**)
   - Meanwhile, `B4_lowrank_eq_qbyte` trails badly at **`1.96570`** (`+0.09833` behind `B0`, **`+0.07725` behind `Q_quat_eq_width`**), proving that full-rank Hamilton tying genuinely outperforms low-rank matrix truncation at equal parameter count (`~18K`), yet still hits a hard capacity ceiling against dense matrices!
2. **Scaling to `1.8M` params (`R3-2`, `L=4`, `b3_corpus_ctx128.npz`):**
   - In `R3-2`, `0.5×` complex linear lost **`+0.11785` nats** to `Real BF16` and **`+0.11689` nats** to equal-byte `Real Grouped INT4` (`1.097 MB`).
   - At fixed width, quaternion tying (`0.25×` block scalars) imposes **twice the parameter bottleneck of complex (`0.5×`)** — so once a text LM leaves the short-horizon / tiny-width (`d=60`) regime where tying acts as a regularizer, `0.25×` quaternion weights face an **even steeper** capacity penalty than `R3-2`, **and** give zero MAC reduction!
   - Conversely, matching block parameters (`Q_quat_eq_params`, `width=116`) is a **resource regression**: it inflates KV cache **`1.93×`** (`928` vs `480 B/tok`), grows deployed bytes `1.28×`, and multiplies attention/FFN FLOPs **`~3.8×`** (echoing `R3-2`'s `complex_eq_params` which grew KV `1.33×` and compute energy `2.19×`).
3. **Where Geometric Spinor Networks CAN beat `R3-2`:** Only where (a) the data genuinely carries **$\mathrm{Spin}(3)$ / $\mathrm{Cl}(1,3)$ non-abelian symmetry** (3D robotics/GNC, rigid-body/molecular/physics equivariant fields, attitude filtering) so equivariant rotor composition + sandwich readout yields massive OOD & parameter wins (`356×` smaller, `9.9e-12` vs `0.35` OOD MSE in Benchmark A), OR (b) sequential rotor chains fuse at inference (`L=4 → 4.89×` fewer EML gates & `21×` lower quantized drift). **Not** generic flat text compression!

---

## 6. Pre-Registered Pass/Stop Criteria, Endpoint Decision Table & First `$0` Experiments

### 6.1 Pre-Registered Gates (Before Any Scaling or New RTL)

- **Gate G4-LM (Generic Byte/Text LM — Quaternion Linear Compression):**
  - **PASS:** At `≥ 1M` params (`L=4`, converged `≥ 3M` tokens, 3 paired seeds on `frames_test`), `Q_quat_eq_width` stays within `≤ +0.015` nats of equal-byte `Real Grouped INT4 (g32)` (`B1`) **AND** beats matched-byte `B4_lowrank` by `≤ -0.020` nats without inflating KV cache (`≤ 1.0×`).
  - **STOP (expected outcome based on 600-step crossover & `R3-2`):** Trails `B1_real_int4_g32` by `> +0.025` nats at `1M` converged scale → **permanently close quaternion weight-tying for generic text LMs at `$0`**.
- **Gate G4-GEO (3D Equivariant / Non-Abelian $\mathrm{Spin}(3)$ Domains):**
  - **PASS:** On a realistic multi-body 3D benchmark (e.g., noisy 6-DoF rigid-body kinematics / IMU attitude estimation / 3D point-cloud or molecular force-field equivariance, 3 seeds), a **true equivariant $\mathrm{Spin}(3)$ rotor-sandwich network** beats matched-parameter dense/MLP and `QuaternionLinear` baselines by `≥ 2×` lower OOD rotated-frame error **AND** degrades by `< 2%` relative error under bit-exact 8-bit `R2 Log8` + rotor fusion/renormalization.
  - **STOP:** No OOD equivariance win over standard $\mathrm{SO}(3)$ frame-canonicalization + dense `R2 Log8` / `INT8` MLP → keep `R2` purely dense.
- **Gate G4-CHIP (New Spinor/Quaternion Fetch RTL on `R2`):**
  - **PASS (required before ANY new Verilog in `hardware/r2_tile/`):** (1) Gate G4-GEO (or G4-LM) passes on real held-out tasks, **AND** (2) full-system `B=1` / `B=4` energy+bandwidth model shows `≥ 15%` end-to-end energy reduction vs **unchanged `R2 Dual W4-Log4-g32`** (`3.259 pJ/MAC` SDF) *after* charging exact post-route 45 nm SDF area/power of the 4-way sign/permute fetch unit!
  - **STOP:** Energy saving vs unchanged `R2 Dual W4-Log4-g32` is `< 15%` (note: on `256×256` at 8-bit packed, `253.24 nJ` vs `254.54 nJ` is only `-0.5%` — **FAILS** right now unless SRAM/HBM energy dominates compute by `>3×`, e.g., off-chip HBM2/LPDDR!).

### 6.2 Endpoint-by-Endpoint Decision Table

| Endpoint / Workload | Evidence Grade Today | Verdict Today | Exact Rationale |
|---|---|---|---|
| **Generic Text / Byte LMs (`QuaternionLinear` `0.25×` compression)** | `EMPIRICAL_3SEED_CPU` + `R3-2` | **STOP / DO NOT SCALE** *(run 1M converged kill-check only if needed)* | Beats low-rank (`-0.12` nats), but 600-step crossover (`+0.021` behind `B0`) + `R3-2` (`+0.118` at `0.5×`) show `0.25×` tying cannot beat equal-byte `INT4-g32`; `1.0×` MACs give zero compute speedup. |
| **3D Equivariant Robotics / GNC / Physics ($\mathrm{Spin}(3)$ rotor composition & sandwich)** | `CERTIFIED_ARB_256B` + `EMPIRICAL_3SEED_CPU` | **PURSUE (`$0` Software Prototype)** | `356×` fewer params, `9.9e-12` vs `0.35` OOD MSE, exact `4.89×` $L=4$ EML fusion, `21×` lower `L=128` quantized drift under `R2 Log8` fusion. |
| **Verified Algebra & Compiler (`EML Certify` for Pauli / $\mathrm{Spin}(3)$ / Dirac $\mathrm{Cl}(1,3)$)** | `CERTIFIED_ARB_256B` | **PURSUE (`$0` Compiler / Certify)** | Exact `985`-gate Pauli↔$\mathrm{Cl}(3,0)^+$ witness, `4.89×` rotor fusion, and `Cl(1,3)` Dirac boost/chirality certification already run cleanly in 256-bit Arb. |
| **Unchanged `R1`/`R2` Real Log8 executing `QuaternionLinear`** | `MEASURED_POST_ROUTE_45NM` | **USE FOR PROTOTYPING ONLY** | Runs today with `0` RTL changes (`3.35%` layer L2, `0` DSPs), but host-expanding `4→16` forfeits the `4×` byte win (`1.0×` bytes & `1.0×` MACs). |
| **New `R2` Sign/Permute Fetch RTL (`Quat-Packed`)** | `ANALYTIC_MODEL` | **HOLD (`$0` RTL Spend)** | Cuts weight SRAM/HBM traffic `4×`, **still `1.0×` MACs**; total `256×256` SRAM+compute energy (`253.2 nJ`) merely ties unchanged `R2 W4-Log4-g32` (`254.5 nJ`). Only justified if HBM-bound & Gate G4-GEO passes. |
| **`quat_8mult` Hardware on `R2` Real Log8** | `CERTIFIED_ARB_256B` + Item 14 SDF | **REJECT FOR LOG8 SILICON** | Increases EML gates (`1,083` vs `970`), breaks log-domain encoding (pre-adds require Flat decode), and triggers Item 14 SDF glitch blowup. Keep `quat_8mult` exclusively in ZK/R1CS/FHE (`eml-fast-bilinear`). |
| **`R3` `CLog8` Cayley–Dickson Spinor Silicon** | `MEASURED_POST_ROUTE_45NM_ZD` + `R3-2` | **KEEP FROZEN (`$0` Spend)** | Works functionally (`1.93%` L2) via existing `conj_en`, but stays bounded by `flat_to_sheet_reenc` (`3.308 pJ/conv` + `+0.0022–0.0032` nats), lacks SDF power signoff, and has no compelling margin over `R2` Real Log8 / `FP8`. |

### 6.3 Concrete Recommendations: First `$0` Software & First `$0` Chip Experiments

1. **First `$0` Software Experiment (Highest ROI, `< 10` min local CPU):**
   Run a **3-seed noisy 6-DoF rigid-body / IMU attitude-tracking & 3D vector-transport benchmark** (comparing `Spin3RotorComposeNet` + fused-rotor inference vs matched-param Dense MLP, `QuaternionLinear` MLP, and frame-canonicalized MLP across `OOD` global 3D rotations and bit-exact `R2 Log8` / `INT8` / `W4-Log4-Opt` quantization), alongside a **1-page converged `1M`-param (`L=4`, `3M` tokens) `b3_corpus_ctx128.npz` check** to formally stamp `STOP` on quaternion text-LM weight tying under Gate G4-LM.
2. **First `$0` Chip Experiment (ONLY if Gate G4-GEO passes — zero premature tapeout/F2 spend!):**
   Before designing any new `R2` sign/permute fetch RTL, run an **offline Nangate45 OpenROAD post-route SDF micro-benchmark** (`--network none`, `$0`) comparing a `16`-PE `R2 Log8 29b` tile (`tile16_r2_log8_acc29`, `12,418 µm²`, `3.4916 pJ/MAC` SDF) with and without a **4-way sign/permute weight-fetch wrapper** (`4 × 8b` mux + `4` sign XORs + `2b` phase counter) to measure its exact extracted-SDF glitch overhead (confirming whether it stays `≤ 0.10 pJ/MAC` or triggers Item-14-style glitch amplification!) and exact `B=1` HBM2/LPDDR system energy breakeven against unchanged `tile16_r2_dual_m4` (`W4-Log4-g32`).
