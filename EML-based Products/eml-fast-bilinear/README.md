# eml-fast-bilinear v1.1.0

Thirteen depth-one bilinear kernels for Python, C99, Verilog-2001, Circom, and Arkworks. The Python API accepts scalar and ring operands through the same functions. Kernels with divisor 1 require only addition, subtraction, and multiplication. For divisors 2 and 6, pass `div_fn` when the operand type needs a custom division rule.

## Kernel catalog

The exact integer coefficient check covers every input basis pair. The `CERTIFIED_ARB_256B` check also encloses the residual at a deterministic 256-bit Arb probe for each kernel. The largest residual upper bound across the 13 probes was below `1.628e-76`.

| Kernel | Operation | Divisor | Reference → fast R1CS products | Reduction |
| :--- | :--- | ---: | ---: | ---: |
| `cl20_7mult` | 2D Clifford product | 2 | 16 → 7 | 56.25% |
| `sym2_matmul_6mult` | Symmetric 2×2 matrix product | 2 | 8 → 6 | 25.00% |
| `so3_cross_5mult` | 3D cross product | 1 | 6 → 5 | 16.67% |
| `winograd_f23_4mult` | Winograd F(2,3) | 2 | 6 → 4 | 33.33% |
| `winograd_f33_5mult` | Winograd F(3,3) | 6 | 9 → 5 | 44.44% |
| `rect232_matmul_11mult` | 2×3 by 3×2 matrix product | 1 | 12 → 11 | 8.33% |
| `sym3_matmul_18mult` | Symmetric 3×3 matrix product | 1 | 27 → 18 | 33.33% |
| `cl30_21mult` | 3D Clifford product | 2 | 64 → 21 | 67.19% |
| `dual_quat_24mult` | Dual quaternion product | 2 | 48 → 24 | 50.00% |
| `cmat2_21mult` | Complex 2×2 matrix product | 1 | 32 → 21 | 34.38% |
| `quat_8mult` | Quaternion product | 2 | 16 → 8 | 50.00% |
| `sym4_matmul_44mult` | Symmetric 4×4 matrix product | 1 | 64 → 44 | 31.25% |
| `mat333_23mult` | General 3×3 matrix product, Laderman-class | 1 | 27 → 23 | 14.81% |
| **Total** | | | **335 → 197** | **41.19%** |

The symmetric matrix kernels pack each input's upper triangle in row order and return the full row-major product. The 44-product symmetric 4×4 scheme uses five fewer products than two levels of Strassen on general 4×4 inputs. The dual quaternion baseline uses 48 products by skipping the zero dual-by-dual terms.

`benchmark_results.json` records the depth-one counts and exact checks over the field of order 2⁶¹−1, along with 64×64 NumPy block timings for every kernel. Wall-clock timing includes linear combinations and allocations.

## BN254 gadgets

Include `zk/circom/eml_fast_bilinear.circom` from a Circom 2.1 circuit over BN254. Each template takes arrays `a` and `b` and exposes `out`. Every product generates one quadratic assignment. Circom 2.2.3 compiled all 13 templates declared for 2.1 with `--O2`, producing 197 nonlinear constraints and zero linear constraints across the standalone circuits. Divisors 2 and 6 use BN254 inverse constants.

Include `zk/arkworks/eml_fast_bilinear.rs` as a module in a Rust project with `ark-ff` and `ark-r1cs-std`. The functions accept fixed-size arrays of `FpVar<F>` and return arrays of linear output expressions. Use BN254's scalar field for the same field as the Circom export. Other prime fields require the kernel's divisor to be invertible. A BN254 run with Arkworks 0.5 matched the reference outputs and produced 197 constraints across all 13 gadgets.

The Python verifier builds sparse matrices for `(A·w) ∘ (B·w) = C·w`. The output expressions reuse the product wires. It checks all 522 input basis pairs and 416 seeded full-field witnesses against the reference functions. `zk_r1cs_report.json` records this verification as `BOUNDED_FINITE_CHECK`.

## FPGA synthesis and RTL simulation

`rtl_area_report.json` counts operations in all 13 Verilog sources under `AST_ESTIMATE_ONLY`. `yosys_synthesis_report.json` records mapped cells under `YOSYS_XILINX_SYNTHESIS`. The Xilinx 7-series comparison uses signed 32-bit inputs and registered 64-bit outputs on both implementations.

| Kernel | DSP48E1, reference → fast | LUTs, reference → fast | Total cells, reference → fast |
| :--- | ---: | ---: | ---: |
| `cl30_21mult` | 256 → 96 | 8,032 → 11,969 | 10,722 → 14,572 |
| `sym3_matmul_18mult` | 96 → 108 | 2,271 → 10,228 | 4,337 → 13,111 |
| `sym4_matmul_44mult` | 232 → 184 | 6,486 → 18,903 | 10,360 → 23,821 |
| `mat333_23mult` | 108 → 94 | 2,412 → 6,084 | 4,718 → 8,801 |

LUT use rose on all four mappings. The symmetric 3×3 kernel also used more DSP48E1 cells. Counts include mapped I/O and clock cells. Results use Yosys 0.69 with `synth_xilinx -family xc7`.

Icarus Verilog 13.0 ran the testbench in Verilog-2001 mode.

```text
RTL_VERIFY_OK modules=13 total_scalar_checks=1640
rtl/tb_all_kernels.v:826: $finish called at 2606000 (1ps)
```

The C99 harness reported `C99_VERIFY_OK total_scalar_checks=164000` after compilation with `-Wall -Wextra -Werror`.

## Regenerate and test

```bash
pip install -e .
pytest -q test_eml_fast_bilinear.py
python benchmark_fhe_and_block.py
python rtl_area_report.py
python zk_gadgets.py
python yosys_synth_report.py
```

The synthesis script tries Nix first and then Yosys on `PATH`. Its fallback report contains source operation estimates. Install Icarus Verilog to enable live simulation in pytest.
