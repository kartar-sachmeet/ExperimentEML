# EML-Based Products — Real-World Translated Artifacts from `ExperimentEML`

Every package in this directory translates a verified discovery from `ExperimentEML` into a **standalone, runnable, real-world engineering artifact**, strictly adhering to [`../TRUST_BOUNDARY.md`](../TRUST_BOUNDARY.md) (**evidence first, claims second**).

Products are ordered from **easiest / fastest path to real-world adoption** to **longest-horizon hardware targets**:

| # | Product Folder | Real-World Problem Solved | Epistemic Grade | Key Verified Result |
| :-: | :--- | :--- | :--- | :--- |
| **1** | [`eml-integrators/`](eml-integrators/) | Drop-in symplectic & quantum Trotter integrators (Omelyan/Suzuki/Yoshida family) | `CERTIFIED_ARB_256B` (not Lean-proved) | `EML-5S` (5-stage): **8.84×** lower 8q TFIM error than 5-stage Suzuki-4 & **100%** 20D HMC accept (`EML-4S` is 4-stage, ~2.5× larger TFIM error than 5-stage Suzuki-4); `EML-RKN-4S`: **1.35×** vs PEFRL; `EML-O6-9S`: **2.04×** vs Yoshida-6 |
| **2** | [`eml-fast-bilinear/`](eml-fast-bilinear/) | Multiplier-reduced bilinear kernels for **FPGA/ASIC RTL**, **FHE/ZK-SNARK/MPC**, and **block-matrix** ops (Strassen/Winograd/Laderman/Kauers–Moosbauer class) | **`PROVED_LEAN4`** (`EML.BilinearKernels`) + C99/Verilog | All **11** algebraic identities universally proved in Lean 4 (`ring`, zero `sorry`) + **140k** C99 checks + **1,400** live Icarus Verilog RTL checks: `Cl(3,0)` **-67.2%**, `Cl(2,0)` **-56.3%**, `Sym_3` **-33.3%**, `Sym_4` `64→44` (**-31.3%**), `3×3@3×3` `27→23` (**-14.8%**) |
| **3** | [`eml-certify/`](eml-certify/) | Production CLI + CI gate & minimax synthesizer proving continuum $L_\infty$ error for fast ML/DSP/QSVT kernels | `CERTIFIED_ARB_256B` (not Lean-proved) | Dual-Arb mean-value interval enclosure certifies 8 built-in kernels (`tanh_gelu <= 4.80e-4`, `pade33_exp <= 2.84e-5`, `QSVT P_6 <= 1.0`), catches `E-001`/poles/Lean `sorry`, emits C99 & Triton |
| **4** | [`eml-qec-scheduler/`](eml-qec-scheduler/) | Dropout-aware rotated surface code Stim distance audit & `stim` + `pymatching` QEC benchmark (Tomita–Svore / Gidney N/Z staggering) | `STIM_EXACT_GRAPHLIKE_DISTANCE` + `STIM_PYMATCHING_CIRCUIT_NOISE` (not Lean-proved) | `d=7` uses **97 active qubits** (`49` data + `48` ancilla) on a 105q `7×15` Willow grid (`8` unused padding); Stim exact distance `d_stag=7` vs un-staggered `d_naive=4` (`d_eff=3` under central `q24` dropout, computed directly by Stim) |
| **5** | [`eml-quantum-circuits/`](eml-quantum-circuits/) | Executable OpenQASM 3.0 Willow-routed circuits & 256-bit Arb exact query speedups (`n=3..6`) | `CERTIFIED_ARB_256B` (not Lean-proved) | **23** Arb-certified exact speedups (`11/11` `n=3`, `6/6` `n=4`, `3` `n=5`, `3` `n=6` `2.0×`, `C6=0`); full un-commented OpenQASM 3.0 with measurements (Bell **11 CZ**, 64q QSVT **199 CZ** `CosSim=0.99897`) |

## Verify All 5 Products End-to-End
```bash
.venv/bin/python "EML-based Products/verify_all_products.py"
```
