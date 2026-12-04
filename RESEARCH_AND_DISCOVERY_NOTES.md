# ExperimentEML — Complete Research Notes, Experimental Findings & Monogate Comparative Analysis

**Date:** 2026-12-03  
**Workspace:** `/home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML`  
**Live Verification Server:** `https://eml-atlas.exe.xyz`  
**Verified Status:** 27/27 target test suite passing (`pytest`, `94.00s`); all temporary GPU pods terminated (`0` active RunPod billing).

---

## Part I — Complete Record of `ExperimentEML` Architecture & Findings

### 1. Core Substrate (`exp11`–`exp15`)
`ExperimentEML` builds around **EML (`eml(x, y) = exp(x) - ln(y)`)** with the single constant `1`, compiling arbitrary real/complex mathematical expressions, derivatives (`eml.dual`), special functions, matrices, Clifford multivectors, Dirac spinors, and quantum circuits into homogeneous EML DAGs (`Circuit`) checked by:
1. **256-bit Arb complex ball arithmetic** (`python-flint`, error certification `< 1e-55`),
2. **Branch-cut / `mod 2πi` equivalence classification** (distinguishing true global identities from sheet-dependent congruences), and
3. **Lean 4.19.0 kernel verification** (`lean/` verifier + `ProofPlan` DAGs).

Observed corpus & synthesis benchmarks from disk:
- **Exhaustive Multi-Layer Identity Atlas ([`exp13_runpod_digest.json`](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/experiments/exp13_runpod_digest.json)):**
  - `44,274,906` EML terms evaluated (`162,463` distinct equivalence classes) in `3,605.6s`
  - **`7,986` verified identities** (`7,961` Arb-passed; `L1=1,938`, `L2=2,604`, `L3=2,145`, `L4=1,299`), split by proof tier: `6,511` non-cancellation, `857` sector cancellation, `618` global cancellation (`5,476` `mod 2πi` congruences filtered separately)
  - Peak raw gate count `5,108` and peak tree compression **`641.5x`** (`tan(arcsin(x)) = cot(arccos(x))`)
- **Multi-Notation & Frontiers ([`exp14_frontiers_summary.json`](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/experiments/exp14_frontiers_summary.json), [`exp15_notation_identities_summary.json`](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/experiments/exp15_notation_identities_summary.json)):**
  - **17** typed Dirac/Operator algebra identities (`arb_passed = 17`), **48** Clifford (`Cl(3,0)` & `Cl(1,3)` Dirac) identities, **39** Dirac bra-ket identities, **52** Quantum gate identities, and **6** Quantum algorithms (`Bell`, `SWAP`, `Deutsch`, `Grover-2`, `QFT_2`, and **Shor `N=15`** compiled to `814` EML gates, Arb error `4.68e-60`)
  - Bounded EML checking on open conjectures (Collatz up to `300`, Goldbach up to `1,000`, Legendre `100/100` intervals, Brocard up to `40`).

---

### 2. Automated Algorithm & Cross-Domain Math Discovery (`exp16` & `exp17`)
- **Quantum Algorithm Discovery ([`exp16_discovered_algorithms_summary.json`](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/experiments/exp16_discovered_algorithms_summary.json)):**
  - *Oracle-Advantage Hunter:* Automatically synthesized minimal-query circuits beating classical bounds for 2-bit Bernstein-Vazirani (`2.0x`), 2-bit Deutsch-Jozsa (`3.0x`), 4-item 1-query Grover (`3.0x`), and Simon-2 (`2.0x`), all Arb 256-bit verified (`<= 9.83e-66`).
  - *PyTorch + 50-digit `mpmath.pslq`:* Recovered exact closed-form angles for QAOA $p=1$ Max-Cut on $C_4$ ($\gamma = \pi/4, \beta = \pi/8$, target `3.0`, Arb `2.49e-65`), 2-qubit Heisenberg singlet ($\theta_0 = -\pi/2, \theta_1 = \pi$, ground energy `-3.0`, Arb `5.12e-67`), and GHZ-3 ($\theta = \pi/2$).
  - *Minimum-Resource Compiler:* Eliminated costly `T`/`CNOT`/`CZ` gates via projective $U(1)$-modulo word hashing (`T^2 = S`, `T X T = X mod U(1)`, `CNOT_01 (I⊗H) CZ = I⊗H`).
