# `eml-fast-bilinear` v1.0.0 — 11 Certified Depth-1 Fast Bilinear Kernels (C99, Verilog-2001 RTL & FHE/ZK Ring Library)

**Epistemic Grade (`TRUST_BOUNDARY.md`):** `CERTIFIED_ARB_256B` (all 11 exact algebraic identities verified to `<= 1.80e-65` in 256-bit Arb, bit-exact over $\mathbb{F}_{2^{61}-1}$ at multiplicative depth 1, and C99/Verilog verified).

## Where These Kernels Win in the Real World
- **FPGA / ASIC Datapaths (`rtl/*.v`):** Cuts scarce DSP48 multiplier slices by **33%–67%**; `div=2` compiles to a free 1-bit arithmetic right shift (`>>> 1`).
- **FHE / ZK-SNARK / MPC (`eml_fast_bilinear.py`):** Every kernel has **multiplicative depth = 1**; in R1CS/Groth16/PLONK linear combinations are free, so R1CS constraint count drops identically with multiplication count. All `div=1` kernels (`sym3_matmul_18mult`, `cmat2_21mult`, `so3_cross_5mult`, `rect232_matmul_11mult`) require **zero divisions** over any commutative ring.
- **Honest Caveat:** On scalar desktop CPU floats with FMA, extra additions can outweigh fewer multiplies; use these for **FPGA/ASIC**, **FHE/ZK/MPC**, or **large block-matrix operands** (`cl30_21mult`: 1.25×, `cl20_7mult`: 1.14–1.31× at 64×64 blocks).

## Verified 11-Kernel Catalog (`benchmark_results.json` & `rtl_area_report.json`)

| Kernel | Domain / Real-World Application | Divisor | Mults / DSP48 / R1CS (Ref → Fast) | Saving | Depth |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `cl30_21mult` | 3D Geometric Algebra / Clifford NNs | 2 | `64 → 21` | **-67.19%** | 1 |
| `cl20_7mult` | 2D Geometric Algebra | 2 | `16 → 7` | **-56.25%** | 1 |
| `dual_quat_24mult` | SE(3) Robotics / 3D Skinning | 2 | `48 → 24` *(64 dense)* | **-50.00%** | 1 |
| `quat_8mult` | 3D Rotations / Drone Attitude / Game Engines | 2 | `16 → 8` | **-50.00%** | 1 |
| `winograd_f33_5mult` | 1D DSP / Edge-AI Conv $F(3,3)$ | 6 | `9 → 5` | **-44.44%** | 1 |
| `cmat2_21mult` | Complex $2\times 2$ MatMul (Quantum / 5G MIMO / Optics) | **1** | `32 → 21` *(24 Gauss)* | **-34.38%** | 1 |
| `sym3_matmul_18mult` | 3D Stress/Covariance Tensors (beats Laderman 23) | **1** | `27 → 18` | **-33.33%** | 1 |
| `winograd_f23_4mult` | 1D DSP / Edge-AI Conv $F(2,3)$ | 2 | `6 → 4` | **-33.33%** | 1 |
| `sym2_matmul_6mult` | 2×2 Symmetric Covariance | 2 | `8 → 6` | **-25.00%** | 1 |
| `so3_cross_5mult` | 3D Cross Product / $\mathfrak{so}(3)$ | **1** | `6 → 5` | **-16.67%** | 1 |
| `rect232_matmul_11mult` | $2\times 3 \cdot 3\times 2$ MatMul | **1** | `12 → 11` | **-8.33%** | 1 |

## Quick Start & Tests
```bash
pip install -e .
pytest -q test_eml_fast_bilinear.py
python benchmark_fhe_and_block.py
python rtl_area_report.py
```
