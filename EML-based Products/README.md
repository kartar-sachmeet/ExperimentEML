# EML-Based Products — Real-World Translated Artifacts from `ExperimentEML`

Every package in this directory translates a verified discovery from `ExperimentEML` into a **standalone, runnable, real-world engineering artifact**, strictly adhering to [`../TRUST_BOUNDARY.md`](../TRUST_BOUNDARY.md) (**evidence first, claims second**).

Products are ordered from **easiest / fastest path to real-world adoption** to **longest-horizon hardware targets**:

| # | Product Folder | Real-World Problem Solved | Epistemic Grade | Key Verified Result |
| :-: | :--- | :--- | :--- | :--- |
| **1** | [`eml-integrators/`](eml-integrators/) *(v1.1.0)* | Drop-in symplectic, MLIP autodiff-HVP (`FG-4A`), stiff HMC & quantum Trotter integrators (ASE / Qiskit / PennyLane adapters) | `CERTIFIED_ARB_256B` + `EMPIRICAL_BENCHMARK` | `EML-5S`: **8.84×** lower 8q 2D TFIM error & **3.22×** lower 6q Heisenberg error than Suzuki-4; `EML-5S` wins 10D anisotropic Gaussian HMC (`9.88` ESS/1k grads) & `N=64` MLIP (`6.69e-6` RMS dE); `FG-4A` autodiff HVP + ASE/Qiskit/PennyLane adapters (**17/17** pytest with optional SDKs) |
| **2** | [`eml-fast-bilinear/`](eml-fast-bilinear/) *(v1.1.0)* | **13** depth-1 multiplier-reduced bilinear kernels for **ZK-SNARK/R1CS (Circom 2.2 / Arkworks 0.5)**, **FHE/MPC**, and **FPGA/ASIC RTL (Yosys 0.69)** | **`PROVED_LEAN4`** (`EML.BilinearKernels`) + C99/Verilog/R1CS | **13** kernels (`Sym_4` `64→44`, `3×3@3×3` `27→23` synced): **164k** C99 (`-Werror`), **1,640** Icarus Verilog 13.0 checks, **BN254 R1CS** `335→197` constraints (**-41.19%**), Circom 2.2.3 & Arkworks 0.5 compiled; Yosys 0.69 Xilinx 7-series: `Cl(3,0)` `256→96` DSP48E1, `Sym_4` `232→184`, `3×3` `108→94` (`Sym_3` `96→108` honestly noted) |
| **3** | [`eml-certify/`](eml-certify/) *(v1.1.0)* | Production CLI + CI gate, IEEE-754 rounding/ULP & exhaustive `bf16`/`fp16` certifier, piecewise & Cody–Waite `exp` synthesizer (C99 & Triton) | `CERTIFIED_ARB_256B` + `EXHAUSTIVE_BF16/FP16_ARB_256B` | Dual-Arb continuum + IEEE-754 (`fp64`/`fp32`/`bf16`/`fp16`) rounding/ULP enclosure + exhaustive `bf16`/`fp16` audits + piecewise Chebyshev & Cody–Waite `exp` synthesis + live GCC differential verification (**23/23** pytest, reusable CI gate in `examples/eml-certify-ci.yml`) |
| **4** | [`eml-qec-scheduler/`](eml-qec-scheduler/) | Dropout-aware rotated surface code Stim distance audit & `stim` + `pymatching` QEC benchmark (Tomita–Svore / Gidney N/Z staggering) | `STIM_EXACT_GRAPHLIKE_DISTANCE` + `STIM_PYMATCHING_CIRCUIT_NOISE` (not Lean-proved) | `d=7` uses **97 active qubits** (`49` data + `48` ancilla) on a 105q `7×15` Willow grid (`8` unused padding); Stim exact distance `d_stag=7` vs un-staggered `d_naive=4` (`d_eff=3` under central `q24` dropout, computed directly by Stim) |
| **5** | [`eml-quantum-circuits/`](eml-quantum-circuits/) | Executable OpenQASM 3.0 Willow-routed circuits & 256-bit Arb exact query speedups (`n=3..6`) | `CERTIFIED_ARB_256B` (not Lean-proved) | **23** Arb-certified exact speedups (`11/11` `n=3`, `6/6` `n=4`, `3` `n=5`, `3` `n=6` `2.0×`, `C6=0`); full un-commented OpenQASM 3.0 with measurements (Bell **11 CZ**, 64q QSVT **199 CZ** `CosSim=0.99897`) |

## Verify All 5 Products End-to-End
```bash
.venv/bin/python "EML-based Products/verify_all_products.py"
```