- **Cross-Domain Math ([`exp17_new_math_summary.json`](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/experiments/exp17_new_math_summary.json)) — 25 theorems in `4.733s`:**
  - **9 ODE/PDE physics theorems:** Riccati equations (`tanh`, `coth`, `tan`, `cot`), quantized QHO eigenvalues (`1, 3, 5` for $n=0,1,2$), `arsinh` Sturm–Liouville ODE, and `Cl(1,3)` Dirac operator factorization $(\gamma^\mu \partial_\mu)^2 \psi = -m^2 \psi$ (Arb `2.32e-57`, `2,372` EML gates).
  - **6 100-digit PSLQ relations:** Euler $\text{Li}_2(1/2)$, Landen $\text{Li}_3(1/2)$, Euler & Machin $\pi/4$ $\arctan$ laws, Legendre complete elliptic relation, Catalan's constant $\operatorname{Im}\text{Li}_2(i) = G$.
  - **3 baseline bilinear reductions:** Gauss complex multiply (`4→3`), Split-complex `Cl(1,0)` (`4→2`), and Strassen `2×2` matrix multiply (`8→7`).
  - **7 Lie & 4-variable laws:** `su(2)` (`3/4`) and `su(3)` (`4/3`) Casimir eigenvalues, Brahmagupta–Fibonacci, Lagrange norm, and complex addition identities.

---

### 3. Unnamed Exact Zero-Error Quantum Query Speedups (`exp18`, [`exp18_unnamed_quantum_summary.json`](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/experiments/exp18_unnamed_quantum_summary.json))
Implemented in [`eml/unnamed_quantum_discovery.py`](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/eml/unnamed_quantum_discovery.py):
- **Model:** Total Boolean functions $f:\{0,1\}^n\to\{0,1\}$ (zero-trust / no promise) under bit-phase oracle $O_x|i\rangle = (-1)^{x_i}|i\rangle$ ($i<n$).
- **Classical Lower Bound:** Exact min-depth decision-tree DP (`exact_classical_D`) proves $D(f) = n$ on all reported classes.
- **Quantum Zero-Error Solver:** Vectorized Givens-parameterized $SO(d)$ multi-start Adam + L-BFGS minimizing $\sum_{f(x)\neq f(y)} |\langle\phi_x|\phi_y\rangle|^2$ + coordinate-descent rational-$\pi$/$\arctan(\sqrt{p/q})$ snapping into Arb 256-bit EML circuits.
- **Exhaustive $n=3$ Results (`11` of `31` permutation-distinct $D=3$ non-affine classes solve in $Q_E=2 < 3$, `1.5x` speedup):**
  - Named benchmarks rediscovered: `MAJ_3` (`ip = 1.49e-09`) and `NAE_3` (`ip = 3.13e-09`).
  - **9 unnamed total 3-bit classes**, led by **`x0 ⊕ x1 ⊕ x2 ⊕ x1·x2`** (`truth_table = 01101010`), which snapped cleanly (`9/9` Givens angles) to exact symbolic angles `[-10π/12, atan(√2), atan(-√2/√3), 6π/12, -3π/12, atan(√3/√2), -3π/12]` and was **256-bit Arb EML certified to `4.26e-60`** across `4,119` EML gates (`ip = 3.33e-16`).
- **4-Bit Zero-Trust Results (`6` classes solved, `5` unnamed):**
  - Four **`2.0x` exact speedups (`Q_E = 2 < D = 4`, `dim = 6`)**:
    - `x0·x2 ⊕ x1·x2 ⊕ x0·x3 ⊕ x1·x3` (`(x0⊕x1) & (x2⊕x3)`), `ip = 9.52e-07`
    - `x0 ⊕ x1 ⊕ x2 ⊕ x0·x2 ⊕ x1·x2 ⊕ x3 ⊕ x0·x3 ⊕ x1·x3` (`(x0⊕x1) | (x2⊕x3)`), `ip = 7.93e-08`
    - `x0 ⊕ x1·x2 ⊕ x1·x3`, `ip = 2.31e-07`
    - `x0·x2 ⊕ x1·x2 ⊕ x3`, `ip = 8.82e-08`
  - Two **`1.333x` speedups (`Q_E = 3 < D = 4`, `dim = 5`)**: `x0 ⊕ x1·x3 ⊕ x0·x1·x3 ⊕ x2·x3 ⊕ x0·x2·x3` (`ip = 1.50e-08`) and `NAE_4` (`ip = 3.50e-08`).

