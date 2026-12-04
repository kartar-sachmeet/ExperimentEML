# EML-Based Products — Real-World Translated Artifacts from `ExperimentEML`

Every package in this directory translates a verified discovery from `ExperimentEML` into a **standalone, runnable, real-world engineering artifact**, strictly adhering to [`../TRUST_BOUNDARY.md`](../TRUST_BOUNDARY.md) (**evidence first, claims second**).

Products are ordered from **easiest / fastest path to real-world adoption** to **longest-horizon hardware targets**:

| # | Product Folder | Real-World Problem Solved | Epistemic Grade | Key Verified Result |
| :-: | :--- | :--- | :--- | :--- |
| **1** | [`eml-integrators/`](eml-integrators/) | Drop-in symplectic & quantum Trotter integrators (HMC, N-body/MD, Qiskit/Cirq) | `CERTIFIED_ARB_256B` | `EML-5S`: **8.84×** lower 8q TFIM error than Suzuki-4 & **100%** 20D HMC accept; `EML-RKN-4S` (`a0=47/250`): **1.35×** lower Kepler drift than PEFRL; `EML-O6-9S`: **2.04×** vs Yoshida-6 |
| **2** | [`eml-fast-bilinear/`](eml-fast-bilinear/) | Multiplier-reduced bilinear kernels for **FPGA/ASIC RTL**, **FHE/ZK-SNARK/MPC**, and **block-matrix** ops | `CERTIFIED_ARB_256B` | **11/11** depth-1 kernels (C99 + Verilog-2001 + $\mathbb{F}_{2^{61}-1}$ + `pytest`): `Cl(3,0)` **-67.2%**, `Cl(2,0)` **-56.3%**, `DualQuat`/`Quat` **-50.0%**, `CMat2` (`div=1`) **-34.4%**, `Sym_3` (`div=1`) **-33.3%** |
| **3** | [`eml-certify/`](eml-certify/) | Production CLI + CI gate & minimax synthesizer proving continuum $L_\infty$ error for fast ML/DSP/QSVT kernels | `CERTIFIED_ARB_256B` | Dual-Arb mean-value interval enclosure certifies 8 built-in kernels (`tanh_gelu <= 4.80e-4`, `pade33_exp <= 2.84e-5`, `QSVT P_6 <= 1.0`), catches `E-001`/poles/Lean `sorry`, emits C99 & Triton |
| **4** | [`eml-qec-scheduler/`](eml-qec-scheduler/) | Dropout-aware rotated surface code hook-error audit & `stim` + `pymatching` QEC compiler | `VERIFIED_EXACT_CLIFFORD` + `STIM_PYMATCHING_CIRCUIT_NOISE` | Full multi-round `X+Z` Stim/PyMatching (10k shots): **12×–34×** lower $p_L$ vs naive (`0/10k` errors at `d=7, p=0.002`) + single-dropout `q24` compilation |
| **5** | [`eml-quantum-circuits/`](eml-quantum-circuits/) | Shallow cloud-QPU-ready OpenQASM 3.0 exact speedups (`NAE_3`, `MAJ_3`, `n=4/5`) & Bell/QSVT Attention | `CERTIFIED_ARB_256B` | `9` Arb-certified exact speedups (`NAE_3` 1 CZ, `n=4` **2.0×** in **3 CZs**, `Bell` 11 CZs `-87.5%` CNOTs, `64q` E2E QSVT `CosSim=0.99897`) |

## Verify All 5 Products End-to-End
```bash
.venv/bin/python "EML-based Products/verify_all_products.py"
```