---

### 4. Four High-Demand Discovery Bets (`exp19`, [`exp19_all_bets_summary.json`](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/experiments/exp19_all_bets_summary.json))

#### Bet 1 — Custom Lie–Trotter & Symplectic Splitting Formulas ([`eml/lie_trotter_discovery.py`](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/eml/lie_trotter_discovery.py))
- Built exact truncated free associative algebra $\mathbb{R}\langle\langle A,B\rangle\rangle_{\le 5}$ in batched PyTorch + 80-digit `mpmath.findroot`/PSLQ + 256-bit `flint.arb` universal word cancellation proof.
- **Results (all Arb residual $\le 1.34\times 10^{-71}$, compared against Yoshida-4 `0.1841` BCH-5 / `0.0299` 4q TFIM / `0.00335` Classical Quartic $\Delta E$ and Suzuki-4 $S_4$ `5` stages):**
  - **`EML-4S` (`4` B-stages — 20% fewer stages than Suzuki-4):** Arb `9.41e-72`, **`26.71x`** BCH-5 gain, **`17.86x`** 4-qubit TFIM unitary gain, **`90.19x`** classical symplectic energy gain vs Yoshida-4 (strictly beating 5-stage Suzuki-4 `20.09x / 16.1x / 26.15x` at lower cost).
    - `a_weights`: `[19/110, -0.14564745196629725, 0.945840358478049, -0.14564745196629725, 19/110]`
    - `b_weights`: `[0.6019944608531781, -0.10199446085317809, -0.10199446085317809, 0.6019944608531781]`
  - **`EML-5S` (`5` B-stages — identical stage count to Suzuki-4):** Arb `1.00e-71`, **`60.31x`** BCH-5 gain, **`71.58x`** 4-qubit TFIM gain (**~4.4× more accurate than Suzuki-4 at zero extra quantum gates**), **`61.62x`** classical gain.
    - `a_weights`: `[14/237, -3/44, 0.5091100882240123, 0.5091100882240123, -3/44, 14/237]`
    - `b_weights`: `[0.4323870694269561, -0.16357323107401334, 0.4623723232941145, -0.16357323107401334, 0.4323870694269561]`
  - **`EML-6S` (`6` B-stages):** Arb `1.34e-71`, **`102.18x`** BCH-5 gain, **`70.23x`** TFIM gain, **`253.19x`** classical gain.

#### Bet 2 — RTX 4090 Structured Fast Bilinear Tensor Reductions ([`eml/bilinear_tensor_gpu.py`](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/eml/bilinear_tensor_gpu.py))
Discovered on RunPod RTX 4090 (`batch=2048`) and proved symbolically over abstract `O.var` variables in 256-bit Arb ([`exp19_gpu_all_bets_summary.json`](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/experiments/exp19_gpu_all_bets_summary.json)):
1. **`Cl(2,0)` 2D Clifford Algebra (`16 → 7`, `-56.25%`, `div=4`, Arb `4.02e-61`, `2,814` EML gates):**
   - `m1 = (-2*a1)*(-2*b0 - 2*b12)`, `m2 = (-2*a0 + 2*a1)*(b0 + b2)`, `m3 = (a0 + a1 - a2 + a12)*(-2*b0 - 2*b1)`, `m4 = (-a0 + a1 + a2 + a12)*(-2*b2 + 2*b12)`, `m5 = (-a0 + a1 + a2 - a12)*(b0 + b1 + b2 + b12)`, `m6 = (-2*a0 - 2*a1)*(-2*b1 + 2*b12)`, `m7 = (a0 + a1 - a2 - a12)*(-b0 + b1 + b2 - b12)`
2. **`2×2` Symmetric Matrix Multiply (`8 → 6`, `-25.0%`, pure integer `div=1`, Arb `7.02e-71`, `993` EML gates):**
   - `m1 = a11*(-b01 - b11)`, `m2 = (a01 - a11)*(-b01)`, `m3 = (a00 + a01)*(b00 + b01 + b11)`, `m4 = (-a00)*(-b00 - b11)`, `m5 = a01*(-b00 - b01)`, `m6 = (-a00 + a01)*b00`
3. **`3D` Cross Product / `so(3)` Lie Bracket (`6 → 5`, `-16.67%`, pure integer `div=1`, Arb `9.53e-72`, `856` EML gates):**
   - `m1 = (-a0 - a1)*b1`, `m2 = (-a1 - a2)*(b0 + b1 - b2)`, `m3 = a2*(b0 - b2)`, `m4 = a1*(-b0 - b1)`, `m5 = (a0 - a2)*b2`
4. **`1D` Winograd Conv `F(2, 3)` (`6 → 4`, `-33.33%`, `div=2`, Arb `2.43e-65`, `1,200` EML gates):**
   - `m1 = (g0 - g1 + g2)*(d1 - d2)`, `m2 = (-2*g0)*(d0 - d2)`, `m3 = (-g0 - g1 - g2)*(d1 + d2)`, `m4 = g2*(-2*d1 + 2*d3)`
5. **Rectangular Matrix Multiply `2×3 @ 3×2` (`12 → 11`, `-8.33%`, `div=2`, Arb `4.69e-64`, `2,366` EML gates)**
- Unsolved within tested budget/denominators: `F(3,3) Toom-3 @ rank=5`, `Sym_3 × Sym_3 @ rank=20`, `Cl(3,0) @ rank=21`, `Dual Quaternion @ rank=24`.

#### Bet 3 — 105-Qubit Willow Clifford Simulator, Surface Codes & Grid Compiler ([`eml/willow_105.py`](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/eml/willow_105.py))
- `CliffordTableau(n)` binary symplectic simulator verified rotated surface codes for $d=3$ (`17q`), $d=5$ (`49q`), and **$d=7$ (`97` core + `8` flag spectators = `105` exact physical Willow qubits)**:
  - Naive unstaggered CZ schedule suffers `2`, `8`, `18` parallel distance-halving hook errors ($d_{\text{eff}} = 2, 3, 4$).
  - Orthogonal staggered CZ schedule (`X`: `[NW, SW, NE, SE]`, `Z`: `[NW, NE, SW, SE]`) yields **`0` parallel hooks** ($d_{\text{eff}} = 3, 5, 7$), `noiseless_cycle_verified = True`, `logical_z_preserved = True`, and 100% mid-cycle ancilla fault detection across Cycle $t$ / Cycle $t+1$.
- `7×15` (`105`-qubit) planar nearest-neighbor `{PhasedXZ, CZ}` OpenQASM 3.0 compiler cuts 2-qubit-key Quantum Attention overlap from **`43 → 11` native `CZ` gates (`-74.4%`, depth `80 → 24`)**.

#### Bet 4 — Quantum Attention & `n=5` Exact Speedup ([`eml/quantum_attention.py`](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/eml/quantum_attention.py))
- **Ancilla-Free Bell-Basis Quantum Attention Kernel:** Proved $U_{\text{bell}}^\dagger M_{\text{even}} U_{\text{bell}} = \text{SWAP}_{\text{reg}}$ identically on $16\times 16$ `CMatrix` in 256-bit Arb (`arb_max_err = 0.0`, random complex $d=4, 8$ error `1.47e-15`), cutting qubits `5→4` and CNOTs **`16→2` (`-87.5%`)**.
- **QSVT Bounded Softmax Polynomial (`deg=6, β=2.5`):** Exact rational coefficients `[13/165, 92/463, 126/445, 1/5, 58/241, -33/452, 23/397]`, Arb-verified `max_val = 0.9862 ≤ 1.0`, $L_\infty = 0.0138$, achieving **`0.999934` cosine similarity** vs exact classical Softmax on a 4-token `d=4` attention head.
- **GPU-Discovered 5-Bit Exact Quantum Algorithm ([`exp19_targeted_probe.json`](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/experiments/exp19_targeted_probe.json)):** `((x0 ⊕ x1) & (x2 ⊕ x3)) ⊕ x4` (classical $D(f)=5$ proved) solved on RTX 4090 in **`Q_E = 3` queries (`1.667x` speedup, `dim = 8`, `max_ip = 4.96e-07`, `|ψ_0⟩ = (|2⟩+|3⟩)/√2`)**.

---

## Part II — Deep Research on `monogate.org/about/` & Related Literature

### 1. What Monogate (`monogate.org`) Is & How It Operates
- **Identity & Governance (`/about`):** Coordinated by a single human operator (**`agent-maestro`**) orchestrating **AI models on assignment**; the operator defines scope, what to try next, explicit non-claims, and release gates, while AI models write the formal math, kernels, and prose.
- **Core Philosophy — *"Evidence first, claims second"*:** Rejects hand-typed marketing numbers; CI automatically emits live theorem ledgers, axiom audits, and zero-`sorry` verification telemetry (`monogate.net`), backed by an explicit `ERRATA.md` preserving historical claims and corrections cleanly without quiet rewrites.
- **Origin:** Sparked by **Andrzej Odrzywołek's paper (`arXiv:2603.21852`, *"All elementary functions from a single binary operator"*)** — beginning as a simple EML calculator plus audio/visual displays, which revealed unexpected structure and expanded into an integrated formal-math + compiler ecosystem:
  - **`monogate.org`**: Research record, preprints, theorem/conjecture catalogs, and `ERRATA.md`.
  - **`monogate.net`**: CI-driven verification dashboard tracking theorem status, `sorry` counts, and kernel axioms.
  - **`monogate.dev`**: Developer workbench ("EML-lang in 30 Minutes") and **Monogate Electronics Lab**.
  - **`1op.io`**: Interactive visual simulator and math-to-art surface enforcing strict epistemic tags (*Proved, Measured, Model, Play*).
  - **`monogate-forge` (`pip install monogate-forge`) & `efrog.dev`**: Single-source EML compiler targeting Python, C, C++, Rust, Go, JavaScript, WebAssembly, GPU shaders (GLSL/WGSL/Metal), LLVM IR, **Lean 4 / Coq / Isabelle (`@verify(lean, theorem = "...")`)**, **Verilog/SystemVerilog/VHDL/Chisel**, SPICE/KiCad/JLCPCB, **ESP32**, and **Arty A7 FPGA** hardware validation, plus domain packages (`eml-stdlib`, including quantum gates, ballistics, pharma, gaming kernels).
- **Deep Mathematical Tracts on `monogate.org`:**
  - **`MachLib`:** A custom, zero-Mathlib-dependency Lean 4 foundational library with an explicit axiomatized analytic interface and constructive Khovanskii zero-count machinery, built for fast proof checking and small trust boundaries.
  - **`F16` Operator Census & `SuperBEST` Cost Model:** Complete census of the 16 natural binary operators generated by signed `exp` and signed `ln` (`EML`, `DEML`, `LEdiv`, etc.), paired with formally verified node-cost lower bounds (`AddLowerBound.lean`: e.g. `SB(add) ≥ 2` and 2-node constructions like `LEDIV(x, DEML(y, 1))`) and structural "slope barrier" / domain-obstruction proofs.
  - **The "Infinite-Zeros Barrier" & Constructive Khovanskii Bounds:** Studies limits of real EML representation (where oscillation/periodicity implies infinite zeros, obstructing finite Pfaffian/iterated-exponential towers via differential Galois & compact-torus arguments, and grounding transcendental boundaries near Schanuel's conjecture and `EML_1` closure).

---

### 2. Commonalities Between `ExperimentEML` and `Monogate`
1. **Shared Mathematical DNA:** Both originate directly from **Odrzywołek (`arXiv:2603.21852`)**, treating `eml(x, y) = exp(x) - ln(y)` + `1` as the *"NAND gate / Sheffer stroke of continuous mathematics"* — eliminating grammar search heterogeneity so uniform binary DAGs support both gradient descent and formal proof.
2. **Human + AI Discovery Workflow:** Both follow the same division of labor — a single human setting strategic bets, epistemic rules, and rejection criteria while AI systems author code, run sweeps, and build formal proofs.
3. **Zero-Trust Epistemology & Live Verification Portals:** Both pair empirical discovery with mechanical proof (`Lean 4` kernels + live web dashboards: `monogate.net` ↔ our `eml-atlas.exe.xyz`) rather than trusting float heuristics.
4. **Treating EML Expressions as Hardware Circuits:** Monogate compiles EML DAGs down to Verilog/FPGA/ESP32 (`monogate-forge`); `ExperimentEML` compiles EML trees into gate-counted Arb DAGs and quantum unitaries down to Willow's `7×15` `{PhasedXZ, CZ}` OpenQASM 3 grid.

---

### 3. Key Differences & Complementary Strengths

| Dimension | `Monogate` (`monogate.org` / `Forge` / `MachLib`) | `ExperimentEML` (`eml-atlas.exe.xyz`) |
| :--- | :--- | :--- |
| **Primary Axis** | **Depth down the compiler & formal-proof stack** (EML-lang → Lean 4 / `MachLib` → C / Rust / Verilog / Arty A7 FPGA / ESP32) | **Breadth across automated mathematical & quantum algorithm discovery** (44M-term mining, multi-notation lifting, GPU tensor/query optimization) |
| **Trust Kernel** | Zero-Mathlib Lean 4 (`MachLib`) with strict CI axiom & `0-sorry` ledger + physical FPGA execution | **256-bit `python-flint` Arb complex ball intervals** + branch-cut `mod 2πi` filtering + Lean 4.19.0 verification |
| **Exact Math Focus** | `F16` operator completeness, `SuperBEST` cost lower bounds, constructive Khovanskii zero-count barriers, Schanuel/`EML_1` representability | **Multi-notation identity discovery** (`Cl(3,0)`, `Cl(1,3)` Dirac, bra-ket, Lie Casimirs, `100d PSLQ`), **ODE/PDE laws** |
| **Algorithm Discovery** | Cost-optimal EML decompositions & verified control loops/hardware datapaths | **PyTorch + GPU discovery of beating algorithms**: BCH Lie–Trotter splittings (`71.58x` TFIM gain), fast bilinear tensor ranks (`Cl(2,0) 16→7`), exact $Q_E<D$ quantum queries ($n=3,4,5$), Quantum Attention QSVT, 105q Willow surface codes |
| **Packaging** | Installable compiler toolchain (`pip install monogate-forge`, `pip install monogate`, web REPL `efrog.dev`) | Research Atlas, interactive predictor/synthesizer API, RunPod GPU sweep pipeline |

---

### 4. Inspirations & Concrete Upgrades Worth Adopting from `Monogate`
1. **Explicit Claim-Tagging & Trust-Boundary Ledger on `eml-atlas.exe.xyz`:** Adopt Monogate's strict epistemic badges (`[PROVED: Lean 4, 0 sorry]`, `[CERTIFIED: Arb 256-bit < 1e-55]`, `[OPTIMIZED: Empirical Float, max_ip < 1e-6]`, `[BOUNDED: Finite Search]`) plus an explicit **Axiom/ERRATA Ledger** directly in the dashboard so no heuristic or finite-bound check can ever be conflated with a universal Lean proof.
2. **Apply `F16` + `SuperBEST` Node-Cost Bounds to Quantum & Symplectic Circuits:** Use Monogate's operator-cost framing to search across `F16` (`EML, DEML, LEdiv`) instead of `EML` alone when compressing our `4,119`-gate exact quantum query circuit (`x0 ⊕ x1 ⊕ x2 ⊕ x1·x2`) or our `EML-4S/5S/6S` BCH propagators — potentially shrinking EML gate counts by `5×–10×`.
3. **Constructive Khovanskii Zero-Counting to Upgrade Finite Checks into Universal Proofs:** Right now our ODE/PSLQ/QSVT identities verify at 256-bit Arb probe points (plus Lean algebraic identities); adding finite-zero Khovanskii bounds proves that if two EML expressions of Pfaffian complexity $K$ agree at $N(K) + 1$ points or derivatives, they are identically equal everywhere cleanly — directly resolving the main gap of point-probe interval certification.
4. **Hardware Compilation of Bet 2 & Bet 4 Kernels:** Monogate Forge's path (EML → fixed-point Verilog / C / Rust) maps naturally to exporting our newly discovered **`Sym_2` (`8→6`, `div=1`)**, **`so(3)` (`6→5`, `div=1`)**, and **`Winograd F(2,3)` (`6→4`)** exact integer schemes directly as synthesizable Verilog/CUDA hardware kernels!

---

### 5. Corresponding Foundational Research & Literature Map
1. **Single-Operator Continuous Universality & Transcendental Limits:**
   - **Odrzywołek (2026)**, *"All elementary functions from a single binary operator"* (`arXiv:2603.21852`) — defines $\text{eml}(x,y)=\exp(x)-\ln(y)$, uniform grammar $S\to 1\mid\text{eml}(S,S)$, and gradient-based EML symbolic regression.
   - **Wilkie (1996, 1980)** — o-minimality of $\mathbb{R}_{\exp}$ (proving $\exp/\ln$ sets cannot exhibit pathological infinite oscillations) and Wilkie's counterexample settling **Tarski's High School Algebra Problem**.
   - **Khovanskii (1980s / 1991 *Fewnomials*)** — topological & real-zero bounds for Pfaffian / exponential-polynomial systems in terms of monomial count rather than degree (used constructively in Monogate's `MachLib`).
   - **Richardson (1968)** — undecidability of zero-equivalence once algebraic expressions mix $\exp, \ln, \sin, \pi$, explaining why automated discovery needs *both* Arb interval filters and formal Lean/Khovanskii barriers.
2. **Lie–Trotter & Symplectic Operator Splitting (Bet 1):**
   - **Yoshida (1990)** & **Suzuki (1991)** fractal/symmetric decompositions; **Chin (1997)** force-gradient positive-step schemes; **Omelyan, Mryglod & Folk (2002/2003)** minimum-error PEFRL / EFRL integrators; **Childs et al. (2021)** *Theory of Trotter Error with Commutator Scaling* (`PRX`).
3. **Structured Bilinear Tensor Rank Discovery (Bet 2):**
   - **Strassen (1969)** (`2×2` rank-7), **Hopcroft & Kerr (1971)** (`2×3 @ 3×2` rank-11 optimality), **Winograd (1980)** (`F(2,3)` DSP convolution), **Fawzi et al. / DeepMind AlphaTensor (2022)** (*Nature*, automated tensor-rank discovery over finite/integer rings).
4. **Surface-Code Hook-Error Scheduling & Willow Hardware (Bet 3):**
   - **Tomita & Svore (2014)** (*Phys. Rev. A*, *"Low-distance surface codes under realistic quantum noise"*) — establishing how unstaggered syndrome schedules suffer distance-halving weight-2 hook errors while orthogonal N/Z schedules preserve full distance.
   - **Google Quantum AI (2024/2025, *Nature*)** — *Quantum error correction below the surface code threshold* on the **105-qubit Willow** processor scaling rotated surface codes from $d=3$ to $d=5$ and **$d=7$** (`101` core qubits).
5. **Exact Quantum Query Complexity & QSVT Attention (Bet 4):**
   - **Midrijānis (2004)**, **Ambainis et al. (2013, 2015)**, **Montanaro, Jozsa & Mitchison (2015)** (*Algorithmica*, SDP bounds & exact $Q_E < D$ algorithms on small Boolean functions).
   - **Garcia-Escartin & Chamorro-Posada (2013)** — ancilla-free destructive Bell-basis SWAP test halving qubit and entangler overhead.
   - **Gilyén, Su, Low & Wiebe (2019)** (*STOC*) — Quantum Singular Value Transformation (QSVT) bounded polynomial matrix transformations underlying our verified $P_6(x) \approx e^{\beta(x-1)}$ Quantum Softmax layer.
